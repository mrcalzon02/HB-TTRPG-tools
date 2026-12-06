"""E02h: stage authored height samples using the verified native 4x4 tiled source."""
import argparse,hashlib,json,math,re,struct,tempfile
from pathlib import Path,PurePosixPath
from inventory import known_folder
from preserve import ensure_path,digest
from fixture_mask_audit import tga
from fixture_source_repair import texture
FIXTURE="level_plamer_e02_cal_47623478713"
RECEIPT="5c994e16ef061397060f473cba7db66e68066de62b845c5cd1d244075bb45e19"
def height_tile(data):
    m=texture(data);w,h=m.get("width"),m.get("height")
    if m.get("format")!="dds" or m.get("fourcc_hex")!="72000000" or not (1<=w<=512 and 1<=h<=512) or len(data)!=128+4*w*h:
        raise ValueError("unexpected native R32F tile")
    v=[a[0] for a in struct.iter_unpack("<f",data[128:])]
    if not all(math.isfinite(x) for x in v):raise ValueError("nonfinite native source")
    return w,h,v
def expected(x,y):
    return 4096+71*x+43*y+(8192 if 52<=x<81 and 225<=y<254 else 0)
def write_new(p,data):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb") as f:f.write(data)
    h=hashlib.sha256(data).hexdigest()
    if digest(p)!=h:raise ValueError("write readback mismatch")
    return {"bytes":len(data),"sha256":h}
def stage(receipt,out,run):
    if digest(receipt)!=RECEIPT:raise ValueError("prior native creation receipt mismatch")
    r=json.loads(receipt.read_text(encoding="utf-8-sig"))
    if r["fixture_name"]!=FIXTURE or not r["fixture_created"] or r["mask_warnings"]:raise ValueError("prior native fixture not qualified")
    if not {"(Terrain)","(Geometry)","Zones","PbrMaterials"}.issubset({v["Name"] for v in r["scene_tree"]}):raise ValueError("native scene tree incomplete")
    if not re.fullmatch(r"[0-9]{5,15}",run):raise ValueError("invalid run id")
    doc=known_folder("Personal",Path.home()/"Documents")
    root=ensure_path(doc/"My Games"/"SnowRunner"/"Media"/"prebuild")
    files={};tiles={};masks={}
    for f in r["created_sources"]:
        rel=f["relative"].replace("\\","/")
        if rel!=FIXTURE+".xml" and not rel.startswith(FIXTURE+"/"):raise ValueError("unexpected source file")
        if not all(re.fullmatch(r"[A-Za-z0-9_.-]+",p) and p not in (".","..") for p in PurePosixPath(rel).parts):raise ValueError("unsafe source path")
        p=ensure_path(root/Path(rel))
        if digest(p).lower()!=f["sha256"].lower() or p.stat().st_size!=f["bytes"]:raise ValueError("native source changed since receipt")
        if p.stat().st_size>32*1024**2:raise ValueError("source file too large")
        b=p.read_bytes();files[rel]=b
        m=re.fullmatch(re.escape(FIXTURE)+r"/data/([0-3])_([0-3])/_height\.dds",rel)
        if m:
            x,y=map(int,m.groups());w,h,v=height_tile(b);tiles[x,y]=(rel,w,h,v,b[:128])
        m=re.fullmatch(re.escape(FIXTURE)+r"/data/([0-3])_([0-3])/mtrl_layout\.tga",rel)
        if m:
            a=tga(b)
            if not a["payload_valid"] or (a["width"],a["height"],a["bits"])!=(2,2,32):raise ValueError("larger fixture mask invalid")
            masks[tuple(map(int,m.groups()))]=a
    keys={(x,y) for x in range(4) for y in range(4)}
    if set(tiles)!=keys or set(masks)!=keys:raise ValueError("native 4x4 tile coverage incomplete")
    widths=[tiles[x,0][1] for x in range(4)];heights=[tiles[0,y][2] for y in range(4)]
    transposed=False
    if any(tiles[x,y][1:3]!=(widths[x],heights[y]) for x,y in keys) or sum(widths)!=385 or sum(heights)!=385:
        # Determine axis order only from header sizes. Never guess a transform.
        widths=[tiles[0,x][1] for x in range(4)];heights=[tiles[y,0][2] for y in range(4)]
        if any(tiles[x,y][1:3]!=(widths[y],heights[x]) for x,y in keys) or sum(widths)!=385 or sum(heights)!=385:raise ValueError("tile dimensions do not form native grid")
        transposed=True
    root_height=FIXTURE+"/_height_source.png"
    if files[root_height]!=files[tiles[0,0][0]]:raise ValueError("native root-height alias differs from first tile")
    work=out.parent/"tiled-source";work.mkdir(exist_ok=False)
    name="level_plamer_e02_tile_"+run
    if (root/name).exists() or (root/(name+".xml")).exists():raise FileExistsError("fixture already present")
    count=0;changed={};records=[]
    for x,y in sorted(keys):
        rel,w,h,old,head=tiles[x,y]
        ix,iy=(y,x) if transposed else (x,y);ox=sum(widths[:ix]);oy=sum(heights[:iy])
        authored=[expected(ox+i,oy+j) for j in range(h) for i in range(w)]
        data=head+b"".join(struct.pack("<f",a/65535) for a in authored)
        a,b,actual=height_tile(data)
        if (a,b)!=(w,h) or [round(v*65535) for v in actual]!=authored:raise ValueError("height samples failed exact uint16 round-trip")
        changed[rel]=data;count+=len(authored)
        records.append({"tile":[x,y],"width":w,"height":h,"offset":[ox,oy],"original_min":min(old),"original_max":max(old),"authored_min":min(authored),"authored_max":max(authored)})
    changed[root_height]=changed[tiles[0,0][0]]
    if count!=385**2:raise ValueError("wrong grid coverage")
    entries=[]
    for rel,data in sorted(files.items()):
        target=name+rel[len(FIXTURE):];payload=changed.get(rel,data)
        entries.append({"relative":target,**write_new(work/Path(target),payload),"height_changed":rel in changed})
    (root/name).mkdir(exist_ok=False)
    for f in entries:
        dest=root/Path(f["relative"])
        if write_new(dest,(work/Path(f["relative"])).read_bytes())["sha256"]!=f["sha256"]:raise ValueError("fixture install readback mismatch")
    result={"schema":"plamer.e02h.tiled-calibration.v1","status":"tiled-source-staged","fixture":name,"prior_fixture":FIXTURE,
      "source_files":len(entries),"verified_original_files":len(files),"tile_grid":[4,4],"height_widths":widths,"height_heights":heights,
      "height_resolution":[385,385],"height_samples":count,"normalized_uint16_roundtrip_exact":True,"filename_axes_transposed":transposed,
      "root_height_alias_tile":[0,0],"material_masks_verified":len(masks),"tiles":records,"files":entries,
      "native_open_verified":False,"axis_orientation_verified":False}
    with out.open("x",encoding="utf8") as f:json.dump(result,f,indent=2);f.write("\n")
    print("PLAMER_E02H_STAGE "+json.dumps({k:v for k,v in result.items() if k!="files"},separators=(",",":")))
def self_test():
    h=bytearray(128);h[:4]=b"DDS ";struct.pack_into("<7I",h,4,124,0x1007,2,2,0,0,0);struct.pack_into("<8I",h,76,32,4,114,0,0,0,0,0)
    w,y,v=height_tile(bytes(h)+struct.pack("<4f",0,0.25,0.5,1))
    assert (w,y)==(2,2) and v==[0,0.25,0.5,1]
    assert expected(384,384)<65536
    print("PLAMER_E02H_SELF_TEST_PASS")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true");p.add_argument("--receipt",type=Path);p.add_argument("--output",type=Path);p.add_argument("--run")
    a=p.parse_args()
    if a.self_test:self_test()
    elif a.receipt and a.output and a.run:stage(a.receipt,a.output,a.run)
    else:p.error("receipt, output and run required")
