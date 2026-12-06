"""E03d: refine Lagner Bay scale estimate, then stage a distinct native scale candidate."""
import argparse,hashlib,json,math,re,statistics,struct,sys,tempfile
from pathlib import Path,PurePosixPath
import xml.etree.ElementTree as ET
from preserve import ensure_path,digest
from island_restore import root_media,samples_from_snapshot
from layer_scale_audit import verified_json,write_new,bilinear,fit_rows,GROUND
from compiled_calibration import dds_u16
AUDIT_SHA="b638551f890d67e3d311e8d7b36462cb19df81c96d352c24584e3c9c3065a6ea"
LAGNER_STAGE="fcc6f82fdf62379ea5b4b83f7d3aa4ca79277d9feb72f3ee76d360b3fbcda5ac"
LAGNER="level_plamer_e03_lagner_47627399504"
def refine(audit,folder,vals):
    row=next(x for x in audit["maps"] if x["map"]=="lagnerbay")
    inv=verified_json(folder/"terrain-layers"/"lagnerbay"/"scene-inventory.json",row["source_scene_inventory"]["sha256"])
    allfit=row["scale_estimates"]["ground_like_objects"][0]
    if allfit["orientation"]!=0 or allfit["inlier_ratio"]<.9:raise ValueError("aggregate scale estimate insufficient")
    fits=[];ground=[]
    for g in inv["groups"]:
        name=g["path"]
        if not(name.startswith("plants/") or GROUND.search(name)):continue
        points=[]
        for v in g["records"]:
            x,y,z=v["position"];h=bilinear(vals,865,x,z,0)
            if h is not None:points.append((h,y))
        ground.extend(points)
        if len(points)>=30:
            f=fit_rows(points)
            if f and f["inlier_ratio"]>=.8 and f["inlier_normalized_height_span"]>=.12 and abs(f["fitted_max_height_span_m"]-allfit["fitted_max_height_span_m"])<=12:
                fits.append({"group":name,**f})
    if len(ground)<1000:raise ValueError("insufficient ground records")
    group_median=statistics.median(f["fitted_max_height_span_m"] for f in fits) if fits else None
    if group_median is not None and abs(group_median-allfit["fitted_max_height_span_m"])>3:raise ValueError("group estimates contradict aggregate")
    candidate=round(allfit["fitted_max_height_span_m"])
    if not 160<=candidate<=172:raise ValueError("unexpected scale range")
    fixed=[]
    for scale in range(candidate-3,candidate+4):
        residual=[y-scale*h for h,y in ground]
        absolute=[abs(v) for v in residual]
        fixed.append({"max_height":scale,"median_signed_offset_m":statistics.median(residual),"median_abs_error_zero_offset_m":statistics.median(absolute),
            "within_1_25m_zero_offset":sum(v<=1.25 for v in absolute),"samples":len(residual)})
    return {"selected_max_height_m":candidate,"selection":"rounded robust aggregate slope, compared with independent ground-object groups; provisional",
            "aggregate":allfit,"group_fit_count":len(fits),"group_median_scale_m":group_median,"group_fits":fits,"zero_offset_comparison":fixed}
def stage(a):
    audit=verified_json(a.audit/"layer-scale-audit.json",AUDIT_SHA)
    s=verified_json(a.lagner/"island-stage.json",LAGNER_STAGE)
    if s["fixture"]!=LAGNER or s["sample_count"]!=748225:raise ValueError("wrong native stage")
    raw,vals,_=samples_from_snapshot(a.snapshot,"lagner")
    if hashlib.sha256(raw).hexdigest()!=s["original_sample_sha256"]:raise ValueError("original height mismatch")
    estimate=refine(audit,a.audit,vals)
    scale=estimate["selected_max_height_m"]
    if not re.fullmatch(r"[0-9]{5,15}",a.run):raise ValueError("run identity")
    target="level_plamer_e03_lagner_scale_"+a.run
    root=ensure_path(root_media()/"prebuild")
    if (root/target).exists() or (root/(target+".xml")).exists():raise FileExistsError("scale candidate already exists")
    work=a.output.parent/"scale-source";work.mkdir(exist_ok=False)
    manifest=[]
    for f in s["files"]:
        rel=f["relative"]
        if rel!=LAGNER+".xml" and not rel.startswith(LAGNER+"/"):raise ValueError("unexpected manifest path")
        if not all(re.fullmatch(r"[A-Za-z0-9_.-]+",p) and p not in (".","..") for p in PurePosixPath(rel).parts):raise ValueError("unsafe stage path")
        src=ensure_path(a.lagner/"island-source"/Path(rel))
        if digest(src).lower()!=f["sha256"].lower() or src.stat().st_size!=f["bytes"]:raise ValueError("stage source changed")
        data=src.read_bytes()
        new=target+rel[len(LAGNER):]
        if rel==LAGNER+".xml":
            if re.search(br"<!\s*(DOCTYPE|ENTITY)",data,re.I):raise ValueError("unsafe descriptor")
            node=ET.fromstring(data)
            if node.tag!="Terrain" or node.attrib.get("MaxHeight")!="64" or node.attrib.get("NumBlocksX")!="18" or node.attrib.get("NumBlocksZ")!="18":raise ValueError("descriptor preconditions")
            node.set("MaxHeight",str(scale));data=ET.tostring(node,encoding="utf-8")
        manifest.append({"relative":new,**write_new(work/Path(new),data),"descriptor_changed":rel==LAGNER+".xml"})
    if len(manifest)!=179 or sum(v["descriptor_changed"] for v in manifest)!=1:raise ValueError("unexpected source change set")
    (root/target).mkdir(exist_ok=False)
    for f in sorted(manifest,key=lambda v:v["relative"].endswith(".xml") and v["relative"]==target+".xml"):
        rel=f["relative"]
        if write_new(root/Path(rel),(work/Path(rel)).read_bytes())["sha256"]!=f["sha256"]:raise ValueError("native staged copy mismatch")
    r={"schema":"plamer.e03d.scale-stage.v1","fixture":target,"source_files":len(manifest),"estimate":estimate,"original_sample_sha256":hashlib.sha256(raw).hexdigest(),
       "original_world_scale_verified":False,"files":manifest,"status":"provisional-scale-candidate-staged"}
    with a.output.open("x",encoding="utf8") as f:json.dump(r,f,indent=2);f.write("\n")
    print("PLAMER_E03D_STAGE "+json.dumps({k:v for k,v in r.items() if k!="files"},separators=(",",":")))
def verify(a):
    s=verified_json(a.staged,a.staged_hash);o=json.loads(a.opened.read_text(encoding="utf-8-sig"))
    if o["fixture"]!=s["fixture"] or o["status"]!="native-scale-terrain-opened" or not o["scene_tree_verified"] or o["warnings"] or not o["scene_outputs_stable"] or o["save_modal"]:raise ValueError("native stable scene gate")
    raw,vals,_=samples_from_snapshot(a.snapshot,"lagner")
    media=root_media();level=ensure_path(media/"levels"/s["fixture"]);source=ensure_path(media/"prebuild"/(s["fixture"]+".xml"))
    d=ET.fromstring(source.read_bytes());scale=s["estimate"]["selected_max_height_m"]
    if d.attrib.get("MaxHeight")!=str(scale):raise ValueError("native saved max height did not persist")
    info,v=dds_u16(ensure_path(level/"height_map.dds").read_bytes())
    if v is None or (info["width"],info["height"])!=(865,865) or info["sample_sha256"]!=s["original_sample_sha256"] or any(x!=y for x,y in zip(v,vals)):raise ValueError("native scaled height differs from original")
    r={"schema":"plamer.e03d.scale-verify.v1","fixture":s["fixture"],"selected_max_height_m":scale,
       "native_saved_scale":d.attrib["MaxHeight"],"original_normalized_samples_exact":len(vals),"compiled_sample_sha256":info["sample_sha256"],
       "scene_outputs_stable":True,"native_open_verified":True,"viewport_focus":o.get("viewport_focus"),"focused_capture":o.get("focused_capture"),
       "original_world_scale_verified":False,"rendered_geometry_verified":False,
       "limitations":"Candidate scale based on ground-placement fit. Visual proof requires inspection of actual captured terrain."}
    with a.output.open("x",encoding="utf8") as f:json.dump(r,f,indent=2);f.write("\n")
    print("PLAMER_E03D_VERIFY "+json.dumps(r,separators=(",",":")))
def self_test():
    n=ET.fromstring(b'<Terrain NumBlocksX="18" NumBlocksZ="18" MaxHeight="64"/>');n.set("MaxHeight","166");assert ET.fromstring(ET.tostring(n)).attrib["MaxHeight"]=="166"
    print("PLAMER_E03D_SELF_TEST_PASS")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--mode",choices=("stage","verify","self-test"),required=True)
    for n in ("audit","lagner","snapshot","output","staged","opened"):p.add_argument("--"+n,type=Path)
    p.add_argument("--run");p.add_argument("--staged-hash");a=p.parse_args()
    if a.mode=="self-test":self_test()
    elif a.mode=="stage" and all((a.audit,a.lagner,a.snapshot,a.output,a.run)):stage(a)
    elif a.mode=="verify" and all((a.staged,a.staged_hash,a.opened,a.snapshot,a.output)):verify(a)
    else:p.error("required arguments missing")
