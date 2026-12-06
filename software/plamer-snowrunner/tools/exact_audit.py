"""P03b/P04 candidate: exact zone-link audit and single-property candidate.
Never modifies snapshots, installed game, or live saves; no binary edits.
"""
import argparse
import copy
import hashlib
import json
import re
import struct
import tempfile
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from preserve import ensure_path, digest
from semantic_probe import load_configs
from reference_audit import game_locations

MANUAL="ZonePropertyManualLoading"
LOAD=("ZonePropertyCargoLoading","ZonePropertyStorehouseCraft")
GATE="ZonePropertyGateway"
MAPS=("lagnerbay","level_central_plamer")

def exact_index(rows):
    result={}
    for row in rows:
        if not isinstance(row,dict) or not isinstance(row.get("name"),str) or not isinstance(row.get("props"),dict):
            raise ValueError("unexpected zone record")
        n=row["name"]
        if n in result:raise ValueError("duplicate exact zone name")
        result[n]=row
    return result

def map_rows(configs):
    maps={}
    for name in MAPS:
        obj=configs[name+"/zone_settings.json"]["SslValue"]
        maps[name]={"serialized_name":obj["name"],"rows":exact_index(obj["zoneDesc"])}
    region=configs["plamer.6/zone_settings.json"]["SslValue"]["data"]["Plamer"]["mapDescs"]
    for name,entry in maps.items():
        exact=[(i,v) for i,v in enumerate(region) if v.get("name")==entry["serialized_name"]]
        if len(exact)!=1:raise ValueError("map identity mismatch")
        index,record=exact[0]
        entry["region_index"]=index
        entry["regional_rows"]=exact_index(record["zoneDesc"])
    return maps

def audit(configs,scene):
    maps=map_rows(configs)
    hits={x["archive"].removesuffix(".pak"):set(x["owner_id_matches"]) for x in scene["owner_scenes"]}
    result={"maps":{},"eligible":[],"findings":[]}
    for name,m in maps.items():
        rows,regional=m["rows"],m["regional_rows"]
        r={"serialized_name":m["serialized_name"],"zone_count":len(rows),
           "regional_zone_count":len(regional),"local_only":sorted(set(rows)-set(regional)),
           "regional_only":sorted(set(regional)-set(rows)),
           "zone_names":sorted(rows),"loading":[],"gateways":[]}
        for facility,z in regional.items():
            for typ in LOAD:
                prop=z["props"].get(typ)
                if not isinstance(prop,dict):continue
                target=prop.get("platformId")
                if not target:continue
                a=rows.get(target);b=regional.get(target)
                same_facility=facility in rows and rows[facility]["props"].get(typ)==prop
                status=("missing-zone-record" if a is None or b is None else
                        "already-manual" if MANUAL in a["props"] and MANUAL in b["props"] else
                        "eligible-empty-platform" if not a["props"] and not b["props"] and target in hits.get(name,set()) and same_facility and target!=facility else
                        "needs-inspection")
                record={"map":name,"facility":facility,"property":typ,"platform":target,
                        "local_properties":list(a["props"]) if a else None,
                        "regional_properties":list(b["props"]) if b else None,
                        "compiled_identifier_match":target in hits.get(name,set()),
                        "facility_consistent":same_facility,"status":status}
                r["loading"].append(record)
                if status=="eligible-empty-platform":result["eligible"].append(record)
            g=z["props"].get(GATE)
            if isinstance(g,dict):
                r["gateways"].append({"zone":facility,"link":g.get("levelZoneLink"),
                    "extra_trucks":g.get("extraZoneToPlaceTrucks"),"extra_winch":g.get("extraZoneToPlaceWinch"),
                    "possible_extra_zones":[{"zone":n,"props":list(rows[n]["props"]),"regional_present":n in regional,
                         "compiled_identifier_match":n in hits.get(name,set())} for n in rows if "extra" in n.lower()]})
        result["maps"][name]=r
    # Record serialized global reference examples exactly (owner data only).
    global_refs=[]
    for label,obj in configs.items():
        if not label.endswith("objective_settings.json"):continue
        stack=[obj]
        refs=set()
        while stack:
            x=stack.pop()
            if isinstance(x,dict):
                value=x.get("globalZoneId")
                if isinstance(value,str) and value:refs.add(value)
                stack.extend(x.values())
            elif isinstance(x,list):stack.extend(x)
        global_refs.append({"config":label,"unique_ids":len(refs),"sample":sorted(refs)[:8]})
    result["global_reference_examples"]=global_refs
    return result

def build_candidate(configs,result,out):
    eligible=result["eligible"]
    if not eligible:return {"status":"no-safe-exact-single-property-candidate"}
    # Choose one proven empty platform only. Prefer the ordinary cargo loader over
    # crafting to minimize mechanical variables. Never infer a missing locator.
    rec=sorted(eligible,key=lambda x:(x["property"]!="ZonePropertyCargoLoading",x["map"]!="lagnerbay",x["facility"]))[0]
    name,target=rec["map"],rec["platform"]
    originals=copy.deepcopy(configs)
    changed=copy.deepcopy(configs)
    maps=map_rows(changed)
    m=maps[name]
    a=m["rows"][target]["props"];b=m["regional_rows"][target]["props"]
    if a or b:raise ValueError("candidate preconditions changed")
    a[MANUAL]={};b[MANUAL]={}
    # Prove reversing exactly these two additions returns the entire original JSON.
    verified=copy.deepcopy(changed);vm=map_rows(verified)[name]
    del vm["rows"][target]["props"][MANUAL];del vm["regional_rows"][target]["props"][MANUAL]
    if verified!=originals:raise ValueError("candidate changed unexpected content")
    result={"status":"local-json-candidate-generated","map":name,"facility":rec["facility"],"zone":target,
            "semantic_additions":2,"added_property":MANUAL,"files":[],"runtime_verified":False,
            "restriction":"JSON-only working copies; no repack, installation or scene edits"}
    for rel in (name+"/zone_settings.json","plamer.6/zone_settings.json"):
        dst=out/"candidate"/rel;dst.parent.mkdir(parents=True,exist_ok=True)
        with dst.open("x",encoding="utf-8") as f:json.dump(changed[rel],f,indent=2,ensure_ascii=False);f.write("\n")
        if json.loads(dst.read_bytes())!=changed[rel]:raise ValueError("candidate serialization mismatch")
        result["files"].append({"relative":rel,"sha256":digest(dst)})
    return result

def editor_index(p):
    # ZIP64 locator resolves the sentinel 32-bit offsets in the 15 GB editor PAK.
    # Only central directory and bounded source XML metadata are read.
    size=p.stat().st_size
    with p.open("rb") as f:
        f.seek(max(0,size-65557));start=f.tell();tail=f.read(65557)
        i=tail.rfind(b"PK\x05\x06")
        if i<20:return {"status":"eocd-or-locator-missing"}
        eocd=start+i;f.seek(eocd-20);loc=f.read(20)
        if loc[:4]!=b"PK\x06\x07":return {"status":"zip64-locator-missing"}
        _,disk,off,disks=struct.unpack("<4sLQL",loc)
        if disk or disks!=1 or not 0<=off<=size-56:return {"status":"unsupported-zip64-layout"}
        f.seek(off);hdr=f.read(56)
        if hdr[:4]!=b"PK\x06\x06":return {"status":"zip64-record-missing"}
        _,record_size,_,_,disk,cd_disk,n_disk,count,cd_size,cd_off=struct.unpack("<4sQ2H2L4Q",hdr)
        if disk or cd_disk or n_disk!=count or count>60000 or cd_size>32*1024**2 or cd_off+cd_size>off:
            return {"status":"zip64-limit"}
        f.seek(cd_off)
        if f.read(4)!=b"PK\x01\x02":return {"status":"central-directory-signature-mismatch"}
    try:
        with zipfile.ZipFile(p) as z:
            entries=z.infolist()
            if len(entries)!=count:raise ValueError("central directory count mismatch")
            candidates=[x for x in entries if x.filename.replace("\\","/").rsplit("/",1)[-1].lower()=="_zones.xml"]
            examples=[]
            for x in candidates[:30]:
                if x.file_size>2*1024**2 or x.flag_bits&1:continue
                with z.open(x) as f:data=f.read(2*1024**2+1)
                if len(data)>2*1024**2 or re.search(br"<!\s*(DOCTYPE|ENTITY)",data.replace(b"\0",b""),re.I):continue
                try:root=ET.fromstring(data)
                except ET.ParseError:continue
                tags=set();attrs=set();count_nodes=0
                for node in root.iter():
                    count_nodes+=1
                    tags.add(node.tag);attrs.update(node.attrib)
                examples.append({"member":x.filename,"root":root.tag,"nodes":count_nodes,
                                 "tags":sorted(tags)[:20],"attribute_names":sorted(attrs)[:40]})
            return {"status":"zip64-directory-readable","entries":len(entries),
                    "zone_xml_candidates":len(candidates),"structural_examples":examples}
    except (OSError,ValueError,RuntimeError,zipfile.BadZipFile,NotImplementedError):
        return {"status":"zip64-reader-unsupported"}

def self_test():
    def rows():return [{"name":"loading","props":{"ZonePropertyCargoLoading":{"platformId":"platform"}}},{"name":"platform","props":{}}]
    cfg={n+"/zone_settings.json":{"SslValue":{"name":n,"zoneDesc":rows()}} for n in MAPS}
    cfg["plamer.6/zone_settings.json"]={"SslValue":{"data":{"Plamer":{"mapDescs":[{"name":n,"zoneDesc":rows()} for n in MAPS]}}}}
    scene={"owner_scenes":[{"archive":n+".pak","owner_id_matches":["platform"]} for n in MAPS]}
    with tempfile.TemporaryDirectory() as t:
        out=Path(t);r=audit(cfg,scene);assert len(r["eligible"])==2
        c=build_candidate(cfg,r,out);assert c["semantic_additions"]==2
        assert cfg["lagnerbay/zone_settings.json"]["SslValue"]["zoneDesc"][1]["props"]=={}
        p=out/"editor.pak";old=zipfile.ZIP64_LIMIT
        try:
            zipfile.ZIP64_LIMIT=100
            with zipfile.ZipFile(p,"w",allowZip64=True) as z:z.writestr("reference/_zones.xml","<Zones><Zone Id='test'/></Zones>"+" "*200)
        finally:zipfile.ZIP64_LIMIT=old
        q=editor_index(p);assert q["status"]=="zip64-directory-readable",q
        assert q["zone_xml_candidates"]==1
    print("PLAMER_P03B_SELF_TEST_PASS")

def main():
    a=argparse.ArgumentParser();a.add_argument("--self-test",action="store_true")
    a.add_argument("--audit",type=Path);a.add_argument("--scene-receipt",type=Path);a.add_argument("--output",type=Path)
    args=a.parse_args()
    if args.self_test:self_test();return
    if not all((args.audit,args.scene_receipt,args.output)):a.error("audit, scene-receipt, output required")
    ensure_path(args.audit);ensure_path(args.scene_receipt);ensure_path(args.output.parent)
    if digest(args.scene_receipt)!="4337e09d082d8db65e4a4cd41dc608ab1e3764be61e2b88945d5b08c4de69373":raise ValueError("P03a receipt mismatch")
    scene=json.loads(args.scene_receipt.read_bytes())
    configs=load_configs(args.audit);args.output.mkdir(exist_ok=False)
    result=audit(configs,scene);result["candidate"]=build_candidate(configs,result,args.output)
    result["editor"]=[]
    for game,build in game_locations():
        if build!="26218478":raise ValueError("installed build changed")
        p=ensure_path(game/"preload"/"paks"/"client"/"editor.pak")
        result["editor"].append(editor_index(p))
    with (args.output/"receipt.json").open("x",encoding="utf-8") as f:json.dump(result,f,indent=2,ensure_ascii=True);f.write("\n")
    print("PLAMER_P03B_RECEIPT "+json.dumps(result,ensure_ascii=True,separators=(",",":")))

if __name__=="__main__":main()
