"""E02d: compare same-size native terrain layers; stage a verified, private fixture candidate."""
import argparse
import collections
import hashlib
import json
import re
import struct
import tempfile
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path, PurePosixPath
from inventory import known_folder
from preserve import ensure_path,digest
from reference_audit import game_locations
from exact_audit import editor_index
from fixture_mask_audit import FIXTURE,tga,inspect_prior,MAX_TGA
from terrain_recovery import png16

TILE=re.compile(r"^data/[0-9]+_[0-9]+/[A-Za-z0-9_]+\.tga$")
SAFE_NAME=re.compile(r"^[A-Za-z0-9_. -]+$")
LAYERS={"mtrl_layout.tga","_snow.tga","_merge_mud_wetness.tga","_quickmud.tga",
        "_water.tga","_water_flow.tga","_water_mud.tga"}
PNG=b"\x89PNG\r\n\x1a\n"

def texture(data):
    if data.startswith(PNG) and len(data)>=33 and data[12:16]==b"IHDR":
        w,h,depth,ctype,_,_,_=struct.unpack_from(">IIBBBBB",data,16)
        return {"format":"png","width":w,"height":h,"bits":depth,"color_type":ctype}
    if data.startswith(b"DDS ") and len(data)>=128 and struct.unpack_from("<I",data,4)[0]==124:
        h,w,pitch,depth,mips=struct.unpack_from("<5I",data,12)
        pfsize,pfflags,fourcc,rgbbits,rm,gm,bm,am=struct.unpack_from("<8I",data,76)
        return {"format":"dds","width":w,"height":h,"pitch_or_linear_size":pitch,
                "mips":mips,"pixel_format_size":pfsize,"pixel_flags":pfflags,
                "fourcc_hex":struct.pack("<I",fourcc).hex(),"rgb_bits":rgbbits,
                "channel_masks":[rm,gm,bm,am],"file_bytes":len(data)}
    return {"format":"unknown","prefix_hex":data[:32].hex()}

def read(z,info,limit):
    if info.file_size>limit or info.flag_bits&1:raise ValueError("entry limit")
    with z.open(info) as f:b=f.read(limit+1)
    if len(b)!=info.file_size:raise ValueError("entry size mismatch")
    return b

def root_xml(data):
    if re.search(br"<!\s*(DOCTYPE|ENTITY)",data.replace(b"\0",b""),re.I):raise ValueError("DTD rejected")
    return ET.fromstring(data)

def same_size_references():
    results=[];observations=collections.defaultdict(list)
    for game,build in game_locations():
        if build!="26218478":raise ValueError("installed build changed")
        p=ensure_path(game/"preload"/"paks"/"client"/"editor.pak")
        if editor_index(p).get("status")!="zip64-directory-readable":raise ValueError("editor index unsupported")
        with zipfile.ZipFile(p) as z:
            entries={x.filename.replace("\\","/"):x for x in z.infolist()}
            heights=[n for n in entries if n.endswith("/_height_source.png")]
            for n in heights:
                parent=n.rsplit("/",1)[0];rp=PurePosixPath(parent)
                desc=str(rp.parent/(rp.name+".xml"))
                if desc not in entries:continue
                try:node=root_xml(read(z,entries[desc],256*1024))
                except (ValueError,ET.ParseError,RuntimeError,OSError,zipfile.BadZipFile,NotImplementedError):continue
                if node.tag!="Terrain" or node.get("NumBlocksX")!="2" or node.get("NumBlocksZ")!="2" or node.get("BlockSize","24")!="24":continue
                if len(results)>=80:break
                try:height=texture(read(z,entries[n],8*1024**2))
                except (ValueError,RuntimeError,OSError,zipfile.BadZipFile,NotImplementedError):height={"format":"unreadable"}
                masks={}
                prefix=parent+"/"
                for name,info in entries.items():
                    if not name.startswith(prefix):continue
                    rel=name[len(prefix):]
                    if not TILE.fullmatch(rel) or PurePosixPath(rel).name not in LAYERS:continue
                    try:
                        meta=tga(read(z,info,MAX_TGA))
                        if meta["payload_valid"]:
                            k=(meta["image_type"],meta["bits"],meta["width"],meta["height"])
                            masks[rel]=list(k);observations[rel].append(k)
                    except (ValueError,RuntimeError,OSError,zipfile.BadZipFile,NotImplementedError):continue
                results.append({"reference":rp.name,"height":height,"mask_count":len(masks),
                                "layout_tiles":sum(x.endswith("/mtrl_layout.tga") for x in masks)})
    consensus={}
    for name,v in observations.items():
        c=collections.Counter(v)
        if len(v)>=3 and len(c)==1:consensus[name]={"format":list(v[0]),"reference_count":len(v)}
    return results,consensus

def expand_uncompressed(data,new_w,new_h):
    m=tga(data)
    if not m["payload_valid"] or m["image_type"] not in (2,3) or m["palette_type"]!=0 or m["trailing_bytes"]!=0:
        raise ValueError("unsupported mask conversion")
    old_w,old_h=m["width"],m["height"];stride=(m["bits"]+7)//8
    offset=18+data[0];src=data[offset:]
    if new_w<old_w or new_h<old_h or new_w>1024 or new_h>1024:raise ValueError("only bounded expansion permitted")
    head=bytearray(data[:offset]);struct.pack_into("<HH",head,12,new_w,new_h)
    out=bytearray(head)
    # Preserve native row orientation, identifier and original channel values.
    for y in range(new_h):
        yy=min(old_h-1,y*old_h//new_h)
        for x in range(new_w):
            xx=min(old_w-1,x*old_w//new_w);pos=(yy*old_w+xx)*stride
            out.extend(src[pos:pos+stride])
    result=bytes(out);meta=tga(result)
    if not meta["payload_valid"] or (meta["width"],meta["height"])!=(new_w,new_h):raise ValueError("mask conversion validation failed")
    return result

def known_pattern():
    # Non-symmetric, bounded elevation ramp plus off-centre peak.
    values=[]
    for y in range(97):
        for x in range(97):
            values.append(4096+73*x+151*y+(16000 if 15<=x<30 and 54<=y<72 else 0))
    raw=struct.pack("<"+"H"*len(values),*values)
    image,proof=png16(97,97,raw)
    return image,proof

def stage(prior,out,consensus):
    original=inspect_prior(prior)
    receipt=json.loads(prior.read_text(encoding="utf-8-sig"))
    docs=known_folder("Personal",Path.home()/"Documents")
    root=ensure_path(docs/"My Games"/"SnowRunner"/"Media"/"prebuild")
    manifest={x["relative"].replace("\\","/"):x for x in receipt["created_sources"]}
    changes=[];unresolved=[];diagnostics=[]
    candidate_name="level_plamer_e02_corrected_"+out.parent.name.rsplit("-",2)[-2]
    if not re.fullmatch(r"level_plamer_e02_corrected_[0-9]{5,15}",candidate_name):raise ValueError("candidate identity unavailable")
    for name,entry in sorted(manifest.items()):
        p=ensure_path(root/Path(name))
        if digest(p).lower()!=entry["sha256"].lower():raise ValueError("source receipt changed")
        rel=name[len(FIXTURE)+1:] if name.startswith(FIXTURE+"/") else name
        if p.name=="_height_source.png":diagnostics.append({"relative":rel,**texture(p.read_bytes())})
        if TILE.fullmatch(rel) and p.name in LAYERS:
            data=p.read_bytes();m=tga(data);ref=consensus.get(rel)
            record={"relative":rel,"source":[m["image_type"],m["bits"],m["width"],m["height"]],"stock":ref}
            diagnostics.append(record)
            if ref:
                typ,bits,w,h=ref["format"]
                if [typ,bits]==record["source"][:2] and (w,h)!=(m["width"],m["height"]) and w>=m["width"] and h>=m["height"] and typ in (2,3):
                    try:changes.append((name,expand_uncompressed(data,w,h),record))
                    except ValueError as exc:unresolved.append({"relative":rel,"reason":str(exc)})
                elif ref["format"]!=record["source"]:unresolved.append({"relative":rel,"reason":"incompatible-format-or-dimensions"})
            elif p.name=="mtrl_layout.tga":unresolved.append({"relative":rel,"reason":"no-unanimous-same-size-reference"})
    masks=[x for x in diagnostics if x["relative"].endswith("/mtrl_layout.tga")]
    layout_covered=len(masks)==16 and all(x.get("stock") for x in masks) and not any(x["relative"].endswith("/mtrl_layout.tga") for x in unresolved)
    result={"candidate_name":candidate_name,"status":"not-staged-reference-ambiguity","prior_file_count":len(manifest),
            "same_size_layout_covered":layout_covered,"diagnostics":diagnostics,"unresolved":unresolved,
            "planned_mask_expansions":[x[2] for x in changes]}
    if not layout_covered:return result
    # A new private working tree only; no game/source directory writes.
    folder=out.parent/"candidate";folder.mkdir(exist_ok=False)
    image,proof=known_pattern();replacement={name:data for name,data,_ in changes}
    replacement[FIXTURE+"/_height_source.png"]=image
    files=[]
    for name,entry in sorted(manifest.items()):
        src=ensure_path(root/Path(name))
        rel=candidate_name+".xml" if name==FIXTURE+".xml" else candidate_name+"/"+name[len(FIXTURE)+1:]
        if not all(SAFE_NAME.fullmatch(part) for part in PurePosixPath(rel).parts):raise ValueError("unexpected candidate path")
        dst=folder/Path(rel);dst.parent.mkdir(parents=True,exist_ok=True)
        data=replacement[name] if name in replacement else src.read_bytes()
        if len(data)>64*1024**2:raise ValueError("candidate file limit")
        with dst.open("xb") as f:f.write(data)
        expected=hashlib.sha256(data).hexdigest()
        if digest(dst)!=expected:raise ValueError("candidate write verification failed")
        files.append({"relative":rel,"bytes":len(data),"sha256":expected,"changed":name in replacement})
    result.update({"status":"private-calibration-source-staged","files":files,"height_pattern_proof":proof,
                   "changed_file_count":len(replacement),"runtime_verified":False,
                   "restriction":"No original or live editor files modified; stock reference bytes not copied. Not a validated build."})
    return result

def self_test():
    h=struct.pack("<BBBHHBHHHHBB",0,0,2,0,0,0,0,0,1,1,32,40)
    b=expand_uncompressed(h+b"\x01\x02\x03\x04",4,4)
    assert tga(b)["width"]==4 and b[18:]==b"\x01\x02\x03\x04"*16
    dds=bytearray(128);dds[:4]=b"DDS ";struct.pack_into("<I",dds,4,124);struct.pack_into("<II",dds,12,24,24);struct.pack_into("<I",dds,76,32)
    assert texture(dds)["width"]==24
    img,proof=known_pattern();assert texture(img)["width"]==97 and proof["png_round_trip_exact"]
    print("PLAMER_E02D_SELF_TEST_PASS")

def main():
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true");p.add_argument("--prior",type=Path);p.add_argument("--output",type=Path)
    a=p.parse_args()
    if a.self_test:self_test();return
    if not a.prior or not a.output:p.error("prior and output required")
    ensure_path(a.prior);ensure_path(a.output.parent)
    refs,consensus=same_size_references()
    candidate=stage(a.prior,a.output,consensus)
    result={"schema":"plamer.e02d.same-size-source-recovery.v1","references":refs,"consensus":consensus,"candidate":candidate}
    with a.output.open("x",encoding="utf8") as f:json.dump(result,f,indent=2,ensure_ascii=True);f.write("\n")
    summary={**result,"candidate":{k:v for k,v in candidate.items() if k!="files"}}
    if "files" in candidate:summary["candidate"]["file_count"]=len(candidate["files"])
    print("PLAMER_E02D_RECEIPT "+json.dumps(summary,ensure_ascii=True,separators=(",",":")))

if __name__=="__main__":main()
