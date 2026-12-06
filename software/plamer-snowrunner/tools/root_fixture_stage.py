"""E02f: stage isolated stock-backed source with an authored calibration heightmap."""
import argparse,hashlib,json,re,stat,tempfile,zipfile
from pathlib import Path,PurePosixPath
from inventory import known_folder
from preserve import ensure_path,digest
from reference_audit import game_locations
from exact_audit import editor_index
from fixture_source_repair import texture,read,root_xml
from fixture_mask_audit import tga
RECEIPT="3af02372d29ff7b2721554b7d1ba7b0c2dbf68eb379d416197b5f85ab3478af7"
HEIGHT="6e923b88641b7bf2b7c2745112f5641cbcd28a36073103cd83afa49074f59e39"
LIMIT=16*1024**2
def safe_rel(s):
    p=PurePosixPath(s)
    return bool(p.parts) and not p.is_absolute() and all(re.fullmatch(r"[A-Za-z0-9_. -]+",x) and x not in (".","..") and not x.endswith((" ",".")) for x in p.parts)
def choose(z):
    m={x.filename.replace("\\","/"):x for x in z.infolist()}
    candidates=[]
    for name in m:
        if not name.endswith("/_height_source.png"):continue
        folder=name.rsplit("/",1)[0];p=PurePosixPath(folder)
        if not p.name.startswith("ref_"):continue
        desc=str(p.parent/(p.name+".xml"));mask=folder+"/mtrl_layout.tga"
        if desc not in m or mask not in m:continue
        try:
            raw=read(z,m[desc],256*1024);node=root_xml(raw)
            if node.tag!="Terrain" or node.get("NumBlocksX")!="2" or node.get("NumBlocksZ")!="2" or node.get("BlockSize","24")!="24" or node.get("MaxHeight","64")!="64":continue
            hm=texture(read(z,m[name],LIMIT))
            if (hm.get("format"),hm.get("width"),hm.get("height"),hm.get("fourcc_hex"))!=("dds",97,97,"6f000000"):continue
            mask_info=tga(read(z,m[mask],4096))
            if not mask_info["payload_valid"] or (mask_info["width"],mask_info["height"],mask_info["bits"])!=(2,2,32):continue
            files=[]
            for n,e in m.items():
                if not n.startswith(folder+"/") or e.is_dir():continue
                rel=n[len(folder)+1:];p2=PurePosixPath(rel)
                if p2.suffix.lower() in (".stg",".pak",".bin"):continue
                if not safe_rel(rel) or e.file_size>LIMIT or e.flag_bits&1 or stat.S_ISLNK(e.external_attr>>16):raise ValueError("unsafe reference member")
                if p2.suffix.lower() not in (".png",".tga",".dds",".xml",".txt",".json") and p2.name!="mud_meta":raise ValueError("unclassified source member")
                files.append((rel,e))
            size=sum(e.file_size for _,e in files)
            if len(files)>100 or size>48*1024**2:continue
            zone=next((e for r,e in files if r=="_zones.xml"),None)
            if zone and len(list(root_xml(read(z,zone,256*1024)).iter()))>1:continue
            candidates.append((len(list(node.iter())),size,folder,raw,files))
        except (ValueError,KeyError,OSError,RuntimeError,zipfile.BadZipFile,NotImplementedError):continue
    if not candidates:raise ValueError("no qualified stock source template")
    candidates.sort(key=lambda x:(x[0],x[1],x[2]))
    return candidates[0],len(candidates)
def write_new(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as f:f.write(data)
    expected=hashlib.sha256(data).hexdigest()
    if digest(path)!=expected:raise ValueError("write verification failed")
    return {"bytes":len(data),"sha256":expected}
def stage(out,cal,run):
    if not re.fullmatch(r"[0-9]{5,15}",run):raise ValueError("invalid run identity")
    ensure_path(cal);ensure_path(out.parent)
    if digest(cal/"stock-layout.json")!=RECEIPT:raise ValueError("stock audit receipt mismatch")
    source=ensure_path(cal/"asymmetric-native-r16f-97.dds")
    if digest(source)!=HEIGHT:raise ValueError("calibration height hash mismatch")
    authored=source.read_bytes()
    docs=known_folder("Personal",Path.home()/"Documents")
    root=ensure_path(docs/"My Games"/"SnowRunner"/"Media"/"prebuild")
    name="level_plamer_e02_root_"+run
    folder=root/name;desc=root/(name+".xml")
    if folder.exists() or desc.exists():raise FileExistsError("fixture already present")
    locations=list(game_locations())
    if len(locations)!=1 or locations[0][1]!="26218478":raise ValueError("qualified installed build unavailable")
    pak=ensure_path(locations[0][0]/"preload"/"paks"/"client"/"editor.pak")
    if editor_index(pak).get("status")!="zip64-directory-readable":raise ValueError("editor archive unsupported")
    with zipfile.ZipFile(pak) as z:
        (nodes,size,ref,xml,files),count=choose(z)
        work=out.parent/"root-source";work.mkdir(exist_ok=False)
        entries=[{"relative":name+".xml",**write_new(work/(name+".xml"),xml)}]
        for rel,e in files:
            data=authored if rel=="_height_source.png" else read(z,e,LIMIT)
            entries.append({"relative":name+"/"+rel,**write_new(work/name/Path(rel),data)})
        if not any(e["relative"]==name+"/_height_source.png" and e["sha256"]==HEIGHT for e in entries):raise ValueError("height not staged")
        folder.mkdir(exist_ok=False)
        for e in entries:
            rel=e["relative"]
            if write_new(root/Path(rel),(work/Path(rel)).read_bytes())["sha256"]!=e["sha256"]:raise ValueError("source readback mismatch")
    r={"schema":"plamer.e02f.root-fixture.v1","status":"isolated-native-source-staged","fixture":name,
       "reference":PurePosixPath(ref).name,"qualified_templates":count,"descriptor_nodes":nodes,
       "source_file_count":len(entries),"source_bytes":sum(x["bytes"] for x in entries),"height_sha256":HEIGHT,
       "files":entries,"runtime_verified":False,"restriction":"Local stock-backed calibration; not recovered owner source."}
    with out.open("x",encoding="utf8") as f:json.dump(r,f,indent=2);f.write("\n")
    print("PLAMER_E02F_STAGE "+json.dumps({k:v for k,v in r.items() if k!="files"},separators=(",",":")))
def self_test():
    assert safe_rel("nested/a.tga") and not safe_rel("../escape.tga") and not safe_rel("C:/bad.tga")
    with tempfile.TemporaryDirectory() as t:
        p=Path(t)/"a";assert write_new(p,b"proof")["sha256"]==digest(p)
        try:write_new(p,b"overwrite");raise AssertionError("overwrite accepted")
        except FileExistsError:pass
    print("PLAMER_E02F_STAGE_SELF_TEST_PASS")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true");p.add_argument("--output",type=Path);p.add_argument("--calibration",type=Path);p.add_argument("--run")
    a=p.parse_args()
    if a.self_test:self_test()
    elif a.output and a.calibration and a.run:stage(a.output,a.calibration,a.run)
    else:p.error("output, calibration and run required")
