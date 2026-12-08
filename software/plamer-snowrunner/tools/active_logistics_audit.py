"""E10a: inspect the installed, user-playtested regional package, not a synthetic map.
Read-only. Generate an actionable facility/contract test queue from actual data.
"""
import argparse, collections, hashlib, io, json, math, re, struct, zipfile
from pathlib import Path
FILES={"lgn911204.pak":"9f951d4c5d2869764e52a50e610c5a519a3ecd9ee26051c2e69da40fddc98174","level_plamer_t911204.pak":"69b99daf15c740bfcf25f6e5ddc9593314e968da3dc0172b74f8ee91be562abc","plamer_test_47944911204.zip":"8665d15dfe872a85078b5d9ecad17d356440d2de569eb6ddefca796d5e67d607"}
PROPS={"ZonePropertyCargoLoading","ZonePropertyManualLoading","ZonePropertyTrailerAttach","ZonePropertyStorehouseCraft","ZonePropertyGateway"}
LINKS={"globalZoneId","globalZoneDeliveryId","interactionZoneUid","interactionZoneId","additionalUnloadZones","additionalDeliveryZones"}
def digest(b):return hashlib.sha256(b).hexdigest()
def filehash(p):
    with p.open("rb") as f:
        h=hashlib.sha256()
        for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
        return h.hexdigest()
def member(z,name,cap=8*1024**2):
    found=[i for i in z.infolist() if i.filename.replace(chr(92),"/").rsplit("/",1)[-1]==name]
    if len(found)!=1 or found[0].file_size>cap:raise ValueError("member absent, ambiguous or oversized: "+name)
    return z.read(found[0])
def rows(x):
    r={}
    for v in x:
        if v["name"] in r:raise ValueError("duplicate zone "+v["name"])
        r[v["name"]]=v["props"]
    return r
def geometry(b,name,half):
    k=name.encode()+b"\0";start=0;found=[]
    while True:
        i=b.find(k,start)
        if i<0:break
        start=i+len(k);e=start
        if i<22 or e+50>len(b) or struct.unpack_from("<H",b,i-2)[0]!=len(k):continue
        a={n:struct.unpack_from("<f",b,p)[0] for n,p in {"x":i-22,"z":i-18,"dx":i-14,"dz":i-10,"height":e+10,"length":e+42,"width":e+46}.items()}
        if all(math.isfinite(x) for x in a.values()) and abs(a["x"])<=half+10 and abs(a["z"])<=half+10 and .1<=a["length"]<=2*half and .1<=a["width"]<=2*half and 0<=a["height"]<=2000 and .95<=math.hypot(a["dx"],a["dz"])<=1.05:found.append(a)
    return {"plausible_records":len(found),"geometry":found[0] if len(found)==1 else None}
def walk(x,path="$"):
    q=[(x,path)];n=0
    while q:
        v,p=q.pop();n+=1
        if n>150000:raise ValueError("traversal cap")
        yield v,p
        if isinstance(v,dict):q.extend((c,p+"."+k) for k,c in v.items())
        elif isinstance(v,list):q.extend((c,p+"["+str(i)+"]") for i,c in enumerate(v))
def compare(local,regional,scene,half):
    ids=set(local)|set(regional);g={n:geometry(scene,n,half) for n in sorted(ids)}
    out=[]
    for n in sorted(ids):
        for prop in sorted(set(local.get(n,{}))|set(regional.get(n,{}))):
            if prop not in PROPS:continue
            l=local.get(n,{}).get(prop);r=regional.get(n,{}).get(prop);v=r if r is not None else l
            if not isinstance(v,dict):continue
            target=v.get("platformId");issues=[]
            if l is not None and r is not None and l!=r:issues.append("local-regional-property-disagreement")
            if g[n]["geometry"] is None:issues.append("facility-geometry-not-unique")
            if target:
                if target not in ids:issues.append("platform-not-configured")
                elif g[target]["geometry"] is None:issues.append("platform-geometry-not-unique")
                elif n==target:issues.append("facility-platform-same-zone")
                if target in ids and not any("ZonePropertyManualLoading" in d.get(target,{}) for d in (local,regional)):issues.append("platform-without-manual-loading-property-review")
            out.append({"zone":n,"property":prop,"scope":"both" if l is not None and r is not None else "regional" if r is not None else "local","settings":v,"geometry":g[n],"platform":target,"platform_geometry":g.get(target),"issues":issues})
    return out,g
def main(a):
    mods=a.mods
    for name,h in FILES.items():
        p=mods/name
        if not p.is_file() or p.is_symlink() or filehash(p)!=h:raise ValueError("installed baseline mismatch "+name)
    result={"schema":"plamer.e10a.active-logistics.v1","baseline":FILES,"maps":{},"objective_zone_references":[],"writes_to_game":False,"terrain_modified":False}
    with zipfile.ZipFile(mods/"plamer_test_47944911204.zip") as z:
        reg=json.loads(member(z,"zone_settings.json"))["SslValue"]["data"]["Plamer_test_47944911204"]["mapDescs"]
        objectives=[("region",json.loads(member(z,"objective_settings.json")))]
        known={}
        for alias,half in [("lgn911204",216),("level_plamer_t911204",624)]:
            raw=member(z,alias+".pak",200*1024**2)
            if digest(raw)!=FILES[alias+".pak"]:raise ValueError("nested package drift")
            with zipfile.ZipFile(io.BytesIO(raw)) as inner:
                local=json.loads(member(inner,"zone_settings.json"))["SslValue"]
                matches=[m for m in reg if m["name"]==local["name"]]
                if len(matches)!=1:raise ValueError("regional map identity")
                loc=rows(local["zoneDesc"]);region=rows(matches[0]["zoneDesc"]);known[local["name"]]=set(loc)|set(region)
                facilities,g=compare(loc,region,member(inner,"data_for_ssl.bin"),half)
                objectives.append((alias,json.loads(member(inner,"objective_settings.json"))))
                result["maps"][alias]={"zone_count":len(g),"unique_geometry_count":sum(v["geometry"] is not None for v in g.values()),"facilities":facilities}
        for scope,obj in objectives:
            for v,p in walk(obj):
                if not isinstance(v,dict):continue
                for k,x in v.items():
                    if k not in LINKS or not x:continue
                    values=x if isinstance(x,list) else [x]
                    for value in values:
                        if not isinstance(value,str):continue
                        if " || " in value:
                            mapid,zone=value.split(" || ",1)
                            status="resolved" if zone in known.get(mapid,set()) else "unresolved"
                        else:
                            candidates=[m for m,zones in known.items() if value in zones]
                            status="present-in-one-map" if len(candidates)==1 else "ambiguous-map" if candidates else "not-a-known-zone-review"
                        result["objective_zone_references"].append({"scope":scope,"path":p+"."+k,"value":value,"status":status})
    result["test_queue"]=[{"map":m,"zone":f["zone"],"property":f["property"],"platform":f["platform"],"issues":f["issues"]} for m,v in result["maps"].items() for f in v["facilities"] if f["property"] in PROPS-{"ZonePropertyManualLoading"}]
    if any(filehash(mods/n)!=h for n,h in FILES.items()):raise ValueError("baseline changed during audit")
    with a.output.open("x",encoding="utf8") as f:json.dump(result,f,indent=2,allow_nan=False)
    print("PLAMER_E10A_QUEUE "+json.dumps(result["test_queue"],separators=(",",":")))
    print("PLAMER_E10A_SUMMARY "+json.dumps({"maps":{k:{"zone_count":v["zone_count"],"unique_geometry_count":v["unique_geometry_count"],"facility_count":len(v["facilities"])} for k,v in result["maps"].items()},"objective_refs":dict(collections.Counter(r["status"] for r in result["objective_zone_references"])),"writes_to_game":False},separators=(",",":")))
def self_test():
    b=bytearray(256);i=80;k=b"load\0";e=i+len(k);struct.pack_into("<H",b,i-2,len(k));b[i:e]=k
    for p,v in [(i-22,1),(i-18,2),(i-14,1),(i-10,0),(e+10,3),(e+42,10),(e+46,4)]:struct.pack_into("<f",b,p,v)
    assert geometry(b,"load",216)["geometry"]["length"]==10
    f,g=compare({"load":{"ZonePropertyCargoLoading":{"platformId":"missing"}}},{},b,216)
    assert f[0]["issues"]==["platform-not-configured"]
    assert geometry(b,"missing",216)["geometry"] is None
    print("PLAMER_E10A_SELF_TEST_PASS")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true");p.add_argument("--mods",type=Path);p.add_argument("--output",type=Path);a=p.parse_args()
    if a.self_test:self_test()
    else:main(a)
