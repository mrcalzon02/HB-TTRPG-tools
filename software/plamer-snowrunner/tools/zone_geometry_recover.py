"""E04d: recover original zone geometry using the physically calibrated mixed-anchor record.
Read-only source/compiled data, exact owner archive hashes, no guessed original placement.
"""
import argparse,collections,hashlib,json,math,re,struct
from pathlib import Path
from preserve import ensure_path,digest
from layer_scale_audit import verified_json
from named_zone_calibration import PROBES, FIELDS, HEIGHT, fields_at, anchor, owner_scene, read_scene_file, xml, pair
from exact_audit import map_rows
from semantic_probe import load_configs
from island_restore import root_media
from compiled_calibration import dds_u16
FIXTURE="level_plamer_e04_named_47695067791"
STAGE_SHA="8768d1fc7d935de295fc4ac80b632a2374b6771438b9557a549e52ea51eac564"
OPEN_SHA="5a7da38198ea24b61952953e5237e59b40391f58aa1b4f54e53f5820132f632c"
VERIFY_SHA="a7f73c1e7e9fb9396f19edf08f7e23448c5d9397919aa253c29f7c028b081933"
LAYOUT={"x":("start",-22),"z":("start",-18),"dx":("start",-14),"dz":("start",-10),"height":("end",10),"length":("end",42),"width":("end",46)}
def emit(p,r):
    ensure_path(p.parent)
    with p.open("x",encoding="utf8") as f:json.dump(r,f,indent=2,ensure_ascii=True);f.write("\n")
def offsets(data,name,i):
    end=i+len(name.encode("utf8"))+1
    return {k:(i if mode=="start" else end)+off for k,(mode,off) in LAYOUT.items()}
def decode(data,name,i):
    off=offsets(data,name,i)
    if any(v<0 or v+4>len(data) for v in off.values()):raise ValueError("record boundary")
    return {k:struct.unpack_from("<f",data,v)[0] for k,v in off.items()}
def hits(data,name):
    b=name.encode("utf8")
    return [i for i in anchor(data,name) if i>=2 and struct.unpack_from("<H",data,i-2)[0]==len(b)+1]
def window(data,name,i):
    end=i+len(name.encode("utf8"))+1
    return {"prefix_hex":data[max(0,i-26):i].hex(),"suffix_hex":data[end:min(len(data),end+58)].hex()}
def calibrated(a):
    s=verified_json(a.calibration/"named-stage.json",STAGE_SHA)
    o=verified_json(a.calibration/"named-open.json",OPEN_SHA)
    v=verified_json(a.calibration/"named-verification.json",VERIFY_SHA)
    if not(s["fixture"]==o["fixture"]==v["fixture"]==FIXTURE and o["locators_loaded"] and o["scene_outputs_stable"] and o["save_command_sent"] and not o["warnings"] and not o["save_modal"] and v["native_geometry_matches"] and v["named_locators_saved"]==4 and v["native_height_exact"]):raise ValueError("native receipts not qualified")
    media=root_media();level=ensure_path(media/"levels"/FIXTURE)
    source=ensure_path(media/"prebuild"/FIXTURE/"_zones.xml")
    if digest(source)!=v["saved_zone_xml_sha256"]:raise ValueError("native source drift")
    hm,h=dds_u16(read_scene_file(level,o,"height_map.dds"))
    if h is None or hm["sample_sha256"]!=HEIGHT:raise ValueError("native height drift")
    data=read_scene_file(level,o,"data_for_ssl.bin")
    raw=fields_at(data,PROBES)
    if raw["length_prefixes"]!=[[2,1]] or any(raw["field_matches"].get(k)!=[[mode,off]] for k,(mode,off) in LAYOUT.items()):raise ValueError("mixed-anchor field calibration drift")
    samples=[]
    for p in PROBES:
        i=hits(data,p["id"])
        if len(i)!=1:raise ValueError("native anchor not unique")
        i=i[0];r=decode(data,p["id"],i)
        if any(struct.pack("<f",r[k])!=struct.pack("<f",p[k]) for k in LAYOUT):raise ValueError("calibration field mismatch")
        samples.append({"id":p["id"],"offset":i,"geometry":r,**window(data,p["id"],i)})
    spans=[samples[i+1]["offset"]-samples[i]["offset"]-len(samples[i]["id"].encode())-1 for i in range(3)]
    if len(set(spans))!=1:raise ValueError("variable calibration record spacing")
    return {"fixture":FIXTURE,"source_sha256":v["saved_zone_xml_sha256"],"scene_sha256":hashlib.sha256(data).hexdigest(),"layout":LAYOUT,"length_prefix":[2,1],"spacing_after_name_bytes":spans[0],"samples":samples}
def plausible(r,half):
    return all(math.isfinite(x) for x in r.values()) and abs(r["x"])<=half+10 and abs(r["z"])<=half+10 and .1<=r["length"]<=2*half and .1<=r["width"]<=2*half and 0<=r["height"]<=2000 and .95<=math.hypot(r["dx"],r["dz"])<=1.05
def map_candidates(a,name,m):
    data=owner_scene(a,name,"data_for_ssl.bin")
    half=216 if name=="lagnerbay" else 624
    rows=[];rejected=[];known=set(m["rows"])|set(m["regional_rows"])
    for ident in sorted(known):
        if not 1<=len(ident.encode("utf8"))<=180:
            rejected.append({"id":ident,"reason":"identifier length"});continue
        hs=hits(data,ident)
        candidates=[]
        for i in hs:
            try:r=decode(data,ident,i)
            except ValueError:continue
            if plausible(r,half):candidates.append({"offset":i,"geometry":r,**window(data,ident,i)})
        if len(candidates)!=1:
            rejected.append({"id":ident,"reason":"no unique plausible mixed-anchor record","length_prefixed_hits":len(hs),"plausible_hits":len(candidates)});continue
        row=candidates[0];local=m["rows"].get(ident,{});regional=m["regional_rows"].get(ident,{})
        rows.append({"id":ident,**row,"properties":sorted(local.get("props",{})),"regional_properties":sorted(regional.get("props",{}))})
    # Also identify possible unconfigured names, bounded to the locator record region
    # and checked for the same length-prefixed and geometric layout.
    extra=[]
    if rows:
        low=max(0,min(r["offset"] for r in rows)-8192);high=min(len(data),max(r["offset"] for r in rows)+8192)
        for found in re.finditer(rb"[A-Za-z0-9_. -]{2,120}\0",data[low:high]):
            i=low+found.start();b=found.group()[:-1]
            if i<2 or struct.unpack_from("<H",data,i-2)[0]!=len(b)+1:continue
            ident=b.decode("ascii")
            if ident in known:continue
            try:r=decode(data,ident,i)
            except ValueError:continue
            if plausible(r,half):extra.append({"id":ident,"offset":i,"geometry":r,**window(data,ident,i)})
    loading=[];gates=[]
    recovered={r["id"] for r in rows}
    for ident,row in m["regional_rows"].items():
        for key in ("ZonePropertyCargoLoading","ZonePropertyStorehouseCraft"):
            prop=row["props"].get(key)
            if isinstance(prop,dict) and prop.get("platformId"):
                dest=prop["platformId"]
                loading.append({"facility":ident,"type":key,"platform":dest,"facility_geometry_candidate":ident in recovered,"platform_geometry_candidate":dest in recovered,"platform_config_present":dest in known})
        prop=row["props"].get("ZonePropertyGateway")
        if isinstance(prop,dict):
            gates.append({"id":ident,"link":prop.get("levelZoneLink"),"extra_trucks":prop.get("extraZoneToPlaceTrucks"),"extra_winch":prop.get("extraZoneToPlaceWinch"),"geometry_candidate":ident in recovered})
    return {"original_local_zones":len(m["rows"]),"original_regional_zones":len(m["regional_rows"]),"union_ids":len(known),"candidate_ids":len(rows),"geometry_candidates":rows,"rejected":rejected,"unconfigured_geometry_candidates":extra,"loading_links":loading,"gateway_links":gates,"scene_sha256":hashlib.sha256(data).hexdigest()}
def run(a):
    c=calibrated(a);maps=map_rows(load_configs(a.audit))
    result={name:map_candidates(a,name,m) for name,m in maps.items()}
    r={"schema":"plamer.e04d.mixed-anchor-geometry.v1","status":"original-zone-record-candidates-decoded","calibration":c,"maps":result,"original_placement_verified":False,"shape_and_flags_verified":False,"original_islands_modified":False}
    emit(a.output,r)
    summary={**r,"maps":{name:{**m,"geometry_candidates":[{k:v for k,v in row.items() if k not in ("prefix_hex","suffix_hex")} for row in m["geometry_candidates"]],"unconfigured_geometry_candidates":[{k:v for k,v in row.items() if k not in ("prefix_hex","suffix_hex")} for row in m["unconfigured_geometry_candidates"]]} for name,m in result.items()}}
    print("PLAMER_E04D_GEOMETRY "+json.dumps(summary,separators=(",",":"),ensure_ascii=True))
def self_test():
    b=bytearray(200);name="probe";i=64;struct.pack_into("<H",b,i-2,len(name)+1);b[i:i+len(name)+1]=name.encode()+b"\0"
    v={"x":-30.5,"z":21.25,"dx":.6,"dz":.8,"height":3.25,"length":17.5,"width":8.25}
    for k,off in offsets(b,name,i).items():struct.pack_into("<f",b,off,v[k])
    assert hits(b,name)==[i] and plausible(decode(b,name,i),96)
    assert all(struct.pack("<f",decode(b,name,i)[k])==struct.pack("<f",x) for k,x in v.items())
    print("PLAMER_E04D_SELF_TEST_PASS")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true")
    for n in ("calibration","snapshot","audit","output"):p.add_argument("--"+n,type=Path)
    a=p.parse_args()
    if a.self_test:self_test()
    elif all((a.calibration,a.snapshot,a.audit,a.output)):run(a)
    else:p.error("all paths required")
