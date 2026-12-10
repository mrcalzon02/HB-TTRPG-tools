"""Materialize a reversible float32 overlay of selected real GGUF weight tiles.
Never rewrites GGUF or claims the sparse overlay is a runnable model.
"""
import argparse, hashlib, json, math, re
from pathlib import Path
import numpy as np
from gguf import GGUFReader
from gguf.quants import dequantize

MAX_EDITS=32
MAX_SCALARS=1_000_000
NAME=re.compile(r"blk\.([0-9]|1[0-9]|2[0-3])\.(attn_q|attn_k|attn_v|attn_output|ffn_gate|ffn_up|ffn_down)\.weight")
MODEL_SHA="1d9614638d18024d0fbb36575a15f1302a3adf044df10345688ec4f6e1c4ff32"

def sha(file):
    h=hashlib.sha256()
    with file.open("rb") as f:
        for chunk in iter(lambda:f.read(8*1024*1024),b""):h.update(chunk)
    return h.hexdigest()

def require(v,msg):
    if not v:raise ValueError(msg)

def validate(p,tensors,model_sha):
    require(isinstance(p,dict) and p.get("schema")=="qwen.weight-overlay@1" and p.get("modelSha256")==model_sha,"overlay model identity")
    edits=p.get("edits");require(isinstance(edits,list) and 1<=len(edits)<=MAX_EDITS,"edit count")
    count=0;seen=set();out=[]
    for e in edits:
        require(isinstance(e,dict),"edit object")
        name=e.get("tensor");require(isinstance(name,str) and NAME.fullmatch(name) and name in tensors,"invalid tensor")
        t=tensors[name];shape=tuple(int(x) for x in reversed(t.shape));require(len(shape)==2,"matrix required")
        r,c=shape;nr,nc=min(40,r),min(40,c);i,j=e.get("row"),e.get("col")
        require(type(i) is int and type(j) is int and 0<=i<nr and 0<=j<nc,"tile index")
        factor=e.get("factor");require(type(factor) in (int,float) and math.isfinite(factor) and -2<=factor<=2,"scale bounds")
        bounds=[i*r//nr,(i+1)*r//nr,j*c//nc,(j+1)*c//nc]
        require(e.get("range")==bounds,"tile bounds mismatch")
        require((name,i,j) not in seen,"duplicate tile");seen.add((name,i,j))
        a,b,x,y=bounds;count+=(b-a)*(y-x);require(count<=MAX_SCALARS,"scalar budget")
        out.append((name,i,j,bounds,float(factor)))
    require(type(p.get("affectedScalars")) is int and p["affectedScalars"]==count,"scalar count mismatch")
    return out,count

def apply(model,patch,out):
    require(model.is_file() and patch.is_file(),"model and patch required")
    require(patch.stat().st_size<=64*1024,"patch size")
    require(sha(model)==MODEL_SHA,"original model SHA-256 mismatch")
    p=json.loads(patch.read_text());reader=GGUFReader(str(model));tensors={t.name:t for t in reader.tensors}
    edits,count=validate(p,tensors,MODEL_SHA)
    arrays={};records=[]
    for k,(name,i,j,bounds,factor) in enumerate(edits):
        t=tensors[name];r0,r1,c0,c1=bounds;cols=int(t.shape[0])
        a=np.asarray(dequantize(t.data[r0:r1],t.tensor_type),dtype=np.float32).reshape(r1-r0,cols)[:,c0:c1].copy()
        b=a*np.float32(factor)
        require(np.isfinite(a).all() and np.isfinite(b).all(),"nonfinite weight")
        arrays[f"original_{k}"]=a;arrays[f"replacement_{k}"]=b
        records.append(dict(index=k,tensor=name,tile=[i,j],range=bounds,factor=factor,originalRms=float(np.sqrt(np.mean(a.astype(np.float64)**2))),replacementRms=float(np.sqrt(np.mean(b.astype(np.float64)**2))),originalSha256=hashlib.sha256(a.astype("<f4").tobytes()).hexdigest(),replacementSha256=hashlib.sha256(b.astype("<f4").tobytes()).hexdigest()))
    require(sha(model)==MODEL_SHA,"source changed during extraction")
    require(not out.exists(),"output directory already exists")
    out.mkdir(parents=True,exist_ok=False)
    with (out/"tiles.npz").open("xb") as f:np.savez_compressed(f,**arrays)
    receipt=dict(schema="qwen.materialized-overlay@1",modelSha256=MODEL_SHA,patchSha256=sha(patch),affectedScalars=count,tiles=records,archiveSha256=sha(out/"tiles.npz"),scope="float32 replacement tiles and originals, no merged GGUF or inference execution")
    with (out/"receipt.json").open("x") as f:json.dump(receipt,f,indent=2)
    print(json.dumps(receipt,indent=2))

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("model",type=Path);p.add_argument("patch",type=Path);p.add_argument("output",type=Path);a=p.parse_args();apply(a.model,a.patch,a.output)
