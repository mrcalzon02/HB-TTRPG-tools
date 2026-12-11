"""Frozen operator-paired study: same operands, one operator-token change.
No new localization or treatment selection. Separate study from prior replication.
"""
import argparse,json,hashlib,time
from pathlib import Path
import numpy as np
from tokenizers import Tokenizer
from qwen_pulse_trace import trace,SHA
from qwen_pulse_compare import read_pulse,compare,sha,require
from qwen_intervention_study import write,canonical
from qwen_intervention_campaign import score
from qwen_localization_study import overlay
from qwen_localization_replication import TARGET,CONTROL
from qwen_localization_audit import margin

PAIRS=[(4,1),(5,1),(5,3),(6,2)]
def run(model,tokenizer,dose,replication,out):
    require(sha(model)==SHA and not out.exists(),"source identity or existing output")
    prior=json.loads(dose.read_text());rep=json.loads(replication.read_text());rp=replication.parent/"plan.json";plan=json.loads(rp.read_text())
    require(prior["schema"]=="qwen.localization-study@1" and prior["modelSha256"]==SHA and prior["controlsExact"] is True,"prior dose identity")
    require(rep["schema"]=="qwen.localization-replication@1" and rep["modelSha256"]==SHA and rep["controlsExact"] is True and rep["planSha256"]==sha(rp) and plan["priorStudySha256"]==sha(dose),"replication provenance")
    require(all(all(prior[k].get(x)==v for x,v in region.items()) and plan[k]==region for k,region in [("target",TARGET),("control",CONTROL)]),"frozen target and control")
    tok=Tokenizer.from_file(str(tokenizer));cases=[];old={tuple(c["case"]["tokens"]) for c in prior["cases"]+rep["cases"]}
    old.update([(16,10,16,28),(16,10,17,28),(17,10,16,28),(17,10,17,28)])
    for a,b in PAIRS:
        pair=f"{a}-{b}";local=[]
        for op,group,answer in [("+","addition",a+b),("-","subtraction",a-b)]:
            prompt=f"{a}{op}{b}=";ids=tok.encode(prompt,add_special_tokens=False).ids;expected=tok.encode(str(answer),add_special_tokens=False).ids
            require(len(ids)==4 and len(expected)==1 and tuple(ids) not in old and ids[-1]==28,"novel aligned fixture")
            local.append({"id":pair+"-"+group,"pair":pair,"group":group,"operands":[a,b],"prompt":prompt,"tokens":ids,"expected":expected[0],"expectedText":str(answer)})
        require([i for i,(a,b) in enumerate(zip(local[0]["tokens"],local[1]["tokens"])) if a!=b]==[1],"operator-only alignment")
        cases.extend(local)
    arms=[("baseline",None),("sham",overlay(TARGET,1)),("target",overlay(TARGET,-1)),("control",overlay(CONTROL,-1)),("restored",None)]
    out.mkdir(parents=True,exist_ok=False);start=time.monotonic()
    write(out/"plan.json",{"schema":"qwen.operator-paired-plan@1","modelSha256":SHA,"doseSha256":sha(dose),"replicationSha256":sha(replication),"tokenizerSha256":sha(tokenizer),"pairs":[list(x) for x in PAIRS],"cases":cases,"target":TARGET,"control":CONTROL,"factor":-1,"arms":[{"id":n,"overlay":p} for n,p in arms],"maxTraces":40,"scope":"Four new operand-matched pairs, exactly one operator token differs. Correct answer token necessarily differs for these operands; still a potential confound. Fixed previous exploratory region and dose."})
    results=[]
    for c in cases:
        d=out/c["id"];d.mkdir();rows=[]
        for name,p in arms:
            path=d/name;t=trace(model,c["tokens"],3,path,overlay=p)
            if p:write(d/(name+"-overlay.json"),p)
            _,v,prov=read_pulse(path)
            if name=="baseline":base=v
            require(t["tokenIds"]==c["tokens"] and t["focusToken"]==3,"case alignment")
            ap=t["intervention"]
            if p:require(ap["overlaySha256"]==hashlib.sha256(canonical(p)).hexdigest() and ap["affectedScalars"]==92,"overlay identity")
            else:require(not ap["applied"] and ap["affectedScalars"]==0,"unexpected edit")
            if name in ("baseline","sham","restored"):
                require(all(np.array_equal(v[k],base[k]) for k in base) and all(e["changedScalars"]==0 for e in ap["applied"]),"control exactness")
            else:require(sum(e["changedScalars"] for e in ap["applied"])>0,"unchanged treatment")
            diff=compare(d/"baseline",path);cp=d/(name+"-comparison.json");write(cp,diff)
            s=score(v["24:logits"],c["expected"]);b=score(base["24:logits"],c["expected"])
            m,competitor=margin(v["24:logits"],c["expected"]);bm,_=margin(base["24:logits"],c["expected"])
            row={"arm":name,**s,"deltaExpectedProbability":s["expectedProbability"]-b["expectedProbability"],"deltaCorrectLogitMargin":m-bm,"correctLogitMargin":m,"competitor":competitor,"jsNats":diff["output"]["jensenShannonNats"],"firstDivergence":diff["firstRecordedDivergence"],"trace":prov,"comparisonSha256":sha(cp),"intervention":ap}
            rows.append(row);print("OPERATOR_CASE",json.dumps({"case":c["id"],**{k:row[k] for k in ("arm","chosen","correct","deltaExpectedProbability","deltaCorrectLogitMargin","jsNats")}}),flush=True)
        results.append({"case":c,"arms":rows})
    pairs=[]
    for a,b in PAIRS:
        selected=[x for x in results if x["case"]["pair"]==f"{a}-{b}"];require(len(selected)==2,"paired coverage")
        def contrast(c,key):
            arms={r["arm"]:r for r in c["arms"]};return arms["target"][key]-arms["control"][key]
        ad,su=selected;require(ad["case"]["group"]=="addition" and su["case"]["group"]=="subtraction","pair order")
        p1,p2=contrast(ad,"deltaExpectedProbability"),contrast(su,"deltaExpectedProbability")
        m1,m2=contrast(ad,"deltaCorrectLogitMargin"),contrast(su,"deltaCorrectLogitMargin")
        pairs.append({"operands":[a,b],"additionContrastP":p1,"subtractionContrastP":p2,"operatorInteractionP":p1-p2,"additionContrastMargin":m1,"subtractionContrastMargin":m2,"operatorInteractionMargin":m1-m2})
    require(sha(model)==SHA,"source changed")
    summary={"meanOperatorInteractionP":float(np.mean([p["operatorInteractionP"] for p in pairs])),"meanOperatorInteractionMargin":float(np.mean([p["operatorInteractionMargin"] for p in pairs])),"positiveProbabilityInteractions":sum(p["operatorInteractionP"]>0 for p in pairs),"negativeProbabilityInteractions":sum(p["operatorInteractionP"]<0 for p in pairs),"baselineCorrect":sum(c["arms"][0]["correct"] for c in results),"targetCorrect":sum(c["arms"][2]["correct"] for c in results),"controlCorrect":sum(c["arms"][3]["correct"] for c in results)}
    report={"schema":"qwen.operator-paired-study@1","modelSha256":SHA,"planSha256":sha(out/"plan.json"),"traces":40,"controlsExact":True,"cases":results,"pairs":pairs,"summary":summary,"wallSeconds":time.monotonic()-start,"scope":"Descriptive paired difference-in-differences on four fixed operand pairs. No inferential significance, no semantic necessity/sufficiency claim; original output identity, token frequency and baseline confidence remain possible confounds."}
    write(out/"operator-study.json",report);print("OPERATOR_STUDY_COMPLETE",json.dumps({"traces":40,"pairs":pairs,"summary":summary,"wallSeconds":report["wallSeconds"]}),flush=True);return report
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("model",type=Path);p.add_argument("tokenizer",type=Path);p.add_argument("dose",type=Path);p.add_argument("replication",type=Path);p.add_argument("output",type=Path);a=p.parse_args();run(a.model,a.tokenizer,a.dose,a.replication,a.output)
