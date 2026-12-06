"""E03a: restore an original normalized elevation grid into a unique native scaffold.
Never changes an original package, a previous fixture, or a player save.
World maximum height 64m is a provisional calibration parameter, not recovered scale.
"""
import argparse,hashlib,json,math,re,struct,sys,tempfile,zipfile
from array import array
from pathlib import Path,PurePosixPath
import xml.etree.ElementTree as ET
from inventory import known_folder
from preserve import ensure_path,digest
from reference_audit import EXPECTED,open_archive
from terrain_recovery import parse_pct,read_member,png16
from compiled_calibration import dds_u16
from fixture_mask_audit import tga
MAPS={"lagner":("lagnerbay",18,865,"d69397ef7b0b0b1a11b6af472c83abaa50625fddce4a3ac96dc7ea16a61e660c"),
      "central":("level_central_plamer",52,2497,"879403965f94116e65881e7ee12b310b714b00c3a93535d5406bc2974a94356f")}
CAL_SHA="1aa8687134366c824fc86ae101ee26085b603d7478c314b3fa1b42a7e107fd9a"
MAX_FILE=64*1024**2
def read_verified(p,sha):
    ensure_path(p)
    if digest(p).lower()!=sha.lower():raise ValueError("receipt mismatch: "+p.name)
    return json.loads(p.read_text(encoding="utf-8-sig"))
def source_bytes(p):
    ensure_path(p)
    if p.stat().st_size>MAX_FILE:raise ValueError("source size limit")
    return p.read_bytes()
def native_tile(b):
    if len(b)<128 or b[:4]!=b"DDS " or struct.unpack_from("<I",b,4)[0]!=124:raise ValueError("native DDS header")
    h,w=struct.unpack_from("<II",b,12)
    pfsize,pfflags,fourcc=struct.unpack_from("<III",b,76)
    if pfsize!=32 or not pfflags&4 or fourcc!=114 or not(1<=w<=2048 and 1<=h<=2048) or len(b)!=128+4*w*h:raise ValueError("native R32F tile format")
    return w,h
def samples_from_snapshot(snapshot,which):
    name,blocks,n,png_hash=MAPS[which];rel="subscription/"+name+".pak"
    pak=ensure_path(snapshot/"originals"/Path(rel))
    if digest(pak)!=EXPECTED[rel]:raise ValueError("original package hash mismatch")
    with open_archive(pak) as z:
        member="[textures]/pct/"+name+"_height_map.pct"
        data=read_member(z,z.getinfo(member))
    m=parse_pct(data)
    if m["status"]!="r16-sample-layout-verified" or (m["width"],m["height"])!=(n,n):raise ValueError("original height texture layout mismatch")
    raw=data[m["data_offset"]:m["data_offset"]+m["top_mip_declared_bytes"]]
    png,proof=png16(n,n,raw)
    if hashlib.sha256(png).hexdigest()!=png_hash or not proof["png_round_trip_exact"]:raise ValueError("E01 height recovery mismatch")
    vals=array("H");vals.frombytes(raw)
    if sys.byteorder!="little":vals.byteswap()
    return raw,vals,m
def write_new(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as f:f.write(data)
    sha=hashlib.sha256(data).hexdigest()
    if digest(path)!=sha:raise ValueError("write readback mismatch")
    return {"bytes":len(data),"sha256":sha}
def root_media():
    docs=known_folder("Personal",Path.home()/"Documents")
    return ensure_path(docs/"My Games"/"SnowRunner"/"Media")
def stage(a):
    name,blocks,n,_=MAPS[a.map]
    cal=read_verified(a.calibration,CAL_SHA)
    best=cal["best_transform"]
    if not cal["compiled_equivalence_verified"] or best["transform"]!="identity" or best["max_abs_error"]!=0:raise ValueError("calibration gate not exact")
    r=read_verified(a.blank,a.blank_hash)
    blank=r["fixture_name"]
    if blank!="level_plamer_e03_blank_"+a.run or not r["fixture_created"] or not r["scene_tree_verified"] or r["mask_warnings"] or r.get("unknown_modal"):
        raise ValueError("native scaffold gate failed")
    if r["creation_dimensions"]!={"u":str(blocks),"v":str(blocks),"max_height":"64"}:raise ValueError("unexpected blank dimensions")
    if not re.fullmatch(r"[0-9]{5,15}",a.run):raise ValueError("run identity")
    root=ensure_path(root_media()/"prebuild")
    target="level_plamer_e03_"+a.map+"_"+a.run
    if (root/target).exists() or (root/(target+".xml")).exists():raise FileExistsError("candidate already exists")
    raw,vals,meta=samples_from_snapshot(a.snapshot,a.map)
    sources={};tiles={};masks={}
    for f in r["created_sources"]:
        rel=f["relative"].replace("\\","/")
        if rel!=blank+".xml" and not rel.startswith(blank+"/"):raise ValueError("unexpected blank file")
        if not all(re.fullmatch(r"[A-Za-z0-9_.-]+",p) and p not in (".","..") for p in PurePosixPath(rel).parts):raise ValueError("unsafe source path")
        p=ensure_path(root/Path(rel))
        if p.stat().st_size!=f["bytes"] or digest(p).lower()!=f["sha256"].lower():raise ValueError("native blank changed")
        if rel in sources:raise ValueError("duplicate file")
        sources[rel]=p
        m=re.fullmatch(re.escape(blank)+r"/data/([0-3])_([0-3])/_height\.dds",rel)
        if m:
            x,y=map(int,m.groups());b=source_bytes(p);w,h=native_tile(b);tiles[x,y]=(rel,w,h,b[:128])
        m=re.fullmatch(re.escape(blank)+r"/data/([0-3])_([0-3])/mtrl_layout\.tga",rel)
        if m:
            info=tga(source_bytes(p))
            if not info["payload_valid"] or info["bits"]!=32:raise ValueError("invalid native mask")
            masks[tuple(map(int,m.groups()))]=[info["width"],info["height"]]
    if len(sources)>=500:raise ValueError("manifest possibly truncated")
    actual={p.relative_to(root).as_posix() for p in (root/blank).rglob("*") if p.is_file()}
    if actual|{blank+".xml"}!=set(sources):raise ValueError("native manifest incomplete")
    keys={(x,y) for x in range(4) for y in range(4)}
    if set(tiles)!=keys or set(masks)!=keys:raise ValueError("incomplete native tiles")
    widths=[tiles[x,0][1] for x in range(4)];heights=[tiles[0,y][2] for y in range(4)]
    if sum(widths)!=n or sum(heights)!=n or any(tiles[x,y][1:3]!=(widths[x],heights[y]) for x,y in keys):raise ValueError("native source grid not equal to original")
    xml=source_bytes(sources[blank+".xml"])
    if re.search(br"<!\s*(DOCTYPE|ENTITY)",xml,re.I):raise ValueError("DTD rejected")
    desc=ET.fromstring(xml)
    if desc.tag!="Terrain" or desc.get("NumBlocksX")!=str(blocks) or desc.get("NumBlocksZ")!=str(blocks) or desc.get("MaxHeight")!="64":raise ValueError("native descriptor mismatch")
    alias=blank+"/_height_source.png"
    if digest(sources[alias])!=digest(sources[tiles[0,0][0]]):raise ValueError("native root-height alias not verified")
    work=a.output.parent/"island-source";work.mkdir(exist_ok=False)
    changed={};records=[];coverage=0
    for x,y in sorted(keys):
        rel,w,h,header=tiles[x,y];ox=sum(widths[:x]);oy=sum(heights[:y])
        expected=[vals[(oy+j)*n+ox+i] for j in range(h) for i in range(w)]
        data=header+b"".join(struct.pack("<f",v/65535) for v in expected)
        if native_tile(data)!=(w,h) or any(round(v[0]*65535)!=e for v,e in zip(struct.iter_unpack("<f",data[128:]),expected)):raise ValueError("height roundtrip mismatch")
        changed[rel]=data;coverage+=len(expected)
        records.append({"tile":[x,y],"dimensions":[w,h],"offset":[ox,oy],"min":min(expected),"max":max(expected)})
    if coverage!=n*n:raise ValueError("sample coverage")
    changed[alias]=changed[tiles[0,0][0]]
    entries=[]
    for rel,p in sorted(sources.items()):
        new=target+rel[len(blank):]
        data=changed[rel] if rel in changed else source_bytes(p)
        entries.append({"relative":new,**write_new(work/Path(new),data),"height_replaced":rel in changed})
    (root/target).mkdir(exist_ok=False)
    # Publish the XML descriptor last so an incomplete candidate is not discoverable.
    for f in sorted(entries,key=lambda f:f["relative"].endswith(target+".xml")):
        rel=f["relative"]
        if write_new(root/Path(rel),(work/Path(rel)).read_bytes())["sha256"]!=f["sha256"]:raise ValueError("candidate readback")
    result={"schema":"plamer.e03a.island-terrain-stage.v1","status":"original-normalized-height-staged","fixture":target,"map":name,
            "blocks":[blocks,blocks],"candidate_world_metres":[blocks*24,blocks*24],"provisional_max_height":64,
            "height_resolution":[n,n],"sample_count":coverage,"original_sample_sha256":hashlib.sha256(raw).hexdigest(),
            "source_min":min(vals),"source_max":max(vals),"native_tile_widths":widths,"native_tile_heights":heights,
            "tile_masks":{f"{x}_{y}":v for (x,y),v in masks.items()},"tiles":records,
            "files":entries,"native_open_verified":False,"original_world_scale_verified":False,"scene_reconstructed":False}
    with a.output.open("x",encoding="utf8") as f:json.dump(result,f,indent=2);f.write("\n")
    print("PLAMER_E03A_STAGE "+json.dumps({k:v for k,v in result.items() if k!="files"},separators=(",",":")))
def verify(a):
    s=read_verified(a.staged,a.staged_hash)
    o=json.loads(source_bytes(a.opened).decode("utf-8-sig"))
    name,blocks,n,_=MAPS[a.map]
    if s["map"]!=name or o["fixture"]!=s["fixture"] or o["status"]!="native-island-terrain-opened" or not o["scene_tree_verified"] or o["warnings"]:
        raise ValueError("native opening gate failed")
    raw,vals,_=samples_from_snapshot(a.snapshot,a.map)
    level=ensure_path(root_media()/"levels"/s["fixture"])
    compiled_record=next(v for v in o["compiled_files"] if v["relative"]=="height_map.dds")
    p=ensure_path(level/"height_map.dds")
    if digest(p).lower()!=compiled_record["sha256"].lower():raise ValueError("compiled file changed since native receipt")
    b=source_bytes(p);info,observed=dds_u16(b)
    if observed is None or (info["width"],info["height"])!=(n,n):raise ValueError("compiled resolution/format mismatch")
    errors=[abs(v-e) for v,e in zip(observed,vals)]
    r={"schema":"plamer.e03a.island-terrain-verification.v1","fixture":s["fixture"],"map":name,
       "native_open_verified":True,"compiled_height":info,"sample_count":n*n,"exact_count":sum(x==0 for x in errors),
       "max_abs_error":max(errors),"compiled_matches_original":not any(errors),
       "original_sample_sha256":hashlib.sha256(raw).hexdigest(),"save_command_sent":o["save_command_sent"],
       "compiled_files_observed":len(o["compiled_files"]),"original_world_scale_verified":False,"scene_reconstructed":False,
       "warning":"Editable normalized topography only. 64m placeholder vertical scale, blank native materials and no recovered objects or zones."}
    with a.output.open("x",encoding="utf8") as f:json.dump(r,f,indent=2);f.write("\n")
    print("PLAMER_E03A_VERIFY "+json.dumps(r,separators=(",",":")))
    if not r["compiled_matches_original"]:raise SystemExit(2)
def self_test():
    head=bytearray(128);head[:4]=b"DDS ";struct.pack_into("<7I",head,4,124,0x1007,2,2,0,0,0);struct.pack_into("<8I",head,76,32,4,114,0,0,0,0,0)
    v=[0,1,32768,65535];b=bytes(head)+b"".join(struct.pack("<f",x/65535) for x in v)
    assert native_tile(b)==(2,2) and [round(x[0]*65535) for x in struct.iter_unpack("<f",b[128:])]==v
    print("PLAMER_E03A_SELF_TEST_PASS")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--mode",choices=("stage","verify","self-test"),required=True)
    p.add_argument("--map",choices=MAPS);p.add_argument("--snapshot",type=Path);p.add_argument("--calibration",type=Path)
    p.add_argument("--blank",type=Path);p.add_argument("--blank-hash");p.add_argument("--run")
    p.add_argument("--staged",type=Path);p.add_argument("--staged-hash");p.add_argument("--opened",type=Path);p.add_argument("--output",type=Path)
    a=p.parse_args()
    if a.mode=="self-test":self_test()
    elif a.mode=="stage" and all((a.map,a.snapshot,a.calibration,a.blank,a.blank_hash,a.run,a.output)):stage(a)
    elif a.mode=="verify" and all((a.map,a.snapshot,a.staged,a.staged_hash,a.opened,a.output)):verify(a)
    else:p.error("required paths or arguments missing")
