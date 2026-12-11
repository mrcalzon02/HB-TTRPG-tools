"""Strict, source-pinned Qwen2 and Llama-family decoder adapters.
New neutral trace schema; existing qualified Qwen paths are unchanged.
"""
import argparse,hashlib,json,math,platform,time
from pathlib import Path
import numpy as np
from gguf import GGUFReader
from gguf.quants import dequantize
from qwen_pulse_trace import contribution,groupstats,rms,softmax,silu
from qwen_pulse_compare import sha,require,metrics,distribution
from qwen_intervention_study import write

QWEN="1d9614638d18024d0fbb36575a15f1302a3adf044df10345688ec4f6e1c4ff32"
SMOL="ed5fa30c487b282ec156c29062f1222e5c20875a944ac98289dbd242e947f747"
QWEN15="cc324af070c2ecbfd324a30884d2f951a7ff756aba85cb811a6ec436933bb046"
QWEN3="724fb256bec1ff062b2f65e4569e871ad2e95ab2a3989723d1769c54294730b7"
SPECS={
 QWEN15:{"id":"qwen2.5-coder-1.5b-instruct-q4_k_m","architecture":"qwen2","blocks":28,"hidden":1536,"heads":12,"kvHeads":2,"ffn":8960,"vocab":151936,"headDim":128,"epsilon":1e-6,"theta":1e6,"rope":"split-half","qkvBias":True,"tied":True},
 QWEN3:{"id":"qwen2.5-coder-3b-instruct-q4_k_m","architecture":"qwen2","blocks":36,"hidden":2048,"heads":16,"kvHeads":2,"ffn":11008,"vocab":151936,"headDim":128,"epsilon":1e-6,"theta":1e6,"rope":"split-half","qkvBias":True,"tied":True},
 QWEN:{"id":"qwen2.5-coder-0.5b-instruct-q4_k_m","architecture":"qwen2","blocks":24,"hidden":896,"heads":14,"kvHeads":2,"ffn":4864,"vocab":151936,"headDim":64,"epsilon":1e-6,"theta":1e6,"rope":"split-half","qkvBias":True,"tied":False},
 SMOL:{"id":"smollm2-135m-instruct-q4_k_m","architecture":"llama","blocks":30,"hidden":576,"heads":9,"kvHeads":3,"ffn":1536,"vocab":49152,"headDim":64,"epsilon":1e-5,"theta":100000.,"rope":"interleaved","qkvBias":False,"tied":True}
}
LIMITS={"maxAbsoluteLogitError":0.5,"logitRmsError":0.1,"minCosine":0.999,"minTop10Overlap":8,"requireArgmaxAgreement":True}
def shape(t):return tuple(int(x) for x in reversed(t.shape))
def scalar(reader,key):
    require(key in reader.fields,"missing metadata "+key)
    v=reader.fields[key].contents()
    if hasattr(v,"item"):v=v.item()
    return v
def open_adapter(model):
    h=sha(model);require(h in SPECS,"unsupported model identity")
    spec=SPECS[h];a=spec["architecture"];H=spec["hidden"];D=spec["headDim"];K=spec["kvHeads"]*D;F=spec["ffn"];V=spec["vocab"]
    reader=GGUFReader(str(model));ts={t.name:t for t in reader.tensors};require(len(ts)==len(reader.tensors),"duplicate tensor names")
    require(scalar(reader,"general.architecture")==a,"architecture metadata")
    for key,val in [("block_count",spec["blocks"]),("embedding_length",H),("attention.head_count",spec["heads"]),("attention.head_count_kv",spec["kvHeads"]),("feed_forward_length",F)]:
        require(scalar(reader,a+"."+key)==val,"metadata mismatch "+key)
    for key,val in [("attention.layer_norm_rms_epsilon",spec["epsilon"]),("rope.freq_base",spec["theta"])]:
        require(math.isclose(float(scalar(reader,a+"."+key)),val,rel_tol=1e-6),"metadata mismatch "+key)
    if a+".rope.dimension_count" in reader.fields:require(scalar(reader,a+".rope.dimension_count")==D,"partial rotary unsupported")
    expected={"token_embd.weight":(V,H),"output_norm.weight":(H,)}
    # A tied file can omit the output tensor; if stored explicitly, validate
    # its shape and use the actual stored output tensor, never duplicate counts.
    output="output.weight" if "output.weight" in ts else "token_embd.weight"
    require(spec["tied"] or output=="output.weight","untied output missing")
    if output=="output.weight":expected[output]=(V,H)
    for i in range(spec["blocks"]):
        p=f"blk.{i}."
        for role,s in [("attn_norm",(H,)),("attn_q",(H,H)),("attn_k",(K,H)),("attn_v",(K,H)),("attn_output",(H,H)),("ffn_norm",(H,)),("ffn_gate",(F,H)),("ffn_up",(F,H)),("ffn_down",(H,F))]:expected[p+role+".weight"]=s
        if spec["qkvBias"]:
            for role,n in [("attn_q",H),("attn_k",K),("attn_v",K)]:expected[p+role+".bias"]=(n,)
    require(set(ts)==set(expected),"unsupported extra/missing tensors: "+str(sorted(set(ts)^set(expected))[:16]))
    require(all(shape(ts[k])==v for k,v in expected.items()),"tensor shape mismatch")
    return h,spec,reader,ts,output
def rotate(x,spec):
    d=spec["headDim"];freq=spec["theta"]**(-np.arange(0,d,2,dtype=np.float32)/d)
    angle=np.arange(x.shape[0],dtype=np.float32)[:,None,None]*freq[None,None,:];c,s=np.cos(angle),np.sin(angle)
    if spec["rope"]=="split-half":
        a,b=np.split(x,2,axis=-1);return np.concatenate([a*c-b*s,b*c+a*s],axis=-1)
    a,b=x[...,0::2],x[...,1::2];out=np.empty_like(x);out[...,0::2]=a*c-b*s;out[...,1::2]=b*c+a*s;return out
def chunk_projection(t,x,focus,row_chunk):
    """Bound decoded matrix scratch; preserve complete partial group vectors."""
    nr,nc=shape(t);require(x.shape[1]==nc and type(row_chunk) is int and 64<=row_chunk<=512,"row chunk")
    ib=np.arange(17)*nc//16;ob=np.arange(17)*nr//16
    v=np.empty((len(x),nr),dtype=np.float32);parts=np.empty((nr,16),dtype=np.float32);expected=np.empty(nr,dtype=np.float32)
    for a in range(0,nr,row_chunk):
        z=min(a+row_chunk,nr);w=np.asarray(dequantize(t.data[a:z],t.tensor_type),dtype=np.float32).reshape(z-a,nc)
        v[:,a:z]=x@w.T;expected[a:z]=w@x[focus]
        for j,(c,d) in enumerate(zip(ib[:-1],ib[1:])):parts[a:z,j]=w[:,c:d]@x[focus,c:d]
    reconstructed=parts.sum(axis=1);err=float(np.max(np.abs(reconstructed-expected)))
    require(np.allclose(reconstructed,expected,rtol=2e-4,atol=5e-4),"chunk group reconstruction")
    return v,{"inputBounds":ib.tolist(),"outputBounds":ob.tolist(),"rms":[rms(parts[a:z],axis=0).tolist() for a,z in zip(ob[:-1],ob[1:])],"mean":[parts[a:z].mean(axis=0,dtype=np.float64).tolist() for a,z in zip(ob[:-1],ob[1:])],"reconstructionMaxError":err}
def execute(model,ids,focus,out,*,row_chunk=None):
    h,spec,reader,ts,output=open_adapter(model)
    H=spec["hidden"];D=spec["headDim"];Q=spec["heads"];K=spec["kvHeads"];F=spec["ffn"];V=spec["vocab"]
    if row_chunk is None and h in (QWEN15,QWEN3):row_chunk=256
    require(row_chunk is None or type(row_chunk) is int and 64<=row_chunk<=512,"row chunk budget")
    require(Q*D==H and Q%K==0,"head geometry")
    require(1<=len(ids)<=32 and all(type(x) is int and 0<=x<V for x in ids) and type(focus) is int and 0<=focus<len(ids),"tokens/focus")
    require(not out.exists(),"immutable trace output")
    raw={};stages=[]
    def w(n):
        t=ts[n];return np.asarray(dequantize(t.data,t.tensor_type),dtype=np.float32).reshape(shape(t))
    def record(block,name,x,parents=(),extra=None):
        require(x.ndim==2 and x.shape[0]==len(ids) and np.isfinite(x).all(),"stage shape/finiteness")
        v=x[focus].copy();key=f"{block}:{name}";raw[key]=v
        stages.append({"id":key,"block":block,"name":name,"parents":list(parents),"width":v.size,"rms":float(rms(v)),"groups":groupstats(v),"tokenRms":rms(x,axis=1).tolist(),**(extra or {})})
        return key
    def norm(x,n):return x/np.sqrt(np.mean(x*x,axis=-1,keepdims=True)+np.float32(spec["epsilon"]))*w(n)
    e=ts["token_embd.weight"];x=np.stack([np.asarray(dequantize(e.data[i:i+1],e.tensor_type),dtype=np.float32).reshape(H) for i in ids]);prev=record(-1,"embedding",x)
    for i in range(spec["blocks"]):
        p=f"blk.{i}."
        def lin(role,x,parent):
            n=p+role+".weight"
            if row_chunk is None:
                weight=w(n);v=x@weight.T;c=contribution(weight,x[focus])
            else:v,c=chunk_projection(ts[n],x,focus,row_chunk)
            extra={"tensor":n,"contribution":c}
            if p+role+".bias" in ts:
                bias=w(p+role+".bias");v+=bias;extra["biasGroups"]=groupstats(bias)
            return v,record(i,role,v,[parent],extra)
        z=norm(x,p+"attn_norm.weight");zn=record(i,"attn_norm",z,[prev])
        q,qi=lin("attn_q",z,zn);k,ki=lin("attn_k",z,zn);v,vi=lin("attn_v",z,zn)
        qr=rotate(q.reshape(-1,Q,D),spec);kr=rotate(k.reshape(-1,K,D),spec)
        qid=record(i,"q_rope",qr.reshape(-1,H),[qi]);kid=record(i,"k_rope",kr.reshape(-1,K*D),[ki])
        key=np.repeat(kr,Q//K,axis=1);value=np.repeat(v.reshape(-1,K,D),Q//K,axis=1)
        scores=np.einsum("thd,shd->hts",qr,key)/np.float32(math.sqrt(D));mask=np.triu(np.ones((len(ids),len(ids)),dtype=bool),1);scores[:,mask]=-np.inf
        prob=softmax(scores);require(np.allclose(prob.sum(axis=-1),1,atol=1e-6) and np.all(prob[:,mask]==0),"causal attention")
        ctx=np.einsum("hts,shd->thd",prob,value).reshape(-1,H);ci=record(i,"attention_context",ctx,[qid,kid,vi],{"attention":prob[:,focus,:].tolist(),"queryPosition":focus})
        a,ai=lin("attn_output",ctx,ci);y=x+a;ri=record(i,"attention_residual",y,[prev,ai])
        z=norm(y,p+"ffn_norm.weight");zi=record(i,"ffn_norm",z,[ri]);g,gi=lin("ffn_gate",z,zi);u,ui=lin("ffn_up",z,zi)
        m=silu(g)*u;mi=record(i,"swiglu",m,[gi,ui]);d,di=lin("ffn_down",m,mi);x=y+d;prev=record(i,"block_output",x,[ri,di])
    z=norm(x,"output_norm.weight");end=record(spec["blocks"],"output_norm",z,[prev])
    t=ts[output];logits=np.empty(V,dtype=np.float32)
    for a in range(0,V,512):
        b=min(a+512,V);weights=np.asarray(dequantize(t.data[a:b],t.tensor_type),dtype=np.float32).reshape(b-a,H);logits[a:b]=weights@z[focus]
    require(np.isfinite(logits).all(),"finite logits");key=f"{spec['blocks']}:logits";raw[key]=logits;top=np.argsort(logits)[-20:][::-1]
    stages.append({"id":key,"block":spec["blocks"],"name":"logits","parents":[end],"width":V,"rms":float(rms(logits)),"groups":groupstats(logits),"tensor":output,"topTokens":[{"id":int(i),"logit":float(logits[i])} for i in top]})
    require(len(stages)==15*spec["blocks"]+3 and sha(model)==h,"stage/source integrity")
    out.mkdir(parents=True,exist_ok=False);np.savez_compressed(out/"activations.npz",**raw)
    report={"schema":"neural.decoder-trace@1","modelSha256":h,"adapter":spec,"tokenIds":ids,"focusToken":focus,"storedTensorCount":len(ts),"storedScalars":sum(int(t.n_elements) for t in ts.values()),"outputTensor":output,"projectionRowChunk":row_chunk,"stages":stages,"activationArchiveSha256":sha(out/"activations.npz"),"scope":"Source-pinned dequantized float32 prefill. Focus-position activations, grouped linear contributions, actual attention; explicit adapter only. Independent verification is a separate receipt."}
    write(out/"trace.json",report);return report,logits
def qualify(model,out,*,row_chunk=None):
    import llama_cpp
    from llama_cpp import Llama
    h=sha(model);require(h in SPECS and not out.exists(),"source or output")
    out.mkdir(parents=True,exist_ok=False)
    llm=Llama(model_path=str(model),n_ctx=128,n_batch=32,n_threads=2,n_threads_batch=2,n_gpu_layers=0,logits_all=True,verbose=False,seed=0)
    rows=[]
    for i,prompt in enumerate(["1+1=","1+2=","The cat sat"]):
        ids=llm.tokenize(prompt.encode(),add_bos=False,special=False);require(1<=len(ids)<=32,"token budget")
        trace,actual=execute(model,ids,len(ids)-1,out/f"case-{i}",row_chunk=row_chunk)
        llm.reset();llm.eval(ids);ref=np.asarray(llm.scores[len(ids)-1],dtype=np.float64).copy();require(ref.shape==actual.shape and np.isfinite(ref).all(),"reference shape")
        m=metrics(ref,actual.astype(np.float64));d=distribution(ref,actual.astype(np.float64));overlap=len(set(np.argsort(ref)[-10:])&set(np.argsort(actual)[-10:]))
        checks={"max":m["deltaMax"]<=.5,"rms":m["deltaRms"]<=.1,"cosine":m["cosine"] is not None and m["cosine"]>=.999,"top10":overlap>=8,"argmax":d["sameArgmax"]}
        np.savez_compressed(out/f"case-{i}"/"reference.npz",reference=ref.astype(np.float32),trace=actual)
        row={"prompt":prompt,"tokens":ids,"stages":len(trace["stages"]),"storedTensors":trace["storedTensorCount"],"storedScalars":trace["storedScalars"],"outputTensor":trace["outputTensor"],"metrics":m,"distribution":d,"top10Overlap":overlap,"checks":checks,"passes":all(checks.values()),"traceSha256":sha(out/f"case-{i}"/"trace.json"),"referenceSha256":sha(out/f"case-{i}"/"reference.npz")}
        rows.append(row);print("ADAPTER_CASE",json.dumps(row),flush=True)
    report={"schema":"neural.decoder-fidelity@1","modelSha256":h,"adapter":SPECS[h],"reference":{"runtime":"llama-cpp-python","version":llama_cpp.__version__,"platform":platform.platform(),"tokenization":"reference tokenizer, explicit IDs, no BOS"},"limits":LIMITS,"cases":rows,"passed":all(r["passes"] for r in rows),"scope":"Three limited source-specific fixtures, original quantized model, not general architecture support."}
    write(out/"fidelity.json",report);print("ADAPTER_FIDELITY",json.dumps({"adapter":SPECS[h]["id"],"passed":report["passed"],"cases":len(rows),"passedCases":sum(r["passes"] for r in rows)}),flush=True);return report
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("model",type=Path);p.add_argument("output",type=Path);p.add_argument("--tokens",nargs="+",type=int);p.add_argument("--qualify",action="store_true");p.add_argument("--row-chunk",type=int);a=p.parse_args()
    if a.qualify:raise SystemExit(0 if qualify(a.model,a.output,row_chunk=a.row_chunk)["passed"] else 2)
    require(a.tokens,"explicit token IDs required");execute(a.model,a.tokens,len(a.tokens)-1,a.output,row_chunk=a.row_chunk)
