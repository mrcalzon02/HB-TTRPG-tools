"""Independent llama.cpp CPU reference versus recorded dequantized logits.
Fidelity is a measured gate, not assumed from token agreement.
"""
import argparse,json,math,platform,sys
from pathlib import Path
import numpy as np
import llama_cpp
from llama_cpp import Llama
from qwen_pulse_compare import read_pulse,sha,require,MODEL_SHA,metrics,distribution

LIMITS={"maxAbsoluteLogitError":0.5,"logitRmsError":0.1,"minCosine":0.999,"minTop10Overlap":8,"requireArgmaxAgreement":True}
def evaluate(model,pulses,out):
    require(sha(model)==MODEL_SHA,"source model mismatch")
    require(1<=len(pulses)<=8,"pulse count")
    require(not out.exists(),"output directory already exists")
    llm=Llama(model_path=str(model),n_ctx=128,n_batch=32,n_threads=2,n_threads_batch=2,n_gpu_layers=0,logits_all=True,verbose=False,seed=0)
    rows=[];arrays={}
    for i,p in enumerate(pulses):
        t,v,prov=read_pulse(p);ids=t["tokenIds"];focus=t["focusToken"]
        # Identical token IDs; no implicit BOS, sampling, or chat-template changes.
        llm.reset();llm.eval(ids[:focus+1])
        ref=np.asarray(llm.scores[focus],dtype=np.float64).copy();actual=v["24:logits"]
        require(ref.shape==actual.shape==(151936,) and np.isfinite(ref).all(),"reference vocabulary/logits contract")
        m=metrics(ref,actual);d=distribution(ref,actual)
        top_ref=np.argsort(ref)[-10:][::-1];top_actual=np.argsort(actual)[-10:][::-1];overlap=len(set(top_ref)&set(top_actual))
        checks={"maxAbsoluteLogitError":m["deltaMax"]<=LIMITS["maxAbsoluteLogitError"],"logitRmsError":m["deltaRms"]<=LIMITS["logitRmsError"],"cosine":m["cosine"] is not None and m["cosine"]>=LIMITS["minCosine"],"top10Overlap":overlap>=LIMITS["minTop10Overlap"],"argmaxAgreement":d["sameArgmax"]}
        row={"index":i,"source":prov,"tokenIds":ids,"focusPosition":focus,"metrics":m,"distribution":d,"top10Overlap":overlap,"referenceTop10":[{"token":int(j),"logit":float(ref[j])} for j in top_ref],"traceTop10":[{"token":int(j),"logit":float(actual[j])} for j in top_actual],"checks":checks,"passes":all(checks.values())}
        arrays[f"reference_{i}"]=ref.astype(np.float32);arrays[f"trace_{i}"]=actual.astype(np.float32);rows.append(row)
        print("FIDELITY_CASE",json.dumps(row,separators=(",",":")),flush=True)
    require(sha(model)==MODEL_SHA,"model changed")
    out.mkdir(parents=True,exist_ok=False);np.savez_compressed(out/"logits.npz",**arrays)
    report={"schema":"qwen.reference-fidelity@1","modelSha256":MODEL_SHA,"reference":{"name":"llama-cpp-python","version":llama_cpp.__version__,"python":sys.version,"platform":platform.platform(),"cpuThreads":2,"context":128,"batch":32,"gpuLayers":0,"tokenization":"explicit recorded IDs, no BOS insertion"},"limits":LIMITS,"cases":rows,"passed":all(r["passes"] for r in rows),"logitsArchiveSha256":sha(out/"logits.npz"),"scope":"Provisional engineering tolerances fixed before test, independent quantized CPU implementation versus float32 dequantized trace. Failure requires investigation; not proof of an implementation defect by itself. Passing limited cases is not general equivalence."}
    (out/"fidelity.json").write_text(json.dumps(report,indent=2,allow_nan=False));print("FIDELITY_RESULT",json.dumps({"passed":report["passed"],"cases":len(rows),"passedCases":sum(r["passes"] for r in rows)}),flush=True)
    return report
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("model",type=Path);p.add_argument("output",type=Path);p.add_argument("pulses",nargs="+",type=Path);a=p.parse_args();r=evaluate(a.model,a.pulses,a.output);raise SystemExit(0 if r["passed"] else 2)
