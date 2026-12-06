"""E01: recover owner terrain textures and losslessly export verified R16 samples.
Layout offsets/IDs informed by MIT-licensed Pieselka/SRPCT; see checkpoint notes.
No game/source writes; no executable downloads; no inference of source scale.
"""
import argparse
import hashlib
import json
import struct
import tempfile
import zlib
import zipfile
from pathlib import Path
from array import array
import sys
from preserve import ensure_path,digest
from reference_audit import EXPECTED,open_archive

MAX=64*1024**2
MAPS=("lagnerbay","level_central_plamer")
LAYERS=("height_map","water_height_map","snow_map","extrude_map","blend_map__cmp","tint_map__cmp","fog_height")
FORMATS={0x37:"R16_UNORM",0x2A:"R32_FLOAT",0x03:"R8_UNORM",0x35:"R16G16_FLOAT",
         0x0C:"BC1",0x0F:"BC3",0x33:"BC7",0x34:"BC7",0x00:"BGRA8",0x16:"BGRX8"}

def u32(data,offset):return struct.unpack_from("<I",data,offset)[0]
def u64(data,offset):return struct.unpack_from("<Q",data,offset)[0]
def u16(data,offset):return struct.unpack_from("<H",data,offset)[0]

def parse_pct(data):
    """Only support observed TCIP chain candidates; reject rather than guess."""
    if len(data)<80 or data[6:10]!=b"TCIP":return {"status":"unsupported-signature"}
    width,height,depth,faces=[u32(data,o) for o in (16,20,24,28)]
    fmt=u32(data,38);mips=u32(data,48);top=u32(data,62)
    meta={"status":"layout-unverified","width":width,"height":height,"depth":depth,
          "faces":faces,"format_id":fmt,"format":FORMATS.get(fmt,"unknown"),"mips":mips,
          "top_mip_declared_bytes":top,"bytes":len(data)}
    if not (1<=width<=8192 and 1<=height<=8192 and depth in (0,1) and faces in (0,1) and 0<=mips<=15):
        return meta
    offset=u64(data,54)
    if not 0<=offset<=len(data)-10:return meta
    marker=u16(data,offset)
    terminal=u64(data,offset+2) if marker==0x0104 else offset if marker==0xFF else -1
    if not 0<=terminal<=len(data)-12 or u16(data,terminal)!=0xFF:return meta
    start=terminal+6;end=len(data)-6
    if start>=end:return meta
    meta.update({"data_offset":start,"payload_bytes":end-start,"status":"header-chain-readable",
                 "footer_marker":data[end:end+2].hex(),"footer_size_field":u32(data,end+2)})
    if fmt!=0x37:return meta
    expected=width*height*2
    if top!=expected or expected>MAX:return {**meta,"status":"r16-top-size-mismatch"}
    chain=sum(max(1,width>>i)*max(1,height>>i)*2 for i in range(max(1,mips)))
    if end-start!=chain:return {**meta,"status":"r16-mip-size-mismatch","expected_mip_bytes":chain}
    if data[end:end+2]!=b"\x01\x00":return {**meta,"status":"r16-footer-marker-mismatch"}
    return {**meta,"status":"r16-sample-layout-verified"}

def chunk(name,data):
    return struct.pack(">I",len(data))+name+data+struct.pack(">I",zlib.crc32(name+data)&0xffffffff)

def png16(width,height,raw):
    if len(raw)!=width*height*2:raise ValueError("sample count mismatch")
    pixels=array("H");pixels.frombytes(raw)
    if sys.byteorder!="little":pixels.byteswap()
    low,high=min(pixels),max(pixels)
    if sys.byteorder=="little":pixels.byteswap()
    big=pixels.tobytes()
    stride=width*2
    filtered=b"".join(b"\0"+big[i:i+stride] for i in range(0,len(big),stride))
    img=b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",width,height,16,0,0,0,0))+chunk(b"IDAT",zlib.compress(filtered,6))+chunk(b"IEND",b"")
    # Decode our own PNG and independently compare all samples before reporting.
    pos=8;parts=[];ihdr=None
    while pos<len(img):
        size=struct.unpack_from(">I",img,pos)[0];tag=img[pos+4:pos+8];payload=img[pos+8:pos+8+size]
        if zlib.crc32(tag+payload)&0xffffffff!=struct.unpack_from(">I",img,pos+8+size)[0]:raise ValueError("PNG CRC mismatch")
        if tag==b"IHDR":ihdr=struct.unpack(">IIBBBBB",payload)
        if tag==b"IDAT":parts.append(payload)
        pos+=12+size
    if ihdr!=(width,height,16,0,0,0,0):raise ValueError("PNG header mismatch")
    restored=zlib.decompress(b"".join(parts))
    if len(restored)!=height*(stride+1):raise ValueError("PNG row size mismatch")
    if any(restored[i]!=0 for i in range(0,len(restored),stride+1)):raise ValueError("PNG filter mismatch")
    out=array("H");out.frombytes(b"".join(restored[i+1:i+stride+1] for i in range(0,len(restored),stride+1)))
    if sys.byteorder=="little":out.byteswap()
    if sys.byteorder!="little":out.byteswap()
    if out.tobytes()!=raw:raise ValueError("PNG sample round-trip mismatch")
    return img,{"samples":width*height,"min":low,"max":high,"sample_sha256":hashlib.sha256(raw).hexdigest(),"png_round_trip_exact":True}

def read_member(z,entry,limit=MAX):
    if entry.file_size>limit or entry.flag_bits&1:raise ValueError("member size/encryption limit")
    with z.open(entry) as f:data=f.read(limit+1)
    if len(data)!=entry.file_size:raise ValueError("member length mismatch")
    return data

def write_new(p,data):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb") as f:f.write(data)
    if digest(p)!=hashlib.sha256(data).hexdigest():raise ValueError("local extraction hash mismatch")
    return digest(p)

def recover(snapshot,out):
    maps=[]
    for name in MAPS:
        rel="subscription/"+name+".pak";p=ensure_path(snapshot/"originals"/Path(rel))
        if digest(p)!=EXPECTED[rel]:raise ValueError("snapshot source hash mismatch")
        row={"map":name,"layers":[],"height_export":False}
        with open_archive(p) as z:
            names={x.filename.replace("\\","/"):x for x in z.infolist()}
            for layer in LAYERS:
                member="[textures]/pct/"+name+"_"+layer+".pct"
                if member not in names:continue
                data=read_member(z,names[member])
                dest=out/name/"compiled-textures"/Path(member).name
                hashvalue=write_new(dest,data)
                meta=parse_pct(data)
                detail={"layer":layer,"sha256":hashvalue,"metadata":meta}
                header=member+"_header"
                if header in names:
                    h=read_member(z,names[header],4096)
                    detail["sidecar_bytes"]=len(h)
                    detail["sidecar_matches_prefix"]=data.startswith(h)
                    detail["sidecar_sha256"]=write_new(dest.with_name(dest.name+"_header"),h)
                if layer=="height_map" and meta["status"]=="r16-sample-layout-verified":
                    start=meta["data_offset"];end=start+meta["top_mip_declared_bytes"]
                    img,proof=png16(meta["width"],meta["height"],data[start:end])
                    detail["png_sha256"]=write_new(out/name/"candidate-height-16bit.png",img)
                    detail["sample_proof"]=proof
                    row["height_export"]=True
                row["layers"].append(detail)
            row["scene_resources"]={n:names[n].file_size for n in ("[scene]/data.stg","[scene]/data_for_ssl.bin") if n in names}
        maps.append(row)
    return maps

def self_test():
    raw=struct.pack("<6H",0,1,1024,32768,65534,65535)
    data=bytearray(100)
    data[6:10]=b"TCIP"
    for off,value in ((16,3),(20,2),(24,1),(28,1),(38,0x37),(48,1),(62,len(raw))):struct.pack_into("<I",data,off,value)
    struct.pack_into("<Q",data,54,80);struct.pack_into("<H",data,80,0xFF)
    data=bytes(data[:86])+raw+b"\x01\x00"+struct.pack("<I",104)
    meta=parse_pct(data);assert meta["status"]=="r16-sample-layout-verified",meta
    _,proof=png16(3,2,raw);assert proof["png_round_trip_exact"] and proof["max"]==65535
    assert parse_pct(data[:-2])["status"]!="r16-sample-layout-verified"
    print("PLAMER_E01_SELF_TEST_PASS")

def main():
    a=argparse.ArgumentParser();a.add_argument("--self-test",action="store_true")
    a.add_argument("--snapshot",type=Path);a.add_argument("--output",type=Path)
    args=a.parse_args()
    if args.self_test:self_test();return
    if not all((args.snapshot,args.output)):a.error("snapshot and output required")
    ensure_path(args.snapshot);ensure_path(args.output.parent);args.output.mkdir(exist_ok=False)
    maps=recover(args.snapshot,args.output)
    r={"schema":"plamer.e01.terrain-recovery.v1","maps":maps,"status":"sample-exported" if all(x["height_export"] for x in maps) else "texture-layout-requires-investigation",
       "limits":"Compiled samples only; editor import, source dimensions, world height scale/offset, orientation, materials and placement not validated."}
    with (args.output/"receipt.json").open("x",encoding="utf8") as f:json.dump(r,f,indent=2,ensure_ascii=True);f.write("\n")
    print("PLAMER_E01_RECEIPT "+json.dumps(r,ensure_ascii=True,separators=(",",":")))

if __name__=="__main__":main()
