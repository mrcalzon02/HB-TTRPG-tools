"""E04b: use native-emitted zone source schema, verify named transforms, and probe compiled record offsets.
No previous candidate or original archive modifications. Stock schema evidence only; no stock asset copying.
"""
import argparse,collections,copy,hashlib,json,math,re,struct,zipfile,xml.etree.ElementTree as ET
from pathlib import Path
from preserve import ensure_path,digest
from reference_audit import EXPECTED,game_locations,open_archive
from exact_audit import editor_index,map_rows
from semantic_probe import load_configs
from layer_scale_audit import verified_json,write_new
from zone_fixture import HEIGHT,report
from mud_recovery import read_files
from mask_channel_calibration import PRIOR,PRIOR_SHA,CAL_SHA
from island_restore import root_media
from compiled_calibration import dds_u16
ZONE_SHA="46a039600928a2af5cb131ee5841a70e739ebcc41710f32e92ede87d75a316ce"
VERIFY_SHA="3494c1416b8b8e1a7fccc0852a67180c9f6618db0217b5efde4134678b7f1edd"
OLD="level_plamer_e04_zone_47693220533"
PROBES=[
 {"id":"plamer_probe_alpha","x":-34.25,"z":-23.75,"dx":0,"dz":1,"length":11.25,"width":5.75,"height":3.25},
 {"id":"plamer_probe_beta_long","x":27.5,"z":-38.125,"dx":-1,"dz":0,"length":17.5,"width":8.25,"height":4.75},
 {"id":"plamer_probe_c","x":-29.625,"z":34.875,"dx":0.6,"dz":0.8,"length":9.625,"width":13.875,"height":6.125},
 {"id":"plamer_probe_delta","x":41.125,"z":26.5,"dx":-0.8,"dz":-0.6,"length":15.125,"width":7.375,"height":1.875}]
FIELDS=("x","z","dx","dz","length","width","height")
def xml(data):
    if len(data)>2*1024**2 or re.search(br"<!\s*(DOCTYPE|ENTITY)",data.replace(b"\0",b""),re.I):raise ValueError("unsafe XML")
    return ET.fromstring(data)
def pair(s):
    m=re.fullmatch(r"\(\s*([-+0-9.eE]+)\s*;\s*([-+0-9.eE]+)\s*\)",s)
    if not m:raise ValueError("unrecognized vector")
    v=tuple(map(float,m.groups()))
    if not all(math.isfinite(a) for a in v):raise ValueError("nonfinite vector")
    return v
def references():
    count=0;matches=collections.Counter();attrs=collections.Counter();seen=set()
    for game,build in game_locations():
        if build!="26218478":raise ValueError("installed build drift")
        pak=ensure_path(game/"preload"/"paks"/"client"/"editor.pak")
        if editor_index(pak).get("status")!="zip64-directory-readable":raise ValueError("stock directory")
        with zipfile.ZipFile(pak) as z:
            for entry in z.infolist():
                if not entry.filename.replace("\\","/").endswith("/_zones.xml") or entry.file_size>2*1024**2 or entry.flag_bits&1:continue
                try:
                    with z.open(entry) as f:root=xml(f.read(2*1024**2+1))
                except (ValueError,ET.ParseError,RuntimeError,OSError,zipfile.BadZipFile,NotImplementedError):continue
                if root.tag!="Zones":continue
                for node in root.iter("Zone"):
                    a=node.attrib;attrs.update(a.keys())
                    if a.get("Id") and "Dir" in a:
                        try:pair(a["Org"]);pair(a["Dir"]);float(a["LengthDiameter"]);float(a["Width"])
                        except (ValueError,KeyError):continue
                        matches["Id+Dir+Org+dimensions"]+=1;seen.add(entry.filename)
                count+=1
    return {"source_xml_checked":count,"named_directional_records":matches["Id+Dir+Org+dimensions"],"distinct_reference_files":len(seen),"attribute_counts":dict(attrs)}
def stage(a):
    v=verified_json(a.old/"zone-verification.json",VERIFY_SHA)
    if v["fixture"]!=OLD or not v["zone_xml_nonempty"] or not v["height_exact"]:raise ValueError("native locator baseline")
    template=ensure_path(root_media()/"prebuild"/OLD/"_zones.xml")
    if digest(template)!=ZONE_SHA:raise ValueError("native XML changed")
    t=xml(template.read_bytes())
    if t.tag!="Zones" or len(t)!=1 or t[0].tag!="Zone" or "Id" in t[0].attrib:raise ValueError("unexpected baseline")
    refs=references()
    print("PLAMER_E04B_STOCK_SCHEMA "+json.dumps(refs,separators=(",",":")))
    if refs["named_directional_records"]<3 or refs["distinct_reference_files"]<2:raise ValueError("native Id/Dir source schema not established")
    root=ET.Element("Zones")
    for p in PROBES:
        n=copy.deepcopy(t[0]);n.set("Id",p["id"]);n.set("Org",f'({p["x"]}; {p["z"]})');n.set("Dir",f'({p["dx"]}; {p["dz"]})')
        n.set("Height",str(p["height"]));n.set("LengthDiameter",str(p["length"]));n.set("Width",str(p["width"]));root.append(n)
    data=ET.tostring(root,encoding="utf-8")
    s=verified_json(a.prior/"tile-stage.json",PRIOR_SHA);c=verified_json(a.calibration,CAL_SHA)
    if s["fixture"]!=PRIOR or not c["compiled_equivalence_verified"] or c["compiled_height"]["sample_sha256"]!=HEIGHT:raise ValueError("terrain baseline")
    prior,files=read_files(s,a.prior/"tiled-source")
    if not re.fullmatch(r"[0-9]{5,15}",a.run):raise ValueError("run identity")
    name="level_plamer_e04_named_"+a.run;pre=ensure_path(root_media()/"prebuild")
    if (pre/name).exists() or (pre/(name+".xml")).exists():raise FileExistsError("fixture exists")
    work=a.output.parent/"named-source";work.mkdir(exist_ok=False)
    entries=[]
    for rel,b in sorted(files.items()):
        dst=name+rel[len(prior):];entries.append({"relative":dst,**write_new(work/Path(dst),b)})
    dest=name+"/_zones.xml";entries.append({"relative":dest,**write_new(work/Path(dest),data)})
    (pre/name).mkdir(exist_ok=False)
    for f in sorted(entries,key=lambda f:f["relative"]==name+".xml"):
        rel=f["relative"]
        if write_new(pre/Path(rel),(work/Path(rel)).read_bytes())["sha256"]!=f["sha256"]:raise ValueError("readback")
    report(a.output,{"schema":"plamer.e04b.named-stage.v1","fixture":name,"source_files":len(entries),"files":entries,"probes":PROBES,"stock_schema":refs,"status":"native-derived-named-locator-source-staged","original_islands_modified":False},"PLAMER_E04B_STAGE")

def anchor(data,name):
    b=name.encode("utf-8");needle=b+b"\0";hits=[];pos=0
    while True:
        i=data.find(needle,pos)
        if i<0:break
        hits.append(i);pos=i+1
    return hits

def fields_at(data,probes):
    anchors=[anchor(data,p["id"]) for p in probes]
    if any(len(x)!=1 for x in anchors):return {"status":"nonunique-name-anchors","anchor_counts":[len(x) for x in anchors]}
    starts=[x[0] for x in anchors];ends=[x+len(p["id"].encode())+1 for x,p in zip(starts,probes)]
    # Require exact length prefixes on every calibration name to distinguish
    # original zone IDs from incidental text and suffix matches.
    prefixes=[]
    for size,fmt in ((2,"<H"),(4,"<I")):
        for add in (0,1):
            if all(i>=size and struct.unpack_from(fmt,data,i-size)[0]==len(p["id"].encode())+add for i,p in zip(starts,probes)):prefixes.append([size,add])
    matches={}
    for field in FIELDS:
        opts=[]
        for mode,points in (("start",starts),("end",ends)):
            for off in range(-160,161):
                if any(i+off<0 or i+off+4>len(data) for i in points):continue
                if all(data[i+off:i+off+4]==struct.pack("<f",p[field]) for i,p in zip(points,probes)):opts.append([mode,off])
        matches[field]=opts
    # Prefer a consistent anchor (record begins before ID or fields follow variable ID).
    layouts=[]
    for mode in ("start","end"):
        subset={k:[r[1] for r in v if r[0]==mode] for k,v in matches.items()}
        if all(len(v)==1 for v in subset.values()) and len({v[0] for v in subset.values()})==len(FIELDS):
            layouts.append({"anchor":mode,"offsets":{k:v[0] for k,v in subset.items()}})
    return {"status":"unique-layout" if len(layouts)==1 and len(prefixes)==1 else "ambiguous-or-partial-layout","anchor_offsets":starts,"length_prefixes":prefixes,"field_matches":matches,"layouts":layouts}

def read_scene_file(level,o,name):
    row=next(v for v in o["compiled_files"] if v["relative"]==name)
    p=ensure_path(level/name)
    if p.stat().st_size!=row["bytes"] or p.stat().st_size>64*1024**2 or digest(p).lower()!=row["sha256"].lower():raise ValueError("native output drift")
    return p.read_bytes()

def owner_scene(a,name,member):
    rel="subscription/"+name+".pak";p=ensure_path(a.snapshot/"originals"/Path(rel))
    if digest(p)!=EXPECTED[rel]:raise ValueError("original PAK drift")
    with open_archive(p) as z:
        entry=z.getinfo("[scene]/"+member)
        if entry.file_size>64*1024**2 or entry.flag_bits&1:raise ValueError("original scene bounds")
        with z.open(entry) as f:b=f.read(64*1024**2+1)
        if len(b)!=entry.file_size:raise ValueError("original scene size")
    return b

def owner_records(a,layouts):
    maps=map_rows(load_configs(a.audit));result={}
    for name,m in maps.items():
        records=[]
        for member,layout in layouts.items():
            data=owner_scene(a,name,member);size,add=layout["length_prefixes"][0];fmt="<H" if size==2 else "<I"
            loc=layout["layouts"][0]
            for identifier,props in m["rows"].items():
                b=identifier.encode("utf8")
                if not 1<=len(b)<=180:continue
                hits=[i for i in anchor(data,identifier) if i>=size and struct.unpack_from(fmt,data,i-size)[0]==len(b)+add]
                if len(hits)!=1:continue
                i=hits[0] if loc["anchor"]=="start" else hits[0]+len(b)+1
                if any(i+off<0 or i+off+4>len(data) for off in loc["offsets"].values()):continue
                r={k:struct.unpack_from("<f",data,i+off)[0] for k,off in loc["offsets"].items()}
                half=216 if name=="lagnerbay" else 624
                if not all(math.isfinite(v) for v in r.values()) or not(abs(r["x"])<=half+10 and abs(r["z"])<=half+10 and .1<=r["length"]<=2*half and .1<=r["width"]<=2*half and 0<=r["height"]<=2000 and .95<=math.hypot(r["dx"],r["dz"])<=1.05):continue
                records.append({"id":identifier,"member":member,"offset":hits[0],"geometry":r,"properties":sorted(props["props"])})
        result[name]={"original_config_zones":len(m["rows"]),"geometry_candidates":records,"candidate_ids":len({x["id"] for x in records}),"status":"candidate-decoded-not-native-original-placement"}
    return result

def inspect(a):
    s=verified_json(a.staged,a.stage_hash);o=verified_json(a.opened,a.open_hash)
    if s["fixture"]!=o["fixture"] or not o["locators_loaded"] or not o["save_command_sent"] or not o["scene_outputs_stable"] or o["warnings"] or o["save_modal"]:raise ValueError("native open/save gate")
    media=root_media();pre=ensure_path(media/"prebuild"/s["fixture"]);level=ensure_path(media/"levels"/s["fixture"])
    m,h=dds_u16(read_scene_file(level,o,"height_map.dds"))
    if h is None or m["sample_sha256"]!=HEIGHT:raise ValueError("terrain changed")
    p=ensure_path(pre/"_zones.xml");t=xml(p.read_bytes());nodes={n.get("Id"):n for n in t.findall("Zone")}
    if len(t)!=4 or len(nodes)!=4 or set(nodes)!={p["id"] for p in PROBES}:raise ValueError("native saved locator identity mismatch")
    for q in PROBES:
        n=nodes[q["id"]]
        actual=(*pair(n.get("Org")), *pair(n.get("Dir","(1; 0)")),float(n.get("LengthDiameter")),float(n.get("Width")),float(n.get("Height")))
        if any(abs(v-q[k])>0.0001 for k,v in zip(FIELDS,actual)):raise ValueError("native saved geometry mismatch "+q["id"])
    layouts={}
    for member in ("data_for_ssl.bin","data.stg","data_editor.stg"):
        layouts[member]=fields_at(read_scene_file(level,o,member),PROBES)
    good={k:v for k,v in layouts.items() if k!="data_editor.stg" and v["status"]=="unique-layout"}
    owner=owner_records(a,good) if good else {}
    report(a.output,{"schema":"plamer.e04b.named-geometry-calibration.v1","fixture":s["fixture"],"named_locators_saved":4,"native_height_exact":True,"saved_zone_xml_sha256":digest(p),"native_geometry_matches":True,"compiled_layouts":layouts,"original_geometry_candidates":owner,"original_placement_verified":False,"status":"named-native-geometry-verified","original_islands_modified":False},"PLAMER_E04B_VERIFY")
def test():
    data=b""
    for p in PROBES:
        b=p["id"].encode();data+=bytes(200)+struct.pack("<H",len(b)+1)+b+b"\0"+struct.pack("<7f",*(p[k] for k in FIELDS))+bytes(200)
    q=fields_at(data,PROBES)
    assert q["status"]=="unique-layout" and q["layouts"][0]["anchor"]=="end" and q["layouts"][0]["offsets"]["width"]==20
    print("PLAMER_E04B_SELF_TEST_PASS")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--mode",choices=("stage","inspect","self-test"),required=True)
    for n in ("old","prior","calibration","output","staged","opened","snapshot","audit"):p.add_argument("--"+n,type=Path)
    for n in ("run","stage-hash","open-hash"):p.add_argument("--"+n)
    a=p.parse_args()
    if a.mode=="self-test":test()
    elif a.mode=="stage":stage(a)
    else:inspect(a)
