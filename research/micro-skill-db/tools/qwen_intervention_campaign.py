"""Predeclared multi-input intervention campaign, with energy-matched controls.
Selection uses original weights and baseline input activations, never treatment outcomes.
"""
import argparse, hashlib, json, math, random, time
from pathlib import Path
import numpy as np
from gguf import GGUFReader
from gguf.quants import dequantize
from qwen_pulse_trace import trace, SHA
from qwen_pulse_compare import compare, read_pulse, sha, require, probs
from qwen_intervention_study import tile, write, canonical

CASES=[
 {"id":"discovery-error","tokens":[16,10,17,28],"expected":18,"split":"discovery"},
 {"id":"discovery-correct","tokens":[16,10,16,28],"expected":17,"split":"discovery"},
 {"id":"holdout-reordered","tokens":[17,10,16,28],"expected":18,"split":"holdout"},
 {"id":"holdout-new-sum","tokens":[17,10,17,28],"expected":19,"split":"holdout"},
]
TENSOR="blk.0.attn_q.weight"
TARGET=(0,0)
def score(logits,expected):
    p=probs(logits);return {"chosen":int(np.argmax(logits)),"expectedRank":1+int(np.count_nonzero(logits>logits[expected])),"expectedProbability":float(p[expected]),"correct":int(np.argmax(logits))==expected}
def matching(w,inputs,seed,count=2):
    # Match full selected input-dependent removed contribution vector norms,
    # across discovery cases only, and weight RMS. No treatment is run here.
    require(w.shape==(896,896) and len(inputs)==2 and all(x.shape==(896,) for x in inputs),"matching input shape")
    def features(r,c):
        a,b,x,y=tile(TENSOR,r,c,0)["edits"][0]["range"];v=w[a:b,x:y].astype(np.float64)
        return [float(np.sqrt(np.mean(v*v))),*[float(np.linalg.norm(v@z[x:y])) for z in inputs]]
    target=features(*TARGET);require(all(math.isfinite(v) for v in target),"target features")
    a,b,x,y=tile(TENSOR,*TARGET,0)["edits"][0]["range"]
    candidates=[];rng=random.Random(seed)
    for r in range(40):
        for c in range(40):
            if (r,c)==TARGET:continue
            p,q,u,v=tile(TENSOR,r,c,0)["edits"][0]["range"]
            if (q-p,v-u)!=(b-a,y-x):continue
            f=features(r,c)
            # symmetric scale-invariant log ratios; epsilon recorded.
            dist=float(np.linalg.norm(np.log((np.asarray(f)+1e-12)/(np.asarray(target)+1e-12))))
            candidates.append({"tile":[r,c],"features":f,"distance":dist,"tie":rng.random()})
    candidates.sort(key=lambda x:(x["distance"],x["tie"],x["tile"]))
    require(len(candidates)>=count,"insufficient controls")
    return {"featureNames":["weightRms","discovery-error.removedContributionL2","discovery-correct.removedContributionL2"],"epsilon":1e-12,"target":list(TARGET),"targetFeatures":target,"candidateCount":len(candidates),"controls":[{k:v for k,v in c.items() if k!="tie"} for c in candidates[:count]],"scope":"same tensor and tile dimensions, nearest log-ratio energy; not matched across holdout inputs"}
def campaign(model,out,seed=20261210):
    require(type(seed) is int and 0<=seed<=2**32-1,"seed")
    require(sha(model)==SHA and not out.exists(),"source identity or existing output")
    out.mkdir(parents=True,exist_ok=False)
    plan={"schema":"qwen.intervention-campaign-plan@1","modelSha256":SHA,"cases":CASES,"tensor":TENSOR,"target":list(TARGET),"seed":seed,"arms":["baseline","sham","ablation","inversion","matched-0","matched-1","restored"],"budget":{"cases":4,"armsPerCase":7,"maxTraces":28,"tilesPerOverlay":1},"scope":"fixed target, discovery baselines for control matching, untouched holdout cases for descriptive evaluation; no selection by treatment outcomes"}
    write(out/"plan.json",plan);start=time.monotonic()
    base={}
    for c in CASES[:2]:
        d=out/c["id"];d.mkdir()
        trace(model,c["tokens"],3,d/"baseline")
        base[c["id"]]=read_pulse(d/"baseline")
    reader=GGUFReader(str(model));t=next(t for t in reader.tensors if t.name==TENSOR)
    w=np.asarray(dequantize(t.data,t.tensor_type),dtype=np.float32).reshape(896,896)
    match=matching(w,[base[c["id"]][1]["0:attn_norm"] for c in CASES[:2]],seed)
    del w,reader,t
    write(out/"matching.json",match)
    arms=[("baseline",None),("sham",tile(TENSOR,*TARGET,1)),("ablation",tile(TENSOR,*TARGET,0)),("inversion",tile(TENSOR,*TARGET,-1)),*[(f"matched-{i}",tile(TENSOR,*m["tile"],0)) for i,m in enumerate(match["controls"])],("restored",None)]
    write(out/"arms.json",{"schema":"qwen.intervention-campaign-arms@1","planSha256":sha(out/"plan.json"),"matchingSha256":sha(out/"matching.json"),"arms":[{"id":n,"overlay":p} for n,p in arms]})
    results=[]
    for c in CASES:
        d=out/c["id"];d.mkdir(exist_ok=True);rows=[]
        for name,p in arms:
            path=d/name
            if name=="baseline" and c["id"] in base:pass
            else:trace(model,c["tokens"],3,path,overlay=p)
            if p:write(d/(name+"-overlay.json"),p)
            t,v,prov=read_pulse(path);baseline=read_pulse(d/"baseline") if name=="baseline" else b
            if name=="baseline":b=baseline
            require(t["tokenIds"]==c["tokens"] and t["focusToken"]==3,"case alignment")
            applied=t["intervention"]
            if p:
                require(applied["overlaySha256"]==hashlib.sha256(canonical(p)).hexdigest() and applied["affectedScalars"]==p["affectedScalars"],"overlay coverage")
            else:require(not applied["applied"] and applied["affectedScalars"]==0,"unexpected overlay")
            if name in ("baseline","sham","restored"):
                require(all(np.array_equal(v[k],b[1][k]) for k in v),"control exactness failure")
                require(all(e["changedScalars"]==0 for e in applied["applied"]),"sham changed weights")
            else:require(sum(e["changedScalars"] for e in applied["applied"])>0,"no changed weights")
            diff=compare(d/"baseline",path);write(d/(name+"-comparison.json"),diff)
            s=score(v["24:logits"],c["expected"]);original=score(b[1]["24:logits"],c["expected"])
            row={"arm":name,**s,"deltaExpectedProbability":s["expectedProbability"]-original["expectedProbability"],"jsNats":diff["output"]["jensenShannonNats"],"firstDivergence":diff["firstRecordedDivergence"],"trace":prov,"comparisonSha256":sha(d/(name+"-comparison.json")),"intervention":applied}
            rows.append(row);print("CAMPAIGN_CASE",json.dumps({"case":c["id"],"split":c["split"],**{k:row[k] for k in ("arm","chosen","expectedRank","expectedProbability","deltaExpectedProbability","jsNats","firstDivergence")}}),flush=True)
        results.append({"case":c,"arms":rows})
    require(sha(model)==SHA,"source changed")
    totals=[]
    for split in ("discovery","holdout"):
        subset=[r for r in results if r["case"]["split"]==split]
        for name,_ in arms:
            rows=[next(a for a in r["arms"] if a["arm"]==name) for r in subset]
            totals.append({"split":split,"arm":name,"cases":len(rows),"correct":sum(a["correct"] for a in rows),"meanDeltaExpectedProbability":float(np.mean([a["deltaExpectedProbability"] for a in rows])),"meanJsNats":float(np.mean([a["jsNats"] for a in rows]))})
    report={"schema":"qwen.intervention-campaign@1","modelSha256":SHA,"planSha256":sha(out/"plan.json"),"matchingSha256":sha(out/"matching.json"),"armsSha256":sha(out/"arms.json"),"cases":results,"totals":totals,"controlsExact":True,"traces":28,"wallSeconds":time.monotonic()-start,"scope":"Four prespecified arithmetic completions, two discovery/two holdout. Descriptive paired effects only; tiny nonrepresentative dataset, no significance or general localization claim."}
    write(out/"campaign.json",report);print("CAMPAIGN_COMPLETE",json.dumps({"traces":28,"controlsExact":True,"totals":totals,"wallSeconds":report["wallSeconds"]}),flush=True)
    return report
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("model",type=Path);p.add_argument("output",type=Path);p.add_argument("--seed",type=int,default=20261210);a=p.parse_args();campaign(a.model,a.output,a.seed)
