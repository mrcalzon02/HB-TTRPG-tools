"""E06a: read-only inventory of owner scene assets against installed editor catalog.
No inferred model transform is accepted or written by this audit.
"""
import argparse,collections,hashlib,json,re,struct,zipfile,xml.etree.ElementTree as ET
from pathlib import Path
from preserve import ensure_path,digest
from layer_scale_audit import verified_json
from reference_audit import EXPECTED,open_archive,game_locations
from named_zone_calibration import xml
from zone_geometry_recover import emit
C_SHA="041f9c8a7eb4dfd49d1ec02b2ecab761aeebb6d096da2497b67c2689d7d0fd53"
L_SHA="ba674aac1c06f6fa34396d4bed5828a186b97475c16217886cf0c5c72333076e"
MAX=32*1024**2
TOKEN=re.compile(rb"[A-Za-z0-9_./\\ :()'-]{3,}\x00")
def asset_key(s):
    s=s.replace("\\","/").strip().lower()
    if len(s)>180 or not re.fullmatch(r"[a-z0-9_./ :()'-]{3,180}",s):return None
    return s
def leaf(s):
    s=s.rsplit("/",1)[-1]
    return re.sub(r"\.(xml|mesh|bin|pct|dds|fbx|obj)$","",s)
def read(z,item,limit):
    if item.flag_bits&1 or item.file_size>limit:raise ValueError("archive member bounds")
    with z.open(item) as f:b=f.read(limit+1)
    if len(b)!=item.file_size:raise ValueError("archive member size")
    return b
def stock():
    games=list(game_locations())
    if len(games)!=1 or games[0][1]!="26218478":raise ValueError("game build drift")
    root=games[0][0]/"preload"/"paks"/"client"
    names=collections.defaultdict(set);fields=collections.Counter();examples={};counts=collections.Counter()
    for pak in ("editor.pak","initial.pak"):
        p=ensure_path(root/pak)
        with zipfile.ZipFile(p) as z:
            items=z.infolist()
            if len(items)>100000:raise ValueError("catalog bounds")
            for item in items:
                name=item.filename.replace("\\","/");low=name.lower()
                k=asset_key(name.rsplit("/",1)[-1])
                if not k:continue
                cat=None
                if re.search(r"(?:^|/)(?:classes/)?(?:models|plants|meshes|references|overlays|rivers|roads)(?:/|$)",low):
                    cat=next((x for x in ("models","plants","meshes","references","overlays","rivers","roads") if re.search(r"(?:^|/)"+x+r"(?:/|$)",low)),None)
                if cat:
                    names[k].add("path:"+cat);names[leaf(k)].add("path:"+cat);counts["catalog_"+cat]+=1
                if pak!="editor.pak" or "[prebuild]/" not in low or not low.endswith(".xml") or item.file_size>2*1024**2:continue
                counts["stock_xml_scanned"]+=1
                if counts["stock_xml_scanned"]>5000:raise ValueError("stock XML cap")
                b=read(z,item,2*1024**2)
                try:r=xml(b)
                except (ValueError,ET.ParseError,UnicodeError):
                    if re.search(br"<!\s*(DOCTYPE|ENTITY)",b.replace(b"\0",b""),re.I):counts["unsafe_stock_xml"]+=1;continue
                    try:r=ET.fromstring(b"<Root>"+b+b"</Root>")
                    except ET.ParseError:counts["stock_xml_parse_errors"]+=1;continue
                for n in r.iter():
                    if n.tag not in ("Model","Plant","Reference","Overlay","River","Road","Distribution"):continue
                    counts["elements_"+n.tag]+=1
                    examples.setdefault(n.tag,{"member":name,"attributes":dict(n.attrib),"children":[c.tag for c in n][:16]})
                    for key,value in n.attrib.items():
                        fields[n.tag+"."+key]+=1
                        if key.lower() not in ("name","type","model","mesh","ref","reference","plant","material","preset","template","resource","filename","file"):continue
                        v=asset_key(value)
                        if v:names[v].add("stock:"+n.tag+"."+key);names[leaf(v)].add("stock:"+n.tag+"."+key)
    return names,dict(counts),dict(fields),examples
def tokens(b):
    # Match NUL-terminated ASCII tokens with a verified 16/32-bit byte length.
    # A printable length byte may be swallowed by the regex: try up to four
    # leading bytes, never accept a guessed offset without exact prefix proof.
    for m in TOKEN.finditer(b):
        end=m.end()
        for i in range(m.start(),min(m.start()+5,end-3)):
            if end-i>181:continue
            v=b[i:end-1]
            if not v or not re.fullmatch(rb"[A-Za-z0-9_./\\ :()'-]{3,180}",v):continue
            prefixes=[]
            for w,fmt in ((2,"<H"),(4,"<I")):
                if i>=w and struct.unpack_from(fmt,b,i-w)[0]==len(v)+1:prefixes.append(w)
            if prefixes:yield i,v.decode("ascii"),prefixes
def self_test():
    a=b"test_asset";b=b"\xff"+struct.pack("<H",len(a)+1)+a+b"\0"
    assert list(tokens(b))==[(3,"test_asset",[2])]
    assert leaf("foo/bar.xml")=="bar" and asset_key("FOO\\BAR")=="foo/bar"
    assert not list(tokens(b"\xfftest_asset\0"))
    print("PLAMER_E06A_SELF_TEST_PASS")
def run(a):
    for p,sha,n,loc,fix in ((a.central,C_SHA,8,52,"level_plamer_e04_full_central_47893071899"),(a.lagner,L_SHA,10,36,"level_plamer_e04_full_lagner_47897672822")):
        v=verified_json(p,sha)
        if v["fixture"]!=fix or len(v["native_vehicles"])!=n or v["native_locators"]!=loc or not v["terrain_payloads_unchanged"] or v["native_warnings"] or not all(x["source_and_compiled_transform_and_lock_verified"] for x in v["native_vehicles"]):raise ValueError("full vehicle receipt not qualified")
    names,counts,fields,examples=stock()
    maps={}
    for name in ("lagnerbay","level_central_plamer"):
        rel="subscription/"+name+".pak";p=ensure_path(a.snapshot/"originals"/Path(rel))
        if digest(p)!=EXPECTED[rel]:raise ValueError("original PAK drift")
        members=[];total=0
        with open_archive(p) as z:
            infos=z.infolist()
            if len(infos)>50000:raise ValueError("owner archive bounds")
            scene=[i for i in infos if i.filename.replace("\\","/").startswith("[scene]/") and not i.is_dir()]
            if len(scene)>100:raise ValueError("owner scene count")
            for i in scene:
                row={"member":i.filename,"bytes":i.file_size,"crc32":format(i.CRC,"08x")}
                if i.file_size>MAX or total+i.file_size>96*1024**2:
                    row["status"]="not-scanned-size-budget";members.append(row);continue
                b=read(z,i,MAX);total+=len(b)
                row["sha256"]=hashlib.sha256(b).hexdigest();matches=collections.defaultdict(list);unmatched=collections.Counter();n=0
                for off,v,prefix in tokens(b):
                    n+=1;k=asset_key(v)
                    cats=names.get(k,set())|names.get(leaf(k),set()) if k else set()
                    if cats:
                        if sum(map(len,matches.values()))>=20000:raise ValueError("asset match cap")
                        matches[v].append({"offset":off,"prefix_bytes":prefix,"catalog_categories":sorted(cats)})
                    else:unmatched[v]+=1
                row.update(status="scanned",length_prefixed_tokens=n,matched_asset_names=len(matches),matched_occurrences=sum(map(len,matches.values())),matches=dict(matches),unmatched_top=unmatched.most_common(40))
                members.append(row)
        maps[name]={"scene_members":members,"bytes_scanned":total}
    out={"schema":"plamer.e06a.scenery-asset-inventory.v1","stock_catalog_keys":len(names),"stock_counts":counts,"stock_attribute_counts":fields,"stock_examples":examples,"maps":maps,"original_islands_modified":False,"model_transforms_qualified":False,"gameplay_verified":False,"limits":"Stock path/attribute matches are clues, not instance counts. Binary fields, string widths and model/plant/road placements require native calibration; compressed or non-length-prefixed references may be missed."}
    emit(a.output,out)
    summary={**out,"maps":{name:{"bytes_scanned":v["bytes_scanned"],"scene_members":[{**{k:x for k,x in m.items() if k!="matches"},"matched_top":sorted(((k,len(x)) for k,x in m.get("matches",{}).items()),key=lambda x:-x[1])[:30]} for m in v["scene_members"]]} for name,v in maps.items()}}
    print("PLAMER_E06A_RESULT "+json.dumps(summary,separators=(",",":")))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true")
    for n in ("central","lagner","snapshot","output"):p.add_argument("--"+n,type=Path)
    a=p.parse_args()
    if a.self_test:self_test()
    else:run(a)
