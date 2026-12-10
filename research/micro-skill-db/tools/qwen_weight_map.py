"""Read-only GGUF weight atlas. No inference or modifications to the model."""
import argparse, hashlib, json, re
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from gguf import GGUFReader
from gguf.quants import dequantize

EXPECTED = "1d9614638d18024d0fbb36575a15f1302a3adf044df10345688ec4f6e1c4ff32"
MODEL = "Qwen2.5-Coder-0.5B-Instruct · Q4_K_M"
KINDS = ["attn_q", "attn_k", "attn_v", "attn_output", "ffn_gate", "ffn_up", "ffn_down"]
def sha(path):
    h=hashlib.sha256()
    with open(path,"rb") as f:
        for chunk in iter(lambda:f.read(8*1024*1024),b""): h.update(chunk)
    return h.hexdigest()

def measure(t):
    shape=tuple(int(x) for x in reversed(t.shape))
    rows=shape[0] if len(shape)==2 else 1
    cols=shape[-1]
    rb=np.linspace(0,rows,min(rows,40)+1,dtype=int)
    cb=np.linspace(0,cols,min(cols,40)+1,dtype=int)
    sums=np.zeros((len(rb)-1,len(cb)-1))
    squares=np.zeros_like(sums)
    count=0; zeros=0; lo=float("inf"); hi=-lo
    for i,(a,b) in enumerate(zip(rb[:-1],rb[1:])):
        for start in range(a,b,512):
            end=min(start+512,b)
            data=t.data[start:end] if len(shape)==2 else t.data
            x=np.asarray(dequantize(data,t.tensor_type),dtype=np.float32).reshape(end-start,cols)
            if not np.isfinite(x).all(): raise ValueError(t.name+": nonfinite weight")
            sums[i]+=np.add.reduceat(x,cb[:-1],axis=1,dtype=np.float64).sum(axis=0)
            squares[i]+=np.add.reduceat(x*x,cb[:-1],axis=1,dtype=np.float64).sum(axis=0)
            count+=x.size; zeros+=np.count_nonzero(x==0); lo=min(lo,float(x.min())); hi=max(hi,float(x.max()))
    sizes=np.diff(rb)[:,None]*np.diff(cb)[None,:]
    assert count==int(t.n_elements)
    return dict(name=t.name,shape=list(shape),quantization=t.tensor_type.name,count=count,mean=float(sums.sum()/count),rms=float(np.sqrt(squares.sum()/count)),zero_fraction=float(zeros/count),minimum=lo,maximum=hi,tile_mean=(sums/sizes).tolist(),tile_rms=np.sqrt(squares/sizes).tolist())

def render(records,out,sha256):
    lookup={x["name"]:x for x in records}
    overview=np.array([[lookup[f"blk.{i}.{k}.weight"]["rms"] for k in KINDS] for i in range(24)])
    plt.style.use("dark_background")
    fig,ax=plt.subplots(figsize=(12,11),layout="constrained")
    im=ax.imshow(np.log10(np.maximum(overview,1e-12)),cmap="magma",aspect="auto")
    ax.set_xticks(range(7),["Query","Key","Value","Attention out","MLP gate","MLP up","MLP down"],rotation=28,ha="right")
    ax.set_yticks(range(24),[f"Block {i:02d}" for i in range(24)])
    fig.colorbar(im,ax=ax,label="log10 RMS dequantized weight")
    ax.set_title("Qwen2.5-Coder 0.5B · all 24 transformer blocks\nMeasured weight magnitude by projection",loc="left",fontsize=19,pad=18)
    fig.savefig(out/"01-layer-weight-map.png",dpi=180);plt.close(fig)
    fig,axs=plt.subplots(24,7,figsize=(18,49),layout="constrained")
    tiles=[np.array(lookup[f"blk.{i}.{k}.weight"]["tile_rms"]) for i in range(24) for k in KINDS]
    scale=np.percentile(np.concatenate([a.ravel() for a in tiles]),[1,99])
    for i in range(24):
        for j,k in enumerate(KINDS):
            ax=axs[i,j]; im=ax.imshow(tiles[i*7+j],cmap="magma",vmin=scale[0],vmax=scale[1],aspect="auto",interpolation="nearest")
            ax.set_xticks([]);ax.set_yticks([])
            if i==0:ax.set_title(k.replace("_"," "),fontsize=11)
            if j==0:ax.set_ylabel(f"{i:02d}",rotation=0,labelpad=15)
    fig.suptitle("All 168 attention/MLP weight matrices · 40 × 40 tile RMS (common scale)",fontsize=22)
    fig.colorbar(im,ax=axs.ravel().tolist(),label="RMS weight",shrink=.35)
    fig.savefig(out/"02-full-matrix-atlas.png",dpi=110);plt.close(fig)
    fig,axs=plt.subplots(3,7,figsize=(18,9),layout="constrained")
    for row,i in enumerate([0,12,23]):
        for j,k in enumerate(KINDS):
            a=lookup[f"blk.{i}.{k}.weight"]; m=np.array(a["tile_mean"]); lim=max(np.percentile(abs(m),99),1e-8)
            ax=axs[row,j];ax.imshow(m,cmap="RdBu_r",vmin=-lim,vmax=lim,aspect="auto",interpolation="nearest");ax.set_xticks([]);ax.set_yticks([])
            ax.set_title(f"{k}\n{a['shape'][0]} × {a['shape'][1]}",fontsize=10)
            if j==0:ax.set_ylabel(f"Block {i}")
    fig.suptitle("Signed mean weight patterns · blocks 0, 12, 23\nBlue negative / red positive; per-matrix scale",fontsize=19)
    fig.savefig(out/"03-signed-weight-detail.png",dpi=160);plt.close(fig)
    print("OVERVIEW_JSON="+json.dumps({"rms":overview.tolist(),"tensor_count":len(records),"weight_count":sum(r["count"] for r in records),"sha256":sha256},separators=(",",":")))

def main():
    p=argparse.ArgumentParser();p.add_argument("model",type=Path);p.add_argument("output",type=Path);a=p.parse_args()
    digest=sha(a.model)
    if digest!=EXPECTED:raise ValueError("model SHA-256 mismatch: "+digest)
    a.output.mkdir(parents=True,exist_ok=True)
    reader=GGUFReader(str(a.model));records=[]
    for t in reader.tensors:
        if len(t.shape) not in (1,2):raise ValueError("unexpected tensor rank: "+t.name)
        r=measure(t);records.append(r)
        print(t.name,r["shape"],r["quantization"],r["rms"],flush=True)
    render(records,a.output,digest)
    (a.output/"weights.json").write_text(json.dumps({"model":MODEL,"sha256":digest,"bytes":a.model.stat().st_size,"method":"Every stored tensor weight dequantized; exact tile partition, RMS and signed mean; no activation measurements","tensors":records},separators=(",",":")))
    print("RENDER_COMPLETE",len(records),sum(r["count"] for r in records),flush=True)
if __name__=="__main__":main()
