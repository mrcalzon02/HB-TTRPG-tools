"""E03f: diagnose the already-built mask experiment without altering any editor sources."""
import argparse,collections,hashlib,json,math,re,statistics,struct
from pathlib import Path,PurePosixPath
from preserve import ensure_path,digest
from island_restore import root_media
from layer_scale_audit import verified_json
from compiled_calibration import dds_u16
from mask_channel_calibration import read_dds8,patches,decode_tga,logical_offset,N,PRIOR,LAYERS
from tiled_fixture_stage import expected,height_tile

STAGE_SHA="100c74812b024316b49354332ea751f88bdd58dd81665045aeda7e2f47c7bb37"
OPEN_SHA="13808c50ed9e6de12a2d6b6ffe9fce3a79e1e43e305b5b7dbA2717c9650abe39".lower()
CAL_SHA="1aa8687134366c824fc86ae101ee26085b603d7478c314b3fa1b42a7e107fd9a"
BASE_EXTRUDE_SHA="10de92b12ec555f366b91cc368c80b051d401bd6c6e3f5995eb6631454cf03e8"
FIXTURE="level_plamer_e03_mask_47632872906"

def summarize(values):
    n=len(values)
    return {"samples":n,"changed":sum(v!=0 for v in values),"minimum":min(values),"maximum":max(values),
      "mean":statistics.mean(values),"median":statistics.median(values),
      "max_absolute_error":max(abs(v) for v in values),"common":collections.Counter(values).most_common(12)}
def compact_probes(raw,n):
    return [{"orientation":k,"probes":[{"tile":p["tile"],"layer":p["layer"],"channel":p["channel"],
        "medians":[b["median"] for b in p["bands"]],"response_span":p["response_span"]}
        for p in patches(raw,n,k)]} for k in range(8)]
def verify_sources(stage,private,root):
    checks=[];heights={}
    for f in stage["files"]:
        rel=f["relative"]
        if not(rel==FIXTURE+".xml" or rel.startswith(FIXTURE+"/")) or not all(re.fullmatch(r"[A-Za-z0-9_.-]+",p) and p not in (".","..") for p in PurePosixPath(rel).parts):
            raise ValueError("unsafe manifest path")
        before=ensure_path(private/"mask-source"/Path(rel))
        if digest(before).lower()!=f["sha256"].lower() or before.stat().st_size!=f["bytes"]:raise ValueError("private staged source changed")
        current=ensure_path(root/Path(rel))
        if current.stat().st_size>16*1024**2:raise ValueError("native source size limit")
        actual=digest(current).lower()
        checks.append({"relative":rel,"unchanged":actual==f["sha256"].lower(),"sha256":actual})
        m=re.fullmatch(re.escape(FIXTURE)+r"/data/([0-3])_([0-3])/_height\.dds",rel)
        if m:
            x,y=int(m[1]),int(m[2]);w,h,vs=height_tile(current.read_bytes())
            want=(97 if x==3 else 96,97 if y==3 else 96)
            if (w,h)!=want:raise ValueError("saved height tile dimensions changed")
            dv=[round(v*65535)-expected(x*96+i%w,y*96+i//w) for i,v in enumerate(vs)]
            heights[x,y]=summarize(dv)
    if len(checks)!=179 or len(heights)!=16:raise ValueError("source coverage")
    return {"files_checked":len(checks),"changed_files":[v for v in checks if not v["unchanged"]],
            "saved_height_exact":all(v["changed"]==0 for v in heights.values()),
            "height_tiles":[{"tile":list(k),**v} for k,v in sorted(heights.items())]}
def inspect(a):
    stage=verified_json(a.prior/"mask-stage.json",STAGE_SHA);opened=verified_json(a.prior/"mask-open.json",OPEN_SHA)
    cal=verified_json(a.calibration,CAL_SHA)
    if stage["fixture"]!=FIXTURE or opened["fixture"]!=FIXTURE or not opened["scene_tree_verified"] or not opened["scene_outputs_stable"] or opened["warnings"] or opened["save_modal"]:raise ValueError("prior native evidence unavailable")
    media=root_media();root=ensure_path(media/"prebuild");level=ensure_path(media/"levels"/FIXTURE);base=ensure_path(media/"levels"/PRIOR)
    sources=verify_sources(stage,a.prior,root)
    receipts={v["relative"]:v for v in opened["compiled_files"]}
    def read(name):
        p=ensure_path(level/name)
        if p.stat().st_size>16*1024**2 or name not in receipts or digest(p).lower()!=receipts[name]["sha256"].lower():raise ValueError("compiled output drift "+name)
        return p.read_bytes()
    bm,bv=dds_u16(ensure_path(base/"height_map.dds").read_bytes())
    hm,hv=dds_u16(read("height_map.dds"))
    if bv is None or hv is None or (bm["width"],bm["height"])!=(N,N) or (hm["width"],hm["height"])!=(N,N) or bm["sample_sha256"]!=cal["compiled_height"]["sample_sha256"]:raise ValueError("baseline or DDS encoding mismatch")
    if any(v!=expected(i%N,i//N) for i,v in enumerate(bv)):raise ValueError("baseline no longer exact")
    diffs=[y-x for x,y in zip(bv,hv)]
    tiles=[]
    for y in range(4):
        for x in range(4):
            w,h=(97 if x==3 else 96,97 if y==3 else 96)
            delta=[diffs[(96*y+j)*N+96*x+i] for j in range(h) for i in range(w)]
            tiles.append({"tile":[x,y],**summarize(delta)})
    out={"schema":"plamer.e03f.mask-diagnostic.v1","fixture":FIXTURE,"status":"existing-native-output-diagnosed",
        "source":sources,"height":{"baseline_sha256":bm["sample_sha256"],"compiled_sha256":hm["sample_sha256"],**summarize(diffs),
        "max_absolute_height_change_m_at_64m_span":max(abs(v) for v in diffs)*64/65535,"tiles":tiles,"orientations":compact_probes(diffs,N)},
        "outputs":[],"original_islands_modified":False,"height_gate_passed":not any(diffs)}
    for name in ("snow_map.dds","extrude_map.dds","fog_height.dds"):
        if name not in receipts:
            out["outputs"].append({"name":name,"status":"not-emitted"});continue
        m,raw=read_dds8(read(name))
        if raw is None:
            out["outputs"].append({"name":name,"status":"unsupported-encoding","metadata":m});continue
        rr={"name":name,"status":"decoded","metadata":m,"values":collections.Counter(raw).most_common(24),"unique":len(set(raw))}
        if name=="extrude_map.dds":
            prior=ensure_path(base/name)
            if digest(prior)!=BASE_EXTRUDE_SHA:raise ValueError("extrude baseline drift")
            meta,old=read_dds8(prior.read_bytes())
            if old is not None and len(old)==len(raw):
                rr["baseline_changed_samples"]=sum(a!=b for a,b in zip(old,raw));rr["baseline_values"]=collections.Counter(old).most_common(12)
        if (m["width"],m["height"])==(N,N):
            rr["orientations"]=compact_probes(raw,N)
            groups=collections.defaultdict(list)
            for mask,delta in zip(raw,diffs):
                if delta!=0:groups[mask].append(delta)
            rr["nonzero_height_delta_by_mask_value"]=[{"mask":k,**summarize(v)} for k,v in sorted(groups.items(),key=lambda p:-len(p[1]))[:12]]
        out["outputs"].append(rr)
    with a.output.open("x",encoding="utf8") as f:json.dump(out,f,indent=2);f.write("\n")
    def compact(row):
        r={k:v for k,v in row.items() if k!="orientations"}
        if "orientations" in row:
            r["identity_probes"]=row["orientations"][0]["probes"]
            r["orientation_spans"]=[{"orientation":o["orientation"],"spans":[p["response_span"] for p in o["probes"]]} for o in row["orientations"]]
        return r
    print("PLAMER_E03F_DIAGNOSTIC "+json.dumps({**out,"source":{**sources,"height_tiles":sources["height_tiles"]},"height":compact(out["height"]),"outputs":[compact(r) for r in out["outputs"]]},separators=(",",":")))
if __name__=="__main__":
    p=argparse.ArgumentParser()
    for name in ("prior","calibration","output"):p.add_argument("--"+name,type=Path,required=True)
    inspect(p.parse_args())
