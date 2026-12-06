"""E04h: restore only calibrated original Lagner locators on the qualified mud candidate."""
import argparse,json,re,xml.etree.ElementTree as ET
from pathlib import Path
from cargo_zone_integration import (
    qualify_mapping,test_calibration,decode_maps,element,terrain_hashes,verify,XML_SHA
)
from preserve import ensure_path,digest
from layer_scale_audit import verified_json,write_new
from named_zone_calibration import xml
from zone_geometry_recover import emit
from island_restore import root_media
from mud_recovery import read_files,native_outputs

BASE="level_plamer_e03_mud_lagner_47691107361"
STAGE="c1387200e682de989774c2b97d4b4d9700fd8d71cea784c93fbfb709fdd6b96d"
OPEN="ab082e21b3d36e0d5235ec6c188ae8ba39600fa89130d034ec15a1958b00d811"
RESPONSE="7eddb404424bf652c347ec7d04ae5e30ca6fe8acc1b5e657caca232bbeeabc16"
CENTRAL_VERIFY="60646bfb49e5514b1f6f051bd807fb01c6a562ceaf64e4d22e126f6a4857081e"
SIZE=865

def stage(a):
    if not re.fullmatch(r"[0-9]{5,15}",a.run):raise ValueError("run identity")
    prev=verified_json(a.central_verified,CENTRAL_VERIFY)
    if prev["fixture"]!="level_plamer_e04_cargo_47710597842" or prev["native_locators"]!=44 or not prev["terrain_payloads_unchanged"]:raise ValueError("Central receipt drift")
    qualify_mapping(a.flags)
    template=test_calibration(a);_,result=decode_maps(a,template)
    m=result["lagnerbay"];good=[r for r in m["records"] if r["eligible_for_rectangular_import"]]
    if m["configured"]!=36 or m["decoded"]!=36 or m["unresolved"] or len(good)!=33 or m["exclusions"]!={"unmapped-third-string":3}:raise ValueError("Lagner locator qualification drift")
    emit(a.output.parent/"variable-zone-geometry.json",{"schema":"plamer.e04h.variable-zone-geometry.v1","maps":result,"original_placement_verified":False})
    excluded=[{"id":r["id"],"reason":r["exclusion_reason"]} for r in m["records"] if not r["eligible_for_rectangular_import"]]
    print("PLAMER_E04H_SCOPE "+json.dumps({"selected_ids":sorted(r["id"] for r in good),"excluded":excluded},separators=(",",":")))
    s=verified_json(a.lagner/"mud-stage.json",STAGE);o=verified_json(a.lagner/"mud-open.json",OPEN);q=verified_json(a.lagner/"mud-response.json",RESPONSE)
    if any(v["fixture"]!=BASE for v in (s,o,q)) or not q["candidate_qualified"] or not q["height_payload_unchanged"] or not q["snow_payload_unchanged"] or q["improved_samples"]!=17685:raise ValueError("Lagner mud baseline not qualified")
    _,_,_,hashes=native_outputs(s,o,SIZE)
    if hashes!=q["payload_hashes"]:raise ValueError("Lagner terrain baseline drift")
    prior,files=read_files(s,a.lagner/"mud-source")
    if any("zone" in Path(f).name.lower() for f in files):raise ValueError("expected empty zone scaffold")
    media=root_media();pre=ensure_path(media/"prebuild");t=ensure_path(pre/"level_plamer_e04_grid_47694892310"/"_zones.xml")
    if digest(t)!=XML_SHA:raise ValueError("native named template drift")
    node=xml(t.read_bytes())[0];root=ET.Element("Zones")
    for r in sorted(good,key=lambda v:v["offset"]):root.append(element(node,r))
    data=ET.tostring(root,encoding="utf8");name="level_plamer_e04_lagner_"+a.run
    if (pre/name).exists() or (pre/(name+".xml")).exists() or (media/"levels"/name).exists():raise FileExistsError("new fixture exists")
    work=a.output.parent/"lagner-zone-source";work.mkdir(exist_ok=False)
    entries=[]
    for rel,b in sorted(files.items()):
        dest=name+rel[len(prior):];entries.append({"relative":dest,**write_new(work/Path(dest),b)})
    dest=name+"/_zones.xml";entries.append({"relative":dest,**write_new(work/Path(dest),data)})
    if len(entries)!=180:raise ValueError("incomplete staged source")
    (pre/name).mkdir(exist_ok=False)
    for f in sorted(entries,key=lambda f:f["relative"]==name+".xml"):
        rel=f["relative"]
        if write_new(pre/Path(rel),(work/Path(rel)).read_bytes())["sha256"]!=f["sha256"]:raise ValueError("native source readback")
    r={"schema":"plamer.e04h.lagner-zone-stage.v1","fixture":name,"prior_fixture":prior,"zone_ids":sorted(v["id"] for v in good),"zones":good,"source_files":len(entries),"files":entries,"baseline_payload_hashes":hashes,"excluded":excluded,"config_candidate":{"changes":[],"files":[],"runtime_verified":False,"applied_to_native_source":False,"scope":"geometry only; no Lagner functional config changes inferred"},"original_islands_modified":False}
    emit(a.output,r);print("PLAMER_E04H_STAGE "+json.dumps({k:v for k,v in r.items() if k not in ("files","zones")},separators=(",",":")))

def verify_lagner(a):
    s=verified_json(a.staged,a.stage_hash)
    if s["schema"]!="plamer.e04h.lagner-zone-stage.v1" or s["prior_fixture"]!=BASE or len(s["zone_ids"])!=33 or len(s["excluded"])!=3:raise ValueError("Lagner stage mismatch")
    verify(a,size=SIZE,schema="plamer.e04h.lagner-zone-verify.v1",marker="PLAMER_E04H_VERIFY")

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--mode",choices=("stage","verify"),required=True)
    for n in ("calibration","geometry","flags","snapshot","audit","lagner","central-verified","output","staged","opened"):p.add_argument("--"+n,type=Path)
    for n in ("run","stage-hash","open-hash"):p.add_argument("--"+n)
    a=p.parse_args()
    if a.mode=="stage":stage(a)
    else:verify_lagner(a)
