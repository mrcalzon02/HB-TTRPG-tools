"""Paired pulse analysis: descriptive divergence, not causal localization."""
import argparse, hashlib, json, math, tempfile, zipfile
from pathlib import Path
import numpy as np

MODEL_SHA="1d9614638d18024d0fbb36575a15f1302a3adf044df10345688ec4f6e1c4ff32"
def require(v,m):
    if not v:raise ValueError(m)
def sha(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda:f.read(8*1024*1024),b""):h.update(chunk)
    return h.hexdigest()
def read_pulse(d):
    p=d/"trace.json";a=d/"activations.npz"
    require(p.stat().st_size<=32*1024*1024 and a.stat().st_size<=16*1024*1024,"pulse file budget")
    t=json.loads(p.read_text());require(t.get("schema")=="qwen.pulse-trace@1" and t.get("modelSha256")==MODEL_SHA,"pulse identity")
    require(t.get("activationArchiveSha256")==sha(a),"activation archive mismatch")
    stages=t["stages"];ids=t["tokenIds"];focus=t["focusToken"]
    require(1<=len(ids)<=32 and all(type(i) is int and 0<=i<151936 for i in ids) and type(focus) is int and 0<=focus<len(ids),"token alignment")
    require(len(stages)==363 and len({s["id"] for s in stages})==363,"stage count")
    with zipfile.ZipFile(a) as z:
        info=z.infolist();require(len(info)==363 and len({i.filename for i in info})==363 and sum(i.file_size for i in info)<=16*1024*1024,"activation decompression budget")
    vectors={}
    with np.load(a,allow_pickle=False) as f:
        require(set(f.files)=={s["id"] for s in stages},"activation keys")
        for s in stages:
            v=f[s["id"]];require(v.ndim==1 and v.dtype==np.float32 and v.size==s["width"] and 1<=v.size<=151936 and np.isfinite(v).all(),"invalid activation vector")
            vectors[s["id"]]=v.astype(np.float64)
    require(stages[0]["id"]=="-1:embedding" and stages[-1]["id"]=="24:logits","boundary stages")
    return t,vectors,{"traceSha256":sha(p),"activationArchiveSha256":sha(a)}
def metrics(a,b):
    delta=b-a;na=float(np.linalg.norm(a));nb=float(np.linalg.norm(b))
    cosine=float(np.clip(np.dot(a,b)/(na*nb),-1,1)) if na and nb else None
    return {"deltaRms":float(np.sqrt(np.mean(delta*delta))),"deltaMax":float(np.max(np.abs(delta))),"relativeL2":float(np.linalg.norm(delta)/na) if na else None,"cosine":cosine,"normA":na,"normB":nb}
def probs(x):
    e=np.exp(x-np.max(x));return e/e.sum()
def distribution(a,b):
    p,q=probs(a),probs(b);m=(p+q)/2
    def kl(x,y):
        i=x>0;return float(np.sum(x[i]*(np.log(x[i])-np.log(y[i]))))
    js=max(0.,.5*(kl(p,m)+kl(q,m)))
    ai,bi=int(a.argmax()),int(b.argmax())
    return {"argmaxA":ai,"argmaxB":bi,"sameArgmax":ai==bi,"probabilityA_atA":float(p[ai]),"probabilityB_atA":float(q[ai]),"probabilityA_atB":float(p[bi]),"probabilityB_atB":float(q[bi]),"jensenShannonNats":js}
def compare(left,right,threshold=1e-5):
    require(math.isfinite(threshold) and threshold>=0,"threshold")
    a,av,ap=read_pulse(left);b,bv,bp=read_pulse(right)
    require(a["focusToken"]==b["focusToken"] and len(a["tokenIds"])==len(b["tokenIds"]),"equal prefix length and focus position required; do not silently align different positions")
    rows=[];changes=[i for i,(x,y) in enumerate(zip(a["tokenIds"],b["tokenIds"])) if x!=y]
    for x,y in zip(a["stages"],b["stages"]):
        require(all(x[k]==y[k] for k in ("id","name","block","width","parents")),"stage alignment")
        u,v=av[x["id"]],bv[y["id"]];cuts=np.arange(17,dtype=int)*len(u)//16
        row={"id":x["id"],"block":x["block"],"name":x["name"],"metrics":metrics(u,v),"groups":[{"start":int(i),"end":int(j),**metrics(u[i:j],v[i:j])} for i,j in zip(cuts[:-1],cuts[1:])]}
        if "contribution" in x:
            require("contribution" in y,"projection mismatch")
            c,d=x["contribution"],y["contribution"]
            require(c["inputBounds"]==d["inputBounds"] and c["outputBounds"]==d["outputBounds"],"projection bounds mismatch")
            for k in ("rms","mean"):
                m,n=np.array(c[k],dtype=float),np.array(d[k],dtype=float)
                require(m.shape==n.shape==(16,16) and np.isfinite(m).all() and np.isfinite(n).all(),"projection grid")
                row[k+"ContributionDelta"]=(n-m).tolist()
        if "attention" in x:
            m,n=np.asarray(x["attention"],dtype=float),np.asarray(y["attention"],dtype=float)
            require(m.shape==n.shape==(14,len(a["tokenIds"])) and np.isfinite(m).all() and np.isfinite(n).all(),"attention alignment")
            row["attentionDelta"]=(n-m).tolist()
        rows.append(row)
    first=next((r["id"] for r in rows if r["metrics"]["deltaRms"]>threshold),None)
    report={"schema":"qwen.pulse-comparison@1","modelSha256":MODEL_SHA,"left":{**ap,"intervention":a.get("intervention"),**({"keyPositionScope":a["keyPositionScope"]} if "keyPositionScope" in a else {})},"right":{**bp,"intervention":b.get("intervention"),**({"keyPositionScope":b["keyPositionScope"]} if "keyPositionScope" in b else {})},"tokenIdsA":a["tokenIds"],"tokenIdsB":b["tokenIds"],"focusPosition":a["focusToken"],"changedTokenPositions":changes,"thresholdRms":threshold,"firstRecordedDivergence":first,"stages":rows,"output":distribution(av["24:logits"],bv["24:logits"]),"scope":"Same model, aligned position and prefix length; actual vector differences and cosine alignment. Group differences in RMS/mean summaries are not RMS of individual edge differences. Descriptive comparison, not proof of causal necessity or semantic localization."}
    return report
def selftest():
    a=np.array([1.,0.]);b=np.array([0.,1.]);checks=0
    def check(v):
        nonlocal checks
        require(v,"selftest assertion");checks+=1
    check(metrics(a,a)["deltaRms"]==0);check(metrics(a,b)["cosine"]==0);check(metrics(a,-a)["cosine"]==-1);check(metrics(a,2*a)["cosine"]==1);check(metrics(a,2*a)["relativeL2"]==1);check(metrics(np.zeros(2),a)["cosine"] is None);check(metrics(np.zeros(2),a)["relativeL2"] is None)
    check(distribution(a,a)["jensenShannonNats"]==0);check(distribution(a,b)["sameArgmax"] is False);check(0<distribution(a,b)["jensenShannonNats"]<=math.log(2))
    print(json.dumps({"checks":checks}))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("left",type=Path,nargs="?");p.add_argument("right",type=Path,nargs="?");p.add_argument("output",type=Path,nargs="?");p.add_argument("--threshold",type=float,default=1e-5);p.add_argument("--selftest",action="store_true");a=p.parse_args()
    if a.selftest:selftest()
    else:
        require(a.left and a.right and a.output,"left right output required")
        r=compare(a.left,a.right,a.threshold)
        with a.output.open("x") as f:json.dump(r,f,separators=(",",":"),allow_nan=False)
        print(json.dumps({k:r[k] for k in ("changedTokenPositions","firstRecordedDivergence","output")}))
