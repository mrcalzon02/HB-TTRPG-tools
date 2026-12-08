"""Repeatable income contracts for Plamer. Does not alter installed campaign."""
import argparse,copy,json,zipfile
from pathlib import Path
from active_logistics_audit import filehash,digest
from clearance_campaign import enc,unique,ref,mid,validate_graph
from mission_catalog import refs
PIN="9cf1cc252b4e5435dcbd851dd40f6817c11fd35286e53fde7383b74ddc1331a6"
# No new locators, no timers, no required cargo purchases for patrols.
PATROLS=[
 ("Lagner local courier","lagner",["Dock loading Lot","Gas Depot"],1200),
 ("Central town courier","central",["Sara's hot spot","Tim's House"],1800),
 ("Central district patrol","central",["Old Pete's place","Automotive Repair","Sara's hot spot"],3200)]
FREIGHT=[
 ("Lagner timber shuttle","lagner","CargoWoodenPlanks",2,"Dock loading Lot",1800,"Lumber barn",[]),
 ("Lagner fuel shuttle","lagner","CargoBarrels",2,"North Team",2200,"Fuel Storage",[]),
 ("Central port dispatch - repeatable","central","CargoCrateLarge",2,"Sara's hot spot",2400,"Central Port",[]),
 ("Central commercial freight - repeatable","central","CargoCrateLarge",5,"Old Pete's place",5000,"Central Port",[]),
 ("Central steel freight - repeatable","central","CargoMetalPlanks",4,"Automotive Repair",7500,"Central Town Steel Depot",["Recommission the Steel Depot"])]
def main(a):
    if filehash(a.campaign)!=PIN:raise ValueError("campaign drift")
    with zipfile.ZipFile(a.campaign) as z:
        files={n:z.read(n) for n in z.namelist() if n!="manifest.json"}
        for e in json.loads(z.read("manifest.json"))["entries"]:
            if digest(files[e["path"]])!=e["sha256"]:raise ValueError("member drift")
    path="candidate/region/objective_settings.json"
    files["pre-income/"+path]=files[path]
    obj=json.loads(files[path]);root=obj["SslValue"];cs=root["contractsSettings"];ts=root["tasksSettings"]
    if len(cs)+len(ts)!=50:raise ValueError("objective count")
    known={}
    maps=json.loads(files["candidate/region/zone_settings.json"])["SslValue"]["data"]["Plamer_editor_recovery"]["mapDescs"]
    for k in ("lagner","central"):
        local=json.loads(files["candidate/maps/"+k+"/zone_settings.json"])["SslValue"]["zoneDesc"]
        known[mid(k)]={x["name"] for x in unique(maps,mid(k))["zoneDesc"]+local}
    records=[]
    for title in ("Lost Lunch","Security check"):
        c=unique(cs,title);old=c.get("isRepeatable");c["isRepeatable"]=True
        if c.get("blockerObjectives") or c.get("model"):raise ValueError("original patrol not independent")
        records.append({"name":title,"map":"lagner","reward":c["rewards"]["ObjectiveRewardMoney"]["amount"],"cargo":None,"prior_repeatable":old,"prerequisites":[]})
    vp=copy.deepcopy(unique(cs,"Lost Lunch"));fp=copy.deepcopy(unique(cs,"Going the distance"))
    def finish(c,title,cash,prereq,description):
        if any(x["name"]==title for x in cs+ts):raise ValueError("name collision")
        c["name"]=title;c["uiDesc"]=description;c["description"]="Dispatch complete."
        c["isRepeatable"]=True;c["blockerObjectives"]=prereq;c["model"]=None
        c["rewards"]={"ObjectiveRewardMoney":{"$type":"ObjectiveRewardMoney","amount":cash},"ObjectiveRewardExperience":{"$type":"ObjectiveRewardExperience","amount":0}}
        cs.append(c)
    for title,k,zones,cash in PATROLS:
        c=copy.deepcopy(vp);v=c["stages"][0]["visitAllZones"]["zones"];template=copy.deepcopy(v[0])
        v[:]=[]
        for n in zones:
            item=copy.deepcopy(template);item["globalZoneId"]["globalZoneId"]=ref(k,n);item["uiDesc"]="Visit "+n;v.append(item)
        finish(c,title,cash,[],"Run the local dispatch circuit. No cargo required.")
        records.append({"name":title,"map":k,"reward":cash,"cargo":None,"stops":zones,"prerequisites":[]})
    for title,k,cargo,qty,dest,cash,source,prereq in FREIGHT:
        c=copy.deepcopy(fp);st=c["stages"][0];fill=st["actions"]["zoneToFill"][0]
        fill["cargo"]["name"]=cargo;fill["cargo"]["count"]=qty;fill["globalZoneId"]["globalZoneId"]=ref(k,dest)
        fill["uiDesc"]="Collect from "+source+" and deliver to "+dest
        st["uiDesc"]=fill["uiDesc"]
        finish(c,title,cash,prereq,"Repeatable paid freight dispatch.")
        records.append({"name":title,"map":k,"reward":cash,"cargo":cargo,"quantity":qty,"source":source,"destination":dest,"prerequisites":prereq})
    validate_graph(cs+ts)
    names={v["name"] for v in records}
    for c in cs+ts:
        if c["name"] not in names and names.intersection(c.get("blockerObjectives",[])):raise ValueError("permanent progression depends on repeatable income")
        for v in refs(c):
            m,n=v.split(" || ",1)
            if n not in known.get(m,set()):raise ValueError("unresolved "+v)
    if len(cs)+len(ts)!=58 or len(records)!=10:raise ValueError("count")
    files[path]=enc(obj)
    report={"schema":"plamer.repeatable-income.v1","total_objectives":58,"new_contracts":8,"repeatable_income_contracts":records,"no_cargo_patrols":5,"native_repeatability_verified":False,"net_profit_verified":False,"route_access_verified":False,"installed":False}
    files["repeatable-income-catalog.json"]=enc(report)
    files["INCOME-README.txt"]=("Repeatable contracts use the documented isRepeatable field. Existing locator references are reused. Cash payouts are provisional until Hard Mode fuel, cargo, repairs and repeat rewards are tested. No permanent unlocks depend on completing these income jobs. No new zones. Candidate only.\n").encode()
    files["manifest.json"]=enc({"entries":[{"path":k,"sha256":digest(v)} for k,v in sorted(files.items())]})
    with zipfile.ZipFile(a.output,"x",compression=zipfile.ZIP_DEFLATED) as z:
        for k,v in sorted(files.items()):z.writestr(k,v)
    with zipfile.ZipFile(a.output) as z:
        if set(z.namelist())!=set(files) or any(digest(z.read(k))!=digest(v) for k,v in files.items()):raise ValueError("archive readback")
    print("PLAMER_E10S_RESULT "+json.dumps(report|{"archive_sha256":filehash(a.output)},separators=(",",":")))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--campaign",type=Path,required=True);p.add_argument("--output",type=Path,required=True);main(p.parse_args())
