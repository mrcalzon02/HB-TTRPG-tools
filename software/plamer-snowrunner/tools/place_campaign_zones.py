"""E10r: position all seven new campaign locators in editable map source copies.
Conservative nonoverlap geometry; terrain grade and physical access remain unverified.
"""
import argparse,copy,json,math,re,zipfile
from pathlib import Path
import xml.etree.ElementTree as ET
from active_logistics_audit import filehash,digest
from clearance_campaign import MAPS,mid,ref,unique,validate_graph,enc
from mission_catalog import refs
from assemble_editor_region import remap
BASE="564808c456c68ce9f67e531ca9d8a4be2c2404d98ae08027870b2aca73ca030c"
CAMPAIGN="9cf1cc252b4e5435dcbd851dd40f6817c11fd35286e53fde7383b74ddc1331a6"
NAMES={"lagner":"level_plamer_lagner_campaign","central":"level_plamer_central_campaign"}
HALF={"lagner":216,"central":624}
ANCHORS={"plm_clear_harbor":("Dock loading Lot","Harbor office"),"plm_clear_north":("Rock blockage","North Team"),"plm_clear_gateway":("From Lagner","Recovery"),"plm_clear_industrial":("Automotive Repair","Buford Workshop")}
def pair(s):
    x,y=s.strip("()").split(";");return float(x),float(y)
def geom(e):
    x,z=pair(e.get("Org"));l=float(e.get("LengthDiameter","1"));w=float(e.get("Width",str(l)))
    radius=l/2 if e.get("ShapeType")=="1" else math.hypot(l,w)/2
    if not all(math.isfinite(v) for v in (x,z,radius)) or radius<=0:raise ValueError("invalid locator geometry")
    return x,z,radius
def free(poses,occupied,half):
    for i,(x,z,r) in enumerate(poses):
        if max(abs(x),abs(z))+r+3>half:return False
        if any(math.hypot(x-u,z-v)<r+s+3 for u,v,s in occupied+poses[:i]):return False
    return True
def choose(anchor,relative,occupied,half):
    ax,az=anchor;best=None
    for radius in range(0,181,5):
        for j in range(24 if radius else 1):
            t=j*math.tau/24
            ox=ax+radius*math.cos(t);oz=az+radius*math.sin(t)
            for q in range(4):
                ang=q*math.pi/2;c=math.cos(ang);s=math.sin(ang)
                poses=[(round(ox+x*c-z*s,3),round(oz+x*s+z*c,3),r) for x,z,r in relative]
                if free(poses,occupied,half):
                    score=(radius,q,j)
                    if best is None or score<best[0]:best=(score,poses,q)
        if best:return best[1:]
    raise ValueError("no bounded staging position near anchor")
def add_group(nodes,root,anchor,occupied,half):
    rel=[geom(e) for e in nodes]
    poses,q=choose(anchor,rel,occupied,half)
    out=[]
    for e,(x,z,r) in zip(nodes,poses):
        n=copy.deepcopy(e);n.set("Org",f"({x:.3f}; {z:.3f})")
        dx,dz=pair(n.get("Dir","(1; 0)"));ang=q*math.pi/2
        n.set("Dir",f"({dx*math.cos(ang)-dz*math.sin(ang):.8f}; {dx*math.sin(ang)+dz*math.cos(ang):.8f})")
        root.append(n);occupied.append((x,z,r))
        out.append({"id":n.get("Id"),"x":x,"z":z,"radius":r})
    return out
def load_verified(z,manifest):
    rows=json.loads(z.read(manifest))["entries"]
    for e in rows:
        if digest(z.read(e["path"]))!=e["sha256"]:raise ValueError("archive member drift "+e["path"])
def main(a):
    if filehash(a.base)!=BASE or filehash(a.campaign)!=CAMPAIGN:raise ValueError("pinned archive drift")
    files={};placements=[];counts={}
    mapping={MAPS[k]:NAMES[k] for k in MAPS}|{"Plamer_editor_recovery":"Plamer_campaign_editor"}
    with zipfile.ZipFile(a.base) as b,zipfile.ZipFile(a.campaign) as c:
        load_verified(b,"handoff-manifest.json");load_verified(c,"manifest.json")
        clearance=json.loads(c.read("clearance-tree.json"))["placement_manifest"]
        steel=json.loads(c.read("steel-depot-manifest.json"))
        for k,old in MAPS.items():
            pre="Media/prebuild/"+old;dest="Media/prebuild/"+NAMES[k]
            root=ET.fromstring(b.read(pre+"/_zones.xml"));original={e.get("Id"):ET.tostring(e) for e in root.findall("Zone")}
            occupied=[geom(e) for e in root.findall("Zone")]
            if len(original)!=(36 if k=="lagner" else 52):raise ValueError("original count drift")
            anchors={e.get("Id"):geom(e)[:2] for e in root.findall("Zone")}
            fragments=ET.fromstring(c.read("placement/"+k+"/_zones-fragment-UNPLACED.xml"))
            for e in fragments.findall("Zone"):
                ident=e.get("Id");choices=ANCHORS[ident]
                anchor=next((v for v in choices if v in anchors),None)
                if anchor is None:raise ValueError("anchor missing "+ident)
                placed=add_group([e],root,anchors[anchor],occupied,HALF[k])[0]
                m=next(v for v in clearance if v["zone"]==ident)
                placed.update({"map":k,"anchor":anchor,"model_tag":m["tag"],"model_asset":m["asset"],"model_placed":False})
                placements.append(placed)
            if k=="central":
                # Choose the city task giver rather than guessing map-centre coordinates.
                town="City Clearance"
                if town not in anchors:raise ValueError("city landmark absent")
                group=ET.fromstring(c.read("placement/central/steel-depot-zones-RELATIVE.xml"))
                for p in add_group(list(group),root,anchors[town],occupied,HALF[k]):
                    p.update({"map":k,"anchor":town,"model_placed":None});placements.append(p)
            for e in root.findall("Zone"):
                if e.get("Id") in original and ET.tostring(e)!=original[e.get("Id")]:raise ValueError("original locator altered")
            ids=[e.get("Id") for e in root.findall("Zone")]
            if len(ids)!=len(set(ids)):raise ValueError("duplicate locator")
            counts[k]=len(ids)
            for i in b.infolist():
                p=i.filename
                if p==pre+".xml":
                    data=b.read(i);out=data.replace(old.encode(),NAMES[k].encode())
                    if out.replace(NAMES[k].encode(),old.encode())!=data:raise ValueError("root rename inverse")
                    files[dest+".xml"]=out
                elif p.startswith(pre+"/") and p!=pre+"/_zones.xml":files[dest+p[len(pre):]]=b.read(i)
            files[dest+"/_zones.xml"]=ET.tostring(root,encoding="utf-8")
            for n in ("objective_settings.json","zone_settings.json"):
                v=remap(json.loads(c.read("candidate/maps/"+k+"/"+n)),mapping)
                files["Media/levels/"+NAMES[k]+"/"+n]=enc(v)
            local=json.loads(files["Media/levels/"+NAMES[k]+"/zone_settings.json"])["SslValue"]["zoneDesc"]
            if {v["name"] for v in local}!=set(ids):raise ValueError("local locator/config mismatch "+k)
        for n in ("regionDesc.json","objective_settings.json","zone_settings.json"):
            if n=="regionDesc.json":v=json.loads(b.read("region-import-candidate/"+n))
            else:v=json.loads(c.read("candidate/region/"+n))
            files["region-import-candidate/"+n]=enc(remap(v,mapping))
        obj=json.loads(files["region-import-candidate/objective_settings.json"])["SslValue"]
        all_obj=obj["contractsSettings"]+obj["tasksSettings"];validate_graph(all_obj)
        region=json.loads(files["region-import-candidate/zone_settings.json"])["SslValue"]["data"]["Plamer_campaign_editor"]["mapDescs"]
        known={}
        for k in MAPS:
            name=remap(mid(k),mapping)
            local=json.loads(files["Media/levels/"+NAMES[k]+"/zone_settings.json"])["SslValue"]["zoneDesc"]
            known[name]={v["name"] for v in local}|{v["name"] for v in unique(region,name)["zoneDesc"]}
        for o in all_obj:
            for r in refs(o):
                m,n=r.split(" || ",1)
                if n not in known.get(m,set()):raise ValueError("unresolved mission reference "+r)
        if len(all_obj)!=50 or counts!={"lagner":38,"central":57} or len(placements)!=7:raise ValueError("coverage drift")
        for n in ("clearance-tree.json","central-freight-catalog.json","steel-depot-manifest.json"):
            files["reference/"+n]=enc(remap(json.loads(c.read(n)),mapping))
    report={"schema":"plamer.e10r.positioned-campaign.v1","maps":NAMES,"region":"Plamer_campaign_editor","zone_counts":counts,"objectives":50,"placements":placements,"original_88_locators_unchanged":True,"native_editor_verified":False,"terrain_clearance_verified":False,"model_placement_verified":False,"installed":False}
    files["placement-manifest.json"]=enc(report)
    files["README.txt"]=("POSITIONED PLAMER CAMPAIGN SOURCE CANDIDATE\n"
      "Seven new locators are positioned within recovered map bounds near existing landmarks. Adjust them in the editor.\n"
      "Four new obstruction models still require physical placement using the tags and stock assets in placement-manifest.json.\n"
      "Existing original objective models/scenery are not fully reconstructed in editable sources.\n"
      "Do not replace the playable region. Native region import and compilation remain unverified.\n").encode()
    files["manifest.json"]=enc({"entries":[{"path":k,"sha256":digest(v),"bytes":len(v)} for k,v in sorted(files.items())]})
    with zipfile.ZipFile(a.output,"x",compression=zipfile.ZIP_DEFLATED) as z:
        for k,v in sorted(files.items()):z.writestr(k,v)
    with zipfile.ZipFile(a.output) as z:
        if set(z.namelist())!=set(files) or any(digest(z.read(k))!=digest(v) for k,v in files.items()):raise ValueError("output readback")
    print("PLAMER_E10R_RESULT "+json.dumps(report|{"archive_sha256":filehash(a.output),"archive_bytes":a.output.stat().st_size},separators=(",",":")))
if __name__=="__main__":
    p=argparse.ArgumentParser()
    for n in ("base","campaign","output"):p.add_argument("--"+n,type=Path,required=True)
    main(p.parse_args())
