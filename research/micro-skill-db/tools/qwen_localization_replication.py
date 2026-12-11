"""Frozen follow-up of the verified localization candidate, not a new discovery search."""
import argparse,hashlib,json,time
from pathlib import Path
import numpy as np
from tokenizers import Tokenizer
from qwen_pulse_trace import trace,SHA
from qwen_pulse_compare import read_pulse,compare,sha,require
from qwen_intervention_study import write,canonical
from qwen_intervention_campaign import score
from qwen_localization_study import overlay

# Disjoint from all earlier discovery, campaign and localization dose prompts.
CASES=[("add-a","3+1=","4","addition"),("add-b","1+3=","4","addition"),("add-c","2+4=","6","addition"),("sub-a","3-1=","2","subtraction"),("sub-b","4-2=","2","subtraction"),("sub-c","5-2=","3","subtraction")]
TARGET={"tensor":"blk.11.attn_k.weight","tile":[39,37],"range":[124,128,828,851],"scalars":92}
CONTROL={"tensor":"blk.11.attn_k.weight","tile":[29,37],"range":[92,96,828,851],"scalars":92}
def run(model,tokenizer,evidence,out):
    require(sha(model)==SHA and not out.exists(),"source identity or existing output")
    prior=json.loads(evidence.read_text());require(prior.get("schema")=="qwen.localization-study@1" and prior.get("modelSha256")==SHA and prior.get("controlsExact") is True and prior.get("traces")==18,"prior study identity")
    for key,region in [("target",TARGET),("control",CONTROL)]:
        require(all(prior[key].get(k)==v for k,v in region.items()),"frozen region mismatch")
    tok=Tokenizer.from_file(str(tokenizer))
    cases=[]
    for name,prompt,expected,group in CASES:
        ids=tok.encode(prompt,add_special_tokens=False).ids;e=tok.encode(expected,add_special_tokens=False).ids
        require(len(ids)==4 and len(e)==1 and ids[-1]==28 and all(0<=v<151936 for v in ids+e),"fixture tokenization")
        cases.append({"id":name,"prompt":prompt,"tokens":ids,"expected":e[0],"group":group})
    # Factor -1 was chosen from earlier exploratory dose results. This choice is
    # frozen before new cases execute; no further factor/target search.
    arms=[("baseline",None),("sham",overlay(TARGET,1)),("target",overlay(TARGET,-1)),("control",overlay(CONTROL,-1)),("restored",None)]
    out.mkdir(parents=True,exist_ok=False);start=time.monotonic()
    write(out/"plan.json",{"schema":"qwen.localization-replication-plan@1","modelSha256":SHA,"priorStudySha256":sha(evidence),"tokenizerSha256":sha(tokenizer),"cases":cases,"target":TARGET,"control":CONTROL,"factor":-1,"factorSelection":"frozen from preceding exploratory dose result; no new data used","arms":[{"id":n,"overlay":p} for n,p in arms],"maxTraces":30,"scope":"New addition and subtraction examples, descriptive transfer test, not statistical significance or proof of arithmetic skill."})
    results=[]
    for c in cases:
        d=out/c["id"];d.mkdir();rows=[]
        for name,p in arms:
            path=d/name;t=trace(model,c["tokens"],3,path,overlay=p)
            if p:write(d/(name+"-overlay.json"),p)
            _,v,prov=read_pulse(path)
            if name=="baseline":baseline=v
            require(t["tokenIds"]==c["tokens"] and t["focusToken"]==3,"case alignment")
            applied=t["intervention"]
            if p:require(applied["overlaySha256"]==hashlib.sha256(canonical(p)).hexdigest() and applied["affectedScalars"]==92,"overlay identity")
            else:require(not applied["applied"] and applied["affectedScalars"]==0,"unexpected edit")
            if name in ("baseline","sham","restored"):
                require(all(np.array_equal(v[k],baseline[k]) for k in baseline),"control exactness")
                require(all(e["changedScalars"]==0 for e in applied["applied"]),"control altered weights")
            else:require(sum(e["changedScalars"] for e in applied["applied"])>0,"no actual changed weights")
            diff=compare(d/"baseline",path);cp=d/(name+"-comparison.json");write(cp,diff)
            a=score(v["24:logits"],c["expected"]);b=score(baseline["24:logits"],c["expected"])
            row={"arm":name,**a,"deltaExpectedProbability":a["expectedProbability"]-b["expectedProbability"],"jsNats":diff["output"]["jensenShannonNats"],"firstDivergence":diff["firstRecordedDivergence"],"trace":prov,"comparisonSha256":sha(cp),"intervention":applied}
            rows.append(row);print("REPLICATION_CASE",json.dumps({"case":c["id"],"group":c["group"],**{k:row[k] for k in ("arm","chosen","correct","expectedRank","deltaExpectedProbability","jsNats")}}),flush=True)
        results.append({"case":c,"arms":rows})
    totals=[]
    for group in ("addition","subtraction","all"):
        subset=[c for c in results if group=="all" or c["case"]["group"]==group]
        arms_by_name={n:[next(x for x in c["arms"] if x["arm"]==n) for c in subset] for n,_ in arms}
        totals.append({"group":group,"cases":len(subset),"arms":[{"arm":n,"correct":sum(x["correct"] for x in rows),"meanDeltaP":float(np.mean([x["deltaExpectedProbability"] for x in rows])),"meanJs":float(np.mean([x["jsNats"] for x in rows]))} for n,rows in arms_by_name.items()],"targetControlMeanContrast":float(np.mean([x["deltaExpectedProbability"]-y["deltaExpectedProbability"] for x,y in zip(arms_by_name["target"],arms_by_name["control"])]))})
    require(sha(model)==SHA,"source changed")
    report={"schema":"qwen.localization-replication@1","modelSha256":SHA,"planSha256":sha(out/"plan.json"),"traces":30,"controlsExact":True,"cases":results,"totals":totals,"wallSeconds":time.monotonic()-start,"scope":"Six new examples; frozen target/control and exploratory selected factor. Subtraction is a neighboring-task control, not proof of specificity. Preserve all positive, negative and null effects."}
    write(out/"replication.json",report);print("REPLICATION_COMPLETE",json.dumps({"traces":30,"totals":totals,"controlsExact":True,"wallSeconds":report["wallSeconds"]}),flush=True)
    return report
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("model",type=Path);p.add_argument("tokenizer",type=Path);p.add_argument("prior_study",type=Path);p.add_argument("output",type=Path);a=p.parse_args();run(a.model,a.tokenizer,a.prior_study,a.output)
