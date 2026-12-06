"""E03j: native quickmud red/alpha factorial experiment and original-mask candidate.
No original or prior candidate writes. Prediction is diagnostic; only compiled output is scored.
"""
import argparse,collections,hashlib,json,re,statistics,struct
from pathlib import Path,PurePosixPath
from preserve import ensure_path,digest
from island_restore import root_media
from layer_scale_audit import verified_json,write_new
from mask_channel_calibration import decode_tga,encode_tga,logical_offset,read_dds8,PRIOR,PRIOR_SHA,CAL_SHA
from compiled_calibration import dds_u16
from tiled_fixture_stage import expected
from lagner_snow_restore import modify_snow,read_manifest,read_original,read_native,diff,N as LAGNER_N,TILE as LAGNER_TILE
REDS=(0,16,64,255)
ALPHAS=(0,16,128,255)
SNOW=(0,1,6,32)
CATS=(0,128,255)
DEFAULT=(0,255)
LAGNER_STAGE="a8f2483d1b6b2c6bc3591759e6c880b4a8441807b5eef9b4ce9cb9b3edf49a39"
LAGNER_OPEN="56a3bcc43988f651d4b758cf9238362471bc3247d71cc3da1433605c54966ba8"
LAGNER_MEASURE="5983833ac8d8584a7a1e22092c9f54e9454fddc88b39189c322158fae4c67c5d"
LAGNER_FIXTURE="level_plamer_e03_snow_lagner_correct_47678562284"
N=385
KEYS={(x,y) for x in range(4) for y in range(4)}

def sha(b):return hashlib.sha256(b).hexdigest()
def report(path,row,marker):
    ensure_path(path.parent)
    with path.open("x",encoding="utf8") as f:json.dump(row,f,indent=2);f.write("\n")
    print(marker+" "+json.dumps({k:v for k,v in row.items() if k!="files"},separators=(",",":")))
def read_files(s,folder):
    fixture=s["fixture"];files={}
    for f in s["files"]:
        rel=f["relative"]
        if not(rel==fixture+".xml" or rel.startswith(fixture+"/")) or not all(re.fullmatch(r"[A-Za-z0-9_.-]+",p) and p not in (".","..") for p in PurePosixPath(rel).parts):raise ValueError("unsafe source path")
        p=ensure_path(folder/Path(rel))
        if p.stat().st_size!=f["bytes"] or p.stat().st_size>16*1024**2 or digest(p).lower()!=f["sha256"].lower() or rel in files:raise ValueError("source manifest drift")
        files[rel]=p.read_bytes()
    actual={p.relative_to(folder).as_posix() for p in (folder/fixture).rglob("*") if p.is_file()}|{fixture+".xml"}
    if len(files)!=179 or actual!=set(files):raise ValueError("source manifest incomplete")
    return fixture,files
def modify_quickmud(data,pairs):
    m,head,px,tail=decode_tga(data);w,h=m["width"],m["height"]
    if m["bits"]!=32 or len(pairs)!=w*h:raise ValueError("quickmud source dimensions")
    before=bytes(px)
    if any(v!=0 for v in before[2::4]) or any(v!=255 for v in before[3::4]):raise ValueError("unexpected baseline red/alpha")
    for y in range(h):
        for x in range(w):
            r,a=pairs[y*w+x];offset=logical_offset(m,x,y)
            if not(0<=r<=255 and 0<=a<=255):raise ValueError("channel range")
            px[offset+2]=r;px[offset+3]=a
    b=encode_tga(m,head,px,tail)
    mm,_,v,_=decode_tga(b)
    if (mm["width"],mm["height"])!=(w,h) or v!=px or any(v[k::4]!=before[k::4] for k in (0,1)):raise ValueError("TGA roundtrip")
    return b,sum(p!=DEFAULT for p in pairs)
def clone(a,phase,fixture,files,changes,extra):
    if not re.fullmatch(r"[0-9]{5,15}",a.run):raise ValueError("run id")
    name="level_plamer_e03_mud_"+phase+"_"+a.run
    root=ensure_path(root_media()/"prebuild")
    if (root/name).exists() or (root/(name+".xml")).exists():raise FileExistsError("candidate exists")
    work=a.output.parent/"mud-source";work.mkdir(exist_ok=False)
    entries=[]
    for rel,data in sorted(files.items()):
        new=name+rel[len(fixture):]
        entries.append({"relative":new,**write_new(work/Path(new),changes.get(rel,data)),"modified":rel in changes})
    (root/name).mkdir(exist_ok=False)
    for f in sorted(entries,key=lambda v:v["relative"]==name+".xml"):
        rel=f["relative"]
        if write_new(root/Path(rel),(work/Path(rel)).read_bytes())["sha256"]!=f["sha256"]:raise ValueError("candidate readback")
    report(a.output,{"schema":"plamer.e03j.mud-stage.v1","phase":phase,"fixture":name,"prior_fixture":fixture,"source_files":len(entries),"modified_files":len(changes),"files":entries,"original_islands_modified":False,**extra},"PLAMER_E03J_STAGE")

def stage_cal(a):
    s=verified_json(a.prior/"tile-stage.json",PRIOR_SHA);v=verified_json(a.calibration,CAL_SHA)
    if s["fixture"]!=PRIOR or s["height_resolution"]!=[N,N] or not v["compiled_equivalence_verified"] or v["best_transform"]["max_abs_error"]!=0:raise ValueError("calibration baseline")
    fixture,files=read_files(s,a.prior/"tiled-source")
    changes={};mud=set();snow=set();metadata=[]
    for rel,data in files.items():
        m=re.fullmatch(re.escape(fixture)+r"/data/([0-3])_([0-3])/(_quickmud\.tga|_snow\.tga)",rel)
        if not m:continue
        x,y=int(m[1]),int(m[2]);info,_,_,_=decode_tga(data);w,h=info["width"],info["height"]
        if m[3]=="_quickmud.tga":
            r,alpha=REDS[x],ALPHAS[y];b,count=modify_quickmud(data,[(r,alpha)]*(w*h));mud.add((x,y))
            metadata.append({"tile":[x,y],"red":r,"alpha":alpha,"quickmud_dimensions":[w,h],"changed_pixels":count})
        else:
            if (w,h)!=(96+(x==3),96+(y==3)):raise ValueError("snow dimensions")
            b,count=modify_snow(data,bytes(SNOW[min(3,j*4//h)] for j in range(h) for i in range(w)));snow.add((x,y))
        if b!=data:changes[rel]=b
    if mud!=KEYS or snow!=KEYS:raise ValueError("incomplete probe coverage")
    clone(a,"cal",fixture,files,changes,{"status":"factorial-probe-staged","red_levels":REDS,"alpha_levels":ALPHAS,"snow_levels":SNOW,"probe_tiles":metadata,"editable_base_height_unchanged":True})

def native_outputs(s,o,n):
    if s["fixture"]!=o["fixture"] or o["status"]!="native-mud-terrain-opened" or not o["scene_tree_verified"] or not o["scene_outputs_stable"] or not o["save_command_sent"] or o["warnings"] or o["save_modal"]:raise ValueError("unqualified native open")
    folder=ensure_path(root_media()/"levels"/s["fixture"]);manifest={v["relative"]:v for v in o["compiled_files"]}
    def read(name):
        p=ensure_path(folder/name)
        if name not in manifest or p.stat().st_size!=manifest[name]["bytes"] or p.stat().st_size>16*1024**2 or digest(p).lower()!=manifest[name]["sha256"].lower():raise ValueError("compiled receipt drift")
        return p.read_bytes()
    hm,h=dds_u16(read("height_map.dds"));sm,snow=read_dds8(read("snow_map.dds"));em,e=read_dds8(read("extrude_map.dds"))
    if any(v is None for v in (h,snow,e)) or any((m["width"],m["height"])!=(n,n) for m in (hm,sm,em)) or not set(e).issubset(CATS):raise ValueError("native output encoding or dimensions")
    return h,snow,e,{"height":hm["sample_sha256"],"snow":sm["payload_sha256"],"extrude":em["payload_sha256"]}
def native_receipts(a):
    return verified_json(a.staged,a.stage_hash),verified_json(a.opened,a.open_hash)
def verify_cal(a):
    s,o=native_receipts(a)
    if s["phase"]!="cal" or s["red_levels"]!=list(REDS) or s["alpha_levels"]!=list(ALPHAS) or s["snow_levels"]!=list(SNOW):raise ValueError("unexpected factorial experiment")
    h,snow,e,hashes=native_outputs(s,o,N)
    probes=[];dry_changed=0
    for y,alpha in enumerate(ALPHAS):
        for x,r in enumerate(REDS):
            responses=[]
            for k,intensity in enumerate(SNOW):
                indices=[(y*96+12+24*k+j)*N+x*96+48+i for j in range(-3,4) for i in range(-3,4)]
                sm=collections.Counter(snow[i] for i in indices)
                ex=collections.Counter(e[i] for i in indices)
                deltas=[h[i]-expected(i%N,i//N) for i in indices]
                if intensity==0:dry_changed+=sum(v!=0 for v in deltas)
                mode,count=ex.most_common(1)[0]
                stable=(sm=={intensity:len(indices)} and count==len(indices))
                responses.append({"snow":intensity,"observed_snow":sorted(sm.items()),"extrude":mode,"extrude_counts":sorted(ex.items()),"stable":stable,"height_delta_median":statistics.median(deltas),"height_delta_range":[min(deltas),max(deltas)]})
            probes.append({"red":r,"alpha":alpha,"responses":responses,"stable":all(v["stable"] for v in responses)})
    stable=[p for p in probes if p["stable"]]
    # Require observed dry controls and every categorical output, not a guessed inverse.
    qualified=not dry_changed and any((p["red"],p["alpha"])==DEFAULT for p in stable) and {p["responses"][0]["extrude"] for p in stable}==set(CATS)
    r={"schema":"plamer.e03j.mud-calibration.v1","fixture":s["fixture"],"status":"factorial-native-response-qualified" if qualified else "factorial-native-response-unqualified","qualified":qualified,"dry_category_coverage":sorted({p["responses"][0]["extrude"] for p in stable}),"default_pair_stable":any((p["red"],p["alpha"])==DEFAULT for p in stable),"probe_count":len(probes),"stable_pair_count":len(stable),"snow_levels":SNOW,"categories":CATS,"dry_height_changed_samples":dry_changed,"payload_hashes":hashes,"responses":probes,"native_open_verified":True,"original_islands_modified":False}
    report(a.output,r,"PLAMER_E03J_CALIBRATION")
    if not qualified:raise SystemExit(2)
def stage_lagner(a):
    q=verified_json(a.response,a.response_hash)
    # Explicitly scoped two-category experiment. The original full calibration
    # failed to establish a homogeneous category-128 response.
    if q["status"]!="factorial-native-response-unqualified" or q["dry_category_coverage"]!=[0,255] or q["dry_height_changed_samples"] or q["fixture"]!="level_plamer_e03_mud_cal_47690795660":raise ValueError("partial-response receipt not qualified")
    lookup={(p["red"],p["alpha"]):[v["extrude"] for v in p["responses"]] for p in q["responses"] if p["stable"]}
    if lookup.get(DEFAULT)!=[0,0,0,255] or lookup.get((64,255))!=[255,255,255,255]:raise ValueError("observed stable response changed")
    options=[(64,255)]
    s=verified_json(a.lagner/"snow-stage.json",LAGNER_STAGE);o=verified_json(a.lagner/"snow-open.json",LAGNER_OPEN);v=verified_json(a.lagner/"snow-measurement.json",LAGNER_MEASURE)
    if s["fixture"]!=LAGNER_FIXTURE or v["fixture"]!=LAGNER_FIXTURE or v["height"]["max_abs_error"]!=1:raise ValueError("Lagner baseline receipt")
    _,current_snow,current,hashes=read_native(s,o)
    if hashes!=v["payload_hashes"]:raise ValueError("Lagner baseline output drift")
    target_height,layers=read_original(a);target=layers["extrude_map"]
    if not set(target).issubset(CATS):raise ValueError("unexpected original categories")
    fixture,files=read_manifest(s,a.lagner/"snow-source")
    changes={};tiles=set();predicted_gain=0;cell_count=0;edited_cells=0;pair_counts=collections.Counter();baseline_errors=0
    snow_bins=[min(range(len(SNOW)),key=lambda k:abs(value-SNOW[k])) for value in range(256)]
    for rel,data in files.items():
        m=re.fullmatch(re.escape(fixture)+r"/data/([0-3])_([0-3])/_quickmud\.tga",rel)
        if not m:continue
        x,y=int(m[1]),int(m[2]);info,_,_,_=decode_tga(data);w,h=info["width"],info["height"]
        tw,th=LAGNER_TILE+(x==3),LAGNER_TILE+(y==3)
        if not (2<=w<=tw and 2<=h<=th):raise ValueError("quickmud resolution")
        # Coarse-cell assignment is a candidate registration approximation;
        # actual filtering/boundaries are assessed after native compilation.
        cells=[collections.Counter() for _ in range(w*h)]
        for j in range(th):
            for i in range(tw):
                index=(y*LAGNER_TILE+j)*LAGNER_N+x*LAGNER_TILE+i
                cell=(j*h//th)*w+i*w//tw
                cells[cell][(snow_bins[current_snow[index]],target[index],current[index])]+=1
        pairs=[]
        for c in cells:
            base_err=sum(n for (_,t,b),n in c.items() if t!=b)
            best=DEFAULT;cost=base_err
            # A conservative high-category repair: at least 80% of the
            # cell's target samples must be category 255, and don't alter
            # any cell containing original category 128 in this first pass.
            total=sum(c.values())
            high=sum(n for (_,t,_),n in c.items() if t==255)
            middle=sum(n for (_,t,_),n in c.items() if t==128)
            if total and high*5>=total*4 and middle==0:
                for pair in options:
                    guess=lookup[pair]
                    error=sum(n for (k,t,_),n in c.items() if guess[k]!=t)
                    if error<cost:best,cost=pair,error
            predicted_gain+=base_err-cost;baseline_errors+=base_err;pairs.append(best);pair_counts[best]+=1
        b,count=modify_quickmud(data,pairs);cell_count+=w*h;edited_cells+=count
        if b!=data:changes[rel]=b
        tiles.add((x,y))
    if tiles!=KEYS or baseline_errors!=v["extrude"]["changed_samples"] or predicted_gain<=0 or not changes:raise ValueError("no qualified predicted improvement")
    clone(a,"lagner",fixture,files,changes,{"status":"bounded-original-extrude-candidate-staged","source_cells":cell_count,"edited_cells":edited_cells,
         "predicted_improvement_samples":predicted_gain,"baseline_extrude_mismatches":baseline_errors,"baseline_payload_hashes":hashes,
         "pair_counts":[{"red":k[0],"alpha":k[1],"cells":n} for k,n in sorted(pair_counts.items())],"registration":"proportional coarse-cell estimate, unverified","scope":"partial category-255 only; minimum 80% target category-255 per cell, exclude cells with original category 128","height_and_snow_source_unchanged":True})
def verify_lagner(a):
    s,o=native_receipts(a)
    if s["phase"]!="lagner":raise ValueError("wrong candidate")
    h,snow,e,hashes=native_outputs(s,o,LAGNER_N)
    p=verified_json(a.lagner/"snow-stage.json",LAGNER_STAGE);q=verified_json(a.lagner/"snow-open.json",LAGNER_OPEN);v=verified_json(a.lagner/"snow-measurement.json",LAGNER_MEASURE)
    oldh,olds,olde,prior=read_native(p,q)
    if prior!=v["payload_hashes"] or prior!=s["baseline_payload_hashes"]:raise ValueError("prior mask drift")
    target,original=read_original(a);ext=original["extrude_map"]
    errors=diff(ext,e);before=diff(ext,olde)
    cm=[[sum(t==a and b==c for t,b in zip(ext,e)) for c in CATS] for a in CATS]
    cm0=[[sum(t==a and b==c for t,b in zip(ext,olde)) for c in CATS] for a in CATS]
    unchanged_height=hashes["height"]==prior["height"];unchanged_snow=hashes["snow"]==prior["snow"]
    improved=errors["changed_samples"]<before["changed_samples"]
    r={"schema":"plamer.e03j.original-extrude-result.v1","fixture":s["fixture"],"status":"native-extrude-improved" if improved and unchanged_height and unchanged_snow else "candidate-not-qualified",
       "native_open_verified":True,"scene_outputs_stable":True,"height":diff(target,h),"snow":diff(original["snow_map"],snow),"extrude":errors,"baseline_extrude":before,
       "improved_samples":before["changed_samples"]-errors["changed_samples"],"height_payload_unchanged":unchanged_height,"snow_payload_unchanged":unchanged_snow,
       "confusion_categories":CATS,"original_vs_candidate":cm,"original_vs_baseline":cm0,"payload_hashes":hashes,"candidate_qualified":improved and unchanged_height and unchanged_snow,
       "original_islands_modified":False,"limits":"Partial category-255 experiment; the full three-category calibration remains unqualified. Categorical agreement only, not original mud depth/wetness or gameplay proof."}
    report(a.output,r,"PLAMER_E03J_RESULT")
def self_test():
    head=struct.pack("<BBBHHBHHHHBB",0,0,2,0,0,0,0,0,2,2,32,0x28)
    b=head+bytes([2,3,0,255])*4;out,n=modify_quickmud(b,[(0,255),(16,255),(0,0),(64,128)])
    assert n==3 and out[18:]==bytes([2,3,0,255,2,3,16,255,2,3,0,0,2,3,64,128])
    print("PLAMER_E03J_SELF_TEST_PASS")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--mode",choices=("self-test","stage-cal","verify-cal","stage-lagner","verify-lagner"),required=True)
    for k in ("prior","calibration","output","staged","opened","response","lagner","audit","snapshot"):p.add_argument("--"+k,type=Path)
    for k in ("run","stage-hash","open-hash","response-hash"):p.add_argument("--"+k)
    a=p.parse_args()
    if a.mode=="self-test":self_test()
    elif a.mode=="stage-cal":stage_cal(a)
    elif a.mode=="verify-cal":verify_cal(a)
    elif a.mode=="stage-lagner":stage_lagner(a)
    else:verify_lagner(a)
