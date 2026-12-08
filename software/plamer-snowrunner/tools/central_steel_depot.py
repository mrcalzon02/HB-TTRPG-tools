"""E10q: build a placement-ready, reward-unlocked Central metal-beam depot.
No installed map edits; reward schema follows Saber documented fields.
"""
import argparse,copy,json,math,zipfile
from pathlib import Path
import xml.etree.ElementTree as ET
from active_logistics_audit import filehash,digest
from clearance_campaign import enc,MAPS,mid,ref,unique,validate_graph
from mission_catalog import refs
BASE="564808c456c68ce9f67e531ca9d8a4be2c2404d98ae08027870b2aca73ca030c"
FREIGHT="5045699e2b8a5a1ebe98ae1d321d54e8faa0a5fada62152eac5ef0f666ef2558"
DEPOT="plm_town_steel_depot";PLATFORM="plm_town_steel_platform";DELIVERY="plm_town_steel_delivery"
TITLE="Recommission the Steel Depot";ALIAS=MAPS["central"]
# Coordinates relative to a placement origin; never auto-insert into playable terrain.
LAYOUT=[
 (DEPOT,"Central Port",0,0,30,16,4),
 (PLATFORM,"Central Port Cargo",0,26,12,10,3),
 (DELIVERY,"blastzone",44,0,28,16,4)
]
STAGES=[
 ("CargoWoodenPlanks",4,"Rebuild the storage yard","Jaspers or Lagner Lumber barn"),
 ("CargoCrateLarge",4,"Deliver workshop equipment","Central Port"),
 ("CargoMetalPlanks",2,"Commission the steel yard","Lagner Metal Workshop")
]
def verified(z,manifest):
    for v in json.loads(z.read(manifest))["entries"]:
        b=z.read(v["path"])
        if digest(b)!=v["sha256"]:raise ValueError("member drift "+v["path"])
def shape(root,old,new,x,z,length,width,height):
    nodes=[e for e in root.findall("Zone") if e.get("Id")==old]
    if len(nodes)!=1:raise ValueError("missing geometry prototype "+old)
    n=copy.deepcopy(nodes[0])
    if n.get("ShapeType","0")!="0":raise ValueError("nonrectangle prototype")
    n.set("Id",new);n.set("Org",f"({x}; {z})");n.set("Dir","(1; 0)")
    n.set("LengthDiameter",str(length));n.set("Width",str(width));n.set("Height",str(height));n.set("IsWall","false")
    return n
def main(a):
    if filehash(a.handoff)!=BASE or filehash(a.freight)!=FREIGHT:raise ValueError("pinned input drift")
    with zipfile.ZipFile(a.freight) as z:
        verified(z,"manifest.json");files={n:z.read(n) for n in z.namelist() if n!="manifest.json"}
    with zipfile.ZipFile(a.handoff) as z:
        verified(z,"handoff-manifest.json")
        root=ET.fromstring(z.read("Media/prebuild/"+ALIAS+"/_zones.xml"))
    on="candidate/region/objective_settings.json";zn="candidate/region/zone_settings.json";ln="candidate/maps/central/zone_settings.json"
    for n in (on,zn,ln):files["pre-steel-depot/"+n]=files[n]
    obj=json.loads(files[on]);reg=json.loads(files[zn]);local=json.loads(files[ln])
    r=obj["SslValue"];contracts=r["contractsSettings"];tasks=r["tasksSettings"]
    if len(contracts)+len(tasks)!=49:raise ValueError("baseline count drift")
    maps=reg["SslValue"]["data"]["Plamer_editor_recovery"]["mapDescs"]
    central=unique(maps,mid("central"))["zoneDesc"];loc=local["SslValue"]["zoneDesc"]
    known={v["name"] for v in central+loc}
    if {DEPOT,PLATFORM,DELIVERY}&known:raise ValueError("zone ID collision")
    if any(o["name"]==TITLE for o in contracts+tasks):raise ValueError("objective collision")
    # Reuse proven owner CargoLoading and ManualLoading shapes/types, but the
    # CargoLoading property exists ONLY inside the unlock reward initially.
    loading=copy.deepcopy(unique(central,"Central Port")["props"]["ZonePropertyCargoLoading"])
    loading["cargosSettings"]=[{"count":-1,"name":"CargoMetalPlanks"}]
    loading["platformId"]=PLATFORM;loading["modelBuildingSetting"]=None
    manual={"$type":"ZonePropertyManualLoading"}
    for rows in (central,loc):
        rows.extend([{"name":DEPOT,"props":{}},{"name":PLATFORM,"props":{"ZonePropertyManualLoading":copy.deepcopy(manual)}},{"name":DELIVERY,"props":{}}])
    c=copy.deepcopy(unique(contracts,"Going the distance"))
    proto=copy.deepcopy(c["stages"][0])
    c["name"]=TITLE;c["uiDesc"]="Restore the town steel yard to support Central industry."
    c["description"]="Central Town Steel Depot is open."
    c["blockerObjectives"]=["City logs"];c["model"]=None;c["stages"]=[]
    for cargo,qty,label,supply in STAGES:
        st=copy.deepcopy(proto)
        fill=st["actions"]["zoneToFill"][0]
        fill["cargo"]["name"]=cargo;fill["cargo"]["count"]=qty
        fill["globalZoneId"]["globalZoneId"]=ref("central",DELIVERY)
        fill["uiDesc"]=label+" - suggested supply: "+supply
        st["uiDesc"]=label
        if st.get("spawnCargoOnStageActive"):raise ValueError("unexpected stage cargo spawn")
        c["stages"].append(st)
    c["rewards"]["ObjectiveRewardMoney"]["amount"]=6000
    c["rewards"]["ObjectiveRewardExperience"]["amount"]=500
    # Documented short zoneId and XML basename mapId; native parser not yet tested.
    c["rewards"]["ObjectiveRewardOpenZoneProperties"]={
        "$type":"ObjectiveRewardOpenZoneProperties","zoneId":DEPOT,"mapId":ALIAS,
        "props":{"ZonePropertyCargoLoading":loading}}
    if refs(c)!=[ref("central",DELIVERY)]:raise ValueError("unexpected delivery reference")
    contracts.append(c)
    for name in ("Dalton first production","Construction materials"):
        q=unique(contracts,name)
        if TITLE in q["blockerObjectives"]:raise ValueError("duplicate prerequisite")
        q["blockerObjectives"].append(TITLE)
    validate_graph(contracts+tasks)
    if len(contracts)+len(tasks)!=50:raise ValueError("objective count")
    for rows in (central,loc):
        if unique(rows,DEPOT)["props"] or unique(rows,DELIVERY)["props"]:raise ValueError("depot unlocked initially")
        if "ZonePropertyManualLoading" not in unique(rows,PLATFORM)["props"]:raise ValueError("platform missing")
    locator=ET.Element("Zones")
    for n,old,x,z,l,w,h in LAYOUT:locator.append(shape(root,old,n,x,z,l,w,h))
    # Conservatively compare circumscribed zone envelopes.
    for i,(n,_,x,z,l,w,h) in enumerate(LAYOUT):
        for m,_,u,v,ll,ww,hh in LAYOUT[:i]:
            if math.hypot(x-u,z-v)<=math.hypot(l,w)/2+math.hypot(ll,ww)/2:raise ValueError("staging footprints overlap")
    files[on]=enc(obj);files[zn]=enc(reg);files[ln]=enc(local)
    files["placement/central/steel-depot-zones-RELATIVE.xml"]=ET.tostring(locator,encoding="utf-8")
    files["placement/central/steel-depot-contract.json"]=enc(c)
    files["placement/central/steel-depot-unlock-reward.json"]=enc(c["rewards"]["ObjectiveRewardOpenZoneProperties"])
    # The depot changes the freight source recommendation, not its delivery targets.
    freight=json.loads(files["central-freight-catalog.json"])
    for mission in freight["missions"]:
        for stage in mission["stages"]:
            if stage["cargo"]=="CargoMetalPlanks":stage["suggested_source"]="Central Town Steel Depot after unlock"
        if mission["name"] in ("Dalton first production","Construction materials"):mission["prerequisites"].append(TITLE)
    freight["total_objectives"]=50
    freight["production_demand"]["post_unlock_central_metal_supply"]="unlimited; original demand is unchanged but need not be imported"
    files["central-freight-catalog.json"]=enc(freight)
    report={"schema":"plamer.e10q.steel-depot.v1","objective":TITLE,"prerequisite":"City logs","objectives":50,
        "map":ALIAS,"zones":[{"id":n,"role":r,"relative_x":x,"relative_z":z,"length":l,"width":w,"height":h} for (n,_,x,z,l,w,h),r in zip(LAYOUT,("automatic loading after unlock","manual crane loading platform","contract delivery"))],
        "stages":[{"cargo":k,"quantity":q,"label":l,"suggested_source":s} for k,q,l,s in STAGES],
        "stock":"unlimited CargoMetalPlanks after reward","initial_loading_property_present":False,
        "dependent_contracts":["Dalton first production","Construction materials"],"graph_acyclic":True,"relative_footprints_nonoverlapping":True,
        "placement_verified":False,"reward_schema_native_verified":False,"installed":False}
    files["steel-depot-manifest.json"]=enc(report)
    files["STEEL-DEPOT-PLACEMENT.txt"]=("Place all three named locators near the central town. Coordinates are relative staging offsets, not map coordinates.\n"
      "Keep IDs unchanged. Place the loading area on a flat drive-through apron and the manual platform clear of the lane and adjacent scenery.\n"
      "Place the delivery zone on an accessible approach; no contract requires metal from the locked depot itself.\n"
      "The manual platform is registered initially but the cargo loading property is granted only by the completion reward.\n"
      "No required new objective model. Add any appropriate warehouse scenery manually.\n"
      "Do not deploy the combined candidate until all clearance and depot locators and model tags have been placed and native-tested.\n").encode()
    files["manifest.json"]=enc({"entries":[{"path":k,"sha256":digest(v)} for k,v in sorted(files.items())]})
    with zipfile.ZipFile(a.output,"x",compression=zipfile.ZIP_DEFLATED) as z:
        for k,v in sorted(files.items()):z.writestr(k,v)
    with zipfile.ZipFile(a.output) as z:
        if set(z.namelist())!=set(files) or any(digest(z.read(k))!=digest(v) for k,v in files.items()):raise ValueError("output readback")
    print("PLAMER_E10Q_RESULT "+json.dumps(report|{"archive_sha256":filehash(a.output),"archive_bytes":a.output.stat().st_size},separators=(",",":")))
if __name__=="__main__":
    p=argparse.ArgumentParser()
    for n in ("handoff","freight","output"):p.add_argument("--"+n,type=Path,required=True)
    main(p.parse_args())
