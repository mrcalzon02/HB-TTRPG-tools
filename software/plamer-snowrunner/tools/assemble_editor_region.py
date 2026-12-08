"""E10h: assemble a recoverable editor handoff from accepted source archive and exact region export.
No changes to Media, no launch, no claim of recovered scenery or native region packing.
"""
import argparse,collections,hashlib,json,re,zipfile
from pathlib import Path
from active_logistics_audit import filehash,digest
from mission_catalog import extract
ARCHIVE="0a9c6be85ff56c96cce053a913dfcdd7ee2b3ba0c462f6392ccd85383c5ea799"
PINS={"region/regionDesc.json":"d4f5f0b53cf6705b124a81a4968a00388eef94012339ffea466e42f5ab695fa6","region/zone_settings.json":"7b44dbfcf18b7d7128bd21c45a6f5f7a756f2e922cf97d84d0b5551b540fefed","region/objective_settings.json":"ddaa1f80a7ae7991a9dcd61351707d4fd04f5b046005c31bb43ee1d5134b3240","maps/lgn911204/zone_settings.json":"543f82f2e16098efc1e0cc7bc0323cd5cd7d50a1235d44c476526c3e1e888b83","maps/lgn911204/objective_settings.json":"ca7f2cf69cb104a37e785e8ebc27138e56fe16c8741b7520febc3ec8816615e4","maps/level_plamer_t911204/zone_settings.json":"6968d5f7534c766c01e2a23929004e9c5d125e5e95e5cf85671725cfc5b54a7f","maps/level_plamer_t911204/objective_settings.json":"77c3e22f51b4b84b9343020ecb2a77c3d192ab44511f6c359926fb9f3c29f4b4"}
ALIASES={"lgn911204":"level_plamer_e04_full_lagner_47897672822","level_plamer_t911204":"level_plamer_e04_full_central_47893071899","Plamer_test_47944911204":"Plamer_editor_recovery"}
def safe(p):return all(re.fullmatch(r"[A-Za-z0-9_. -]+",x) and x not in (".","..") for x in p.split("/"))
def remap(x,m):
    rx=re.compile(r"(?<![A-Za-z0-9_])(?:"+"|".join(re.escape(k) for k in sorted(m,key=len,reverse=True))+r")(?![A-Za-z0-9_])")
    def f(v):
        if isinstance(v,str):return rx.sub(lambda match:m[match.group()],v)
        if isinstance(v,list):return [f(z) for z in v]
        if isinstance(v,dict):
            out={f(k):f(z) for k,z in v.items()}
            if len(out)!=len(v):raise ValueError("key collision")
            return out
        return v
    return f(x)
def encode(o):return (json.dumps(o,ensure_ascii=False,indent=2)+"\n").encode()
def main(a):
    if filehash(a.archive)!=ARCHIVE:raise ValueError("source archive mismatch")
    files={};source_counts=collections.Counter();original_configs={}
    with zipfile.ZipFile(a.archive) as z:
        if len(z.infolist())!=389 or len(set(z.namelist()))!=389:raise ValueError("source entry count")
        manifest=json.loads(z.read("manifest.json"))
        expected={v["path"]:v for v in manifest["entries"]}
        if set(expected)|{"manifest.json"}!=set(z.namelist()):raise ValueError("manifest membership")
        for i in z.infolist():
            if not safe(i.filename) or i.file_size>32*1024**2:raise ValueError("archive entry bounds")
            if not i.filename.startswith("editor-prebuild/"):continue
            b=z.read(i);r=expected[i.filename]
            if len(b)!=r["bytes"] or digest(b)!=r["sha256"]:raise ValueError("source member drift")
            name=i.filename[len("editor-prebuild/"):].split("/")[0].removesuffix(".xml")
            if name not in ALIASES.values():raise ValueError("unexpected source identity")
            files["Media/prebuild/"+i.filename[len("editor-prebuild/"):]]=b;source_counts[name]+=1
    if source_counts!={ALIASES["lgn911204"]:189,ALIASES["level_plamer_t911204"]:186}:raise ValueError("source count mismatch")
    for name,h in PINS.items():
        p=a.handoff/name;b=p.read_bytes()
        if digest(b)!=h:raise ValueError("regional export mismatch "+name)
        original_configs[name]=json.loads(b)
        v=remap(original_configs[name],ALIASES)
        if remap(v,{b:a for a,b in ALIASES.items()})!=original_configs[name]:raise ValueError("alias inverse mismatch")
        files["original-configs/"+name]=b
        if name.startswith("maps/"):
            _,alias,leaf=name.split("/")
            dest="Media/levels/"+ALIASES[alias]+"/"+leaf
        else:dest="region-import-candidate/"+name.split("/")[-1]
        files[dest]=encode(v)
    objectives=json.loads(files["region-import-candidate/objective_settings.json"])
    all_obj=extract(objectives)
    if dict(collections.Counter(o["group"] for o in all_obj))!={"contractsSettings":11,"tasksSettings":10}:raise ValueError("mission count drift")
    zone=json.loads(files["region-import-candidate/zone_settings.json"])["SslValue"]["data"]
    maps=zone[ALIASES["Plamer_test_47944911204"]]["mapDescs"]
    expected={"~#@%$`*"+ALIASES[k]+"~#@%$`*":n for k,n in (("lgn911204",36),("level_plamer_t911204",52))}
    known={}
    for m in maps:
        alias=m["name"].removeprefix("~#@%$`*").removesuffix("~#@%$`*")
        local=json.loads(files["Media/levels/"+alias+"/zone_settings.json"])["SslValue"]
        ids={x["name"] for x in m["zoneDesc"]}|{x["name"] for x in local["zoneDesc"]}
        if len(ids)!=expected[m["name"]]:raise ValueError("zone count drift")
        known[m["name"]]=ids
    for o in all_obj:
        for r in o["zones"]:
            m,z=r.split(" || ",1)
            if z not in known.get(m,set()):raise ValueError("mission link unresolved")
    files["README.txt"]=("PLAMER EDITOR REGION HANDOFF - PARTIAL SOURCE RECOVERY\n"
        "Use a separate workspace. Do not overwrite the playable region.\n"
        "Media/prebuild: previous accepted terrain, 88 locators and 18 vehicle placements.\n"
        "Media/levels: remapped zone and objective source JSON.\n"
        "region-import-candidate: remapped region descriptors; native Region Settings save/import and pack remain unverified.\n"
        "Scenery, roads, vegetation, objective model placement and active truck state require separate recovery.\n"
        "This archive is NOT a release or fully recovered editable map.\n").encode()
    receipt={"schema":"plamer.e10h.editor-region-handoff.v1","source_counts":dict(source_counts),"aliases":ALIASES,"objective_count":len(all_obj),"zone_count":sum(map(len,known.values())),"mission_refs_resolved":True,"inverse_config_alias_exact":True,"source_archive_sha256":ARCHIVE,"complete_original_scenery":False,"native_region_pack_verified":False,"writes_to_game":False,"entries":[{"path":k,"sha256":digest(b),"bytes":len(b)} for k,b in sorted(files.items())]}
    files["handoff-manifest.json"]=encode(receipt)
    with zipfile.ZipFile(a.output,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for k,b in sorted(files.items()):z.writestr(k,b)
    with zipfile.ZipFile(a.output) as z:
        if set(z.namelist())!=set(files) or any(digest(z.read(k))!=digest(v) for k,v in files.items()):raise ValueError("archive readback")
    print("PLAMER_E10H_RESULT "+json.dumps({k:v for k,v in receipt.items() if k!="entries"}|{"archive_sha256":filehash(a.output),"archive_bytes":a.output.stat().st_size,"entry_count":len(files)},separators=(",",":")))
def self_test():
    v={"Plamer_test_47944911204":{"level":"~#@%$`*lgn911204~#@%$`* || From Central","untouched":"lgn911204_suffix"}}
    w=remap(v,ALIASES)
    assert remap(w,{b:a for a,b in ALIASES.items()})==v and w!=v
    assert safe("editor-prebuild/map.xml") and not safe("x/../y")
    print("PLAMER_E10H_SELF_TEST_PASS")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true")
    for n in ("archive","handoff","output"):p.add_argument("--"+n,type=Path)
    a=p.parse_args()
    if a.self_test:self_test()
    else:main(a)
