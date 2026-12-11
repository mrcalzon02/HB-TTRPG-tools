"""Diagnostic only: distinguish length-dependent error and reference batching effects.
Does not relax the independently declared fidelity gate.
"""
import argparse,json,platform
from pathlib import Path
import numpy as np
from neural_decoder_adapter import execute,SPECS,SMOL,LIMITS
from qwen_pulse_compare import sha,require,metrics,distribution
from qwen_intervention_study import write

def analyze(a,b):
    a=np.asarray(a,dtype=np.float64);b=np.asarray(b,dtype=np.float64)
    require(a.shape==b.shape and a.ndim==1 and np.isfinite(a).all() and np.isfinite(b).all(),"logit shape")
    delta=b-a;centered_a=a-a.mean();centered_b=b-b.mean()
    denom=float(centered_a@centered_a)
    gain=float(centered_a@centered_b/denom) if denom else None
    offset=float(b.mean()-gain*a.mean()) if gain is not None else None
    return {"raw":metrics(a,b),"meanOffset":float(delta.mean()),"centeredRms":float(np.sqrt(np.mean((delta-delta.mean())**2))),"affineGain":gain,"affineOffset":offset,"affineResidualRms":float(np.sqrt(np.mean((b-(gain*a+offset))**2))) if gain is not None else None,"distribution":distribution(a,b),"top10Overlap":len(set(np.argsort(a)[-10:])&set(np.argsort(b)[-10:]))}
def diagnostic(model,out):
    import llama_cpp
    from llama_cpp import Llama
    h=sha(model);require(h==SMOL and h in SPECS and not out.exists(),"exact SmolLM2 diagnostic source required")
    out.mkdir(parents=True,exist_ok=False)
    # One-token positions eliminate nontrivial rotary and attention mixing.
    # Prefix ladder varies sequence length while fixing the original tokenization.
    def reference(batch):
        return Llama(model_path=str(model),n_ctx=128,n_batch=batch,n_threads=2,n_threads_batch=2,n_gpu_layers=0,logits_all=True,verbose=False,seed=0)
    ref=reference(32);ids=ref.tokenize(b"1+2=",add_bos=False,special=False)
    require(ids==[33,27,34,45],"unexpected reference tokenization")
    plans=[("single-1",[33]),("single-equals",[45]),("prefix-2",ids[:2]),("prefix-3",ids[:3]),("prefix-4",ids),("natural",ref.tokenize(b"The cat sat",add_bos=False,special=False))]
    write(out/"plan.json",{"schema":"neural.fidelity-diagnostic-plan@1","modelSha256":h,"cases":[{"id":n,"tokens":t} for n,t in plans],"referenceBatchSizes":[32,1],"unchangedLimits":LIMITS})
    rows=[];arrays={}
    for name,tokens in plans:
        _,actual=execute(model,tokens,len(tokens)-1,out/name)
        ref.reset();ref.eval(tokens);a=np.asarray(ref.scores[len(tokens)-1],dtype=np.float32).copy()
        require(a.shape==actual.shape,"reference shape")
        arrays[name]=(a,actual)
    del ref
    ref=reference(1)
    for name,tokens in plans:
        ref.reset();ref.eval(tokens);b=np.asarray(ref.scores[len(tokens)-1],dtype=np.float32).copy();a,actual=arrays[name]
        np.savez_compressed(out/name/"diagnostic-logits.npz",batch32=a,batch1=b,trace=actual)
        row={"id":name,"tokens":tokens,"traceVsBatch32":analyze(a,actual),"traceVsBatch1":analyze(b,actual),"batch1VsBatch32":analyze(a,b),"archiveSha256":sha(out/name/"diagnostic-logits.npz")}
        rows.append(row);print("FIDELITY_DIAGNOSTIC",json.dumps({"id":name,"rms32":row["traceVsBatch32"]["raw"]["deltaRms"],"rms1":row["traceVsBatch1"]["raw"]["deltaRms"],"referenceBatchRms":row["batch1VsBatch32"]["raw"]["deltaRms"],"centeredRms32":row["traceVsBatch32"]["centeredRms"],"affineResidual32":row["traceVsBatch32"]["affineResidualRms"]}),flush=True)
    require(sha(model)==h,"source changed")
    report={"schema":"neural.fidelity-diagnostic@1","modelSha256":h,"planSha256":sha(out/"plan.json"),"runtime":{"version":llama_cpp.__version__,"platform":platform.platform()},"cases":rows,"scope":"Diagnostic comparisons, not an acceptance gate. Single token eliminates context mixing and nonzero rotary positions, not other implementation differences. Reference batch-size effects and affine fits describe discrepancy, not proof of cause; no corrected logits are substituted."}
    write(out/"diagnostics.json",report);return report
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("model",type=Path);p.add_argument("output",type=Path);a=p.parse_args();diagnostic(a.model,a.output)
