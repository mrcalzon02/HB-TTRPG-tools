"""E03g: test empirical snow-height compensation on a new isolated calibration clone."""
import argparse,json,re,struct
from pathlib import Path,PurePosixPath
from preserve import ensure_path,digest
from island_restore import root_media
from layer_scale_audit import verified_json,write_new
from compiled_calibration import dds_u16
from mask_channel_calibration import read_dds8,N,PRIOR
from tiled_fixture_stage import expected,height_tile
from mask_response_diagnose import STAGE_SHA,OPEN_SHA,FIXTURE,summarize
DIAG_SHA="b943e13be3c5bcd2e9af3ce0b6dbbf8beafc3fab45bbf151cd5118d976c868a5"
BASE_HEIGHT="94828c9e070a3113ca9bbe30b745a4dd4bafe673455862d10c42486047c14f9a"
SNOW_HEIGHT="1949e8e7438a24298a68f9f1c82b5123a1acf165e0c6cd2f92629e000a05dfd1"
MASK_HASHES={"snow_map.dds":"8bbd9a7a3cf28dd8ec11af04f82046ce9e6757f857fe030d8a685079ff8347ca","extrude_map.dds":"3282c1d969c1fae395cc943fa040219ee1e31b13e2494639887d64a8fd047f35"}
def checked_height(path,sha):
    m,v=dds_u16(ensure_path(path).read_bytes())
    if v is None or (m["width"],m["height"])!=(N,N) or m["sample_sha256"]!=sha:raise ValueError("height receipt mismatch")
    return v
def inverse(base,with_snow):
    if len(base)!=len(with_snow):raise ValueError("grid count")
    result=[2*a-b for a,b in zip(base,with_snow)]
    if any(not 0<=v<=65535 for v in result):raise ValueError("inverse would clip base height")
    return result
def stage(a):
    s=verified_json(a.prior/"mask-stage.json",STAGE_SHA);o=verified_json(a.prior/"mask-open.json",OPEN_SHA)
    q=verified_json(a.diagnostic,DIAG_SHA)
    if s["fixture"]!=FIXTURE or o["fixture"]!=FIXTURE or q["fixture"]!=FIXTURE or not q["source"]["saved_height_exact"] or q["height"]["changed"]!=4165 or q["height_gate_passed"]:raise ValueError("unexpected diagnostic baseline")
    if not re.fullmatch(r"[0-9]{5,15}",a.run):raise ValueError("invalid run")
    media=root_media();pre=ensure_path(media/"prebuild");level=ensure_path(media/"levels")
    base=checked_height(level/PRIOR/"height_map.dds",BASE_HEIGHT)
    observed=checked_height(level/FIXTURE/"height_map.dds",SNOW_HEIGHT)
    if any(v!=expected(i%N,i//N) for i,v in enumerate(base)):raise ValueError("baseline pattern drift")
    target=inverse(base,observed);delta=[b-a for a,b in zip(base,observed)]
    if sum(v!=0 for v in delta)!=4165 or max(delta)!=4095 or min(delta)!=0:raise ValueError("diagnostic delta drift")
    name="level_plamer_e03_inverse_"+a.run
    if (pre/name).exists() or (pre/(name+".xml")).exists():raise FileExistsError("candidate exists")
    files={};changes={};tile_count=0
    for f in s["files"]:
        rel=f["relative"]
        if not(rel==FIXTURE+".xml" or rel.startswith(FIXTURE+"/")) or not all(re.fullmatch(r"[A-Za-z0-9_.-]+",p) and p not in (".","..") for p in PurePosixPath(rel).parts):raise ValueError("unsafe path")
        p=ensure_path(a.prior/"mask-source"/Path(rel))
        if digest(p).lower()!=f["sha256"].lower() or p.stat().st_size!=f["bytes"] or p.stat().st_size>16*1024**2:raise ValueError("private source drift")
        data=p.read_bytes();files[rel]=data
        m=re.fullmatch(re.escape(FIXTURE)+r"/data/([0-3])_([0-3])/_height\.dds",rel)
        if not m:continue
        x,y=int(m[1]),int(m[2]);w,h,vals=height_tile(data);tile_count+=1
        if (w,h)!=(97 if x==3 else 96,97 if y==3 else 96):raise ValueError("height tile dimensions")
        indices=[(y*96+j)*N+x*96+i for j in range(h) for i in range(w)]
        if any(round(v*65535)!=base[k] for v,k in zip(vals,indices)):raise ValueError("staged base sample mismatch")
        if any(delta[k] for k in indices):
            values=[target[k] for k in indices]
            b=data[:128]+b"".join(struct.pack("<f",v/65535) for v in values)
            _,_,v=height_tile(b)
            if [round(x*65535) for x in v]!=values:raise ValueError("inverse float roundtrip")
            changes[rel]=b
    if len(files)!=179 or tile_count!=16 or not changes:raise ValueError("manifest or tile coverage")
    alias=FIXTURE+"/_height_source.png";first=FIXTURE+"/data/0_0/_height.dds"
    if files[alias]!=files[first]:raise ValueError("root alias mismatch")
    if first in changes:changes[alias]=changes[first]
    work=a.output.parent/"inverse-source";work.mkdir(exist_ok=False)
    entries=[]
    for rel,data in sorted(files.items()):
        dest=name+rel[len(FIXTURE):]
        entries.append({"relative":dest,**write_new(work/Path(dest),changes.get(rel,data)),"modified":rel in changes})
    (pre/name).mkdir(exist_ok=False)
    for f in sorted(entries,key=lambda v:v["relative"]==name+".xml"):
        rel=f["relative"]
        if write_new(pre/Path(rel),(work/Path(rel)).read_bytes())["sha256"]!=f["sha256"]:raise ValueError("candidate copy mismatch")
    r={"schema":"plamer.e03g.inverse-stage.v1","fixture":name,"source_files":len(files),"changed_height_files":len(changes),"compensated_samples":sum(v!=0 for v in delta),"compensation_range_u16":[min(delta),max(delta)],"expected_height_sha256":BASE_HEIGHT,"expected_mask_sha256":MASK_HASHES,"original_islands_modified":False,"status":"inverse-calibration-source-staged","files":entries}
    with a.output.open("x",encoding="utf8") as f:json.dump(r,f,indent=2);f.write("\n")
    print("PLAMER_E03G_STAGE "+json.dumps({k:v for k,v in r.items() if k!="files"},separators=(",",":")))
def verify(a):
    s=verified_json(a.staged,a.staged_hash);o=json.loads(ensure_path(a.opened).read_text(encoding="utf-8-sig"))
    if s["fixture"]!=o["fixture"] or o["status"]!="native-inverse-terrain-opened" or not o["scene_tree_verified"] or not o["scene_outputs_stable"] or o["warnings"] or o["save_modal"]:raise ValueError("native build unqualified")
    level=ensure_path(root_media()/"levels");p=ensure_path(level/s["fixture"])
    manifest={f["relative"]:f for f in o["compiled_files"]}
    def read(name):
        f=ensure_path(p/name)
        if name not in manifest or digest(f).lower()!=manifest[name]["sha256"].lower():raise ValueError("native output drift")
        return f.read_bytes()
    baseline=checked_height(level/PRIOR/"height_map.dds",BASE_HEIGHT)
    m,v=dds_u16(read("height_map.dds"))
    if v is None or (m["width"],m["height"])!=(N,N):raise ValueError("compiled height encoding")
    diffs=[b-a for a,b in zip(baseline,v)]
    masks={}
    for k,sha in MASK_HASHES.items():
        info,raw=read_dds8(read(k))
        if raw is None:raise ValueError("compiled mask encoding")
        masks[k]={"expected_sha256":sha,"observed_sha256":info["payload_sha256"],"exact":info["payload_sha256"]==sha}
    qualified=not any(diffs) and all(x["exact"] for x in masks.values())
    r={"schema":"plamer.e03g.inverse-verify.v1","status":"inverse-calibration-exact" if qualified else "inverse-calibration-inexact","fixture":s["fixture"],"height":{**summarize(diffs),"exact_samples":sum(x==0 for x in diffs),"payload_sha256":m["sample_sha256"]},"mask_comparison":masks,"native_open_verified":True,"scene_outputs_stable":True,"inverse_qualified":qualified,"original_islands_modified":False}
    with a.output.open("x",encoding="utf8") as f:json.dump(r,f,indent=2);f.write("\n")
    print("PLAMER_E03G_VERIFY "+json.dumps(r,separators=(",",":")))
    if not qualified:raise SystemExit(2)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--mode",choices=("stage","verify","self-test"),required=True)
    for name in ("prior","diagnostic","output","staged","opened"):p.add_argument("--"+name,type=Path)
    p.add_argument("--run");p.add_argument("--staged-hash");a=p.parse_args()
    if a.mode=="self-test":
        assert inverse([1000,2000,3000],[1000,2200,3300])==[1000,1800,2700]
        try:inverse([10],[30]);raise AssertionError("clipping accepted")
        except ValueError:pass
        print("PLAMER_E03G_SELF_TEST_PASS")
    elif a.mode=="stage" and all((a.prior,a.diagnostic,a.output,a.run)):stage(a)
    elif a.mode=="verify" and all((a.staged,a.staged_hash,a.opened,a.output)):verify(a)
    else:p.error("required arguments missing")
