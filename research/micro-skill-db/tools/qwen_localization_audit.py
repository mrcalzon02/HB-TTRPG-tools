"""Audit frozen localization evidence from captured vectors, not inferred skills.
No model inference or source modifications. Two exact study formats only.
"""
import argparse,json,math,hashlib
from pathlib import Path
import numpy as np
from qwen_pulse_compare import read_pulse,sha,require,MODEL_SHA,metrics,distribution
from qwen_intervention_campaign import score
from qwen_intervention_study import canonical,write

TARGET={"tensor":"blk.11.attn_k.weight","tile":[39,37],"range":[124,128,828,851],"scalars":92}
CONTROL={"tensor":"blk.11.attn_k.weight","tile":[29,37],"range":[92,96,828,851],"scalars":92}
DOSES=[.5,0,-1]
def eqnum(a,b,label):
    require(type(a) in (int,float) and type(b) in (int,float) and math.isfinite(a) and math.isfinite(b) and math.isclose(a,b,rel_tol=1e-9,abs_tol=1e-12),label)
def verify_dict(a,b,label):
    require(set(a)==set(b),label+" keys")
    for k,v in b.items():
        if type(v) is float:eqnum(a[k],v,label+" "+k)
        else:require(a[k]==v,label+" "+k)
def load(path,limit=32*1024**2):
    require(path.is_file() and not path.is_symlink() and path.stat().st_size<=limit,"evidence file contract")
    return json.loads(path.read_text())
def margin(v,expected):
    # Correct logit minus highest competing logit (not just change in probability).
    x=v.copy();x[expected]=-np.inf;other=int(np.argmax(x))
    return float(v[expected]-v[other]),other
def audit(root,kind):
    dose=kind=="dose";report_path=root/("study.json" if dose else "replication.json")
    report=load(report_path,2*1024**2);plan=load(root/"plan.json",2*1024**2)
    schema="qwen.localization-study@1" if dose else "qwen.localization-replication@1"
    require(report["schema"]==schema and report["modelSha256"]==plan["modelSha256"]==MODEL_SHA and report["planSha256"]==sha(root/"plan.json"),"study identity")
    if dose:
        ap=root/"arms.json";arms=load(ap);require(report["armsSha256"]==sha(ap) and arms["planSha256"]==report["planSha256"] and arms["scanSha256"]==report["scanSha256"]==sha(root/"scan/localization.json"),"dose arm provenance")
        regions=report;expected_cases=plan["holdout"];spec=arms["arms"]
        expected_arms=["baseline","sham","target-0","target-1","target-2","control-0","control-1","control-2","restored"]
    else:
        regions=plan;expected_cases=plan["cases"];spec=plan["arms"];expected_arms=["baseline","sham","target","control","restored"]
    require(all(all(regions[k].get(x)==v for x,v in region.items()) for k,region in [("target",TARGET),("control",CONTROL)]),"frozen coordinates")
    require([x["id"] for x in spec]==expected_arms,"arm order")
    require([x["case"] for x in report["cases"]]==expected_cases and len(expected_cases)==(2 if dose else 6),"case contract")
    rows=[];stage_count=0;exact_controls=0;head_checks=0
    for c in report["cases"]:
        case=c["case"];ident=case["id"];require(ident in {x["id"] for x in expected_cases} and ident.replace("-","").isalnum() and len(ident)<=64,"case id")
        d=root/ident;require(d.is_dir() and not d.is_symlink(),"case directory")
        require([x["arm"] for x in c["arms"]]==expected_arms,"actual arm order")
        base,bv,bp=read_pulse(d/"baseline");base_score=score(bv["24:logits"],case["expected"]);base_margin,_=margin(bv["24:logits"],case["expected"])
        ba={s["id"]:s for s in base["stages"]}
        for a,arm in zip(c["arms"],spec):
            name=a["arm"];path=d/name;require(not path.is_symlink(),"pulse directory")
            t,v,prov=read_pulse(path);require(prov==a["trace"] and t["tokenIds"]==base["tokenIds"]==case["tokens"] and t["focusToken"]==base["focusToken"]==3,"trace provenance/alignment")
            p=arm["overlay"];applied=t["intervention"];require(applied==a["intervention"],"intervention receipt")
            if p is None:require(applied["overlaySha256"] is None and applied["affectedScalars"]==0 and not applied["applied"],"original identity")
            else:
                expected_region=CONTROL if name.startswith("control") else TARGET
                expected_factor=1 if name=="sham" else DOSES[int(name.rsplit("-",1)[1])] if dose else -1
                edit=p["edits"][0];require(len(p["edits"])==1 and p["modelSha256"]==MODEL_SHA and edit["tensor"]==expected_region["tensor"] and [edit["row"],edit["col"]]==expected_region["tile"] and edit["range"]==expected_region["range"] and edit["factor"]==expected_factor,"frozen arm specification")
                actual=load(d/(name+"-overlay.json"),65536);require(actual==p and applied["overlaySha256"]==hashlib.sha256(canonical(p)).hexdigest() and applied["affectedScalars"]==p["affectedScalars"]==92 and len(applied["applied"])==1,"overlay identity")
                e=applied["applied"][0];edit=p["edits"][0];require(e["tensor"]==edit["tensor"] and e["tile"]==[edit["row"],edit["col"]] and e["range"]==edit["range"] and e["factor"]==edit["factor"] and e["scalarCount"]==92,"applied coordinates")
            cp=d/(name+"-comparison.json");require(sha(cp)==a["comparisonSha256"],"comparison digest");comp=load(cp)
            require(comp["modelSha256"]==MODEL_SHA and comp["left"]["traceSha256"]==bp["traceSha256"] and comp["right"]["traceSha256"]==prov["traceSha256"] and comp["left"]["activationArchiveSha256"]==bp["activationArchiveSha256"] and comp["right"]["activationArchiveSha256"]==prov["activationArchiveSha256"] and comp["tokenIdsA"]==comp["tokenIdsB"]==case["tokens"] and comp["focusPosition"]==3 and comp["thresholdRms"]==1e-5,"comparison provenance")
            require(len(comp["stages"])==363,"comparison coverage")
            first=None;first_exact=None
            for s,cs in zip(t["stages"],comp["stages"]):
                sid=s["id"];require(cs["id"]==sid and all(s[k]==ba[sid][k] for k in ("id","name","block","width","parents")),"stage contract")
                m=metrics(bv[sid],v[sid]);verify_dict(cs["metrics"],m,"stage "+sid)
                if first is None and m["deltaRms"]>1e-5:first=sid
                if first_exact is None and not np.array_equal(bv[sid],v[sid]):first_exact=sid
                stage_count+=1
            require(first==a["firstDivergence"]==comp["firstRecordedDivergence"],"first divergence")
            dist=distribution(bv["24:logits"],v["24:logits"]);verify_dict(comp["output"],dist,"output distribution")
            sc=score(v["24:logits"],case["expected"]);verify_dict({k:a[k] for k in sc},sc,"behavior")
            delta=sc["expectedProbability"]-base_score["expectedProbability"];eqnum(a["deltaExpectedProbability"],delta,"paired probability");eqnum(a["jsNats"],dist["jensenShannonNats"],"JS")
            # At block 11, a K edit in rows 64..127 affects only KV head 1.
            # Grouped-query repeat factor 7 maps that head to query heads 7..13.
            att=next(x for x in t["stages"] if x["id"]=="11:attention_context")
            diff=np.asarray(att["attention"],dtype=np.float64)-np.asarray(ba[att["id"]]["attention"],dtype=np.float64)
            require(diff.shape==(14,4) and np.isfinite(diff).all(),"attention shape")
            is_control=name in ("baseline","sham","restored")
            if is_control:
                require(first_exact is None and np.all(diff==0) and dist["jensenShannonNats"]==0 and delta==0,"control equality")
                exact_controls+=1
            else:
                require(first_exact=="11:attn_k" and np.array_equal(v["11:attn_q"],bv["11:attn_q"]) and np.array_equal(v["11:attn_v"],bv["11:attn_v"]),"first changed focused vector or Q/V invariant")
                require(np.all(diff[:7]==0),"unaffected GQA heads changed")
                head_checks+=1
            final_margin,competitor=margin(v["24:logits"],case["expected"])
            rows.append({"case":case,"arm":name,"factor":None if p is None else p["edits"][0]["factor"],"region":None if p is None else p["edits"][0]["range"],**sc,"deltaExpectedProbability":delta,"deltaCorrectLogitMargin":final_margin-base_margin,"correctLogitMargin":final_margin,"highestCompetitor":competitor,"jsNats":dist["jensenShannonNats"],"firstExactFocusedChange":first_exact,"firstThresholdChange":first,"block11AttentionDeltaL1":np.sum(np.abs(diff),axis=1).tolist(),"block11AttentionDeltaMax":float(np.max(np.abs(diff))),"trace":prov,"comparisonSha256":a["comparisonSha256"]})
    require(len(rows)==report["traces"]==(18 if dose else 30),"execution coverage")
    # Independently recompute the published aggregates from the audited rows.
    if dose:
        for factor,aggregate in zip(DOSES,report["totals"]):
            require(aggregate["factor"]==factor,"dose order")
            u=[x for x in rows if x["arm"].startswith("target-") and x["factor"]==factor];v=[x for x in rows if x["arm"].startswith("control-") and x["factor"]==factor]
            require(len(u)==len(v)==2,"dose group")
            require(aggregate["targetCorrect"]==sum(x["correct"] for x in u) and aggregate["controlCorrect"]==sum(x["correct"] for x in v),"dose correct totals")
            for key,val in [("targetMeanDeltaP",np.mean([x["deltaExpectedProbability"] for x in u])),("controlMeanDeltaP",np.mean([x["deltaExpectedProbability"] for x in v])),("pairedMeanContrast",np.mean([x["deltaExpectedProbability"]-y["deltaExpectedProbability"] for x,y in zip(u,v)])),("targetMeanJs",np.mean([x["jsNats"] for x in u])),("controlMeanJs",np.mean([x["jsNats"] for x in v]))]:eqnum(aggregate[key],float(val),"dose aggregate "+key)
    else:
        for group,aggregate in zip(("addition","subtraction","all"),report["totals"]):
            require(aggregate["group"]==group,"replication group")
            subset=[x for x in rows if group=="all" or x["case"]["group"]==group];require(len(subset)==aggregate["cases"]*5,"replication aggregate count")
            for name,ar in zip(expected_arms,aggregate["arms"]):
                vals=[x for x in subset if x["arm"]==name];require(ar["arm"]==name and ar["correct"]==sum(x["correct"] for x in vals),"replication correct totals")
                eqnum(ar["meanDeltaP"],float(np.mean([x["deltaExpectedProbability"] for x in vals])),"replication mean probability");eqnum(ar["meanJs"],float(np.mean([x["jsNats"] for x in vals])),"replication mean JS")
            u=[x for x in subset if x["arm"]=="target"];v=[x for x in subset if x["arm"]=="control"];eqnum(aggregate["targetControlMeanContrast"],float(np.mean([x["deltaExpectedProbability"]-y["deltaExpectedProbability"] for x,y in zip(u,v)])),"replication contrast")
    return {"kind":kind,"reportSha256":sha(report_path),"planSha256":sha(root/"plan.json"),"traces":len(rows),"stageMetricsChecked":stage_count,"exactControlExecutions":exact_controls,"editedHeadChecks":head_checks,"rows":rows}
def main(dose,replication,out):
    a=audit(dose,"dose");b=audit(replication,"replication")
    plan=load(replication/"plan.json");require(plan["priorStudySha256"]==a["reportSha256"],"cross-study provenance")
    summaries=[]
    for group in ("addition","subtraction"):
        rows=[x for x in b["rows"] if x["case"]["group"]==group];target=[x for x in rows if x["arm"]=="target"];control=[x for x in rows if x["arm"]=="control"]
        summaries.append({"group":group,"cases":len(target),"targetMeanDeltaP":float(np.mean([x["deltaExpectedProbability"] for x in target])),"controlMeanDeltaP":float(np.mean([x["deltaExpectedProbability"] for x in control])),"targetMeanMarginDelta":float(np.mean([x["deltaCorrectLogitMargin"] for x in target])),"controlMeanMarginDelta":float(np.mean([x["deltaCorrectLogitMargin"] for x in control])),"targetPositive":sum(x["deltaExpectedProbability"]>0 for x in target),"targetNegative":sum(x["deltaExpectedProbability"]<0 for x in target)})
    result={"schema":"qwen.localization-audit@1","modelSha256":MODEL_SHA,"target":TARGET,"control":CONTROL,"studies":[a,b],"summaries":summaries,"traces":a["traces"]+b["traces"],"stageMetricsChecked":a["stageMetricsChecked"]+b["stageMetricsChecked"],"exactControlExecutions":a["exactControlExecutions"]+b["exactControlExecutions"],"editedHeadChecks":a["editedHeadChecks"]+b["editedHeadChecks"],"scope":"Audit of captured vectors, comparison metrics, expected-token scores and focused GQA head isolation. Not independent inference replay, full-position activation verification, causal skill identification or externally authenticated archive."}
    write(out,result);print("LOCALIZATION_AUDIT",json.dumps({k:result[k] for k in ("traces","stageMetricsChecked","exactControlExecutions","editedHeadChecks","summaries")}),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("dose",type=Path);p.add_argument("replication",type=Path);p.add_argument("output",type=Path);a=p.parse_args();main(a.dose,a.replication,a.output)
