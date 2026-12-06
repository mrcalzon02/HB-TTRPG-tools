"""E04k: reversible regional loading repair and bounded spatial/reference diagnostics.
Do not install, repack, edit original data, or claim physical clearance from 2D zones.
"""
import argparse,copy,json,math,re,zipfile,xml.etree.ElementTree as ET,collections
from pathlib import Path
from exact_audit import map_rows,MANUAL,LOAD,GATE
from semantic_probe import load_configs,traverse
from cargo_zone_integration import qualify_mapping,test_calibration,decode_maps
from named_zone_calibration import owner_scene
from zone_geometry_recover import hits,emit
from layer_scale_audit import verified_json,write_new
from preserve import ensure_path
from reference_audit import game_locations

CENTRAL_SHA="10b233589b10b47bb74399c68a167947192f648905122650ee9ad29d6fea6b2a"
LAGNER_SHA="337976c66379c0d08b3bc1c4929c7ff9543e79dc12a1759b2fc813ba2bd428f0"
EXPECTED={
 ("lagnerbay","Lumber barn","lumber_2"),
 ("level_central_plamer","Jaspers","Jaspers cargo"),
 ("level_central_plamer","Dalton Mine","Dalton Cargo"),
 ("level_central_plamer","Buford Workshop","Buford Cargo")
}
def rectangle(r):
    g=r["geometry"];length,width=g["length"],g["width"]
    if not (length>=.1 and width>=.1 and all(math.isfinite(v) for v in g.values())):raise ValueError("not qualified rectangle")
    norm=math.hypot(g["dx"],g["dz"])
    if not .95<=norm<=1.05:raise ValueError("invalid direction")
    u=(g["dx"]/norm,g["dz"]/norm);v=(-u[1],u[0])
    return (g["x"],g["z"]),u,v,length/2,width/2
def relationship(a,b):
    ac,au,av,al,aw=rectangle(a);bc,bu,bv,bl,bw=rectangle(b)
    d=(bc[0]-ac[0],bc[1]-ac[1])
    def dot(x,y):return x[0]*y[0]+x[1]*y[1]
    def gap(axis):return abs(dot(d,axis))-(al*abs(dot(au,axis))+aw*abs(dot(av,axis))+bl*abs(dot(bu,axis))+bw*abs(dot(bv,axis)))
    sep=max(gap(axis) for axis in (au,av,bu,bv))
    return {"center_distance_m":math.hypot(*d),"separating_axis_gap_m":sep,"planar_overlap_under_length_axis_assumption":sep<0,"length_axis_assumption":True,"collision_clearance_verified":False}
def reference_paths(configs,needle):
    result=[]
    for label,obj in configs.items():
        for v,path,_ in traverse(obj):
            if isinstance(v,str) and v==needle:result.append({"config":label,"path":path})
    return result
def repair(configs,ids):
    fixed=copy.deepcopy(configs);m=map_rows(fixed);changes=[]
    for name,entry in m.items():
        for facility,z in entry["regional_rows"].items():
            for typ in LOAD:
                p=z["props"].get(typ)
                if not isinstance(p,dict):continue
                target=p.get("platformId")
                if not target or target==facility or (name,facility,target) not in EXPECTED:continue
                if facility not in ids[name] or target not in ids[name]:raise ValueError("platform not native verified")
                a=entry["rows"].get(target);b=entry["regional_rows"].get(target)
                if not a or not b or a["props"] or b["props"] or entry["rows"].get(facility,{}).get("props",{}).get(typ)!=p:raise ValueError("platform precondition drift")
                a["props"][MANUAL]={};b["props"][MANUAL]={};changes.append((name,facility,target))
    if set(changes)!=EXPECTED or len(changes)!=4:raise ValueError("expected exactly four platform repairs")
    rev=copy.deepcopy(fixed);m=map_rows(rev)
    for name,_,target in changes:
        del m[name]["rows"][target]["props"][MANUAL];del m[name]["regional_rows"][target]["props"][MANUAL]
    if rev!=configs:raise ValueError("unintended configuration changes")
    return fixed,sorted(changes)
def stock_schema():
    kinds={"_trucks.xml","_models.xml","_overlays.xml","_rivers.xml","_plants.xml","_zones.xml"}
    games=list(game_locations())
    if len(games)!=1 or games[0][1]!="26218478":raise ValueError("installed build drift")
    p=ensure_path(games[0][0]/"preload"/"paks"/"client"/"editor.pak")
    result={}
    with zipfile.ZipFile(p) as z:
        infos=z.infolist()
        if len(infos)>60000:raise ValueError("archive limit")
        for kind in sorted(kinds):
            entries=[x for x in infos if x.filename.replace(chr(92),"/").rsplit("/",1)[-1].lower()==kind]
            examples=[];scanned=0
            for x in sorted(entries,key=lambda v:(-min(v.file_size,2*1024**2),v.filename)):
                if scanned>=128 or len(examples)>=3:break
                if x.file_size>2*1024**2 or x.flag_bits&1:continue
                scanned+=1
                with z.open(x) as f:b=f.read(2*1024**2+1)
                if len(b)>2*1024**2 or re.search(br"<!\s*(DOCTYPE|ENTITY)",b.replace(b"\0",b""),re.I):continue
                try:root=ET.fromstring(b)
                except ET.ParseError:continue
                if len(root)==0:continue
                tags=collections.Counter(n.tag for n in root.iter())
                attrs=sorted({k for n in root.iter() for k in n.attrib})
                examples.append({"member":x.filename,"root":root.tag,"node_count":sum(tags.values()),"tags":dict(tags),"attribute_names":attrs})
            result[kind]={"candidate_members":len(entries),"scanned":scanned,"nonempty_examples":examples}
    return result
def self_test():
    def row(x,z,dx=1,dz=0):return {"geometry":{"x":x,"z":z,"dx":dx,"dz":dz,"length":10,"width":4,"height":2}}
    assert relationship(row(0,0),row(0,0))["planar_overlap_under_length_axis_assumption"]
    assert not relationship(row(0,0),row(20,0))["planar_overlap_under_length_axis_assumption"]
    assert relationship(row(0,0),row(0,8,0,1))["separating_axis_gap_m"]==1
    cfg={name+"/zone_settings.json":{"SslValue":{"name":name,"zoneDesc":[]}} for name in ("lagnerbay","level_central_plamer")}
    for name,facility,target in sorted(EXPECTED):
        cfg[name+"/zone_settings.json"]["SslValue"]["zoneDesc"].extend([{"name":facility,"props":{LOAD[0]:{"platformId":target}}},{"name":target,"props":{}}])
    cfg["plamer.6/zone_settings.json"]={"SslValue":{"data":{"Plamer":{"mapDescs":[copy.deepcopy(v["SslValue"]) for v in cfg.values()]}}}}
    ids={k:set(v["rows"]) for k,v in map_rows(cfg).items()};fixed,changes=repair(cfg,ids)
    assert len(changes)==4 and fixed!=cfg
    assert all(not map_rows(cfg)[name]["rows"][target]["props"] for name,_,target in EXPECTED)
    print("PLAMER_E04K_SELF_TEST_PASS")
def run(a):
    c=verified_json(a.central,CENTRAL_SHA);l=verified_json(a.lagner,LAGNER_SHA)
    if c["native_locators"]!=52 or l["native_locators"]!=33 or not all(v["terrain_payloads_unchanged"] for v in (c,l)):raise ValueError("native receipt drift")
    qualify_mapping(a.flags);_,decoded=decode_maps(a,test_calibration(a))
    if {k:v["decoded"] for k,v in decoded.items()}!={"lagnerbay":36,"level_central_plamer":52}:raise ValueError("original locator inventory drift")
    ids={"level_central_plamer":set(c["zone_ids"]),"lagnerbay":set(l["zone_ids"])}
    cfg=load_configs(a.audit);fixed,changes=repair(cfg,ids);m=map_rows(cfg)
    rows={name:{r["id"]:r for r in v["records"]} for name,v in decoded.items()}
    loading=[];gateways=[];trailer=[];unresolved=[]
    for name,entry in m.items():
        r=rows[name]
        for facility,z in entry["regional_rows"].items():
            for typ in LOAD:
                p=z["props"].get(typ)
                if not isinstance(p,dict) or not p.get("platformId"):continue
                target=p["platformId"];actual=entry["rows"].get(target);reg=entry["regional_rows"].get(target)
                d={"map":name,"facility":facility,"property":typ,"platform":target,"original_local_props":sorted(actual["props"]) if actual else None,"original_regional_props":sorted(reg["props"]) if reg else None}
                if target in r and facility in r:d["geometry"]=relationship(r[facility],r[target])
                else:
                    d["missing_locator"]=True
                    unresolved.append({"map":name,"target":target,"reference_paths":reference_paths(cfg,target),"exact_compiled_string_count":len(hits(owner_scene(a,name,"data_for_ssl.bin"),target))})
                loading.append(d)
            g=z["props"].get(GATE)
            if isinstance(g,dict):
                candidates=[]
                for ident,extra in entry["rows"].items():
                    if "extra" not in ident.lower() or ident not in r:continue
                    gg=r[ident]["geometry"];rr=entry["regional_rows"].get(ident)
                    candidates.append({"id":ident,"length":gg["length"],"width":gg["width"],"meets_40_by_9":max(gg["length"],gg["width"])>=40 and min(gg["length"],gg["width"])>=9,"empty_local_and_regional_props":not extra["props"] and rr is not None and not rr["props"],"geometry":relationship(r[facility],r[ident]),"collision_verified":False})
                gateways.append({"map":name,"zone":facility,"link":g.get("levelZoneLink"),"extra_trucks":g.get("extraZoneToPlaceTrucks"),"extra_winch":g.get("extraZoneToPlaceWinch"),"candidates":candidates})
            if "ZonePropertyTrailerAttach" in z["props"]:
                trailer.append({"map":name,"zone":facility,"geometry":r[facility]["geometry"],"local_regional_property_match":entry["rows"].get(facility,{}).get("props",{}).get("ZonePropertyTrailerAttach")==z["props"]["ZonePropertyTrailerAttach"],"collision_verified":False})
    port=rows["level_central_plamer"];port_candidate={"facility":"Central Port","candidate":"Central Port Cargo","geometry":relationship(port["Central Port"],port["Central Port Cargo"]),"original_refs":reference_paths(cfg,"Central Port Cargo"),"replacement_authorized_by_evidence":False}
    # Collect named truck/trailer references; do not mistake a model name for
    # a unique instance or infer a 3D transform from string hits.
    vehicle_refs=collections.defaultdict(set)
    for label,obj in cfg.items():
        for v,path,_ in traverse(obj):
            if isinstance(v,str) and 1<=len(v)<=120 and re.search(r"(truck|trailer).*(id|uid|name)|(?:truck|trailer)$",path.rsplit(".",1)[-1],re.I):vehicle_refs[v].add(label)
    scenes={name:owner_scene(a,name,"data_for_ssl.bin") for name in rows}
    vr=[{"value":v,"configs":sorted(labels),"exact_scene_string_hits":{k:len(hits(b,v)) for k,b in scenes.items()}} for v,labels in sorted(vehicle_refs.items())[:200]]
    schemas=stock_schema()
    files=[]
    for rel in ("lagnerbay/zone_settings.json","level_central_plamer/zone_settings.json","plamer.6/zone_settings.json"):
        b=(json.dumps(fixed[rel],indent=2,ensure_ascii=False)+"\n").encode("utf8");p=a.output.parent/"integration-candidate"/Path(rel)
        files.append({"relative":rel,**write_new(p,b)})
        if json.loads(p.read_bytes())!=fixed[rel]:raise ValueError("serialized candidate mismatch")
    result={"schema":"plamer.e04k.logistics-audit.v1","manual_loading_repairs":[{"map":x,"facility":y,"platform":z} for x,y,z in changes],"semantic_additions":8,"inverse_semantic_proof":True,"candidate_files":files,"loading":loading,"gateways":gateways,"trailer_attach":trailer,"unresolved":unresolved,"central_port_candidate":port_candidate,"vehicle_reference_count":len(vehicle_refs),"vehicle_references":vr,"stock_source_schema":schemas,"geometry_is_planar_diagnostic_only":True,"config_applied":False,"gameplay_verified":False,"original_islands_modified":False}
    emit(a.output,result);print("PLAMER_E04K_RESULT "+json.dumps(result,separators=(",",":"),ensure_ascii=True))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true")
    for n in ("central","lagner","flags","calibration","geometry","snapshot","audit","output"):p.add_argument("--"+n,type=Path)
    a=p.parse_args()
    if a.self_test:self_test()
    else:run(a)
