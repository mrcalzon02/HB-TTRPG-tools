"""E10g: preserve one playable two-map region and export exact editor handoff configs.
No game/editor launch, no installed file writes, no source recompilation claim.
"""
import argparse,collections,io,json,re,zipfile
from pathlib import Path
from active_logistics_audit import FILES,filehash,digest,member
from mission_catalog import extract,refs,source_inventory
ALIASES=("lgn911204","level_plamer_t911204")
REGION="Plamer_test_47944911204"
def save(root,name,b):
    p=root/name;p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb") as f:f.write(b)
    if digest(p.read_bytes())!=digest(b):raise ValueError("export readback")
    return {"path":name,"sha256":digest(b),"bytes":len(b)}
def main(a):
    for n,h in FILES.items():
        if filehash(a.mods/n)!=h:raise ValueError("installed package mismatch "+n)
    a.output.mkdir(exist_ok=False)
    files=[];local={};gates=[];known={};maps=[]
    with zipfile.ZipFile(a.mods/"plamer_test_47944911204.zip") as z:
        for n in ("regionDesc.json","zone_settings.json","objective_settings.json"):
            b=member(z,n);files.append(save(a.output,"region/"+n,b))
        zone=json.loads(member(z,"zone_settings.json"))["SslValue"]["data"]
        if set(zone)!={REGION}:raise ValueError("region identity")
        reg=zone[REGION]["mapDescs"]
        if len(reg)!=2:raise ValueError("expected two region maps")
        all_tasks=extract(json.loads(member(z,"objective_settings.json")))
        for alias in ALIASES:
            raw=member(z,alias+".pak",200*1024**2)
            if digest(raw)!=FILES[alias+".pak"]:raise ValueError("nested map drift")
            with zipfile.ZipFile(io.BytesIO(raw)) as p:
                for n in ("zone_settings.json","objective_settings.json"):
                    files.append(save(a.output,"maps/"+alias+"/"+n,member(p,n)))
                conf=json.loads(member(p,"zone_settings.json"))["SslValue"]
                matches=[x for x in reg if x["name"]==conf["name"]]
                if len(matches)!=1:raise ValueError("map not uniquely registered")
                r=matches[0]
                known[conf["name"]]={x["name"] for x in conf["zoneDesc"]}|{x["name"] for x in r["zoneDesc"]}
                local[conf["name"]]=extract(json.loads(member(p,"objective_settings.json")))
                maps.append({"alias":alias,"serialized":conf["name"],"zones":len(known[conf["name"]]),"nested_sha256":digest(raw)})
                for row in r["zoneDesc"]:
                    prop=row["props"].get("ZonePropertyGateway")
                    if isinstance(prop,dict):gates.append({"map":conf["name"],"source":row["name"],"destination":prop["levelZoneLink"]})
        for gate in gates:
            m,n=gate["destination"].split(" || ",1)
            if m==gate["map"] or n not in known.get(m,set()):raise ValueError("gateway target unresolved")
        if len(gates)!=2 or {g["map"] for g in gates}!=set(known):raise ValueError("reciprocal map link incomplete")
        for objective in all_tasks:
            for ref in objective["zones"]:
                m,n=ref.split(" || ",1)
                if n not in known.get(m,set()):raise ValueError("objective zone unresolved "+ref)
        groups=dict(collections.Counter(o["group"] for o in all_tasks))
        if groups!={"contractsSettings":11,"tasksSettings":10}:raise ValueError("objective count drift")
        if sum(map(len,local.values()))!=10:raise ValueError("local task count drift")
        for m,items in local.items():
            for task in items:
                matches=[v for v in all_tasks if v["group"]==task["group"] and v["name"]==task["name"]]
                if len(matches)!=1 or matches[0]!=task:raise ValueError("task mirror mismatch "+str(task["name"]))
    inventory=source_inventory(a.mods.parent)
    original=[r for r in inventory if r["name"] in ("lagnerbay","level_central_plamer","lagnerbay.xml","level_central_plamer.xml",*ALIASES,*(v+".xml" for v in ALIASES))]
    report={"schema":"plamer.e10g.unified-region.v1","region":REGION,"maps":maps,"gateways":gates,"objective_counts":groups,"local_task_counts":{m:len(x) for m,x in local.items()},"cross_map_objectives":[v["name"] for v in all_tasks if len({x.split(" || ",1)[0] for x in v["zones"]})>1],"source_inventory":original,"exact_export_files":files,"compiled_region_structurally_verified":True,"native_gateway_travel_verified":False,"native_editor_region_verified":False,"writes_to_game":False}
    with (a.output/"region-handoff.json").open("x",encoding="utf8") as f:json.dump(report,f,indent=2)
    print("PLAMER_E10G_RESULT "+json.dumps(report,separators=(",",":")))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--mods",type=Path,required=True);p.add_argument("--output",type=Path,required=True);main(p.parse_args())
