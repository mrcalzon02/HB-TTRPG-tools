"""E05a: bounded original compiled vehicle inventory using calibrated record layout.
Catalog membership and orthonormal basis are evidence, not proof of every candidate.
Read-only; no owner scene or native candidate is modified.
"""
import argparse,collections,json,math,re,struct,zipfile
from pathlib import Path
from preserve import ensure_path
from layer_scale_audit import verified_json
from named_zone_calibration import owner_scene
from zone_geometry_recover import hits,emit
from vehicle_record_audit import triplet
from reference_audit import game_locations
from semantic_probe import load_configs,traverse
ACCEPT_SHA="3a977867f91d01bba96492818f5d14cd6be2564226c27438b172dec3ea9ec88b"
LAGNER_SHA="ccbec06a6dfffb55e3907be77ee11632695b79db4305e9688c4d757ebad16eb3"
MODELS=("tuz_166","trailer_generator")
def catalog():
    g=list(game_locations())
    if len(g)!=1 or g[0][1]!="26218478":raise ValueError("installed build drift")
    p=ensure_path(g[0][0]/"preload"/"paks"/"client"/"initial.pak")
    names=set()
    with zipfile.ZipFile(p) as z:
        infos=z.infolist()
        if len(infos)>100000:raise ValueError("catalog bounds")
        for item in infos:
            m=re.search(r"(?:^|/)classes/trucks/(?:[^/]+/)*([^/]+)\.xml$",item.filename.replace(chr(92),"/"),re.I)
            if m and re.fullmatch(r"[A-Za-z0-9_.-]{1,100}",m[1]):names.add(m[1])
    if not set(MODELS)<=names:raise ValueError("known original models absent")
    return names
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def basis(d,u):
    return d is not None and u is not None and abs(dot(d,d)-1)<.0002 and abs(dot(u,u)-1)<.0002 and abs(dot(d,u))<.0002
def string_at(b,p):
    if p<0 or p+2>len(b):return None
    n=struct.unpack_from("<H",b,p)[0];i=p+2;e=i+n
    if not 1<=n<=121 or e>len(b) or b[e-1]!=0:return None
    v=b[i:e-1]
    if not re.fullmatch(rb"[A-Za-z0-9_ .'/:-]*",v):return None
    return v.decode("ascii"),e
def scan(b,names,half):
    rows=[];rejected=collections.Counter()
    # Search known model strings, then require the observed consecutive
    # length-prefixed model and ID fields and complete transform basis.
    for model in sorted(names):
        for i in hits(b,model):
            model_end=i+len(model.encode("ascii"))+1
            x=string_at(b,model_end)
            if x is None:rejected["no-adjacent-id"]+=1;continue
            ident,e=x
            if e+134>len(b):rejected["record-bounds"]+=1;continue
            org=triplet(b,e+48);d=triplet(b,e+32);u=triplet(b,e+16)
            if org is None or not basis(d,u):rejected["invalid-basis"]+=1;continue
            if abs(org[0])>half+.001 or abs(org[2])>half+.001 or abs(org[1])>2000:rejected["outside-nominal-map"]+=1;continue
            rows.append({"model":model,"id":ident or None,"model_anchor":i,"record_after_id":e,"origin":org,"direction":d,"up":u,"lock_byte_hypothesis":b[e+133],"ground_byte_hypothesis":b[e+64],"native_reconstruction_verified":False})
            if len(rows)>5000:raise ValueError("vehicle candidate cap")
    rows.sort(key=lambda r:r["model_anchor"])
    return rows,dict(rejected)
def self_test():
    model=b"tuz_166\0";ident=b"test\0"
    b=bytearray(240);i=12;struct.pack_into("<H",b,i-2,len(model));b[i:i+len(model)]=model
    p=i+len(model);struct.pack_into("<H",b,p,len(ident));b[p+2:p+2+len(ident)]=ident;e=p+2+len(ident)
    struct.pack_into("<3f",b,e+16,0,1,0);struct.pack_into("<3f",b,e+32,1,0,0);struct.pack_into("<3f",b,e+48,5,6,7)
    r,_=scan(b,{"tuz_166"},216)
    assert len(r)==1 and r[0]["id"]=="test" and r[0]["origin"]==[5,6,7]
    struct.pack_into("<3f",b,e+32,1,1,0)
    assert not scan(b,{"tuz_166"},216)[0]
    print("PLAMER_E05A_SELF_TEST_PASS")
def main(a):
    c=verified_json(a.central,ACCEPT_SHA);l=verified_json(a.lagner,LAGNER_SHA)
    if c["accepted_candidates"]!=["level_plamer_e04_full_central_47764614733"] or l["fixture"]!="level_plamer_e04_full_lagner_47761407359" or l["native_locators"]!=36 or not l["owner_vehicle_transforms_applied"]:raise ValueError("accepted source proof")
    cfg=load_configs(a.audit);names=catalog()
    result={}
    for name,half,known in (("lagnerbay",216,{"testtuz":"tuz_166"}),("level_central_plamer",624,{"power1":"trailer_generator","power2":"trailer_generator"})):
        b=owner_scene(a,name,"data_for_ssl.bin");rows,rejected=scan(b,names,half)
        for ident,model in known.items():
            matched=[r for r in rows if r["id"]==ident and r["model"]==model]
            if len(matched)!=1:raise ValueError("known mission record failed inventory "+ident)
        counts=collections.Counter(r["id"] for r in rows if r["id"])
        for r in rows:
            ident=r["id"]
            r["known_mission_instance"]=ident in known
            r["same_id_count"]=counts[ident] if ident else None
            refs=[]
            if ident:
                for label,obj in cfg.items():
                    for v,path,_ in traverse(obj):
                        if isinstance(v,str) and v==ident:
                            refs.append({"config":label,"path":path})
                            if len(refs)>100:raise ValueError("reference cap")
            r["exact_config_references"]=refs
        result[name]={"scene_bytes":len(b),"vehicle_candidates":rows,"count":len(rows),"unnamed":sum(r["id"] is None for r in rows),"named":sum(r["id"] is not None for r in rows),"model_counts":dict(collections.Counter(r["model"] for r in rows)),"duplicate_named_ids":{k:v for k,v in counts.items() if v>1},"rejections":rejected}
    out={"schema":"plamer.e05a.original-vehicle-inventory.v1","installed_model_count":len(names),"maps":result,"known_mission_records_revalidated":True,"original_islands_modified":False,"gameplay_verified":False,"limits":"Catalog and transform filter may omit unknown custom models, non-ASCII identifiers, or other record layouts. Candidate records must be tested in native source before acceptance; flag bytes remain hypotheses."}
    emit(a.output,out);print("PLAMER_E05A_RESULT "+json.dumps(out,separators=(",",":"),allow_nan=False))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true")
    for n in ("central","lagner","snapshot","audit","output"):p.add_argument("--"+n,type=Path)
    a=p.parse_args()
    if a.self_test:self_test()
    else:main(a)
