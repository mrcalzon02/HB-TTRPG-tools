"""Exact selected GGUF scalar weights and captured activation products.
A slice is a read-only experiment receipt, not a full graph or an intervention.
"""
import argparse,hashlib,json,re,zipfile
from pathlib import Path
import numpy as np
from gguf import GGUFReader
from gguf.quants import dequantize
from qwen_pulse_compare import read_pulse,sha,require,MODEL_SHA

PROJECTION=re.compile(r"([0-9]|1[0-9]|2[0-3]):(attn_q|attn_k|attn_v|attn_output|ffn_gate|ffn_up|ffn_down)")
def inspect(model,pulse,stage,row,col,rows,cols,overlay=None,*,token_position=None):
    require(sha(model)==MODEL_SHA,"source model hash mismatch")
    t,v,prov=read_pulse(pulse)
    s=next((s for s in t["stages"] if s["id"]==stage),None)
    require(s is not None,"unknown stage")
    match=PROJECTION.fullmatch(stage)
    require(match or stage=="24:logits","linear projections only")
    name=("blk."+match[1]+"."+match[2]+".weight") if match else "output.weight"
    require(len(s["parents"])==1,"linear input contract")
    scope=t.get("keyPositionScope");effective=True
    require(scope is None or token_position is not None,"position-scoped projection requires explicit --token-position")
    position=t["focusToken"]
    x=v[s["parents"][0]];y=v[stage]
    if token_position is not None:
        require(stage=="11:attn_k" and type(token_position) is int and 0<=token_position<len(t["tokenIds"]),"explicit position supported only for captured block-11 key projection")
        position=token_position;n=len(t["tokenIds"]);path=pulse/"block11.npz"
        require(path.is_file() and not path.is_symlink() and path.stat().st_size<=2*1024**2 and sha(path)==t.get("block11ArchiveSha256"),"block11 archive identity")
        shapes={"attn_norm":(n,896),"query":(n,896),"key":(n,128),"value":(n,128),"query_rope":(n,14,64),"key_rope":(n,2,64),"attention":(14,n,n),"context":(n,896)}
        with zipfile.ZipFile(path) as z:
            entries=z.infolist();require(len(entries)==8 and len({e.filename for e in entries})==8 and sum(e.file_size for e in entries)<=2*1024**2,"block11 decompression budget")
        with np.load(path,allow_pickle=False) as z:
            require(set(z.files)==set(shapes),"block11 keys")
            for k,shape in shapes.items():
                a=z[k];require(a.shape==shape and a.dtype==np.float32 and np.isfinite(a).all(),"block11 array "+k)
            a=z["attn_norm"];k=z["key"]
            require(np.array_equal(a[t["focusToken"]],x) and np.array_equal(k[t["focusToken"]],y),"block11 focus mismatch")
            x=a[position].astype(np.float64);y=k[position].astype(np.float64)
        if scope is not None:
            positions=scope.get("positions")
            require(scope.get("schema")=="qwen.key-position-scope@1" and scope.get("tensor")==name and isinstance(positions,list) and all(type(j) is int and 0<=j<n for j in positions) and positions==sorted(set(positions)) and scope.get("focusUsesEditedWeights")== (t["focusToken"] in positions),"position scope identity")
            effective=position in positions
    require(all(type(i) is int for i in [row,col,rows,cols]) and 1<=rows<=64 and 1<=cols<=64 and rows*cols<=4096 and 0<=row<=len(y)-rows and 0<=col<=len(x)-cols,"slice bounds")
    reader=GGUFReader(str(model));ts={t.name:t for t in reader.tensors};w=ts[name]
    require(tuple(int(i) for i in reversed(w.shape))==(len(y),len(x)),"projection shape")
    provenance=t.get("intervention") or {};overlay_hash=provenance.get("overlaySha256")
    require(bool(overlay_hash)==(overlay is not None),"intervened pulse requires its exact overlay; original pulse does not accept overlay")
    full=np.asarray(dequantize(w.data[row:row+rows],w.tensor_type),dtype=np.float32).reshape(rows,len(x)).copy()
    if overlay is not None:
        from qwen_overlay import validate
        encoded=json.dumps(overlay,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
        require(len(encoded)<=65536 and hashlib.sha256(encoded).hexdigest()==overlay_hash,"overlay hash mismatch")
        edits,affected=validate(overlay,ts,MODEL_SHA);require(affected==provenance.get("affectedScalars"),"overlay coverage")
        if scope is not None:require(len(edits)==1 and edits[0][0]==name,"scoped overlay contract")
        applied=provenance.get("applied",[]);require(len(applied)==len(edits),"overlay receipt count")
        for tensor,i,j,(r0,r1,c0,c1),factor in edits:
            records=[e for e in applied if e["tensor"]==tensor and e["tile"]==[i,j]]
            require(len(records)==1 and records[0]["range"]==[r0,r1,c0,c1] and records[0]["factor"]==factor,"overlay receipt identity")
            if tensor!=name:continue
            original=np.asarray(dequantize(w.data[r0:r1],w.tensor_type),dtype=np.float32).reshape(r1-r0,len(x))[:,c0:c1].copy()
            replacement=original*np.float32(factor)
            require(hashlib.sha256(original.astype("<f4").tobytes()).hexdigest()==records[0]["originalSha256"] and hashlib.sha256(replacement.astype("<f4").tobytes()).hexdigest()==records[0]["replacementSha256"],"overlay tile hash mismatch")
            a,b=max(row,r0),min(row+rows,r1)
            if effective and a<b:full[a-row:b-row,c0:c1]=replacement[a-r0:b-r0]
    require(scope is None or overlay is not None,"scoped trace requires its overlay")
    full=full.astype(np.float64)
    bias=np.zeros(rows,dtype=np.float64);bn=name[:-7]+".bias"
    if bn in ts:
        bias=np.asarray(dequantize(ts[bn].data,ts[bn].tensor_type),dtype=np.float32).reshape(-1)[row:row+rows].astype(np.float64)
    reconstructed=full@x+bias;expected=y[row:row+rows]
    err=np.abs(reconstructed-expected)
    require(np.allclose(reconstructed,expected,rtol=2e-4,atol=5e-4),"selected full row reconstruction mismatch")
    selected=full[:,col:col+cols];act=x[col:col+cols];products=selected*act[None,:]
    require(np.isfinite(products).all(),"nonfinite contributions")
    records=[]
    for i in range(rows):
        records.append({"outputIndex":row+i,"bias":float(bias[i]),"captured":float(expected[i]),"reconstructed":float(reconstructed[i]),"selectedSum":float(products[i].sum()),"remainingSum":float(reconstructed[i]-bias[i]-products[i].sum()),"weights":selected[i].tolist(),"contributions":products[i].tolist()})
    require(sha(model)==MODEL_SHA,"source changed")
    return {"schema":"qwen.scalar-inspection@1","modelSha256":MODEL_SHA,"source":prov,"interventionSha256":overlay_hash,"stage":stage,"parentStage":s["parents"][0],"tensor":name,"quantization":w.tensor_type.name,"focusPosition":position,"traceFocusPosition":t["focusToken"],"effectiveOverlay":bool(overlay_hash) and effective,"keyPositionScope":scope,"block11ArchiveSha256":t.get("block11ArchiveSha256") if token_position is not None else None,"tokenIds":t["tokenIds"],"rowRange":[row,row+rows],"colRange":[col,col+cols],"inputActivations":act.tolist(),"rows":records,"edgeCount":rows*cols,"exactZeroWeights":int(np.count_nonzero(selected==0)),"exactZeroContributions":int(np.count_nonzero(products==0)),"reconstructionMaxError":float(err.max()),"scope":"Dequantized stored weights multiplied by recorded input coordinates; selected complete output rows independently reconstructed; no causal interpretation."}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("model",type=Path);p.add_argument("pulse",type=Path);p.add_argument("output",type=Path);p.add_argument("--stage",required=True);p.add_argument("--token-position",type=int);p.add_argument("--overlay",type=Path);p.add_argument("--row",type=int,default=0);p.add_argument("--col",type=int,default=0);p.add_argument("--rows",type=int,default=16);p.add_argument("--cols",type=int,default=16);a=p.parse_args()
    require(a.overlay is None or a.overlay.stat().st_size<=65536,"overlay size")
    result=inspect(a.model,a.pulse,a.stage,a.row,a.col,a.rows,a.cols,json.loads(a.overlay.read_text()) if a.overlay else None,token_position=a.token_position)
    with a.output.open("x") as f:json.dump(result,f,separators=(",",":"),allow_nan=False)
    print("SCALAR_INSPECTION",json.dumps({k:result[k] for k in ("stage","tensor","edgeCount","exactZeroWeights","exactZeroContributions","reconstructionMaxError")}))
