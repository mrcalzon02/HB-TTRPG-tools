"""Read-only audit of compiled lab; qualify each independent result and preserve mismatches."""
import argparse,json,struct,math
from pathlib import Path
from layer_scale_audit import verified_json
from island_restore import root_media
from preserve import ensure_path,digest
from named_zone_calibration import read_scene_file
from compiled_calibration import dds_u16
from zone_geometry_recover import hits,emit
from cargo_zone_integration import parse,FIELDS
from vehicle_piece_calibration import vec
from vehicle_record_audit import close,triplet,end_of
from central_vehicle_fragment_audit import parse_records
from original_vehicle_inventory import scan
def main(a):
    s=verified_json(a.staged,a.stage_hash);o=verified_json(a.opened,a.open_hash)
    if s["fixture"]!=o["fixture"] or not o["locators_loaded"] or not o["scene_outputs_stable"] or o["warnings"] or o["save_modal"]:raise ValueError("native receipt")
    media=root_media();level=ensure_path(media/"levels"/s["fixture"]);pre=ensure_path(media/"prebuild"/s["fixture"])
    data=read_scene_file(level,o,"data_for_ssl.bin")
    hm,h=dds_u16(read_scene_file(level,o,"height_map.dds"))
    if h is None:raise ValueError("height encoding")
    zones=[]
    for ident,g in s["zones"].items():
        offs=hits(data,ident)
        result={"id":ident,"anchors":offs,"geometry_matches":False}
        if len(offs)==1:
            actual=parse(data,ident,offs[0])["geometry"]
            result.update(actual=actual,geometry_matches=all(abs(actual[k]-g[k])<=.0002 for k in FIELDS))
        zones.append(result)
    nodes={}
    for p in sorted(pre.glob("data/*/Truck*.xml")):
        ensure_path(p)
        _,ns=parse_records(p.read_bytes())
        for n in ns:
            nodes.setdefault(n.get("Id"),[]).append((n,p.relative_to(pre).as_posix()))
    found,rejected=scan(data,{v["model"] for v in s["vehicles"]},96)
    vehicles=[]
    for v in s["vehicles"]:
        n=nodes.get(v["id"],[])
        offs=hits(data,v["id"])
        r={"id":v["id"],"model":v["model"],"requested_origin":v["origin"],"source_count":len(n),"anchors":offs,"records":[f for f in found if f["id"]==v["id"]],"source_compiled_equal":False}
        if len(n)==1:
            node,path=n[0];pos=node.find("Position")
            org=vec(pos.get("Org"));r.update(source_path=path,source_flags=dict(node.attrib),source_origin=org)
            r["horizontal_source_equal"]=all(abs(org[k]-v["origin"][k])<=.001 for k in (0,2))
            r["grounding_vertical_delta"]=org[1]-v["origin"][1]
            for i in offs:
                e=end_of(v["id"],i)
                t={"anchor":i,"prefix_hex":data[max(0,i-64):i].hex(),"post_id_hex":data[e:e+140].hex(),"calibrated_origin":triplet(data,e+48)}
                t["matching_triplet_offsets"]=[off for off in range(0,min(128,len(data)-e-12)+1) if close(org,triplet(data,e+off))]
                r.setdefault("record_windows",[]).append(t)
            matching=[f for f in r["records"] if f["model"]==v["model"] and close(org,f["origin"])]
            r["source_compiled_equal"]=len(matching)==1
        vehicles.append(r)
    cfg=ensure_path(level/"zone_settings.json")
    rows={r["name"]:r for r in json.loads(cfg.read_bytes())["SslValue"]["zoneDesc"]}
    ab=[]
    for p in s["pairs"]:
        f=rows[p["facility"]]["props"]["ZonePropertyCargoLoading"]
        present="ZonePropertyManualLoading" in rows[p["platform"]]["props"]
        ab.append({"lane":p["lane"],"platform":f["platformId"],"manual_loading":present,"matches":f["platformId"]==p["platform"] and present==p["manual_loading_enabled"]})
    result={"schema":"plamer.e08e.compiled-lab-audit.v1","fixture":s["fixture"],"height_range":[min(h),max(h)],"flat_height_matches":max(h)-min(h)<=1 and abs(h[0]-s["flat_source_uint16"])<=1,"zones":zones,"config_sha256":digest(cfg),"config_matches_staged":digest(cfg)==s["config_sha256"],"ab":ab,"vehicles":vehicles,"scanner_rejections":rejected,"all_vehicle_transforms_verified":all(v["source_compiled_equal"] for v in vehicles),"physics_verified":False}
    emit(a.output,result)
    print("PLAMER_E08E_COMPILED_AUDIT "+json.dumps(result,separators=(",",":")))
if __name__=="__main__":
    p=argparse.ArgumentParser()
    for k in ("staged","opened","output"):p.add_argument("--"+k,type=Path,required=True)
    for k in ("stage-hash","open-hash"):p.add_argument("--"+k,required=True)
    main(p.parse_args())
