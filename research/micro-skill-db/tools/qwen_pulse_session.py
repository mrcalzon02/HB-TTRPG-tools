"""Local-only text-to-trace server and bounded greedy generation.
Use explicit paths; never expose model files or arbitrary filesystem paths via HTTP.
"""
import argparse, hashlib, json, re, uuid
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from tokenizers import Tokenizer
from qwen_pulse_trace import trace, SHA, sha, require

def run(model,tokenizer_path,prompt,steps,out,chat=False,overlay=None):
    require(isinstance(prompt,str) and 0<len(prompt)<=2048,"prompt length 1–2048 characters")
    require(type(steps) is int and 1<=steps<=3,"generation limit 1–3")
    require(type(chat) is bool,"chat mode boolean")
    require(sha(model)==SHA,"source model mismatch")
    tok=Tokenizer.from_file(str(tokenizer_path));tokenizer_hash=sha(tokenizer_path)
    require(tok.token_to_id("<|im_end|>")==151645 and tok.token_to_id("<|endoftext|>")==151643,"unexpected tokenizer special tokens")
    require(not any(s in prompt for s in ["<|im_start|>","<|im_end|>","<|endoftext|>"]),"literal control tokens not accepted")
    text=("<|im_start|>user\n"+prompt+"<|im_end|>\n<|im_start|>assistant\n") if chat else prompt
    ids=tok.encode(text,add_special_tokens=False).ids
    require(1<=len(ids) and len(ids)+steps-1<=32,"prompt plus generated prefix exceeds 32 tokens")
    if overlay is not None:
        from gguf import GGUFReader
        from qwen_overlay import validate
        require(len(json.dumps(overlay,allow_nan=False).encode())<=65536,"overlay size")
        reader=GGUFReader(str(model));validate(overlay,{t.name:t for t in reader.tensors},SHA);del reader
    require(not out.exists(),"session output directory already exists");out.mkdir(parents=True,exist_ok=False)
    if overlay is not None:(out/"overlay.json").write_text(json.dumps(overlay,sort_keys=True,separators=(",",":"),allow_nan=False))
    initial=ids.copy();generated=[];pulses=[]
    def label(i):
        return tok.decode([i],skip_special_tokens=False) if tok.id_to_token(i) is not None else "[unmapped token "+str(i)+"]"
    for n in range(steps):
        d=out/f"pulse-{n:02d}";r=trace(model,ids,len(ids)-1,d,overlay=overlay)
        for t in r["stages"][-1]["topTokens"]:t["text"]=label(t["id"])
        chosen=r["stages"][-1]["topTokens"][0]["id"]
        generated.append(chosen);r["chosenToken"]={"id":chosen,"text":label(chosen)}
        r["tokens"]=[{"id":i,"text":label(i)} for i in ids]
        (d/"trace.json").write_text(json.dumps(r,separators=(",",":"),allow_nan=False))
        pulses.append(r);ids=[*ids,chosen]
        if chosen in (151643,151645):break
    response=tok.decode(generated,skip_special_tokens=True)
    report={"schema":"qwen.pulse-session@1","modelSha256":SHA,"tokenizerSha256":tokenizer_hash,"prompt":prompt,"chat":chat,"intervention":pulses[0]["intervention"],"inputTokens":[{"id":i,"text":label(i)} for i in initial],"outputTokens":[{"id":i,"text":label(i)} for i in generated],"output":response,"pulses":pulses,"scope":"Greedy bounded generation using independent dequantized Qwen2 prefill. Recomputes prefix for each generated token; no KV cache. Only final input position retained in each pulse. No independent runtime equivalence asserted."}
    (out/"session.json").write_text(json.dumps(report,separators=(",",":"),allow_nan=False))
    return report

def serve(model,tokenizer,root,port):
    root.mkdir(parents=True,exist_ok=True)
    pages={"/": "qwen_pulse_viewer.html","/index.html":"qwen_pulse_viewer.html","/workstation":"neural_workstation.html",**{"/"+name:name for name in ("qwen_proximal_viewer.html","qwen_pulse_viewer.html","qwen_comparison_viewer.html","qwen_scalar_viewer.html","qwen_campaign_viewer.html","qwen_localization_viewer.html","neural_scale_comparison_viewer.html")}}
    pages={key:Path(__file__).with_name(name).read_bytes() for key,name in pages.items()}
    completed=set() # only sessions created successfully during this server lifetime
    class Handler(BaseHTTPRequestHandler):
        def send_json(self,status,data):
            b=json.dumps(data,separators=(",",":"),allow_nan=False).encode()
            self.send_response(status);self.send_header("Content-Type","application/json");self.send_header("Content-Length",str(len(b)));self.send_header("Cache-Control","no-store");self.end_headers();self.wfile.write(b)
        def do_GET(self):
            if self.path not in pages:self.send_error(404);return
            page=pages[self.path]
            self.send_response(200);self.send_header("Content-Type","text/html; charset=utf-8");self.send_header("Content-Length",str(len(page)));self.send_header("Cache-Control","no-store");self.send_header("X-Content-Type-Options","nosniff");self.end_headers();self.wfile.write(page)
        def do_POST(self):
            if self.path not in ("/trace","/inspect"):self.send_error(404);return
            try:
                require(self.headers.get("Host") in (f"127.0.0.1:{port}",f"localhost:{port}"),"local host only")
                require(self.headers.get("Origin") in (None,f"http://127.0.0.1:{port}",f"http://localhost:{port}"),"origin refused")
                require(self.headers.get("Content-Type","").split(";")[0]=="application/json","JSON required")
                n=int(self.headers.get("Content-Length","0"));require(0<n<=81920,"request size")
                p=json.loads(self.rfile.read(n));require(isinstance(p,dict),"request object")
                if self.path=="/inspect":
                    from qwen_scalar_inspect import inspect
                    ident=p.get("sessionId");pulse=p.get("pulse")
                    require(isinstance(ident,str) and re.fullmatch(r"[a-f0-9]{32}",ident) and ident in completed,"unknown live session")
                    require(type(pulse) is int and 0<=pulse<=2,"pulse index")
                    session=root/ident;d=session/f"pulse-{pulse:02d}"
                    require(d.is_dir() and not d.is_symlink() and not session.is_symlink(),"unknown pulse")
                    patch=session/"overlay.json";overlay=None
                    if patch.exists():
                        require(patch.is_file() and not patch.is_symlink() and patch.stat().st_size<=65536,"overlay file")
                        overlay=json.loads(patch.read_text())
                    report=inspect(model,d,p.get("stage"),p.get("row"),p.get("col"),p.get("rows"),p.get("cols"),overlay)
                else:
                    ident=uuid.uuid4().hex
                    report=run(model,tokenizer,p.get("prompt"),p.get("steps",1),root/ident,p.get("chat",False),p.get("overlay"))
                    completed.add(ident);report={**report,"sessionId":ident}
                self.send_json(200,report)
            except Exception as e:self.send_json(400,{"error":str(e)})
    with HTTPServer(("127.0.0.1",port),Handler) as server:
        print(f"Pulse explorer http://127.0.0.1:{port}",flush=True);server.serve_forever()

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("model",type=Path);p.add_argument("tokenizer",type=Path);p.add_argument("output",type=Path);p.add_argument("--prompt");p.add_argument("--steps",type=int,default=1);p.add_argument("--chat",action="store_true");p.add_argument("--overlay",type=Path);p.add_argument("--serve",action="store_true");p.add_argument("--port",type=int,default=8765);a=p.parse_args()
    if a.serve:serve(a.model,a.tokenizer,a.output,a.port)
    else:
        require(a.overlay is None or a.overlay.stat().st_size<=65536,"overlay size")
        r=run(a.model,a.tokenizer,a.prompt,a.steps,a.output,a.chat,json.loads(a.overlay.read_text()) if a.overlay else None)
        print("SESSION_COMPLETE",json.dumps({"inputTokens":r["inputTokens"],"outputTokens":r["outputTokens"],"output":r["output"],"pulses":len(r["pulses"])},ensure_ascii=True))
