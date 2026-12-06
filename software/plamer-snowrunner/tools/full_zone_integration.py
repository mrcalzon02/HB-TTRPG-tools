"""E04j: restore all original locators, using measured native shape and UiName semantics."""
import argparse,copy,json,math,re,struct,xml.etree.ElementTree as ET
from pathlib import Path
from cargo_zone_integration import (
    qualify_mapping,test_calibration,decode_maps,safe_rectangle,element,terrain_hashes,
    XML_SHA,CENTRAL,CENTRAL_STAGE,CENTRAL_OPEN,CENTRAL_MEASURE,FIELDS,parse
)
from lagner_zone_integration import BASE,STAGE,OPEN,RESPONSE,CENTRAL_VERIFY
from zone_metadata_calibration import raw_record,LAGNER_VERIFY,NAME_VALUE
from preserve import ensure_path,digest
from layer_scale_audit import verified_json,write_new
from named_zone_calibration import xml,pair,owner_scene,read_scene_file
from zone_geometry_recover import hits,emit
from island_restore import root_media
from mud_recovery import read_files,native_outputs

META_SHA="688c19bf70a3c15e0805ac9c6085bcc31ab337af883a1674d0dde4ccc4a14ecb"
MAPS={"central":("level_central_plamer",52,44,2497,624),"lagner":("lagnerbay",36,33,865,216)}
def words(row):return {w["offset"]:w for w in row["body_words"]}
def close(a,b):
    return a is not None and b is not None and math.isfinite(a) and math.isfinite(b) and abs(a-b)<=.0002
def qualify_meta(path):
    m=verified_json(path,META_SHA)
    if m["fixture"]!="level_plamer_e04_meta_47712983047" or m["native_locators"]!=8 or not m["native_height_exact"] or m["native_warnings"] or not m["ui_name_mapping_verified"] or m["ui_name_xml_attributes"]!={"UiName":NAME_VALUE}:raise ValueError("metadata calibration not qualified")
    by={r["id"].removeprefix("plamer_meta_"):r for r in m["probes"]}
    if by["ui_name"]["strings"]!=["","plamer_probe_name_anchor",NAME_VALUE] or by["baseline"]["strings"]!=["","plamer_probe_name_anchor",""]:raise ValueError("UiName native mapping drift")
    expected={"rectangle":(0,0,120,11,26),"wall_rectangle":(0,1,120,11,26),"circle":(1,0,120,None,26),"wall_circle":(1,1,120,None,26),"wall_rectangle_b":(0,1,81,13,17),"circle_b":(1,0,81,None,17)}
    for k,(shape,wall,diam,width,height) in expected.items():
        r=by[k];w=words(r);a=r["saved_attributes"]
        if r["header_flags"]!=shape or w[29]["uint32"]!=wall or w[33]["float32"]!=diam or w[1]["float32"]!=height or a["ShapeType"]!=str(shape) or a["IsWall"]!=("true" if wall else "false"):raise ValueError("native shape mapping drift")
        if (shape==1 and w[37]["uint32"]!=2) or (shape==0 and w[37]["float32"]!=width):raise ValueError("native shape payload drift")
    return m
def receipt_baseline(a):
    if a.map=="central":
        p=verified_json(a.previous,CENTRAL_VERIFY)
        if p["fixture"]!="level_plamer_e04_cargo_47710597842" or p["native_locators"]!=44:raise ValueError("Central previous receipt")
        s=verified_json(a.baseline/"snow-stage.json",CENTRAL_STAGE);o=verified_json(a.baseline/"snow-open.json",CENTRAL_OPEN);q=verified_json(a.baseline/"snow-measurement.json",CENTRAL_MEASURE)
        if any(v["fixture"]!=CENTRAL for v in (s,o,q)) or not o["scene_outputs_stable"] or q["height"]["max_abs_error"]!=1:raise ValueError("Central baseline")
        hashes=terrain_hashes(ensure_path(root_media()/"levels"/CENTRAL),o)
        folder=a.baseline/"snow-source"
    else:
        p=verified_json(a.previous,LAGNER_VERIFY)
        if p["fixture"]!="level_plamer_e04_lagner_47711889282" or p["native_locators"]!=33:raise ValueError("Lagner previous receipt")
        s=verified_json(a.baseline/"mud-stage.json",STAGE);o=verified_json(a.baseline/"mud-open.json",OPEN);q=verified_json(a.baseline/"mud-response.json",RESPONSE)
        if any(v["fixture"]!=BASE for v in (s,o,q)) or not q["candidate_qualified"] or q["improved_samples"]!=17685:raise ValueError("Lagner baseline")
        _,_,_,hashes=native_outputs(s,o,865)
        folder=a.baseline/"mud-source"
    if hashes!=q["payload_hashes"] or not p["terrain_payloads_unchanged"]:raise ValueError("terrain baseline drift")
    return p,*read_files(s,folder),hashes
def make_circle(template,r,raw):
    w=words(raw)
    if raw["header_flags"]!=1 or raw["pre_id_scalar"]!=-1 or raw["strings"]!=["","",""] or raw["body_flag"]!=1 or w[29]["uint32"]!=0 or w[37]["uint32"]!=2:raise ValueError("unqualified original circle")
    if r["id"]!="Salvage piles" or w[33]["float32"]!=120 or w[1]["float32"]!=26 or w[5]["float32"]!=10.75:raise ValueError("original circle calibration drift")
    # Width and rounding are not in this circular record. Leave template
    # defaults in the ignored XML fields, not decoded as original dimensions.
    n=copy.deepcopy(template);n.set("Id",r["id"]);n.set("ShapeType","1");n.set("IsWall","false")
    from cargo_zone_integration import format_float
    for name,vals in (("Org",raw["origin"]),("Dir",raw["direction"]),("Color",[w[i]["float32"] for i in (13,17,21,25)])):
        n.set(name,"("+"; ".join(format_float(x) for x in vals)+")")
    for name,i in (("Height",1),("BorderThickness",5),("BorderScrollSpeed",9),("LengthDiameter",33)):n.set(name,format_float(w[i]["float32"]))
    n.set("IsVisibleOnMinimap","true")
    return n
def stage(a):
    if not re.fullmatch(r"[0-9]{5,15}",a.run):raise ValueError("run identity")
    name,total,oldcount,size,half=MAPS[a.map]
    m=qualify_meta(a.meta);qualify_mapping(a.flags)
    calibrated=test_calibration(a);_,decoded=decode_maps(a,calibrated)
    d=decoded[name]
    if d["configured"]!=total or d["decoded"]!=total or d["unresolved"] or d["eligible_rectangles"]!=oldcount:raise ValueError("original coverage drift")
    previous,prior,files,hashes=receipt_baseline(a)
    if set(previous["zone_ids"])!={r["id"] for r in d["records"] if r["eligible_for_rectangular_import"]}:raise ValueError("previous locator set drift")
    if any("zone" in Path(f).name.lower() for f in files):raise ValueError("expected empty zone scaffold")
    media=root_media();pre=ensure_path(media/"prebuild");t=ensure_path(pre/"level_plamer_e04_grid_47694892310"/"_zones.xml")
    if digest(t)!=XML_SHA:raise ValueError("native template drift")
    template=xml(t.read_bytes())[0];root=ET.Element("Zones");rows=[]
    original=owner_scene(a,name,"data_for_ssl.bin")
    for r in sorted(d["records"],key=lambda v:v["offset"]):
        if r["id"]=="Salvage piles" and a.map=="central":
            raw=raw_record(original,r["id"],r["geometry"]["x"],r["geometry"]["z"])
            if raw!=m["original_salvage_record"]:raise ValueError("original circle receipt drift")
            n=make_circle(template,r,raw);rows.append({"id":r["id"],"kind":"circle","raw":raw})
        else:
            tmp=copy.deepcopy(r);tmp["strings"][2]=""
            if safe_rectangle(tmp,calibrated,half) is not None:raise ValueError("unqualified rectangle "+r["id"])
            if not re.fullmatch(r"[A-Za-z0-9_ .'-]{0,120}",r["strings"][2]):raise ValueError("unsupported UiName string")
            n=element(template,r)
            if r["strings"][2]:n.set("UiName",r["strings"][2])
            rows.append({"id":r["id"],"kind":"rectangle","record":r})
        root.append(n)
    if len(rows)!=total:raise ValueError("incomplete locator set")
    fixture="level_plamer_e04_full_"+a.map+"_"+a.run
    if (pre/fixture).exists() or (pre/(fixture+".xml")).exists() or (media/"levels"/fixture).exists():raise FileExistsError("new fixture exists")
    work=a.output.parent/"full-zone-source";work.mkdir(exist_ok=False);entries=[]
    for rel,b in sorted(files.items()):
        dest=fixture+rel[len(prior):];entries.append({"relative":dest,**write_new(work/Path(dest),b)})
    dest=fixture+"/_zones.xml";entries.append({"relative":dest,**write_new(work/Path(dest),ET.tostring(root,encoding="utf8"))})
    if len(entries)!=180:raise ValueError("incomplete source")
    (pre/fixture).mkdir(exist_ok=False)
    for f in sorted(entries,key=lambda f:f["relative"]==fixture+".xml"):
        rel=f["relative"]
        if write_new(pre/Path(rel),(work/Path(rel)).read_bytes())["sha256"]!=f["sha256"]:raise ValueError("native source readback")
    r={"schema":"plamer.e04j.full-zone-stage.v1","map":a.map,"fixture":fixture,"prior_fixture":prior,"zone_ids":sorted(v["id"] for v in rows),"zones":rows,"source_files":len(entries),"files":entries,"baseline_payload_hashes":hashes,"previous_native_count":oldcount,"previous_config_candidate":previous["config_candidate"],"config_changes_applied":False,"original_islands_modified":False}
    emit(a.output,r);print("PLAMER_E04J_STAGE "+json.dumps({k:v for k,v in r.items() if k not in ("zones","files")},separators=(",",":")))
def verify(a):
    s=verified_json(a.staged,a.stage_hash);o=verified_json(a.opened,a.open_hash)
    _,total,oldcount,size,_=MAPS[a.map]
    if s["schema"]!="plamer.e04j.full-zone-stage.v1" or s["map"]!=a.map or s["fixture"]!=o["fixture"] or len(s["zone_ids"])!=total or s["previous_native_count"]!=oldcount or not o["locators_loaded"] or not o["scene_outputs_stable"] or not o["save_command_sent"] or o["warnings"] or o["save_modal"]:raise ValueError("native acceptance")
    media=root_media();pre=ensure_path(media/"prebuild"/s["fixture"]);level=ensure_path(media/"levels"/s["fixture"])
    if terrain_hashes(level,o,size)!=s["baseline_payload_hashes"]:raise ValueError("terrain payload drift")
    p=ensure_path(pre/"_zones.xml");t=xml(p.read_bytes());nodes={n.get("Id"):n for n in t.findall("Zone")}
    if len(nodes)!=len(t) or set(nodes)!=set(s["zone_ids"]):raise ValueError("saved native locator set drift")
    data=read_scene_file(level,o,"data_for_ssl.bin");results=[]
    for row in s["zones"]:
        ident=row["id"];n=nodes[ident]
        if row["kind"]=="circle":
            r=row["raw"];v=raw_record(data,ident,*r["origin"]);w0=words(r);w1=words(v)
            if any(v[k]!=r[k] for k in ("header_flags","body_flag","strings","pre_id_scalar")) or any(not close(x,y) for k in ("origin","direction") for x,y in zip(v[k],r[k])):raise ValueError("circle header/transform drift")
            # The word at 41 belongs to following data, not the circle payload.
            if any(w0[i]["uint32"]!=w1[i]["uint32"] for i in (29,37)) or any(not close(w0[i]["float32"],w1[i]["float32"]) for i in (1,5,9,13,17,21,25,33)):raise ValueError("circle payload drift")
            if n.get("ShapeType")!="1" or n.get("IsWall")!="false" or any(not close(float(n.get(k)),w0[i]["float32"]) for k,i in (("Height",1),("LengthDiameter",33),("BorderThickness",5),("BorderScrollSpeed",9))) or any(not close(x,y) for k,f in (("Org","origin"),("Dir","direction")) for x,y in zip(pair(n.get(k,"(1; 0)")),r[f])):raise ValueError("saved circle geometry drift")
            results.append({"id":ident,"kind":"circle","diameter":w0[33]["float32"],"height":w0[1]["float32"],"border":w0[5]["float32"],"compiled_payload_verified":True})
        else:
            r=row["record"];g=r["geometry"];c=[]
            for i in hits(data,ident):
                try:v=parse(data,ident,i)
                except (ValueError,UnicodeError,struct.error):continue
                if v["shape"]==0 and v["record_type"]==r["record_type"] and all(close(v["geometry"][k],g[k]) for k in FIELDS):c.append(v)
            if len(c)!=1:raise ValueError("compiled transform "+ident)
            v=c[0]
            if any(v[k]!=r[k] for k in ("record_type","header_flags","body_flag","strings","shape")) or any(not close(v[k],r[k]) for k in ("pre_id_scalar","border","scroll","rounding")) or any(not close(x,y) for x,y in zip(v["color"],r["color"])):raise ValueError("compiled metadata "+ident)
            actual=(*pair(n.get("Org")),*pair(n.get("Dir","(1; 0)")),float(n.get("Height")),float(n.get("LengthDiameter")),float(n.get("Width")))
            if any(not close(x,g[k]) for x,k in zip(actual,FIELDS)) or n.get("UiName","")!=r["strings"][2]:raise ValueError("saved native geometry/name "+ident)
            results.append({"id":ident,"kind":"rectangle","ui_name_verified":True,"max_compiled_geometry_error":max(abs(v["geometry"][k]-g[k]) for k in FIELDS)})
    r={"schema":"plamer.e04j.full-zone-verify.v1","map":a.map,"fixture":s["fixture"],"native_locators":len(results),"previous_native_count":oldcount,"zone_ids":sorted(nodes),"geometry_verified":results,"native_zone_source_sha256":digest(p),"terrain_payloads_unchanged":True,"native_warnings":0,"original_islands_modified":False,"gameplay_verified":False,"config_changes_applied":False,"status":"all-original-configured-locators-native-verified"}
    emit(a.output,r);print("PLAMER_E04J_VERIFY "+json.dumps(r,separators=(",",":")))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--mode",choices=("stage","verify"),required=True);p.add_argument("--map",choices=tuple(MAPS),required=True)
    for n in ("calibration","geometry","flags","meta","snapshot","audit","baseline","previous","output","staged","opened"):p.add_argument("--"+n,type=Path)
    for n in ("run","stage-hash","open-hash"):p.add_argument("--"+n)
    a=p.parse_args()
    if a.mode=="stage":stage(a)
    else:verify(a)
