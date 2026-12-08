"""Stage both recovered islands for native editor acceptance, with unique names.
Never overwrite existing editor projects, installed packages, or saves.
"""
import argparse,hashlib,json,re,stat,zipfile
from pathlib import Path
import xml.etree.ElementTree as ET
from assemble_editor_region import remap,ALIASES
from active_logistics_audit import filehash,digest
PIN="564808c456c68ce9f67e531ca9d8a4be2c2404d98ae08027870b2aca73ca030c"
def safe(p):
    for q in [p,*p.parents]:
        if q.exists() and (q.is_symlink() or getattr(q.lstat(),"st_file_attributes",0)&1024):raise ValueError("reparse point "+str(q))
    return p
def write(p,b):
    safe(p);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb") as f:f.write(b)
    if digest(p.read_bytes())!=digest(b):raise ValueError("readback")
def enc(v):return (json.dumps(v,indent=2,ensure_ascii=False)+"\n").encode()
def main(a):
    if not re.fullmatch(r"[0-9]{5,15}",a.run):raise ValueError("run ID")
    if filehash(safe(a.archive))!=PIN:raise ValueError("accepted archive hash")
    names={ALIASES["lgn911204"]:"level_plamer_e04_full_lagner_"+a.run,ALIASES["level_plamer_t911204"]:"level_plamer_e04_full_central_"+a.run,"Plamer_editor_recovery":"Plamer_editor_"+a.run}
    pre=safe(a.media/"prebuild");levels=safe(a.media/"levels");mods=safe(a.media/"Mods")
    if not all(p.is_dir() for p in (pre,levels,mods)):raise ValueError("editor root missing")
    files={};receipts={}
    with zipfile.ZipFile(a.archive) as z:
        m=json.loads(z.read("handoff-manifest.json"))
        for r in m["entries"]:
            if digest(z.read(r["path"]))!=r["sha256"]:raise ValueError("archive member drift")
        for old,new in names.items():
            if old=="Plamer_editor_recovery":continue
            for p in (pre/new,pre/(new+".xml"),levels/new,levels/(new+".zip"),mods/(new+".pak"),mods/(new+".zip")):
                if p.exists():raise FileExistsError(str(p))
            source="Media/prebuild/"+old
            ids=[]
            for i in z.infolist():
                p=i.filename
                if p!=source+".xml" and not p.startswith(source+"/"):continue
                if any(not re.fullmatch(r"[A-Za-z0-9_. -]+",x) or x in (".","..") for x in p.split("/")):raise ValueError("unsafe member")
                b=z.read(i)
                if p.endswith(".xml") and p==source+".xml":
                    c=b.replace(old.encode(),new.encode())
                    if c.replace(new.encode(),old.encode())!=b:raise ValueError("root inverse")
                    b=c
                if p==source+"/_zones.xml":
                    ids=[e.get("Id") for e in ET.fromstring(b).findall("Zone")]
                files[pre/(new+p[len(source):])]=b
            if len(ids)!=(36 if "_lagner_" in new else 52) or len(set(ids))!=len(ids):raise ValueError("locator count")
            for n in ("zone_settings.json","objective_settings.json"):
                obj=json.loads(z.read("Media/levels/"+old+"/"+n))
                mapped=remap(obj,names)
                if remap(mapped,{v:k for k,v in names.items()})!=obj:raise ValueError("config inverse")
                files[levels/new/n]=enc(mapped)
            receipts[new]={"fixture":new,"zone_ids":ids,"source_archive_sha256":PIN}
        for n in ("regionDesc.json","zone_settings.json","objective_settings.json"):
            obj=json.loads(z.read("region-import-candidate/"+n))
            mapped=remap(obj,names)
            if remap(mapped,{v:k for k,v in names.items()})!=obj:raise ValueError("region inverse")
            files[a.output/"regional-candidate"/n]=enc(mapped)
    # Preflight all targets before any write. Do not overwrite.
    for p in files:
        safe(p)
        if p.exists():raise FileExistsError(str(p))
    # Root descriptors written last, so the editor does not discover partial projects.
    for p,b in sorted(files.items(),key=lambda item:item[0].parent==pre and item[0].suffix==".xml"):write(p,b)
    for name,r in receipts.items():
        write(a.output/name/"central-zone-stage.json",enc(r))
    write(a.output/"native-stage.json",enc({"fixtures":list(receipts),"region":names["Plamer_editor_recovery"],"files":len(files),"native_verified":False}))
    print("PLAMER_E10K_STAGE "+json.dumps({"fixtures":list(receipts),"region":names["Plamer_editor_recovery"],"files":len(files)}))
if __name__=="__main__":
    p=argparse.ArgumentParser()
    for n in ("archive","media","output"):p.add_argument("--"+n,type=Path,required=True)
    p.add_argument("--run",required=True);main(p.parse_args())
