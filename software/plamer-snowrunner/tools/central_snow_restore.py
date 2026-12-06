"""E03i: restore the original Central Plamer snow-red grid and empirically compensate height.
New, separately named sources only; never modify originals or earlier recovery candidates.
"""
import argparse, collections, hashlib, json, math, re, struct
from array import array
from pathlib import Path, PurePosixPath
import xml.etree.ElementTree as ET
from preserve import ensure_path,digest
from island_restore import root_media,samples_from_snapshot,native_tile
from layer_scale_audit import verified_json,write_new,layer_payload
from reference_audit import EXPECTED,open_archive
from terrain_recovery import read_member
from compiled_calibration import dds_u16
from mask_channel_calibration import decode_tga,encode_tga,logical_offset,read_dds8
N=2497
TILE=624
BASE="level_plamer_e03_central_47627656786"
BASE_STAGE="029421d0e02d3e8af0f6f5e9d355de64f8dd4a4c21e68955c9e34940cc4638ab"
BASE_VERIFY="f97c87b0616a81ea6353a4015e06813e23793274c9fb7a42f969c302c9ccd377"
AUDIT_SHA="b638551f890d67e3d311e8d7b36462cb19df81c96d352c24584e3c9c3065a6ea"
INVERSE_SHA="a532d1a880e630974f9dbbe084bae91a2860d3472b88c1a5da3777b459a507b7"
HEIGHT_SHA="ca25142da4e823eec4c33967a29e8a2404cb846547a440ca75fb7a30e8b662f8"
SNOW_SHA="7438b88f6a1ea1ba4d85dce19a6f89d2dc649ef9d20640ebdacb1602387632fc"
EXTRUDE_SHA="1c81815baa6e54ca7d421135a50b51469a88c93c592f0480f099f2559e7389af"
KEYS={(x,y) for x in range(4) for y in range(4)}
HEADROOM=4104

def measurement_base(values):
    # Avoid both clipping limits when measuring a positive ~4m contribution at 64m.
    # The original target remains untouched and is used for final comparison.
    return array('H',(min(65535-HEADROOM,max(HEADROOM,v)) for v in values))
def inverse_base(target,base,observed):
    if not len(target)==len(base)==len(observed):raise ValueError('grid mismatch')
    return array('i',(t-(o-b) for t,b,o in zip(target,base,observed)))
def sha(b):return hashlib.sha256(b).hexdigest()
def tile_indices(x,y,w,h):
    if (w,h)!=(TILE+(x==3),TILE+(y==3)):raise ValueError("native tile dimensions differ from original grid")
    return [(y*TILE+j)*N+x*TILE+i for j in range(h) for i in range(w)]
def read_original(a):
    raw,heights,_=samples_from_snapshot(a.snapshot,"central")
    if sha(raw)!=HEIGHT_SHA or len(heights)!=N*N:raise ValueError("original height mismatch")
    audit=verified_json(a.audit/"layer-scale-audit.json",AUDIT_SHA)
    m=next(x for x in audit["maps"] if x["map"]=="level_central_plamer")
    rel="subscription/level_central_plamer.pak";pak=ensure_path(a.snapshot/"originals"/Path(rel))
    if digest(pak)!=EXPECTED[rel]:raise ValueError("original PAK drift")
    layers={}
    with open_archive(pak) as z:
        for kind,want in (("snow_map",SNOW_SHA),("extrude_map",EXTRUDE_SHA)):
            row=next(x for x in m["layers"] if x["layer"]==kind)
            if row["raw"]["sha256"]!=want or not row["payload_roundtrip_exact"]:raise ValueError("original layer receipt mismatch")
            p=ensure_path(a.audit/"terrain-layers"/"level_central_plamer"/(kind+".raw"))
            b=p.read_bytes()
            member="[textures]/pct/level_central_plamer_"+kind+".pct"
            meta,payload=layer_payload(read_member(z,z.getinfo(member)),kind)
            if (meta["width"],meta["height"])!=(N,N) or len(b)!=N*N or sha(b)!=want or b!=payload:raise ValueError("original layer source mismatch")
            layers[kind]=b
    return heights,layers
def read_manifest(receipt,folder):
    fixture=receipt["fixture"];files={}
    for f in receipt["files"]:
        rel=f["relative"]
        if not(rel==fixture+".xml" or rel.startswith(fixture+"/")) or not all(re.fullmatch(r"[A-Za-z0-9_.-]+",p) and p not in (".","..") for p in PurePosixPath(rel).parts):
            raise ValueError("unsafe manifest path")
        p=ensure_path(folder/Path(rel))
        if p.stat().st_size!=f["bytes"] or p.stat().st_size>16*1024**2 or digest(p).lower()!=f["sha256"].lower() or rel in files:raise ValueError("source manifest drift")
        files[rel]=p.read_bytes()
    if len(files)!=179:raise ValueError("unexpected source coverage")
    actual={p.relative_to(folder).as_posix() for p in (folder/fixture).rglob("*") if p.is_file()}|{fixture+".xml"}
    if actual!=set(files):raise ValueError("manifest not exhaustive")
    xml=files[fixture+".xml"]
    if re.search(br"<!\s*(DOCTYPE|ENTITY)",xml.replace(b"\0",b""),re.I):raise ValueError("unsafe terrain descriptor")
    root=ET.fromstring(xml)
    if root.tag!="Terrain" or root.get("MaxHeight")!="64" or root.get("NumBlocksX")!="52" or root.get("NumBlocksZ")!="52":raise ValueError("scale/terrain descriptor mismatch")
    return fixture,files
def modify_snow(data,red):
    m,head,pixels,tail=decode_tga(data);w,h=m["width"],m["height"]
    if m["bits"]!=32 or len(red)!=w*h:raise ValueError("snow source format")
    old=bytes(pixels)
    for y in range(h):
        for x in range(w):pixels[logical_offset(m,x,y)+2]=red[y*w+x]
    result=encode_tga(m,head,pixels,tail)
    mm,_,back,_=decode_tga(result)
    if (mm["width"],mm["height"])!=(w,h) or back!=pixels or any(back[k::4]!=old[k::4] for k in (0,1,3)):raise ValueError("snow TGA roundtrip or other-channel change")
    return result,sum(a!=b for a,b in zip(old[2::4],back[2::4]))
def height_values(data):
    w,h=native_tile(data)
    v=[f[0] for f in struct.iter_unpack("<f",data[128:])]
    if not all(math.isfinite(x) and 0<=x<=1 for x in v):raise ValueError("native base height out of range")
    return w,h,[round(x*65535) for x in v]
def verify_source_grids(fixture,files,heights,snow=None):
    hkeys=set();skeys=set()
    for rel,data in files.items():
        m=re.fullmatch(re.escape(fixture)+r"/data/([0-3])_([0-3])/(_height\.dds|_snow\.tga)",rel)
        if not m:continue
        x,y=int(m[1]),int(m[2])
        if m[3]=="_height.dds":
            w,h,vals=height_values(data);inds=tile_indices(x,y,w,h)
            if any(vals[k]!=heights[i] for k,i in enumerate(inds)):raise ValueError("editable base grid differs")
            hkeys.add((x,y))
        else:
            meta,_,px,_=decode_tga(data);w,h=meta["width"],meta["height"];inds=tile_indices(x,y,w,h)
            if meta["bits"]!=32:raise ValueError("unexpected snow pixel format")
            if snow is not None and any(px[logical_offset(meta,k%w,k//w)+2]!=snow[i] for k,i in enumerate(inds)):raise ValueError("editable snow red grid differs")
            skeys.add((x,y))
    if hkeys!=KEYS or skeys!=KEYS or files[fixture+"/_height_source.png"]!=files[fixture+"/data/0_0/_height.dds"]:raise ValueError("incomplete source grids or root alias")
def write_report(out,row,marker):
    ensure_path(out.parent)
    with out.open("x",encoding="utf8") as f:json.dump(row,f,indent=2);f.write("\n")
    print(marker+" "+json.dumps({k:v for k,v in row.items() if k!="files"},separators=(",",":")))
def stage_clone(a,phase,fixture,files,changes,extra):
    if not re.fullmatch(r"[0-9]{5,15}",a.run):raise ValueError("invalid run id")
    name="level_plamer_e03_snow_central_"+phase+"_"+a.run
    root=ensure_path(root_media()/"prebuild")
    if (root/name).exists() or (root/(name+".xml")).exists():raise FileExistsError("new fixture already exists")
    folder=a.output.parent/"snow-source";folder.mkdir(exist_ok=False)
    entries=[]
    for rel,data in sorted(files.items()):
        new=name+rel[len(fixture):]
        entries.append({"relative":new,**write_new(folder/Path(new),changes.get(rel,data)),"modified":rel in changes})
    (root/name).mkdir(exist_ok=False)
    for f in sorted(entries,key=lambda v:v["relative"]==name+".xml"):
        rel=f["relative"]
        if write_new(root/Path(rel),(folder/Path(rel)).read_bytes())["sha256"]!=f["sha256"]:raise ValueError("native candidate readback mismatch")
    report={"schema":"plamer.e03h.snow-stage.v1","phase":phase,"fixture":name,"prior_fixture":fixture,
        "source_files":len(entries),"modified_files":len(changes),"files":entries,"original_islands_modified":False,"provisional_max_height_m":64,**extra}
    write_report(a.output,report,"PLAMER_E03I_STAGE")
def initial(a):
    inv=verified_json(a.inverse,INVERSE_SHA)
    if not inv["inverse_qualified"] or inv["height"]["max_absolute_error"]!=0:raise ValueError("inverse calibration not qualified")
    prior=verified_json(a.base/"island-stage.json",BASE_STAGE)
    v=verified_json(a.base/"island-verification.json",BASE_VERIFY)
    if prior["fixture"]!=BASE or v["fixture"]!=BASE or prior["provisional_max_height"]!=64 or prior["sample_count"]!=N*N or not v["compiled_matches_original"] or v["compiled_height"]["sample_sha256"]!=HEIGHT_SHA or v["max_abs_error"]!=0:raise ValueError("central baseline mismatch")
    heights,layers=read_original(a);snow=layers["snow_map"]
    fixture,files=read_manifest(prior,a.base/"island-source")
    verify_source_grids(fixture,files,heights)
    probe=measurement_base(heights)
    changes={};count=0;tiles=[]
    for rel,data in files.items():
        m=re.fullmatch(re.escape(fixture)+r"/data/([0-3])_([0-3])/_height\.dds",rel)
        if not m:continue
        x,y=int(m[1]),int(m[2]);w,h,old=height_values(data);inds=tile_indices(x,y,w,h)
        vals=[probe[i] for i in inds]
        if old!=vals:
            b=data[:128]+b"".join(struct.pack("<f",v/65535) for v in vals)
            if height_values(b)!=(w,h,vals):raise ValueError("measurement headroom tile roundtrip")
            changes[rel]=b
    first=fixture+"/data/0_0/_height.dds"
    if first in changes:changes[fixture+"/_height_source.png"]=changes[first]
    headroom_files=len(changes)
    for rel,data in files.items():
        m=re.fullmatch(re.escape(fixture)+r"/data/([0-3])_([0-3])/_snow\.tga",rel)
        if not m:continue
        x,y=int(m[1]),int(m[2]);meta,_,_,_=decode_tga(data);w,h=meta["width"],meta["height"]
        inds=tile_indices(x,y,w,h);b,n=modify_snow(data,bytes(snow[i] for i in inds))
        if b!=data:changes[rel]=b
        count+=n;tiles.append([x,y])
    if len(tiles)!=16:raise ValueError("snow tile coverage")
    verify_source_grids(fixture,{**files,**changes},probe,snow)
    stage_clone(a,"measure",fixture,files,changes,{"status":"original-snow-red-staged-with-measurement-headroom","source_snow_samples":N*N,
        "nonzero_original_snow":sum(v!=0 for v in snow),"changed_red_samples":count,"original_snow_sha256":SNOW_SHA,
        "target_height_sha256":HEIGHT_SHA,"headroom_u16":HEADROOM,"headroom_modified_samples":sum(a!=b for a,b in zip(probe,heights)),
        "headroom_modified_height_files":headroom_files})
def diff(a,b):
    if len(a)!=len(b):raise ValueError("grid mismatch")
    c=collections.Counter(y-x for x,y in zip(a,b));n=len(a)
    return {"samples":n,"exact_samples":c[0],"changed_samples":n-c[0],"min_signed":min(c),"max_signed":max(c),
      "max_abs_error":max(abs(x) for x in c),"mean_abs_error":sum(abs(x)*v for x,v in c.items())/n,"common_delta":c.most_common(12)}
def read_native(stage,opened):
    if stage["fixture"]!=opened["fixture"] or opened["status"]!="native-snow-terrain-opened" or not opened["scene_tree_verified"] or not opened["scene_outputs_stable"] or opened["warnings"] or opened["save_modal"] or not opened["save_command_sent"]:
        raise ValueError("native scene not qualified")
    p=ensure_path(root_media()/"levels"/stage["fixture"]);manifest={f["relative"]:f for f in opened["compiled_files"]}
    def read(name):
        f=ensure_path(p/name)
        if name not in manifest or f.stat().st_size!=manifest[name]["bytes"] or f.stat().st_size>16*1024**2 or digest(f).lower()!=manifest[name]["sha256"].lower():raise ValueError("compiled receipt drift: "+name)
        return f.read_bytes()
    hm,h=dds_u16(read("height_map.dds"));sm,s=read_dds8(read("snow_map.dds"));em,e=read_dds8(read("extrude_map.dds"))
    if any(v is None for v in (h,s,e)) or any((m["width"],m["height"])!=(N,N) for m in (hm,sm,em)):raise ValueError("compiled layer dimensions/encoding")
    return h,s,e,{"height":hm["sample_sha256"],"snow":sm["payload_sha256"],"extrude":em["payload_sha256"]}
def native_receipts(a):
    s=verified_json(a.staged,a.stage_hash);o=verified_json(a.opened,a.open_hash)
    return s,o
def measure(a):
    stage,opened=native_receipts(a);target,layers=read_original(a)
    h,s,e,hashes=read_native(stage,opened)
    d=diff(target,h)
    probe=measurement_base(target)
    corrected=inverse_base(target,probe,h) if stage["phase"]=="measure" else None
    clipping=sum(not 0<=x<=65535 for x in corrected) if corrected is not None else 0
    saturated=sum(v in (0,65535) for v in h) if stage["phase"]=="measure" else None
    displacement=diff(probe,h) if stage["phase"]=="measure" else None
    r={"schema":"plamer.e03h.snow-measure.v1","fixture":stage["fixture"],"phase":stage["phase"],"status":"native-original-layer-response-measured",
      "height":d,"snow":diff(layers["snow_map"],s),"extrude":diff(layers["extrude_map"],e),"payload_hashes":hashes,
      "native_open_verified":True,"scene_outputs_stable":True,"correction_clipping_samples":clipping,
      "compensation_min":min(corrected) if corrected is not None else None,"compensation_max":max(corrected) if corrected is not None else None,
      "measurement_saturated_samples":saturated,"measured_snow_displacement":displacement,"native_max_height_provisional_m":64,
      "snow_exact":hashes["snow"]==SNOW_SHA,"height_exact":hashes["height"]==HEIGHT_SHA,"extrude_exact":hashes["extrude"]==EXTRUDE_SHA}
    if stage["phase"]=="correct":
        r["measured_mask_preserved"]=hashes["snow"]==stage["measured_snow_sha256"]
        r["measured_extrude_preserved"]=hashes["extrude"]==stage["measured_extrude_sha256"]
        r["joint_original_height_snow_exact"]=r["height_exact"] and r["snow_exact"]
        r["status"]="joint-original-height-snow-exact" if r["joint_original_height_snow_exact"] else "original-height-snow-inexact"
    write_report(a.output,r,"PLAMER_E03I_MEASURE")
def correct(a):
    s,o=native_receipts(a);q=verified_json(a.measurement,a.measure_hash)
    if s["phase"]!="measure" or q["phase"]!="measure" or q["fixture"]!=s["fixture"] or q["correction_clipping_samples"] or q["measurement_saturated_samples"]:raise ValueError("measurement not eligible for correction: out-of-range or saturated samples")
    target,layers=read_original(a);h,ms,me,hashes=read_native(s,o)
    if hashes!=q["payload_hashes"]:raise ValueError("measured payload drift")
    probe=measurement_base(target)
    correction=inverse_base(target,probe,h)
    if any(not 0<=x<=65535 for x in correction):raise ValueError("inverse would clip")
    fixture,files=read_manifest(s,a.staged.parent/"snow-source")
    verify_source_grids(fixture,files,probe,layers["snow_map"])
    changes={}
    for rel,data in files.items():
        m=re.fullmatch(re.escape(fixture)+r"/data/([0-3])_([0-3])/_height\.dds",rel)
        if not m:continue
        x,y=int(m[1]),int(m[2]);w,hh,old=height_values(data);inds=tile_indices(x,y,w,hh)
        new=[correction[i] for i in inds]
        if new!=old:
            b=data[:128]+b"".join(struct.pack("<f",v/65535) for v in new)
            if height_values(b)!=(w,hh,new):raise ValueError("inverse base sample roundtrip")
            changes[rel]=b
    first=fixture+"/data/0_0/_height.dds"
    if first in changes:changes[fixture+"/_height_source.png"]=changes[first]
    verify_source_grids(fixture,{**files,**changes},correction,layers["snow_map"])
    stage_clone(a,"correct",fixture,files,changes,{"status":"measured-snow-compensated-base-staged",
        "compensated_samples":q["measured_snow_displacement"]["changed_samples"],"measured_snow_sha256":hashes["snow"],"measured_extrude_sha256":hashes["extrude"],
        "original_snow_sha256":SNOW_SHA,"target_height_sha256":HEIGHT_SHA})
def self_test():
    m=struct.pack("<BBBHHBHHHHBB",0,0,2,0,0,0,0,0,2,2,32,0x28)
    b=m+bytes([1,2,0,255])*4
    out,n=modify_snow(b,bytes([0,16,128,255]));assert n==3 and out[18:]==bytes([1,2,0,255,1,2,16,255,1,2,128,255,1,2,255,255])
    assert diff([1,2,3],[1,3,2])["max_abs_error"]==1
    assert len(tile_indices(3,3,625,625))==625*625 and tile_indices(3,3,625,625)[-1]==N*N-1
    assert list(measurement_base([0,5000,65535]))==[4104,5000,61431]
    assert list(inverse_base([0,5000,65535],[4104,5000,61431],[4104,5002,61531]))==[0,4998,65435]
    print("PLAMER_E03I_SELF_TEST_PASS")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--mode",choices=("self-test","initial","measure","correct"),required=True)
    for name in ("base","audit","snapshot","inverse","output","staged","opened","measurement"):p.add_argument("--"+name,type=Path)
    for name in ("run","stage-hash","open-hash","measure-hash"):p.add_argument("--"+name)
    a=p.parse_args()
    if a.mode=="self-test":self_test()
    elif a.mode=="initial" and all((a.base,a.audit,a.snapshot,a.inverse,a.output,a.run)):initial(a)
    elif a.mode=="measure" and all((a.staged,a.stage_hash,a.opened,a.open_hash,a.audit,a.snapshot,a.output)):measure(a)
    elif a.mode=="correct" and all((a.staged,a.stage_hash,a.opened,a.open_hash,a.measurement,a.measure_hash,a.audit,a.snapshot,a.output,a.run)):correct(a)
    else:p.error("required paths or arguments missing")
