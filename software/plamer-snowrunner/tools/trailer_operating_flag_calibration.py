"""E04m: calibrate native mission vehicle placement from local stock schema.
Original maps, stock archives and previous candidates remain read-only.
"""
import argparse,collections,copy,json,math,re,struct,zipfile,xml.etree.ElementTree as ET
from pathlib import Path
from preserve import ensure_path,digest
from layer_scale_audit import verified_json,write_new
from named_zone_calibration import xml,owner_scene,read_scene_file
from zone_geometry_recover import hits,emit
from mask_channel_calibration import PRIOR,PRIOR_SHA,CAL_SHA
from zone_fixture import HEIGHT
from mud_recovery import read_files
from island_restore import root_media
from compiled_calibration import dds_u16
from reference_audit import game_locations

PORT_SHA="d9d241565bfbb3987a78e9a8aec05b15e540b2c5cc151af47f9258692f64fd55"
LOGISTICS_SHA="c64e143cf09522a0f44607bff72816606c63cbc3221f3c0ee11f6da4849de8b2"
PROBES=[
 ("plamer_vehicle_alpha",(-43.125,24.25,-39.75),(1,0,0)),
 ("plamer_vehicle_beta_long",(31.625,37.5,-21.875),(0,0,1)),
 ("plamer_vehicle_gamma",(-18.375,42.75,49.625),(-0.6,0,0.8)),
 ("plamer_vehicle_delta",(57.25,52.125,33.375),(0.8,0,-0.6))]
def vec(s):
    m=re.fullmatch(r"\(\s*([-+0-9.eE]+)\s*;\s*([-+0-9.eE]+)\s*;\s*([-+0-9.eE]+)\s*\)",s or "")
    if not m:raise ValueError("unsupported native vector")
    v=tuple(map(float,m.groups()))
    if not all(math.isfinite(x) for x in v):raise ValueError("nonfinite vector")
    return v
def fmt(v):return "("+"; ".join(format(x,".9g") for x in v)+")"
def eligible_specimen(n):
    """The observed native model attribute is Type, not Name."""
    pos=n.find("Position")
    if n.tag!="Truck" or len(n)!=1 or pos is None:return False
    if not re.fullmatch(r"[A-Za-z0-9_./-]{1,120}",n.get("Type","")) or ".." in n.get("Type",""):return False
    try:
        vec(pos.get("Org"));vec(pos.get("Dir"))
        if "Up" in pos.attrib:vec(pos.get("Up"))
    except ValueError:return False
    return True
def inspect_stock():
    games=list(game_locations())
    if len(games)!=1 or games[0][1]!="26218478":raise ValueError("installed build drift")
    p=ensure_path(games[0][0]/"preload"/"paks"/"client"/"editor.pak")
    observations=[];chosen=None;rank=None;count=0;invalid=0;eligible=0
    with zipfile.ZipFile(p) as z:
        infos=z.infolist()
        if len(infos)>60000:raise ValueError("archive limit")
        entries=[v for v in infos if v.filename.replace(chr(92),"/").lower().startswith("[prebuild]/") and v.filename.lower().endswith(".xml") and not v.flag_bits&1 and 0<v.file_size<=2*1024**2]
        entries.sort(key=lambda v:(not bool(re.search(r"trailer|truck|garage|vehicle",v.filename,re.I)),-v.file_size,v.filename))
        for v in entries[:2400]:
            count+=1
            try:
                with z.open(v) as f:r=xml(f.read(2*1024**2+1))
            except (ValueError,ET.ParseError,OSError,RuntimeError,zipfile.BadZipFile,NotImplementedError):
                invalid+=1;continue
            if r.tag!="Terrain":continue
            for section in r.findall("Trucks"):
                for n in section:
                    pos=n.find("Position")
                    if len(observations)<32:observations.append({"member":v.filename,"element":n.tag,"attributes":sorted(n.attrib),"child_tags":dict(collections.Counter(x.tag for x in n.iter())),"position_attribute_names":sorted(pos.attrib) if pos is not None else []})
                    if not eligible_specimen(n):continue
                    eligible+=1
                    # Prefer non-trailer, inactive, simple stock specimens;
                    # active and grounding flags are explicitly reset on clones.
                    model=n.get("Type")
                    score=("trailer" in model.lower(),n.get("IsActive","false").lower() not in ("false","0"),"Up" in pos.attrib,len(n.attrib),v.filename)
                    if rank is None or score<rank:
                        chosen=(v.filename,copy.deepcopy(n),[child.tag for child in r],dict(section.attrib));rank=score
    return chosen,{"scanned":count,"candidate_xml_count":len(entries),"parse_errors":invalid,"eligible_type_specimens":eligible,"observations":observations}
def anchor_positions(data,ident):
    b=ident.encode("utf8")+b"\0";found=[];p=0
    while True:
        i=data.find(b,p)
        if i<0:break
        found.append(i);p=i+len(b)
        if len(found)>128:raise ValueError("anchor ambiguity limit")
    return found
def offsets(data,i,value):
    result=[]
    for off in range(-256,513):
        pos=i+off
        if pos<0 or pos+4>len(data):continue
        v=struct.unpack_from("<f",data,pos)[0]
        if math.isfinite(v) and abs(v-value)<=.0001:result.append(off)
    return set(result)
def common_offsets(rows):
    return {label:sorted(set.intersection(*(offsets(d,i,p[k]) for d,i,p in rows))) if rows else [] for label,k in (("x",0),("y",1),("z",2))}
def prepare_trucks(root,stock_order,stock_attributes):
    """Preserve all existing source children; synthesize only a missing empty container."""
    if root.tag!="Terrain" or stock_order.count("Trucks")!=1:raise ValueError("native Terrain schema mismatch")
    existing=root.findall("Trucks")
    if len(existing)>1 or (existing and len(existing[0])):raise ValueError("existing vehicle definitions: refuse overwrite")
    if existing:return existing[0],"existing-empty"
    at=stock_order.index("Trucks")
    children=list(root)
    # Use a unique successor from the actual stock Terrain root if possible.
    for tag in stock_order[at+1:]:
        matches=[i for i,n in enumerate(children) if n.tag==tag]
        if len(matches)==1:
            section=ET.Element("Trucks",stock_attributes);root.insert(matches[0],section)
            return section,"created-before-"+tag
    for tag in reversed(stock_order[:at]):
        matches=[i for i,n in enumerate(children) if n.tag==tag]
        if len(matches)==1:
            section=ET.Element("Trucks",stock_attributes);root.insert(matches[0]+1,section)
            return section,"created-after-"+tag
    raise ValueError("no unique stock sibling for missing Trucks container")
def self_test():
    rows=[]
    b=bytearray(140);v=[bytearray(b) for _ in range(4)]
    for i,j in enumerate((7,80,92)):v[i+1][j]=1
    assert [signatures(v)[k][0]["offset"] for k in FLAGS]==[7,80,92]
    assert flag_values(0)==dict.fromkeys(FLAGS,"false")
    for ident,p,_ in PROBES:
        b=bytearray(800);i=300;struct.pack_into("<3f",b,i-24,*p);rows.append((b,i,p))
    assert common_offsets(rows)=={"x":[-24],"y":[-20],"z":[-16]}
    assert vec(fmt((1.25,-2,3.5)))==(1.25,-2,3.5)
    assert anchor_positions(b"xyz\0xyz\0","xyz")==[0,4]
    specimen=ET.fromstring('<Truck Type="fixture_vehicle" IsActive="true"><Position Org="(1; 2; 3)" Dir="(1; 0; 0)"/></Truck>')
    assert eligible_specimen(specimen)
    specimen.set("Name",specimen.attrib.pop("Type"))
    assert not eligible_specimen(specimen)
    specimen.set("Type","fixture_vehicle")
    specimen.find("Position").set("Up","(0; 1; 0)")
    assert eligible_specimen(specimen)
    specimen.find("Position").set("Dir","(invalid)")
    assert not eligible_specimen(specimen)
    stock=["PbrMaterials","Models","Trucks","Daytimes"]
    root=ET.fromstring("<Terrain><PbrMaterials/><Models/><Daytimes/></Terrain>")
    baseline=ET.tostring(root)
    sec,status=prepare_trucks(root,stock,{})
    assert status=="created-before-Daytimes" and [n.tag for n in root]==stock
    root.remove(sec)
    assert ET.tostring(root)==baseline
    root.append(ET.Element("Trucks"))
    assert prepare_trucks(root,stock,{})[1]=="existing-empty"
    root.find("Trucks").append(ET.Element("Truck"))
    try:prepare_trucks(root,stock,{})
    except ValueError:pass
    else:raise AssertionError("occupied vehicle container must be rejected")
    print("PLAMER_E04ZA_SELF_TEST_PASS")
NATIVE_SHA="5399c93e7c77302485039f8c4a39272becb564d303e298df02c5ef07d4ced50f"
TEMPLATE_SHA="5517a52213ddcf5a6ba127b99c5cd5fc1b681b2e6a2d1c42de3de5bf49faaa7b"
NATIVE="level_plamer_e04_vehicle_ui_47746668766"
# Tile assignments are an explicit hypothesis; native saved paths are measured.
PIECES=("1_1","2_1","1_3","3_2")
AUDIT_SHA="79601a8f57b6ee2a42504ba7b960881f44803880fa91fb281140540120169124"
MODELS=("trailer_generator",)*4
Y_SHA="0555027156e012162d3c9c2433c9e4648e9b3f8b1122243a59edfc3a28685e9a"
ORDER=(3,2,1,0)
FLAGS=("IsActive","IsLocked","DoLand")
ACCEPT_SHA="3a977867f91d01bba96492818f5d14cd6be2564226c27438b172dec3ea9ec88b"
def flag_values(idx):
    return {k:("true" if idx==i+1 else "false") for i,k in enumerate(FLAGS)}
def signatures(windows):
    # Exclude the independently mapped orientation and position matrix.
    safe=tuple(range(0,12))+tuple(range(60,140))
    if len(windows)!=4 or any(len(b)<140 for b in windows):raise ValueError("record boundary")
    return {k:[{"offset":j,"false_byte":windows[0][j],"true_byte":windows[i+1][j]} for j in safe if windows[i+1][j]!=windows[0][j] and all(windows[n][j]==windows[0][j] for n in range(1,4) if n!=i+1)] for i,k in enumerate(FLAGS)}
def model_catalog():
    games=list(game_locations())
    if len(games)!=1 or games[0][1]!="26218478":raise ValueError("game build drift")
    p=ensure_path(games[0][0]/"preload"/"paks"/"client"/"initial.pak")
    result={m:[] for m in set(MODELS)}
    with zipfile.ZipFile(p) as z:
        if len(z.infolist())>100000:raise ValueError("catalog bounds")
        for item in z.infolist():
            name=item.filename.replace(chr(92),"/")
            if not re.search(r"(?:^|/)classes/",name,re.I):continue
            leaf=name.rsplit("/",1)[-1].lower()
            for model in result:
                if leaf==model+".xml":result[model].append(name)
    return result
def stage(a):
    accepted=verified_json(a.accepted,ACCEPT_SHA)
    if accepted["accepted_candidates"]!=["level_plamer_e04_full_central_47764614733"]:raise ValueError("Central acceptance receipt")
    audit=verified_json(a.record_audit,AUDIT_SHA)
    if audit["native_position_offsets"]!=[48,52,56] or audit["native_direction_offsets"]!=[32,36,40] or not audit["native_direction_contiguous_verified"]:raise ValueError("record calibration proof")
    candidates={}
    for records in audit["original_mission_refs"].values():
        for rec in records:
            if rec["exact_anchor_count"]!=1:continue
            if len(rec["candidates"])!=1:raise ValueError("owner ambiguity")
            cand=rec["candidates"][0]
            models=[x["value"] for x in cand["nearby_strings"] if x["end_from_start"]==-2]
            if len(models)==1:candidates[rec["id"]]=models[0]
    if candidates!={"testtuz":"tuz_166","power1":"trailer_generator","power2":"trailer_generator"}:raise ValueError("original model anchors changed")
    catalog=model_catalog()
    print("PLAMER_E04ZA_CATALOG "+json.dumps(catalog,separators=(",",":")))
    # Native round trip, rather than a filename alone, is the decisive test.
    q=verified_json(a.native,NATIVE_SHA)
    if q["fixture"]!=NATIVE or not q["source_layout_verified"] or not q["native_height_exact"] or len(q["native_vehicle_records"])!=1:raise ValueError("native source proof")
    r=q["native_vehicle_records"][0]
    if r["relative"]!=NATIVE+"/data/1_1/Truck.xml" or r["root"]!="Truck":raise ValueError("native source path")
    pre=ensure_path(root_media()/"prebuild");p=ensure_path(pre/Path(r["relative"]))
    if digest(p)!=TEMPLATE_SHA:raise ValueError("native template drift")
    template=xml(p.read_bytes())
    if template.tag!="Truck" or template.find("Position") is None:raise ValueError("native template")
    s=verified_json(a.prior/"tile-stage.json",PRIOR_SHA);c=verified_json(a.calibration,CAL_SHA)
    if s["fixture"]!=PRIOR or not c["compiled_equivalence_verified"] or c["compiled_height"]["sample_sha256"]!=HEIGHT:raise ValueError("terrain baseline")
    prior,files=read_files(s,a.prior/"tiled-source");probes=[]
    for idx,((ident,org,flat),piece,model) in enumerate(zip(PROBES,PIECES,MODELS)):
        # Nonzero pitch varies independently across the four records.
        direction=(1,0,0)
        up=(0,1,0)
        n=copy.deepcopy(template)
        n.set("Type",model);n.set("Id",ident)
        for k,v in flag_values(ORDER[idx]).items():n.set(k,v)
        pos=n.find("Position");pos.set("Org",fmt(org));pos.set("Dir",fmt(direction));pos.set("Up",fmt(up))
        rel=prior+"/data/"+piece+"/Truck.xml"
        if rel in files or not any(x.startswith(prior+"/data/"+piece+"/") for x in files):raise ValueError("piece absent or occupied")
        files[rel]=ET.tostring(n,encoding="utf8")
        probes.append({"id":ident,"model":model,"requested_origin":org,"requested_direction":direction,"requested_up":up,"staged_piece":piece,"requested_flags":flag_values(ORDER[idx])})
    if not re.fullmatch(r"[0-9]{5,15}",a.run):raise ValueError("run identity")
    name="level_plamer_e04_vehicle_"+a.run;media=root_media()
    if (pre/name).exists() or (pre/(name+".xml")).exists() or (media/"levels"/name).exists():raise FileExistsError("fixture exists")
    work=a.output.parent/"vehicle-source";work.mkdir(exist_ok=False);entries=[]
    for rel,b in sorted(files.items()):
        new=name+rel[len(prior):];entries.append({"relative":new,**write_new(work/Path(new),b)})
    (pre/name).mkdir(exist_ok=False)
    for f in sorted(entries,key=lambda v:v["relative"]==name+".xml"):
        rel=f["relative"]
        if write_new(pre/Path(rel),(work/Path(rel)).read_bytes())["sha256"]!=f["sha256"]:raise ValueError("source readback")
    result={"schema":"plamer.e04za.vehicle-stage.v1","fixture":name,"native_ready":True,"source_files":len(entries),"files":entries,"probes":probes,"catalog":catalog,"owner_model_anchors":candidates,"original_islands_modified":False}
    emit(a.output,result);print("PLAMER_E04ZA_STAGE "+json.dumps({k:v for k,v in result.items() if k!="files"},separators=(",",":")))
def verify(a):
    from vehicle_record_audit import nearby_strings,triplet,close,end_of
    from central_vehicle_fragment_audit import parse_records
    s=verified_json(a.staged,a.stage_hash);o=verified_json(a.opened,a.open_hash)
    if not s["native_ready"] or s["fixture"]!=o["fixture"] or not o["scene_tree_verified"] or not o["trucks_group_present"] or not o["scene_outputs_stable"] or not o["save_command_sent"] or o["warnings"] or o["save_modal"]:raise ValueError("native acceptance")
    media=root_media();level=ensure_path(media/"levels"/s["fixture"]);folder=ensure_path(media/"prebuild"/s["fixture"])
    hm,h=dds_u16(read_scene_file(level,o,"height_map.dds"))
    if h is None or hm["sample_sha256"]!=HEIGHT:raise ValueError("height changed")
    nodes={}
    for p in folder.glob("data/*/*.xml"):
        ensure_path(p)
        if p.stat().st_size>2*1024**2:continue
        try:_,records=parse_records(p.read_bytes())
        except (ValueError,ET.ParseError,UnicodeError):
            if "truck" in p.name.lower():raise
            continue
        for t in records:
            ident=t.get("Id")
            if ident in nodes:raise ValueError("duplicate saved truck ID")
            nodes[ident]=t
    scene=read_scene_file(level,o,"data_for_ssl.bin");observed=[];windows=[]
    for q in s["probes"]:
        ident=q["id"];n=nodes.get(ident);hs=hits(scene,ident)
        if n is None or len(hs)!=1:raise ValueError("native probe identity "+ident)
        pos=n.find("Position")
        if pos is None:raise ValueError("saved transform absent")
        i=hs[0];e=end_of(ident,i)
        models=[x["value"] for x in nearby_strings(scene,i,e) if x["end_from_start"]==-2]
        if n.get("Type")!=q["model"] or models!=[q["model"]] or e+140>len(scene):raise ValueError("native model/record mismatch")
        windows.append(scene[e:e+140])
        actual={k:n.get(k) for k in FLAGS}
        actual_xyz=triplet(scene,e+48)
        observed.append({"id":ident,"requested_flags":q["requested_flags"],"saved_flags":actual,"explicit_flags_preserved":actual==q["requested_flags"],"compiled_origin":actual_xyz,"origin_preserved":close(actual_xyz,q["requested_origin"]),"compiled_direction":triplet(scene,e+32),"compiled_up":triplet(scene,e+16)})
    previous=verified_json(a.previous_flags,Y_SHA)
    if previous["fixture"]!="level_plamer_e04_vehicle_47793974460" or not previous["native_height_exact"] or previous["native_warnings"] or not all(r["explicit_flags_preserved"] for r in previous["native_probes"]):raise ValueError("Tuz flag proof not qualified")
    sig=signatures(list(reversed(windows)))
    common={k:[w for w in sig[k] if w in previous["isolated_flag_byte_candidates"][k]] for k in FLAGS}
    all_source=len(nodes)==4 and all(r["explicit_flags_preserved"] for r in observed)
    owner={}
    for name,ids in (("lagnerbay",("testtuz",)),("level_central_plamer",("power1","power2"))):
        data=owner_scene(a,name,"data_for_ssl.bin");rows=[]
        for ident in ids:
            hs=hits(data,ident)
            if len(hs)!=1:raise ValueError("owner record ambiguity")
            e=end_of(ident,hs[0])
            if e+140>len(data):raise ValueError("owner bounds")
            candidate={}
            for k,items in common.items():
                candidate[k]=[{"offset":w["offset"],"original_byte":data[e+w["offset"]],"matches_false":data[e+w["offset"]]==w["false_byte"],"matches_true":data[e+w["offset"]]==w["true_byte"]} for w in items]
            rows.append({"id":ident,"flag_byte_hypotheses":candidate})
        owner[name]=rows
    qualified={k:items[0] for k,items in common.items() if all_source and len(items)==1 and items[0]["false_byte"]==0 and items[0]["true_byte"]==1}
    result={"schema":"plamer.e04za.vehicle-operating-flag-calibration.v1","fixture":s["fixture"],"native_probes":observed,"isolated_flag_byte_candidates":sig,"cross_model_common_candidates":common,"qualified_flag_offsets":qualified,"all_source_flags_preserved":all_source,"original_flag_hypotheses":owner,"native_height_exact":True,"native_warnings":0,"original_flags_qualified":False,"original_islands_modified":False,"gameplay_verified":False,"limits":"Cross-model offsets qualify tested byte mappings only; original values and flag combinations require native integrated verification. DoLand can alter transforms, so no owner position or flag changes are applied. IsActive may reside outside the local record."}
    emit(a.output,result);print("PLAMER_E04ZA_VERIFY "+json.dumps(result,separators=(",",":"),allow_nan=False))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--mode",choices=("stage","verify"));p.add_argument("--self-test",action="store_true")
    for n in ("previous-flags","accepted","record-audit","native","port","logistics","prior","calibration","snapshot","output","staged","opened"):p.add_argument("--"+n,type=Path)
    for n in ("run","stage-hash","open-hash"):p.add_argument("--"+n)
    a=p.parse_args()
    if a.self_test:self_test()
    elif a.mode=="stage":stage(a)
    elif a.mode=="verify":verify(a)
    else:p.error("mode required")
