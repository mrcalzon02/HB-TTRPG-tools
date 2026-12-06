"""E02a: inspect actual editor source-reference dimensions and locator structures.
Read only installed stock archives; report numeric/structural metadata, not stock XML.
"""
import argparse
import collections
import json
import re
import struct
import tempfile
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path, PurePosixPath
from preserve import ensure_path
from reference_audit import game_locations, open_archive
from exact_audit import editor_index
from terrain_recovery import parse_pct

MAX_XML=256*1024
MAX_XML_TOTAL=40*1024**2
NUM=re.compile(r"^-?[0-9]+(?:\.[0-9]+)?$")
SIZEKEY=re.compile(r"block|height|width|size|scale|resolution|dimension|^u$|^v$|^x$|^z$",re.I)
REFKEY=re.compile(r"garage|cargo|trailer|warehouse|port|loading|tunnel|road|station",re.I)

def read_small(z,info,limit):
    if info.file_size>limit or info.flag_bits&1:raise ValueError("entry limit")
    with z.open(info) as f:b=f.read(limit+1)
    if len(b)!=info.file_size:raise ValueError("entry size mismatch")
    return b

def xml_root(data):
    if re.search(br"<!\s*(DOCTYPE|ENTITY)",data.replace(b"\x00",b""),re.I):raise ValueError("DTD rejected")
    return ET.fromstring(data)

def numeric_schema(root):
    results=[]
    for i,n in enumerate(root.iter()):
        if i>=4000:break
        attrs={k:v for k,v in n.attrib.items() if SIZEKEY.search(k) and NUM.fullmatch(v)}
        if attrs:results.append({"tag":n.tag,"numeric_fields":attrs})
        if len(results)>=12:break
    return results

def png_dims(z,info):
    if info.flag_bits&1 or info.file_size>64*1024**2:raise ValueError("png entry limit")
    with z.open(info) as f:b=f.read(33)
    if len(b)!=33 or b[:8]!=b"\x89PNG\r\n\x1a\n" or b[12:16]!=b"IHDR":raise ValueError("not PNG")
    w,h,d,c,_,_,_=struct.unpack(">IIBBBBB",b[16:29])
    if not (1<=w<=16384 and 1<=h<=16384):raise ValueError("dimension limit")
    return {"width":w,"height":h,"bit_depth":d,"color_type":c}

def inspect_references(p):
    # Validate the central directory bounds and ZIP64 count before opening.
    layout=editor_index(p)
    if layout.get("status")!="zip64-directory-readable":
        return {"status":"editor-archive-unreadable","layout":layout}
    with zipfile.ZipFile(p) as z:
        members={x.filename.replace("\\","/"):x for x in z.infolist()}
        if len(members)!=layout["entries"]:raise ValueError("duplicate or inconsistent archive member names")
        heights=[n for n in members if n.lower().endswith("/_height_source.png")]
        zones=[n for n in members if n.lower().endswith("/_zones.xml")]
        hist=collections.Counter();dims_by_ref={};pairs=[];bad=0
        for n in heights[:1500]:
            try:
                dim=png_dims(z,members[n])
                hist[(dim["width"],dim["height"],dim["bit_depth"],dim["color_type"])]+=1
                parent=PurePosixPath(n).parent
                dims_by_ref[str(parent)]=dim
            except (ValueError,OSError,zipfile.BadZipFile,RuntimeError):bad+=1
        # Match native sibling terrain descriptors to their height-source PNG.
        parents=sorted(dims_by_ref,key=lambda n:(not bool(REFKEY.search(n)),n))
        # Select one of each native resolution plus targeted facility examples.
        seen=set();selected=[]
        for parent in parents:
            d=dims_by_ref[parent];key=(d["width"],d["height"])
            if key not in seen:
                seen.add(key);selected.append(parent)
        selected.extend(p for p in parents[:100] if p not in selected)
        budget=0
        for parent in selected[:180]:
            path=PurePosixPath(parent);name=path.name
            candidates=(str(path.parent/(name+".xml")),str(path/(name+".xml")))
            for xml in candidates:
                info=members.get(xml)
                if not info or info.file_size>MAX_XML or budget+info.file_size>MAX_XML_TOTAL:continue
                try:
                    budget+=info.file_size
                    root=xml_root(read_small(z,info,MAX_XML))
                    fields=numeric_schema(root)
                    pairs.append({"reference":name,"descriptor":xml,"source_png":dims_by_ref[parent],
                                  "root_tag":root.tag,"numeric_fields":fields})
                    break
                except (ValueError,ET.ParseError,OSError,RuntimeError,zipfile.BadZipFile):continue
        # Search all _zones files, not the first thirty empty roots.
        nonempty=[];empty=0;checked=0;zone_budget=0
        for n in sorted(zones,key=lambda n:(not bool(REFKEY.search(n)),n)):
            info=members[n]
            if info.file_size>MAX_XML or zone_budget+info.file_size>MAX_XML_TOTAL:continue
            try:
                zone_budget+=info.file_size;root=xml_root(read_small(z,info,MAX_XML));checked+=1
                nodes=list(root.iter())
                if len(nodes)<=1:empty+=1;continue
                if len(nonempty)<30:
                    nonempty.append({"reference":n,"nodes":len(nodes),"tags":sorted({x.tag for x in nodes})[:25],
                       "attributes":sorted({k for x in nodes for k in x.attrib})[:40],
                       "numeric_field_examples":numeric_schema(root)[:5]})
            except (ValueError,ET.ParseError,OSError,RuntimeError,zipfile.BadZipFile):continue
        # Source reference dimensions aren't automatically full-level dimensions.
        return {"status":"source-reference-inventory","entries":len(members),
                "height_source_count":len(heights),"height_headers_checked":sum(hist.values()),"height_errors":bad,
                "height_dimensions":[{"width":k[0],"height":k[1],"bit_depth":k[2],"color_type":k[3],"count":v} for k,v in sorted(hist.items())],
                "paired_source_examples":pairs,"zone_xml_total":len(zones),"zone_xml_checked":checked,
                "empty_zone_xml":empty,"nonempty_examples":nonempty,"nonempty_zone_count":checked-empty}

def stock_compiled_sizes(game):
    out=[]
    for name in ("level_us_01_01","level_us_01_02","level_us_02_01","level_us_02_02_new","ref_garage_usa_interior"):
        p=game/"preload"/"paks"/"client"/(name+".pak")
        if not p.is_file():continue
        try:
            ensure_path(p)
            with open_archive(p) as z:
                hits=[x for x in z.infolist() if x.filename.replace("\\","/").endswith("_height_map.pct")]
                if len(hits)!=1:continue
                data=read_small(z,hits[0],64*1024**2)
                m=parse_pct(data)
                out.append({"map":name,"width":m.get("width"),"height":m.get("height"),"format":m.get("format"),"status":m["status"]})
        except (ValueError,OSError,RuntimeError,zipfile.BadZipFile):out.append({"map":name,"status":"unreadable"})
    return out

def self_test():
    root=xml_root(b'<Terrain UBlocks="5" VBlocks="7" MaxHeight="40"><Zone Width="9"/></Terrain>')
    assert numeric_schema(root)[0]["numeric_fields"]["MaxHeight"]=="40"
    with tempfile.TemporaryDirectory() as t:
        p=Path(t)/"test.zip"
        from terrain_recovery import png16
        png,_=png16(3,2,b"\0"*12)
        with zipfile.ZipFile(p,"w") as z:z.writestr("ref/_height_source.png",png)
        with zipfile.ZipFile(p) as z:assert png_dims(z,z.infolist()[0])=={"width":3,"height":2,"bit_depth":16,"color_type":0}
    print("PLAMER_E02A_SELF_TEST_PASS")

def main():
    a=argparse.ArgumentParser();a.add_argument("--self-test",action="store_true");a.add_argument("--output",type=Path)
    args=a.parse_args()
    if args.self_test:self_test();return
    if not args.output:a.error("output required")
    ensure_path(args.output.parent)
    results=[]
    for game,build in game_locations():
        if build!="26218478":raise ValueError("build changed; rebaseline required")
        ensure_path(game)
        editor=ensure_path(game/"Sources"/"BinEditor"/"SnowRunnerEditor.exe")
        entry={"build_id":build,"editor_path":str(editor),
               "reference":inspect_references(ensure_path(game/"preload"/"paks"/"client"/"editor.pak")),
               "stock_compiled_sizes":stock_compiled_sizes(game)}
        results.append(entry)
    if len(results)!=1:raise ValueError("expected exactly one qualified Steam installation")
    with args.output.open("x",encoding="utf8") as f:json.dump(results[0],f,indent=2,ensure_ascii=True);f.write("\n")
    ref=results[0]["reference"]
    summary={k:v for k,v in ref.items() if k!="paired_source_examples"}
    pairs=ref.get("paired_source_examples",[])
    summary["paired_source_examples"]=pairs[:35]
    summary["paired_source_count"]=len(pairs)
    print("PLAMER_E02A_REFERENCE "+json.dumps({"build":results[0]["build_id"],"reference":summary,"stock_compiled_sizes":results[0]["stock_compiled_sizes"]},ensure_ascii=True,separators=(",",":")))

if __name__=="__main__":main()
