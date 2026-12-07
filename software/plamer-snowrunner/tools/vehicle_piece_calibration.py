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
    print("PLAMER_E04Q_SELF_TEST_PASS")
NATIVE_SHA="5399c93e7c77302485039f8c4a39272becb564d303e298df02c5ef07d4ced50f"
TEMPLATE_SHA="5517a52213ddcf5a6ba127b99c5cd5fc1b681b2e6a2d1c42de3de5bf49faaa7b"
NATIVE="level_plamer_e04_vehicle_ui_47746668766"
# Tile assignments are an explicit hypothesis; native saved paths are measured.
PIECES=("1_1","2_1","1_3","3_2")
def stage(a):
    q=verified_json(a.native,NATIVE_SHA)
    if q["fixture"]!=NATIVE or not q["source_layout_verified"] or not q["native_height_exact"] or len(q["native_vehicle_records"])!=1:raise ValueError("native source proof")
    r=q["native_vehicle_records"][0]
    if r["relative"]!=NATIVE+"/data/1_1/Truck.xml" or r["root"]!="Truck":raise ValueError("native source path")
    pre=ensure_path(root_media()/"prebuild")
    p=ensure_path(pre/Path(r["relative"]))
    if digest(p)!=TEMPLATE_SHA:raise ValueError("native template drift")
    template=xml(p.read_bytes())
    if template.tag!="Truck" or template.find("Position") is None or template.get("Id") or template.get("Type"):raise ValueError("native template changed")
    chosen,inventory=inspect_stock()
    if chosen is None:raise ValueError("no compatible stock vehicle")
    member,node,_,_=chosen
    s=verified_json(a.prior/"tile-stage.json",PRIOR_SHA);c=verified_json(a.calibration,CAL_SHA)
    if s["fixture"]!=PRIOR or not c["compiled_equivalence_verified"] or c["compiled_height"]["sample_sha256"]!=HEIGHT:raise ValueError("terrain baseline")
    prior,files=read_files(s,a.prior/"tiled-source")
    probes=[]
    for (ident,origin,direction),piece in zip(PROBES,PIECES):
        n=copy.deepcopy(template)
        n.set("Type",node.get("Type"));n.set("Id",ident);n.set("IsActive","false");n.set("DoLand","false")
        pos=n.find("Position");pos.set("Org",fmt(origin));pos.set("Dir",fmt(direction))
        rel=prior+"/data/"+piece+"/Truck.xml"
        if rel in files or not any(x.startswith(prior+"/data/"+piece+"/") for x in files):raise ValueError("piece absent or occupied")
        files[rel]=ET.tostring(n,encoding="utf8")
        probes.append({"id":ident,"requested_origin":origin,"requested_direction":direction,"staged_piece":piece})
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
    result={"schema":"plamer.e04q.vehicle-stage.v1","fixture":name,"native_ready":True,"source_files":len(entries),"files":entries,"probes":probes,"stock_model_type":node.get("Type"),"stock_member":member,"native_template_sha256":TEMPLATE_SHA,"piece_assignment_qualified":False,"original_islands_modified":False}
    emit(a.output,result);print("PLAMER_E04Q_STAGE "+json.dumps({k:v for k,v in result.items() if k!="files"},separators=(",",":")))
def verify(a):
    s=verified_json(a.staged,a.stage_hash);o=verified_json(a.opened,a.open_hash)
    if not s["native_ready"] or s["fixture"]!=o["fixture"] or not o["scene_tree_verified"] or not o["trucks_group_present"] or not o["scene_outputs_stable"] or not o["save_command_sent"] or o["warnings"] or o["save_modal"]:raise ValueError("native acceptance")
    media=root_media();level=ensure_path(media/"levels"/s["fixture"]);folder=ensure_path(media/"prebuild"/s["fixture"])
    hm,h=dds_u16(read_scene_file(level,o,"height_map.dds"))
    if h is None or hm["sample_sha256"]!=HEIGHT:raise ValueError("height changed")
    nodes={};paths=list(folder.glob("data/*/*.xml"))
    if len(paths)>1000:raise ValueError("source file limit")
    for p in paths:
        ensure_path(p)
        if p.stat().st_size>2*1024**2:continue
        try:n=xml(p.read_bytes())
        except (ValueError,ET.ParseError,UnicodeError):continue
        for t in n.iter("Truck"):
            ident=t.get("Id")
            if ident in nodes:raise ValueError("duplicate saved truck id")
            nodes[ident]=(t,p.relative_to(folder).as_posix())
    scene=read_scene_file(level,o,"data_for_ssl.bin");observed=[];cal_start=[];cal_end=[];dir_start=[];dir_end=[]
    for q in s["probes"]:
        ident=q["id"]
        if ident not in nodes:
            observed.append({"id":ident,"saved":False});continue
        n,rel=nodes[ident];pos=n.find("Position")
        if pos is None:raise ValueError("saved transform absent")
        origin=vec(pos.get("Org"));direction=vec(pos.get("Dir","(1; 0; 0)"))
        anchors=anchor_positions(scene,ident);exact=hits(scene,ident)
        preserved=all(abs(x-y)<=.0002 for x,y in zip(origin,q["requested_origin"])) and all(abs(x-y)<=.0002 for x,y in zip(direction,q["requested_direction"])) and n.get("Type")==s["stock_model_type"]
        observed.append({"id":ident,"saved":True,"saved_path":rel,"requested_origin":q["requested_origin"],"saved_origin":origin,"saved_direction":direction,"model_matches":n.get("Type")==s["stock_model_type"],"transform_preserved":preserved,"anchor_count":len(anchors),"length_prefixed_count":len(exact)})
        if len(anchors)==1 and len(exact)==1 and anchors[0]==exact[0] and preserved:
            i=anchors[0];end=i+len(ident.encode("utf8"))+1
            cal_start.append((scene,i,origin));cal_end.append((scene,end,origin));dir_start.append((scene,i,direction));dir_end.append((scene,end,direction))
    candidates={"start":common_offsets(cal_start),"end":common_offsets(cal_end)} if len(cal_start)==len(PROBES) else {}
    directions={"start":common_offsets(dir_start),"end":common_offsets(dir_end)} if len(dir_start)==len(PROBES) else {}
    # One unambiguous origin per axis across four independent anchors.
    qualified=any(all(len(v)==1 for v in axes.values()) and len({v[0] for v in axes.values()})==3 for axes in candidates.values())
    result={"schema":"plamer.e04q.vehicle-calibration.v1","fixture":s["fixture"],"native_probes":observed,"native_height_exact":True,"native_warnings":0,"all_four_transforms_preserved":len(nodes)==4 and all(x.get("transform_preserved",False) for x in observed),"position_offset_candidates":candidates,"direction_offset_candidates":directions,"native_xyz_offsets_unique":qualified,"owner_vehicle_transforms_qualified":False,"gameplay_verified":False,"original_islands_modified":False}
    emit(a.output,result);print("PLAMER_E04Q_VERIFY "+json.dumps(result,separators=(",",":"),allow_nan=False))
    if not result["all_four_transforms_preserved"]:raise ValueError("native piece/model/transform round trip not qualified")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--mode",choices=("stage","verify"));p.add_argument("--self-test",action="store_true")
    for n in ("native","port","logistics","prior","calibration","snapshot","output","staged","opened"):p.add_argument("--"+n,type=Path)
    for n in ("run","stage-hash","open-hash"):p.add_argument("--"+n)
    a=p.parse_args()
    if a.self_test:self_test()
    elif a.mode=="stage":stage(a)
    elif a.mode=="verify":verify(a)
    else:p.error("mode required")
