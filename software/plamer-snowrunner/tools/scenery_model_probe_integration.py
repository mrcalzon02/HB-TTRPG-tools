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
from original_vehicle_inventory import scan,catalog
from central_vehicle_fragment_audit import parse_records
INVENTORY_SHA="8412009afba22df6eb26e8523c5ba60df8b328a4d78a7fb3f004699efafb023e"
FLAGS_SHA="df6f6f428d6b34149b66cdaf15ddc6097045e74578194bf1a25e4f83c72776f5"
COUNTS={"central":8,"lagner":10}

import struct,zipfile
from reference_audit import game_locations,EXPECTED,open_archive
from scenery_asset_inventory import tokens
PROBE_POSES=((-43.125,24.25,-39.75),(31.625,37.5,-21.875),(-18.375,42.75,49.625),(57.25,52.125,33.375))
PROBE_DIRS=((1,0,0),(0,0,1),(-.6,0,.8),(.8,0,-.6))
PROBE_PIECES=("1_1","2_1","1_2","2_2")
def owner_asset_names(a,mapname):
    rel="subscription/"+mapname+".pak";p=ensure_path(a.snapshot/"originals"/Path(rel))
    if digest(p)!=EXPECTED[rel]:raise ValueError("owner archive drift")
    names=set()
    with open_archive(p) as z:
        for item in z.infolist():
            if not item.filename.replace("\\","/").startswith("[scene]/") or item.file_size>32*1024**2 or item.flag_bits&1 or item.is_dir():continue
            b=z.read(item)
            for _,v,_ in tokens(b):names.add(v.lower())
    return names
def asset_identity(n):
    # XML values are not paths and must not be restricted to filename syntax.
    # Brand and Name are preserved verbatim from the installed stock specimen.
    brand=n.get("Brand","");name=n.get("Name","")
    if not (brand or name) or any(len(v)>240 or any(ord(c)<32 for c in v) for v in (brand,name)):return None
    return (brand,name)
def stock_models(a,mapname):
    import collections
    originals=owner_asset_names(a,mapname)
    games=list(game_locations())
    if len(games)!=1 or games[0][1]!="26218478":raise ValueError("game build")
    p=ensure_path(games[0][0]/"preload"/"paks"/"client"/"editor.pak")
    found={};controls={};counts=collections.Counter();examples=[]
    with zipfile.ZipFile(p) as z:
        entries=[i for i in z.infolist() if i.filename.replace(chr(92),"/").lower().startswith("[prebuild]/") and i.filename.lower().endswith(".xml") and 0<i.file_size<=2*1024**2 and not i.flag_bits&1]
        counts["eligible_xml_files"]=len(entries)
        if len(entries)>5000:raise ValueError("stock source count")
        # Prefer confirmed nonempty stock model subgroups, then root references.
        for item in sorted(entries,key=lambda i:(not bool(re.search(r"/model[^/]*\.xml$",i.filename.replace(chr(92),"/"),re.I)),i.filename)):
            try:r=xml(z.read(item))
            except (ValueError,ET.ParseError,UnicodeError):counts["xml_parse_errors"]+=1;continue
            for n in r.iter("Model"):
                counts["model_elements"]+=1
                pos=n.find("Position");ident=asset_identity(n)
                if len(examples)<8:examples.append({"member":item.filename,"attrs":dict(n.attrib),"position":dict(pos.attrib) if pos is not None else None,"children":[c.tag for c in n]})
                if ident is None:counts["missing_or_invalid_identity"]+=1;continue
                if pos is None or len(n)!=1:counts["complex_or_missing_position"]+=1;continue
                try:vec(pos.get("Org"))
                except ValueError:counts["invalid_position"]+=1;continue
                counts["eligible_models"]+=1
                key=tuple(v.casefold() for v in ident)
                matched=any(v and v.lower() in originals for v in ident)
                if matched:found.setdefault(key,(item.filename,copy.deepcopy(n),True))
                elif len(controls)<64:controls.setdefault(key,(item.filename,copy.deepcopy(n),False))
    selected=list(found.values())[:4]
    selected.extend(v for k,v in controls.items() if k not in found and len(selected)<4)
    print("PLAMER_E06D_MODEL_SELECTION "+json.dumps({"original_token_count":len(originals),"stock_original_matches":len(found),"counts":dict(counts),"examples":examples,"selected":[{"name":n.get("Name"),"brand":n.get("Brand"),"source":m,"exact_original_token":verified} for m,n,verified in selected]},separators=(",",":")))
    if len(selected)!=4:raise ValueError("fewer than four valid stock model specimens")
    return selected
def parse_models(b):
    if len(b)>2*1024**2 or re.search(br"<!\s*(DOCTYPE|ENTITY)",b.replace(b"\0",b""),re.I):raise ValueError("unsafe model XML")
    try:r=xml(b)
    except ET.ParseError:
        r=ET.fromstring(b"<ModelFragments>"+b+b"</ModelFragments>")
        if (r.text or "").strip() or any(n.tag!="Model" or (n.tail or "").strip() for n in r):raise ValueError("model fragments")
    return list(r.iter("Model"))
def model_probe_files(a,name,prior,files):
    records=[]
    for (member,n,original_token),org,d,tile in zip(stock_models(a,name),PROBE_POSES,PROBE_DIRS,PROBE_PIECES):
        rel=prior+"/data/"+tile+"/Model.xml"
        if rel in files or not any(x.startswith(prior+"/data/"+tile+"/") for x in files):raise ValueError("model piece absent or occupied")
        pos=n.find("Position");pos.set("Org",fmt(org));pos.set("Dir",fmt(d));pos.set("Up","(0; 1; 0)")
        files[rel]=ET.tostring(n,encoding="utf-8")
        records.append({"name":n.get("Name"),"brand":n.get("Brand"),"stock_member":member,"exact_original_token":original_token,"requested_origin":org,"requested_direction":d,"staged_path":"data/"+tile+"/Model.xml","original_placement_verified":False})
    return records
def candidate_offsets(data,name,values):
    # Exact NUL terminated model string, then search a bounded +/- 256 byte
    # window for a contiguous 3-float vector. Retain all possible offsets.
    b=name.encode("utf-8")+b"\0";out=set();at=0;count=0
    while True:
        i=data.find(b,at)
        if i<0:break
        at=i+len(b);count+=1
        if count>10000:raise ValueError("model occurrence cap")
        for j in range(max(0,i-256),min(len(data)-11,i+len(b)+256)):
            v=struct.unpack_from("<3f",data,j)
            if all(math.isfinite(x) for x in v) and close(v,values):out.add(j-i-len(b))
    return count,sorted(out)
def verify_models(a,s,o,folder,level):
    records=[]
    for p in folder.rglob("*.xml"):
        if "model" not in p.name.lower():continue
        ensure_path(p)
        for n in parse_models(p.read_bytes()):
            pos=n.find("Position")
            if pos is None:raise ValueError("model position absent")
            records.append({"name":n.get("Name"),"brand":n.get("Brand"),"origin":vec(pos.get("Org")),"direction":vec(pos.get("Dir","(1; 0; 0)")),"path":p.relative_to(folder).as_posix()})
    result=[]
    for q in s["scenery_probes"]:
        found=[r for r in records if r["name"]==q["name"] and r["brand"]==q["brand"] and close(r["origin"],q["requested_origin"]) and close(r["direction"],q["requested_direction"])]
        result.append({"name":q["name"],"saved_matches":len(found),"source_verified":len(found)==1,"saved_path":found[0]["path"] if len(found)==1 else None})
    layouts={}
    for f in o["compiled_files"]:
        member=f["relative"]
        if not member.lower().endswith((".bin",".stg")) or f["bytes"]>32*1024**2:continue
        data=read_scene_file(level,o,member)
        rows=[]
        for q in s["scenery_probes"]:
            n,offs=candidate_offsets(data,q["name"] or q["brand"],q["requested_origin"])
            rows.append({"name":q["name"],"occurrences":n,"origin_offsets":offs})
        common=sorted(set.intersection(*(set(x["origin_offsets"]) for x in rows)))
        # A native model may compile to a numeric asset ID rather than a name.
        # The chosen positions are binary-exact floats, so independent exact
        # vector searches can locate record neighborhoods even without strings.
        for q,row in zip(s["scenery_probes"],rows):
            needle=struct.pack("<3f",*q["requested_origin"]);start=0;locations=[]
            while True:
                i=data.find(needle,start)
                if i<0:break
                start=i+1
                if len(locations)>=64:raise ValueError("probe position ambiguity cap")
                locations.append({"offset":i,"before_48_hex":data[max(0,i-48):i].hex(),"after_48_hex":data[i+12:i+60].hex()})
            row["exact_position_windows"]=locations
        layouts[member]={"probes":rows,"common_origin_offsets":common}
    proof={"schema":"plamer.e06d.scenery-probe.v1","fixture":s["fixture"],"native_models":result,"compiled_layout_candidates":layouts,"all_source_models_verified":len(records)==4 and all(r["source_verified"] for r in result),"original_scenery_placement_verified":False,"gameplay_verified":False}
    emit(a.output.parent/"scenery-probe-verification.json",proof);print("PLAMER_E06D_SCENERY "+json.dumps(proof,separators=(",",":")))
    if not proof["all_source_models_verified"]:raise ValueError("native model source round trip incomplete")
def match_transform(a,b):
    return a["id"]==b["id"] and a["model"]==b["model"] and all(close(a[k],b[k]) for k in ("origin","direction","up"))
def fragment_bytes(nodes):
    return b"\n".join(ET.tostring(n,encoding="utf-8") for n in nodes)+b"\n"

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
    a=ET.fromstring('<Truck Type="a"/>');b=ET.fromstring('<Truck Type="b" Id="named"/>')
    assert [x.get("Id") for x in parse_records(fragment_bytes([a,b]))[1]]==[None,"named"]
    assert asset_identity(ET.fromstring('<Model Brand="stock asset" Name=""/>'))==("stock asset","")
    assert asset_identity(ET.fromstring('<Model/>')) is None
    print("PLAMER_E06D_SELF_TEST_PASS")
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
    inventory=verified_json(a.inventory,INVENTORY_SHA);flags=verified_json(a.flags,FLAGS_SHA)
    if not inventory["known_mission_records_revalidated"] or not flags["all_source_flags_preserved"] or flags["qualified_flag_offsets"].get("IsLocked")!={"offset":133,"false_byte":0,"true_byte":1}:raise ValueError("inventory/locking proof")
    data=owner_scene(a,name,"data_for_ssl.bin")
    rows,rejected=scan(data,catalog(),half)
    if rows!=[{k:v for k,v in r.items() if k not in ("known_mission_instance","same_id_count","exact_config_references")} for r in inventory["maps"][name]["vehicle_candidates"]] or len(rows)!=COUNTS[a.map] or rejected:raise ValueError("original inventory drift")
    records=[];groups={}
    for r in rows:
        if r["lock_byte_hypothesis"] not in (0,1) or r["ground_byte_hypothesis"]!=1:raise ValueError("original flag byte")
        tile=piece(r["origin"][0],r["origin"][2],half)
        rel=prior+"/data/"+tile+"/Truck.xml"
        if rel in files or not any(x.startswith(prior+"/data/"+tile+"/") for x in files):raise ValueError("piece absent or occupied")
        node=copy.deepcopy(template)
        if r["id"] is None:node.attrib.pop("Id",None)
        else:node.set("Id",r["id"])
        node.set("Type",r["model"]);node.set("IsLocked","true" if r["lock_byte_hypothesis"] else "false")
        node.set("DoLand","false");node.set("IsActive","false")
        pos=node.find("Position")
        for k,values in (("Org",r["origin"]),("Dir",r["direction"]),("Up",r["up"])):pos.set(k,fmt(values))
        groups.setdefault(rel,[]).append(node)
        records.append({**r,"staged_path":"data/"+tile+"/Truck.xml","locking_recovered":True,"grounding_applied":False})
    for rel,nodes in groups.items():files[rel]=fragment_bytes(nodes)
    scenery=model_probe_files(a,name,prior,files)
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
    out={**s,"fixture":fixture,"prior_fixture":prior,"files":entries,"source_files":len(entries),"mission_vehicles":records,"scenery_probes":scenery,"native_ready":True,"piece_assignment_hypothesis":True,"locking_recovered":True,"grounding_applied":False,"activation_recovered":False,"config_changes_applied":False,"original_islands_modified":False}
    emit(a.output,out);print("PLAMER_E06D_STAGE "+json.dumps({k:out[k] for k in ("map","fixture","source_files","mission_vehicles","scenery_probes","piece_assignment_hypothesis","locking_recovered")},separators=(",",":")))
def verify(a):
    s=verified_json(a.staged,a.stage_hash);o=verified_json(a.opened,a.open_hash)
    zone_out=a.output.parent/"zone-reverification.json"
    za=copy.copy(a);za.output=zone_out
    zones.verify(za)
    z=json.loads(zone_out.read_text(encoding="utf8"))
    media=root_media();folder=ensure_path(media/"prebuild"/s["fixture"]);level=ensure_path(media/"levels"/s["fixture"])
    data=read_scene_file(level,o,"data_for_ssl.bin");nodes=[]
    paths=list(folder.rglob("*.xml"))
    if len(paths)>1000:raise ValueError("source bounds")
    for p in paths:
        ensure_path(p)
        if p.stat().st_size>2*1024**2:continue
        try:mode,records=parse_records(p.read_bytes())
        except (ValueError,ET.ParseError,UnicodeError):
            if "truck" in p.name.lower():raise
            continue
        for t in records:
            pos=t.find("Position")
            if pos is None:raise ValueError("saved vehicle transform absent")
            nodes.append({"id":t.get("Id") or None,"model":t.get("Type"),"origin":vec(pos.get("Org")),"direction":vec(pos.get("Dir","(1; 0; 0)")),"up":vec(pos.get("Up","(0; 1; 0)")),"lock":t.get("IsLocked"),"path":p.relative_to(folder).as_posix(),"format":mode})
    _,_,_,_,half=zones.MAPS[a.map]
    compiled,rejected=scan(data,catalog(),half)
    expected=s["mission_vehicles"]
    results=[]
    for r in expected:
        source=[n for n in nodes if match_transform(n,r)]
        actual=[n for n in compiled if match_transform(n,r)]
        passed=len(source)==len(actual)==1 and source[0]["lock"]==("true" if r["lock_byte_hypothesis"] else "false") and actual[0]["lock_byte_hypothesis"]==r["lock_byte_hypothesis"]
        results.append({"id":r["id"],"model":r["model"],"source_match_count":len(source),"compiled_match_count":len(actual),"saved_path":source[0]["path"] if len(source)==1 else None,"source_and_compiled_transform_and_lock_verified":passed})
    print("PLAMER_E06D_MATCHES "+json.dumps({"expected":len(expected),"source":len(nodes),"compiled":len(compiled),"rejected":rejected,"results":results},separators=(",",":")))
    if len(nodes)!=len(expected) or len(compiled)!=len(expected) or not all(r["source_and_compiled_transform_and_lock_verified"] for r in results):raise ValueError("full vehicle inventory round trip incomplete")
    verify_models(a,s,o,folder,level)
    out={"schema":"plamer.e06d.mission-vehicle-integration.v1","map":a.map,"fixture":s["fixture"],"native_vehicles":results,"native_locators":z["native_locators"],"zone_reverification_sha256":digest(zone_out),"terrain_payloads_unchanged":z["terrain_payloads_unchanged"],"native_warnings":0,"owner_vehicle_transforms_applied":True,"vehicle_flags_recovered":False,"gameplay_verified":False,"config_changes_applied":False,"original_islands_modified":False}
    emit(a.output,out);print("PLAMER_E06D_VERIFY "+json.dumps(out,separators=(",",":")))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true");p.add_argument("--mode",choices=("stage","verify"));p.add_argument("--map",choices=tuple(PREVIOUS))
    for n in ("inventory","flags","previous","models","record-audit","snapshot","output","staged","opened"):p.add_argument("--"+n,type=Path)
    for n in ("run","stage-hash","open-hash"):p.add_argument("--"+n)
    a=p.parse_args()
    if a.self_test:self_test()
    elif a.mode=="stage":stage(a)
    elif a.mode=="verify":verify(a)
    else:p.error("mode required")
