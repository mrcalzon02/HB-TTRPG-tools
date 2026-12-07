"""Standalone flat native-editor A/B logistics fixture; no live game/save writes."""
import argparse,copy,json,re,struct,xml.etree.ElementTree as ET
from pathlib import Path
from preserve import ensure_path,digest
from layer_scale_audit import verified_json,write_new
from mask_channel_calibration import PRIOR,PRIOR_SHA,CAL_SHA
from mud_recovery import read_files
from tiled_fixture_stage import height_tile
from named_zone_calibration import xml,pair,read_scene_file
from cargo_zone_integration import parse,FIELDS
from zone_geometry_recover import emit,hits
from vehicle_piece_calibration import NATIVE,TEMPLATE_SHA,fmt,vec
from central_vehicle_fragment_audit import parse_records
from compiled_calibration import dds_u16
from island_restore import root_media
from vehicle_record_audit import close,triplet,end_of
from logistics_recovery import relationship
HEIGHT=16384
def geometry(n):
    x,z=pair(n.get("Org"));dx,dz=pair(n.get("Dir","(1; 0)"))
    return dict(x=x,z=z,dx=dx,dz=dz,height=float(n.get("Height")),length=float(n.get("LengthDiameter")),width=float(n.get("Width")))
def translated(n,ident,dx,dz):
    n=copy.deepcopy(n);g=geometry(n)
    n.set("Id",ident);n.set("Org",fmt((g["x"]+dx,g["z"]+dz)));n.set("UiName","Lab "+ident.replace("_"," "));n.set("IsVisibleOnMinimap","true")
    return n
def self_test():
    n=ET.fromstring('<Zone Id="a" Org="(1; 2)" Dir="(1; 0)" Height="2" LengthDiameter="10" Width="8"/>')
    assert geometry(translated(n,"b",4,5))["x"]==5 and geometry(n)["x"]==1
    t=translated(n,"b",20,0)
    r=relationship({"geometry":geometry(n)},{"geometry":geometry(t)})
    assert abs(r["center_distance_m"]-20)<1e-9 and abs(r["separating_axis_gap_m"]-10)<1e-9
    assert t.get("UiName")!=t.get("Id")
    print("PLAMER_E08B_SELF_TEST_PASS")
def stage(a):
    s=verified_json(a.prior/"tile-stage.json",PRIOR_SHA);c=verified_json(a.calibration,CAL_SHA)
    if s["fixture"]!=PRIOR or not c["compiled_equivalence_verified"]:raise ValueError("baseline proof")
    media=root_media();pre=ensure_path(media/"prebuild")
    z=ensure_path(pre/"level_plamer_e04_full_lagner_47713417689"/"_zones.xml")
    if digest(z)!="ac959c3152ae8b01380a32f6304f6498a807712a440e5ec6688ffb5eef825128":raise ValueError("zone source drift")
    original={n.get("Id"):n for n in xml(z.read_bytes()).findall("Zone")}
    facility,platform,store=(original[k] for k in ("Lumber barn","lumber_2","Trailer store"))
    q=verified_json(a.port/"port-arrival-audit.json","d9d241565bfbb3987a78e9a8aec05b15e540b2c5cc151af47f9258692f64fd55")
    if not q["port"]["inverse_semantic_proof"]:raise ValueError("config proof")
    config=verified_json(a.port/"port-experiment"/"lagnerbay"/"zone_settings.json","dfeb393d7280b92ab48eabdfe13bffba9ef73f6934f025bb58424d759af73512")
    value=config["SslValue"];rows={r["name"]:r for r in value["zoneDesc"]}
    if rows["Lumber barn"]["props"]["ZonePropertyCargoLoading"]["platformId"]!="lumber_2" or rows["lumber_2"]["props"]!={"ZonePropertyManualLoading":{}}:raise ValueError("repair schema")
    prior,files=read_files(s,a.prior/"tiled-source")
    if len(files)!=179:raise ValueError("scaffold drift")
    for rel,b in list(files.items()):
        if rel.endswith("/_height.dds") or rel.endswith("/_height_source.png"):
            w,h,_=height_tile(b);files[rel]=b[:128]+struct.pack("<f",HEIGHT/65535)*(w*h)
    root=ET.Element("Zones");newrows=[];pairs=[]
    for lane,x in (("control",-40),("repair",40)):
        g=geometry(facility);dx=x-g["x"];dz=-26-g["z"]
        fa=lane+"_lumber";pl=lane+"_platform";n1=translated(facility,fa,dx,dz);n2=translated(platform,pl,dx,dz);root.extend((n1,n2))
        r1=copy.deepcopy(rows["Lumber barn"]);r1["name"]=fa;r1["props"]["ZonePropertyCargoLoading"]["platformId"]=pl
        r2=copy.deepcopy(rows["lumber_2"]);r2["name"]=pl
        if lane=="control":r2["props"]={}
        newrows.extend((r1,r2));pairs.append(dict(lane=lane,facility=fa,platform=pl,geometry=relationship({"geometry":geometry(n1)},{"geometry":geometry(n2)}),manual_loading_enabled=lane=="repair"))
    g=geometry(store);n=translated(store,"trailer_test",-g["x"],38-g["z"]);root.append(n)
    r=copy.deepcopy(rows["Trailer store"]);r["name"]="trailer_test";newrows.append(r)
    files[prior+"/_zones.xml"]=ET.tostring(root,encoding="utf-8")
    p=ensure_path(pre/NATIVE/"data/1_1/Truck.xml")
    if digest(p)!=TEMPLATE_SHA:raise ValueError("truck template drift")
    template=xml(p.read_bytes());vehicles=[]
    for ident,model,org,tile,active in (("lab_truck","international_fleetstar_f2070a",(-15,30,20),"1_2",True),("lab_trailer","trailer_generator",(15,30,20),"2_2",False)):
        n=copy.deepcopy(template);n.set("Id",ident);n.set("Type",model);n.set("IsActive",str(active).lower());n.set("IsLocked","false");n.set("DoLand","true")
        pos=n.find("Position");pos.set("Org",fmt(org));pos.set("Dir","(1; 0; 0)");pos.set("Up","(0; 1; 0)")
        rel=prior+"/data/"+tile+"/Truck.xml"
        if rel in files or not any(k.startswith(prior+"/data/"+tile+"/") for k in files):raise ValueError("truck piece")
        files[rel]=ET.tostring(n,encoding="utf-8");vehicles.append(dict(id=ident,model=model,origin=org,active=active))
    if not re.fullmatch(r"[0-9]{5,15}",a.run):raise ValueError("run")
    fixture="level_plamer_e08_lab_"+a.run
    if any(x.exists() for x in (pre/fixture,pre/(fixture+".xml"),media/"levels"/fixture)):raise FileExistsError("lab collision")
    config["SslValue"]={"name":"~#@%$\x60*"+fixture+"~#@%$\x60*","zoneDesc":newrows,"isEnableDevMenu":True}
    raw=(json.dumps(config,indent=2,ensure_ascii=False)+"\n").encode()
    work=a.output.parent/"lab-source";work.mkdir(exist_ok=False);entries=[]
    for rel,b in sorted(files.items()):
        dst=fixture+rel[len(prior):];entries.append(dict(relative=dst,**write_new(work/Path(dst),b)))
    for f in sorted(entries,key=lambda v:v["relative"]==fixture+".xml"):
        rel=f["relative"];write_new(pre/Path(rel),(work/Path(rel)).read_bytes())
    level=media/"levels"/fixture;level.mkdir(exist_ok=False);cfg=write_new(level/"zone_settings.json",raw);write_new(work/"zone_settings.json",raw)
    out=dict(schema="plamer.e08b.editor-lab-stage.v1",fixture=fixture,zone_ids=[n.get("Id") for n in root],zones={n.get("Id"):geometry(n) for n in root},vehicles=vehicles,pairs=pairs,flat_source_uint16=HEIGHT,config_sha256=cfg["sha256"],files=entries,gameplay_verified=False)
    emit(a.output,out);print("PLAMER_E08B_STAGE "+json.dumps({k:v for k,v in out.items() if k!="files"},separators=(",",":")))
def verify(a):
    s=verified_json(a.staged,a.stage_hash);o=verified_json(a.opened,a.open_hash)
    if s["fixture"]!=o["fixture"] or not o["locators_loaded"] or not o["save_command_sent"] or not o["scene_outputs_stable"] or o["warnings"] or o["save_modal"]:raise ValueError("editor acceptance")
    media=root_media();level=ensure_path(media/"levels"/s["fixture"]);pre=ensure_path(media/"prebuild"/s["fixture"])
    data=read_scene_file(level,o,"data_for_ssl.bin");hm,h=dds_u16(read_scene_file(level,o,"height_map.dds"))
    if h is None or max(h)-min(h)>1 or abs(h[0]-HEIGHT)>1:raise ValueError("compiled flat surface drift")
    results=[]
    for ident,expected in s["zones"].items():
        offsets=hits(data,ident)
        if len(offsets)!=1:raise ValueError("zone identity")
        g=parse(data,ident,offsets[0])["geometry"]
        if any(abs(g[k]-expected[k])>.0002 for k in FIELDS):raise ValueError("geometry drift")
        results.append(ident)
    nodes={}
    for f in pre.glob("data/*/Truck.xml"):
        _,ns=parse_records(f.read_bytes())
        for n in ns:
            if n.get("Id") in nodes:raise ValueError("duplicate truck")
            nodes[n.get("Id")]=n
    vehicles=[]
    for v in s["vehicles"]:
        n=nodes[v["id"]];org=vec(n.find("Position").get("Org"))
        if n.get("Type")!=v["model"] or n.get("IsActive")!=str(v["active"]).lower() or n.get("DoLand")!="true":raise ValueError("operating flags drift")
        offs=hits(data,v["id"])
        if len(offs)!=1 or triplet(data,end_of(v["id"],offs[0])+48) is None or not close(org,triplet(data,end_of(v["id"],offs[0])+48)):raise ValueError("compiled truck position")
        if abs(org[0]-v["origin"][0])>.001 or abs(org[2]-v["origin"][2])>.001:raise ValueError("grounding horizontal drift")
        vehicles.append(dict(id=v["id"],active=v["active"],grounded_origin=org,source_compiled_equal=True))
    cfg=json.loads(ensure_path(level/"zone_settings.json").read_bytes());rows={r["name"]:r for r in cfg["SslValue"]["zoneDesc"]}
    if set(rows)!=set(results):raise ValueError("config locator mismatch")
    for p in s["pairs"]:
        if rows[p["facility"]]["props"]["ZonePropertyCargoLoading"]["platformId"]!=p["platform"] or ("ZonePropertyManualLoading" in rows[p["platform"]]["props"])!=p["manual_loading_enabled"]:raise ValueError("A/B setting drift")
    out=dict(schema="plamer.e08b.editor-lab-verification.v1",fixture=s["fixture"],flat_height_range=[min(h),max(h)],verified_locators=results,vehicles=vehicles,configuration_ab_verified=True,pc_pack=o.get("pc_pack"),native_warnings=len(o["warnings"]),gameplay_verified=False)
    emit(a.output,out);print("PLAMER_E08B_VERIFY "+json.dumps(out,separators=(",",":")))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true");p.add_argument("--mode",choices=("stage","verify"))
    for k in ("prior","calibration","port","output","staged","opened"):p.add_argument("--"+k,type=Path)
    for k in ("run","stage-hash","open-hash"):p.add_argument("--"+k)
    a=p.parse_args()
    if a.self_test:self_test()
    elif a.mode=="stage":stage(a)
    elif a.mode=="verify":verify(a)
    else:p.error("mode required")
