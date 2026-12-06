"""P02: inspect verified owner configs and compare installed vanilla field shapes.
Owner JSON is recovered locally only; vanilla content is never copied out.
"""
import argparse
import collections
import hashlib
import json
import re
import tempfile
import zipfile
from pathlib import Path
from inventory import steam_libraries, safe, walk, text_file, vdf_value, APP_ID
from preserve import digest, ensure_path, zip_layout, MAX_MEMBERS

MAX_CONFIG=2*1024**2
CONFIGS=("zone_settings.json","objective_settings.json","regionDesc.json",
         "content_settings.json","level_desc.json")
INTEREST=re.compile(r"cargo|load|unload|trailer|gateway|spawn|truck|place|deliver|position|watchpoint|garage|storage",re.I)
IDENT=re.compile(r"^[A-Za-z_][A-Za-z0-9_:. -]{0,95}$")
EXPECTED={"downloads/plamer.6.zip":"65b4654aaaabc4b3639748cc99a617ae12e317e350122a9f0bdfa856feb6f8b3",
          "subscription/lagnerbay.pak":"b522cfbd094024a45b681db62f593c16650bb98e9558f7dc33169dd75e7cdaf5",
          "subscription/level_central_plamer.pak":"9ddc297041c70f9eb44ef2ff1cc03e19986a5e4d4b46a1ed8f0dd8887b08b4e7"}

def load_json(z,info):
    if info.file_size>MAX_CONFIG or info.flag_bits&1:
        raise ValueError("configuration size or encryption limit")
    with z.open(info) as f:
        data=f.read(MAX_CONFIG+1)
    if len(data)>MAX_CONFIG:
        raise ValueError("configuration size limit")
    return data,json.loads(data)

def kind(x):
    if x is None: return "null"
    return type(x).__name__

def clean_type(x):
    if isinstance(x,str) and IDENT.fullmatch(x): return x
    if isinstance(x,int): return str(x)
    return None

def shape(obj):
    """Structural signatures only, never copy original vanilla property values."""
    types=collections.Counter()
    fields=collections.Counter()
    interesting=collections.defaultdict(lambda: {"count":0,"fields":collections.Counter()})
    queue=[(obj,"$",None)]
    count=0
    while queue:
        v,path,parent=queue.pop()
        count+=1
        if count>100000: raise ValueError("structure traversal limit")
        if isinstance(v,dict):
            type_name=clean_type(v.get("SslType")) or parent
            explicit=clean_type(v.get("SslType"))
            if explicit: types[explicit]+=1
            group=explicit if explicit and INTEREST.search(explicit) else None
            if group:
                interesting[group]["count"]+=1
                nested=v.get("SslValue")
                # Many SSL records wrap their actual fields under SslValue.
                for container in (v,nested):
                    if isinstance(container,dict):
                        for k,val in container.items():
                            if isinstance(k,str) and IDENT.fullmatch(k):
                                interesting[group]["fields"][k+":"+kind(val)]+=1
            for k,val in v.items():
                if not isinstance(k,str): continue
                if IDENT.fullmatch(k) and INTEREST.search(k):
                    fields[k+":"+kind(val)]+=1
                queue.append((val,path+"."+k,type_name))
        elif isinstance(v,list):
            queue.extend((x,path+"[]",parent) for x in v)
    return {"nodes":count,"root_type":kind(obj),"ssl_types":dict(types.most_common(35)),
            "related_fields":dict(fields.most_common(35)),
            "target_types":{k:{"count":v["count"],"fields":dict(v["fields"].most_common(25))}
                            for k,v in sorted(interesting.items())[:25]}}

def open_archive(p):
    layout=zip_layout(p)
    if layout["format"]!="zip-candidate": raise ValueError("archive layout unsupported")
    z=zipfile.ZipFile(p)
    if len(z.infolist())>MAX_MEMBERS:
        z.close(); raise ValueError("archive member limit")
    return z

def config_entries(z):
    # A configuration may be at archive root or in a compiled subdirectory.
    return [x for x in z.infolist() if x.filename.replace("\\","/").rsplit("/",1)[-1] in CONFIGS]

def recover_owner(snapshot,out):
    root=snapshot/"originals"
    reports=[]
    for rel,expected in EXPECTED.items():
        p=ensure_path(root/Path(rel))
        if digest(p)!=expected: raise ValueError("snapshot hash mismatch")
        label=Path(rel).stem
        with open_archive(p) as z:
            seen=set()
            for entry in config_entries(z):
                leaf=entry.filename.replace("\\","/").rsplit("/",1)[-1]
                if leaf in seen: raise ValueError("ambiguous owner configuration name")
                seen.add(leaf)
                data,obj=load_json(z,entry)
                target=out/"owner-configs"/label/leaf
                target.parent.mkdir(parents=True,exist_ok=True)
                with target.open("xb") as f: f.write(data)
                reports.append({"archive":label,"config":leaf,"bytes":len(data),
                                "sha256":hashlib.sha256(data).hexdigest(),"shape":shape(obj)})
            if label=="plamer.6":
                for pak in ("lagnerbay.pak","level_central_plamer.pak"):
                    info=z.getinfo(pak)
                    if info.file_size>200*1024**2: raise ValueError("embedded PAK size limit")
                    h=hashlib.sha256(); count=0
                    with z.open(info) as f:
                        while True:
                            b=f.read(1024**2)
                            if not b: break
                            count+=len(b)
                            if count>info.file_size: raise ValueError("embedded PAK size mismatch")
                            h.update(b)
                    reports.append({"archive":label,"embedded_pak":pak,
                        "matches_subscription":h.hexdigest()==EXPECTED["subscription/"+pak],
                        "bytes":count})
    return reports

def game_locations():
    for library in steam_libraries():
        manifest=text_file(library/"steamapps"/("appmanifest_"+APP_ID+".acf"))
        name=vdf_value(manifest,"installdir")
        if not name or name in (".","..") or any(c in name for c in "/\\:"): continue
        game=library/"steamapps"/"common"/name
        if game.is_dir(): yield game,vdf_value(manifest,"buildid")

def priority(p):
    n=p.stem.lower()
    # Prefer base-game Michigan, Alaska, Taymyr and then other level files.
    pref=("level_us_01_01","level_us_01_02","level_us_02_01","level_us_02_02","level_ru_02_01")
    if n in pref:return (0,pref.index(n),n)
    if n.startswith("level_") and "xbox" not in n and "playstation" not in n:return (1,0,n)
    if n=="initial":return (2,0,n)
    if re.search(r"level|region|map",n):return (3,0,n)
    return (4,0,n)

def vanilla():
    reports=[]
    for game,build in game_locations():
        ensure_path(game)
        paks=[]
        for p in walk(game,depth=7,cap=50000):
            if p.is_file() and p.suffix.lower()==".pak":
                paks.append(p)
                if len(paks)>=1000:break
        paks.sort(key=priority)
        r={"build_id":build,"pak_count":len(paks),
           "pak_names_sample":[p.relative_to(game).as_posix() for p in paks[:40]],
           "archives_checked":[],"references":[]}
        for p in paks[:24]:
            rel=p.relative_to(game).as_posix()
            try:
                ensure_path(p)
                with open_archive(p) as z:
                    entries=config_entries(z)
                    r["archives_checked"].append({"archive":rel,"entries":len(z.infolist()),
                                                  "config_candidates":len(entries)})
                    for info in entries[:8]:
                        leaf=info.filename.replace("\\","/").rsplit("/",1)[-1]
                        if leaf not in ("zone_settings.json","objective_settings.json"):continue
                        _,obj=load_json(z,info)
                        # The receipt records derived field shapes only.
                        r["references"].append({"archive":rel,"config":leaf,"shape":shape(obj)})
                    if p.stem.lower()=="initial":
                        r["initial_related_xml_count"]=sum(bool(INTEREST.search(x.filename)) and x.filename.lower().endswith(".xml") for x in z.infolist())
                if len(r["references"])>=10:break
            except (OSError,ValueError,RuntimeError,NotImplementedError,zipfile.BadZipFile):
                r["archives_checked"].append({"archive":rel,"status":"unreadable-or-unsupported"})
        reports.append(r)
    return reports

def self_test():
    s=shape({"SslType":"ZonePropertyCargoLoading","SslValue":{"cargoType":"X","trailerSpawn":True}})
    assert s["target_types"]["ZonePropertyCargoLoading"]["fields"]["cargoType:str"]==1
    assert "X" not in json.dumps(s)
    with tempfile.TemporaryDirectory() as t:
        p=Path(t)/"map.pak"
        with zipfile.ZipFile(p,"w") as z:
            z.writestr("zone_settings.json",'{"SslType":"ZonePropertyCargoLoading","SslValue":{"cargoType":"X"}}')
        with p.open("ab") as f:f.write(b"\x00"*2000)
        with open_archive(p) as z:
            _,v=load_json(z,config_entries(z)[0])
            assert shape(v)["target_types"]
    print("PLAMER_P02_SELF_TEST_PASS")

def main():
    a=argparse.ArgumentParser()
    a.add_argument("--self-test",action="store_true")
    a.add_argument("--snapshot",type=Path)
    a.add_argument("--output",type=Path)
    args=a.parse_args()
    if args.self_test:
        self_test();return
    if not args.snapshot or not args.output:a.error("--snapshot and --output required")
    ensure_path(args.snapshot)
    ensure_path(args.output.parent)
    args.output.mkdir(exist_ok=False)
    owner=recover_owner(args.snapshot,args.output)
    refs=vanilla()
    result={"schema":"plamer.p02.reference-audit.v1","status":"references-found" if any(x["references"] for x in refs) else "blocked-no-vanilla-map-config-found",
            "owner":owner,"vanilla":refs}
    with (args.output/"receipt.json").open("x",encoding="utf-8") as f:
        json.dump(result,f,indent=2,ensure_ascii=True);f.write("\n")
    # Keep verbose receipt on the private host; compact shapes are printed for review.
    print("PLAMER_P02_RECEIPT "+json.dumps(result,ensure_ascii=True,separators=(",",":")))
    if result["status"].startswith("blocked"):raise SystemExit(2)

if __name__=="__main__":main()
