"""E04w: authenticate native generator saves and inspect multi-root Truck files.
Read-only. Native fragment syntax is a hypothesis until the actual file parses.
"""
import argparse,hashlib,json,re,xml.etree.ElementTree as ET
from pathlib import Path
from preserve import ensure_path,digest
from layer_scale_audit import verified_json
from named_zone_calibration import xml,read_scene_file
from zone_geometry_recover import emit
from island_restore import root_media
from cargo_zone_integration import terrain_hashes
from central_vehicle_piece_retry import decode
from vehicle_record_audit import close
RECEIPTS={
    "same-piece":("47761407359","5563f5996b3e77abafc450469f46536b2afc7b153b472b728f61b6ff99c5be4d","94f9ea585f41ff3aa019236f30cf57db2cbba82d61fe60f6a333ae16c9c0e28a"),
    "separate-piece":("47764614733","b8cb00d1b419a60161919926369e2495614a31d560a129cfb6fd8939ec1a9b35","3d329d7f0142c60a9884c2fcd55e85355760e3fce51084e27629b93b399b8e63")}
def parse_records(b):
    if len(b)>2*1024**2 or re.search(br"<!\s*(DOCTYPE|ENTITY)",b.replace(b"\0",b""),re.I):raise ValueError("unsafe XML")
    try:
        root=xml(b)
        return "document",list(root.iter("Truck"))
    except ET.ParseError as original:
        # Handle only standalone Truck fragments; never silently accept malformed XML.
        enc="utf-16" if b.startswith((b"\xff\xfe",b"\xfe\xff")) else "utf-8-sig"
        t=b.decode(enc)
        t=re.sub(r"^\s*<\?xml\s+[^?]*\?>","",t,count=1)
        if re.search(r"<\?xml|<!\s*(DOCTYPE|ENTITY)",t,re.I):raise ValueError("unsupported declaration")
        try:root=ET.fromstring("<NativeTruckFragments>"+t+"</NativeTruckFragments>")
        except ET.ParseError:raise original
        if (root.text or "").strip() or len(root)<2 or any(n.tag!="Truck" or (n.tail or "").strip() for n in root):raise original
        return "multiple-truck-fragments",list(root)
def semantic(node):
    # Canonical structural signature independent of attribute order and whitespace.
    return (node.tag,tuple(sorted(node.attrib.items())),(node.text or "").strip(),tuple(semantic(c) for c in node))
def collect(nodes,records,rel,mode):
    for n in records:
        nodes.setdefault(n.get("Id"),[]).append((n,rel,mode))
def duplicate_rows(nodes):
    return [{"id":ident,"count":len(rows),"locations":[{"path":p,"format":m} for _,p,m in rows],"identical_xml_semantics":all(semantic(n)==semantic(rows[0][0]) for n,_,_ in rows)} for ident,rows in nodes.items() if len(rows)>1]
def self_test():
    b=b'<Truck Id="one"/>\n<Truck Id="two"/>'
    assert parse_records(b)[0]=="multiple-truck-fragments"
    assert [n.get("Id") for n in parse_records(b)[1]]==["one","two"]
    assert parse_records(b'<Truck Id="one"/>')[0]=="document"
    for bad in (b'<Truck/><Broken/>',b'<Truck/><Truck>',b'<!DOCTYPE Truck><Truck/>'):
        try:parse_records(bad)
        except (ValueError,ET.ParseError):pass
        else:raise AssertionError("accepted invalid fragments")
    for _,s,o in RECEIPTS.values():assert re.fullmatch(r"[a-f0-9]{64}",s) and re.fullmatch(r"[a-f0-9]{64}",o)
    nodes={}
    mode,records=parse_records(b'<Truck Id="one" Type="model"/><Truck Id="two"/>')
    collect(nodes,records,"data/0_0/Truck.xml",mode)
    mode,records=parse_records(b'<Truck Type="model" Id="one"/>')
    collect(nodes,records,"data/0_0/Truck_1.xml",mode)
    d=duplicate_rows(nodes)
    assert len(d)==1 and d[0]["count"]==2 and d[0]["identical_xml_semantics"]
    collect(nodes,[ET.fromstring('<Truck Id="one" Type="wrong"/>')],"other.xml","document")
    assert not duplicate_rows(nodes)[0]["identical_xml_semantics"]
    print("PLAMER_E04X_SELF_TEST_PASS")
def audit(root,phase,receipt):
    run,ss,oo=receipt
    reports=root/("plamer-e04"+("t" if phase=="same-piece" else "v")+"-"+run+"-1-central")
    s=verified_json(reports/"central-zone-stage.json",ss);o=verified_json(reports/"central-zone-open.json",oo)
    name="level_plamer_e04_full_central_"+run
    if s["fixture"]!=name or o["fixture"]!=name or not o["locators_loaded"] or not o["scene_outputs_stable"] or o["warnings"] or o["save_modal"]:raise ValueError("receipt qualification")
    media=root_media();folder=ensure_path(media/"prebuild"/name);level=ensure_path(media/"levels"/name)
    if terrain_hashes(level,o,2497)!=s["baseline_payload_hashes"]:raise ValueError("terrain changed")
    scene=read_scene_file(level,o,"data_for_ssl.bin")
    nodes={};files=[];errors=[]
    paths=list(folder.rglob("*.xml"))
    if len(paths)>1000:raise ValueError("source bounds")
    for p in sorted(paths):
        ensure_path(p)
        if p.stat().st_size>2*1024**2:continue
        rel=p.relative_to(folder).as_posix();b=p.read_bytes()
        try:mode,records=parse_records(b)
        except (ET.ParseError,ValueError,UnicodeError) as exc:
            errors.append({"path":rel,"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"error":str(exc),"truck_open_count":len(re.findall(br"<Truck(?:\s|>)",b)),"truck_close_count":b.count(b"</Truck>"),"first_64_hex":b[:64].hex(),"last_64_hex":b[-64:].hex()});continue
        if records:files.append({"path":rel,"format":mode,"sha256":digest(p),"ids":[n.get("Id") for n in records]})
        collect(nodes,records,rel,mode)
    result=[]
    from vehicle_piece_calibration import vec
    for r in s["mission_vehicles"]:
        ident=r["id"];actual=decode(scene,ident,r["model"])
        compiled=all(close(actual[k],r[k]) for k in ("origin","direction","up"))
        row={"id":ident,"compiled_transform_verified":compiled,"source_transform_verified":False}
        copies=[]
        for n,rel,mode in nodes.get(ident,[]):
            p=n.find("Position")
            record={"path":rel,"format":mode,"model":n.get("Type"),"transform_matches":False}
            if p is not None:
                try:
                    vals={"origin":vec(p.get("Org")),"direction":vec(p.get("Dir","(1; 0; 0)")),"up":vec(p.get("Up","(0; 1; 0)"))}
                    record.update(transform=vals,transform_matches=n.get("Type")==r["model"] and all(close(vals[k],r[k]) for k in vals))
                except ValueError as exc:record["error"]=str(exc)
            copies.append(record)
        row.update(source_copies=copies,source_copy_count=len(copies),source_transform_verified=len(copies)==1 and copies[0]["transform_matches"],all_source_copies_match=bool(copies) and all(c["transform_matches"] for c in copies))
        result.append(row)
    duplicates=duplicate_rows(nodes)
    expected={r["id"] for r in s["mission_vehicles"]}
    accepted=set(nodes)==expected and not errors and not duplicates and all(r["compiled_transform_verified"] and r["source_transform_verified"] for r in result)
    # Every copy may be correct without the editable source being unique.
    return {"phase":phase,"fixture":name,"source_files":files,"parse_errors":errors,"duplicate_ids":duplicates,"unexpected_ids":sorted(str(k) for k in set(nodes)-expected),"vehicles":result,"source_and_compiled_transforms_verified":accepted,"terrain_payloads_unchanged":True,"native_warnings":0,"gameplay_verified":False}
def main(a):
    results=[]
    for k,v in RECEIPTS.items():
        try:
            row=audit(a.reports,k,v)
        except (ValueError,ET.ParseError,OSError,UnicodeError) as exc:
            row={"phase":k,"fixture":"level_plamer_e04_full_central_"+v[0],"audit_error":str(exc),"source_and_compiled_transforms_verified":False}
        results.append(row)
        print("PLAMER_E04X_CANDIDATE "+json.dumps(row,separators=(",",":")))
    out={"schema":"plamer.e04x.native-truck-fragment-audit.v1","candidates":results,"accepted_candidates":[r["fixture"] for r in results if r["source_and_compiled_transforms_verified"]],"original_islands_modified":False,"vehicle_flags_recovered":False,"gameplay_verified":False}
    emit(a.output,out);print("PLAMER_E04X_RESULT "+json.dumps(out,separators=(",",":")))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true");p.add_argument("--reports",type=Path);p.add_argument("--output",type=Path)
    a=p.parse_args()
    if a.self_test:self_test()
    else:main(a)
