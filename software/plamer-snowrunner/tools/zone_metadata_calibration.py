"""E04i: native UI-name and wall/circle record calibration.
Stage a new isolated 8x8 fixture, compare native-emitted records, and qualify only observed changes.
"""
import argparse,collections,copy,json,math,re,struct,xml.etree.ElementTree as ET
from pathlib import Path
from preserve import ensure_path,digest
from layer_scale_audit import verified_json,write_new
from central_zone_integration import parse,element,safe_rectangle,plausible
from zone_geometry_recover import hits,emit
from named_zone_calibration import xml,read_scene_file,owner_scene
from cargo_zone_integration import string_at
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
 ("ui_name",{"Icon40x40":"plamer_probe_name_anchor"}),
 ("baseline",{"Icon40x40":"plamer_probe_name_anchor"}),
 ("rectangle",{"LengthDiameter":"120","Width":"11","Height":"26"}),
 ("wall_rectangle",{"IsWall":"true","LengthDiameter":"120","Width":"11","Height":"26"}),
 ("circle",{"ShapeType":"1","LengthDiameter":"120","Width":"11","Height":"26"}),
 ("wall_circle",{"IsWall":"true","ShapeType":"1","LengthDiameter":"120","Width":"11","Height":"26"}),
 ("wall_rectangle_b",{"IsWall":"true","LengthDiameter":"81","Width":"13","Height":"17"}),
 ("circle_b",{"ShapeType":"1","LengthDiameter":"81","Width":"13","Height":"17"})
]
LAGNER_VERIFY="337976c66379c0d08b3bc1c4929c7ff9543e79dc12a1759b2fc813ba2bd428f0"
NAME_VALUE="plamer_native_ui_name_probe"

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
    lv=verified_json(a.lagner_verified,LAGNER_VERIFY)
    if lv['fixture']!='level_plamer_e04_lagner_47711889282' or lv['native_locators']!=33 or not lv['terrain_payloads_unchanged']:raise ValueError('Lagner prior receipt drift')
    g=verified_json(a.geometry,GEOMETRY_SHA)
    if any(g["maps"][k]["decoded"]!=n for k,n in (("lagnerbay",36),("level_central_plamer",52))):raise ValueError("original record coverage")
    patterns=scan(g);emit(a.output.parent/"original-flag-inventory.json",patterns)
    print("PLAMER_E04I_INVENTORY "+json.dumps(patterns,separators=(",",":")))
    t=ensure_path(root_media()/"prebuild"/"level_plamer_e04_grid_47694892310"/"_zones.xml")
    if digest(t)!=TEMPLATE_SHA:raise ValueError("native XML drift")
    n=xml(t.read_bytes())[0]
    if n.get("Id")!="plamer_e04_probe" or n.get("Dir")!="(1; 0)":raise ValueError("native template")
    s=verified_json(a.prior/"tile-stage.json",PRIOR_SHA);c=verified_json(a.calibration,CAL_SHA)
    if s["fixture"]!=PRIOR or not c["compiled_equivalence_verified"] or c["compiled_height"]["sample_sha256"]!=HEIGHT:raise ValueError("terrain baseline")
    fixture,files=read_files(s,a.prior/"tiled-source")
    if any("zone" in Path(p).name.lower() for p in files):raise ValueError("nonempty baseline")
    zones=ET.Element("Zones");probes=[]
    for i,(label,attrs) in enumerate(HYPOTHESES):
        child=copy.deepcopy(n);ident="plamer_meta_"+label
        x=-72+(i%5)*34;z=-66+(i//5)*42
        child.set("Id",ident);child.set("Org",f"({x}; {z})")
        child.set("LengthDiameter","7.25");child.set("Width","5.5")
        for key,value in attrs.items():child.set(key,value)
        zones.append(child);probes.append({"id":ident,"attributes":dict(child.attrib),"x":x,"z":z})
    if not re.fullmatch(r"[0-9]{5,15}",a.run):raise ValueError("run id")
    name="level_plamer_e04_meta_"+a.run;pre=ensure_path(root_media()/"prebuild")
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
    r={"schema":"plamer.e04i.meta-stage.v1","fixture":name,"zone_ids":[p["id"] for p in probes],"probes":probes,"source_files":len(entries),"files":entries,"original_islands_modified":False}
    emit(a.output,r);print("PLAMER_E04I_STAGE "+json.dumps({k:v for k,v in r.items() if k!="files"},separators=(",",":")))
def raw_record(data,ident,x,z):
    matches=[]
    for i in hits(data,ident):
        try:
            if i<30:continue
            ty,flags=struct.unpack_from("<II",data,i-30)
            gx,gz,dx,dz,pre=struct.unpack_from("<5f",data,i-22)
            if ty!=2 or abs(gx-x)>.0002 or abs(gz-z)>.0002:continue
            p=i+len(ident.encode("utf8"))+1
            strings=[]
            for _ in range(3):
                v,p=string_at(data,p);strings.append(v)
            if p+45>len(data):continue
            # The first 45 bytes encompass the known rectangle payload. The
            # interpretation of alternative shapes is deliberately not assumed.
            body=data[p:p+45]
            words=[]
            for off in range(1,42,4):
                u=struct.unpack_from("<I",body,off)[0];f=struct.unpack_from("<f",body,off)[0]
                words.append({"offset":off,"uint32":u,"float32":f if math.isfinite(f) else None})
            matches.append({"id":ident,"offset":i,"header_flags":flags,"pre_id_scalar":pre,"origin":[gx,gz],"direction":[dx,dz],"strings":strings,"body_flag":body[0],"body_words":words})
        except (ValueError,UnicodeError,struct.error):continue
    if len(matches)!=1:raise ValueError("unique native record missing "+ident)
    return matches[0]

def verify(a):
    s=verified_json(a.staged,a.stage_hash);o=verified_json(a.opened,a.open_hash)
    if s["schema"]!="plamer.e04i.meta-stage.v1" or s["fixture"]!=o["fixture"] or not o["locators_loaded"] or not o["scene_outputs_stable"] or not o["save_command_sent"] or o["warnings"] or o["save_modal"]:raise ValueError("native acceptance")
    media=root_media();level=ensure_path(media/"levels"/s["fixture"]);p=ensure_path(media/"prebuild"/s["fixture"]/"_zones.xml")
    hm,h=dds_u16(read_scene_file(level,o,"height_map.dds"))
    if h is None or hm["sample_sha256"]!=HEIGHT:raise ValueError("terrain height changed")
    data=read_scene_file(level,o,"data_for_ssl.bin");nodes={n.get("Id"):n for n in xml(p.read_bytes()).findall("Zone")}
    if set(nodes)!=set(s["zone_ids"]):raise ValueError("native ID mismatch")
    rows=[]
    for probe in s["probes"]:
        r=raw_record(data,probe["id"],probe["x"],probe["z"]);r["saved_attributes"]=nodes[probe["id"]].attrib;rows.append(r)
    by={r["id"]:r for r in rows};u=by["plamer_meta_ui_name"];b=by["plamer_meta_baseline"]
    attrs={k:v for k,v in u["saved_attributes"].items() if v==NAME_VALUE}
    baseline=b["strings"]==["","plamer_probe_name_anchor",""]
    name_verified=bool(o.get("name_edit_committed")) and baseline and len(attrs)==1 and u["strings"]==["","plamer_probe_name_anchor",NAME_VALUE]
    original=owner_scene(a,"level_central_plamer","data_for_ssl.bin")
    salvage=raw_record(original,"Salvage piles",-499.21185302734375,510.9789123535156)
    result={"schema":"plamer.e04i.meta-calibration.v1","fixture":s["fixture"],"native_locators":len(rows),"native_height_exact":True,"native_warnings":0,"ui_name_edit_committed":bool(o.get("name_edit_committed")),"ui_name_mapping_verified":name_verified,"ui_name_xml_attributes":attrs,"probes":rows,"original_salvage_record":salvage,"saved_xml_sha256":digest(p),"wall_or_circle_mapping_automatically_accepted":False,"original_islands_modified":False,"gameplay_verified":False,"limits":"Diagnostic bounded record words only; no original geometry reconstructed or applied. Compare native shape/flag response before mapping."}
    emit(a.output,result);print("PLAMER_E04I_VERIFY "+json.dumps(result,separators=(",",":"),allow_nan=False))

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--mode",choices=("stage","verify"),required=True)
    for n in ("geometry","prior","calibration","lagner-verified","snapshot","output","staged","opened"):p.add_argument("--"+n,type=Path)
    for n in ("run","stage-hash","open-hash"):p.add_argument("--"+n)
    a=p.parse_args()
    if a.mode=="stage":stage(a)
    else:verify(a)
