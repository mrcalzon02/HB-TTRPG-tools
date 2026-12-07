"""E04p: let the native editor author vehicle source layout. Isolated fixture only."""
import argparse,json,re,xml.etree.ElementTree as ET
from pathlib import Path
from preserve import ensure_path,digest
from layer_scale_audit import verified_json,write_new
from named_zone_calibration import xml,read_scene_file
from zone_geometry_recover import emit
from mask_channel_calibration import PRIOR,PRIOR_SHA,CAL_SHA
from zone_fixture import HEIGHT
from mud_recovery import read_files
from island_restore import root_media
from compiled_calibration import dds_u16
def stage(a):
    if not re.fullmatch(r"[0-9]{5,15}",a.run):raise ValueError("run identity")
    s=verified_json(a.prior/"tile-stage.json",PRIOR_SHA);c=verified_json(a.calibration,CAL_SHA)
    if s["fixture"]!=PRIOR or not c["compiled_equivalence_verified"] or c["compiled_height"]["sample_sha256"]!=HEIGHT:raise ValueError("prior terrain proof")
    prior,files=read_files(s,a.prior/"tiled-source");root=xml(files[prior+".xml"])
    if root.tag!="Terrain" or len(root):raise ValueError("expected minimal descriptor")
    name="level_plamer_e04_vehicle_ui_"+a.run;media=root_media();pre=ensure_path(media/"prebuild")
    if (pre/name).exists() or (pre/(name+".xml")).exists() or (media/"levels"/name).exists():raise FileExistsError("fixture exists")
    work=a.output.parent/"vehicle-source";work.mkdir(exist_ok=False);entries=[]
    for rel,b in sorted(files.items()):
        new=name+rel[len(prior):];entries.append({"relative":new,**write_new(work/Path(new),b)})
    (pre/name).mkdir(exist_ok=False)
    for f in sorted(entries,key=lambda v:v["relative"]==name+".xml"):
        rel=f["relative"]
        if write_new(pre/Path(rel),(work/Path(rel)).read_bytes())["sha256"]!=f["sha256"]:raise ValueError("source readback")
    r={"schema":"plamer.e04p.native-vehicle-source-stage.v1","fixture":name,"native_ready":True,"source_files":len(entries),"files":entries,"synthetic_fixture":True,"original_islands_modified":False}
    emit(a.output,r);print("PLAMER_E04P_STAGE "+json.dumps({k:v for k,v in r.items() if k!="files"},separators=(",",":")))
def source_schema(path,fixture):
    if path==fixture+".xml":return "root-descriptor"
    if re.fullmatch(re.escape(fixture)+r"/data/[0-9]+_[0-9]+/.+",path):return "map-piece"
    return "other-source-file"
def truck_xml(data):
    try:root=xml(data)
    except (ValueError,ET.ParseError,UnicodeError):return []
    return [{"root":root.tag,"tag":n.tag,"attributes":sorted(n.attrib),"id":n.get("Id"),"model_type":n.get("Type"),"position":dict(n.find("Position").attrib) if n.find("Position") is not None else None} for n in root.iter("Truck")]
def self_test():
    assert source_schema("fixture/data/1_2/objects.xml","fixture")=="map-piece"
    assert source_schema("fixture.xml","fixture")=="root-descriptor"
    assert truck_xml(b'<Trucks><Truck Type="probe"><Position Org="(1; 2; 3)"/></Truck></Trucks>')[0]["model_type"]=="probe"
    assert not truck_xml(b"<Terrain/>")
    print("PLAMER_E04P_SELF_TEST_PASS")
def verify(a):
    s=verified_json(a.staged,a.stage_hash);o=verified_json(a.opened,a.open_hash);name=s["fixture"]
    if s["schema"]!="plamer.e04p.native-vehicle-source-stage.v1" or name!=o["fixture"] or not o["vehicle_created"] or not o["scene_tree_verified"] or not o["scene_outputs_stable"] or not o["save_command_sent"] or o["warnings"] or o["save_modal"]:raise ValueError("native creation acceptance")
    media=root_media();pre=ensure_path(media/"prebuild");level=ensure_path(media/"levels"/name)
    hm,h=dds_u16(read_scene_file(level,o,"height_map.dds"))
    if h is None or hm["sample_sha256"]!=HEIGHT:raise ValueError("height changed")
    prior={x["relative"]:x for x in s["files"]};paths=[ensure_path(pre/(name+".xml"))]+[ensure_path(p) for p in (pre/name).rglob("*") if p.is_file()]
    if len(paths)>1000:raise ValueError("source inventory limit")
    changed=[];records=[];present=set()
    for p in sorted(paths):
        rel=p.relative_to(pre).as_posix();present.add(rel);size=p.stat().st_size
        if size>32*1024**2:raise ValueError("source file size limit")
        sha=digest(p)
        if rel in prior and sha.lower()==prior[rel]["sha256"].lower():continue
        changed.append({"relative":rel,"layout":source_schema(rel,name),"bytes":size,"sha256":sha,"new":rel not in prior})
        if size<=2*1024**2 and p.suffix.lower() in (".xml",""):
            for n in truck_xml(p.read_bytes()):records.append({"relative":rel,"layout":source_schema(rel,name),**n})
    scene=read_scene_file(level,o,"data_for_ssl.bin")
    result={"schema":"plamer.e04p.native-vehicle-source-verify.v1","fixture":name,"native_vehicle_created":True,"native_height_exact":True,"changed_source_files":changed,"removed_source_files":sorted(set(prior)-present),"native_vehicle_records":records,"source_layout_verified":len(records)==1,"compiled_metadata_bytes":len(scene),"native_warnings":0,"owner_vehicle_transforms_qualified":False,"gameplay_verified":False,"original_islands_modified":False}
    emit(a.output,result);print("PLAMER_E04P_VERIFY "+json.dumps(result,separators=(",",":")))
    if len(records)!=1:raise ValueError("native truck source record not uniquely discovered")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true");p.add_argument("--mode",choices=("stage","verify"))
    for n in ("prior","calibration","output","staged","opened"):p.add_argument("--"+n,type=Path)
    for n in ("run","stage-hash","open-hash"):p.add_argument("--"+n)
    a=p.parse_args()
    if a.self_test:self_test()
    elif a.mode=="stage":stage(a)
    elif a.mode=="verify":verify(a)
    else:p.error("mode required")
