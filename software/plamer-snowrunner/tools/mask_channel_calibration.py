"""E03e: controlled native snow/mud source-channel experiment.
Only new calibration fixture paths are written; prior candidates and preserved maps remain unchanged.
"""
import argparse, collections, hashlib, json, math, re, statistics, struct, tempfile
from pathlib import Path, PurePosixPath
from preserve import ensure_path, digest
from island_restore import root_media
from layer_scale_audit import verified_json, write_new
from fixture_mask_audit import tga
from compiled_calibration import dds_u16

PRIOR="level_plamer_e02_tile_47624011702"
PRIOR_SHA="84b89c1edf668a21b29b94c3035de93584d8384f93c9719109137c16fff7cc5c"
CAL_SHA="1aa8687134366c824fc86ae101ee26085b603d7478c314b3fa1b42a7e107fd9a"
N=385
VALUES=(0,16,32,64,96,128,192,255)
LAYERS=("_snow.tga","_merge_mud_wetness.tga","_quickmud.tga")
OUTPUTS=("snow_map.dds","extrude_map.dds","fog_height.dds")
# Each tile row probes one source file type. Each tile column probes one stored
# byte channel. Eight wide, constant-value bands leave a control strip above
# and below the intervention. Tile row 3 is unchanged.

def decode_tga(data):
    m=tga(data)
    if not m["payload_valid"] or m["palette_type"] or m["image_type"] not in (2,3,10,11) or m["bits"] not in (8,24,32):
        raise ValueError("unsupported native TGA")
    w,h=m["width"],m["height"];stride=m["bits"]//8
    if m["descriptor"]&0xc0:raise ValueError("interleaved TGA unsupported")
    start=18+data[0];pos=start;count=w*h
    if m["image_type"] in (2,3):
        end=pos+count*stride;pixels=bytearray(data[pos:end]);pos=end
    else:
        pixels=bytearray()
        while len(pixels)<count*stride:
            packet=data[pos];pos+=1;n=(packet&127)+1
            if packet&128:
                pixels.extend(data[pos:pos+stride]*n);pos+=stride
            else:
                pixels.extend(data[pos:pos+n*stride]);pos+=n*stride
    if len(pixels)!=count*stride:raise ValueError("decoded TGA size mismatch")
    # Preserve header/ID/footer on native uncompressed files. Do not rewrite
    # a compressed file with offset-bearing footer without understanding it.
    return m,data[:start],pixels,data[pos:]
def logical_offset(m,x,y):
    w,h=m["width"],m["height"];s=m["bits"]//8
    sx=w-1-x if m["descriptor"]&0x10 else x
    sy=y if m["descriptor"]&0x20 else h-1-y
    return (sy*w+sx)*s
def encode_tga(m,head,pixels,tail):
    if m["image_type"] in (2,3):return head+bytes(pixels)+tail
    if tail:raise ValueError("RLE footer offsets unverified")
    s=m["bits"]//8;out=bytearray(head);n=len(pixels)//s
    for p in range(0,n,128):
        count=min(128,n-p);out.append(count-1);out.extend(pixels[p*s:(p+count)*s])
    return bytes(out)
def channel_summary(m,pixels):
    s=m["bits"]//8;rows=[]
    for k in range(s):
        vals=pixels[k::s];freq=collections.Counter(vals)
        rows.append({"stored_channel":k,"min":min(vals),"max":max(vals),"common":freq.most_common(4)})
    return rows
def pattern(data,channel):
    m,head,pixels,tail=decode_tga(data);w,h=m["width"],m["height"];s=m["bits"]//8
    if channel>=s:return None,m,channel_summary(m,pixels),0
    before=bytes(pixels);old=channel_summary(m,pixels);changes=0
    # Logical top-left pixel coordinates, not raw TGA storage order.
    for y in range(h):
        if not h//4<=y<(h*3)//4:continue
        for x in range(w):
            pos=logical_offset(m,x,y)+channel
            value=VALUES[min(7,x*8//w)]
            changes+=pixels[pos]!=value;pixels[pos]=value
    encoded=encode_tga(m,head,pixels,tail)
    m2,_,check,_=decode_tga(encoded)
    if m2["width"]!=w or m2["height"]!=h or check!=pixels:raise ValueError("TGA roundtrip failed")
    if any(before[k::s]!=check[k::s] for k in range(s) if k!=channel):raise ValueError("unrelated source channel changed")
    return encoded,m,old,changes

def stage(a):
    prior=verified_json(a.prior/"tile-stage.json",PRIOR_SHA)
    cal=verified_json(a.calibration,CAL_SHA)
    if prior["fixture"]!=PRIOR or prior["height_resolution"]!=[N,N] or not cal["compiled_equivalence_verified"] or cal["best_transform"]["max_abs_error"]!=0:
        raise ValueError("prior calibration gate failed")
    if not re.fullmatch(r"[0-9]{5,15}",a.run):raise ValueError("run identity")
    name="level_plamer_e03_mask_"+a.run;root=ensure_path(root_media()/"prebuild")
    if (root/name).exists() or (root/(name+".xml")).exists():raise FileExistsError("fixture exists")
    sources={};metadata=[];changed={}
    for f in prior["files"]:
        rel=f["relative"]
        if not(rel==PRIOR+".xml" or rel.startswith(PRIOR+"/")) or not all(re.fullmatch(r"[A-Za-z0-9_.-]+",p) and p not in (".","..") for p in PurePosixPath(rel).parts):
            raise ValueError("unsafe prior file")
        src=ensure_path(a.prior/"tiled-source"/Path(rel))
        if digest(src).lower()!=f["sha256"].lower() or src.stat().st_size!=f["bytes"] or f["bytes"]>16*1024**2:raise ValueError("private source hash/size mismatch")
        if rel in sources:raise ValueError("duplicate prior file")
        data=src.read_bytes();sources[rel]=data
        m=re.fullmatch(re.escape(PRIOR)+r"/data/([0-3])_([0-3])/([^/]+\.tga)",rel)
        if not m:continue
        x,y=int(m[1]),int(m[2]);kind=m[3]
        if kind not in LAYERS:continue
        info,_,pixels,_=decode_tga(data)
        row={"tile":[x,y],"layer":kind,"width":info["width"],"height":info["height"],"bits":info["bits"],"image_type":info["image_type"],"descriptor":info["descriptor"],"baseline":channel_summary(info,pixels)}
        if y<3 and kind==LAYERS[y]:
            encoded,_,_,count=pattern(data,x)
            row.update({"probe_channel":x,"supported":encoded is not None,"changed_pixels":count})
            if encoded is not None:changed[rel]=encoded
        metadata.append(row)
    if len(sources)!=179 or len(metadata)!=48 or not changed:raise ValueError("incomplete native fixture/source probes")
    # Write exact complete private clone, then publish descriptor last.
    work=a.output.parent/"mask-source";work.mkdir(exist_ok=False)
    manifest=[]
    for rel,data in sorted(sources.items()):
        target=name+rel[len(PRIOR):]
        manifest.append({"relative":target,**write_new(work/Path(target),changed.get(rel,data)),"modified":rel in changed})
    (root/name).mkdir(exist_ok=False)
    for f in sorted(manifest,key=lambda v:v["relative"]==name+".xml"):
        rel=f["relative"]
        if write_new(root/Path(rel),(work/Path(rel)).read_bytes())["sha256"]!=f["sha256"]:raise ValueError("native source readback mismatch")
    r={"schema":"plamer.e03e.mask-stage.v1","status":"isolated-channel-probes-staged","fixture":name,"verified_source_files":len(sources),"changed_source_files":len(changed),
       "band_values":list(VALUES),"control_row":3,"metadata":metadata,"files":manifest,
       "height_unchanged":True,"original_islands_modified":False}
    with a.output.open("x",encoding="utf8") as f:json.dump(r,f,indent=2);f.write("\n")
    summary={**r,"metadata":[m for m in metadata if "probe_channel" in m],"files":[]}
    print("PLAMER_E03E_STAGE "+json.dumps(summary,separators=(",",":")))
def read_dds8(data):
    if len(data)<128 or data[:4]!=b"DDS " or struct.unpack_from("<I",data,4)[0]!=124:raise ValueError("invalid DDS")
    h,w=struct.unpack_from("<II",data,12);flags,pitch,depth,mips=struct.unpack_from("<IIII",data,8)[0],struct.unpack_from("<I",data,20)[0],struct.unpack_from("<I",data,24)[0],struct.unpack_from("<I",data,28)[0]
    pf,pff,fourcc,bits,rm,gm,bm,am=struct.unpack_from("<8I",data,76)
    meta={"width":w,"height":h,"pixel_flags":pff,"fourcc":fourcc,"bits":bits,"mips":mips,"masks":[rm,gm,bm,am],"pitch":pitch}
    if pf!=32 or not(1<=w<=4096 and 1<=h<=4096) or depth not in (0,1) or mips not in (0,1):return meta,None
    off=128
    if pff&4 and fourcc==struct.unpack("<I",b"DX10")[0]:
        if len(data)<148:return meta,None
        fmt,dim,misc,arr,_=struct.unpack_from("<5I",data,128);off=148;meta["dxgi_format"]=fmt
        if fmt!=61 or dim!=3 or arr!=1:return meta,None
    elif pff&4 and fourcc==50:pass
    elif pff&(0x20000|0x40|2) and bits==8 and (rm in (0,255)) and gm==bm==0:pass
    else:return meta,None
    if len(data)!=off+w*h:return meta,None
    raw=data[off:];meta["payload_sha256"]=hashlib.sha256(raw).hexdigest()
    return meta,raw
def orient(x,y,n,o):
    if o&4:x,y=y,x
    if o&1:x=n-1-x
    if o&2:y=n-1-y
    return x,y
def patches(raw,n,orientation):
    out=[]
    for row in range(4):
        for col in range(4):
            bands=[]
            for k in range(8):
                x=int(col*96+(k+.5)*12);samples=[]
                for yy in (36,48,60):
                    for dx in (-2,0,2):
                        for dy in (-2,0,2):
                            sx,sy=orient(x+dx,row*96+yy+dy,n,orientation)
                            samples.append(raw[sy*n+sx])
                bands.append({"input":VALUES[k],"median":statistics.median(samples),"min":min(samples),"max":max(samples),"mode":collections.Counter(samples).most_common(1)[0][0]})
            vals=[r["median"] for r in bands]
            out.append({"tile":[col,row],"layer":LAYERS[row] if row<3 else "control","channel":col if row<3 else None,"bands":bands,"response_span":max(vals)-min(vals)})
    return out
def verify(a):
    s=verified_json(a.staged,a.staged_hash)
    o=json.loads(ensure_path(a.opened).read_text(encoding="utf-8-sig"))
    if o["fixture"]!=s["fixture"] or o["status"]!="native-mask-terrain-opened" or not o["scene_tree_verified"] or not o["scene_outputs_stable"] or o["warnings"] or o["save_modal"]:raise ValueError("native fixture gate failed")
    media=root_media();level=ensure_path(media/"levels"/s["fixture"]);base=ensure_path(media/"levels"/PRIOR)
    native={f["relative"]:f for f in o["compiled_files"]}
    p=ensure_path(level/"height_map.dds");b=ensure_path(base/"height_map.dds")
    meta,vals=dds_u16(p.read_bytes());ref,original=dds_u16(b.read_bytes())
    cal=verified_json(a.calibration,CAL_SHA)
    if vals is None or original is None or (meta["width"],meta["height"])!=(N,N) or vals!=original or meta["sample_sha256"]!=cal["compiled_height"]["sample_sha256"]:raise ValueError("height changed during mask calibration")
    rows=[]
    for name in OUTPUTS:
        p=level/name
        if not p.is_file():
            rows.append({"output":name,"status":"not-emitted"});continue
        ensure_path(p)
        if name not in native or digest(p).lower()!=native[name]["sha256"].lower():raise ValueError("compiled output changed since receipt")
        info,raw=read_dds8(p.read_bytes())
        if raw is None:
            rows.append({"output":name,"status":"unsupported-compiled-encoding","metadata":info});continue
        c=collections.Counter(raw);control=base/name;baseline=None
        if control.is_file():
            ensure_path(control);ci,cr=read_dds8(control.read_bytes())
            if cr is not None and len(cr)==len(raw):baseline={"changed_samples":sum(x!=y for x,y in zip(raw,cr)),"baseline_values":collections.Counter(cr).most_common(12)}
        row={"output":name,"status":"decoded","metadata":info,"values":c.most_common(16),"unique_values":len(c),"baseline_comparison":baseline}
        if (info["width"],info["height"])==(N,N):
            results=[]
            for orientation in range(8):
                pp=patches(raw,N,orientation)
                results.append({"orientation":orientation,"probes":pp})
            row["orientations"]=results
        rows.append(row)
    r={"schema":"plamer.e03e.mask-response.v1","status":"native-channel-experiment-complete","fixture":s["fixture"],"height_exact_samples":N*N,
       "compiled_outputs":rows,"native_open_verified":True,"original_islands_modified":False,
       "interpretation":"Response measurements only. Snow emission can depend on snow material and level state; categorical or mixed-channel outputs require an independent inverse validation."}
    with a.output.open("x",encoding="utf8") as f:json.dump(r,f,indent=2);f.write("\n")
    compact=[]
    for row in rows:
        rr={k:v for k,v in row.items() if k!="orientations"}
        if "orientations" in row:
            rr["identity_probes"]=[{**p,"bands":[b["median"] for b in p["bands"]]} for p in row["orientations"][0]["probes"]]
            rr["orientation_spans"]=[{"orientation":o["orientation"],"spans":[p["response_span"] for p in o["probes"]]} for o in row["orientations"]]
        compact.append(rr)
    print("PLAMER_E03E_VERIFY "+json.dumps({**r,"compiled_outputs":compact},separators=(",",":")))
def self_test():
    head=struct.pack("<BBBHHBHHHHBB",0,0,2,0,0,0,0,0,32,8,32,0x28)
    payload=bytes([10,20,30,255])*256
    result,m,old,count=pattern(head+payload,1);assert count>0
    mm,_,px,_=decode_tga(result);assert px[0::4]==bytearray(payload[0::4]) and px[2::4]==bytearray(payload[2::4])
    assert px[logical_offset(mm,0,4)+1]==0 and px[logical_offset(mm,31,4)+1]==255
    d=bytearray(128);d[:4]=b"DDS ";struct.pack_into("<I",d,4,124);struct.pack_into("<II",d,12,2,2);struct.pack_into("<8I",d,76,32,0x20000,0,8,255,0,0,0)
    assert read_dds8(bytes(d)+bytes([1,2,3,4]))[1]==bytes([1,2,3,4])
    print("PLAMER_E03E_SELF_TEST_PASS")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--mode",choices=("stage","verify","self-test"),required=True)
    for n in ("prior","calibration","output","staged","opened"):p.add_argument("--"+n,type=Path)
    p.add_argument("--run");p.add_argument("--staged-hash");a=p.parse_args()
    if a.mode=="self-test":self_test()
    elif a.mode=="stage" and all((a.prior,a.calibration,a.output,a.run)):stage(a)
    elif a.mode=="verify" and all((a.staged,a.staged_hash,a.opened,a.calibration,a.output)):verify(a)
    else:p.error("required arguments missing")
