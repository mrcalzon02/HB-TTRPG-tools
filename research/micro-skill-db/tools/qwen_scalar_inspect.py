"""Exact selected GGUF scalar weights and captured activation products.
A slice is a read-only experiment receipt, not a full graph or an intervention.
"""
import argparse,json,re
from pathlib import Path
import numpy as np
from gguf import GGUFReader
from gguf.quants import dequantize
from qwen_pulse_compare import read_pulse,sha,require,MODEL_SHA

PROJECTION=re.compile(r"([0-9]|1[0-9]|2[0-3]):(attn_q|attn_k|attn_v|attn_output|ffn_gate|ffn_up|ffn_down)")
def inspect(model,pulse,stage,row,col,rows,cols):
    require(sha(model)==MODEL_SHA,"source model hash mismatch")
    t,v,prov=read_pulse(pulse)
    s=next((s for s in t["stages"] if s["id"]==stage),None)
    require(s is not None,"unknown stage")
    match=PROJECTION.fullmatch(stage)
    require(match or stage=="24:logits","linear projections only")
    name=("blk."+match[1]+"."+match[2]+".weight") if match else "output.weight"
    require(len(s["parents"])==1,"linear input contract")
    x=v[s["parents"][0]];y=v[stage]
    require(all(type(i) is int for i in [row,col,rows,cols]) and 1<=rows<=64 and 1<=cols<=64 and rows*cols<=4096 and 0<=row<=len(y)-rows and 0<=col<=len(x)-cols,"slice bounds")
    reader=GGUFReader(str(model));ts={t.name:t for t in reader.tensors};w=ts[name]
    require(tuple(int(i) for i in reversed(w.shape))==(len(y),len(x)),"projection shape")
    full=np.asarray(dequantize(w.data[row:row+rows],w.tensor_type),dtype=np.float32).reshape(rows,len(x)).astype(np.float64)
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
    return {"schema":"qwen.scalar-inspection@1","modelSha256":MODEL_SHA,"source":prov,"stage":stage,"parentStage":s["parents"][0],"tensor":name,"quantization":w.tensor_type.name,"focusPosition":t["focusToken"],"tokenIds":t["tokenIds"],"rowRange":[row,row+rows],"colRange":[col,col+cols],"inputActivations":act.tolist(),"rows":records,"edgeCount":rows*cols,"exactZeroWeights":int(np.count_nonzero(selected==0)),"exactZeroContributions":int(np.count_nonzero(products==0)),"reconstructionMaxError":float(err.max()),"scope":"Dequantized stored weights multiplied by recorded input coordinates; selected complete output rows independently reconstructed; no causal interpretation."}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("model",type=Path);p.add_argument("pulse",type=Path);p.add_argument("output",type=Path);p.add_argument("--stage",required=True);p.add_argument("--row",type=int,default=0);p.add_argument("--col",type=int,default=0);p.add_argument("--rows",type=int,default=16);p.add_argument("--cols",type=int,default=16);a=p.parse_args()
    result=inspect(a.model,a.pulse,a.stage,a.row,a.col,a.rows,a.cols)
    with a.output.open("x") as f:json.dump(result,f,separators=(",",":"),allow_nan=False)
    print("SCALAR_INSPECTION",json.dumps({k:result[k] for k in ("stage","tensor","edgeCount","exactZeroWeights","exactZeroContributions","reconstructionMaxError")}))
