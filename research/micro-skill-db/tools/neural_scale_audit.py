"""Recheck scale-transfer captures and source text provenance without source models."""
import argparse,json,math,zipfile
from pathlib import Path
import numpy as np
from neural_decoder_adapter import SPECS,QWEN,QWEN15,QWEN3,LIMITS
from neural_scale_transfer import CASES,check
from qwen_pulse_compare import sha,require,probs
from qwen_intervention_study import write

MODELS=[("0.5b",QWEN),("1.5b",QWEN15),("3b",QWEN3)]
def load(p,limit=64*1024**2):
    require(p.is_file() and not p.is_symlink() and p.stat().st_size<=limit,"receipt path or size")
    return json.loads(p.read_text())
def equal(a,b,label):
    if type(b) is float:
        require(type(a) in (float,int) and math.isfinite(a) and math.isfinite(b) and math.isclose(a,b,rel_tol=1e-9,abs_tol=1e-12),label)
    elif isinstance(b,dict):
        require(isinstance(a,dict) and set(a)==set(b),label+" keys")
        for k,v in b.items():equal(a[k],v,label+"."+k)
    elif isinstance(b,list):
        require(isinstance(a,list) and len(a)==len(b),label+" length")
        for i,(x,y) in enumerate(zip(a,b)):equal(x,y,label+"["+str(i)+"]")
    else:require(a==b,label)
def array_file(p,limit):
    require(p.is_file() and not p.is_symlink() and p.stat().st_size<=limit,"array file budget")
    with zipfile.ZipFile(p) as z:
        es=z.infolist();require(len(es)<=1024 and len(es)==len({x.filename for x in es}) and sum(x.file_size for x in es)<=limit,"expanded array budget")
    return np.load(p,allow_pickle=False)
def capture(d,receipt,spec,h,ids):
    tp=d/"trace.json";ap=d/"activations.npz";rp=d/"reference.npz";t=load(tp)
    require(sha(tp)==receipt["traceSha256"] and sha(rp)==receipt["referenceSha256"] and sha(ap)==t["activationArchiveSha256"],"capture digests")
    require(t["schema"]=="neural.decoder-trace@1" and t["modelSha256"]==h and t["adapter"]==spec and t["tokenIds"]==receipt["tokens"]==ids and t["focusToken"]==len(ids)-1,"capture identity")
    require(len(t["stages"])==receipt["stages"]==15*spec["blocks"]+3,"stage coverage")
    key=f"{spec['blocks']}:logits";require(t["stages"][-1]["id"]==key and t["stages"][-1]["width"]==spec["vocab"],"output identity")
    with array_file(rp,4*1024**2) as f:
        require(set(f.files)=={"reference","trace"},"reference keys");ref=f["reference"];actual=f["trace"]
    require(ref.shape==actual.shape==(spec["vocab"],) and ref.dtype==actual.dtype==np.float32 and np.isfinite(ref).all() and np.isfinite(actual).all(),"logit arrays")
    with array_file(ap,64*1024**2) as f:
        require(set(f.files)=={s["id"] for s in t["stages"]} and len(f.files)==len(t["stages"]),"activation keys")
        require(np.array_equal(f[key],actual),"trace logits disagree")
        for s in t["stages"]:
            v=f[s["id"]];require(v.dtype==np.float32 and v.shape==(s["width"],) and np.isfinite(v).all(),"invalid recorded stage")
    result=check(ref.astype(np.float64),actual)
    equal({k:receipt[k] for k in result},result,"recomputed full-logit metrics")
    return result,ref
def audit(root,out):
    capsule=load(root/"0.5b/handoff.json",1024**2)
    require(capsule["schema"]=="neural.text-handoff@1" and capsule["modelSha256"]==QWEN and [c["id"] for c in capsule["cases"]]==["raw-add","raw-sub"],"source capsule")
    capsha=sha(root/"0.5b/handoff.json");results=[]
    expected=[{"id":n,"mode":m,"prompt":p,"expected":e} for n,m,p,e in CASES]
    for label,h in MODELS:
        d=root/label;r=load(d/"scale-transfer.json");p=load(d/"plan.json");spec=SPECS[h]
        require(r["schema"]=="neural.scale-transfer@1" and p["schema"]=="neural.scale-transfer-plan@1" and r["modelSha256"]==p["modelSha256"]==h and r["adapter"]==spec and r["planSha256"]==sha(d/"plan.json"),"model plan identity")
        require(p["cases"]==expected and p["limits"]==LIMITS and p["sourceCapsuleSha256"]==r["sourceCapsuleSha256"]==(None if label=="0.5b" else capsha),"plan and handoff identity")
        require(len(r["cases"])==12 and [c["id"] for c in r["cases"]]==[c["id"] for c in expected] and [x["id"] for x in r["transfer"]]==["raw-add","raw-sub"],"case coverage")
        byid={c["id"]:c for c in r["cases"]}
        for c,e in zip(r["cases"],expected):
            require(all(c[k]==v for k,v in e.items()) and isinstance(c["output"],str) and type(c["stoppedAtEos"]) is bool,"case identity")
            ids=c["inputTokens"];gen=c["generatedTokens"]
            require(1<=len(ids)<=96 and 0<=len(gen)<=(1 if c["mode"]=="raw" else 8) and all(type(x) is int and 0<=x<spec["vocab"] for x in ids+gen),"token budget")
            match=c["output"]==c["expected"] if c["mode"]=="raw" else c["output"].strip().casefold()==c["expected"].casefold()
            require(type(c["exactTextMatch"]) is bool and c["exactTextMatch"]==match,"exact match")
        summary={"rawExact":sum(c["exactTextMatch"] for c in r["cases"] if c["mode"]=="raw"),"chatExact":sum(c["exactTextMatch"] for c in r["cases"] if c["mode"]=="chat"),"rawCases":6,"chatCases":6,"instrumentedPrefixes":4}
        equal(r["summary"],summary,"case totals")
        transfer=[]
        for item,sc in zip(r["transfer"],capsule["cases"]):
            c=byid[item["id"]];require(sc["id"]==item["id"] and item["prompt"]==sc["prompt"]==c["prompt"] and item["sourceContinuation"]==sc["continuation"] and item["targetInputTokens"]==c["inputTokens"],"transferred text identity")
            if label=="0.5b":require(sc["sourceInputTokens"]==c["inputTokens"] and sc["sourceContinuationTokens"]==c["generatedTokens"]==item["targetContinuationTokens"] and sc["continuation"]==c["output"],"actual source continuation")
            ids=item["targetInputTokens"];suffix=item["targetContinuationTokens"];require(1<=len(suffix) and len(ids+suffix)<=32 and all(type(x) is int and 0<=x<spec["vocab"] for x in suffix),"transfer token budget")
            base,ref=capture(d/"transfer"/item["id"]/"initial",item["initial"],spec,h,ids)
            after,_=capture(d/"transfer"/item["id"]/"after-source-text",item["afterSourceText"],spec,h,ids+suffix)
            require(item["passed"]==(base["passed"] and after["passed"]),"capture qualification")
            gen=c["generatedTokens"]
            require(gen==[int(np.argmax(ref))] or gen==[] and int(np.argmax(ref)) in (151643,151645),"reference greedy token")
            score=c.get("firstExpectedToken")
            if score is not None:
                j=score["tokenId"];require(type(j) is int and 0<=j<len(ref),"expected token")
                equal(score,{"tokenId":j,"rank":1+int(np.count_nonzero(ref>ref[j])),"probability":float(probs(ref)[j])},"expected token measurement")
            transfer.append({"id":item["id"],"sourceContinuation":item["sourceContinuation"],"targetContinuationTokens":suffix,"initial":{"traceSha256":item["initial"]["traceSha256"],**base},"afterSourceText":{"traceSha256":item["afterSourceText"]["traceSha256"],**after},"passed":item["passed"]})
        require(r["instrumentationPassed"]==all(x["passed"] for x in transfer),"model fidelity status")
        archive=None
        if label!="0.5b":
            m=load(d/"manifest.json");a=load(d/"atlas.json")
            from model_archive_index import digest
            require(m["schema"]=="neural.archive-model@1" and a["schema"]=="neural.archive-atlas@1" and m["modelSha256"]==a["modelSha256"]==h and a["manifestSha256"]==digest(m),"archive identity")
            require(len(m["tensors"])==len(a["tensors"])==m["tensorCount"] and sum(x["count"] for x in a["tensors"])==m["storedScalars"],"atlas count")
            for x,y in zip(m["tensors"],a["tensors"]):
                require(x["name"]==y["name"] and x["shape"]==y["shape"] and x["storedScalars"]==y["count"],"atlas tensor identity")
                v=np.asarray(y["tile_rms"],dtype=np.float64);require(v.shape==(min(40,y["shape"][0]) if len(y["shape"])==2 else 1,min(40,y["shape"][-1])) and np.isfinite(v).all() and np.all(v>=0),"atlas tile values")
            archive={"tensors":m["tensorCount"],"storedScalars":m["storedScalars"],"atlasSha256":sha(d/"atlas.json"),"manifestSha256":sha(d/"manifest.json")}
        results.append({"label":label,"modelSha256":h,"adapter":spec,"reportSha256":sha(d/"scale-transfer.json"),"summary":summary,"cases":[{k:c[k] for k in ("id","mode","prompt","expected","output","exactTextMatch","stoppedAtEos","firstExpectedToken")} for c in r["cases"]],"transfer":transfer,"instrumentationPassed":r["instrumentationPassed"],"archive":archive})
    receipt={"schema":"neural.scale-comparison@1","sourceCapsuleSha256":capsha,"models":results,"cases":12,"captures":12,"scope":"Recheck actual full-logit and focused vector receipts, exact text handoff and stored tensor coverage. Does not independently rerun source inference, retokenize or authenticate archive externally. No hidden-state/weight transfer. Preserve failed fidelity gates."}
    write(out,receipt);print("SCALE_AUDIT",json.dumps({"models":3,"casesPerModel":12,"captures":12,"results":[{"label":x["label"],"summary":x["summary"],"instrumentationPassed":x["instrumentationPassed"],"archive":x["archive"]} for x in results]}),flush=True);return receipt
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("root",type=Path);p.add_argument("output",type=Path);a=p.parse_args();audit(a.root,a.output)
