"""E04a: stage a new native locator calibration source and inspect saved geometry."""
import argparse,hashlib,json,re,xml.etree.ElementTree as ET
from pathlib import Path
from preserve import ensure_path,digest
from island_restore import root_media
from layer_scale_audit import verified_json,write_new
from mud_recovery import read_files
from mask_channel_calibration import PRIOR,PRIOR_SHA,CAL_SHA
from compiled_calibration import dds_u16
HEIGHT="94828c9e070a3113ca9bbe30b745a4dd4bafe673455862d10c42486047c14f9a"
def report(p,r,marker):
    ensure_path(p.parent)
    with p.open("x",encoding="utf8") as f:json.dump(r,f,indent=2);f.write("\n")
    print(marker+" "+json.dumps({k:v for k,v in r.items() if k!="files"},separators=(",",":")))
def stage(a):
    s=verified_json(a.prior/"tile-stage.json",PRIOR_SHA);c=verified_json(a.calibration,CAL_SHA)
    if s["fixture"]!=PRIOR or not c["compiled_equivalence_verified"] or c["compiled_height"]["sample_sha256"]!=HEIGHT:raise ValueError("fixture baseline")
    prior,files=read_files(s,a.prior/"tiled-source")
    if any("zone" in Path(p).name.lower() for p in files):raise ValueError("expected empty original scaffold")
    if not re.fullmatch(r"[0-9]{5,15}",a.run):raise ValueError("run identity")
    name="level_plamer_e04_grid_"+a.run;root=ensure_path(root_media()/"prebuild")
    if (root/name).exists() or (root/(name+".xml")).exists():raise FileExistsError("fixture exists")
    work=a.output.parent/"zone-source";work.mkdir(exist_ok=False);entries=[]
    for rel,data in sorted(files.items()):
        dst=name+rel[len(prior):]
        entries.append({"relative":dst,**write_new(work/Path(dst),data)})
    (root/name).mkdir(exist_ok=False)
    for f in sorted(entries,key=lambda v:v["relative"]==name+".xml"):
        rel=f["relative"]
        if write_new(root/Path(rel),(work/Path(rel)).read_bytes())["sha256"]!=f["sha256"]:raise ValueError("native source copy")
    report(a.output,{"schema":"plamer.e04c.zone-stage.v1","fixture":name,"source_files":len(entries),"files":entries,"status":"isolated-native-zone-fixture-staged","original_islands_modified":False},"PLAMER_E04C_STAGE")
def inspect(a):
    s=verified_json(a.staged,a.stage_hash);o=verified_json(a.opened,a.open_hash)
    if s["fixture"]!=o["fixture"] or not o["locator_created"] or not o["save_command_sent"] or not o["scene_outputs_stable"] or o["save_modal"] or o["warnings"]:raise ValueError("native locator/save gate")
    media=root_media();root=ensure_path(media/"prebuild"/s["fixture"]);level=ensure_path(media/"levels"/s["fixture"])
    m,h=dds_u16(ensure_path(level/"height_map.dds").read_bytes())
    if h is None or m["sample_sha256"]!=HEIGHT:raise ValueError("height changed by locator")
    files=[]
    for p in root.rglob("*"):
        if not p.is_file() or "zone" not in p.name.lower():continue
        ensure_path(p)
        if p.stat().st_size>256*1024:raise ValueError("zone source size limit")
        b=p.read_bytes()
        row={"relative":p.relative_to(root).as_posix(),"bytes":len(b),"sha256":digest(p)}
        if p.suffix.lower()==".xml":
            if re.search(br"<!\s*(DOCTYPE|ENTITY)",b.replace(b"\0",b""),re.I):raise ValueError("unsafe locator XML")
            node=ET.fromstring(b)
            row["xml"]={"root":node.tag,"nodes":[{"tag":v.tag,"attributes":v.attrib} for v in node.iter()]}
        files.append(row)
    source_xml=[f for f in files if "xml" in f]
    report(a.output,{"schema":"plamer.e04c.native-locator-evidence.v1","fixture":s["fixture"],"native_locator_created":True,"native_locator_named":bool(o["locator_named"]),"height_exact":True,"stable_scene_outputs":True,"zone_source_files":files,"zone_xml_nonempty":any(len(f["xml"]["nodes"])>1 for f in source_xml),"locator_gameplay_verified":False,"original_islands_modified":False,"status":"native-locator-source-inspected"},"PLAMER_E04C_VERIFY")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--mode",choices=("stage","inspect"),required=True)
    for n in ("prior","calibration","output","staged","opened"):p.add_argument("--"+n,type=Path)
    for n in ("run","stage-hash","open-hash"):p.add_argument("--"+n)
    a=p.parse_args()
    if a.mode=="stage":stage(a)
    else:inspect(a)
