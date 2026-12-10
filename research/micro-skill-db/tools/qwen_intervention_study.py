"""Controlled, immutable weight intervention study on the qualified Qwen specimen.
The same prompt, model, token position and engine are used in every arm.
"""
import argparse,hashlib,json,random
from pathlib import Path
from qwen_pulse_trace import trace,SHA
from qwen_pulse_compare import compare,sha,require

def canonical(p):return json.dumps(p,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def write(p,obj):
    with p.open("x") as f:json.dump(obj,f,indent=2,allow_nan=False)
def tile(name,r,c,factor):
    # All candidate tiles for the predeclared 896-by-896 query projection.
    bounds=[r*896//40,(r+1)*896//40,c*896//40,(c+1)*896//40]
    a,b,x,y=bounds
    return {"schema":"qwen.weight-overlay@1","modelSha256":SHA,"affectedScalars":(b-a)*(y-x),"edits":[{"tensor":name,"row":r,"col":c,"range":bounds,"factor":factor}]}
def study(model,out,ids,expected_token,seed):
    require(sha(model)==SHA,"model identity")
    require(type(seed) is int and 0<=seed<=2**32-1,"seed")
    require(1<=len(ids)<=32 and all(type(i) is int and 0<=i<151936 for i in ids),"tokens")
    require(type(expected_token) is int and 0<=expected_token<151936,"expected token")
    require(not out.exists(),"immutable study output")
    out.mkdir(parents=True,exist_ok=False)
    # Fixed target, not chosen after observing a favorable effect. Random control
    # matches tensor, tile dimensions and scalar budget, but not weight energy.
    name="blk.0.attn_q.weight";target=tile(name,0,0,0);r0,r1,c0,c1=target["edits"][0]["range"]
    choices=[(r,c) for r in range(40) for c in range(40) if (r,c)!=(0,0) and ((r+1)*896//40-r*896//40)==r1-r0 and ((c+1)*896//40-c*896//40)==c1-c0]
    rr,cc=random.Random(seed).choice(choices)
    arms=[("baseline",None),("sham",tile(name,0,0,1)),("ablation",target),("inversion",tile(name,0,0,-1)),("random-control",tile(name,rr,cc,0)),("restored",None)]
    plan={"schema":"qwen.intervention-plan@1","modelSha256":SHA,"tokens":ids,"focus":len(ids)-1,"expectedToken":expected_token,"randomSeed":seed,"targetSelection":"fixed block-0 query tile [0,0], exploratory not task-specific","controlMatching":"same matrix and tile shape/scalar count; not matched by norm or activation","arms":[{"name":n,"overlay":p} for n,p in arms]}
    write(out/"plan.json",plan);reports=[]
    for n,p in arms:
        if p is not None:write(out/(n+"-overlay.json"),p)
        t=trace(model,ids,len(ids)-1,out/n,overlay=p)
        d=compare(out/"baseline",out/n);write(out/(n+"-comparison.json"),d)
        # Full captured logits, not the top-k subset, used for expected-token score.
        import numpy as np
        with np.load(out/n/"activations.npz",allow_pickle=False) as f:
            l=f["24:logits"].astype(np.float64);z=np.exp(l-l.max());prob=float(z[expected_token]/z.sum());rank=int(1+np.count_nonzero(l>l[expected_token]))
        applied=t["intervention"];chosen=t["stages"][-1]["topTokens"][0]["id"]
        if p is None:require(applied["affectedScalars"]==0 and not applied["applied"],"unexpected intervention")
        else:require(applied["overlaySha256"]==hashlib.sha256(canonical(p)).hexdigest() and applied["affectedScalars"]==p["affectedScalars"],"overlay receipt mismatch")
        if n in ("baseline","sham","restored"):
            require(d["firstRecordedDivergence"] is None and all(s["metrics"]["deltaRms"]==0 for s in d["stages"]) and d["output"]["jensenShannonNats"]==0,"baseline/sham/restoration mismatch")
            require(all(e["changedScalars"]==0 for e in applied["applied"]),"sham modified weights")
        else:require(sum(e["changedScalars"] for e in applied["applied"])>0,"intervention did not change stored values")
        row={"arm":n,"traceSha256":sha(out/n/"trace.json"),"activationArchiveSha256":t["activationArchiveSha256"],"overlay":applied,"firstRecordedDivergence":d["firstRecordedDivergence"],"output":d["output"],"chosenToken":chosen,"expectedTokenRank":rank,"expectedTokenProbability":prob,"correctTop1":chosen==expected_token}
        reports.append(row);print("INTERVENTION_ARM",json.dumps(row,separators=(",",":")),flush=True)
    require(sha(model)==SHA,"source changed")
    report={"schema":"qwen.intervention-study@1","planSha256":sha(out/"plan.json"),"modelSha256":SHA,"arms":reports,"baselineShamRestoredExact":True,"scope":"Single exploratory prompt, fixed target and shape-matched random control. Actual runtime changes in isolated dequantized matrices; not a merged GGUF, task-specific localization or a general causal conclusion."}
    write(out/"study.json",report);return report
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("model",type=Path);p.add_argument("output",type=Path);p.add_argument("--tokens",type=int,nargs="+",default=[16,10,17,28]);p.add_argument("--expected-token",type=int,default=18);p.add_argument("--seed",type=int,default=20261210);a=p.parse_args();study(a.model,a.output,a.tokens,a.expected_token,a.seed)
