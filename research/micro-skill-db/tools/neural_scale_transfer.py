"""Text-mediated inference handoff across exact source-pinned model specimens.
Never copies activation/weight coordinates between differently shaped networks.
"""
import argparse,json,time,platform,hashlib
from pathlib import Path
import numpy as np
from neural_decoder_adapter import SPECS,QWEN,QWEN15,QWEN3,execute,open_adapter,LIMITS
from qwen_pulse_compare import sha,require,metrics,distribution,probs
from qwen_intervention_study import write
from model_archive_index import manifest,atlas,publish

# Frozen common corpus, with explicit expected next text (raw) or complete
# greedy response (chat). No scoring by a model judge or adaptive prompt choice.
CASES=[
 ("raw-add","raw","6+3=","9"),("raw-sub","raw","8-3=","5"),
 ("raw-mul","raw","3*3=","9"),("raw-div","raw","8/2=","4"),
 ("raw-code","raw","def square(x):\n    return x *"," x"),
 ("raw-language","raw","The capital of France is"," Paris"),
 ("chat-add","chat","What is 7 + 2? Reply with only the digit.","9"),
 ("chat-sub","chat","What is 8 - 4? Reply with only the digit.","4"),
 ("chat-mul","chat","What is 3 * 2? Reply with only the digit.","6"),
 ("chat-div","chat","What is 9 / 3? Reply with only the digit.","3"),
 ("chat-logic","chat","Is 4 greater than 7? Reply only yes or no.","no"),
 ("chat-code","chat","In Python, what is len([1, 2, 3])? Reply only with the digit.","3")]
EOS={151643,151645}
def render(mode,prompt):
    if mode=="raw":return prompt
    return "<|im_start|>system\nYou are a helpful assistant.<|im_end|>\n<|im_start|>user\n"+prompt+"<|im_end|>\n<|im_start|>assistant\n"
def encode(llm,text,mode):return llm.tokenize(text.encode("utf-8"),add_bos=False,special=mode=="chat")
def decode(llm,ids):return llm.detokenize(ids,special=False).decode("utf-8",errors="strict")
def logits(llm,ids):
    llm.reset();llm.eval(ids);v=np.asarray(llm.scores[len(ids)-1],dtype=np.float32).copy()
    require(v.shape==(151936,) and np.isfinite(v).all(),"reference logits");return v
def check(reference,actual):
    m=metrics(reference,actual.astype(np.float64));d=distribution(reference,actual.astype(np.float64));overlap=len(set(np.argsort(reference)[-10:])&set(np.argsort(actual)[-10:]))
    checks={"max":m["deltaMax"]<=.5,"rms":m["deltaRms"]<=.1,"cosine":m["cosine"] is not None and m["cosine"]>=.999,"top10":overlap>=8,"argmax":d["sameArgmax"]}
    return {"metrics":m,"distribution":d,"top10Overlap":overlap,"checks":checks,"passed":all(checks.values())}
def capture(llm,model,ids,out):
    require(1<=len(ids)<=32,"instrumentation prefix budget")
    ref=logits(llm,ids);t,actual=execute(model,ids,len(ids)-1,out)
    result=check(ref.astype(np.float64),actual)
    np.savez_compressed(out/"reference.npz",reference=ref,trace=actual)
    return {"tokens":ids,"traceSha256":sha(out/"trace.json"),"referenceSha256":sha(out/"reference.npz"),"stages":len(t["stages"]),**result}
def run(model,out,source=None,map_all=False):
    import llama_cpp
    from llama_cpp import Llama
    h,spec,reader,ts,output=open_adapter(model);require(h in (QWEN,QWEN15,QWEN3) and not out.exists(),"scale specimen/output");del reader,ts
    require((h==QWEN)==(source is None),"baseline generates handoff; larger models consume it")
    out.mkdir(parents=True,exist_ok=False);start=time.monotonic()
    llm=Llama(model_path=str(model),n_ctx=128,n_batch=32,n_threads=2,n_threads_batch=2,n_gpu_layers=0,logits_all=True,verbose=False,seed=0)
    plan={"schema":"neural.scale-transfer-plan@1","modelSha256":h,"cases":[{"id":n,"mode":m,"prompt":p,"expected":e} for n,m,p,e in CASES],"maxNewTokens":8,"instrumentationCases":["raw-add","raw-sub"],"instrumentationPrefixesPerCase":2,"sourceCapsuleSha256":sha(source) if source else None,"limits":LIMITS,"scope":"Frozen raw/chat corpus, greedy independent reference. Exact text-mediated source handoff, retokenized per target; no raw cross-model coordinate copying."}
    write(out/"plan.json",plan)
    src=None
    if source:
        src=json.loads(source.read_text());require(src["schema"]=="neural.text-handoff@1" and src["modelSha256"]==QWEN and len(src["cases"])==2,"handoff identity")
        require([c["id"] for c in src["cases"]]==plan["instrumentationCases"],"handoff cases")
    rows=[];handoff=[];transfer=[]
    for ident,mode,prompt,expected in CASES:
        text=render(mode,prompt);ids=encode(llm,text,mode);require(1<=len(ids)<=96,"reference prefix budget")
        base=logits(llm,ids);generated=[];stopped=False
        for j in range(8):
            next_id=int(np.argmax(base if j==0 else logits(llm,ids+generated)))
            if next_id in EOS:stopped=True;break
            generated.append(next_id)
            # Raw completion is deliberately one token; chat gets up to eight.
            if mode=="raw":break
        decoded=decode(llm,generated)
        exp=encode(llm,expected,"raw");first_correct=None
        if len(exp)==1:
            p=probs(base);first_correct={"tokenId":exp[0],"rank":1+int(np.count_nonzero(base>base[exp[0]])),"probability":float(p[exp[0]])}
        correct=decoded==expected if mode=="raw" else decoded.strip().casefold()==expected.casefold()
        row={"id":ident,"mode":mode,"prompt":prompt,"expected":expected,"inputTokens":ids,"generatedTokens":generated,"output":decoded,"stoppedAtEos":stopped,"exactTextMatch":correct,"firstExpectedToken":first_correct}
        rows.append(row);print("SCALE_CASE",json.dumps({"model":spec["id"],"id":ident,"output":decoded,"exactTextMatch":correct}),flush=True)
        if ident not in plan["instrumentationCases"]:continue
        # Source chooses one actual continuation, larger models receive exactly
        # that text, irrespective of whether it was correct.
        if src is None:
            require(len(generated)==1,"source raw handoff token")
            continuation=decoded;handoff.append({"id":ident,"prompt":prompt,"continuation":continuation,"sourceInputTokens":ids,"sourceContinuationTokens":generated})
        else:
            c=next(x for x in src["cases"] if x["id"]==ident);require(c["prompt"]==prompt and isinstance(c["continuation"],str) and 1<=len(c["continuation"])<=64,"source handoff contract");continuation=c["continuation"]
        extended=encode(llm,text+continuation,mode)
        require(extended[:len(ids)]==ids and len(extended)>len(ids) and len(extended)<=32,"handoff boundary retokenized incompatibly")
        d=out/"transfer"/ident;d.mkdir(parents=True)
        initial=capture(llm,model,ids,d/"initial");after=capture(llm,model,extended,d/"after-source-text")
        transfer.append({"id":ident,"prompt":prompt,"sourceContinuation":continuation,"targetInputTokens":ids,"targetContinuationTokens":extended[len(ids):],"initial":initial,"afterSourceText":after,"passed":initial["passed"] and after["passed"]})
    if src is None:write(out/"handoff.json",{"schema":"neural.text-handoff@1","modelSha256":h,"planSha256":sha(out/"plan.json"),"cases":handoff,"scope":"Actual greedy source text, not a correctness label or hidden-state transfer."})
    report={"schema":"neural.scale-transfer@1","modelSha256":h,"adapter":spec,"planSha256":sha(out/"plan.json"),"sourceCapsuleSha256":plan["sourceCapsuleSha256"],"reference":{"runtime":"llama-cpp-python","version":llama_cpp.__version__,"platform":platform.platform(),"batch":32},"cases":rows,"transfer":transfer,"instrumentationPassed":all(x["passed"] for x in transfer),"summary":{"rawExact":sum(r["exactTextMatch"] for r in rows if r["mode"]=="raw"),"chatExact":sum(r["exactTextMatch"] for r in rows if r["mode"]=="chat"),"rawCases":6,"chatCases":6,"instrumentedPrefixes":4},"wallSeconds":time.monotonic()-start,"scope":"Twelve fixed illustrative prompts, exact greedy text and four independent full-logit checkpoints. Not an overall model-quality benchmark; handoff is text, not hidden-state or skill transfer."}
    write(out/"scale-transfer.json",report)
    del llm
    if map_all:
        m=manifest(model,h);publish(out/"manifest.json",m);a=atlas(model,m,out/"atlas.json")
        print("SCALE_ATLAS",json.dumps({"model":spec["id"],"tensors":m["tensorCount"],"storedScalars":m["storedScalars"],"atlasSha256":sha(out/"atlas.json")}),flush=True)
    require(sha(model)==h,"source changed")
    print("SCALE_TRANSFER",json.dumps({"model":spec["id"],"summary":report["summary"],"instrumentationPassed":report["instrumentationPassed"],"transfer":[{"id":x["id"],"initial":x["initial"]["metrics"],"after":x["afterSourceText"]["metrics"],"passed":x["passed"]} for x in transfer]}),flush=True)
    return report
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("model",type=Path);p.add_argument("output",type=Path);p.add_argument("--source",type=Path);p.add_argument("--map-all",action="store_true");a=p.parse_args();r=run(a.model,a.output,a.source,a.map_all);raise SystemExit(0 if r["instrumentationPassed"] else 2)
