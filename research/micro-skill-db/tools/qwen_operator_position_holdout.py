"""Frozen operator-position holdout with answer-matched zero-operand controls.
No new region, dose or position selection after observing these inputs.
"""
import argparse,json,time,hashlib
from pathlib import Path
import numpy as np
from tokenizers import Tokenizer
from qwen_pulse_trace import trace,SHA
from qwen_pulse_compare import read_pulse,sha,require,distribution
from qwen_intervention_study import write,canonical
from qwen_intervention_campaign import score
from qwen_localization_replication import TARGET,CONTROL
from qwen_localization_study import overlay
from qwen_localization_audit import margin
from qwen_key_position_study import detail

PAIRS=[(4,0),(7,0),(6,1),(7,2)]
# Equal-answer pairs separate operator identity from answer-token identity,
# but zero arithmetic may itself use a different computation.
ARMS=["baseline","sham-operator","target-operator","control-operator","target-first-operand","restored"]
def run(model,tokenizer,prior,out):
    require(sha(model)==SHA and not out.exists(),"model identity or existing output")
    a=json.loads(prior.read_text());p=json.loads((prior.parent/"plan.json").read_text())
    require(a["schema"]=="qwen.key-position-study@1" and a["modelSha256"]==SHA and a["controlsExact"] is True and a["traces"]==22 and a["planSha256"]==sha(prior.parent/"plan.json") and p["target"]==TARGET and p["control"]==CONTROL,"prior mechanism identity")
    tok=Tokenizer.from_file(str(tokenizer));cases=[]
    old={"1+1=","1+2=","2+1=","2+2=","2+3=","3+2=","3+1=","1+3=","2+4=","3-1=","4-2=","5-2=","4+1=","4-1=","5+1=","5-1=","5+3=","5-3=","6+2=","6-2="}
    for x,y in PAIRS:
        local=[]
        for op,group,answer in [("+","addition",x+y),("-","subtraction",x-y)]:
            prompt=f"{x}{op}{y}=";ids=tok.encode(prompt,add_special_tokens=False).ids;expected=tok.encode(str(answer),add_special_tokens=False).ids
            require(prompt not in old and len(ids)==4 and len(expected)==1 and ids[-1]==28 and tok.decode(ids)==prompt and tok.decode(expected)==str(answer),"novel exact token fixture")
            local.append({"id":f"{x}-{y}-{group}","pair":[x,y],"group":group,"answerMatched":y==0,"prompt":prompt,"tokens":ids,"expected":expected[0],"expectedText":str(answer)})
        require([i for i,(u,v) in enumerate(zip(local[0]["tokens"],local[1]["tokens"])) if u!=v]==[1],"operator-only token change")
        require((local[0]["expected"]==local[1]["expected"])==(y==0),"answer identity")
        cases.extend(local)
    arms=[("baseline",None,None),("sham-operator",overlay(TARGET,1),[1]),("target-operator",overlay(TARGET,-1),[1]),("control-operator",overlay(CONTROL,-1),[1]),("target-first-operand",overlay(TARGET,-1),[0]),("restored",None,None)]
    out.mkdir(parents=True,exist_ok=False);start=time.monotonic()
    write(out/"plan.json",{"schema":"qwen.operator-position-holdout-plan@1","modelSha256":SHA,"priorStudySha256":sha(prior),"tokenizerSha256":sha(tokenizer),"target":TARGET,"control":CONTROL,"factor":-1,"cases":cases,"arms":[{"id":n,"overlay":o,"positions":j} for n,o,j in arms],"maxTraces":48,"scope":"Eight previously unused arithmetic prompts. Two same-answer operator pairs and two nonzero-operand pairs. Position 1 selected from previous exploratory study; frozen before holdout."})
    results=[]
    for c in cases:
        d=out/c["id"];d.mkdir();rows=[]
        for name,patch,positions in arms:
            path=d/name;t=trace(model,c["tokens"],3,path,overlay=patch,key_positions=positions,capture_block11=True)
            if patch:write(d/(name+"-overlay.json"),patch)
            _,v,prov=read_pulse(path);z=detail(path,t);ap=t["intervention"]
            require(t["tokenIds"]==c["tokens"] and t["focusToken"]==3,"capture alignment")
            if patch:
                require(ap["overlaySha256"]==hashlib.sha256(canonical(patch)).hexdigest() and ap["affectedScalars"]==92 and t["keyPositionScope"]["positions"]==positions,"overlay/scope identity")
            else:require(not ap["applied"] and ap["affectedScalars"]==0 and "keyPositionScope" not in t,"original identity")
            if name=="baseline":base=v;original=z
            if name in ("baseline","sham-operator","restored"):
                require(all(np.array_equal(v[k],base[k]) for k in base) and all(np.array_equal(z[k],original[k]) for k in z),"exact controls")
            else:
                require(sum(e["changedScalars"] for e in ap["applied"])>0,"unchanged overlay")
                delta=z["key"]-original["key"];changed=np.flatnonzero(np.any(delta!=0,axis=1)).tolist()
                require(changed==positions,"edited key positions")
                lo,hi=(CONTROL if name=="control-operator" else TARGET)["range"][:2]
                require(np.all(delta[:,:lo]==0) and np.all(delta[:,hi:]==0),"outside edited rows")
                require(np.array_equal(z["attention"][:,:positions[0],:],original["attention"][:,:positions[0],:]),"causal boundary")
            require(all(np.array_equal(z[k],original[k]) for k in ("attn_norm","query","query_rope","value")) and np.array_equal(z["attention"][:7],original["attention"][:7]),"same-block invariants")
            s=score(v["24:logits"],c["expected"]);b=score(base["24:logits"],c["expected"]);m,_=margin(v["24:logits"],c["expected"]);bm,_=margin(base["24:logits"],c["expected"])
            row={"arm":name,"positions":positions,**s,"deltaExpectedProbability":s["expectedProbability"]-b["expectedProbability"],"deltaCorrectLogitMargin":m-bm,"jsNats":distribution(base["24:logits"],v["24:logits"])["jensenShannonNats"],"trace":prov,"block11ArchiveSha256":t["block11ArchiveSha256"]}
            rows.append(row);print("OPERATOR_POSITION_CASE",json.dumps({"case":c["id"],**{k:row[k] for k in ("arm","chosen","correct","deltaExpectedProbability","deltaCorrectLogitMargin")}}),flush=True)
        results.append({"case":c,"arms":rows})
    summaries=[]
    for subset in ("addition","subtraction","answer-matched","different-answer","all"):
        selected=[c for c in results if subset=="all" or c["case"]["group"]==subset or subset=="answer-matched" and c["case"]["answerMatched"] or subset=="different-answer" and not c["case"]["answerMatched"]]
        arms_by_name={n:[next(x for x in c["arms"] if x["arm"]==n) for c in selected] for n in ARMS}
        summaries.append({"subset":subset,"cases":len(selected),"arms":[{"arm":n,"correct":sum(x["correct"] for x in rows),"meanDeltaP":float(np.mean([x["deltaExpectedProbability"] for x in rows])),"meanMarginDelta":float(np.mean([x["deltaCorrectLogitMargin"] for x in rows]))} for n,rows in arms_by_name.items()],"operatorTargetPositive":sum(x["deltaExpectedProbability"]>0 for x in arms_by_name["target-operator"]),"targetControlContrast":float(np.mean([x["deltaExpectedProbability"]-y["deltaExpectedProbability"] for x,y in zip(arms_by_name["target-operator"],arms_by_name["control-operator"])])),"operatorOperandContrast":float(np.mean([x["deltaExpectedProbability"]-y["deltaExpectedProbability"] for x,y in zip(arms_by_name["target-operator"],arms_by_name["target-first-operand"])]))})
    pairs=[]
    for x,y in PAIRS:
        u,v=[c for c in results if c["case"]["pair"]==[x,y]]
        def contrast(c,k):return c["arms"][2][k]-c["arms"][3][k]
        pairs.append({"operands":[x,y],"answerMatched":y==0,"additionContrastP":contrast(u,"deltaExpectedProbability"),"subtractionContrastP":contrast(v,"deltaExpectedProbability"),"interactionP":contrast(u,"deltaExpectedProbability")-contrast(v,"deltaExpectedProbability"),"interactionMargin":contrast(u,"deltaCorrectLogitMargin")-contrast(v,"deltaCorrectLogitMargin")})
    require(sha(model)==SHA,"source changed")
    report={"schema":"qwen.operator-position-holdout@1","modelSha256":SHA,"planSha256":sha(out/"plan.json"),"traces":48,"controlsExact":True,"cases":results,"summaries":summaries,"pairs":pairs,"wallSeconds":time.monotonic()-start,"scope":"Descriptive frozen holdout; answer-matched zero operands help control output identity but may use different computation. No statistical significance or skill extraction."}
    write(out/"holdout.json",report);print("OPERATOR_POSITION_HOLDOUT",json.dumps({"traces":48,"summaries":summaries,"pairs":pairs,"wallSeconds":report["wallSeconds"]}),flush=True);return report
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("model",type=Path);p.add_argument("tokenizer",type=Path);p.add_argument("prior",type=Path);p.add_argument("output",type=Path);a=p.parse_args();run(a.model,a.tokenizer,a.prior,a.output)
