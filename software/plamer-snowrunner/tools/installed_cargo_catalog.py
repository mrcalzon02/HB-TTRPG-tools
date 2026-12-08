"""E10c: local stock cargo/trailer definitions and actual region crafting quantities.
Read-only; export derived metadata, not stock XML or game assets.
"""
import argparse, collections, hashlib, io, json, re, zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from active_logistics_audit import FILES, filehash, member

CARGO_IDS={"CargoBarrels","CargoWoodenPlanks","CargoMetalPlanks","CargoServiceSpareParts","CargoVehiclesSpareParts","CargoCrateLarge"}
RELEVANT=re.compile(r"cargo|slot|capacity|trailer|socket|attach|trucktype|category|type|length|width|template|parent|pack|load|^file$|^name$|^count$|^value$|^size$",re.I)
VALUE=re.compile(r"^[A-Za-z0-9_ .:/;,+()<>-]{0,180}$")
def walk(x):
    q=[x]
    while q:
        v=q.pop();yield v
        if isinstance(v,dict):q.extend(v.values())
        elif isinstance(v,list):q.extend(v)
def parse_xml(raw):
    if len(raw)>1024*1024 or re.search(br"<!\s*(DOCTYPE|ENTITY)",raw.replace(b"\0",b""),re.I):raise ValueError("unsafe XML")
    t=raw.decode("utf-8-sig")
    t=re.sub(r"<\?xml[^?]*\?>","",t)
    return ET.fromstring("<Document>"+t+"</Document>")
def metadata(root):
    # Preserve actual game logistics attributes without truncation by physics,
    # lighting, or the hundreds of unrelated wheel/mesh records.
    out=[]
    tags={"GameData","AddonSlots","InstallSlot","InstallSocket","AddonSockets","Socket","LoadArea","RequiredAddon","_parent","Truck","TruckAddon","UiDesc","CargoSlots","CargoSlot","CargoType"}
    for e in root.iter():
        if e.tag not in tags and not any(re.search(r"cargo|slot|quantity|pack|loadtype",k,re.I) for k in e.attrib):continue
        attrs={k:v for k,v in e.attrib.items() if len(v)<=1024 and not any(ord(c)<32 for c in v)}
        out.append({"tag":e.tag,"attributes":attrs})
    if len(out)>4000:raise ValueError("metadata record cap")
    return out
def read_xml(z,i):
    if i.file_size>1024*1024 or i.flag_bits&1:return None
    try:return parse_xml(z.read(i))
    except (ET.ParseError,UnicodeError,ValueError):return None
def region_data(mods):
    for n,h in FILES.items():
        if filehash(mods/n)!=h:raise ValueError("installed baseline drift "+n)
    rows=[];refs=collections.Counter();ids=set(CARGO_IDS);contexts=[]
    with zipfile.ZipFile(mods/"plamer_test_47944911204.zip") as z:
        reg=json.loads(member(z,"zone_settings.json"))["SslValue"]["data"]["Plamer_test_47944911204"]["mapDescs"]
        for m in reg:
            for zone in m["zoneDesc"]:
                for name,settings in zone["props"].items():
                    if not isinstance(settings,dict):continue
                    if "craftSettings" in settings or "cargosSettings" in settings:
                        rows.append({"map":m["name"],"zone":zone["name"],"property":name,"settings":settings})
        obj=json.loads(member(z,"objective_settings.json"))
        for v in walk(obj):
            if not isinstance(v,dict):continue
            for k,x in v.items():
                if isinstance(x,str) and re.fullmatch(r"Cargo[A-Za-z0-9_]+",x):
                    ids.add(x);refs[x]+=1
                    contexts.append({"field":k,"cargo":x,"record":v})
    return rows,dict(refs),ids,contexts
def main(a):
    recipes,refs,ids,contexts=region_data(a.mods)
    cargo=[];trailers=[];scouts=[];templates=[];errors=[];other=[]
    with zipfile.ZipFile(a.initial) as z:
        infos=z.infolist()
        if len(infos)>150000:raise ValueError("archive entry cap")
        for i in infos:
            p=i.filename.replace(chr(92),"/");low=p.lower()
            if not low.endswith(".xml"):continue
            leaf=p.rsplit("/",1)[-1][:-4]
            is_cargo=bool(re.search(r"(?:^|/)classes/(?:cargo|cargos)/",low) or leaf.lower().startswith("cargo_"))
            is_trailer=bool(re.search(r"(?:^|/)classes/(?:trucks|trailers)/",low) and ("trailer" in leaf.lower() or "semitrailer" in leaf.lower()))
            is_truck=bool(re.search(r"(?:^|/)classes/trucks/",low) and not is_trailer)
            is_template=bool(("_templates/" in low) and any(k in low for k in ("truck","trailer","cargo")))
            if not any((is_cargo,is_trailer,is_truck,is_template)):continue
            root=read_xml(z,i)
            if root is None:
                if is_cargo or is_trailer:errors.append(p)
                continue
            m=metadata(root)
            if is_truck:
                # Scout categorization may be inherited; record direct indicators and parent references.
                if any("scout" in str(v).lower() for e in m for v in e["attributes"].values()):
                    scouts.append({"class":leaf,"metadata":m})
                continue
            row={"class":leaf,"path":p,"metadata":m}
            if is_cargo:cargo.append(row)
            elif is_trailer:trailers.append(row)
            elif is_template:templates.append(row)
    report={"schema":"plamer.e10d.cargo-catalog.v2","recipes":recipes,"objective_cargo_mentions":refs,"objective_cargo_contexts":contexts,"required_cargo_ids":sorted(ids),"cargo_classes":cargo,"trailer_classes":trailers,"scout_candidates":scouts,"template_metadata":templates,"unreadable_relevant_xml":errors,"gameplay_verified":False,"writes_to_game":False}
    if any(filehash(a.mods/n)!=h for n,h in FILES.items()):raise ValueError("installed baseline changed")
    with a.output.open("x",encoding="utf8") as f:json.dump(report,f,indent=2)
    print("PLAMER_E10C_RECIPE "+json.dumps({"recipes":recipes,"objective_cargo_mentions":refs,"ids":sorted(ids)},separators=(",",":")))
    print("PLAMER_E10C_CARGO "+json.dumps(cargo,separators=(",",":")))
    print("PLAMER_E10D_TRAILERS "+json.dumps([{"class":v["class"],"metadata":[m for m in v["metadata"] if m["tag"] in ("GameData","AddonSlots","InstallSocket","LoadArea","_parent","RequiredAddon")]} for v in trailers],separators=(",",":")))
    print("PLAMER_E10D_SCOUTS "+json.dumps([{"class":v["class"],"metadata":[m for m in v["metadata"] if m["tag"] in ("GameData","AddonSockets","Socket","_parent","Truck","RequiredAddon") and (m["tag"] in ("_parent","Truck") or any("scout" in str(x).lower() for x in m["attributes"].values()))]} for v in scouts],separators=(",",":")))
    print("PLAMER_E10D_OBJECTIVE_CONTEXTS "+json.dumps(contexts,separators=(",",":")))
    print("PLAMER_E10C_SUMMARY "+json.dumps({k:len(report[k]) for k in ("cargo_classes","trailer_classes","scout_candidates","template_metadata","unreadable_relevant_xml")}))
def self_test():
    r=parse_xml(b'<_parent File="scout_trailer"/><Truck><CargoSlots Count="2"/><AddonSlots Quantity="2" Type="Cargo"/><Socket Type="Scouting"/></Truck>')
    m=metadata(r);assert any(x["tag"]=="CargoSlots" for x in m)
    assert any(x["tag"]=="AddonSlots" and x["attributes"]["Quantity"]=="2" for x in m)
    assert any(x["attributes"].get("Type")=="Scouting" for x in m)
    try:parse_xml(b'<!DOCTYPE x [<!ENTITY a "x">]><x/>')
    except ValueError:pass
    else:raise AssertionError("DTD accepted")
    print("PLAMER_E10C_SELF_TEST_PASS")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true")
    for n in ("mods","initial","output"):p.add_argument("--"+n,type=Path)
    a=p.parse_args()
    if a.self_test:self_test()
    else:main(a)
