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
    # E04j native calibration: three variable-length strings before body;
    # header shape is separate from the body IsWall flag.
    k=name.encode()+b"\0";start=0;found=[]
    while True:
        i=b.find(k,start)
        if i<0:break
        start=i+len(k);p=start
        if i<30 or struct.unpack_from("<H",b,i-2)[0]!=len(k):continue
        try:
            ty,shape=struct.unpack_from("<II",b,i-30)
            x,z,dx,dz,pre=struct.unpack_from("<5f",b,i-22)
            strings=[]
            for _ in range(3):
                n=struct.unpack_from("<H",b,p)[0];p+=2
                if not 1<=n<=512 or p+n>len(b) or b[p+n-1]!=0 or b"\0" in b[p:p+n-1]:raise ValueError("string")
                strings.append(b[p:p+n-1].decode("utf8"));p+=n
            if p+41>len(b):continue
            visible=b[p];height,border,scroll,*color=struct.unpack_from("<7f",b,p+1)
            wall=struct.unpack_from("<I",b,p+29)[0]
            length=struct.unpack_from("<f",b,p+33)[0]
            if shape==0:
                width,rounding=struct.unpack_from("<2f",b,p+37)
            elif shape==1 and struct.unpack_from("<I",b,p+37)[0]==2:
                width=length;rounding=None
            else:continue
            a={"x":x,"z":z,"dx":dx,"dz":dz,"height":height,"length":length,"width":width}
            if visible not in (0,1) or wall not in (0,1) or pre!=-1 or not all(0<=v<=1 for v in color):continue
            if not all(math.isfinite(v) for v in [*a.values(),border,scroll]):continue
            if abs(x)>half+10 or abs(z)>half+10 or not .95<=math.hypot(dx,dz)<=1.05 or not 0<=height<=2000 or not .1<=length<=2*half or not .1<=width<=2*half:continue
            found.append({**a,"shape":"circle" if shape==1 else "rectangle","wall":bool(wall),"record_type":ty,"offset":i,"strings":strings})
        except (ValueError,UnicodeError,struct.error):continue
    return {"plausible_records":len(found),"geometry":found[0] if len(found)==1 else None}
def overlap(a,b):
    if not a or not b or a["shape"]!="rectangle" or b["shape"]!="rectangle":return None
    def axes(r):
        n=math.hypot(r["dx"],r["dz"]);u=(r["dx"]/n,r["dz"]/n);return (u,(-u[1],u[0]))
    def dot(a,b):return sum(x*y for x,y in zip(a,b))
    A=axes(a);B=axes(b);delta=(b["x"]-a["x"],b["z"]-a["z"])
    def radius(r,ax,n):return abs(dot(ax[0],n))*r["length"]/2+abs(dot(ax[1],n))*r["width"]/2
    gap=max(abs(dot(delta,n))-radius(a,A,n)-radius(b,B,n) for n in A+B)
    return {"center_distance":math.hypot(*delta),"axis_gap":gap,"overlap":gap<0,"length_axis_assumed":True,"physical_clearance_verified":False}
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
            out.append({"zone":n,"property":prop,"scope":"both" if l is not None and r is not None else "regional" if r is not None else "local","settings":v,"geometry":g[n],"platform":target,"platform_geometry":g.get(target),"facility_platform_overlap":overlap(g[n]["geometry"],g.get(target,{}).get("geometry")),"issues":issues})
    return out,g
def main(a):
    mods=a.mods
    for name,h in FILES.items():
        p=mods/name
        if not p.is_file() or p.is_symlink() or filehash(p)!=h:raise ValueError("installed baseline mismatch "+name)
    result={"schema":"plamer.e10b.active-logistics.v2","baseline":FILES,"maps":{},"objective_zone_references":[],"writes_to_game":False,"terrain_modified":False}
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
                result["maps"][alias]={"zone_count":len(g),"unique_geometry_count":sum(v["geometry"] is not None for v in g.values()),"facilities":facilities,"zones":g}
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
    print("PLAMER_E10B_FACILITIES "+json.dumps({m:v["facilities"] for m,v in result["maps"].items()},separators=(",",":"),allow_nan=False))
    print("PLAMER_E10B_QUEUE "+json.dumps(result["test_queue"],separators=(",",":")))
    print("PLAMER_E10A_SUMMARY "+json.dumps({"maps":{k:{"zone_count":v["zone_count"],"unique_geometry_count":v["unique_geometry_count"],"facility_count":len(v["facilities"])} for k,v in result["maps"].items()},"objective_refs":dict(collections.Counter(r["status"] for r in result["objective_zone_references"])),"writes_to_game":False},separators=(",",":")))
def self_test():
    for labels in (["","",""],["icon","another","Workshop display name"]):
        b=bytearray(512);i=80;k=b"load\0";e=i+len(k);struct.pack_into("<H",b,i-2,len(k));b[i:e]=k
        struct.pack_into("<II5f",b,i-30,1,0,1,2,1,0,-1)
        p=e
        for label in labels:
            k=label.encode()+b"\0";struct.pack_into("<H",b,p,len(k));p+=2;b[p:p+len(k)]=k;p+=len(k)
        b[p]=1;struct.pack_into("<7fI3f",b,p+1,3,.75,-1,1,1,1,1,0,10,4,1.5)
        g=geometry(b,"load",216)["geometry"];assert g["length"]==10 and g["strings"]==labels
        f,_=compare({"load":{"ZonePropertyCargoLoading":{"platformId":"missing"}}},{},b,216)
        assert f[0]["issues"]==["platform-not-configured"]
        assert geometry(b,"missing",216)["geometry"] is None
        assert overlap(g,g)["overlap"] and not overlap(g,{**g,"x":30})["overlap"]
    print("PLAMER_E10B_SELF_TEST_PASS")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true");p.add_argument("--mods",type=Path);p.add_argument("--output",type=Path);a=p.parse_args()
    if a.self_test:self_test()
    else:main(a)
