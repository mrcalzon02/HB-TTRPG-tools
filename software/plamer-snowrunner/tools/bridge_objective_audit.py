"""E10e: recover original bridge/roadblock objective bindings and compare stock models."""
import argparse, collections, hashlib, io, json, re, zipfile
from pathlib import Path
from active_logistics_audit import FILES,filehash,member
from installed_cargo_catalog import read_xml
KEY=re.compile(r"bridge|road.?block|blockage|road.?clear|clear.?road|landslide|rock.?slide|debris|fallen.?tree|obstruction",re.I)
BIND=re.compile(r"model.?building|modelTag|stagesProgress|modelPlacementZones",re.I)
def walk(x,p="$"):
    q=[(x,p)]
    while q:
        v,p=q.pop();yield v,p
        if isinstance(v,dict):q.extend((c,p+"."+k) for k,c in v.items())
        elif isinstance(v,list):q.extend((c,p+"["+str(i)+"]") for i,c in enumerate(v))
def contexts(obj):
    result=[]
    for v,p in walk(obj):
        if not isinstance(v,dict):continue
        scalar={k:x for k,x in v.items() if isinstance(x,str)}
        matches=[k for k,x in scalar.items() if KEY.search(x)]
        bindings={k:x for k,x in v.items() if BIND.search(k) and x}
        if matches or bindings:result.append({"path":p,"matches":{k:scalar[k] for k in matches},"bindings":bindings,"record":v if matches and len(json.dumps(v))<16000 else None})
    return result
def main(a):
    for n,h in FILES.items():
        if filehash(a.mods/n)!=h:raise ValueError("baseline mismatch "+n)
    owner=[];tags=set();scene_hits={}
    with zipfile.ZipFile(a.mods/"plamer_test_47944911204.zip") as z:
        archives=[("region",z)]
        for alias in ("lgn911204","level_plamer_t911204"):
            with zipfile.ZipFile(io.BytesIO(member(z,alias+".pak",200*1024**2))) as m:
                for n in ("objective_settings.json","zone_settings.json"):
                    owner.append({"scope":alias,"file":n,"records":contexts(json.loads(member(m,n)))})
        for n in ("objective_settings.json","zone_settings.json"):
            owner.append({"scope":"region","file":n,"records":contexts(json.loads(member(z,n)))})
        for o in owner:
            for r in o["records"]:
                for v,p in walk(r):
                    if isinstance(v,dict):
                        for k,x in v.items():
                            if k.lower()=="modeltag" and isinstance(x,str) and x:tags.add(x)
        for alias in ("lgn911204","level_plamer_t911204"):
            with zipfile.ZipFile(io.BytesIO(member(z,alias+".pak",200*1024**2))) as m:
                data=member(m,"data_for_ssl.bin")
                scene_hits[alias]={tag:{"utf8":data.count(tag.encode()),"utf16le":data.count(tag.encode("utf-16le"))} for tag in sorted(tags)}
    stock_models=[];stock_bindings=[]
    with zipfile.ZipFile(a.initial) as z:
        for i in z.infolist():
            p=i.filename.replace(chr(92),"/");leaf=p.rsplit("/",1)[-1]
            if not re.search(r"(?:^|/)classes/models/",p,re.I) or not leaf.lower().endswith(".xml") or not KEY.search(leaf):continue
            root=read_xml(z,i)
            if root is None:continue
            subsets=[{"name":e.get("Name"),"default":e.get("IsDefault"),"child_tags":sorted({c.tag for c in e.iter() if c is not e})} for e in root.iter("Subset") if e.get("Name")]
            if subsets:stock_models.append({"class":leaf[:-4],"subsets":subsets,"dlc":"/_dlc/" in p.lower()})
    for p in sorted(a.initial.parent.glob("*.pak")):
        if not p.name.startswith("level_") or len(stock_bindings)>=30:continue
        try:
            with zipfile.ZipFile(p) as z:
                infos=[i for i in z.infolist() if i.filename.replace(chr(92),"/").rsplit("/",1)[-1]=="objective_settings.json"]
                if len(infos)!=1 or infos[0].file_size>8*1024**2:continue
                obj=json.loads(z.read(infos[0]))
                for r in contexts(obj):
                    if r["bindings"]:
                        # Only derived binding fields; never export stock objective prose.
                        stock_bindings.append({"map":p.stem,"path":r["path"],"bindings":r["bindings"]})
                        if len(stock_bindings)>=30:break
        except (OSError,ValueError,zipfile.BadZipFile):continue
    report={"schema":"plamer.e10e.bridge-objective.v1","owner":owner,"scene_tag_hits":scene_hits,"stock_model_states":stock_models,"stock_binding_examples":stock_bindings,"writes_to_game":False}
    with a.output.open("x",encoding="utf8") as f:json.dump(report,f,indent=2)
    print("PLAMER_E10E_OWNER "+json.dumps(owner,separators=(",",":")))
    print("PLAMER_E10E_TAGS "+json.dumps(scene_hits,separators=(",",":")))
    print("PLAMER_E10E_STOCK "+json.dumps({"models":stock_models,"bindings":stock_bindings},separators=(",",":")))
    print("PLAMER_E10E_SUMMARY "+json.dumps({"owner_records":sum(len(o["records"]) for o in owner),"model_tags":len(tags),"stock_models":len(stock_models),"stock_examples":len(stock_bindings)}))
def self_test():
    x={"contracts":{"Clear bridge":{"uiDesc":"Clear roadblock","modelBuildingSetting":{"modelTag":"bridge_tag","stagesProgress":{"0":"blocked","1":"clear"}}}}}
    r=contexts(x);assert len(r)==2 and any(v["bindings"] for v in r)
    print("PLAMER_E10E_SELF_TEST_PASS")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true")
    for n in ("mods","initial","output"):p.add_argument("--"+n,type=Path)
    a=p.parse_args()
    if a.self_test:self_test()
    else:main(a)
