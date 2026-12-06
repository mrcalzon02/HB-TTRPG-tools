"""E04f: one-property native source calibration; unknown XML names are hypotheses only.
Stage a new isolated 8x8 fixture, compare native-emitted records, and qualify only observed changes.
"""
import argparse,collections,copy,json,math,re,struct,xml.etree.ElementTree as ET
from pathlib import Path
from preserve import ensure_path,digest
from layer_scale_audit import verified_json,write_new
from central_zone_integration import parse,element,safe_rectangle,plausible
from zone_geometry_recover import hits,emit
from named_zone_calibration import xml,read_scene_file
from mask_channel_calibration import PRIOR,PRIOR_SHA,CAL_SHA
from zone_fixture import HEIGHT
from mud_recovery import read_files
from island_restore import root_media
from compiled_calibration import dds_u16
GEOMETRY_SHA="25a0d218a6eb3665e291fa44ae66a39365608311ca008685a64501a155798506"
TEMPLATE_SHA="cfe6204fb8fd6fc374bc2735cbe5079a9251031e42bc36990da64addff212410"
# Each hypothesis is independent. Unsupported names must not be accepted merely
# because the editor tolerates an unknown attribute.
HYPOTHESES=[
 ("baseline",None,None),
 ("visible1","IsVisibleOnMinimap","false"),
 ("visible2","IsVisibleOnMiniMap","false"),
 ("visible3","IsVisible","false"),
 ("visible4","VisibleOnMinimap","false"),
 ("visible5","VisibleOnMiniMap","false"),
 ("wall","IsWall","true"),
 ("name","Name","PlamerProbeDisplayName"),
 ("name2","DisplayName","PlamerProbeDisplayName"),
 ("icon30","Icon30x30","plamer_probe_icon_30"),
 ("icon40","Icon40x40","plamer_probe_icon_40"),
 ("icon30b","Icon30","plamer_probe_icon_30"),
 ("icon40b","Icon40","plamer_probe_icon_40"),
 ("icon30c","Icon","plamer_probe_icon_30"),
 ("distribution","DistributionGroupName","plamer_probe_distribution"),
 ("wall_height","Height","7.25"),
 ("borderopacity","Opacity","0.4")
]
KEYS=("record_type","header_flags","pre_id_scalar","strings","body_flag","shape","border","scroll","color","rounding")
def signature(r):
    return {k:r[k] for k in KEYS}
def scan(g):
    out={}
    for name,m in g["maps"].items():
        signatures=collections.Counter()
        for r in m["records"]:
            sig=(r["header_flags"],r["pre_id_scalar"],r["body_flag"],tuple(bool(v) for v in r["strings"]))
            signatures[sig]+=1
        out[name]={"count":len(m["records"]),"signatures":[{"header_flags":k[0],"pre_id_scalar":k[1],"body_flag":k[2],"strings_nonempty":k[3],"count":v} for k,v in signatures.items()],
            "excluded":[{"id":r["id"],"reason":r["exclusion_reason"],"record_type":r["record_type"],"header_flags":r["header_flags"],"pre_id_scalar":r["pre_id_scalar"],"body_flag":r["body_flag"],"strings":r["strings"],"geometry":r["geometry"]} for r in m["records"] if not r["eligible_for_rectangular_import"]]}
    return out
def stage(a):
    g=verified_json(a.geometry,GEOMETRY_SHA)
    if any(g["maps"][k]["decoded"]!=n for k,n in (("lagnerbay",36),("level_central_plamer",52))):raise ValueError("original record coverage")
    patterns=scan(g);emit(a.output.parent/"original-flag-inventory.json",patterns)
    print("PLAMER_E04F_INVENTORY "+json.dumps(patterns,separators=(",",":")))
    t=ensure_path(root_media()/"prebuild"/"level_plamer_e04_grid_47694892310"/"_zones.xml")
    if digest(t)!=TEMPLATE_SHA:raise ValueError("native XML drift")
    n=xml(t.read_bytes())[0]
    if n.get("Id")!="plamer_e04_probe" or n.get("Dir")!="(1; 0)":raise ValueError("native template")
    s=verified_json(a.prior/"tile-stage.json",PRIOR_SHA);c=verified_json(a.calibration,CAL_SHA)
    if s["fixture"]!=PRIOR or not c["compiled_equivalence_verified"] or c["compiled_height"]["sample_sha256"]!=HEIGHT:raise ValueError("terrain baseline")
    fixture,files=read_files(s,a.prior/"tiled-source")
    if any("zone" in Path(p).name.lower() for p in files):raise ValueError("nonempty baseline")
    zones=ET.Element("Zones");probes=[]
    for i,(label,key,value) in enumerate(HYPOTHESES):
        child=copy.deepcopy(n);ident="plamer_flag_"+label
        x=-72+(i%5)*34;z=-66+(i//5)*42
        child.set("Id",ident);child.set("Org",f"({x}; {z})")
        child.set("LengthDiameter","7.25");child.set("Width","5.5")
        if key:child.set(key,value)
        zones.append(child);probes.append({"id":ident,"attribute":key,"value":value,"x":x,"z":z})
    if not re.fullmatch(r"[0-9]{5,15}",a.run):raise ValueError("run id")
    name="level_plamer_e04_flags_"+a.run;pre=ensure_path(root_media()/"prebuild")
    if (pre/name).exists() or (pre/(name+".xml")).exists():raise FileExistsError("new fixture exists")
    work=a.output.parent/"flag-source";work.mkdir(exist_ok=False)
    entries=[]
    for rel,b in sorted(files.items()):
        new=name+rel[len(fixture):];entries.append({"relative":new,**write_new(work/Path(new),b)})
    dest=name+"/_zones.xml";entries.append({"relative":dest,**write_new(work/Path(dest),ET.tostring(zones,encoding="utf8"))})
    (pre/name).mkdir(exist_ok=False)
    for f in sorted(entries,key=lambda v:v["relative"]==name+".xml"):
        rel=f["relative"]
        if write_new(pre/Path(rel),(work/Path(rel)).read_bytes())["sha256"]!=f["sha256"]:raise ValueError("source copy")
    r={"schema":"plamer.e04f.flag-stage.v1","fixture":name,"zone_ids":[p["id"] for p in probes],"probes":probes,"source_files":len(entries),"files":entries,"original_islands_modified":False}
    emit(a.output,r);print("PLAMER_E04F_STAGE "+json.dumps({k:v for k,v in r.items() if k!="files"},separators=(",",":")))
def verify(a):
    s=verified_json(a.staged,a.stage_hash);o=verified_json(a.opened,a.open_hash)
    if s["fixture"]!=o["fixture"] or not o["locators_loaded"] or not o["scene_outputs_stable"] or not o["save_command_sent"] or o["warnings"] or o["save_modal"]:raise ValueError("native open")
    media=root_media();level=ensure_path(media/"levels"/s["fixture"]);p=ensure_path(media/"prebuild"/s["fixture"]/"_zones.xml")
    hm,h=dds_u16(read_scene_file(level,o,"height_map.dds"))
    if h is None or hm["sample_sha256"]!=HEIGHT:raise ValueError("terrain height changed")
    data=read_scene_file(level,o,"data_for_ssl.bin");nodes={n.get("Id"):n for n in xml(p.read_bytes()).findall("Zone")}
    if set(nodes)!=set(s["zone_ids"]):raise ValueError("saved IDs changed")
    rows=[]
    for probe in s["probes"]:
        ident=probe["id"];c=[]
        for i in hits(data,ident):
            try:r=parse(data,ident,i)
            except (ValueError,UnicodeError,struct.error):continue
            if r["shape"]==0 and abs(r["geometry"]["x"]-probe["x"])<.0001 and abs(r["geometry"]["z"]-probe["z"])<.0001:c.append(r)
        if len(c)!=1:
            if ident=="plamer_flag_baseline":raise ValueError("baseline record unavailable")
            rows.append({**probe,"record":None,"saved_attributes":nodes[ident].attrib,"record_unqualified":True,"anchor_count":len(hits(data,ident))})
            continue
        rows.append({**probe,"record":c[0],"saved_attributes":nodes[ident].attrib})
    base=rows[0]["record"]
    for row in rows:
        r=row["record"]
        if r is None:
            row["changed_fields"]={};row["attribute_retained"]=row["attribute"] in row["saved_attributes"];continue
        delta={k:{"baseline":base[k],"observed":r[k]} for k in KEYS if base[k]!=r[k]}
        if base["geometry"]["height"]!=r["geometry"]["height"]:delta["height"]={"baseline":base["geometry"]["height"],"observed":r["geometry"]["height"]}
        row["changed_fields"]=delta
        row["attribute_retained"]=row["attribute"] is not None and row["attribute"] in row["saved_attributes"]
    result={"schema":"plamer.e04f.flag-calibration.v1","fixture":s["fixture"],"status":"native-one-property-responses-measured","baseline":signature(base),"probes":rows,
        "native_height_exact":True,"native_locators_verified":sum(r["record"] is not None for r in rows),"unqualified_records":[r["id"] for r in rows if r["record"] is None],"native_warnings":0,"saved_xml_sha256":digest(p),"original_islands_modified":False,
        "limits":"Each observed compiled change is evidence for the tested attribute/value only. Unsupported names may be silently ignored. No original flag mapping accepted automatically."}
    emit(a.output,result)
    print("PLAMER_E04F_VERIFY "+json.dumps({**result,"probes":[{k:v for k,v in r.items() if k!="record"} for r in rows]},separators=(",",":")))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--mode",choices=("stage","verify"),required=True)
    for n in ("geometry","prior","calibration","output","staged","opened"):p.add_argument("--"+n,type=Path)
    for n in ("run","stage-hash","open-hash"):p.add_argument("--"+n)
    a=p.parse_args()
    if a.mode=="stage":stage(a)
    else:verify(a)
