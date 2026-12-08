"""E10p: expand Central's original industrial network with 24 freight contracts.
Use only known locators and cargo classes; inactive reversible candidate, not a release.
"""
import argparse,collections,copy,json,math,zipfile
from pathlib import Path
from clearance_campaign import enc,mid,ref,unique,validate_graph,create_contract
from active_logistics_audit import filehash,digest
from mission_catalog import refs
PIN="8f2f9e3a4db6a0966f10ec5388b56f908239124d64cb690744da2424cad32523"
# Each row: title, (cargo, quantity, existing receiving locator), prerequisite.
# Sources are dispatch guidance, not enforced by the stock CargoPack delivery type.
C="CargoCrateLarge";W="CargoWoodenPlanks";M="CargoMetalPlanks";S="CargoServiceSpareParts";V="CargoVehiclesSpareParts";F="CargoBarrels"
PORT="Central Port Cargo";SARA="Sara's hot spot";PETE="Old Pete's place";TIM="Tim's House";AUTO="Automotive Repair"
BRANCHES={
"Harbor commerce":[
("Port dispatch - first shipment",[(C,4,SARA)],["Central gateway approach clearance"]),
("Old Pete's general freight",[(C,5,PETE)],["Port dispatch - first shipment"]),
("Town supply circuit",[(C,3,TIM),(C,3,SARA)],["Old Pete's general freight"]),
("Workshop consumables",[(C,5,AUTO)],["Town supply circuit"]),
("Commercial restock",[(C,5,PETE),(C,5,TIM)],["Workshop consumables"]),
("Central freight service",[(C,5,SARA),(C,5,AUTO)],["Commercial restock","City logs"])],
"Timber and construction":[
("Jasper timber dispatch",[(W,5,SARA)],["Industrial road clearance"]),
("Pete's timber stock",[(W,5,PETE)],["Jasper timber dispatch"]),
("Housing reconstruction",[(W,4,TIM),(C,2,TIM)],["Pete's timber stock"]),
("Municipal timber export",[(W,10,PORT)],["Housing reconstruction"]),
("Construction materials",[(W,5,TIM),(M,2,SARA)],["Municipal timber export"]),
("Regional building program",[(W,10,PETE),(W,5,TIM)],["Construction materials"])],
"Dalton industrial services":[
("Dalton first production",[(S,2,AUTO)],[" Mines need power","Blasting"]),
("Mine service dispatch",[(S,3,PETE)],["Dalton first production"]),
("Industrial maintenance",[(S,3,TIM),(C,2,TIM)],["Mine service dispatch"]),
("Service parts export",[(S,5,PORT)],["Industrial maintenance"]),
("District service supply",[(S,3,SARA),(S,2,AUTO)],["Service parts export"]),
("Dalton production milestone",[(S,5,PORT),(W,5,PETE)],["District service supply"])],
"Buford automotive services":[
("Buford first production",[(V,2,AUTO)],["Dalton first production"," Mines need power"]),
("Fleet spare parts",[(V,3,PETE)],["Buford first production"]),
("Commercial vehicle repair",[(V,4,AUTO),(C,1,AUTO)],["Fleet spare parts"]),
("Automotive export order",[(V,5,PORT)],["Commercial vehicle repair"]),
("District fleet support",[(V,3,SARA),(V,2,TIM)],["Automotive export order"]),
("Central industrial distribution",[(V,5,PORT),(S,5,AUTO),(C,5,PETE)],["District fleet support","Dalton production milestone","Central freight service","Regional building program"])]
}
SLOTS={C:1,W:1,M:2,S:1,V:1,F:1}
SOURCE={C:"Central Port",W:"Jaspers",M:"Lagner Metal Workshop",S:"Dalton Mine",V:"Buford Workshop",F:"Lagner Fuel Storage"}
def main(a):
    if filehash(a.clearance)!=PIN:raise ValueError("clearance candidate drift")
    with zipfile.ZipFile(a.clearance) as z:
        files={n:z.read(n) for n in z.namelist() if n!="manifest.json"}
        for e in json.loads(z.read("manifest.json"))["entries"]:
            if digest(files[e["path"]])!=e["sha256"]:raise ValueError("clearance member drift")
    name="candidate/region/objective_settings.json";root=json.loads(files[name]);base=copy.deepcopy(root)
    contracts=root["SslValue"]["contractsSettings"];tasks=root["SslValue"]["tasksSettings"]
    zones=json.loads(files["candidate/region/zone_settings.json"])["SslValue"]["data"]["Plamer_editor_recovery"]["mapDescs"]
    local=json.loads(files["candidate/maps/central/zone_settings.json"])["SslValue"]["zoneDesc"]
    central=unique(zones,mid("central"));known={v["name"] for v in central["zoneDesc"]}|{v["name"] for v in local}
    lagner=unique(zones,mid("lagner"));lknown={v["name"] for v in lagner["zoneDesc"]}|{v["name"] for v in json.loads(files["candidate/maps/lagner/zone_settings.json"])["SslValue"]["zoneDesc"]}
    if len(contracts)+len(tasks)!=25:raise ValueError("baseline objective count")
    prototype=unique(contracts,"Going the distance")
    totals=collections.Counter();rows=[]
    for branch,entries in BRANCHES.items():
        for title,deliveries,prereqs in entries:
            if any(v["name"]==title for v in contracts+tasks):raise ValueError("mission name collision")
            if any(d not in known or c not in SLOTS or q<=0 for c,q,d in deliveries):raise ValueError("invalid delivery "+title)
            c=copy.deepcopy(prototype);c["name"]=title;c["uiDesc"]="Complete the "+branch.lower()+" delivery order.";c["description"]="Delivery order complete.";c["blockerObjectives"]=prereqs;c["model"]=None
            c["stages"]=[];trips=0;direct=collections.Counter()
            for cargo,qty,dest in deliveries:
                st=copy.deepcopy(prototype["stages"][0])
                fill=st["actions"]["zoneToFill"][0]
                fill["cargo"]["name"]=cargo;fill["cargo"]["count"]=qty;fill["globalZoneId"]["globalZoneId"]=ref("central",dest)
                fill["uiDesc"]="Deliver "+str(qty)+" from "+SOURCE[cargo]+" to "+dest+"."
                st["uiDesc"]=fill["uiDesc"]
                if st.get("spawnCargoOnStageActive"):raise ValueError("unexpected spawn")
                c["stages"].append(st);direct[cargo]+=qty;totals[cargo]+=qty
                trips+=math.ceil(qty/(5//SLOTS[cargo]))
            # Reward scales with delivered slots and production complexity, not assumed mileage.
            complexity=sum(direct[k]*v for k,v in {M:500,S:750,V:1200}.items())
            cash=1800+sum(SLOTS[k]*v*400 for k,v in direct.items())+complexity
            c["rewards"]["ObjectiveRewardMoney"]["amount"]=cash;c["rewards"]["ObjectiveRewardExperience"]["amount"]=100+sum(SLOTS[k]*v*35 for k,v in direct.items())
            contracts.append(c);rows.append({"name":title,"branch":branch,"prerequisites":prereqs,"stages":[{"cargo":k,"quantity":q,"suggested_source":SOURCE[k],"destination":d} for k,q,d in deliveries],"minimum_loaded_delivery_trips_5_slot":trips,"reward_money":cash})
    nodes=contracts+tasks;validate_graph(nodes)
    if len(rows)!=24 or len(nodes)!=49:raise ValueError("objective coverage")
    for o in nodes:
        for r in refs(o):
            m,n=r.split(" || ",1)
            if n not in ({mid("central"):known,mid("lagner"):lknown}.get(m,set())):raise ValueError("unresolved locator "+r)
    # Exact arithmetic for current recipes, no assumed stockpile, excludes older missions.
    # Every vehicle part consumes one service part and an additional metal beam.
    dalton=totals[S]+totals[V];buford=totals[V];metal=totals[M]+dalton+buford
    wood=totals[W]+dalton
    ledger={"direct_delivery_units":dict(totals),"dalton_production_cycles":dalton,"buford_production_cycles":buford,"minimum_jaspers_planks_if_local":wood,"additional_lagner_metal_beams":metal,"minimum_lagner_two_slot_metal_loads":metal,"lagner_metal_recipe_fuel_units":metal,"lagner_metal_recipe_plank_units":metal,"jaspers_energy_if_all_central_wood":4*wood,"dalton_energy":dalton,"buford_energy":buford}
    report={"schema":"plamer.e10p.central-freight.v1","branches":list(BRANCHES),"new_contracts":len(rows),"total_objectives":len(nodes),"missions":rows,"production_demand":ledger,"all_prerequisites_resolve":True,"graph_acyclic":True,"all_destination_locators_exist":True,"source_provenance_enforced":False,"physical_route_verified":False,"native_progression_verified":False,"installed":False}
    files["pre-expansion/region/objective_settings.json"]=enc(base)
    files[name]=enc(root);files["central-freight-catalog.json"]=enc(report)
    files["CENTRAL-FREIGHT-README.txt"]=("Inactive optional expanded campaign. Includes original clearance candidate.\n"
        "Contract deliveries consume cargo; they do not also deposit crafting inputs. Produce cargo through the existing workshops separately.\n"
        "Source suggestions are narrative, not enforced. Delivery trip counts exclude crafting inputs, return legs, gateway and power trips.\n"
        "New contracts are one-time assignments, not infinite repeatables. Routes, generator provisioning and source availability must be playtested.\n"
        "Do not deploy before clearance locators and models are placed.\n").encode()
    files["manifest.json"]=enc({"entries":[{"path":k,"sha256":digest(v)} for k,v in sorted(files.items())]})
    with zipfile.ZipFile(a.output,"x",compression=zipfile.ZIP_DEFLATED) as z:
        for k,v in sorted(files.items()):z.writestr(k,v)
    with zipfile.ZipFile(a.output) as z:
        if set(z.namelist())!=set(files) or any(digest(z.read(k))!=digest(v) for k,v in files.items()):raise ValueError("archive readback")
    print("PLAMER_E10P_RESULT "+json.dumps(report|{"archive_sha256":filehash(a.output),"archive_bytes":a.output.stat().st_size},separators=(",",":")))
if __name__=="__main__":
    p=argparse.ArgumentParser()
    for n in ("clearance","output"):p.add_argument("--"+n,type=Path,required=True)
    main(p.parse_args())
