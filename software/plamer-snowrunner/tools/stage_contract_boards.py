"""E10j: build isolated, native-source-shaped staging boards and objective-model picklists.
Do not install, launch, alter playable sources, or claim offshore/physical placement.
"""
import argparse,collections,copy,json,math,re,zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from active_logistics_audit import filehash,digest
from installed_cargo_catalog import read_xml
from mission_catalog import refs
BASE="564808c456c68ce9f67e531ca9d8a4be2c2404d98ae08027870b2aca73ca030c"
LIB="f65b1438d68e8a3370813712c523c109d5f8739f61c7fc02a6885899445a3c8d"
MAPS={"lagner":("level_plamer_e04_full_lagner_47897672822",216),"central":("level_plamer_e04_full_central_47893071899",624)}
PREFIX="~#@%$`*"
def enc(o):return (json.dumps(o,indent=2,ensure_ascii=False)+"\n").encode()
def xml(b):
    if re.search(br"<!\s*(DOCTYPE|ENTITY)",b,re.I):raise ValueError("unsafe XML")
    return ET.fromstring(b)
def put(files,k,v):
    if k in files:raise ValueError("duplicate output "+k)
    files[k]=v
def extent(e):
    a=float(e.get("LengthDiameter","1"));b=float(e.get("Width","1"))
    if not all(math.isfinite(v) and v>0 for v in (a,b)):raise ValueError("invalid zone extent")
    return math.hypot(a,b)/2
def group_layout(nodes,half):
    # Use conservative circumscribed envelopes, a clear gap, and a bounded
    # rectangular board. One template stays grouped; large templates get a page.
    gap=8;limit=2*half-32;rows=[];x=0;z=0;row_h=0;max_x=0
    for e in nodes:
        d=extent(e);w=2*d+gap
        if w>limit:raise ValueError("locator exceeds board capacity")
        if x+w>limit:x=0;z+=row_h;row_h=0
        rows.append((e,x+w/2,z+w/2,d));x+=w;row_h=max(row_h,w);max_x=max(max_x,x)
    h=z+row_h
    if h>limit:raise ValueError("template group exceeds board")
    return rows,max_x,h
def pack(groups,half):
    # Shelf pack whole groups into one or more pages without overlapping.
    limit=2*half-16;pages=[]
    for ident,nodes in groups:
        rows,w,h=group_layout(nodes,half);w+=8;h+=8
        if w>limit or h>limit:raise ValueError("group too large")
        if not pages:pages.append({"groups":[],"x":0,"z":0,"rh":0})
        p=pages[-1]
        if p["x"]+w>limit:p["x"]=0;p["z"]+=p["rh"];p["rh"]=0
        if p["z"]+h>limit:
            p={"groups":[],"x":0,"z":0,"rh":0};pages.append(p)
        ox=-half+8+p["x"]+4;oz=-half+8+p["z"]+4
        p["groups"].append((ident,[(e,ox+x,oz+z,d) for e,x,z,d in rows]))
        p["x"]+=w;p["rh"]=max(p["rh"],h)
    return pages
def model_catalog(p):
    result=[]
    with zipfile.ZipFile(p) as z:
        for i in z.infolist():
            name=i.filename.replace(chr(92),"/")
            if not re.search(r"(?:^|/)classes/models/",name,re.I) or not name.lower().endswith(".xml"):continue
            if "objective" not in name.lower():continue
            r=read_xml(z,i)
            if r is None:continue
            states={e.get("Name"):{"default":e.get("IsDefault","").lower()=="true","has_collision":any(c.tag=="CdtMesh" for c in e.iter())} for e in r.iter("Subset") if e.get("Name")}
            if states.get("stage_visible",{}).get("default") and states["stage_visible"]["has_collision"] and "stage_hidden" in states and not states["stage_hidden"]["has_collision"]:
                result.append({"asset":Path(name).stem,"dlc":"/_dlc/" in name.lower(),"states":states})
    return sorted(result,key=lambda v:(v["dlc"],v["asset"]))
def main(a):
    if filehash(a.handoff)!=BASE or filehash(a.library)!=LIB:raise ValueError("pinned inputs mismatch")
    files={};report={"boards":[],"model_bindings":[],"native_editor_verified":False,"offshore_verified":False,"installed":False}
    with zipfile.ZipFile(a.library) as lib,zipfile.ZipFile(a.handoff) as base:
        for z,m in ((lib,"manifest.json"),(base,"handoff-manifest.json")):
            manifest=json.loads(z.read(m))
            for e in manifest["entries"]:
                if digest(z.read(e["path"]))!=e["sha256"]:raise ValueError("input member drift")
        catalog=json.loads(lib.read("catalog.json"));groups={k:[] for k in MAPS}
        if len(catalog)!=21:raise ValueError("template count")
        for row in catalog:
            prefix=row["id"]+"_"
            dirs={n.split("/")[0] for n in lib.namelist() if n.startswith(prefix)}
            if len(dirs)!=1:raise ValueError("template folder")
            folder=dirs.pop()
            for key in MAPS:
                p=folder+"/"+key+"/_zones-local-staging.xml"
                if p in lib.namelist():
                    ns=list(xml(lib.read(p)))
                    if {e.get("Id") for e in ns}!={q["template"] for q in row["zones"] if q["map"]==key}:raise ValueError("template geometry set")
                    groups[key].append((row["id"],ns))
        assets=model_catalog(a.initial)
        if not assets:raise ValueError("no verified model-state candidates")
        for row in catalog:
            b=row.get("model_binding")
            if not b:continue
            # Rank only by asset name; all returned states were inspected.
            needles=("wood","log") if re.search(r"wood|log|bridge",row["name"]+" "+b["original_tag"],re.I) else ("rock","stone","debris","blockage")
            candidates=[x for x in assets if any(n in x["asset"].lower() for n in needles)]
            report["model_bindings"].append({"template":row["id"],"mission":row["name"],"tag":b["new_tag"],"required_states":b["states"],"candidates":candidates,"original_asset_identity_verified":False,"collision_runtime_verified":False})
        for key,(old,half) in MAPS.items():
            pages=pack(groups[key],half)
            for number,p in enumerate(pages,1):
                new="level_plamer_board_"+key+"_"+str(number)
                root=ET.Element("Zones");placements=[];seen=set()
                for ident,nodes in p["groups"]:
                    for e,x,z,d in nodes:
                        if abs(x)+d>half or abs(z)+d>half or e.get("Id") in seen:raise ValueError("invalid board footprint")
                        for q in placements:
                            if math.hypot(x-q["x"],z-q["z"])<d+q["radius"]-1e-5:raise ValueError("board overlap")
                        n=copy.deepcopy(e);n.set("Org","("+format(x,".9g")+"; "+format(z,".9g")+")");root.append(n)
                        seen.add(n.get("Id"));placements.append({"id":n.get("Id"),"template":ident,"x":x,"z":z,"radius":d})
                # A separate source copy, retaining terrain and other recovered source
                # payloads except mission vehicles, old zones, and root identifier.
                pre="Media/prebuild/"+old
                dest="boards/"+new+"/Media/prebuild/"+new
                copied=0
                for i in base.infolist():
                    if i.filename==pre+".xml":
                        r=base.read(i);r2=r.replace(old.encode(),new.encode())
                        if r2.replace(new.encode(),old.encode())!=r:raise ValueError("root rename inverse")
                        xml(r2);put(files,dest+".xml",r2);copied+=1
                    elif i.filename.startswith(pre+"/"):
                        rel=i.filename[len(pre)+1:]
                        if rel=="_zones.xml" or re.search(r"(?:^|/)Truck\.xml$",rel,re.I):continue
                        put(files,dest+"/"+rel,base.read(i));copied+=1
                if not copied:raise ValueError("source missing")
                put(files,dest+"/_zones.xml",ET.tostring(root,encoding="utf8"))
                # Empty local zone settings register locators without activating objectives.
                # Preserve known wrapper metadata from the accepted original.
                c=json.loads(base.read("Media/levels/"+old+"/zone_settings.json"))
                c["SslValue"]["name"]=PREFIX+new+PREFIX
                c["SslValue"]["zoneDesc"]=[{"name":x["id"],"props":{}} for x in placements]
                put(files,"boards/"+new+"/Media/levels/"+new+"/zone_settings.json",enc(c))
                report["boards"].append({"map":key,"page":number,"fixture":new,"groups":[g[0] for g in p["groups"]],"placements":placements,"source_files":copied+1,"native_placement_verified":False})
        # Every mission locator instance must be represented once across its map pages.
        expected={(q["map"],q["template"]) for row in catalog for q in row["zones"]}
        actual={(b["map"],q["id"]) for b in report["boards"] for q in b["placements"]}
        if expected!=actual or sum(len(b["placements"]) for b in report["boards"])!=len(expected):raise ValueError("board coverage")
    report["template_count"]=21;report["locator_instances"]=len(expected);report["model_template_count"]=len(report["model_bindings"])
    put(files,"board-manifest.json",enc(report))
    put(files,"README.txt",("PLAMER CONTRACT STAGING BOARDS - ISOLATED SOURCE COPIES\n"
        "Each board directory has a separate Media source layout with unique map identity and packed locator groups.\n"
        "Import one board into an isolated editor workspace. Source copies contain recovered terrain, not full original scenery.\n"
        "No missions are active; use the contract library template JSON and place objective models using the tag picklist.\n"
        "Board positions are geometric staging coordinates, NOT verified offshore or on traversable terrain.\n"
        "Do not replace the playable region. Native editor round-trip still required.\n").encode())
    with zipfile.ZipFile(a.output,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for k,b in sorted(files.items()):z.writestr(k,b)
    with zipfile.ZipFile(a.output) as z:
        if set(z.namelist())!=set(files) or any(digest(z.read(k))!=digest(v) for k,v in files.items()):raise ValueError("archive readback")
    print("PLAMER_E10J_RESULT "+json.dumps({k:v for k,v in report.items() if k!="boards"}|{"boards":[{k:v for k,v in b.items() if k!="placements"}|{"locators":len(b["placements"])} for b in report["boards"]],"entries":len(files),"archive_sha256":filehash(a.output),"archive_bytes":a.output.stat().st_size},separators=(",",":")))
def self_test():
    e=xml(b'<Zone Id="a" LengthDiameter="10" Width="6"/>')
    g=pack([("a",[e,e]),("b",[e])],30)
    assert len(g)>=1 and sum(len(p["groups"]) for p in g)==2
    print("PLAMER_E10J_SELF_TEST_PASS")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true")
    for n in ("handoff","library","initial","output"):p.add_argument("--"+n,type=Path)
    a=p.parse_args()
    if a.self_test:self_test()
    else:main(a)
