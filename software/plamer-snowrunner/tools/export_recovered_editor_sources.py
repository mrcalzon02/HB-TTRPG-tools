"""Export editable recovery milestone, with reversible config candidates kept separate.
No original, live mod, save, or previously accepted source is modified.
"""
import argparse,hashlib,json,re,zipfile
from pathlib import Path
from preserve import ensure_path,digest
from layer_scale_audit import verified_json
from island_restore import root_media
from cargo_zone_integration import terrain_hashes
from named_zone_calibration import read_scene_file
from central_vehicle_fragment_audit import parse_records
from original_vehicle_inventory import scan,catalog
from full_vehicle_integration import match_transform
from vehicle_piece_calibration import vec
from zone_geometry_recover import emit
import xml.etree.ElementTree as ET
R={
"central":("47893071899","e05b","c45b91bb925062167efd58c0e7632b9a0a9162bac119e26521a19e484be8c3e4","0c28a6981d8b619f17ccc0d76c5e73d3c554eacc65bc05964a92347ab6033d0f","041f9c8a7eb4dfd49d1ec02b2ecab761aeebb6d096da2497b67c2689d7d0fd53",2497,624,8,52),
"lagner":("47897672822","e05c","66a6b1d06f10ba86b4e3f53bd035bb5c65a25d34ec3b33bfe389b6905e5aaf3f","38396469b7411bfad45f8d73f20f7c1db5c77c3e6b8f21dbcb336a1f0f95767e","ba674aac1c06f6fa34396d4bed5828a186b97475c16217886cf0c5c72333076e",865,216,10,36)}
CONFIGS={"lagnerbay/zone_settings.json":"dfeb393d7280b92ab48eabdfe13bffba9ef73f6934f025bb58424d759af73512","level_central_plamer/zone_settings.json":"4fee7e825fbb94138a52a23436f65f7eb08d69101a6e1ae2c6f7cf6eb6d2923d","plamer.6/zone_settings.json":"3631d8115fdd434d887d723ab7fa08563561741a5cc405fa795119d70de7cc85"}
PORT_SHA="d9d241565bfbb3987a78e9a8aec05b15e540b2c5cc151af47f9258692f64fd55"
MAX=32*1024**2
def sha(b):return hashlib.sha256(b).hexdigest()
def safe(rel):
    return all(re.fullmatch(r"[A-Za-z0-9_. -]+",p) and p not in (".","..") for p in rel.split("/"))
def add(files,rel,p,expected=None):
    p=ensure_path(p)
    if not safe(rel) or rel in files or p.stat().st_size>MAX:raise ValueError("export bounds")
    b=p.read_bytes()
    if expected and sha(b)!=expected.lower():raise ValueError("source drift "+rel)
    files[rel]=b
def collect(root,which,files,names):
    run,phase,ss,oo,vv,size,half,n,loc=R[which]
    reports=root/("plamer-"+phase+"-"+run+"-1-"+which)
    s=verified_json(reports/"central-zone-stage.json",ss);o=verified_json(reports/"central-zone-open.json",oo);v=verified_json(reports/"mission-vehicle-verification.json",vv)
    fix="level_plamer_e04_full_"+which+"_"+run
    if any(x["fixture"]!=fix for x in (s,o,v)) or v["native_locators"]!=loc or len(v["native_vehicles"])!=n or not all(x["source_and_compiled_transform_and_lock_verified"] for x in v["native_vehicles"]) or not v["terrain_payloads_unchanged"] or v["native_warnings"]:raise ValueError("acceptance receipt")
    media=root_media();pre=ensure_path(media/"prebuild");folder=ensure_path(pre/fix);level=ensure_path(media/"levels"/fix)
    if terrain_hashes(level,o,size)!=s["baseline_payload_hashes"]:raise ValueError("compiled terrain drift")
    z=verified_json(reports/"zone-reverification.json",v["zone_reverification_sha256"])
    if digest(ensure_path(folder/"_zones.xml"))!=z["native_zone_source_sha256"]:raise ValueError("zone source drift")
    compiled,rejected=scan(read_scene_file(level,o,"data_for_ssl.bin"),names,half)
    nodes=[]
    paths=list(folder.rglob("*"))
    if len(paths)>2000:raise ValueError("source count")
    for p in paths:
        ensure_path(p)
        if not p.is_file():continue
        rel=p.relative_to(folder).as_posix()
        if p.suffix.lower()==".xml" and "truck" in p.name.lower():
            _,records=parse_records(p.read_bytes())
            for t in records:
                pos=t.find("Position")
                nodes.append({"id":t.get("Id") or None,"model":t.get("Type"),"origin":vec(pos.get("Org")),"direction":vec(pos.get("Dir","(1; 0; 0)")),"up":vec(pos.get("Up","(0; 1; 0)")),"lock":t.get("IsLocked")})
        add(files,"editor-prebuild/"+fix+"/"+rel,p)
    add(files,"editor-prebuild/"+fix+".xml",pre/(fix+".xml"))
    if len(nodes)!=n or len(compiled)!=n:raise ValueError("vehicle count drift")
    for r in s["mission_vehicles"]:
        a=[x for x in nodes if match_transform(x,r)]
        b=[x for x in compiled if match_transform(x,r)]
        if len(a)!=1 or len(b)!=1 or a[0]["lock"]!=("true" if r["lock_byte_hypothesis"] else "false") or b[0]["lock_byte_hypothesis"]!=r["lock_byte_hypothesis"]:raise ValueError("vehicle drift")
    for file,h in (("central-zone-stage.json",ss),("central-zone-open.json",oo),("mission-vehicle-verification.json",vv),("zone-reverification.json",v["zone_reverification_sha256"])):
        add(files,"evidence/"+which+"/"+file,reports/file,h)
    return {"fixture":fix,"vehicles":n,"locators":loc,"source_file_count":sum(k.startswith("editor-prebuild/"+fix) for k in files)}
def self_test():
    assert safe("editor-prebuild/level.xml") and not safe("x/../y") and not safe("/root")
    for v in R.values():
        assert all(re.fullmatch(r"[0-9a-f]{64}",s) for s in v[2:5])
    print("PLAMER_E06B_EXPORT_SELF_TEST_PASS")
def main(a):
    files={};names=catalog();maps={k:collect(a.reports,k,files,names) for k in R}
    portroot=a.reports/"plamer-e04l-47714185019-1-audit"
    port=verified_json(portroot/"port-arrival-audit.json",PORT_SHA)
    # Discover exact previously staged candidate files by path suffix and pinned hash.
    for rel,h in CONFIGS.items():
        candidates=[p for p in portroot.rglob("zone_settings.json") if p.as_posix().endswith("/"+rel) and digest(ensure_path(p))==h]
        if len(candidates)!=1:raise ValueError("port candidate path not unique "+rel)
        add(files,"configuration-candidates-NOT-INSTALLED/"+rel,candidates[0],h)
    add(files,"evidence/port-arrival-audit.json",portroot/"port-arrival-audit.json",PORT_SHA)
    files["README.txt"]=("PLAMER EDITABLE RECOVERY MILESTONE\nBoth islands: 88 locators and 18 identified vehicles with locking parity.\nCopy editor-prebuild contents only to a separate editor workspace; names are isolated recovery fixture names, not release names.\nConfiguration candidates are separate, uninstalled hypotheses (manual cargo loading / Central Port).\nMissing scenery, roads, vegetation, original activation and grounding properties; partial terrain reconstruction. No gameplay acceptance. Not a distributable mod.\n").encode()
    manifest={"schema":"plamer.e06b.editable-source-export.v1","maps":maps,"entries":[{"path":k,"bytes":len(b),"sha256":sha(b)} for k,b in sorted(files.items())],"original_islands_modified":False,"gameplay_verified":False}
    files["manifest.json"]=(json.dumps(manifest,indent=2)+"\n").encode()
    if sum(map(len,files.values()))>512*1024**2:raise ValueError("export budget")
    dest=a.output.parent/"Plamer-editable-recovery.zip"
    with zipfile.ZipFile(dest,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for k,b in sorted(files.items()):z.writestr(k,b)
    with zipfile.ZipFile(dest) as z:
        if set(z.namelist())!=set(files) or any(sha(z.read(k))!=sha(b) for k,b in files.items()):raise ValueError("archive readback")
    out={"schema":"plamer.e06b.export-receipt.v1","maps":maps,"archive":str(dest),"archive_sha256":digest(dest),"archive_bytes":dest.stat().st_size,"files":len(files),"readback_exact":True,"gameplay_verified":False}
    emit(a.output,out);print("PLAMER_E06B_EXPORT "+json.dumps(out,separators=(",",":")))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true");p.add_argument("--reports",type=Path);p.add_argument("--output",type=Path)
    a=p.parse_args()
    if a.self_test:self_test()
    else:main(a)
