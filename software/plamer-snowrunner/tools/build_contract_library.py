"""E10i: inactive, individually relocatable contract templates from exact owner objectives."""
import argparse,collections,copy,hashlib,json,math,re,zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from active_logistics_audit import filehash,digest
from mission_catalog import refs
BASE="564808c456c68ce9f67e531ca9d8a4be2c2404d98ae08027870b2aca73ca030c"
PREFIX="~#@%$`*"
MAPS={"level_plamer_e04_full_lagner_47897672822":"lagner","level_plamer_e04_full_central_47893071899":"central"}
def enc(x):return (json.dumps(x,ensure_ascii=False,indent=2)+"\n").encode()
def bare(x):return x.removeprefix(PREFIX).removesuffix(PREFIX)
def zone_index(rows):
    r={}
    for z in rows:
        if z["name"] in r:raise ValueError("duplicate zone")
        r[z["name"]]=z
    return r
def replace_refs(x,m):
    if isinstance(x,str):return m.get(x,x)
    if isinstance(x,list):return [replace_refs(y,m) for y in x]
    if isinstance(x,dict):return {k:replace_refs(y,m) for k,y in x.items()}
    return x
def walk(x):
    q=[x]
    while q:
        v=q.pop();yield v
        if isinstance(v,dict):q.extend(v.values())
        elif isinstance(v,list):q.extend(v)
def put(files,p,b):
    if p in files:raise ValueError("duplicate output")
    files[p]=b
def rect_size(e):
    a=float(e.get("LengthDiameter","1"));b=float(e.get("Width","1"))
    if not all(math.isfinite(v) and v>0 for v in (a,b)):raise ValueError("zone size")
    return max(a,b)
def layout(zones):
    # Template-local coordinates only. Not a claim of available water/land.
    root=ET.Element("Zones");x=0.0;prev=0.0
    for e in zones:
        n=copy.deepcopy(e);extent=rect_size(n)
        if len(root):x+=prev/2+extent/2+8
        n.set("Org","("+format(x,".6g")+"; 0)");root.append(n);prev=extent
    return root
def main(a):
    if filehash(a.archive)!=BASE:raise ValueError("accepted handoff mismatch")
    files={};catalog=[]
    with zipfile.ZipFile(a.archive) as z:
        m=json.loads(z.read("handoff-manifest.json"))
        for e in m["entries"]:
            if digest(z.read(e["path"]))!=e["sha256"]:raise ValueError("handoff member drift")
        objectives=json.loads(z.read("region-import-candidate/objective_settings.json"))["SslValue"]
        reg=json.loads(z.read("region-import-candidate/zone_settings.json"))["SslValue"]["data"]["Plamer_editor_recovery"]["mapDescs"]
        local={};regional={};nodes={}
        for alias in MAPS:
            key=PREFIX+alias+PREFIX
            l=json.loads(z.read("Media/levels/"+alias+"/zone_settings.json"))["SslValue"]
            local[key]=zone_index(l["zoneDesc"])
            matches=[v for v in reg if v["name"]==key]
            if len(matches)!=1:raise ValueError("regional map identity")
            regional[key]=zone_index(matches[0]["zoneDesc"])
            raw=z.read("Media/prebuild/"+alias+"/_zones.xml")
            if re.search(br"<!\s*(DOCTYPE|ENTITY)",raw,re.I):raise ValueError("XML entity")
            xml=ET.fromstring(raw);nodes[key]={e.get("Id"):e for e in xml.findall("Zone")}
            if len(nodes[key])!=len(xml.findall("Zone")):raise ValueError("duplicate source locator")
        num=0
        for group in ("contractsSettings","tasksSettings"):
            for original in objectives[group]:
                num+=1
                ident="plm_tpl_"+format(num,"02d")
                folder=ident+"_"+re.sub(r"[^a-z0-9]+","_",original["name"].strip().lower()).strip("_")
                oldrefs=refs(original);mapping={};by_map=collections.defaultdict(list)
                for j,ref in enumerate(oldrefs,1):
                    mapid,zone=ref.split(" || ",1)
                    if zone not in nodes.get(mapid,{}):raise ValueError("source locator absent "+ref)
                    new=ident+"_z"+format(j,"02d")
                    mapping[ref]=mapid+" || "+new
                    by_map[mapid].append((zone,new))
                obj=replace_refs(original,mapping);obj["name"]=ident+" "+original["name"].strip()
                model=obj.get("model");model_binding=None
                if isinstance(model,dict) and model.get("modelTag"):
                    old=model["modelTag"];model["modelTag"]=ident+"_model"
                    model_binding={"original_tag":old,"new_tag":model["modelTag"],"map":model.get("levelName"),"states":model.get("stagesProgress"),"model_asset_and_physical_state_unverified":True}
                if set(refs(obj))!=set(mapping.values()):raise ValueError("objective remap mismatch")
                reverse=replace_refs(obj,{v:k for k,v in mapping.items()});reverse["name"]=original["name"]
                if model_binding:reverse["model"]["modelTag"]=model_binding["original_tag"]
                if reverse!=original:raise ValueError("objective inverse mismatch")
                put(files,folder+"/original-objective.json",enc(original))
                put(files,folder+"/template-objective.json",enc(obj))
                warnings=[];zone_rows=[]
                for mapid,pairs in by_map.items():
                    source=[];relative=[];props=[]
                    for old,new in pairs:
                        e=copy.deepcopy(nodes[mapid][old]);e.set("Id",new);source.append(e)
                        local_props=local[mapid].get(old,{}).get("props",{})
                        regional_props=regional[mapid].get(old,{}).get("props",{})
                        # Geometry and mission IDs are portable, but facility economics
                        # and external platform/energy/gateway dependencies must be bound
                        # explicitly. Never create duplicate active facilities.
                        if local_props or regional_props:warnings.append("existing configured facility/zone requires explicit property binding: "+old)
                        props.append({"original":old,"template":new,"local_props_original":local_props,"regional_props_original":regional_props,"activate_properties_automatically":False})
                        zone_rows.append({"map":MAPS[bare(mapid)],"original":old,"template":new,"original_origin":nodes[mapid][old].get("Org")})
                    root=ET.Element("Zones");root.extend(source)
                    prefix=folder+"/"+MAPS[bare(mapid)]
                    put(files,prefix+"/_zones-original-placement.xml",ET.tostring(root,encoding="utf-8"))
                    put(files,prefix+"/_zones-local-staging.xml",ET.tostring(layout(source),encoding="utf-8"))
                    put(files,prefix+"/zone-property-bindings.json",enc(props))
                external=[]
                for v in walk(original):
                    if isinstance(v,dict):
                        for k,x in v.items():
                            if isinstance(x,str) and x and re.search(r"truckUid|trailerUid|vehicleUid|objectiveId|blockerMap",k,re.I):external.append({"field":k,"value":x})
                if original.get("blockerObjectives"):warnings.append("existing prerequisite objectives must be explicitly rebound")
                if external:warnings.append("existing vehicle/object references must be explicitly rebound")
                if model_binding:warnings.append("place compatible objective model and set new tag; confirm named states and collision")
                row={"id":ident,"name":original["name"],"group":group,"stages":len(original.get("stages",[])),"zones":zone_rows,"model_binding":model_binding,"external_references":external,"warnings":warnings,"active":False,"native_editor_import_verified":False}
                put(files,folder+"/placement-manifest.json",enc(row));catalog.append(row)
    if len(catalog)!=21 or sum(x["model_binding"] is not None for x in catalog)!=4:raise ValueError("mission coverage drift")
    put(files,"catalog.json",enc(catalog))
    put(files,"README.txt",("INACTIVE PLAMER CONTRACT LIBRARY\n"
       "Each template preserves exact mission stages, rewards, and cargo with unique zone IDs and model tag where present.\n"
       "The staging XML uses template-local coordinates. Translate/place in the editor before import; do not paste all templates at the origin.\n"
       "Original-placement XML is a reference only; do not import it atop existing locators.\n"
       "Existing facility properties and vehicle references require explicit binding; no duplicate active facilities are created.\n"
       "No template is inserted into an active regional project. Model assets, state transitions, and native editor integration remain unverified.\n").encode())
    manifest={"schema":"plamer.e10i.contract-library.v1","templates":len(catalog),"model_templates":4,"source_archive_sha256":BASE,"entries":[{"path":k,"sha256":digest(v),"bytes":len(v)} for k,v in sorted(files.items())],"active_templates":0}
    put(files,"manifest.json",enc(manifest))
    with zipfile.ZipFile(a.output,"x",compression=zipfile.ZIP_DEFLATED) as z:
        for k,b in sorted(files.items()):z.writestr(k,b)
    with zipfile.ZipFile(a.output) as z:
        if set(z.namelist())!=set(files) or any(digest(z.read(k))!=digest(v) for k,v in files.items()):raise ValueError("library readback")
    print("PLAMER_E10I_RESULT "+json.dumps({"templates":len(catalog),"model_templates":4,"entry_count":len(files),"archive_sha256":filehash(a.output),"archive_bytes":a.output.stat().st_size,"active_templates":0,"native_import_verified":False,"warnings":sum(len(v["warnings"]) for v in catalog)},separators=(",",":")))
def self_test():
    v={"globalZoneId":{"globalZoneId":"map || old"},"name":"old"};m={"map || old":"map || new"}
    assert replace_refs(replace_refs(v,m),{b:a for a,b in m.items()})==v
    e=ET.fromstring('<Zone Id="a" Org="(1; 2)" LengthDiameter="10" Width="5"/>')
    r=layout([e,e]);assert r[0].get("Org")=="(0; 0)" and r[1].get("Org")=="(18; 0)" and e.get("Org")=="(1; 2)"
    print("PLAMER_E10I_SELF_TEST_PASS")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true");p.add_argument("--archive",type=Path);p.add_argument("--output",type=Path);a=p.parse_args()
    if a.self_test:self_test()
    else:main(a)
