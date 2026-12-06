"""E04e: validate variable metadata and rebuild a subset of actual Central zones.
All originals and prior recovery sources remain read-only. Reject unsupported flags/shapes.
"""
import argparse,collections,copy,hashlib,json,math,re,struct,xml.etree.ElementTree as ET
from pathlib import Path
from preserve import ensure_path,digest
from layer_scale_audit import verified_json,write_new
from named_zone_calibration import PROBES,xml,pair,owner_scene,read_scene_file
from zone_geometry_recover import calibrated,hits,plausible,emit
from exact_audit import map_rows
from semantic_probe import load_configs
from island_restore import root_media
from mud_recovery import read_files
from compiled_calibration import dds_u16
from mask_channel_calibration import read_dds8
GEOM_SHA="a334440f8dffe2832c8a48291d5d8467207abc69877a3effc2dd107386a42aa0"
CENTRAL="level_plamer_e03_snow_central_correct_47689109693"
CENTRAL_STAGE="889898e9ae626cd5ce7cd0f3aaae7e5c616e9fbb72ae84739d50b36e3fb05a2a"
CENTRAL_OPEN="e41ae963f9ea1ba610d0671346d0d27a85159161e1248f0577d0440fcfef1280"
CENTRAL_MEASURE="8d004b9975e235c7bf7d7bd3952ea3b98db442d3cf44bb46a2880893e5ca472d"
XML_SHA="cfe6204fb8fd6fc374bc2735cbe5079a9251031e42bc36990da64addff212410"
FIELDS=("x","z","dx","dz","height","length","width")
FLAG_SHA="d8df0a1ff33eb691e66df7b4d0f24be00c66d1db99dbe07a9d2c15c3d28439db"
def qualify_mapping(path):
    q=verified_json(path,FLAG_SHA)
    if q["fixture"]!="level_plamer_e04_flags_47699508987" or q["native_locators_verified"]!=16 or not q["native_height_exact"]:raise ValueError("flag calibration not qualified")
    by={r["attribute"]:r for r in q["probes"]}
    expected={"IsVisibleOnMinimap":{"body_flag":{"baseline":1,"observed":0}},
              "Icon30x30":{"strings":{"baseline":["","",""],"observed":["plamer_probe_icon_30","",""]}},
              "Icon40x40":{"strings":{"baseline":["","",""],"observed":["","plamer_probe_icon_40",""]}}}
    for k,v in expected.items():
        if by[k]["changed_fields"]!=v or not by[k]["attribute_retained"]:raise ValueError("native flag mapping drift")
    return q
def string_at(b,p):
    if p<0 or p+2>len(b):raise ValueError("string prefix boundary")
    n=struct.unpack_from("<H",b,p)[0];p+=2
    if not 1<=n<=512 or p+n>len(b) or b[p+n-1]!=0 or b"\0" in b[p:p+n-1]:raise ValueError("string length or terminator")
    return b[p:p+n-1].decode("utf8"),p+n
def parse(b,ident,i):
    if i<30:raise ValueError("record header boundary")
    ty,flags=struct.unpack_from("<II",b,i-30)
    x,z,dx,dz,pre=struct.unpack_from("<5f",b,i-22)
    p=i+len(ident.encode("utf8"))+1
    ss=[]
    for _ in range(3):
        s,p=string_at(b,p);ss.append(s)
    if p+33>len(b):raise ValueError("geometry boundary")
    flag=b[p]
    height,border,scroll,*color=struct.unpack_from("<7f",b,p+1)
    shape=struct.unpack_from("<I",b,p+29)[0]
    out={"id":ident,"offset":i,"record_start":i-30,"record_type":ty,"header_flags":flags,"pre_id_scalar":pre,"strings":ss,"body_flag":flag,
         "shape":shape,"geometry":{"x":x,"z":z,"dx":dx,"dz":dz,"height":height},"border":border,"scroll":scroll,"color":color}
    if shape==0:
        if p+45>len(b):raise ValueError("rectangle boundary")
        length,width,radius=struct.unpack_from("<3f",b,p+33)
        out["geometry"].update(length=length,width=width)
        out["rounding"]=radius;out["record_end"]=p+45
    else:out["shape_payload_offset"]=p+33
    return out
def test_calibration(a):
    prior=verified_json(a.geometry,GEOM_SHA)
    c=calibrated(a)
    if c["scene_sha256"]!=prior["calibration"]["scene_sha256"]:raise ValueError("calibration drift")
    o=verified_json(a.calibration/"named-open.json","5a7da38198ea24b61952953e5237e59b40391f58aa1b4f54e53f5820132f632c")
    level=ensure_path(root_media()/"levels"/c["fixture"]);data=read_scene_file(level,o,"data_for_ssl.bin")
    rows=[]
    for probe in PROBES:
        i=hits(data,probe["id"])
        if len(i)!=1:raise ValueError("probe anchors")
        r=parse(data,probe["id"],i[0])
        if r["shape"]!=0 or any(struct.pack("<f",r["geometry"][k])!=struct.pack("<f",probe[k]) for k in FIELDS):raise ValueError("variable metadata calibration failed")
        if r["strings"]!=["","",""] or r["border"]!=.75 or r["scroll"]!=-1 or r["color"]!=[1,1,1,1] or r["rounding"]!=1.5:raise ValueError("native default fields not calibrated")
        rows.append(r)
    if any(x["record_end"]!=y["record_start"] for x,y in zip(rows,rows[1:])):raise ValueError("rectangle boundary calibration")
    key=lambda r:(r["record_type"],r["header_flags"],r["pre_id_scalar"],r["body_flag"])
    if len(set(key(r) for r in rows))!=1:raise ValueError("native header not uniform")
    return rows[0]
def safe_rectangle(r,template,half):
    if r["shape"]!=0:return "nonrectangle-shape"
    if not plausible(r["geometry"],half) or r["geometry"]["height"]<.1:return "implausible-geometry"
    if any(r[k]!=template[k] for k in ("record_type","header_flags","pre_id_scalar")) or r["body_flag"] not in (0,1):return "unqualified-header-or-flag"
    if r["strings"][2]:return "unmapped-third-string"
    if any(not re.fullmatch(r"[A-Za-z0-9_ .-]{0,120}",v) for v in r["strings"][:2]):return "unsupported-icon-string"
    values=[r["border"],r["scroll"],r["rounding"],*r["color"]]
    if not all(math.isfinite(v) for v in values) or not(0<=r["border"]<=20 and -100<=r["scroll"]<=100 and 0<=r["rounding"]<=100 and all(0<=v<=1 for v in r["color"])):return "unqualified-visual-parameters"
    return None
def decode_maps(a,template):
    maps=map_rows(load_configs(a.audit));results={}
    for name,m in maps.items():
        data=owner_scene(a,name,"data_for_ssl.bin");half=216 if name=="lagnerbay" else 624
        rows=[];rejected=[];allids=set(m["rows"])|set(m["regional_rows"])
        for ident in sorted(allids):
            candidates=[]
            for i in hits(data,ident):
                try:r=parse(data,ident,i)
                except (ValueError,UnicodeError,struct.error):continue
                if r["record_type"]!=template["record_type"]:continue
                g=r["geometry"]
                if not all(math.isfinite(v) for v in g.values()) or not(abs(g["x"])<=half+10 and abs(g["z"])<=half+10 and .95<=math.hypot(g["dx"],g["dz"])<=1.05 and 0<=g["height"]<=2000):continue
                candidates.append(r)
            if len(candidates)!=1:
                rejected.append({"id":ident,"reason":"no unique calibrated record","plausible_hits":len(candidates)});continue
            r=candidates[0];reason=safe_rectangle(r,template,half);r["eligible_for_rectangular_import"]=reason is None;r["exclusion_reason"]=reason
            r["properties"]=sorted(m["rows"].get(ident,{}).get("props",{}));r["regional_properties"]=sorted(m["regional_rows"].get(ident,{}).get("props",{}));rows.append(r)
        good={r["id"] for r in rows if r["eligible_for_rectangular_import"]}
        results[name]={"configured":len(allids),"decoded":len(rows),"eligible_rectangles":len(good),"records":rows,"unresolved":rejected,
                       "exclusions":dict(collections.Counter(r["exclusion_reason"] for r in rows if r["exclusion_reason"])),
                       "shapes":dict(collections.Counter(r["shape"] for r in rows))}
    return maps,results
def format_float(x):
    if not math.isfinite(x):raise ValueError("nonfinite source")
    return format(x,".9g")
def element(template,r):
    n=copy.deepcopy(template);g=r["geometry"]
    n.set("Id",r["id"]);n.set("Org","("+format_float(g["x"])+"; "+format_float(g["z"])+")")
    n.set("Dir","("+format_float(g["dx"])+"; "+format_float(g["dz"])+")")
    for k,field in (("Height","height"),("LengthDiameter","length"),("Width","width")):n.set(k,format_float(g[field]))
    for k,field in (("BorderThickness","border"),("BorderScrollSpeed","scroll"),("BorderRoundingRadius","rounding")):n.set(k,format_float(r[field]))
    n.set("Color","("+"; ".join(format_float(v) for v in r["color"])+")")
    n.set("IsVisibleOnMinimap","true" if r["body_flag"] else "false")
    if r["strings"][0]:n.set("Icon30x30",r["strings"][0])
    if r["strings"][1]:n.set("Icon40x40",r["strings"][1])
    return n
def terrain_hashes(level,o,size=2497):
    hm,h=dds_u16(read_scene_file(level,o,"height_map.dds"));sm,s=read_dds8(read_scene_file(level,o,"snow_map.dds"));em,e=read_dds8(read_scene_file(level,o,"extrude_map.dds"))
    if any(v is None for v in (h,s,e)) or any((m["width"],m["height"])!=(size,size) for m in (hm,sm,em)):raise ValueError("terrain texture format")
    return {"height":hm["sample_sha256"],"snow":sm["payload_sha256"],"extrude":em["payload_sha256"]}
def repair_configs(a,maps,good):
    configs=load_configs(a.audit);fixed=copy.deepcopy(configs);m=map_rows(fixed)["level_central_plamer"];changes=[]
    for facility,z in m["regional_rows"].items():
        for typ in ("ZonePropertyCargoLoading","ZonePropertyStorehouseCraft"):
            prop=z["props"].get(typ)
            if not isinstance(prop,dict):continue
            target=prop.get("platformId")
            if not target or facility not in good or target not in good or target==facility:continue
            if facility not in m["rows"] or m["rows"][facility]["props"].get(typ)!=prop:continue
            local=m["rows"].get(target);regional=m["regional_rows"].get(target)
            if local and regional and local["props"]=={} and regional["props"]=={}:
                local["props"]["ZonePropertyManualLoading"]={};regional["props"]["ZonePropertyManualLoading"]={}
                changes.append({"facility":facility,"platform":target,"property":"ZonePropertyManualLoading"})
    reverse=copy.deepcopy(fixed);m=map_rows(reverse)["level_central_plamer"]
    for c in changes:
        del m["rows"][c["platform"]]["props"]["ZonePropertyManualLoading"];del m["regional_rows"][c["platform"]]["props"]["ZonePropertyManualLoading"]
    if reverse!=configs:raise ValueError("unexpected config changes")
    files=[]
    if changes:
        for rel in ("level_central_plamer/zone_settings.json","plamer.6/zone_settings.json"):
            b=(json.dumps(fixed[rel],indent=2,ensure_ascii=False)+"\n").encode("utf8")
            path=a.output.parent/"integration-candidate"/Path(rel)
            files.append({"relative":rel,**write_new(path,b)})
    return {"changes":changes,"files":files,"runtime_verified":False,"applied_to_native_source":False,"scope":"private candidate JSON, original map IDs retained; no pack or install"}
def stage(a):
    qualify_mapping(a.flags)
    template=test_calibration(a);maps,result=decode_maps(a,template)
    emit(a.output.parent/"variable-zone-geometry.json",{"schema":"plamer.e04g.variable-zone-geometry.v1","native_calibration":template,"maps":result,"original_placement_verified":False})
    print("PLAMER_E04G_DECODE "+json.dumps({name:{k:v for k,v in m.items() if k!="records"} for name,m in result.items()},separators=(",",":")))
    good=[r for r in result["level_central_plamer"]["records"] if r["eligible_for_rectangular_import"]]
    ids={r["id"] for r in good}
    # Scope this build strictly to geometry-compatible records. The earlier
    # facility-pair gate prevented useful independent locator verification.
    # Unmapped records remain excluded; repair_configs still requires both
    # original facility and platform and matching local/regional properties.
    required={"Buford Cargo","Buford Workshop","Dalton Cargo","Dalton Mine","Jaspers cargo","Jaspers","Central Port Cargo"}
    if not required.issubset(ids):raise ValueError("required cargo platform geometry not qualified")
    print("PLAMER_E04G_SCOPE "+json.dumps({"selected_ids":sorted(ids),"excluded":[{"id":r["id"],"reason":r["exclusion_reason"]} for r in result["level_central_plamer"]["records"] if not r["eligible_for_rectangular_import"]]},separators=(",",":")))
    s=verified_json(a.central/"snow-stage.json",CENTRAL_STAGE);o=verified_json(a.central/"snow-open.json",CENTRAL_OPEN);q=verified_json(a.central/"snow-measurement.json",CENTRAL_MEASURE)
    if s["fixture"]!=CENTRAL or o["fixture"]!=CENTRAL or q["fixture"]!=CENTRAL or not o["scene_outputs_stable"] or q["height"]["max_abs_error"]!=1:raise ValueError("central source baseline")
    current=terrain_hashes(ensure_path(root_media()/"levels"/CENTRAL),o)
    if current!=q["payload_hashes"]:raise ValueError("central terrain baseline drift")
    prior,files=read_files(s,a.central/"snow-source")
    if any("zone" in Path(f).name.lower() for f in files):raise ValueError("expected empty zone scaffold")
    t=ensure_path(root_media()/"prebuild"/"level_plamer_e04_grid_47694892310"/"_zones.xml")
    if digest(t)!=XML_SHA:raise ValueError("native named template drift")
    node=xml(t.read_bytes())[0];root=ET.Element("Zones")
    for r in sorted(good,key=lambda v:v["offset"]):root.append(element(node,r))
    data=ET.tostring(root,encoding="utf8")
    if not re.fullmatch(r"[0-9]{5,15}",a.run):raise ValueError("run identity")
    name="level_plamer_e04_cargo_"+a.run;pre=ensure_path(root_media()/"prebuild")
    if (pre/name).exists() or (pre/(name+".xml")).exists():raise FileExistsError("new fixture exists")
    work=a.output.parent/"central-zone-source";work.mkdir(exist_ok=False)
    entries=[]
    for rel,b in sorted(files.items()):
        dest=name+rel[len(prior):];entries.append({"relative":dest,**write_new(work/Path(dest),b)})
    dest=name+"/_zones.xml";entries.append({"relative":dest,**write_new(work/Path(dest),data)})
    (pre/name).mkdir(exist_ok=False)
    for f in sorted(entries,key=lambda f:f["relative"]==name+".xml"):
        rel=f["relative"]
        if write_new(pre/Path(rel),(work/Path(rel)).read_bytes())["sha256"]!=f["sha256"]:raise ValueError("native source readback")
    configs=repair_configs(a,maps,ids)
    if {c["platform"] for c in configs["changes"]}!={"Buford Cargo","Dalton Cargo","Jaspers cargo"}:raise ValueError("expected three original platform repairs missing")
    r={"schema":"plamer.e04g.central-zone-stage.v1","fixture":name,"prior_fixture":prior,"zone_ids":sorted(ids),"zones":good,"source_files":len(entries),"files":entries,"baseline_payload_hashes":current,"config_candidate":configs,"original_islands_modified":False}
    emit(a.output,r)
    print("PLAMER_E04G_STAGE "+json.dumps({k:v for k,v in r.items() if k not in ("files","zones")},separators=(",",":")))
def verify(a, *, size=2497, schema="plamer.e04g.central-zone-verify.v1", marker="PLAMER_E04G_VERIFY"):
    s=verified_json(a.staged,a.stage_hash);o=verified_json(a.opened,a.open_hash)
    if s["fixture"]!=o["fixture"] or not o["locators_loaded"] or not o["scene_outputs_stable"] or not o["save_command_sent"] or o["warnings"] or o["save_modal"]:raise ValueError("native acceptance")
    media=root_media();pre=ensure_path(media/"prebuild"/s["fixture"]);level=ensure_path(media/"levels"/s["fixture"])
    if terrain_hashes(level,o,size)!=s["baseline_payload_hashes"]:raise ValueError("terrain payload changed by locators")
    p=ensure_path(pre/"_zones.xml");t=xml(p.read_bytes());nodes={v.get("Id"):v for v in t.findall("Zone")}
    if len(nodes)!=len(t) or set(nodes)!=set(s["zone_ids"]):raise ValueError("saved zone identities mismatch")
    data=read_scene_file(level,o,"data_for_ssl.bin")
    results=[]
    for r in s["zones"]:
        name=r["id"];n=nodes[name];g=r["geometry"];hs=hits(data,name)
        candidates=[]
        for i in hs:
            try:v=parse(data,name,i)
            except (ValueError,UnicodeError,struct.error):continue
            if v["shape"]==0 and v["record_type"]==r["record_type"] and all(abs(v["geometry"][k]-g[k])<=.0002 for k in FIELDS):candidates.append(v)
        if len(candidates)!=1:raise ValueError("compiled zone transform mismatch "+name)
        v=candidates[0]
        if any(v[k]!=r[k] for k in ("record_type","header_flags","body_flag","strings","shape")) or any(abs(v[k]-r[k])>.0002 for k in ("pre_id_scalar","border","scroll","rounding")) or any(abs(a-b)>.0002 for a,b in zip(v["color"],r["color"])):raise ValueError("compiled zone metadata mismatch "+name)
        actual=(*pair(n.get("Org")), *pair(n.get("Dir","(1; 0)")),float(n.get("Height")),float(n.get("LengthDiameter")),float(n.get("Width")))
        if any(abs(a-g[k])>.0002 for k,a in zip(FIELDS,actual)):raise ValueError("saved native geometry mismatch "+name)
        results.append({"id":name,"max_compiled_geometry_error":max(abs(v["geometry"][k]-g[k]) for k in FIELDS)})
    r={"schema":schema,"fixture":s["fixture"],"native_locators":len(results),"zone_ids":sorted(nodes),"geometry_verified":results,"native_zone_source_sha256":digest(p),"terrain_payloads_unchanged":True,"config_candidate":s["config_candidate"],"native_warnings":0,"original_islands_modified":False,"gameplay_verified":False,"status":"original-compatible-rectangular-locators-native-verified"}
    emit(a.output,r);print(marker+" "+json.dumps(r,separators=(",",":")))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--mode",choices=("stage","verify"),required=True)
    for n in ("calibration","geometry","flags","snapshot","audit","central","output","staged","opened"):p.add_argument("--"+n,type=Path)
    for n in ("run","stage-hash","open-hash"):p.add_argument("--"+n)
    a=p.parse_args()
    if a.mode=="stage":stage(a)
    else:verify(a)
