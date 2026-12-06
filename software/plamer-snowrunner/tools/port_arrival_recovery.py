"""E04l: isolated port experiment, correct arrival geometry, source-layout inventory.
Original maps, previous candidates, editor archives and saves are read-only.
"""
import argparse,collections,copy,json,math,re,zipfile,xml.etree.ElementTree as ET
from pathlib import Path
from exact_audit import map_rows,MANUAL,GATE
from semantic_probe import load_configs,traverse
from cargo_zone_integration import qualify_mapping,test_calibration,decode_maps
from logistics_recovery import repair,relationship,reference_paths,EXPECTED,CENTRAL_SHA
from named_zone_calibration import owner_scene,xml
from zone_geometry_recover import hits,emit
from layer_scale_audit import verified_json,write_new
from preserve import ensure_path,digest
from reference_audit import game_locations

LAGNER_SHA="44cfced9e42bda46c2b4af3914fb7c4d776fd837cd4a9306c35b2d243b9a7bb8"
AUDIT_SHA="c64e143cf09522a0f44607bff72816606c63cbc3221f3c0ee11f6da4849de8b2"
PORT="Central Port"
PLATFORM="Central Port Cargo"
MISSING="port point_m"
LOAD="ZonePropertyCargoLoading"
CENTRAL="level_central_plamer"
LAGNER="lagnerbay"
def port_candidate(base):
    m=map_rows(base)[CENTRAL]
    for scope in ("rows","regional_rows"):
        rows=m[scope]
        if MISSING in rows or PORT not in rows or PLATFORM not in rows or rows[PORT]["props"].get(LOAD,{}).get("platformId")!=MISSING or rows[PLATFORM]["props"]:
            return None,"port preconditions not satisfied"
    if m["rows"][PORT]["props"][LOAD]!=m["regional_rows"][PORT]["props"][LOAD]:
        return None,"port scope mismatch"
    if len(reference_paths(base,MISSING))!=2 or len(reference_paths(base,PLATFORM))!=2:
        return None,"additional reference requires review"
    changed=copy.deepcopy(base);m=map_rows(changed)[CENTRAL]
    for scope in ("rows","regional_rows"):
        m[scope][PORT]["props"][LOAD]["platformId"]=PLATFORM
        m[scope][PLATFORM]["props"][MANUAL]={}
    rev=copy.deepcopy(changed);m=map_rows(rev)[CENTRAL]
    for scope in ("rows","regional_rows"):
        m[scope][PORT]["props"][LOAD]["platformId"]=MISSING
        del m[scope][PLATFORM]["props"][MANUAL]
    if rev!=base:raise ValueError("port inverse proof failed")
    return changed,"isolated hypothesis staged"
def gateway_audit(cfg,rows):
    m=map_rows(cfg)
    out=[]
    for source,entry in m.items():
        for depart,z in entry["regional_rows"].items():
            g=z["props"].get(GATE)
            if not isinstance(g,dict):continue
            link=g.get("levelZoneLink","")
            parts=link.split(" || ")
            match=[]
            if len(parts)==2:
                for dest in m:
                    if dest!=source and parts[0]=="~#@%$\x60*"+dest+"~#@%$\x60*" and parts[1] in rows[dest]:
                        match.append((dest,parts[1]))
            d={"source_map":source,"departure":depart,"serialized_link":link,"destination_resolved":len(match)==1,"configuration_edited":False}
            if len(match)==1:
                dest,arrival=match[0];r=rows[dest];extra=arrival+" Extra";destm=m[dest];d.update(destination_map=dest,arrival=arrival)
                ar=destm["rows"].get(arrival);rr=destm["regional_rows"].get(arrival)
                d["arrival_props_consistent"]=bool(ar and rr and ar["props"]==rr["props"])
                d["arrival_properties"]=sorted(ar["props"]) if ar else None
                d["arrival_gateway_fields"]={k:ar["props"].get(GATE,{}).get(k) for k in ("extraZoneToPlaceTrucks","extraZoneToPlaceWinch")} if ar else None
                if extra in r and extra in destm["rows"] and extra in destm["regional_rows"]:
                    er=r[extra];geom=er["geometry"];d["extra_candidate"]={"id":extra,"length":geom["length"],"width":geom["width"],"empty_local_and_regional_props":not destm["rows"][extra]["props"] and not destm["regional_rows"][extra]["props"],"meets_40_by_9":max(geom["length"],geom["width"])>=40 and min(geom["length"],geom["width"])>=9,"arrival_relationship":relationship(r[arrival],er),"collision_clearance_verified":False}
            out.append(d)
    return out
def layout_inventory():
    games=list(game_locations())
    if len(games)!=1 or games[0][1]!="26218478":raise ValueError("installed build drift")
    pak=ensure_path(games[0][0]/"preload"/"paks"/"client"/"editor.pak")
    with zipfile.ZipFile(pak) as z:
        infos=z.infolist()
        if len(infos)>60000:raise ValueError("archive limit")
        groups=collections.defaultdict(list)
        for v in infos:
            name=v.filename.replace(chr(92),"/")
            if name.lower().startswith("[prebuild]/") and name.lower().endswith(".xml") and not v.flag_bits&1 and v.file_size<=2*1024**2:
                groups[name.rsplit("/",1)[-1].lower()].append(v)
        summary=[];budget=300
        # Prefer exact repeated structural source names, then semantic filename
        # matches. Inspect only bounded XML metadata, not proprietary values.
        order=sorted(groups,key=lambda k:(not bool(re.search(r"truck|trailer|model|plant|road|overlay|river|water|object|entity|scene|spline|geometry|level",k)), -len(groups[k]),k))
        for key in order:
            if budget<=0 or len(summary)>=80:break
            group=groups[key]
            if len(group)==1 and not re.search(r"truck|trailer|model|plant|road|overlay|river|water|object|entity|scene|spline|geometry",key):continue
            examples=[];scanned=0;errors=0
            for v in sorted(group,key=lambda x:(-x.file_size,x.filename))[:min(8,budget)]:
                budget-=1;scanned+=1
                try:
                    with z.open(v) as f:root=xml(f.read(2*1024**2+1))
                except (ValueError,ET.ParseError,OSError,RuntimeError,zipfile.BadZipFile,NotImplementedError):
                    errors+=1;continue
                tags=collections.Counter(n.tag for n in root.iter())
                attrs=sorted({k for n in root.iter() for k in n.attrib})
                examples.append({"member":v.filename,"root":root.tag,"node_count":sum(tags.values()),"tags":dict(tags.most_common(30)),"attribute_names":attrs[:80]})
                if len(root)>0 and len(examples)>=2:break
            summary.append({"basename":key,"members":len(group),"scanned":scanned,"errors":errors,"examples":examples})
        return {"prebuild_xml_members":sum(map(len,groups.values())),"distinct_basenames":len(groups),"repeated_basenames":{k:len(v) for k,v in sorted(groups.items()) if len(v)>1},"inspected":summary,"remaining_budget":budget}
def self_test():
    def record(n,p):return {"name":n,"props":p}
    cfg={CENTRAL+"/zone_settings.json":{"SslValue":{"name":CENTRAL,"zoneDesc":[record(PORT,{LOAD:{"platformId":MISSING}}),record(PLATFORM,{})]}},LAGNER+"/zone_settings.json":{"SslValue":{"name":LAGNER,"zoneDesc":[]}}}
    cfg["plamer.6/zone_settings.json"]={"SslValue":{"data":{"Plamer":{"mapDescs":[copy.deepcopy(v["SslValue"]) for v in cfg.values()]}}}}
    candidate,status=port_candidate(cfg)
    assert candidate and map_rows(candidate)[CENTRAL]["rows"][PORT]["props"][LOAD]["platformId"]==PLATFORM
    assert map_rows(cfg)[CENTRAL]["rows"][PLATFORM]["props"]=={}
    assert port_candidate(candidate)[0] is None
    print("PLAMER_E04L_SELF_TEST_PASS")
def run(a):
    c=verified_json(a.central,CENTRAL_SHA);l=verified_json(a.lagner,LAGNER_SHA);q=verified_json(a.logistics,AUDIT_SHA)
    if c["native_locators"]!=52 or l["native_locators"]!=36 or not all(v["terrain_payloads_unchanged"] for v in (c,l)) or q["semantic_additions"]!=8 or not q["inverse_semantic_proof"]:raise ValueError("prior proof drift")
    ids={CENTRAL:set(c["zone_ids"]),LAGNER:set(l["zone_ids"])}
    qualify_mapping(a.flags);_,decoded=decode_maps(a,test_calibration(a))
    rows={name:{r["id"]:r for r in v["records"]} for name,v in decoded.items()}
    if any(set(rows[k])!=ids[k] for k in ids):raise ValueError("original geometry differs from native IDs")
    cfg=load_configs(a.audit);base,changes=repair(cfg,ids)
    # Re-read the existing private candidate from its authenticated receipt.
    for f in q["candidate_files"]:
        p=ensure_path(a.logistics.parent/"integration-candidate"/Path(f["relative"]))
        if digest(p)!=f["sha256"] or p.stat().st_size!=f["bytes"] or json.loads(p.read_bytes())!=base[f["relative"]]:raise ValueError("prior candidate drift")
    portgeom=relationship(rows[CENTRAL][PORT],rows[CENTRAL][PLATFORM])
    if len(hits(owner_scene(a,CENTRAL,"data_for_ssl.bin"),MISSING)) or portgeom["planar_overlap_under_length_axis_assumption"]:candidate,status=None,"original missing reference or candidate geometry requires review"
    else:candidate,status=port_candidate(base)
    files=[]
    if candidate is not None:
        for rel in (LAGNER+"/zone_settings.json",CENTRAL+"/zone_settings.json","plamer.6/zone_settings.json"):
            b=(json.dumps(candidate[rel],indent=2,ensure_ascii=False)+"\n").encode("utf8")
            p=a.output.parent/"port-experiment"/Path(rel);files.append({"relative":rel,**write_new(p,b)})
            if json.loads(p.read_bytes())!=candidate[rel]:raise ValueError("candidate readback mismatch")
    arrivals=gateway_audit(cfg,rows)
    if len(arrivals)!=2 or not all(v["destination_resolved"] for v in arrivals):raise ValueError("gateway link resolution failed")
    schemas=layout_inventory()
    result={"schema":"plamer.e04l.port-arrival-source-audit.v1","port":{"status":status,"candidate_generated":candidate is not None,"geometry":portgeom,"files":files,"added_manual_props":2 if candidate is not None else 0,"changed_platform_refs":2 if candidate is not None else 0,"inverse_semantic_proof":candidate is not None,"original_intent_verified":False,"runtime_verified":False},"arrivals":arrivals,"native_source_layout":schemas,"original_islands_modified":False,"config_applied":False,"gameplay_verified":False}
    emit(a.output,result)
    print("PLAMER_E04L_RESULT "+json.dumps(result,separators=(",",":"),ensure_ascii=True))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true")
    for n in ("central","lagner","logistics","flags","calibration","geometry","snapshot","audit","output"):p.add_argument("--"+n,type=Path)
    a=p.parse_args()
    if a.self_test:self_test()
    else:run(a)
