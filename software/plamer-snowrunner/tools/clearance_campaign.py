"""E10o: build a reversible eight-node regional clearance progression candidate.
New placement fragments are not activated or installed. Original playable sources untouched.
"""
import argparse,collections,copy,hashlib,json,re,zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from active_logistics_audit import filehash,digest
from mission_catalog import refs
from installed_cargo_catalog import read_xml
PIN="564808c456c68ce9f67e531ca9d8a4be2c2404d98ae08027870b2aca73ca030c"
REGION="Plamer_editor_recovery"
P="~#@%$`*"
MAPS={"lagner":"level_plamer_e04_full_lagner_47897672822","central":"level_plamer_e04_full_central_47893071899"}
def mid(k):return P+MAPS[k]+P
def ref(k,z):return mid(k)+" || "+z
def enc(v):return (json.dumps(v,indent=2,ensure_ascii=False)+"\n").encode()
def unique(rows,name):
    r=[v for v in rows if v["name"]==name]
    if len(r)!=1:raise ValueError("objective/zone not unique "+name)
    return r[0]
def assets(initial):
    wanted={"wooden_blockage_01_objective","rock_03_objective","rock_06_objective"}
    found={}
    with zipfile.ZipFile(initial) as z:
        for i in z.infolist():
            p=i.filename.replace(chr(92),"/")
            name=Path(p).stem
            if name not in wanted or not p.lower().endswith(".xml") or "/classes/models/" not in p.lower() or "/_dlc/" in p.lower():continue
            r=read_xml(z,i)
            if r is None:continue
            states={e.get("Name"):(e.get("IsDefault","").lower()=="true",any(c.tag=="CdtMesh" for c in e.iter())) for e in r.iter("Subset") if e.get("Name")}
            if states.get("stage_visible")== (True,True) and states.get("stage_hidden")== (False,False):found[name]={"visible":True,"hidden":False}
    if set(found)!=wanted:raise ValueError("stock model states missing "+str(wanted-set(found)))
    return found
def validate_graph(nodes):
    names={v["name"] for v in nodes}
    if len(names)!=len(nodes):raise ValueError("duplicate names")
    graph={v["name"]:v.get("blockerObjectives",[]) for v in nodes}
    visiting=set();done=set()
    def visit(n):
        if n in visiting:raise ValueError("dependency cycle")
        if n in done:return
        if n not in graph:raise ValueError("missing dependency "+n)
        visiting.add(n)
        for dep in graph[n]:visit(dep)
        visiting.remove(n);done.add(n)
    for n in graph:visit(n)
def create_contract(template,name,k,zone,tag,cargo,qty,money,xp,description):
    c=copy.deepcopy(template)
    if len(c["stages"])!=1 or len(c["stages"][0]["actions"]["zoneToFill"])!=1:raise ValueError("contract prototype drift")
    c["name"]=name;c["uiDesc"]=description;c["description"]="Route reopened."
    c["blockerObjectives"]=[]
    c["model"]={"$type":"ModelBuildingSettings","levelName":mid(k),"modelTag":tag,"stagesProgress":{"stage_visible":0,"stage_hidden":1}}
    c["rewards"]["ObjectiveRewardMoney"]["amount"]=money
    c["rewards"]["ObjectiveRewardExperience"]["amount"]=xp
    stage=c["stages"][0];stage["uiDesc"]=description
    fill=stage["actions"]["zoneToFill"][0]
    fill["cargo"]["name"]=cargo;fill["cargo"]["count"]=qty;fill["globalZoneId"]["globalZoneId"]=ref(k,zone)
    fill["uiDesc"]=description
    if stage.get("spawnCargoOnStageActive"):raise ValueError("unexpected spawn in template")
    if refs(c)!=[ref(k,zone)]:raise ValueError("unexpected original zone reference "+name)
    return c
def main(a):
    if filehash(a.handoff)!=PIN:raise ValueError("accepted archive drift")
    files={};manifest=[];changes=[];known={};source={};local={};new_xml={k:ET.Element("Zones") for k in MAPS};stock=assets(a.initial)
    with zipfile.ZipFile(a.handoff) as z:
        for v in json.loads(z.read("handoff-manifest.json"))["entries"]:
            if digest(z.read(v["path"]))!=v["sha256"]:raise ValueError("source entry drift")
        regobj=json.loads(z.read("region-import-candidate/objective_settings.json"));origobj=copy.deepcopy(regobj)
        regzones=json.loads(z.read("region-import-candidate/zone_settings.json"));origzones=copy.deepcopy(regzones)
        maps=regzones["SslValue"]["data"][REGION]["mapDescs"]
        for k,alias in MAPS.items():
            pre="Media/prebuild/"+alias
            local[k]={n:json.loads(z.read("Media/levels/"+alias+"/"+n)) for n in ("zone_settings.json","objective_settings.json")}
            source[k]=ET.fromstring(z.read(pre+"/_zones.xml"))
            r=unique(maps,mid(k));known[k]={v["name"] for v in r["zoneDesc"]}|{v["name"] for v in local[k]["zone_settings.json"]["SslValue"]["zoneDesc"]}
            for n,v in local[k].items():files["original/"+k+"/"+n]=enc(v)
        root=regobj["SslValue"];contracts=root["contractsSettings"];tasks=root["tasksSettings"]
        if (len(contracts),len(tasks))!=(11,10):raise ValueError("base objective count")
        new=[
          ("Harbor approach clearance","lagner","plm_clear_harbor","plm_clear_harbor_model","wooden_blockage_01_objective","CargoWoodenPlanks",2,1800,180,"Deliver timber for the harbor road clearance crew.","Metals for Buildings","Dock loading Lot","Lumber barn"),
          ("North route clearance","lagner","plm_clear_north","plm_clear_north_model","rock_03_objective","CargoBarrels",2,2400,220,"Supply the north road crew before reopening the route.","Metals for Buildings","Rock blockage","Fuel Storage"),
          ("Central gateway approach clearance","central","plm_clear_gateway","plm_clear_gateway_model","rock_06_objective","CargoCrateLarge",2,3500,300,"Bring packaged equipment to the gateway clearance crew.","Going the distance","blastzone","Central Port"),
          ("Industrial road clearance","central","plm_clear_industrial","plm_clear_industrial_model","rock_03_objective","CargoWoodenPlanks",4,5500,450,"Bring timber to stabilize the industrial access road.","Going the distance","blastzone","Jaspers")
        ]
        for name,k,zone,tag,model,cargo,qty,cash,xp,desc,proto,geometry,provider in new:
            if zone in known[k] or provider not in known[k]:raise ValueError("zone collision or missing provider")
            original=[e for e in source[k].findall("Zone") if e.get("Id")==geometry]
            if len(original)!=1:raise ValueError("source locator absent "+geometry)
            e=copy.deepcopy(original[0]);e.set("Id",zone);e.set("Org","(0; 0)")
            new_xml[k].append(e)
            # Register both local and regional locator references, with no facility props.
            row={"name":zone,"props":{}}
            local[k]["zone_settings.json"]["SslValue"]["zoneDesc"].append(copy.deepcopy(row))
            unique(maps,mid(k))["zoneDesc"].append(copy.deepcopy(row))
            known[k].add(zone)
            c=create_contract(unique(contracts,proto),name,k,zone,tag,cargo,qty,cash,xp,desc)
            contracts.append(c)
            manifest.append({"objective":name,"map":k,"zone":zone,"tag":tag,"asset":model,"cargo":cargo,"quantity":qty,"suggested_provider":provider,"placement":"UNPLACED; choose accessible approach side and place model separately","initial_state":"stage_visible","completion_state":"stage_hidden","stock_class_verified":True})
        chain=["Harbor approach clearance","Bridge work","Rock Blasting","North route clearance","Central gateway approach clearance","Blasting","City logs","Industrial road clearance"]
        nodes=contracts+tasks
        for i,name in enumerate(chain):
            obj=unique(nodes,name);prior=obj.get("blockerObjectives",[])
            if prior:raise ValueError("existing blocker would be overwritten "+name)
            obj["blockerObjectives"]=[] if i==0 else [chain[i-1]]
        bridge=unique(tasks,"Bridge work")
        # Preserve original mission in original-config backup. This separate variant
        # avoids a required scout log hitch and loose cargo crane.
        for i,(stage,cargo,provider) in enumerate(zip(bridge["stages"],("CargoWoodenPlanks","CargoBarrels"),("Lumber barn","Fuel Storage")),1):
            fill=stage["actions"]["zoneToFill"][0];fill["cargo"]["name"]=cargo;fill["cargo"]["count"]=1
            fill["uiDesc"]="Deliver clearance supplies from "+provider+" to the dock crew."
            stage["spawnCargoOnStageActive"]=[]
        bridge["uiDesc"]="Supply the bridge crew so they can remove the river debris."
        bridge["model"]["stagesProgress"]={"stage_visible":0,"stage_hidden":2}
        changes.append("Bridge work: candidate uses two ordinary one-slot supplies instead of loose short logs; existing tag preserved, hidden after second stage.")
        rock=unique(tasks,"Rock Blasting")
        rock["model"]["stagesProgress"]={"stage_visible":0,"stage_hidden":1}
        changes.append("Rock Blasting: clear after cargo delivery before the original follow-up inspection.")
        blast=unique(tasks,"Blasting");blast["model"]["stagesProgress"]={"stage_visible":0,"stage_hidden":1}
        city=unique(tasks,"City logs")
        empty=city["stages"][-1]
        if any(v for k,v in empty.items() if k not in ("$type","actions") and v) or any(v for k,v in (empty.get("actions") or {}).items() if k!="$type" and v):raise ValueError("city trailing stage not empty")
        city["stages"].pop();city["model"]["stagesProgress"]={"stage_visible":0,"stage_hidden":1}
        changes.append("City logs: remove empty trailing stage; retain original heavy log recovery and obstruction tag.")
        for k in MAPS:
            loc=local[k]["objective_settings.json"]["SslValue"]["tasksSettings"]
            for i,o in enumerate(loc):
                updated=unique(tasks,o["name"])
                if o["name"] in chain:loc[i]=copy.deepcopy(updated)
                elif updated!=o:raise ValueError("unexpected task mirror drift")
        validate_graph(nodes)
        for o in nodes:
            for r in refs(o):
                m,n=r.split(" || ",1)
                k=next((k for k in MAPS if mid(k)==m),None)
                if k is None or n not in known[k]:raise ValueError("unresolved objective reference "+r)
        for o in nodes:
            if o["name"] in chain:
                if not o["stages"]:raise ValueError("empty objective")
                if o.get("model") and o["model"]["stagesProgress"]["stage_hidden"]>len(o["stages"]):raise ValueError("stage index out of range")
        if len(nodes)!=25:raise ValueError("candidate count")
        files["original/region/objective_settings.json"]=enc(origobj)
        files["original/region/zone_settings.json"]=enc(origzones)
        files["candidate/region/objective_settings.json"]=enc(regobj)
        files["candidate/region/zone_settings.json"]=enc(regzones)
        for k in MAPS:
            for n,v in local[k].items():files["candidate/maps/"+k+"/"+n]=enc(v)
            files["placement/"+k+"/_zones-fragment-UNPLACED.xml"]=ET.tostring(new_xml[k],encoding="utf-8")
    report={"schema":"plamer.e10o.clearance-tree.v1","chain":chain,"existing_objectives":21,"new_contracts":4,"total_objectives":25,"placement_manifest":manifest,"changes":changes,"stock_model_states":stock,"graph_acyclic":True,"zone_references_resolved_in_candidate":True,"native_model_placement_verified":False,"native_progression_verified":False,"installed":False,"source_archive_sha256":PIN}
    files["clearance-tree.json"]=enc(report)
    files["README.txt"]=("INACTIVE CLEARANCE CAMPAIGN CANDIDATE\n"
       "Four new contracts and four recovered tasks form a single dependency chain.\n"
       "Do not import before placing each new locator and objective model. Fragment coordinates are placeholders; never place all at the origin.\n"
       "Choose accessible approach-side delivery sites. Physical road connectivity, scout packing and stage unlocks require native playtest.\n"
       "Original configuration backups are included. Do not overwrite playable region.\n").encode()
    files["manifest.json"]=enc({"entries":[{"path":k,"sha256":digest(v)} for k,v in sorted(files.items())]})
    with zipfile.ZipFile(a.output,"x",compression=zipfile.ZIP_DEFLATED) as z:
        for k,v in sorted(files.items()):z.writestr(k,v)
    with zipfile.ZipFile(a.output) as z:
        if set(z.namelist())!=set(files) or any(digest(z.read(k))!=digest(v) for k,v in files.items()):raise ValueError("archive readback")
    print("PLAMER_E10O_RESULT "+json.dumps(report|{"archive_sha256":filehash(a.output),"archive_bytes":a.output.stat().st_size},separators=(",",":")))
def self_test():
    validate_graph([{"name":"a"},{"name":"b","blockerObjectives":["a"]}])
    try:validate_graph([{"name":"a","blockerObjectives":["a"]}])
    except ValueError:pass
    else:raise ValueError("cycle accepted")
    print("PLAMER_E10O_SELF_TEST_PASS")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true")
    for n in ("handoff","initial","output"):p.add_argument("--"+n,type=Path)
    a=p.parse_args()
    if a.self_test:self_test()
    else:main(a)
