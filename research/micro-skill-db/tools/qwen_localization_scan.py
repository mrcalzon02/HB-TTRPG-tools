"""Discovery-only numerical localization over every Qwen block projection.
Ranks measured changes in partial linear contributions, not causal importance.
"""
import argparse,hashlib,json,math,time
from pathlib import Path
import numpy as np
from gguf import GGUFReader
from gguf.quants import dequantize
from qwen_pulse_compare import read_pulse,sha,require,MODEL_SHA
from qwen_intervention_study import write,canonical

ROLES=("attn_q","attn_k","attn_v","attn_output","ffn_gate","ffn_up","ffn_down")
FEATURES=["weightRms","contributionNormA","contributionNormB","deltaContributionNorm","relativeDelta"]
def matrix_features(w,a,b,ya,yb,bias):
    nr,nc=w.shape;rb=np.arange(41,dtype=int)*nr//40;cb=np.arange(41,dtype=int)*nc//40
    require(nr>=40 and nc>=40 and a.shape==b.shape==(nc,) and ya.shape==yb.shape==bias.shape==(nr,),"matrix shape")
    f=np.zeros((40,40,5),dtype=np.float64);sums=np.zeros((nr,2),dtype=np.float64);x=np.column_stack((a,b))
    scale=max(float(np.linalg.norm(ya)),float(np.linalg.norm(yb)),1e-12)
    for j,(c,d) in enumerate(zip(cb[:-1],cb[1:])):
        chunk=w[:,c:d].astype(np.float64)
        q=chunk@x[c:d];sums+=q
        sq=np.add.reduceat(np.sum(chunk*chunk,axis=1),rb[:-1])
        f[:,j,0]=np.sqrt(sq/(np.diff(rb)*(d-c)))
        for k in range(2):f[:,j,k+1]=np.sqrt(np.add.reduceat(q[:,k]**2,rb[:-1]))
        f[:,j,3]=np.sqrt(np.add.reduceat((q[:,1]-q[:,0])**2,rb[:-1]))
        f[:,j,4]=f[:,j,3]/scale
    expected=np.column_stack((ya,yb));reconstructed=sums+bias[:,None]
    require(np.allclose(reconstructed,expected,rtol=2e-4,atol=5e-4),"full projection reconstruction")
    require(np.isfinite(f).all(),"nonfinite features")
    return f,rb,cb,scale,float(np.max(np.abs(reconstructed-expected)))
def entry(name,f,rb,cb,i,j):
    bounds=[int(rb[i]),int(rb[i+1]),int(cb[j]),int(cb[j+1])]
    a,b,c,d=bounds
    return {"tensor":name,"tile":[int(i),int(j)],"range":bounds,"scalars":(b-a)*(d-c),**{k:float(f[i,j,z]) for z,k in enumerate(FEATURES)}}
def selftest():
    rng=np.random.default_rng(42);w=rng.normal(size=(83,91)).astype(np.float32)
    a,b=rng.normal(size=(2,91));bias=rng.normal(size=83)
    f,rb,cb,scale,err=matrix_features(w,a,b,w@a+bias,w@b+bias,bias)
    checks=0
    for i,j in [(0,0),(12,7),(39,39),(10,22)]:
        q=w[rb[i]:rb[i+1],cb[j]:cb[j+1]].astype(np.float64)
        u=q@a[cb[j]:cb[j+1]];v=q@b[cb[j]:cb[j+1]]
        expected=[np.sqrt(np.mean(q*q)),np.linalg.norm(u),np.linalg.norm(v),np.linalg.norm(v-u),np.linalg.norm(v-u)/scale]
        require(np.allclose(f[i,j],expected,rtol=1e-12,atol=1e-12),"tile arithmetic");checks+=5
    require(err<1e-10,"full reconstruction");checks+=1
    same,*_=matrix_features(w,a,a,w@a+bias,w@a+bias,bias)
    require(np.all(same[:,:,3:]==0),"identical inputs");checks+=1
    print("LOCALIZATION_SELFTEST",checks,flush=True)
def scan(model,left,right,out):
    require(sha(model)==MODEL_SHA and not out.exists(),"model identity or existing output")
    a,av,ap=read_pulse(left);b,bv,bp=read_pulse(right)
    require(a["tokenIds"]==[16,10,16,28] and b["tokenIds"]==[16,10,17,28] and a["focusToken"]==b["focusToken"]==3,"fixed discovery pair A=1+1=, B=1+2=")
    require(not (a.get("intervention") or {}).get("overlaySha256") and not (b.get("intervention") or {}).get("overlaySha256"),"original discovery traces only")
    out.mkdir(parents=True,exist_ok=False);start=time.monotonic()
    reader=GGUFReader(str(model));ts={t.name:t for t in reader.tensors}
    arrays={};summaries=[];top=[];by_stage={s["id"]:s for s in a["stages"]};by_stage_b={s["id"]:s for s in b["stages"]}
    for block in range(24):
        for role in ROLES:
            sid=f"{block}:{role}";s=by_stage[sid];t=by_stage_b[sid]
            name=f"blk.{block}.{role}.weight";require(s["tensor"]==t["tensor"]==name and s["parents"]==t["parents"] and len(s["parents"])==1,"projection alignment")
            par=s["parents"][0];weight=ts[name];shape=tuple(int(x) for x in reversed(weight.shape))
            w=np.asarray(dequantize(weight.data,weight.tensor_type),dtype=np.float32).reshape(shape)
            bias=np.zeros(shape[0],dtype=np.float64);bn=name[:-7]+".bias"
            if bn in ts:bias=np.asarray(dequantize(ts[bn].data,ts[bn].tensor_type),dtype=np.float32).reshape(-1).astype(np.float64)
            f,rb,cb,scale,err=matrix_features(w,av[par],bv[par],av[sid],bv[sid],bias)
            arrays[name]=f;order=sorted(range(1600),key=lambda k:(-float(f[k//40,k%40,4]),k))[:32]
            best=[entry(name,f,rb,cb,k//40,k%40) for k in order];top.extend(best)
            summaries.append({"tensor":name,"stage":sid,"shape":list(shape),"scalars":int(w.size),"tiles":1600,"normalizer":scale,"reconstructionMaxError":err,"top":best[:5]})
            print("LOCALIZED_MATRIX",name,"max_relative_delta",best[0]["relativeDelta"],"error",err,flush=True)
    top.sort(key=lambda e:(-e["relativeDelta"],e["tensor"],e["tile"]))
    target=top[0];require(target["relativeDelta"]>0,"no nonzero candidate")
    # Match shape and baseline A/B contribution magnitude plus weight energy.
    # Unlike the ranking, matching explicitly excludes the treatment outcomes.
    name=target["tensor"];f=arrays[name];shape=tuple(int(x) for x in reversed(ts[name].shape));rb=np.arange(41)*shape[0]//40;cb=np.arange(41)*shape[1]//40
    r,c=target["tile"];a0,a1,b0,b1=target["range"];candidates=[]
    for i in range(40):
        for j in range(40):
            if (i,j)==(r,c) or rb[i+1]-rb[i]!=a1-a0 or cb[j+1]-cb[j]!=b1-b0:continue
            d=float(np.linalg.norm(np.log((f[i,j,:3]+1e-12)/(f[r,c,:3]+1e-12))))
            candidates.append((d,i,j))
    require(candidates,"no shape-matched control")
    distance,i,j=min(candidates);control={**entry(name,f,rb,cb,i,j),"matchingDistance":distance}
    require(sha(model)==MODEL_SHA,"source changed")
    np.savez_compressed(out/"features.npz",**arrays)
    report={"schema":"qwen.localization-scan@1","modelSha256":MODEL_SHA,"discoveryA":{**ap,"tokens":a["tokenIds"]},"discoveryB":{**bp,"tokens":b["tokenIds"]},"featureNames":FEATURES,"matrixCount":len(summaries),"tiles":len(summaries)*1600,"scalars":sum(x["scalars"] for x in summaries),"featuresSha256":sha(out/"features.npz"),"matrices":summaries,"top32":top[:32],"target":target,"control":control,"matchingEpsilon":1e-12,"ranking":"tile partial contribution delta L2 / max(L2 captured output A, L2 captured output B, 1e-12) within each projection; ties by tensor name then tile coordinate","scope":"All 168 block linear projections, focus position 3 only. Discovery-specific descriptive ranking; not causal, not all model tensors. No holdout activations or treatment outcomes used.","wallSeconds":time.monotonic()-start}
    require(report["matrixCount"]==168 and report["tiles"]==268800,"projection coverage")
    write(out/"localization.json",report);print("LOCALIZATION_COMPLETE",json.dumps({k:report[k] for k in ("matrixCount","tiles","scalars","target","control","wallSeconds")}),flush=True);return report
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("model",type=Path,nargs="?");p.add_argument("left",type=Path,nargs="?");p.add_argument("right",type=Path,nargs="?");p.add_argument("output",type=Path,nargs="?");p.add_argument("--selftest",action="store_true");a=p.parse_args();selftest() if a.selftest else scan(a.model,a.left,a.right,a.output)
