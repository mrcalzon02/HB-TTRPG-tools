"""Discovery-only tile ranking followed by held-out paired dose-response experiments."""
import argparse,hashlib,json,time
from pathlib import Path
import numpy as np
from qwen_localization_scan import scan
from qwen_pulse_trace import trace,SHA
from qwen_pulse_compare import read_pulse,compare,sha,require
from qwen_intervention_study import write,canonical
from qwen_intervention_campaign import score

CASES=[{"id":"holdout-2-plus-3","tokens":[17,10,18,28],"expected":20},{"id":"holdout-3-plus-2","tokens":[18,10,17,28],"expected":20}]
DOSES=[0.5,0,-1]
def overlay(region,factor):
    i,j=region["tile"]
    return {"schema":"qwen.weight-overlay@1","modelSha256":SHA,"affectedScalars":region["scalars"],"edits":[{"tensor":region["tensor"],"row":i,"col":j,"range":region["range"],"factor":factor}]}
def study(model,left,right,out):
    require(sha(model)==SHA and not out.exists(),"source identity or existing output")
    out.mkdir(parents=True,exist_ok=False);start=time.monotonic()
    plan={"schema":"qwen.localization-study-plan@1","modelSha256":SHA,"discovery":{"a":[16,10,16,28],"b":[16,10,17,28],"focus":3},"holdout":CASES,"factors":DOSES,"budget":{"matrices":168,"tiles":268800,"holdoutTraces":18,"maxEditsPerTrace":1},"scope":"Choose target and shape/energy control from original discovery pair only. Apply same factors to target/control on two new arithmetic completions. No adaptive holdout selection."}
    write(out/"plan.json",plan)
    loc=scan(model,left,right,out/"scan");target,control=loc["target"],loc["control"]
    require(target["tensor"]==control["tensor"] and target["scalars"]==control["scalars"] and target["tile"]!=control["tile"],"matched shape identity")
    arms=[("baseline","baseline",None,None),("sham","sham",1,overlay(target,1))]
    for group,region in [("target",target),("control",control)]:
        for index,factor in enumerate(DOSES):arms.append((f"{group}-{index}",group,factor,overlay(region,factor)))
    arms.append(("restored","restored",None,None))
    require(len(arms)==9,"arm budget")
    write(out/"arms.json",{"schema":"qwen.localization-study-arms@1","planSha256":sha(out/"plan.json"),"scanSha256":sha(out/"scan/localization.json"),"arms":[{"id":name,"group":group,"factor":factor,"overlay":p} for name,group,factor,p in arms]})
    results=[]
    for c in CASES:
        d=out/c["id"];d.mkdir();rows=[]
        for name,group,factor,p in arms:
            path=d/name
            t=trace(model,c["tokens"],3,path,overlay=p)
            if p:write(d/(name+"-overlay.json"),p)
            _,v,prov=read_pulse(path)
            if name=="baseline":baseline=v
            require(t["tokenIds"]==c["tokens"] and t["focusToken"]==3,"case alignment")
            a=t["intervention"]
            if p:require(a["overlaySha256"]==hashlib.sha256(canonical(p)).hexdigest() and a["affectedScalars"]==p["affectedScalars"] and len(a["applied"])==1,"overlay identity")
            else:require(not a["applied"] and a["affectedScalars"]==0,"unexpected edit")
            if group in ("baseline","sham","restored"):
                require(all(np.array_equal(v[k],baseline[k]) for k in baseline),"control exactness")
                require(all(e["changedScalars"]==0 for e in a["applied"]),"sham changed")
            else:require(sum(e["changedScalars"] for e in a["applied"])>0,"treatment had no numerical effect")
            diff=compare(d/"baseline",path);cp=d/(name+"-comparison.json");write(cp,diff)
            s=score(v["24:logits"],c["expected"]);base=score(baseline["24:logits"],c["expected"])
            row={"arm":name,"group":group,"factor":factor,**s,"deltaExpectedProbability":s["expectedProbability"]-base["expectedProbability"],"jsNats":diff["output"]["jensenShannonNats"],"firstDivergence":diff["firstRecordedDivergence"],"trace":prov,"comparisonSha256":sha(cp),"intervention":a}
            rows.append(row);print("DOSE_CASE",json.dumps({"case":c["id"],**{k:row[k] for k in ("arm","group","factor","chosen","expectedRank","deltaExpectedProbability","jsNats","firstDivergence")}}),flush=True)
        results.append({"case":c,"arms":rows})
    totals=[]
    for factor in DOSES:
        t=[next(a for a in c["arms"] if a["group"]=="target" and a["factor"]==factor) for c in results]
        n=[next(a for a in c["arms"] if a["group"]=="control" and a["factor"]==factor) for c in results]
        totals.append({"factor":factor,"targetCorrect":sum(a["correct"] for a in t),"controlCorrect":sum(a["correct"] for a in n),"targetMeanDeltaP":float(np.mean([a["deltaExpectedProbability"] for a in t])),"controlMeanDeltaP":float(np.mean([a["deltaExpectedProbability"] for a in n])),"pairedMeanContrast":float(np.mean([a["deltaExpectedProbability"]-b["deltaExpectedProbability"] for a,b in zip(t,n)])),"targetMeanJs":float(np.mean([a["jsNats"] for a in t])),"controlMeanJs":float(np.mean([a["jsNats"] for a in n]))})
    require(sha(model)==SHA,"source changed")
    report={"schema":"qwen.localization-study@1","modelSha256":SHA,"planSha256":sha(out/"plan.json"),"scanSha256":sha(out/"scan/localization.json"),"armsSha256":sha(out/"arms.json"),"target":target,"control":control,"cases":results,"totals":totals,"traces":18,"controlsExact":True,"wallSeconds":time.monotonic()-start,"scope":"Discovery-specific ranking and two prespecified held-out completions. Equal tile size, three dose factors, one energy-matched control. Descriptive contrasts only; no statistical significance, necessity/sufficiency, or skill extraction claim."}
    write(out/"study.json",report);print("DOSE_COMPLETE",json.dumps({k:report[k] for k in ("traces","controlsExact","target","control","totals","wallSeconds")}),flush=True);return report
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("model",type=Path);p.add_argument("left",type=Path);p.add_argument("right",type=Path);p.add_argument("output",type=Path);a=p.parse_args();study(a.model,a.left,a.right,a.output)
