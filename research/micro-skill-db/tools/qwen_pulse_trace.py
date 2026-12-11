"""Experimental float32 execution trace of the exact archived Qwen GGUF.
Qwen2 decoder-only prefill, bounded to 1–32 explicit token IDs. No generation loop.
"""
import argparse, hashlib, json
from pathlib import Path
import numpy as np
from gguf import GGUFReader
from gguf.quants import dequantize

SHA="1d9614638d18024d0fbb36575a15f1302a3adf044df10345688ec4f6e1c4ff32"
GROUPS=16
def sha(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda:f.read(8*1024*1024),b""):h.update(chunk)
    return h.hexdigest()
def require(v,msg):
    if not v:raise ValueError(msg)
def bounds(n):return np.arange(GROUPS+1,dtype=int)*n//GROUPS
def rms(x,axis=None):return np.sqrt(np.mean(x.astype(np.float64)**2,axis=axis))
def groupstats(v):
    b=bounds(v.shape[-1]);return [{"start":int(a),"end":int(z),"rms":float(rms(v[a:z])),"mean":float(np.mean(v[a:z],dtype=np.float64)),"zero":int(np.count_nonzero(v[a:z]==0))} for a,z in zip(b[:-1],b[1:])]
def softmax(a):
    e=np.exp(a-np.max(a,axis=-1,keepdims=True));return e/np.sum(e,axis=-1,keepdims=True)
def norm(x,w):return x/np.sqrt(np.mean(x*x,axis=-1,keepdims=True)+np.float32(1e-6))*w
def rotate(x):
    # Qwen2 uses split-half (NeoX) rotary layout. Position starts at zero.
    d=x.shape[-1];freq=1e6**(-np.arange(0,d,2,dtype=np.float32)/d)
    angle=np.arange(x.shape[0],dtype=np.float32)[:,None,None]*freq[None,None,:]
    a,b=np.split(x,2,axis=-1);c,s=np.cos(angle),np.sin(angle)
    return np.concatenate([a*c-b*s,b*c+a*s],axis=-1)
def silu(x):return x/(1+np.exp(-np.clip(x,-80,80)))
def contribution(w,x):
    # For each output/input group, RMS and signed mean of partial dot products.
    # Bias is separate. Summing all input-group vectors reconstructs Wx.
    ib,ob=bounds(w.shape[1]),bounds(w.shape[0]);parts=np.stack([w[:,a:z]@x[a:z] for a,z in zip(ib[:-1],ib[1:])],axis=1)
    reconstructed=parts.sum(axis=1);expected=w@x
    err=float(np.max(np.abs(reconstructed-expected)))
    require(np.allclose(reconstructed,expected,rtol=2e-4,atol=5e-4),"group decomposition mismatch")
    return {"inputBounds":ib.tolist(),"outputBounds":ob.tolist(),"rms":[rms(parts[a:z],axis=0).tolist() for a,z in zip(ob[:-1],ob[1:])],"mean":[parts[a:z].mean(axis=0,dtype=np.float64).tolist() for a,z in zip(ob[:-1],ob[1:])],"reconstructionMaxError":err}

def trace(model,ids,focus,out,overlay=None,*,key_positions=None,capture_block11=False):
    require(sha(model)==SHA,"source hash mismatch")
    reader=GGUFReader(str(model));ts={t.name:t for t in reader.tensors}
    require(len(ts)==291,"tensor count");require(1<=len(ids)<=32 and all(type(i) is int and 0<=i<151936 for i in ids),"token IDs");require(0<=focus<len(ids),"focus token")
    require(not out.exists(),"output directory already exists")
    edits=[];overlay_hash=None;affected=0;applied=[]
    if overlay is not None:
        from qwen_overlay import validate
        encoded=json.dumps(overlay,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
        require(len(encoded)<=65536,"overlay size")
        edits,affected=validate(overlay,ts,SHA);overlay_hash=hashlib.sha256(encoded).hexdigest()
    scoped=key_positions is not None
    if scoped:
        require(isinstance(key_positions,list) and all(type(j) is int and 0<=j<len(ids) for j in key_positions) and key_positions==sorted(set(key_positions)),"key position scope")
        require(len(edits)==1 and edits[0][0]=="blk.11.attn_k.weight","position scope supports one block-11 key tile only")
    require(type(capture_block11) is bool,"capture flag")
    unedited={};detail={}
    by_tensor={}
    for edit in edits:by_tensor.setdefault(edit[0],[]).append(edit)
    stages=[];raw={};checks=0
    def tensor(name,shape):
        t=ts[name];require(tuple(int(x) for x in reversed(t.shape))==shape,"shape "+name)
        w=np.asarray(dequantize(t.data,t.tensor_type),dtype=np.float32).reshape(shape)
        if name in by_tensor:
            if scoped:unedited[name]=w.copy()
            w=w.copy() # never mutate the memory-mapped source or shared decoder storage
            for _,i,j,(r0,r1,c0,c1),factor in by_tensor[name]:
                target=w[r0:r1,c0:c1];before=target.copy();target*=np.float32(factor)
                require(np.isfinite(target).all(),"nonfinite overlay")
                applied.append({"tensor":name,"tile":[i,j],"range":[r0,r1,c0,c1],"factor":factor,"scalarCount":int(target.size),"changedScalars":int(np.count_nonzero(target!=before)),"originalSha256":hashlib.sha256(before.astype("<f4").tobytes()).hexdigest(),"replacementSha256":hashlib.sha256(target.astype("<f4").tobytes()).hexdigest()})
        return w
    def record(block,name,x,parents=(),extra=None):
        nonlocal checks
        require(x.ndim==2 and x.shape[0]==len(ids) and np.isfinite(x).all(),"invalid stage "+name)
        key=f"{block}:{name}";raw[key]=x[focus].copy();v=x[focus]
        stage={"id":key,"block":block,"name":name,"parents":list(parents),"width":int(v.size),"rms":float(rms(v)),"groups":groupstats(v),"tokenRms":rms(x,axis=1).tolist()}
        if extra:stage.update(extra)
        stages.append(stage);checks+=1;return key
    emb=ts["token_embd.weight"]
    x=np.stack([np.asarray(dequantize(emb.data[i:i+1],emb.tensor_type),dtype=np.float32).reshape(896) for i in ids]);prev=record(-1,"embedding",x)
    for i in range(24):
        p=f"blk.{i}."
        def lin(kind,z,parent,n,m,bias=False):
            name=p+kind+".weight";w=tensor(name,(n,m));v=z@w.T
            if scoped and name in unedited:
                original=unedited.pop(name)
                if len(key_positions)!=len(ids):
                    original_v=z@original.T
                    keep=np.ones(len(ids),dtype=bool);keep[key_positions]=False;v[keep]=original_v[keep]
                if focus not in key_positions:w=original
            c=contribution(w,z[focus]);meta={"tensor":name,"contribution":c}
            if bias:
                b=tensor(p+kind+".bias",(n,));v+=b;meta["biasGroups"]=groupstats(b)
            key=record(i,kind,v,[parent],meta);return v,key
        z=norm(x,tensor(p+"attn_norm.weight",(896,)));zn=record(i,"attn_norm",z,[prev])
        q,qi=lin("attn_q",z,zn,896,896,True);k,ki=lin("attn_k",z,zn,128,896,True);v,vi=lin("attn_v",z,zn,128,896,True)
        qr=rotate(q.reshape(-1,14,64));kr=rotate(k.reshape(-1,2,64))
        qrid=record(i,"q_rope",qr.reshape(-1,896),[qi]);krid=record(i,"k_rope",kr.reshape(-1,128),[ki])
        if capture_block11 and i==11:
            detail.update({"attn_norm":z.copy(),"query":q.copy(),"key":k.copy(),"value":v.copy(),"query_rope":qr.copy(),"key_rope":kr.copy()})
        kr=np.repeat(kr,7,axis=1);vv=np.repeat(v.reshape(-1,2,64),7,axis=1)
        scores=np.einsum("thd,shd->hts",qr,kr)/np.float32(8)
        mask=np.triu(np.ones((len(ids),len(ids)),dtype=bool),1);scores[:,mask]=-np.inf
        prob=softmax(scores);require(np.allclose(prob.sum(axis=-1),1,atol=1e-6) and np.all(prob[:,mask]==0),"causal attention invariant");checks+=1
        ctx=np.einsum("hts,shd->thd",prob,vv).reshape(-1,896)
        if capture_block11 and i==11:detail.update({"attention":prob.copy(),"context":ctx.copy()})
        ci=record(i,"attention_context",ctx,[qrid,krid,vi],{"attention":prob[:,focus,:].tolist(),"queryPosition":focus})
        a,ai=lin("attn_output",ctx,ci,896,896)
        y=x+a;ri=record(i,"attention_residual",y,[prev,ai],{"residualDeltaRms":float(rms(a[focus]))})
        z=norm(y,tensor(p+"ffn_norm.weight",(896,)));zi=record(i,"ffn_norm",z,[ri])
        g,gi=lin("ffn_gate",z,zi,4864,896);u,ui=lin("ffn_up",z,zi,4864,896)
        m=silu(g)*u;mi=record(i,"swiglu",m,[gi,ui])
        d,di=lin("ffn_down",m,mi,896,4864)
        x=y+d;prev=record(i,"block_output",x,[ri,di],{"residualDeltaRms":float(rms(d[focus]))})
        print("TRACED_BLOCK",i,"rms",stages[-1]["rms"],flush=True)
    z=norm(x,tensor("output_norm.weight",(896,)));end=record(24,"output_norm",z,[prev])
    # Read the output projection in row chunks; retain full logits for focused token.
    t=ts["output.weight"];logits=np.empty(151936,dtype=np.float32)
    for a in range(0,len(logits),512):
        b=min(a+512,len(logits));w=np.asarray(dequantize(t.data[a:b],t.tensor_type),dtype=np.float32).reshape(b-a,896);logits[a:b]=w@z[focus]
    require(np.isfinite(logits).all(),"nonfinite logits");top=np.argsort(logits)[-20:][::-1]
    raw["24:logits"]=logits;checks+=1
    stages.append({"id":"24:logits","block":24,"name":"logits","parents":[end],"width":len(logits),"rms":float(rms(logits)),"groups":groupstats(logits),"topTokens":[{"id":int(i),"logit":float(logits[i])} for i in top]})
    require(len(applied)==len(edits) and sum(x["scalarCount"] for x in applied)==affected,"overlay execution coverage")
    require(sha(model)==SHA,"source changed");out.mkdir(parents=True,exist_ok=False)
    np.savez_compressed(out/"activations.npz",**raw)
    report={"schema":"qwen.pulse-trace@1","modelSha256":SHA,"tokenIds":ids,"focusToken":focus,"stages":stages,"checks":checks,"intervention":{"overlaySha256":overlay_hash,"affectedScalars":affected,"applied":applied},"activationArchiveSha256":sha(out/"activations.npz"),"scope":"Independent float32 dequantized Qwen2 prefill, selected token stage activations, causal attention and grouped linear contributions. Not yet compared against an independent inference runtime. Stage sequence is pedagogical execution order, not physical timing."}
    if scoped:report["keyPositionScope"]={"schema":"qwen.key-position-scope@1","tensor":"blk.11.attn_k.weight","positions":key_positions,"focusUsesEditedWeights":focus in key_positions,"scope":"Experimental per-position substitution of the modified linear projection; not a globally edited model."}
    if capture_block11:
        require(len(detail)==8 and all(np.isfinite(x).all() for x in detail.values()),"block 11 capture")
        np.savez_compressed(out/"block11.npz",**detail)
        report["block11ArchiveSha256"]=sha(out/"block11.npz")
    (out/"trace.json").write_text(json.dumps(report,separators=(",",":"),allow_nan=False))
    print("TRACE_COMPLETE",len(stages),checks,"top",report["stages"][-1]["topTokens"][:3],flush=True)
    return report

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("model",type=Path);p.add_argument("output",type=Path);p.add_argument("--tokens",nargs="+",type=int,default=[40,318,264]);p.add_argument("--focus",type=int,default=2);a=p.parse_args();trace(a.model,a.tokens,a.focus,a.output)
