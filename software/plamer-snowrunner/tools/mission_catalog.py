"""E10f: catalogue original playable region objectives and inspect editor source availability.
Never launches applications or edits installed files, saves, or editor sources.
"""
import argparse,collections,copy,hashlib,io,json,re,zipfile
from pathlib import Path
from active_logistics_audit import FILES,filehash,member
def walk(x,p="$"):
    q=[(x,p)]
    while q:
        v,p=q.pop();yield v,p
        if isinstance(v,dict):q.extend((c,p+"."+k) for k,c in v.items())
        elif isinstance(v,list):q.extend((c,p+"["+str(i)+"]") for i,c in enumerate(v))
def refs(x):
    return sorted({v["globalZoneId"] for v,p in walk(x) if isinstance(v,dict) and isinstance(v.get("globalZoneId"),str) and v["globalZoneId"]})
def actions(x):
    out=[]
    for k,v in x.items():
        if k.startswith("$") or not v:continue
        out.append({"kind":k,"data":v})
    return out
def objective(o,group):
    stages=[]
    for i,s in enumerate(o.get("stages",[])):
        stages.append({"stage":i+1,"description":s.get("uiDesc"),"actions":actions(s.get("actions") or {}),"spawnCargo":s.get("spawnCargoOnStageActive") or [],"zones":refs(s),"other":{k:v for k,v in s.items() if k not in ("actions","spawnCargoOnStageActive","uiDesc") and v}})
    return {"group":group,"name":o.get("name"),"description":o.get("uiDesc"),"task_giver":o.get("taskGiverZone"),"dependencies":o.get("blockerObjectives"),"rewards":o.get("rewards"),"model":o.get("model"),"zones":refs(o),"stages":stages}
def extract(obj):
    root=obj["SslValue"];result=[]
    for key,items in root.items():
        if isinstance(items,list):
            for o in items:
                if isinstance(o,dict) and ("stages" in o or "taskGiverZone" in o or "rewards" in o):
                    result.append(objective(o,key))
    return result
def source_inventory(media):
    out=[]
    pre=media/"prebuild";levels=media/"levels"
    for base in (pre,levels):
        if not base.is_dir():continue
        for p in sorted(base.iterdir()):
            if not re.search(r"plamer|palmer|lagner|lgn911204",p.name,re.I) or p.is_symlink():continue
            if p.is_file():
                if p.suffix.lower()==".xml":out.append({"root":base.name,"name":p.name,"kind":"root-xml","bytes":p.stat().st_size})
                continue
            if not p.is_dir():continue
            files=[f for f in p.iterdir() if f.is_file() and not f.is_symlink()]
            out.append({"root":base.name,"name":p.name,"kind":"directory","file_count":len(files),"zone_xml":any(f.name.lower()=="_zones.xml" for f in files),"xml_names":[f.name for f in files if f.suffix.lower()==".xml"][:25],"terrain_texture_count":sum(f.suffix.lower() in (".dds",".tga",".png",".raw") for f in files),"scene_bin":any(f.name=="data_for_ssl.bin" for f in files)})
    return out
def main(a):
    for n,h in FILES.items():
        if filehash(a.mods/n)!=h:raise ValueError("baseline mismatch "+n)
    local={};regional=[];root_keys=[]
    with zipfile.ZipFile(a.mods/"plamer_test_47944911204.zip") as z:
        obj=json.loads(member(z,"objective_settings.json"));root_keys=list(obj["SslValue"]);regional=extract(obj)
        for alias in ("lgn911204","level_plamer_t911204"):
            with zipfile.ZipFile(io.BytesIO(member(z,alias+".pak",200*1024**2))) as m:
                local[alias]=extract(json.loads(member(m,"objective_settings.json")))
    result={"schema":"plamer.e10f.mission-catalog.v1","regional":regional,"local":local,"regional_root_keys":root_keys,"editor_source_inventory":source_inventory(a.mods.parent),"writes_to_game":False,"native_editor_open_verified":False}
    with a.output.open("x",encoding="utf8") as f:json.dump(result,f,indent=2,ensure_ascii=False)
    print("PLAMER_E10F_MISSIONS "+json.dumps(regional,separators=(",",":"),ensure_ascii=True))
    print("PLAMER_E10F_EDITOR "+json.dumps(result["editor_source_inventory"],separators=(",",":")))
    print("PLAMER_E10F_SUMMARY "+json.dumps({"regional":dict(collections.Counter(x["group"] for x in regional)),"local":{k:dict(collections.Counter(x["group"] for x in v)) for k,v in local.items()},"root_keys":root_keys}))
def self_test():
    x={"SslValue":{"tasksSettings":[{"name":"Bridge","stages":[{"actions":{"zoneToFill":[{"globalZoneId":{"globalZoneId":"m || z"}}]}}],"model":{"modelTag":"a"}}]}}
    r=extract(x);assert len(r)==1 and r[0]["stages"][0]["zones"]==["m || z"] and r[0]["model"]["modelTag"]=="a"
    print("PLAMER_E10F_SELF_TEST_PASS")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true");p.add_argument("--mods",type=Path);p.add_argument("--output",type=Path);a=p.parse_args()
    if a.self_test:self_test()
    else:main(a)
