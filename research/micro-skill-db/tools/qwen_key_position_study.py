"""Mechanism probe: frozen key tile at selected token positions.
Two previously measured cases with opposite target-control effects; not holdout.
"""
import argparse,json,time,hashlib
from pathlib import Path
import numpy as np
from qwen_pulse_trace import trace,SHA
from qwen_pulse_compare import read_pulse,sha,require,metrics,distribution
from qwen_intervention_campaign import score
from qwen_intervention_study import write,canonical
from qwen_localization_replication import TARGET,CONTROL
from qwen_localization_study import overlay
from qwen_localization_audit import margin

CASE_IDS=["4-1-addition","5-1-addition"]
def detail(path,t):
    f=path/"block11.npz";require(f.stat().st_size<=256*1024 and sha(f)==t["block11ArchiveSha256"],"detail digest")
    shapes={"attn_norm":(4,896),"query":(4,896),"key":(4,128),"value":(4,128),"query_rope":(4,14,64),"key_rope":(4,2,64),"attention":(14,4,4),"context":(4,896)}
    with np.load(f,allow_pickle=False) as z:
        require(set(z.files)==set(shapes),"detail keys");out={k:z[k] for k in shapes}
    require(all(v.shape==shapes[k] and v.dtype==np.float32 and np.isfinite(v).all() for k,v in out.items()),"detail shape")
    require(np.allclose(out["attention"].sum(axis=-1),1,atol=1e-6) and np.all(out["attention"][:,np.triu(np.ones((4,4),dtype=bool),1)]==0),"causal attention")
    return out
def run(model,prior,out):
    require(sha(model)==SHA and not out.exists(),"model identity or existing output")
    a=json.loads(prior.read_text());plan=prior.parent/"plan.json";p=json.loads(plan.read_text())
    require(a["schema"]=="qwen.operator-paired-study@1" and a["modelSha256"]==SHA and a["controlsExact"] is True and a["planSha256"]==sha(plan) and p["target"]==TARGET and p["control"]==CONTROL and p["factor"]==-1,"prior evidence")
    cases=[next(c["case"] for c in a["cases"] if c["case"]["id"]==k) for k in CASE_IDS]
    target=overlay(TARGET,-1);control=overlay(CONTROL,-1)
    arms=[("baseline",None,None),("global-target",target,None),("all-positions",target,[0,1,2,3]),("no-positions",target,[]),("sham-position",overlay(TARGET,1),[1]),*[("position-"+str(i),target,[i]) for i in range(4)],("global-control",control,None),("restored",None,None)]
    out.mkdir(parents=True,exist_ok=False);start=time.monotonic()
    write(out/"plan.json",{"schema":"qwen.key-position-plan@1","modelSha256":SHA,"priorSha256":sha(prior),"cases":cases,"target":TARGET,"control":CONTROL,"arms":[{"id":n,"overlay":p,"positions":j} for n,p,j in arms],"maxTraces":22,"scope":"Previously measured contrasting addition examples; mechanism probe not a novel holdout. Position-specific substitution changes only the selected key projection outputs at the named tokens."})
    results=[]
    for c in cases:
        d=out/c["id"];d.mkdir();rows=[];single=[]
        for name,patch,positions in arms:
            path=d/name;t=trace(model,c["tokens"],3,path,overlay=patch,key_positions=positions,capture_block11=True)
            if patch:write(d/(name+"-overlay.json"),patch)
            _,v,prov=read_pulse(path);z=detail(path,t);ap=t["intervention"]
            require(t["tokenIds"]==c["tokens"] and t["focusToken"]==3,"case identity")
            if patch:require(ap["overlaySha256"]==hashlib.sha256(canonical(patch)).hexdigest() and ap["affectedScalars"]==92,"overlay identity")
            else:require(not ap["applied"] and ap["affectedScalars"]==0,"unexpected overlay")
            if positions is not None:require(t["keyPositionScope"]["positions"]==positions and t["keyPositionScope"]["focusUsesEditedWeights"]==(3 in positions),"position identity")
            else:require("keyPositionScope" not in t,"unexpected scope")
            if name=="baseline":base=v;original=z
            if name=="global-target":global_v=v;global_z=z
            if name in ("baseline","no-positions","sham-position","restored"):
                require(all(np.array_equal(v[k],base[k]) for k in base) and all(np.array_equal(z[k],original[k]) for k in z),"exact original control")
            if name=="all-positions":
                require(all(np.array_equal(v[k],global_v[k]) for k in global_v) and all(np.array_equal(z[k],global_z[k]) for k in z),"all-position equivalence")
            require(all(np.array_equal(z[k],original[k]) for k in ("attn_norm","query","query_rope","value")),"unchanged pre-key inputs/Q/V")
            delta=z["key"].astype(np.float64)-original["key"];changed_rows=np.flatnonzero(np.any(delta!=0,axis=1)).tolist()
            expected=[] if name in ("baseline","no-positions","sham-position","restored") else positions if positions is not None else list(range(4))
            require(set(changed_rows)<=set(expected),"unexpected key position")
            if name.startswith("position-"):
                j=positions[0];require(np.array_equal(z["key"][j],global_z["key"][j]),"single position equals global key row")
                require(np.array_equal(z["attention"][:,:j,:],original["attention"][:,:j,:]),"future key changed earlier query")
                require(np.array_equal(z["key"][:,:124],original["key"][:,:124]),"key outside target rows")
                single.append(v["24:logits"]-base["24:logits"])
            diff=z["attention"].astype(np.float64)-original["attention"]
            require(np.all(diff[:7]==0),"unaffected KV group")
            s=score(v["24:logits"],c["expected"]);bs=score(base["24:logits"],c["expected"]);m,_=margin(v["24:logits"],c["expected"]);bm,_=margin(base["24:logits"],c["expected"])
            row={"arm":name,"positions":positions,"changedKeyPositions":changed_rows,"keyDeltaL2ByPosition":np.linalg.norm(delta,axis=1).tolist(),"attentionDeltaL1ByHeadAndQuery":np.sum(np.abs(diff),axis=2).tolist(),"focusAttentionDeltaL1ByKey":np.sum(np.abs(diff[:,3,:]),axis=0).tolist(),**s,"deltaExpectedProbability":s["expectedProbability"]-bs["expectedProbability"],"deltaCorrectLogitMargin":m-bm,"logitMetrics":metrics(base["24:logits"],v["24:logits"]),"jsNats":distribution(base["24:logits"],v["24:logits"])["jensenShannonNats"],"trace":prov,"block11ArchiveSha256":t["block11ArchiveSha256"]}
            rows.append(row);print("POSITION_CASE",json.dumps({"case":c["id"],**{k:row[k] for k in ("arm","changedKeyPositions","deltaExpectedProbability","deltaCorrectLogitMargin","jsNats")}}),flush=True)
        combined=global_v["24:logits"]-base["24:logits"];sum_single=np.sum(single,axis=0);residual=combined-sum_single
        result={"case":c,"arms":rows,"nonadditivity":{"globalDeltaL2":float(np.linalg.norm(combined)),"sumSingletonDeltaL2":float(np.linalg.norm(sum_single)),"interactionResidualL2":float(np.linalg.norm(residual)),"interactionResidualRms":float(np.sqrt(np.mean(residual**2)))}}
        results.append(result)
    require(sha(model)==SHA,"source changed")
    report={"schema":"qwen.key-position-study@1","modelSha256":SHA,"planSha256":sha(out/"plan.json"),"traces":22,"controlsExact":True,"cases":results,"wallSeconds":time.monotonic()-start,"scope":"Previously selected contrasting cases. Singleton effects and their nonadditivity are measured at fixed focused output. Not a causal decomposition into additive independent paths or task skill."}
    write(out/"position-study.json",report);print("POSITION_STUDY_COMPLETE",json.dumps({"traces":22,"controlsExact":True,"cases":[{"id":r["case"]["id"],"nonadditivity":r["nonadditivity"]} for r in results]}),flush=True)
    return report
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("model",type=Path);p.add_argument("prior",type=Path);p.add_argument("output",type=Path);a=p.parse_args();run(a.model,a.prior,a.output)
