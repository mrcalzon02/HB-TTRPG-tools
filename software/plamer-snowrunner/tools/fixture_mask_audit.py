"""E02c: inspect only the prior isolated calibration scaffold and stock mask metadata."""
import argparse
import collections
import hashlib
import json
import os
import re
import struct
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from inventory import known_folder
from preserve import ensure_path, digest
from reference_audit import game_locations
from exact_audit import editor_index

FIXTURE="level_plamer_e02_cal_47614059011"
MAX_TGA=8*1024*1024

def tga(data):
    if len(data)<18:raise ValueError("short TGA header")
    idlen,cmap,typ,first,ncolors,cbits,x,y,w,h,bits,flags=struct.unpack_from("<BBBHHBHHHHBB",data)
    out={"image_type":typ,"width":w,"height":h,"bits":bits,"descriptor":flags,
         "palette_type":cmap,"palette_entries":ncolors,"palette_bits":cbits,
         "file_bytes":len(data),"payload_valid":False}
    if not(1<=w<=4096 and 1<=h<=4096 and bits in (8,16,24,32) and cmap in (0,1) and typ in (1,2,3,9,10,11)):
        out["reason"]="unsupported-header";return out
    if (typ in (1,9)) != bool(cmap):out["reason"]="palette-type-mismatch";return out
    pos=18+idlen+(ncolors*((cbits+7)//8) if cmap else 0)
    stride=(bits+7)//8;pixels=w*h
    if pos>len(data):out["reason"]="header-past-end";return out
    if typ in (1,2,3):
        end=pos+pixels*stride
    else:
        count=0
        while count<pixels:
            if pos>=len(data):out["reason"]="truncated-rle";return out
            packet=data[pos];pos+=1;n=(packet&127)+1
            count+=n;pos+=(1 if packet&128 else n)*stride
            if count>pixels or pos>len(data):out["reason"]="rle-overrun";return out
        end=pos
    if end>len(data):out["reason"]="truncated-pixels";return out
    out["payload_valid"]=True;out["trailing_bytes"]=len(data)-end
    return out

def inspect_prior(receipt):
    if digest(receipt)!="a19fbadfe45e98a1989152c42848626ad0d34f44bcc0291338f420032124e319":raise ValueError("prior receipt mismatch")
    doc=json.loads(receipt.read_text(encoding="utf-8-sig"))
    if doc["fixture_name"]!=FIXTURE:raise ValueError("wrong fixture")
    docs=known_folder("Personal",Path.home()/"Documents")
    root=ensure_path(docs/"My Games"/"SnowRunner"/"Media"/"prebuild")
    expected={x["relative"].replace("\\","/"):x for x in doc["created_sources"]}
    rows=[]
    for rel,row in expected.items():
        if not (rel==FIXTURE+".xml" or rel.startswith(FIXTURE+"/")):raise ValueError("unexpected receipt path")
        if ".." in Path(rel).parts:raise ValueError("unexpected parent traversal")
        p=ensure_path(root/Path(rel))
        if digest(p).lower()!=row["sha256"].lower():raise ValueError("prior fixture file changed")
        if p.name=="mtrl_layout.tga":
            if p.stat().st_size>MAX_TGA:raise ValueError("TGA limit")
            rows.append({"tile":p.parent.name,**tga(p.read_bytes())})
    xml=ensure_path(root/(FIXTURE+".xml"))
    raw=xml.read_bytes()
    if len(raw)>10000 or re.search(br"<!\s*(DOCTYPE|ENTITY)",raw,re.I):raise ValueError("unexpected terrain descriptor")
    node=ET.fromstring(raw)
    png=ensure_path(root/FIXTURE/"_height_source.png")
    with png.open("rb") as f:b=f.read(33)
    # The native editor may use a wrapped or alternate encoding despite
    # its filename. Preserve the exact bytes; report the signature instead
    # of excluding the remainder of this independent mask audit.
    height={"file_bytes":png.stat().st_size,"prefix_hex":b.hex(),"format":"unknown-native-encoding"}
    if b[:8]==b"\x89PNG\r\n\x1a\n" and b[12:16]==b"IHDR" and len(b)>=29:
        w,h,depth,ctype,_,_,_=struct.unpack(">IIBBBBB",b[16:29])
        height.update({"format":"png","width":w,"height":h,"bit_depth":depth,"color_type":ctype})
    return {"fixture":FIXTURE,"verified_source_files":len(expected),"descriptor":{"root":node.tag,"attributes":node.attrib},
            "height_png":height,"layout_masks":rows}

def stock():
    results=[]
    for game,build in game_locations():
        if build!="26218478":raise ValueError("build changed")
        p=ensure_path(game/"preload"/"paks"/"client"/"editor.pak")
        if editor_index(p).get("status")!="zip64-directory-readable":raise ValueError("editor directory unsupported")
        with zipfile.ZipFile(p) as z:
            entries=[x for x in z.infolist() if x.filename.replace("\\","/").endswith("/mtrl_layout.tga") and x.file_size<=MAX_TGA and not x.flag_bits&1]
            # Sample different reference families, not just adjacent tiles.
            selected=[];seen=set()
            for x in entries:
                parent=x.filename.replace("\\","/").split("/data/",1)[0]
                if parent in seen:continue
                seen.add(parent);selected.append(x)
                if len(selected)>=40:break
            samples=[]
            for x in selected:
                try:
                    with z.open(x) as f:b=f.read(MAX_TGA+1)
                    if len(b)!=x.file_size:continue
                    samples.append(tga(b))
                except (ValueError,OSError,RuntimeError,zipfile.BadZipFile,NotImplementedError):continue
            freq=collections.Counter((x["image_type"],x["bits"],x["width"],x["height"],x["payload_valid"]) for x in samples)
            results.append({"build_id":build,"stock_layout_entries":len(entries),"samples_checked":len(samples),
                "formats":[{"image_type":k[0],"bits":k[1],"width":k[2],"height":k[3],"valid_tga_payload":k[4],"count":v} for k,v in sorted(freq.items())]})
    return results

def self_test():
    header=struct.pack("<BBBHHBHHHHBB",0,0,11,0,0,0,0,0,2,2,8,0)
    assert tga(header+b"\x83\x00")["payload_valid"]
    assert not tga(header+b"\x84\x00")["payload_valid"]
    assert not tga(header+b"\x83")["payload_valid"]
    print("PLAMER_E02C_MASK_SELF_TEST_PASS")

def main():
    a=argparse.ArgumentParser();a.add_argument("--self-test",action="store_true");a.add_argument("--prior",type=Path);a.add_argument("--output",type=Path)
    args=a.parse_args()
    if args.self_test:self_test();return
    if not args.prior or not args.output:a.error("prior and output required")
    ensure_path(args.prior);ensure_path(args.output.parent)
    r={"schema":"plamer.e02c.mask-audit.v1","prior_fixture":inspect_prior(args.prior),"stock":stock(),
       "limit":"TGA container validation does not establish editor-specific channel or material semantics."}
    with args.output.open("x",encoding="utf-8") as f:json.dump(r,f,indent=2,ensure_ascii=True);f.write("\n")
    print("PLAMER_E02C_MASK_AUDIT "+json.dumps(r,ensure_ascii=True,separators=(",",":")))

if __name__=="__main__":main()
