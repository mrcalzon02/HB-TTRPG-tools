"""E02e: determine actual stock reference paths and native height encoding.
Generate independent calibration samples, never alter live editor files."""
import argparse
import collections
import hashlib
import json
import math
import re
import struct
import tempfile
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path,PurePosixPath
from preserve import ensure_path,digest
from reference_audit import game_locations
from exact_audit import editor_index
from fixture_source_repair import texture,read,root_xml,known_pattern
from fixture_mask_audit import tga,MAX_TGA

def scan():
    records=[];dims=collections.Counter();layouts=collections.Counter()
    for game,build in game_locations():
        if build!="26218478":raise ValueError("build changed")
        p=ensure_path(game/"preload"/"paks"/"client"/"editor.pak")
        if editor_index(p).get("status")!="zip64-directory-readable":raise ValueError("stock directory unsupported")
        with zipfile.ZipFile(p) as z:
            entries={x.filename.replace("\\","/"):x for x in z.infolist()}
            paths=[n for n in entries if n.endswith("/mtrl_layout.tga")]
            # Derive reference parent from its native descriptor, not a guessed data/ path.
            roots={}
            for name in entries:
                if not name.endswith("/_height_source.png"):continue
                parent=name.rsplit("/",1)[0];pr=PurePosixPath(parent)
                desc=str(pr.parent/(pr.name+".xml"))
                if desc not in entries:continue
                try:
                    n=root_xml(read(z,entries[desc],256*1024))
                    if n.tag!="Terrain":continue
                    x=int(n.attrib["NumBlocksX"]);y=int(n.attrib["NumBlocksZ"])
                    roots[parent]=(x,y,name)
                except (ValueError,KeyError,ET.ParseError,OSError,RuntimeError,zipfile.BadZipFile,NotImplementedError):continue
            root_paths=set(roots)
            unmatched=0
            for n in paths:
                parent=PurePosixPath(n).parent;match=None
                while str(parent)!=".":
                    if str(parent) in root_paths:match=str(parent);break
                    parent=parent.parent
                if not match:
                    unmatched+=1;continue
                x,y,source=roots[match]
                relative=n[len(match)+1:]
                kind=re.sub(r"[0-9]+_[0-9]+","{tile}",relative)
                layouts[kind]+=1
                try:
                    data=read(z,entries[n],MAX_TGA);m=tga(data)
                    if not m["payload_valid"]:continue
                    dims[(x,y,kind,m["width"],m["height"],m["bits"])]+=1
                    if len(records)<30 or (x,y)==(2,2) and sum(r["blocks"]==[2,2] for r in records)<30:
                        records.append({"reference":PurePosixPath(match).name,"blocks":[x,y],"relative":relative,"tga":m})
                except (ValueError,OSError,RuntimeError,zipfile.BadZipFile,NotImplementedError):continue
            heights=collections.Counter();native_dds=[]
            for parent,(x,y,name) in roots.items():
                if (x,y)!=(2,2):continue
                try:
                    b=read(z,entries[name],8*1024**2);m=texture(b)
                    heights[(m["format"],m.get("width"),m.get("height"),m.get("fourcc_hex"),m.get("bits"),m.get("color_type"))]+=1
                    if m["format"]=="dds" and m.get("fourcc_hex")=="6f000000" and len(b)==128+97*97*2 and len(native_dds)<8:
                        vals=[v[0] for v in struct.iter_unpack("<e",b[128:])]
                        finite=[v for v in vals if math.isfinite(v)]
                        native_dds.append({"reference":PurePosixPath(parent).name,"samples":len(vals),"finite":len(finite),
                            "min":min(finite) if finite else None,"max":max(finite) if finite else None,
                            "descriptor_blocks":[x,y],"format":"D3DFMT_R16F"})
                except (ValueError,RuntimeError,OSError,zipfile.BadZipFile,NotImplementedError):continue
            return {"stock_reference_roots":len(roots),"stock_layout_files":len(paths),"unmatched_layout_files":unmatched,
                "layout_paths":dict(layouts),
                "layout_dimensions":[{"blocks":[k[0],k[1]],"path_pattern":k[2],"width":k[3],"height":k[4],"bits":k[5],"count":v} for k,v in sorted(dims.items())],
                "examples":records,"same_size_height_formats":[{"format":k[0],"width":k[1],"height":k[2],"fourcc":k[3],"bits":k[4],"color_type":k[5],"count":v} for k,v in sorted(heights.items(),key=lambda a:str(a[0]))],
                "stock_half_float_ranges":native_dds}
    raise ValueError("qualified installation not found")

def dds_r16f(width,height,values):
    # Standard DDS header with legacy D3D9 fourCC 111 (R16F).
    # The independently authored normalized calibration samples are not copied stock data.
    if len(values)!=width*height:raise ValueError("wrong sample count")
    if not all(math.isfinite(x) and 0<=x<=1 for x in values):raise ValueError("invalid normalized sample")
    h=bytearray(128);h[:4]=b"DDS "
    struct.pack_into("<7I",h,4,124,0x1007,height,width,0,0,0)
    struct.pack_into("<8I",h,76,32,4,111,0,0,0,0,0)
    struct.pack_into("<I",h,108,0x1000)
    payload=b"".join(struct.pack("<e",v) for v in values)
    return bytes(h)+payload

def pattern_values():
    return [(4096+73*x+151*y+(16000 if 15<=x<30 and 54<=y<72 else 0))/65535 for y in range(97) for x in range(97)]

def self_test():
    x=dds_r16f(2,2,[0,0.25,0.5,1]);m=texture(x)
    assert m["width"]==2 and m["height"]==2 and m["fourcc_hex"]=="6f000000"
    assert list(struct.unpack("<4e",x[128:]))==[0,0.25,0.5,1]
    print("PLAMER_E02E_SELF_TEST_PASS")

def main():
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true");p.add_argument("--output",type=Path)
    a=p.parse_args()
    if a.self_test:self_test();return
    if not a.output:p.error("output required")
    ensure_path(a.output.parent)
    data=scan()
    # Preserve separate PNG and native-format candidates, never assert equivalent
    # elevation interpretation until the native compiler establishes it.
    png,proof=known_pattern();dds=dds_r16f(97,97,pattern_values())
    files=[]
    for name,b in (("asymmetric-source-97.png",png),("asymmetric-native-r16f-97.dds",dds)):
        dest=a.output.parent/name
        with dest.open("xb") as f:f.write(b)
        expected=hashlib.sha256(b).hexdigest()
        if digest(dest)!=expected:raise ValueError("sample readback mismatch")
        files.append({"name":name,"bytes":len(b),"sha256":expected,"texture":texture(b)})
    data.update({"schema":"plamer.e02e.stock-layout-probe.v1","calibration_samples":files,"png_proof":proof,
                "runtime_verified":False,"restriction":"Read-only stock analysis and private independently generated calibration samples."})
    with a.output.open("x",encoding="utf8") as f:json.dump(data,f,indent=2,ensure_ascii=True);f.write("\n")
    print("PLAMER_E02E_RECEIPT "+json.dumps(data,ensure_ascii=True,separators=(",",":")))

if __name__=="__main__":main()
