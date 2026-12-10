"""Read-only, bounded GGUF inventory and resumable content-addressed tensor atlas.
Architecture-specific execution is deliberately outside this generic storage index.
"""
import argparse,hashlib,json,math,os,tempfile
from pathlib import Path
from gguf import GGUFReader

def require(v,m):
    if not v:raise ValueError(m)
def sha(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda:f.read(8*1024*1024),b""):h.update(chunk)
    return h.hexdigest()
def canonical(v):return json.dumps(v,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def digest(v):return hashlib.sha256(canonical(v)).hexdigest()
def publish(p,obj):
    b=canonical(obj);p.parent.mkdir(parents=True,exist_ok=True)
    if p.exists():
        require(p.is_file() and not p.is_symlink() and p.read_bytes()==b,"immutable receipt conflict: "+str(p));return
    fd,tmp=tempfile.mkstemp(dir=p.parent,prefix=".pending-")
    try:
        with os.fdopen(fd,"wb") as f:f.write(b);f.flush();os.fsync(f.fileno())
        try:os.link(tmp,p)
        except FileExistsError:require(p.read_bytes()==b,"concurrent receipt conflict")
    finally:os.unlink(tmp)
def candidates(root,max_files,max_entries):
    found=[];entries=0
    def fail(e):raise e
    for base,dirs,files in os.walk(root,followlinks=False,onerror=fail):
        entries+=len(dirs);require(entries<=max_entries,"directory entry budget exceeded")
        dirs[:]=sorted(d for d in dirs if not (Path(base)/d).is_symlink())
        for name in sorted(files):
            entries+=1;require(entries<=max_entries,"directory entry budget exceeded")
            p=Path(base)/name
            if p.suffix.lower()==".gguf" and not p.is_symlink() and p.is_file():
                found.append(p);require(len(found)<=max_files,"model file budget exceeded")
    return found
def manifest(p,h):
    reader=GGUFReader(str(p));rows=[]
    require(0<len(reader.tensors)<=100000,"tensor count budget")
    names=set()
    for i,t in enumerate(reader.tensors):
        shape=[int(x) for x in reversed(t.shape)];count=int(t.n_elements)
        require(t.name not in names and shape and all(x>0 for x in shape) and math.prod(shape)==count,"tensor shape/name")
        names.add(t.name);rows.append({"ordinal":i,"name":t.name,"shape":shape,"storedScalars":count,"quantization":t.tensor_type.name,"storedBytes":int(t.n_bytes)})
    # Preserve field names and scalar architecture values when safely decoded.
    fields={}
    for k,f in reader.fields.items():
        if k.startswith("general.") or (not k.startswith("tokenizer.") and k.endswith((".block_count",".embedding_length",".head_count",".head_count_kv",".feed_forward_length",".context_length"))):
            try:
                v=f.contents()
                if hasattr(v,"item"):v=v.item()
                if isinstance(v,(str,int,bool)) or isinstance(v,float) and math.isfinite(v):fields[k]=v
            except (ValueError,TypeError,AttributeError):pass
    return {"schema":"neural.archive-model@1","modelSha256":h,"sourceBytes":p.stat().st_size,"metadata":fields,"metadataKeys":sorted(reader.fields),"tensorCount":len(rows),"storedScalars":sum(t["storedScalars"] for t in rows),"tensors":rows,"scope":"GGUF stored tensor index; no inferred functional graph or tokenizer equivalence"}
def atlas(p,m,out):
    from qwen_weight_map import measure
    h=m["modelSha256"];reader=GGUFReader(str(p));records=[]
    for t in reader.tensors:
        require(len(t.shape) in (1,2),"atlas rank unsupported: "+t.name)
        records.append(measure(t))
    require(len(records)==m["tensorCount"] and sum(t["count"] for t in records)==m["storedScalars"],"atlas conservation")
    require(sha(p)==h,"source changed during atlas")
    a={"schema":"neural.archive-atlas@1","modelSha256":h,"manifestSha256":digest(m),"method":"all dequantized scalar values, up to 40x40 partition, RMS/signed mean/extrema/zero fraction","tensors":records}
    publish(out,a);return a
def scan(root,out,max_files,max_entries,max_bytes,map_all):
    require(root.is_dir() and not root.is_symlink(),"explicit source directory required")
    root=root.resolve();out=out.resolve();require(root!=out and root not in out.parents and out not in root.parents,"source and index directories must be disjoint")
    files=candidates(root,max_files,max_entries);size=sum(p.stat().st_size for p in files);require(size<=max_bytes,"source byte budget exceeded")
    seen={};errors=[]
    for p in files:
        rel=p.relative_to(root).as_posix();h=None
        try:
            h=sha(p)
            if h in seen:
                seen[h]["aliases"].append(rel);continue
            m=manifest(p,h);require(sha(p)==h,"source changed during indexing")
            base=out/"models"/h;publish(base/"manifest.json",m)
            row={"modelSha256":h,"aliases":[rel],"sourceBytes":m["sourceBytes"],"tensorCount":m["tensorCount"],"storedScalars":m["storedScalars"],"manifestSha256":digest(m),"structure":"indexed","atlas":"not-requested"}
            seen[h]=row
            if map_all:
                ap=base/"atlas.json"
                if ap.exists():
                    require(not ap.is_symlink(),"atlas symlink")
                    a=json.loads(ap.read_text());require(a.get("schema")=="neural.archive-atlas@1" and a.get("modelSha256")==h and a.get("manifestSha256")==digest(m),"cached atlas identity")
                    require(len(a["tensors"])==m["tensorCount"] and all(x["name"]==y["name"] and x["shape"]==y["shape"] and x["count"]==y["storedScalars"] for x,y in zip(a["tensors"],m["tensors"])),"cached atlas tensor coverage")
                else:a=atlas(p,m,ap)
                row["atlas"]="mapped";row["atlasSha256"]=digest(a)
        except Exception as e:
            errors.append({"path":rel,"error":str(e)})
            if h in seen and seen[h]["aliases"]==[rel] and map_all:seen[h]["atlas"]="failed"
    rows=sorted(seen.values(),key=lambda x:x["modelSha256"])
    body={"schema":"neural.archive-inventory@1","sourceRootLabel":root.name,"filesDiscovered":len(files),"uniqueModels":len(rows),"sourceBytesScanned":size,"uniqueSourceBytes":sum(x["sourceBytes"] for x in rows),"models":rows,"errors":errors,"mappingRequested":map_all,"scope":"explicit scanned local directory only; no remote archive inventory, no source copies or changes"}
    ident=digest(body);publish(out/"inventories"/(ident+".json"),body);print("ARCHIVE_INDEX",json.dumps({"inventorySha256":ident,"files":len(files),"unique":len(rows),"mapped":sum(x["atlas"]=="mapped" for x in rows),"errors":errors}),flush=True);return body
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("root",type=Path);p.add_argument("output",type=Path);p.add_argument("--max-files",type=int,default=64);p.add_argument("--max-entries",type=int,default=100000);p.add_argument("--max-bytes",type=int,default=20*1024**3);p.add_argument("--map-all",action="store_true");a=p.parse_args()
    require(1<=a.max_files<=4096 and 1<=a.max_entries<=1000000 and 1<=a.max_bytes<=1024**4,"inventory limits")
    r=scan(a.root,a.output,a.max_files,a.max_entries,a.max_bytes,a.map_all);raise SystemExit(2 if r["errors"] else 0)
