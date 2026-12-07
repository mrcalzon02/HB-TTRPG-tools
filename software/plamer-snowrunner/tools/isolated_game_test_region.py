"""Construct distinct compiled test region, without touching current local mods/saves."""
import argparse,copy,json,re,zipfile
from pathlib import Path
from compiled_logistics_candidate import inventory,read,sha
from preserve import ensure_path,digest
from island_restore import root_media
from layer_scale_audit import verified_json
from zone_geometry_recover import emit
RECEIPT="0488bc6e3e95908638b1adadff0a7765bd44e784ab4e139c5dd2d8c54395fceb"
OUTER="0747679098207016701e2eeb51f46759deb344032fc10bbe160797a4097c5ea5"
INNER={"lagnerbay":"35f52e636bc7c9a69961be1a2f5fc09195597b716bddf01be075290b31168b13","level_central_plamer":"22f4ae8b9509ca10fb0557f851bea0feef45ddefd41dd8f151ec869edd8e4e3f"}
def rename(s,names):
    return re.sub(r"(?<![A-Za-z0-9_])(?:"+ "|".join(re.escape(k) for k in sorted(names,key=len,reverse=True))+r")(?![A-Za-z0-9_])",lambda m:names[m.group()],s)
def transform(x,names):
    if isinstance(x,str):return rename(x,names)
    if isinstance(x,list):return [transform(v,names) for v in x]
    if isinstance(x,dict):
        r={rename(k,names):transform(v,names) for k,v in x.items()}
        if len(r)!=len(x):raise ValueError("JSON key collision")
        return r
    return x
def alias_json(b,names):
    x=json.loads(b);y=transform(x,names)
    if transform(y,{v:k for k,v in names.items()})!=x:raise ValueError("alias inverse proof failed")
    return (json.dumps(y,ensure_ascii=False,indent=2)+"\n").encode() if x!=y else b
def alias_load_list(b,names):
    # The console load list can be textual or a compiled list. Only alter
    # independently reversible text with recognizable file/path tokens.
    if len(b)>4*1024**2:raise ValueError("load list size")
    enc="utf-8"
    if b.startswith(b"\xff\xfe"):enc="utf-16le"
    elif b.startswith(b"\xfe\xff"):enc="utf-16be"
    try:t=b.decode(enc)
    except UnicodeError:
        print("PLAMER_E07D_LOAD_LIST_HEADER "+b[:512].hex())
        raise ValueError("load list encoding not qualified")
    if any(ord(c)<32 and c not in "\r\n\t" for c in t):
        print("PLAMER_E07D_LOAD_LIST_HEADER "+b[:512].hex())
        raise ValueError("load list binary structure not qualified")
    changed=rename(t,names)
    if rename(changed,{v:k for k,v in names.items()})!=t:raise ValueError("load list inverse proof")
    if any(k in changed for k in INNER):raise ValueError("unresolved original load-list map ID")
    out=changed.encode(enc)
    if t.encode(enc)!=b:raise ValueError("load list original encoding mismatch")
    print("PLAMER_E07D_LOAD_LIST "+json.dumps({"encoding":enc,"bytes":len(b),"changed":out!=b,"inverse_exact":True,"lines":len(t.splitlines())}))
    return out
def leaf(x):return x.replace(chr(92),"/").rsplit("/",1)[-1]
def build(src,dst,names,nested=None):
    expected={};changes=[]
    with zipfile.ZipFile(src) as old,zipfile.ZipFile(dst,"x",allowZip64=True) as new:
        new.comment=old.comment
        for i in inventory(old):
            b=read(old,i);key=leaf(i.filename);target=rename(i.filename,names)
            if nested is not None and key in nested:data=nested[key]
            elif i.filename.lower().endswith(".json"):data=alias_json(b,names)
            elif key.lower().endswith(".load_list"):data=alias_load_list(b,names)
            else:
                hits=[k for k in INNER if k.encode() in b or k.encode("utf-16le") in b]
                if hits:raise ValueError("opaque map reference "+i.filename+" "+str(hits))
                data=b
            if target in expected:raise ValueError("archive name collision")
            info=copy.copy(i);info.filename=target;info.extra=b""
            new.writestr(info,data);expected[target]=sha(data)
            if target!=i.filename or data!=b:changes.append({"old":i.filename,"new":target,"payload_changed":data!=b})
    with zipfile.ZipFile(dst) as z:
        if set(expected)!={i.filename for i in inventory(z)} or any(sha(read(z,i))!=expected[i.filename] for i in inventory(z)):raise ValueError("archive readback")
    return {"file":str(dst),"bytes":dst.stat().st_size,"sha256":digest(dst),"changes":changes,"members":len(expected)}
def self_test():
    names={"lagnerbay":"level_test_a","Plamer":"Plamer_test"}
    a=b'{"Plamer":{"link":"~#@%$\u0060*lagnerbay~#@%$\u0060* || Garage"}}'
    b=alias_json(a,names)
    assert "level_test_a" in json.loads(b)["Plamer_test"]["link"]
    assert json.loads(alias_json(b,{v:k for k,v in names.items()}))==json.loads(a)
    assert rename("notlagnerbay",names)=="notlagnerbay"
    assert alias_load_list(b"levels/lagnerbay.pak\r\n",names)==b"levels/level_test_a.pak\r\n"
    print("PLAMER_E07D_SELF_TEST_PASS")
def main(a):
    r=verified_json(a.prior/"compiled-logistics-receipt.json",RECEIPT)
    if not r["original_packages_unchanged"] or not r["all_nonreplacement_payloads_exact"]:raise ValueError("candidate proof")
    source=ensure_path(a.prior/"compiled-logistics-candidate")
    outer=ensure_path(source/"plamer.6-logistics-candidate.zip")
    if digest(outer)!=OUTER or not re.fullmatch(r"[0-9]{5,15}",a.run):raise ValueError("candidate/run identity")
    names={"lagnerbay":"level_plamer_test_lagner_"+a.run,"level_central_plamer":"level_plamer_test_central_"+a.run,"Plamer":"Plamer_test_"+a.run,"plamer.6":"plamer_test_"+a.run}
    work=a.output.parent/"local-test-region";work.mkdir(exist_ok=False)
    reports={};nested={}
    for old,h in INNER.items():
        p=ensure_path(source/(old+".pak"))
        if digest(p)!=h:raise ValueError("inner candidate drift")
        dest=work/(names[old]+".pak")
        reports[old]=build(p,dest,names);nested[old+".pak"]=dest.read_bytes()
    region=work/(names["plamer.6"]+".zip")
    reports["region"]=build(outer,region,names,nested)
    with zipfile.ZipFile(region) as z:
        for k,b in nested.items():
            matches=[i for i in inventory(z) if leaf(i.filename)==rename(k,names)]
            if len(matches)!=1 or sha(read(z,matches[0]))!=sha(b):raise ValueError("nested alias drift")
    mods=ensure_path(root_media()/"Mods")
    files=[work/(names[k]+".pak") for k in INNER]+[region]
    if any((mods/p.name).exists() for p in files):raise FileExistsError("local mod collision")
    out={"schema":"plamer.e07d.local-test-region.v1","aliases":names,"archives":reports,"local_mod_directory":str(mods),"test_files":[{"name":p.name,"path":str(p),"bytes":p.stat().st_size,"sha256":digest(p)} for p in files],"candidate_installed":False,"gameplay_verified":False,"save_modified":False}
    emit(a.output,out);print("PLAMER_E07D_ALIAS "+json.dumps(out,separators=(",",":")))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true");p.add_argument("--prior",type=Path);p.add_argument("--output",type=Path);p.add_argument("--run")
    a=p.parse_args()
    if a.self_test:self_test()
    else:main(a)
