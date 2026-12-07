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
    # Native E07e inventory qualified 16 references per island load list,
    # all in eight texture resource names, each repeated twice. Use only
    # equal-length substitutions so every binary offset/length stays fixed.
    if len(b)>4*1024**2:raise ValueError("load list size")
    prefix=b"<textures>\\pct\\"
    suffixes=(b"_blend_map__cmp.pct_header",b"_extrude_map.pct_header",b"_fog_height.pct_header",b"_height_map.pct_header",b"_map.pct_header",b"_snow_map.pct_header",b"_tint_map__cmp.pct_header",b"_water_height_map.pct_header")
    out=b;changes=[]
    for old in INNER:
        needle=old.encode("ascii");replacement=names[old].encode("ascii")
        if len(needle)!=len(replacement):raise ValueError("alias length drift")
        hits=b.count(needle)
        if not hits:continue
        if hits!=16:raise ValueError("unexpected binary map-name count "+old)
        observed=0
        for suffix in suffixes:
            full=prefix+needle+suffix
            n=b.count(full)
            if n!=2:raise ValueError("unqualified texture resource "+repr(suffix))
            out=out.replace(full,prefix+replacement+suffix)
            observed+=n
        if observed!=hits:raise ValueError("unqualified binary reference")
        changes.append({"old":old,"alias":names[old],"references":hits})
    if any(k.encode("ascii") in out for k in INNER):raise ValueError("remaining binary map reference")
    reverse=out
    for x in changes:
        reverse=reverse.replace(prefix+x["alias"].encode("ascii")+b"_",prefix+x["old"].encode("ascii")+b"_")
    if reverse!=b or len(out)!=len(b):raise ValueError("binary alias inverse/length proof failed")
    print("PLAMER_E09C_LOAD_LIST "+json.dumps({"bytes":len(b),"changes":changes,"inverse_exact":True,"length_unchanged":True}))
    return out
def alias_map_label(b,names):
    if len(b)>4096:raise ValueError("map label size")
    t=b.decode("utf-8")
    if any(ord(c)<32 and c not in "\r\n\t" for c in t):raise ValueError("map label not text")
    new=rename(t,names)
    if rename(new,{v:k for k,v in names.items()})!=t:raise ValueError("map label inverse")
    if any(k in new for k in INNER):raise ValueError("unresolved map label")
    return new.encode("utf-8")
def leaf(x):return x.replace(chr(92),"/").rsplit("/",1)[-1]
# Only exact console map packages are omitted. Never drop an unknown member.
def console_member(key):
    return any(re.fullmatch(re.escape(old)+r"_(?:xbox_one|xbox_series(?:_x(?:_s)?|_s)?|xbox_scarlett|playstation_[45]|ps[45]|nintendo_switch|switch|nx)\.pak",key,re.I) for old in INNER)
def resource_name(path,names):
    # Whole-token replacement alone misses texture basename prefixes followed
    # by underscores. Match only qualified map texture paths and PAK names.
    normalized=path.replace(chr(92),"/")
    m=re.fullmatch(r"(\[textures\]/pct/)("+ "|".join(re.escape(k) for k in INNER)+r")(_(?:blend_map__cmp|extrude_map|fog_height|height_map|map|snow_map|tint_map__cmp|water_height_map)\.pct(?:_header)?)",normalized,re.I)
    if m:
        original=m[2]
        if original not in names:raise ValueError("unqualified resource case")
        return path.replace(original+m[3],names[original]+m[3],1)
    return rename(path,names)
def build(src,dst,names,nested=None):
    expected={};changes=[];omitted=[]
    with zipfile.ZipFile(src) as old,zipfile.ZipFile(dst,"x",allowZip64=True) as new:
        new.comment=old.comment
        rows=inventory(old)
        if nested is not None:
            print("PLAMER_E09C_OUTER_INVENTORY "+json.dumps([{"name":i.filename,"bytes":i.file_size,"console":console_member(leaf(i.filename))} for i in rows],separators=(",",":")))
            if {leaf(i.filename) for i in rows if leaf(i.filename) in nested}!=set(nested):raise ValueError("missing PC map package")
        for i in rows:
            key=leaf(i.filename)
            if nested is not None and console_member(key):
                omitted.append({"member":i.filename,"sha256":sha(read(old,i)),"reason":"console-specific map archive; Windows test only"})
                continue
            b=read(old,i);target=resource_name(i.filename,names)
            if nested is not None and key in nested:data=nested[key]
            elif i.filename.lower().endswith(".json"):data=alias_json(b,names)
            elif key.lower().endswith(".load_list"):data=alias_load_list(b,names)
            elif key.lower()=="user_name_of_map.txt":data=alias_map_label(b,names)
            else:
                hits=[k for k in INNER if k.encode() in b or k.encode("utf-16le") in b]
                if hits:raise ValueError("opaque map reference "+i.filename+" "+str(hits))
                data=b
            if any(k in target for k in INNER):raise ValueError("unresolved original member name "+target)
            if target in expected:raise ValueError("archive name collision")
            info=copy.copy(i);info.filename=target;info.extra=b""
            new.writestr(info,data);expected[target]=sha(data)
            if target!=i.filename or data!=b:changes.append({"old":i.filename,"new":target,"payload_changed":data!=b})
    with zipfile.ZipFile(dst) as z:
        rows=inventory(z)
        if set(expected)!={i.filename for i in rows} or any(sha(read(z,i))!=expected[i.filename] for i in rows):raise ValueError("archive readback")
        if nested is None:
            # Require the actual load-list aliases to resolve to members,
            # including every referenced texture header AND payload.
            nameset={i.filename.replace(chr(92),"/") for i in rows}
            for i in rows:
                if not leaf(i.filename).lower().endswith(".load_list"):continue
                raw=read(z,i)
                for alias in (names[k] for k in INNER):
                    refs=re.findall(rb"<textures>\\pct\\"+re.escape(alias.encode())+rb"_[A-Za-z0-9_]+\.pct_header",raw)
                    if not refs:continue
                    if len(refs)!=16 or len(set(refs))!=8:raise ValueError("aliased texture reference count")
                    for ref in set(refs):
                        path=ref.decode().replace("<textures>","[textures]").replace(chr(92),"/")
                        if path not in nameset or path.removesuffix("_header") not in nameset:raise ValueError("resource link unresolved "+path)
    return {"file":str(dst),"bytes":dst.stat().st_size,"sha256":digest(dst),"changes":changes,"members":len(expected),"omitted_console_members":omitted}
def self_test():
    names={"lagnerbay":"level_test_a","Plamer":"Plamer_test"}
    a=b'{"Plamer":{"link":"~#@%$\u0060*lagnerbay~#@%$\u0060* || Garage"}}'
    b=alias_json(a,names)
    assert "level_test_a" in json.loads(b)["Plamer_test"]["link"]
    assert json.loads(alias_json(b,{v:k for k,v in names.items()}))==json.loads(a)
    assert rename("notlagnerbay",names)=="notlagnerbay"
    n={"lagnerbay":"lgn123456","level_central_plamer":"level_plamer_t123456"}
    p=b"<textures>\\pct\\lagnerbay"
    suffixes=(b"_blend_map__cmp.pct_header",b"_extrude_map.pct_header",b"_fog_height.pct_header",b"_height_map.pct_header",b"_map.pct_header",b"_snow_map.pct_header",b"_tint_map__cmp.pct_header",b"_water_height_map.pct_header")
    raw=b"\0".join((p+x) for x in suffixes for _ in range(2))
    replaced=alias_load_list(raw,n)
    assert replaced==raw.replace(b"lagnerbay",b"lgn123456") and len(replaced)==len(raw)
    assert alias_map_label(b"~#@%$\x60*lagnerbay~#@%$\x60*",n)==b"~#@%$\x60*lgn123456~#@%$\x60*"
    assert resource_name("[textures]/pct/lagnerbay_height_map.pct_header",n)=="[textures]/pct/lgn123456_height_map.pct_header"
    assert resource_name("[textures]\\pct\\lagnerbay_snow_map.pct",n)=="[textures]\\pct\\lgn123456_snow_map.pct"
    assert console_member("lagnerbay_xbox_one.pak") and not console_member("lagnerbay.pak")
    assert not console_member("lagnerbay_unknown.pak")
    assert console_member("lagnerbay_playstation_4.pak") and console_member("level_central_plamer_playstation_5.pak")
    assert console_member("level_central_plamer_xbox_series_x.pak") and not console_member("lagnerbay_playstation_99.pak")
    print("PLAMER_E09C_SELF_TEST_PASS")
def main(a):
    r=verified_json(a.prior/"compiled-logistics-receipt.json",RECEIPT)
    if not r["original_packages_unchanged"] or not r["all_nonreplacement_payloads_exact"]:raise ValueError("candidate proof")
    source=ensure_path(a.prior/"compiled-logistics-candidate")
    outer=ensure_path(source/"plamer.6-logistics-candidate.zip")
    if digest(outer)!=OUTER or not re.fullmatch(r"[0-9]{5,15}",a.run):raise ValueError("candidate/run identity")
    names={"lagnerbay":"lgn"+a.run[-6:],"level_central_plamer":"level_plamer_t"+a.run[-6:],"Plamer":"Plamer_test_"+a.run,"plamer.6":"plamer_test_"+a.run}
    if any(len(k)!=len(names[k]) for k in INNER):raise ValueError("map alias width")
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
    mods=root_media()/"Mods"
    if mods.exists():ensure_path(mods)
    files=[work/(names[k]+".pak") for k in INNER]+[region]
    if any((mods/p.name).exists() for p in files):raise FileExistsError("local mod collision")
    out={"schema":"plamer.e09c.pc-only-original-map-test-region.v1","aliases":names,"archives":reports,"local_mod_directory":str(mods),"test_files":[{"name":p.name,"path":str(p),"bytes":p.stat().st_size,"sha256":digest(p)} for p in files],"candidate_installed":False,"gameplay_verified":False,"original_compiled_terrain_scenery_preserved":True,"pc_only":True,"save_modified":False}
    emit(a.output,out);print("PLAMER_E09C_ALIAS "+json.dumps(out,separators=(",",":")))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true");p.add_argument("--prior",type=Path);p.add_argument("--output",type=Path);p.add_argument("--run")
    a=p.parse_args()
    if a.self_test:self_test()
    else:main(a)
