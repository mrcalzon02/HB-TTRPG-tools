"""E04t: isolated original mission vehicle transform integration.
Preserves original terrain/zone candidates; never installs or alters saves.
"""
import argparse,copy,json,math,re,xml.etree.ElementTree as ET
from pathlib import Path,PurePosixPath
from preserve import ensure_path,digest
from layer_scale_audit import verified_json,write_new
from named_zone_calibration import xml,owner_scene,read_scene_file
from zone_geometry_recover import hits,emit
from vehicle_record_audit import triplet,close,end_of,nearby_strings
from vehicle_piece_calibration import NATIVE,TEMPLATE_SHA,fmt,vec
from island_restore import root_media
from cargo_zone_integration import terrain_hashes
import full_zone_integration as zones

MODEL_SHA="6ce999e073b6b2b915608df0b818c8d2a4139789494da38e4b53944b36c7b509"
AUDIT_SHA="79601a8f57b6ee2a42504ba7b960881f44803880fa91fb281140540120169124"
PREVIOUS={
"central":("bd3b4933142739d637e3ae1de09728b4962ac631549e909ae750f7d7f12326e3","dc6ee5c90374591c1acb458dc1f0026dbc3b5f7ca5302a31dfcb676c62d4cc43","10b233589b10b47bb74399c68a167947192f648905122650ee9ad29d6fea6b2a",{"power1":"trailer_generator","power2":"trailer_generator"}),
"lagner":("64c4e08e1fdb63b6a173b1f616609e340bbdfd02cdbb5a82b85186294a4a1eda","ed659b7da57d2b3aedbcc60130235018d810ba92ab7331f0089a8c35a29b406c","44cfced9e42bda46c2b4af3914fb7c4d776fd837cd4a9306c35b2d243b9a7bb8",{"testtuz":"tuz_166"})}
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def valid_basis(d,u):
    return d is not None and u is not None and abs(dot(d,d)-1)<.0002 and abs(dot(u,u)-1)<.0002 and abs(dot(d,u))<.0002
def piece(x,z,half):
    if not (-half<=x<=half and -half<=z<=half):raise ValueError("outside map span")
    return str(min(3,int((x+half)*4/(2*half))))+"_"+str(min(3,int((z+half)*4/(2*half))))
def decode(b,ident,model):
    hs=hits(b,ident)
    if len(hs)!=1:raise ValueError("ambiguous mission ID "+ident)
    i=hs[0];e=end_of(ident,i)
    m=[x["value"] for x in nearby_strings(b,i,e) if x["end_from_start"]==-2]
    if m!=[model]:raise ValueError("model adjacency drift "+ident)
    org=triplet(b,e+48);d=triplet(b,e+32);u=triplet(b,e+16)
    if org is None or not valid_basis(d,u):raise ValueError("invalid transform "+ident)
    return {"id":ident,"model":model,"origin":org,"direction":d,"up":u}
def self_test():
    assert piece(-546,-348,624)=="0_0"
    assert piece(150,-193,216)=="3_0"
    assert valid_basis([1,0,0],[0,1,0]) and not valid_basis([1,0,0],[1,0,0])
    print("PLAMER_E04T_SELF_TEST_PASS")
def stage(a):
    name,count,oldcount,size,half=zones.MAPS[a.map];ss,oo,vv,expected=PREVIOUS[a.map]
    s=verified_json(a.previous/"central-zone-stage.json",ss);o=verified_json(a.previous/"central-zone-open.json",oo);v=verified_json(a.previous/"central-zone-verification.json",vv)
    model=verified_json(a.models,MODEL_SHA);audit=verified_json(a.record_audit,AUDIT_SHA)
    if not model["all_four_passed"] or not model["native_up_offsets_verified"] or not model["native_height_exact"] or model["native_warnings"] or audit["native_position_offsets"]!=[48,52,56] or audit["native_direction_offsets"]!=[32,36,40]:raise ValueError("vehicle calibration not qualified")
    prior="level_plamer_e04_full_"+a.map+"_47713417689"
    if any(r["fixture"]!=prior for r in (s,o,v)) or s["map"]!=a.map or v["native_locators"]!=count or not v["terrain_payloads_unchanged"] or v["native_warnings"]:raise ValueError("zone receipt drift")
    media=root_media();pre=ensure_path(media/"prebuild")
    if terrain_hashes(ensure_path(media/"levels"/prior),o,size)!=s["baseline_payload_hashes"]:raise ValueError("prior terrain drift")
    zp=ensure_path(pre/prior/"_zones.xml")
    if digest(zp)!=v["native_zone_source_sha256"]:raise ValueError("native zone source drift")
    t=ensure_path(pre/NATIVE/"data/1_1/Truck.xml")
    if digest(t)!=TEMPLATE_SHA:raise ValueError("native truck template drift")
    template=xml(t.read_bytes())
    if template.tag!="Truck" or template.find("Position") is None:raise ValueError("template schema")
    files={}
    for row in s["files"]:
        rel=row["relative"]
        if not (rel==prior+".xml" or rel.startswith(prior+"/")) or not all(re.fullmatch(r"[A-Za-z0-9_.-]+",x) and x not in (".","..") for x in PurePosixPath(rel).parts):raise ValueError("unsafe source path")
        p=ensure_path(a.previous/"full-zone-source"/Path(rel))
        if p.stat().st_size!=row["bytes"] or p.stat().st_size>32*1024**2 or digest(p)!=row["sha256"] or rel in files:raise ValueError("source receipt drift")
        files[rel]=p.read_bytes()
    if len(files)!=180:raise ValueError("source coverage")
    files[prior+"/_zones.xml"]=zp.read_bytes()
    data=owner_scene(a,name,"data_for_ssl.bin")
    byid={r["id"]:r for r in audit["original_mission_refs"][name]}
    records=[];tile_counts={}
    for ident,model_name in expected.items():
        r=decode(data,ident,model_name);e=byid[ident]
        if e["exact_anchor_count"]!=1 or len(e["candidates"])!=1 or not close(r["origin"],e["candidates"][0]["xyz_hypothesis"]) or not close(r["direction"],e["candidates"][0]["direction_hypothesis"]):raise ValueError("owner receipt mismatch")
        if abs(r["origin"][1])>2000:raise ValueError("invalid elevation")
        tile=piece(r["origin"][0],r["origin"][2],half);n=tile_counts.get(tile,0);tile_counts[tile]=n+1
        # Second filename and piece mapping are explicit hypotheses, verified by native compilation.
        leaf="Truck.xml" if n==0 else "Truck_"+str(n)+".xml"
        rel=prior+"/data/"+tile+"/"+leaf
        if rel in files or not any(x.startswith(prior+"/data/"+tile+"/") for x in files):raise ValueError("piece absent or occupied")
        node=copy.deepcopy(template);node.set("Id",ident);node.set("Type",model_name)
        node.set("DoLand","false");node.set("IsActive","false")
        pos=node.find("Position")
        for k,values in (("Org",r["origin"]),("Dir",r["direction"]),("Up",r["up"])):pos.set(k,fmt(values))
        files[rel]=ET.tostring(node,encoding="utf8")
        records.append({**r,"staged_path":"data/"+tile+"/"+leaf,"nontransform_properties_recovered":False})
    if not re.fullmatch(r"[0-9]{5,15}",a.run):raise ValueError("run identity")
    fixture="level_plamer_e04_full_"+a.map+"_"+a.run
    if (pre/fixture).exists() or (pre/(fixture+".xml")).exists() or (media/"levels"/fixture).exists():raise FileExistsError("new fixture exists")
    work=a.output.parent/"mission-vehicle-source";work.mkdir(exist_ok=False);entries=[]
    for rel,b in sorted(files.items()):
        dest=fixture+rel[len(prior):];entries.append({"relative":dest,**write_new(work/Path(dest),b)})
    (pre/fixture).mkdir(exist_ok=False)
    for f in sorted(entries,key=lambda f:f["relative"]==fixture+".xml"):
        rel=f["relative"]
        if write_new(pre/Path(rel),(work/Path(rel)).read_bytes())["sha256"]!=f["sha256"]:raise ValueError("source readback")
    # Keep the established E04j verification contract, including every original zone record.
    out={**s,"fixture":fixture,"prior_fixture":prior,"files":entries,"source_files":len(entries),"mission_vehicles":records,"native_ready":True,"piece_assignment_hypothesis":True,"vehicle_flags_recovered":False,"config_changes_applied":False,"original_islands_modified":False}
    emit(a.output,out);print("PLAMER_E04T_STAGE "+json.dumps({k:out[k] for k in ("map","fixture","source_files","mission_vehicles","piece_assignment_hypothesis","vehicle_flags_recovered")},separators=(",",":")))
def verify(a):
    s=verified_json(a.staged,a.stage_hash);o=verified_json(a.opened,a.open_hash)
    zone_out=a.output.parent/"zone-reverification.json"
    za=copy.copy(a);za.output=zone_out
    zones.verify(za)
    z=json.loads(zone_out.read_text(encoding="utf8"))
    media=root_media();folder=ensure_path(media/"prebuild"/s["fixture"]);level=ensure_path(media/"levels"/s["fixture"])
    data=read_scene_file(level,o,"data_for_ssl.bin");nodes={}
    paths=list(folder.glob("data/*/*.xml"))
    if len(paths)>1000:raise ValueError("source bounds")
    for p in paths:
        ensure_path(p)
        if p.stat().st_size>2*1024**2:continue
        try:n=xml(p.read_bytes())
        except (ValueError,ET.ParseError,UnicodeError):continue
        for t in n.iter("Truck"):
            ident=t.get("Id")
            if ident in nodes:raise ValueError("duplicate vehicle "+str(ident))
            nodes[ident]=(t,p.relative_to(folder).as_posix())
    expected={v["id"] for v in s["mission_vehicles"]}
    if set(nodes)!=expected:raise ValueError("native vehicle set mismatch: "+str(sorted(str(x) for x in nodes)))
    results=[]
    for r in s["mission_vehicles"]:
        n,path=nodes[r["id"]];p=n.find("Position")
        if p is None or n.get("Type")!=r["model"]:raise ValueError("native source identity")
        source={"origin":vec(p.get("Org")),"direction":vec(p.get("Dir","(1; 0; 0)")),"up":vec(p.get("Up","(0; 1; 0)"))}
        actual=decode(data,r["id"],r["model"])
        if any(not close(actual[k],r[k]) or not close(source[k],r[k]) for k in ("origin","direction","up")):raise ValueError("original vehicle transform mismatch "+r["id"])
        results.append({**actual,"saved_path":path,"source_and_compiled_transform_verified":True})
    out={"schema":"plamer.e04t.mission-vehicle-integration.v1","map":a.map,"fixture":s["fixture"],"native_vehicles":results,"native_locators":z["native_locators"],"zone_reverification_sha256":digest(zone_out),"terrain_payloads_unchanged":z["terrain_payloads_unchanged"],"native_warnings":0,"owner_vehicle_transforms_applied":True,"vehicle_flags_recovered":False,"gameplay_verified":False,"config_changes_applied":False,"original_islands_modified":False}
    emit(a.output,out);print("PLAMER_E04T_VERIFY "+json.dumps(out,separators=(",",":")))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true");p.add_argument("--mode",choices=("stage","verify"));p.add_argument("--map",choices=tuple(PREVIOUS))
    for n in ("previous","models","record-audit","snapshot","output","staged","opened"):p.add_argument("--"+n,type=Path)
    for n in ("run","stage-hash","open-hash"):p.add_argument("--"+n)
    a=p.parse_args()
    if a.self_test:self_test()
    elif a.mode=="stage":stage(a)
    elif a.mode=="verify":verify(a)
    else:p.error("mode required")
