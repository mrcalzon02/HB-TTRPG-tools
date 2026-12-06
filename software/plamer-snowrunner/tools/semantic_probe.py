"""P03a: inspect recovered zone records, scene metadata and candidate editor sources.
Read-only against all original data. Raw stock assets and binary bytes never leave host.
"""
import argparse
import collections
import hashlib
import json
import os
import re
import struct
import tempfile
import zipfile
from pathlib import Path
from inventory import known_folder, safe, walk
from preserve import ensure_path, digest, zip_layout
from reference_audit import EXPECTED, game_locations, open_archive

CONFIG_HASHES={
"plamer.6/zone_settings.json":"eb74ccc0e7341e73072b9156c7767d2597da330f18d8f3d6d650f475801224a6",
"plamer.6/objective_settings.json":"f38e6fb9dea8418d1c82feac45f76be391a5f8b9ad69835ccb7a8defb440031d",
"plamer.6/regionDesc.json":"c106365968e0f9c28693091e1c061465bd3f0c71c448316266692b95004f0a1d",
"lagnerbay/zone_settings.json":"30ad59f11dd6bfbc52a9f9772bb44e367a39f79e4abcaa090354eb406b1750fa",
"lagnerbay/objective_settings.json":"658c6dc2ca799210a71823767f707119b5c13b2c0ab514a95d8194f4a0ce6da7",
"level_central_plamer/zone_settings.json":"bf6c1c7f6c31dcda5ed0c8982126e66e293f7bcc8c6cd5572e4bdb60ef82d982",
"level_central_plamer/objective_settings.json":"32914146fb8dee05bae53be708b6d52d9f9536e33e67ba778251a8c151c0ec0a"}
PROPS={"ZonePropertyCargoLoading","ZonePropertyManualLoading","ZonePropertyTrailerAttach","ZonePropertyGateway","ZonePropertyGarageEntrance","ZonePropertyGarageExit","ZonePropertyStorehouseCraft"}
LINKS={"platformId","extraZoneToPlaceTrucks","extraZoneToPlaceWinch","levelZoneLink","globalZoneId","globalZoneDeliveryId","interactionZoneUid","interactionZoneId","additionalUnloadZones","additionalDeliveryZones"}
IDENT=re.compile(r"^[A-Za-z0-9_.: /-]{1,120}$")
MAP_NAME=re.compile(r"plamer|palmer|lagner",re.I)
MAX_BIN=8*1024**2

def small(x,depth=0):
    if depth>5:return "<nested>"
    if isinstance(x,str):return x if IDENT.fullmatch(x) or not x else "<nonidentifier>"
    if x is None or isinstance(x,(int,float,bool)):return x
    if isinstance(x,list):return [small(v,depth+1) for v in x[:20]]
    if isinstance(x,dict):return {k:small(v,depth+1) for k,v in list(x.items())[:30] if IDENT.fullmatch(k)}
    return "<other>"

def traverse(x):
    stack=[(x,"$",[])]
    count=0
    while stack:
        v,p,anc=stack.pop()
        count+=1
        if count>150000:raise ValueError("JSON traversal limit")
        yield v,p,anc
        if isinstance(v,dict):
            for k,child in reversed(list(v.items())):
                stack.append((child,p+"."+k,anc+[(p,v)]))
        elif isinstance(v,list):
            for i,child in reversed(list(enumerate(v))):
                stack.append((child,p+"["+str(i)+"]",anc))

def near_ids(anc):
    result=[]
    for path,v in reversed(anc[-8:]):
        ids={}
        for k,x in v.items():
            if isinstance(x,(str,int)) and re.search(r"(^id$|uid|^name$|zoneid|mapid|levelid|^level$|^map$)",k,re.I):
                ids[k]=small(x)
        if ids:result.append({"path":path,"ids":ids})
    return result[:4]

def inspect_config(obj,label):
    props=[];links=[];containers=[];all_types=collections.Counter()
    for v,p,anc in traverse(obj):
        if not isinstance(v,dict):continue
        for k,x in v.items():
            if k.startswith("ZoneProperty"):
                all_types[k]+=1
            if k in PROPS and isinstance(x,dict):
                props.append({"path":p+"."+k,"type":k,"ancestors":near_ids(anc+[(p,v)]),"settings":small(x)})
            if k in LINKS and x not in (None,"",[],{}):
                links.append({"path":p+"."+k,"key":k,"value":small(x),"ancestors":near_ids(anc+[(p,v)])})
        if len(containers)<25 and (p.count(".")+p.count("[")<=3):
            containers.append({"path":p,"keys":list(v)[:30],"lists":{k:len(a) for k,a in v.items() if isinstance(a,list)},"dicts":{k:len(a) for k,a in v.items() if isinstance(a,dict)}})
    return {"config":label,"containers":containers,"property_counts":dict(all_types),
            "properties":props[:200],"property_total":len(props),
            "links":links[:250],"link_total":len(links)}

def load_configs(audit):
    results={}
    for rel,expected in CONFIG_HASHES.items():
        p=ensure_path(audit/"owner-configs"/Path(rel))
        if p.stat().st_size>2*1024**2 or digest(p)!=expected:raise ValueError("owner config hash mismatch")
        results[rel]=json.loads(p.read_bytes())
    return results

def scene_probe(p,owner_ids):
    result={"archive":p.name}
    with open_archive(p) as z:
        names={x.filename.replace("\\","/"):x for x in z.infolist()}
        info=names.get("[scene]/data_for_ssl.bin")
        if not info or info.file_size>MAX_BIN or info.flag_bits&1:
            return {**result,"status":"missing-or-size-limit"}
        with z.open(info) as f:data=f.read(MAX_BIN+1)
        if len(data)>MAX_BIN:raise ValueError("scene metadata size limit")
        # No raw data or arbitrary strings exported. Count only fixed known tokens
        # and identify matching identifiers supplied by our owner configs.
        tokens=("ZonePropertyCargoLoading","ZonePropertyManualLoading","ZonePropertyTrailerAttach",
                "ZonePropertyGateway","platformId","extraZoneToPlaceTrucks","globalZoneId",
                "zone","cargo","trailer","gateway")
        hits={}
        for token in tokens:
            hits[token]={"ascii":len(re.findall(re.escape(token.encode()),data,re.I)),
                         "utf16le":len(re.findall(re.escape(token.encode("utf-16le")),data,re.I))}
        found=[]
        for token in owner_ids:
            if len(token)<4:continue
            if token.encode("utf8") in data or token.encode("utf-16le") in data:
                found.append(token)
        return {**result,"status":"readable-metadata","bytes":len(data),
                "sha256":hashlib.sha256(data).hexdigest(),
                "first16_hex":data[:16].hex(),"zero_fraction":round(data.count(0)/max(len(data),1),5),
                "known_token_hits":hits,"owner_id_matches":found[:100],
                "scene_member_bytes":names["[scene]/data.stg"].file_size if "[scene]/data.stg" in names else None}

def collect_ids(configs):
    ids=set()
    for obj in configs.values():
        for v,_,_ in traverse(obj):
            if not isinstance(v,dict):continue
            for k,x in v.items():
                if isinstance(x,str) and IDENT.fullmatch(x) and 4<=len(x)<=100:
                    if re.search(r"zone|platform|uid|^id$|^name$",k,re.I):ids.add(x)
    return sorted(ids)[:1200]

def source_scan():
    home=Path.home()
    docs=known_folder("Personal",home/"Documents")
    downloads=known_folder("{374DE290-123F-4565-9164-39C4925E467B}",home/"Downloads")
    desktop=known_folder("Desktop",home/"Desktop")
    roots={"documents":docs,"downloads":downloads,"desktop":desktop}
    for env in ("OneDrive","OneDriveConsumer"):
        val=os.environ.get(env)
        if val:
            p=Path(val)
            if p.is_dir():roots[env]=p/"Documents"
    rows=[]
    for name,root in roots.items():
        if not root.is_dir():continue
        try:ensure_path(root)
        except ValueError:continue
        found=[];visited=0
        # No file contents read. Only related map names and editor source files.
        for p in walk(root,depth=8,cap=30000):
            visited+=1
            rel=p.relative_to(root).as_posix()
            if not MAP_NAME.search(rel):continue
            if p.is_file() and (p.suffix.lower() in {".xml",".zip",".7z",".rar"} or p.name in ("zone_settings.json","objective_settings.json")):
                if len(found)<100:found.append({"relative":rel,"bytes":p.stat().st_size})
        rows.append({"root":name,"visited":visited,"limit_hit":visited>=30000,"candidates":found})
    return rows

def run(snapshot,audit,out):
    ensure_path(snapshot);ensure_path(audit)
    configs=load_configs(audit)
    ids=collect_ids(configs)
    owner=[]
    for rel in ("subscription/lagnerbay.pak","subscription/level_central_plamer.pak"):
        p=ensure_path(snapshot/"originals"/Path(rel))
        if digest(p)!=EXPECTED[rel]:raise ValueError("snapshot hash mismatch")
        owner.append(scene_probe(p,ids))
    stock=[]
    editor=[]
    for game,build in game_locations():
        if build!="26218478":raise ValueError("installed build changed; rebaseline required")
        paks=game/"preload"/"paks"/"client"
        for name in ("level_us_01_01.pak","level_us_01_02.pak","level_us_02_01.pak","level_us_02_02_new.pak"):
            p=paks/name
            if p.is_file():
                ensure_path(p);stock.append(scene_probe(p,[]))
        p=paks/"editor.pak"
        if p.is_file():
            ensure_path(p);editor.append({"archive":"editor.pak",**zip_layout(p)})
    # The full private receipt includes owner-only values, not stock binary data.
    result={"schema":"plamer.p03a.semantic-probe.v1","status":"diagnostic-complete",
            "configs":[inspect_config(obj,rel) for rel,obj in configs.items()],
            "owner_scenes":owner,"stock_scenes":stock,"editor_archive":editor,
            "source_candidates":source_scan()}
    with out.open("x",encoding="utf-8") as f:json.dump(result,f,indent=2,ensure_ascii=True);f.write("\n")
    for config in result["configs"]:
        print("PLAMER_P03A_CONFIG "+json.dumps(config,ensure_ascii=True,separators=(",",":")))
    print("PLAMER_P03A_SCENES "+json.dumps({k:result[k] for k in ("owner_scenes","stock_scenes","editor_archive","source_candidates")},ensure_ascii=True,separators=(",",":")))

def self_test():
    obj={"SslType":"MapWithZonesDesc","SslValue":{"zones":[{"id":"loading","props":{"ZonePropertyCargoLoading":{"platformId":"platform"}}}]}}
    r=inspect_config(obj,"fixture")
    assert r["property_counts"]=={"ZonePropertyCargoLoading":1}
    assert r["properties"][0]["ancestors"][0]["ids"]["id"]=="loading"
    assert r["links"][0]["value"]=="platform"
    with tempfile.TemporaryDirectory() as t:
        p=Path(t)/"map.pak"
        with zipfile.ZipFile(p,"w") as z:
            z.writestr("[scene]/data_for_ssl.bin",b"zone platform trailer")
            z.writestr("[scene]/data.stg",b"compiled")
        r=scene_probe(p,["platform"])
        assert r["owner_id_matches"]==["platform"] and r["known_token_hits"]["trailer"]["ascii"]==1
    print("PLAMER_P03A_SELF_TEST_PASS")

def main():
    a=argparse.ArgumentParser();a.add_argument("--self-test",action="store_true")
    a.add_argument("--snapshot",type=Path);a.add_argument("--audit",type=Path);a.add_argument("--output",type=Path)
    args=a.parse_args()
    if args.self_test:self_test();return
    if not all((args.snapshot,args.audit,args.output)):a.error("snapshot, audit, output required")
    ensure_path(args.output.parent)
    run(args.snapshot,args.audit,args.output)

if __name__=="__main__":main()
