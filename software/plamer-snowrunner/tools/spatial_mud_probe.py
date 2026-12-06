"""E03k: measure isolated native quickmud cell footprints at Lagner Bay resolution.
Read-only against prior sources; all experiments are uniquely named clones.
"""
import argparse,collections,json,math,re,statistics,struct
from pathlib import Path
from preserve import ensure_path,digest
from island_restore import root_media
from layer_scale_audit import verified_json
from mask_channel_calibration import decode_tga,read_dds8
from compiled_calibration import dds_u16
from mud_recovery import clone,modify_quickmud,read_files,report,KEYS,DEFAULT
from lagner_snow_restore import N,TILE,HEIGHT_SHA,read_original,read_manifest,read_native,diff
BASE="level_plamer_e03_lagner_scale_47628680248"
BASE_STAGE="4fdaa7356b56eece8f0f65578307ac8a2eb34cc1241a8de89f29e468d62e910e"
BASE_OPEN="7fff8cff65ac792ea1e2fba21fcaf9e92e7a32dc5d5976862e68cc45b59c9633"
BASE_VERIFY="c55f111e4fd54ed9e881252e4d43b0ced309d005a8c3d392ad577141902f7a16"
REDS=(4,8,12,16,24,32,64,128,255)

def native_file(folder,receipt,name):
    item=next(x for x in receipt["compiled_files"] if x["relative"]==name)
    p=ensure_path(folder/name)
    if p.stat().st_size!=item["bytes"] or p.stat().st_size>16*1024**2 or digest(p).lower()!=item["sha256"].lower():raise ValueError("native output drift "+name)
    return p.read_bytes()

def baseline(folder):
    s=verified_json(folder/"scale-stage.json",BASE_STAGE)
    o=verified_json(folder/"scale-open.json",BASE_OPEN)
    v=verified_json(folder/"scale-verification.json",BASE_VERIFY)
    if s["fixture"]!=BASE or o["fixture"]!=BASE or v["fixture"]!=BASE or not v["native_open_verified"] or v["native_saved_scale"]!="166" or v["compiled_sample_sha256"]!=HEIGHT_SHA or not v["scene_outputs_stable"]:raise ValueError("baseline receipt mismatch")
    level=ensure_path(root_media()/"levels"/BASE)
    m,h=dds_u16(native_file(level,o,"height_map.dds"));e,b=read_dds8(native_file(level,o,"extrude_map.dds"))
    if h is None or b is None or (m["width"],m["height"])!=(N,N) or (e["width"],e["height"])!=(N,N) or m["sample_sha256"]!=HEIGHT_SHA or any(b):raise ValueError("dry zero-extrude baseline not qualified")
    return s,o,h,b

def nominal(x,y,w,h,i,j):
    tw,th=TILE+(x==3),TILE+(y==3)
    return x*TILE+(i+.5)*tw/w,y*TILE+(j+.5)*th/h

def stage(a):
    s,o,_,_=baseline(a.base)
    fixture,files=read_manifest(s,a.base/"scale-source")
    changes={};probes=[];tiles=set()
    for rel,data in files.items():
        m=re.fullmatch(re.escape(fixture)+r"/data/([0-3])_([0-3])/_quickmud\.tga",rel)
        if not m:continue
        x,y=int(m[1]),int(m[2]);info,_,_,_=decode_tga(data);w,h=info["width"],info["height"]
        if not(18<=w<=64 and 18<=h<=64):raise ValueError("unexpected native mud dimensions "+str((x,y,w,h)))
        print("PLAMER_E03K_NATIVE_TILE "+json.dumps({"tile":[x,y],"dimensions":[w,h]}))
        pairs=[DEFAULT]*(w*h)
        for k,r in enumerate(REDS):
            # Three-by-three sparse impulses, separated by at least nine cells.
            # Shift the red-strength assignment on each tile for replication.
            i=(w//6,w//2,5*w//6)[k%3];j=(h//6,h//2,5*h//6)[k//3]
            red=REDS[(k+3*x+y)%len(REDS)]
            pairs[j*w+i]=(red,255)
            cx,cy=nominal(x,y,w,h,i,j)
            probes.append({"tile":[x,y],"cell":[i,j],"dimensions":[w,h],"red":red,"nominal_center":[cx,cy]})
        b,count=modify_quickmud(data,pairs)
        if count!=9:raise ValueError("probe count")
        changes[rel]=b;tiles.add((x,y))
    if tiles!=KEYS or len(probes)!=144:raise ValueError("probe coverage")
    clone(a,"cal",fixture,files,changes,{"status":"sparse-quickmud-spatial-probes-staged","probe_kind":"E03k-dry-Lagner-size","probes":probes,"base_height_sha256":HEIGHT_SHA,"height_and_snow_source_unchanged":True})

def analyze(a):
    s=verified_json(a.staged,a.stage_hash);o=verified_json(a.opened,a.open_hash)
    if s["phase"]!="cal" or s["probe_kind"]!="E03k-dry-Lagner-size" or s["fixture"]!=o["fixture"] or o["status"]!="native-mud-terrain-opened" or not o["scene_tree_verified"] or not o["scene_outputs_stable"] or not o["save_command_sent"] or o["warnings"] or o["save_modal"]:raise ValueError("native spatial fixture not qualified")
    _,_,bh,be=baseline(a.base)
    level=ensure_path(root_media()/"levels"/s["fixture"])
    hm,h=dds_u16(native_file(level,o,"height_map.dds"));em,e=read_dds8(native_file(level,o,"extrude_map.dds"))
    if h is None or e is None or (hm["width"],hm["height"])!=(N,N) or (em["width"],em["height"])!=(N,N) or not set(e).issubset({0,128,255}):raise ValueError("output encoding")
    if h!=bh or hm["sample_sha256"]!=HEIGHT_SHA:raise ValueError("dry mud changed height")
    # The source never writes snow. Confirm no nonzero snow output if present.
    if any(f["relative"]=="snow_map.dds" for f in o["compiled_files"]):
        sm,snow=read_dds8(native_file(level,o,"snow_map.dds"))
        if snow is None or any(snow):raise ValueError("unexpected snow")
    points=s["probes"];buckets=[[] for p in points];unassigned=0
    # Probes are far apart. Assign changed pixels to nearest nominal center
    # only within a conservative 27-pixel radius. Report anything outside.
    for index,(v,b) in enumerate(zip(e,be)):
        if v==b:continue
        x,y=index%N,index//N
        dist,k=min(((x-p["nominal_center"][0])**2+(y-p["nominal_center"][1])**2,i) for i,p in enumerate(points))
        if dist>27**2:unassigned+=1
        else:buckets[k].append((x,y,v))
    rows=[]
    for p,pixels in zip(points,buckets):
        cx,cy=p["nominal_center"]
        row={**p,"count":len(pixels),"categories":sorted(collections.Counter(v for x,y,v in pixels).items())}
        if pixels:
            xs=[x for x,y,v in pixels];ys=[y for x,y,v in pixels]
            row.update({"bbox_relative":[min(xs)-cx,min(ys)-cy,max(xs)-cx,max(ys)-cy],
                        "centroid_offset":[statistics.mean(xs)-cx,statistics.mean(ys)-cy],
                        "max_radius":max(math.hypot(x-cx,y-cy) for x,y,v in pixels)})
        rows.append(row)
    by=[]
    for red in REDS:
        selected=[p for p in rows if p["red"]==red];active=[p for p in selected if p["count"]]
        counts=collections.Counter()
        for p in selected:counts.update(dict(p["categories"]))
        by.append({"red":red,"probes":len(selected),"active":len(active),"categories":sorted(counts.items()),
                   "median_pixels":statistics.median(p["count"] for p in selected),
                   "median_centroid_offset":[statistics.median(p["centroid_offset"][i] for p in active) for i in range(2)] if active else None,
                   "max_radius":max((p["max_radius"] for p in active),default=0)})
    high=[p for p in rows if p["red"]==64 and p["count"]]
    qualified=not unassigned and len(high)==16 and all(dict(p["categories"]).get(255,0)>0 for p in high)
    r={"schema":"plamer.e03k.spatial-response.v1","fixture":s["fixture"],"status":"spatial-impulse-measured" if qualified else "spatial-impulse-unqualified",
       "native_open_verified":True,"height_payload_unchanged":True,"snow_absent_or_zero":True,"samples":N*N,
       "probe_count":len(rows),"unassigned_changed_pixels":unassigned,"compiled_extrude_sha256":em["payload_sha256"],"strength_summary":by,
       "red64_support_radius_max":max((p["max_radius"] for p in high),default=None),"red64_centroid_offsets":[p["centroid_offset"] for p in high],
       "qualified_for_dry_spatial_model":qualified,"probes":rows,
       "limits":"Dry isolated impulse response, not proof of superposition, snow interaction, exact interpolation or original mud depth. No original or prior source modified."}
    # Keep the full table private; only compact structural metrics in logs.
    ensure_path(a.output.parent)
    with a.output.open("x",encoding="utf8") as f:json.dump(r,f,indent=2);f.write("\n")
    print("PLAMER_E03K_SPATIAL "+json.dumps({k:v for k,v in r.items() if k!="probes"},separators=(",",":")))
def self_test():
    assert nominal(0,0,31,31,0,0)==(216/62,216/62)
    assert nominal(3,3,32,32,31,31)[0]<865
    print("PLAMER_E03K_SELF_TEST_PASS")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--mode",choices=("self-test","stage","analyze"),required=True)
    for name in ("base","output","staged","opened"):p.add_argument("--"+name,type=Path)
    for name in ("run","stage-hash","open-hash"):p.add_argument("--"+name)
    a=p.parse_args()
    if a.mode=="self-test":self_test()
    elif a.mode=="stage":stage(a)
    else:analyze(a)
