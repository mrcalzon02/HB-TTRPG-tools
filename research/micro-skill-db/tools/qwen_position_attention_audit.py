"""Reconstruct captured block-11 attention arithmetic without model inference.
Score deltas identify direct key-score changes; softmax redistributes probabilities.
"""
import argparse,json,math,zipfile
from pathlib import Path
import numpy as np
from qwen_pulse_compare import read_pulse,sha,require,MODEL_SHA
from qwen_key_position_study import detail
from qwen_intervention_study import write

LIMITS={"rotaryMax":2e-5,"probabilityMax":2e-5,"contextMax":2e-5}
def reconstruct(z):
    n=z["key"].shape[0]
    def rotate(v):
        # Independent float64 split-half rotary formula using explicit frequency grid.
        x=v.astype(np.float64).reshape(n,-1,64);f=np.exp(-np.log(1e6)*np.arange(32,dtype=np.float64)/32)
        a=np.arange(n)[:,None,None]*f[None,None,:];u,w=x[:,:,:32],x[:,:,32:]
        return np.concatenate([u*np.cos(a)-w*np.sin(a),w*np.cos(a)+u*np.sin(a)],axis=-1)
    qr=rotate(z["query"]);kr=rotate(z["key"])
    rotary_error=max(float(np.max(np.abs(qr-z["query_rope"]))),float(np.max(np.abs(kr-z["key_rope"]))))
    require(rotary_error<=LIMITS["rotaryMax"],"rotary reconstruction")
    # Use actual captured rotated Q/K for the score/context audit; the
    # independent rotary result is checked separately, not substituted.
    q=z["query_rope"].astype(np.float64);k=z["key_rope"].astype(np.float64);v=z["value"].astype(np.float64).reshape(n,2,64)
    scores=np.zeros((14,n,n));prob=np.zeros_like(scores);context=np.zeros((n,14,64))
    for h in range(14):
        for i in range(n):
            for j in range(i+1):scores[h,i,j]=float(q[i,h]@k[j,h//7])/8
            x=scores[h,i,:i+1];e=np.exp(x-x.max());prob[h,i,:i+1]=e/e.sum()
            context[i,h]=prob[h,i,:i+1]@v[:i+1,h//7]
    perr=float(np.max(np.abs(prob-z["attention"])));cerr=float(np.max(np.abs(context.reshape(n,896)-z["context"])))
    require(perr<=LIMITS["probabilityMax"] and cerr<=LIMITS["contextMax"],"attention reconstruction")
    return scores,{"rotaryMax":rotary_error,"probabilityMax":perr,"contextMax":cerr}
def audit(root,out):
    report=json.loads((root/"position-study.json").read_text())
    require(report["schema"]=="qwen.key-position-study@1" and report["modelSha256"]==MODEL_SHA and report["controlsExact"] is True and report["planSha256"]==sha(root/"plan.json") and report["traces"]==22,"position study identity")
    cases=[]
    for c in report["cases"]:
        ident=c["case"]["id"];require(ident in ("4-1-addition","5-1-addition"),"case identity")
        rows=[]
        for r in c["arms"]:
            name=r["arm"];require(name in ("baseline","global-target","all-positions","no-positions","sham-position","position-0","position-1","position-2","position-3","global-control","restored"),"arm identity")
            p=root/ident/name;t,v,prov=read_pulse(p);require(prov==r["trace"] and t["tokenIds"]==c["case"]["tokens"] and t["block11ArchiveSha256"]==r["block11ArchiveSha256"],"capture identity")
            z=detail(p,t);scores,err=reconstruct(z)
            if name=="baseline":base=z;bs=scores
            require(np.array_equal(z["query_rope"],base["query_rope"]) and np.array_equal(z["value"],base["value"]),"fixed Q/V")
            delta=scores-bs;pd=z["attention"].astype(np.float64)-base["attention"].astype(np.float64)
            require(np.all(delta[:7]==0) and np.all(pd[:7]==0),"unaffected group")
            key_delta=z["key_rope"].astype(np.float64)-base["key_rope"].astype(np.float64)
            changed=np.flatnonzero(np.any(key_delta!=0,axis=(1,2))).tolist()
            require(set(changed)<=set(r["changedKeyPositions"]),"rotary key scope")
            for j in range(4):
                if j not in changed:require(np.all(delta[:,:,j]==0),"unchanged key score")
            # Direct score change is exactly q dot delta(k) / sqrt(64).
            direct=np.zeros_like(delta)
            for h in range(14):
                for i in range(4):
                    for j in range(i+1):direct[h,i,j]=float(z["query_rope"][i,h].astype(np.float64)@key_delta[j,h//7])/8
            direct_error=float(np.max(np.abs(delta-direct)));require(direct_error<=1e-11,"direct score delta")
            # Attention probability may change even at keys with unchanged scores.
            redistributed=(delta==0)&(pd!=0)
            rows.append({"arm":name,"traceSha256":prov["traceSha256"],"captureSha256":t["block11ArchiveSha256"],"changedRotaryKeyPositions":changed,"errors":err,"directScoreDeltaMaxError":direct_error,"scoreDelta":delta.tolist(),"probabilityDelta":pd.tolist(),"redistributedProbabilityCells":int(np.count_nonzero(redistributed))})
        cases.append({"case":c["case"],"arms":rows})
    flat=[r for c in cases for r in c["arms"]];require(len(flat)==22,"audit coverage")
    maxima={k:max(r["errors"][k] for r in flat) for k in LIMITS}
    result={"schema":"qwen.position-attention-audit@1","modelSha256":MODEL_SHA,"studySha256":sha(root/"position-study.json"),"captures":22,"limits":LIMITS,"maxErrors":maxima,"maxDirectScoreDeltaError":max(r["directScoreDeltaMaxError"] for r in flat),"cases":cases,"scope":"Recompute attention from captured vectors in float64, not independent inference replay. Masked score slots represented as zero; probabilities captured, not inferred semantic edges. Counts of redistributed cells include any nonzero float32 difference, not a magnitude threshold."}
    write(out,result);print("POSITION_ATTENTION_AUDIT",json.dumps({k:result[k] for k in ("captures","maxErrors","maxDirectScoreDeltaError")}),flush=True);return result
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("study",type=Path);p.add_argument("output",type=Path);a=p.parse_args();audit(a.study,a.output)
