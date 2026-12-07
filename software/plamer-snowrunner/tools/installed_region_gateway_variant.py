"""Actual E09c region, reversible Lagner gateway variant; offline only."""
import argparse,copy,io,json,zipfile
from pathlib import Path
from preserve import ensure_path,digest
from layer_scale_audit import verified_json
from compiled_logistics_candidate import inventory,read,sha,rebuild,exact_member
from zone_geometry_recover import emit

REGION_SHA="8665d15dfe872a85078b5d9ecad17d356440d2de569eb6ddefca796d5e67d607"
RECEIPT_SHA="f092102e38e3f1a3c2cf709889fea40caeba5d9d655edab61c9b7e9bd5e6f998"
PORT_SHA="d9d241565bfbb3987a78e9a8aec05b15e540b2c5cc151af47f9258692f64fd55"
FIELDS=("extraZoneToPlaceTrucks","extraZoneToPlaceWinch")
GATE="ZonePropertyGateway"
def unique(rows,name):
    found=[r for r in rows if r["name"]==name]
    if len(found)!=1:raise ValueError("nonunique record "+name)
    return found[0]
def decorated(n):return "~#@%$\x60*"+n+"~#@%$\x60*"
def patch(region,local,central,aliases):
    orig=copy.deepcopy((region,local,central))
    out,loc,cen=copy.deepcopy(orig)
    maps=out["SslValue"]["data"][aliases["Plamer"]]["mapDescs"]
    a,b=aliases["lagnerbay"],aliases["level_central_plamer"]
    l=unique(maps,decorated(a));c=unique(maps,decorated(b))
    if loc["SslValue"]["name"]!=l["name"] or cen["SslValue"]["name"]!=c["name"]:raise ValueError("map identity")
    source="To Central";extra="From Central Extra"
    for rows in (loc["SslValue"]["zoneDesc"],l["zoneDesc"]):
        if unique(rows,extra)["props"]:raise ValueError("extra zone occupied by config")
    for rows in (cen["SslValue"]["zoneDesc"],c["zoneDesc"]):
        if unique(rows,"From Lagner")["props"]:raise ValueError("arrival props drift")
    g=unique(l["zoneDesc"],source)["props"][GATE]
    if g["levelZoneLink"]!=decorated(b)+" || From Lagner" or any(g.get(k)!="" for k in FIELDS):raise ValueError("gateway preconditions")
    local_match=[z for z in loc["SslValue"]["zoneDesc"] if z["name"]==source]
    if len(local_match)>1:raise ValueError("local departure ambiguity")
    lg=local_match[0]["props"].get(GATE) if local_match else None
    if lg is not None and lg!=g:raise ValueError("local mirror mismatch")
    for k in FIELDS:
        g[k]=extra
        if lg is not None:lg[k]=extra
    inverse=copy.deepcopy((out,loc,cen))
    il=unique(inverse[0]["SslValue"]["data"][aliases["Plamer"]]["mapDescs"],decorated(a))
    for k in FIELDS:
        unique(il["zoneDesc"],source)["props"][GATE][k]=""
        if lg is not None:unique(inverse[1]["SslValue"]["zoneDesc"],source)["props"][GATE][k]=""
    if inverse!=orig:raise ValueError("inverse semantic mismatch")
    return out,loc,{"fields":list(FIELDS),"source":"To Central","overflow":extra,"local_mirror_updated":lg is not None,"inverse_exact":True}
def encode(x):return (json.dumps(x,ensure_ascii=False,indent=2)+"\n").encode()
def main(a):
    r=verified_json(a.prior/"local-test-receipt.json",RECEIPT_SHA)
    q=verified_json(a.port/"port-arrival-audit.json",PORT_SHA)
    rows=[x for x in q["arrivals"] if x["destination_map"]=="lagnerbay" and x["arrival"]=="From Central"]
    if len(rows)!=1:raise ValueError("original arrival evidence")
    e=rows[0]["extra_candidate"]
    if e["id"]!="From Central Extra" or not e["meets_40_by_9"] or not e["empty_local_and_regional_props"] or e["arrival_relationship"]["planar_overlap_under_length_axis_assumption"]:raise ValueError("extra zone qualification")
    aliases=r["aliases"];root=ensure_path(a.prior/"local-test-region");src=ensure_path(root/(aliases["plamer.6"]+".zip"))
    if digest(src)!=REGION_SHA:raise ValueError("region drift")
    work=a.output.parent/"gateway-variant";work.mkdir(exist_ok=False)
    with zipfile.ZipFile(src) as z:
        cfg=exact_member(z,"zone_settings.json");outer=json.loads(read(z,cfg))
        inner={}
        for old in ("lagnerbay","level_central_plamer"):
            i=exact_member(z,aliases[old]+".pak");raw=read(z,i)
            p=ensure_path(root/i.filename)
            if sha(raw)!=digest(p) or sha(raw)!=r["archives"][old]["sha256"]:raise ValueError("nested archive drift")
            with zipfile.ZipFile(io.BytesIO(raw)) as n:
                j=exact_member(n,"zone_settings.json")
                inner[old]=(p,i.filename,j.filename,json.loads(read(n,j)))
        out,local,change=patch(outer,inner["lagnerbay"][3],inner["level_central_plamer"][3],aliases)
        repl={cfg.filename:encode(out)};inner_proof=None
        if change["local_mirror_updated"]:
            p,member,config,_=inner["lagnerbay"]
            dest=work/p.name;inner_proof=rebuild(p,dest,{config:encode(local)});repl[member]=dest.read_bytes()
    # Same internal IDs deliberately: offline alternate, never a parallel install.
    dst=work/src.name;proof=rebuild(src,dst,repl)
    if digest(src)!=REGION_SHA:raise ValueError("baseline modified")
    result={"schema":"plamer.e09e.gateway-variant.v1","baseline_sha256":REGION_SHA,"variant":str(dst),"sha256":proof["sha256"],"bytes":proof["bytes"],"changed_regional_members":proof["changed_members"],"all_other_payloads_exact":True,"local_mirror":None if inner_proof is None else inner_proof["changed_members"],"change":change,"central_overflow_unchanged":True,"same_internal_ids_as_installed_baseline":True,"installed":False,"physical_clearance_verified":False,"gameplay_verified":False}
    emit(a.output,result);print("PLAMER_E09E_GATEWAY_VARIANT "+json.dumps(result,separators=(",",":")))
def self_test():
    aliases={"lagnerbay":"lgn911204","level_central_plamer":"level_plamer_t911204","Plamer":"Plamer_test"}
    a,b=decorated(aliases["lagnerbay"]),decorated(aliases["level_central_plamer"])
    l={"name":a,"zoneDesc":[{"name":"To Central","props":{}},{"name":"From Central Extra","props":{}}]}
    c={"name":b,"zoneDesc":[{"name":"From Lagner","props":{}}]}
    r=copy.deepcopy(l);r["zoneDesc"][0]["props"][GATE]={"levelZoneLink":b+" || From Lagner",**{k:"" for k in FIELDS}}
    reg={"SslValue":{"data":{"Plamer_test":{"mapDescs":[r,copy.deepcopy(c)]}}}}
    out,loc,proof=patch(reg,{"SslValue":l},{"SslValue":c},aliases)
    assert proof["inverse_exact"] and not proof["local_mirror_updated"] and loc=={"SslValue":l}
    assert unique(out["SslValue"]["data"]["Plamer_test"]["mapDescs"][0]["zoneDesc"],"To Central")["props"][GATE][FIELDS[0]]=="From Central Extra"
    print("PLAMER_E09E_SELF_TEST_PASS")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true")
    for k in ("prior","port","output"):p.add_argument("--"+k,type=Path)
    a=p.parse_args()
    if a.self_test:self_test()
    else:main(a)
