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
    print("PLAMER_E04O_SELF_TEST_PASS")
def stage(a):
    p=verified_json(a.port,PORT_SHA);l=verified_json(a.logistics,LOGISTICS_SHA)
    if not p["port"]["candidate_generated"] or p["config_applied"] or l["semantic_additions"]!=8:raise ValueError("prior proof")
    chosen,inventory=inspect_stock();emit(a.output.parent/"vehicle-source-inventory.json",inventory)
    print("PLAMER_E04O_INVENTORY "+json.dumps(inventory,separators=(",",":")))
    if chosen is None:
        emit(a.output,{"schema":"plamer.e04o.vehicle-stage.v1","status":"no-simple-native-truck-template","native_ready":False,"stock_inventory":inventory,"original_islands_modified":False})
        return
    member,node,stock_order,stock_attributes=chosen
    s=verified_json(a.prior/"tile-stage.json",PRIOR_SHA);c=verified_json(a.calibration,CAL_SHA)
    if s["fixture"]!=PRIOR or not c["compiled_equivalence_verified"] or c["compiled_height"]["sample_sha256"]!=HEIGHT:raise ValueError("terrain baseline")
    prior,files=read_files(s,a.prior/"tiled-source");root=xml(files[prior+".xml"])
    original_children=[n.tag for n in root]
    print("PLAMER_E04O_ROOT_SCHEMA "+json.dumps({"root":root.tag,"original_children":original_children,"existing_trucks":[len(n) for n in root.findall("Trucks")],"stock_children":stock_order},separators=(",",":")))
    section,container_status=prepare_trucks(root,stock_order,stock_attributes)
    root_without_probes=copy.deepcopy(root)
    # Inverse structural comparison: remove only the new container if created.
    if container_status!="existing-empty":root_without_probes.remove(root_without_probes.find("Trucks"))
    if ET.tostring(root_without_probes)!=ET.tostring(xml(files[prior+".xml"])):raise ValueError("unexpected root structure change")
    probes=[]
    for ident,origin,direction in PROBES:
        n=copy.deepcopy(node);n.set("Id",ident)
        n.set("IsActive","false");n.set("DoLand","false")
        pos=n.find("Position");pos.set("Org",fmt(origin));pos.set("Dir",fmt(direction))
        if "Up" in pos.attrib:pos.set("Up","(0; 1; 0)")
        section.append(n);probes.append({"id":ident,"requested_origin":origin,"requested_direction":direction})
    files[prior+".xml"]=ET.tostring(root,encoding="utf8")
    if not re.fullmatch(r"[0-9]{5,15}",a.run):raise ValueError("run identity")
    name="level_plamer_e04_vehicle_"+a.run;media=root_media();pre=ensure_path(media/"prebuild")
    if (pre/name).exists() or (pre/(name+".xml")).exists() or (media/"levels"/name).exists():raise FileExistsError("fixture exists")
    work=a.output.parent/"vehicle-source";work.mkdir(exist_ok=False);entries=[]
    for rel,b in sorted(files.items()):
        new=name+rel[len(prior):];entries.append({"relative":new,**write_new(work/Path(new),b)})
    (pre/name).mkdir(exist_ok=False)
    for f in sorted(entries,key=lambda v:v["relative"]==name+".xml"):
        rel=f["relative"]
        if write_new(pre/Path(rel),(work/Path(rel)).read_bytes())["sha256"]!=f["sha256"]:raise ValueError("source readback")
    r={"schema":"plamer.e04o.vehicle-stage.v1","status":"native-vehicle-probe-staged","native_ready":True,"fixture":name,"source_files":len(entries),"files":entries,"probes":probes,"stock_member":member,"container_status":container_status,"original_root_children":original_children,"stock_root_children":stock_order,"stock_model_type":node.get("Type"),"stock_schema":{"tag":node.tag,"attributes":sorted(node.attrib),"position_attributes":sorted(node.find("Position").attrib)},"original_islands_modified":False}
    emit(a.output,r);print("PLAMER_E04O_STAGE "+json.dumps({k:v for k,v in r.items() if k!="files"},separators=(",",":")))
def verify(a):
    s=verified_json(a.staged,a.stage_hash);o=verified_json(a.opened,a.open_hash)
    if not s["native_ready"] or s["fixture"]!=o["fixture"] or not o["scene_tree_verified"] or not o["trucks_group_present"] or not o["scene_outputs_stable"] or not o["save_command_sent"] or o["warnings"] or o["save_modal"]:raise ValueError("native acceptance")
    media=root_media();level=ensure_path(media/"levels"/s["fixture"]);p=ensure_path(media/"prebuild"/(s["fixture"]+".xml"))
    hm,h=dds_u16(read_scene_file(level,o,"height_map.dds"))
    if h is None or hm["sample_sha256"]!=HEIGHT:raise ValueError("height changed")
    section=xml(p.read_bytes()).find("Trucks")
    if section is None:raise ValueError("saved truck section absent")
    nodes={n.get("Id"):n for n in section}
    if len(nodes)!=len(section) or set(nodes)!={v["id"] for v in s["probes"]}:raise ValueError("saved truck IDs changed")
    scene=read_scene_file(level,o,"data_for_ssl.bin");cal=[];observed=[]
    for q in s["probes"]:
        n=nodes[q["id"]];pos=n.find("Position")
        if pos is None:raise ValueError("saved transform absent")
        origin=vec(pos.get("Org"));direction=vec(pos.get("Dir"))
        if n.get("Type")!=s["stock_model_type"]:raise ValueError("native vehicle model changed")
        if any(abs(x-y)>.0002 for x,y in zip(origin,q["requested_origin"])):raise ValueError("native saved origin changed")
        if any(abs(x-y)>.0002 for x,y in zip(direction,q["requested_direction"])):raise ValueError("native saved direction changed")
        anchors=anchor_positions(scene,q["id"]);exact=hits(scene,q["id"])
        observed.append({"id":q["id"],"requested_origin":q["requested_origin"],"saved_origin":origin,"saved_direction":direction,"anchor_count":len(anchors),"length_prefixed_count":len(exact)})
        if len(anchors)==1 and len(exact)==1 and anchors[0]==exact[0]:cal.append((scene,anchors[0],origin))
    candidates=common_offsets(cal) if len(cal)==len(PROBES) else {}
    qualified=bool(candidates) and all(len(v)==1 for v in candidates.values()) and len({v[0] for v in candidates.values()})==3
    l=verified_json(a.logistics,LOGISTICS_SHA);owners={}
    for name in ("lagnerbay","level_central_plamer"):
        b=owner_scene(a,name,"data_for_ssl.bin");rows=[]
        for ref in l["vehicle_references"]:
            ident=ref["value"];hs=hits(b,ident)
            if not hs:continue
            r={"id":ident,"exact_anchor_count":len(hs),"positions":[],"transform_qualified":False}
            if qualified:
                for i in hs[:16]:
                    pos=[i+candidates[k][0] for k in ("x","y","z")]
                    if any(v<0 or v+4>len(b) for v in pos):continue
                    xyz=[struct.unpack_from("<f",b,v)[0] for v in pos]
                    if all(math.isfinite(v) and abs(v)<=5000 for v in xyz):r["positions"].append(xyz)
            rows.append(r)
        owners[name]=rows
    result={"schema":"plamer.e04o.vehicle-calibration.v1","fixture":s["fixture"],"native_probes":observed,"native_height_exact":True,"native_warnings":0,"saved_xml_sha256":digest(p),"position_offset_candidates":candidates,"native_xyz_offsets_unique":qualified,"owner_anchor_diagnostics":owners,"owner_vehicle_transforms_qualified":False,"gameplay_verified":False,"original_islands_modified":False,"limits":"Native offsets do not alone qualify owner model/record identity, direction, grounding or collision."}
    emit(a.output,result);print("PLAMER_E04O_VERIFY "+json.dumps(result,separators=(",",":"),allow_nan=False))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--mode",choices=("stage","verify"));p.add_argument("--self-test",action="store_true")
    for n in ("port","logistics","prior","calibration","snapshot","output","staged","opened"):p.add_argument("--"+n,type=Path)
    for n in ("run","stage-hash","open-hash"):p.add_argument("--"+n)
    a=p.parse_args()
    if a.self_test:self_test()
    elif a.mode=="stage":stage(a)
    elif a.mode=="verify":verify(a)
    else:p.error("mode required")
