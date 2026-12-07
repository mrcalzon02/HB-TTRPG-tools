"""E04r: read-only native vehicle record calibration and original mission ID audit."""
import argparse,collections,json,math,re,struct,zipfile
from pathlib import Path
from preserve import ensure_path
from layer_scale_audit import verified_json
from named_zone_calibration import owner_scene,read_scene_file
from zone_geometry_recover import hits,emit
from island_restore import root_media
from reference_audit import game_locations
from vehicle_piece_calibration import PROBES,LOGISTICS_SHA

VERIFY="c610d3e97ef7bc86653eb6aff0ceaaa65ba905acdf0d85587f6d5f71b3fa9d5d"
STAGE="1102c01cb399975691427c68a7a29af428baf041c5934decb0937f6a5987be26"
OPEN="6edd98d14b9ac026831176b1b32012de52f679929820b1553bce1fb27d64e17d"
FIXTURE="level_plamer_e04_vehicle_47750295946"
def end_of(ident,i):return i+len(ident.encode("utf8"))+1
def triplet(b,p):
    if p<0 or p+12>len(b):raise ValueError("record bounds")
    v=struct.unpack_from("<3f",b,p)
    return list(v) if all(math.isfinite(x) for x in v) else None
def close(a,b):return a is not None and len(a)==len(b) and all(abs(x-y)<=.0002 for x,y in zip(a,b))
def nearby_strings(data,start,end):
    # Only length-prefixed, NUL-terminated ASCII identifiers within bounded window.
    result=[]
    for i in range(max(2,start-192),min(len(data)-2,end+192)):
        n=struct.unpack_from("<H",data,i-2)[0]
        if not 2<=n<=121 or i+n>len(data) or data[i+n-1]!=0:continue
        b=data[i:i+n-1]
        if not re.fullmatch(rb"[A-Za-z0-9_./ -]+",b):continue
        result.append({"value":b.decode("ascii"),"from_start":i-start,"from_end":i-end,"end_from_start":i+n-start})
    return result
def model_slots(rows,model):
    # A model before the instance ID can have variable length, so also align
    # by its terminator relative to the instance start.
    result=[]
    for key in ("from_start","from_end","end_from_start"):
        sets=[{s[key] for s in r if s["value"]==model} for r in rows]
        if sets:
            for x in sorted(set.intersection(*sets)):result.append({"alignment":key,"offset":x})
    return result
def invariant_words(data,ends):
    result=[]
    for off in range(0,60,4):
        vs=[struct.unpack_from("<I",data,e+off)[0] for e in ends]
        if len(set(vs))==1:result.append({"offset":off,"uint32":vs[0]})
    return result
def catalog():
    g=list(game_locations())
    if len(g)!=1 or g[0][1]!="26218478":raise ValueError("game build drift")
    p=ensure_path(g[0][0]/"preload"/"paks"/"client"/"initial.pak")
    if not p.is_file():return set(),{"status":"initial-pak-not-found"}
    try:
        with zipfile.ZipFile(p) as z:
            infos=z.infolist()
            if len(infos)>100000:raise ValueError("catalog size")
            names=set()
            for entry in infos:
                name=entry.filename.replace(chr(92),"/")
                m=re.search(r"(?:^|/)classes/trucks/([^/]+)\.xml$",name,re.I)
                if m and re.fullmatch(r"[A-Za-z0-9_.-]{1,100}",m[1]):names.add(m[1])
            return names,{"status":"indexed","model_count":len(names)}
    except (OSError,RuntimeError,zipfile.BadZipFile,ValueError) as exc:
        return set(),{"status":"unavailable","reason":type(exc).__name__}
def self_test():
    b=bytearray(512);start=150;ident="probe";e=end_of(ident,start)
    model=b"test_model\0";m=start-20
    struct.pack_into("<H",b,m-2,len(model));b[m:m+len(model)]=model
    struct.pack_into("<3f",b,e+48,1,2,3)
    assert triplet(b,e+48)==[1,2,3]
    rows=nearby_strings(b,start,e)
    assert any(x["value"]=="test_model" for x in rows)
    assert {"alignment":"end_from_start","offset":-9} in model_slots([rows,rows],"test_model")
    print("PLAMER_E04R_SELF_TEST_PASS")
def run(a):
    q=verified_json(a.previous/"vehicle-verification.json",VERIFY);s=verified_json(a.previous/"vehicle-stage.json",STAGE);o=verified_json(a.previous/"vehicle-open.json",OPEN)
    if any(r["fixture"]!=FIXTURE for r in (q,s,o)) or not q["all_four_transforms_preserved"] or not q["native_height_exact"] or q["native_warnings"] or q["position_offset_candidates"]["end"]!={"x":[48],"y":[52],"z":[56]}:raise ValueError("native calibration receipt")
    b=read_scene_file(ensure_path(root_media()/"levels"/FIXTURE),o,"data_for_ssl.bin")
    rows=[];ends=[];native=[]
    for ident,org,direction in PROBES:
        hs=hits(b,ident)
        if len(hs)!=1:raise ValueError("native identifier ambiguity")
        i=hs[0];e=end_of(ident,i)
        xyz=triplet(b,e+48);d=triplet(b,e+32)
        if not close(xyz,org):raise ValueError("native origin drift")
        near=nearby_strings(b,i,e);rows.append(near);ends.append(e)
        native.append({"id":ident,"xyz":xyz,"direction_at_32":d,"direction_matches":close(d,direction),"nearby_strings":near})
    slots=model_slots(rows,s["stock_model_type"])
    dir_verified=all(r["direction_matches"] for r in native)
    words=invariant_words(b,ends)
    names,inventory=catalog()
    names.add(s["stock_model_type"])
    l=verified_json(a.logistics,LOGISTICS_SHA)
    maps={}
    for name,half in (("lagnerbay",216),("level_central_plamer",624)):
        data=owner_scene(a,name,"data_for_ssl.bin");records=[]
        for ref in l["vehicle_references"]:
            if not any(c.startswith(name+"/") for c in ref["configs"]):continue
            ident=ref["value"];hs=hits(data,ident)
            if len(hs)>16:raise ValueError("original identifier ambiguity")
            items=[]
            for i in hs:
                e=end_of(ident,i)
                if e+60>len(data):continue
                xyz=triplet(data,e+48);direction=triplet(data,e+32)
                near=nearby_strings(data,i,e)
                candidate_models=sorted({v["value"] for v in near if v["value"] in names and any(v[t["alignment"]]==t["offset"] for t in slots)})
                in_bounds=xyz is not None and abs(xyz[0])<=half and abs(xyz[2])<=half and abs(xyz[1])<=2000
                norm=math.sqrt(sum(x*x for x in direction)) if direction else None
                matches=[w["offset"] for w in words if struct.unpack_from("<I",data,e+w["offset"])[0]==w["uint32"]]
                items.append({"anchor_offset":i,"xyz_hypothesis":xyz,"direction_hypothesis":direction,"inside_nominal_map_bounds":in_bounds,"direction_norm":norm,"catalog_model_candidates":candidate_models,"native_invariant_word_matches":matches,"nearby_strings":near,"transform_qualified":False})
            records.append({"id":ident,"exact_anchor_count":len(hs),"candidates":items})
        maps[name]=records
    result={"schema":"plamer.e04r.vehicle-record-audit.v1","native_fixture":FIXTURE,"native_position_offsets":[48,52,56],"native_direction_offsets":[32,36,40] if dir_verified else None,"native_direction_contiguous_verified":dir_verified,"native_model_anchor_slots":slots,"native_invariant_words":words,"native_records":native,"stock_model_catalog":inventory,"original_mission_refs":maps,"owner_transforms_qualified":False,"original_islands_modified":False,"gameplay_verified":False,"limits":"Original candidates require separate record identity, model, orientation and physical placement proof; no coordinates applied."}
    emit(a.output,result)
    print("PLAMER_E04R_RESULT "+json.dumps(result,separators=(",",":"),allow_nan=False))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true")
    for n in ("previous","snapshot","logistics","output"):p.add_argument("--"+n,type=Path)
    a=p.parse_args()
    if a.self_test:self_test()
    else:run(a)
