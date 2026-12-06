"""E03c: recover compiled terrain-layer payloads and estimate physical elevation from scene positions.
Read-only against originals and editable candidates. Standard-library implementation.
Community format references are documented in E03c.md; inferred records are not editor source.
"""
import argparse,collections,hashlib,json,math,random,re,statistics,struct,sys,tempfile,zlib
from array import array
from pathlib import Path
import xml.etree.ElementTree as ET
from preserve import ensure_path,digest
from reference_audit import EXPECTED,open_archive
from terrain_recovery import parse_pct,read_member,chunk
from island_restore import root_media,MAPS,samples_from_snapshot
from compiled_calibration import dds_u16

E01_SHA="873b13746682ee7517a556d9c98f70ea9b22a88308d515683721f31f72ee3f04"
E03={"lagner":("level_plamer_e03_lagner_47627399504","aefb8fbae0fadc91532f76a0d57fc6fa0e3c11f0716fecdc6edc370b36ffc4d4","38e768382a161296e72eb402b3d971f7cc65ca90f43c2c7353e162a218a4a238"),
     "central":("level_plamer_e03_central_47627656786","f97c87b0616a81ea6353a4015e06813e23793274c9fb7a42f969c302c9ccd377","ca25142da4e823eec4c33967a29e8a2404cb846547a440ca75fb7a30e8b662f8")}
LAYERS={"water_height_map":(42,4),"snow_map":(3,1),"extrude_map":(3,1),"fog_height":(3,1),
        "blend_map__cmp":(52,0),"tint_map__cmp":(52,0)}
MAX_SCENE=128*1024**2
PATH_RE=re.compile(rb"[A-Za-z0-9_./ -]{3,200}")
GROUND=re.compile(r"(^|[/_])(spruce|tsuga|pine|fir|larch|cedar|sequoia|maple|birch|aspen|oak|alder|willow|tree|bush|rock|stone|conifer|forest|plant)([/_0-9]|$)",re.I)

def verified_json(p,sha):
    ensure_path(p)
    if digest(p).lower()!=sha.lower():raise ValueError("receipt mismatch: "+p.name)
    return json.loads(p.read_text(encoding="utf-8-sig"))
def write_new(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb") as f:f.write(b)
    sha=hashlib.sha256(b).hexdigest()
    if digest(p)!=sha:raise ValueError("write readback mismatch")
    return {"bytes":len(b),"sha256":sha}

def layer_payload(data,kind):
    m=parse_pct(data);fmt,stride=LAYERS[kind]
    if m.get("status")!="header-chain-readable" or m.get("format_id")!=fmt or m.get("mips")!=1 or m.get("footer_marker")!="0100" or m.get("footer_size_field")!=len(data):
        raise ValueError("unsupported original "+kind+" texture")
    w,h=m["width"],m["height"]
    want=w*h*stride if stride else ((w+3)//4)*((h+3)//4)*16
    if want!=m["payload_bytes"] or want!=m["top_mip_declared_bytes"]:raise ValueError("payload dimension mismatch")
    return m,data[m["data_offset"]:m["data_offset"]+want]
def png8(w,h,data):
    if len(data)!=w*h:raise ValueError("bad PNG size")
    rows=b"".join(b"\0"+data[y*w:(y+1)*w] for y in range(h))
    return b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,0,0,0,0))+chunk(b"IDAT",zlib.compress(rows,6))+chunk(b"IEND",b"")
def dds_wrap(w,h,data,kind):
    # The BC7 color-space flag is not established; use an explicitly labelled
    # UNORM inspection container, preserving every block of original bytes.
    head=bytearray(128);head[:4]=b"DDS "
    is_bc7=kind in ("blend_map__cmp","tint_map__cmp")
    flags=0x81007 if is_bc7 else 0x100f
    pitch=len(data) if is_bc7 else w*4
    struct.pack_into("<7I",head,4,124,flags,h,w,pitch,0,1)
    struct.pack_into("<8I",head,76,32,4,struct.unpack("<I",b"DX10")[0] if is_bc7 else 114,0,0,0,0,0)
    struct.pack_into("<I",head,108,0x1000)
    extra=struct.pack("<5I",98,3,0,1,0) if is_bc7 else b""
    return bytes(head)+extra+data
def stats(raw,kind):
    if kind=="water_height_map":
        vals=[v[0] for v in struct.iter_unpack("<f",raw)]
        finite=[x for x in vals if math.isfinite(x) and abs(x)<1e5]
        c=collections.Counter(round(x,4) for x in finite)
        return {"samples":len(vals),"finite_in_range":len(finite),"sentinel_or_nonfinite":len(vals)-len(finite),
          "min":min(finite) if finite else None,"max":max(finite) if finite else None,"common_levels":c.most_common(10)}
    if kind in ("snow_map","extrude_map","fog_height"):
        c=collections.Counter(raw)
        return {"samples":len(raw),"min":min(raw),"max":max(raw),"nonzero":len(raw)-c[0],"unique":len(c),"common_values":c.most_common(8)}
    return {"bc7_blocks":len(raw)//16}
def export_layers(z,mapname,out,manifest):
    records=[]
    for kind in LAYERS:
        member="[textures]/pct/"+mapname+"_"+kind+".pct"
        b=read_member(z,z.getinfo(member));sha=hashlib.sha256(b).hexdigest()
        expected=manifest[kind]["sha256"]
        if sha!=expected:raise ValueError("E01 layer mismatch")
        m,raw=layer_payload(b,kind);w,h=m["width"],m["height"]
        p=out/(kind+".raw");meta=write_new(p,raw)
        filename=kind+(".png" if LAYERS[kind][1]==1 else ".dds")
        encoded=png8(w,h,raw) if LAYERS[kind][1]==1 else dds_wrap(w,h,raw,kind)
        if LAYERS[kind][1]==1:
            pos=8;compressed=[]
            while pos<len(encoded):
                n=struct.unpack_from(">I",encoded,pos)[0];tag=encoded[pos+4:pos+8];payload=encoded[pos+8:pos+8+n]
                if zlib.crc32(tag+payload)&0xffffffff!=struct.unpack_from(">I",encoded,pos+8+n)[0]:raise ValueError("PNG CRC")
                if tag==b"IDAT":compressed.append(payload)
                pos+=12+n
            rows=zlib.decompress(b"".join(compressed))
            if any(rows[y*(w+1)] for y in range(h)) or b"".join(rows[y*(w+1)+1:(y+1)*(w+1)] for y in range(h))!=raw:raise ValueError("mask PNG roundtrip")
        else:
            offset=148 if LAYERS[kind][1]==0 else 128
            if encoded[offset:]!=raw:raise ValueError("DDS payload changed")
        rec={"layer":kind,"width":w,"height":h,"format":m["format"],"raw":meta,"inspection_file":filename,
             "inspection":write_new(out/filename,encoded),"payload_roundtrip_exact":True,"statistics":stats(raw,kind)}
        if LAYERS[kind][1]==0:rec["view_color_space"]="BC7_UNORM inspection wrapper; original color-space semantics unverified"
        records.append(rec)
    return records

def scene_read(z,member,limit):
    info=z.getinfo(member)
    if info.file_size>limit or info.flag_bits&1:raise ValueError("scene size/encryption limit")
    return read_member(z,info,limit)
def ssl_groups(data,half):
    groups=[];covered=[];limit=half*1.2+20
    def valid(v):
        x,y,z,s=v
        return all(math.isfinite(a) for a in v) and abs(x)<=limit and abs(z)<=limit and -250<=y<=3000 and -0.01<=s<=100 and (abs(x)+abs(y)+abs(z)>0.01)
    for m in PATH_RE.finditer(data):
        a,b=m.span();name=m.group()
        if a<2 or b+5>len(data) or data[b]!=0 or b"/" not in name or struct.unpack_from("<H",data,a-2)[0]!=len(name)+1:continue
        if not re.fullmatch(rb"(?:plants|landmarks|models)/[A-Za-z0-9_./ -]+",name):continue
        count=struct.unpack_from("<I",data,b+1)[0];start=b+5;end=start+28*count
        if not 1<=count<=100000 or end>len(data) or any(start<e and end>s for s,e in covered):continue
        sample=min(count,24)
        if sum(valid(struct.unpack_from("<4f",data,start+28*i)) for i in range(sample))*5<sample*4:continue
        records=[]
        for i in range(count):
            p=start+28*i;v=struct.unpack_from("<4f",data,p)
            if valid(v):records.append({"position":list(v[:3]),"scale_raw":v[3],"rotation_flags_raw_hex":data[p+16:p+28].hex(),"record_offset":p})
        if len(records)*5<count*4:continue
        covered.append((start,end))
        groups.append({"path":name.decode("ascii"),"declared_count":count,"records":records,"format_status":"heuristic-28-byte-position-record"})
    return groups

def stg_header(b):
    if len(b)<16:return None
    a=struct.unpack_from("<4I",b,0)
    if not (16<a[0]<len(b) and 16<a[1]<len(b) and 16<a[2]<=len(b)):return None
    return a

def material_sets(b,offs):
    # Community STG section table hypothesis. Validate exact count and
    # four distinct layer indices and bounded names before accepting.
    if offs is None:return {"status":"unsupported-stg-header"}
    p=offs[1]
    try:
        count=struct.unpack_from("<I",b,p)[0];p+=4
        if not 1<=count<=1024:raise ValueError("material count")
        result=[]
        for _ in range(count):
            a,v,index,n=struct.unpack_from("<ffII",b,p);p+=16
            if not all(math.isfinite(x) for x in (a,v)) or n!=4:raise ValueError("material record")
            layers={}
            for j in range(n):
                tile,contrast,li,L=struct.unpack_from("<ffiH",b,p);p+=14
                if not 2<=L<=160 or p+L>len(b) or b[p+L-1]!=0 or li not in (-1,0,1,2) or li in layers:raise ValueError("material layer")
                name=b[p:p+L-1];p+=L
                if not re.fullmatch(rb"[A-Za-z0-9_./ -]+",name) or not math.isfinite(tile) or not math.isfinite(contrast):raise ValueError("material name or float")
                layers[li]={"name":name.decode("ascii"),"tiling":tile,"contrast":contrast}
            result.append({"index":index,"parameters":[a,v],"layers":layers})
        return {"status":"structurally-valid-community-layout","count":count,"sets":result}
    except (ValueError,struct.error):return {"status":"unsupported-material-section"}

def stg_vertices(b,offs,half):
    if not offs:return []
    start=offs[0];end=min([v for v in offs[1:] if start<v<=len(b)]+[len(b)])
    if end-start>64*1024**2:return []
    result=[]
    # Deterministically sample this candidate mesh section, not the full arbitrary byte stream.
    total=(end-start)//32;step=max(1,total//40000)
    for i in range(0,total,step):
        p=start+i*32
        x,y,z,w=struct.unpack_from("<4f",b,p+11)
        if all(math.isfinite(v) for v in (x,y,z,w)) and abs(x)<=half+20 and abs(z)<=half+20 and -250<y<3000 and 0.1<w<100 and abs(x)+abs(y)+abs(z)>0.01:
            result.append((x,y,z))
    return result
def bilinear(vals,n,x,z,orientation):
    fx=x*2+(n-1)/2;fz=z*2+(n-1)/2
    if orientation&4:fx,fz=fz,fx
    if orientation&1:fx=n-1-fx
    if orientation&2:fz=n-1-fz
    if not(0<=fx<n-1 and 0<=fz<n-1):return None
    i,j=int(fx),int(fz);u,v=fx-i,fz-j
    return ((1-u)*(1-v)*vals[j*n+i]+u*(1-v)*vals[j*n+i+1]+(1-u)*v*vals[(j+1)*n+i]+u*v*vals[(j+1)*n+i+1])/65535
def fit_rows(rows):
    if len(rows)<30:return None
    rng=random.Random(0x504c414d)
    if len(rows)>4000:rows=rng.sample(rows,4000)
    # RANSAC-like modal residual fit; no default MaxHeight fallback.
    test=rows if len(rows)<=1200 else rng.sample(rows,1200)
    best=None
    for _ in range(220):
        (a,y),(b,z)=rng.sample(test,2)
        if abs(a-b)<0.035:continue
        k=(y-z)/(a-b);off=y-k*a
        if not 8<=k<=2048 or not -500<=off<=500:continue
        good=sum(abs(v-k*x-off)<=1.25 for x,v in test)
        if best is None or good>best[0]:best=(good,k,off)
    if not best:return None
    _,k,off=best
    for _ in range(5):
        good=[(x,y) for x,y in rows if abs(y-k*x-off)<=1.25]
        if len(good)<25:return None
        mx=statistics.mean(x for x,y in good);my=statistics.mean(y for x,y in good)
        den=sum((x-mx)**2 for x,y in good)
        if den<0.001:return None
        k=sum((x-mx)*(y-my) for x,y in good)/den;off=my-k*mx
    residual=[abs(y-k*x-off) for x,y in rows];inliers=[e for e in residual if e<=1.25]
    inlier_rows=[x for (x,y),e in zip(rows,residual) if e<=1.25]
    if not inliers or not 8<=k<=2048:return None
    return {"fitted_max_height_span_m":k,"fitted_offset_m":off,"samples":len(rows),"inliers_1_25m":len(inliers),
        "inlier_ratio":len(inliers)/len(rows),"median_inlier_error_m":statistics.median(inliers),
        "inlier_normalized_height_span":max(inlier_rows)-min(inlier_rows),
        "integer_height_candidate":round(k),"status":"estimate-not-original-setting"}
def fit_positions(points,vals,n):
    if len(points)<30:return []
    if len(points)>8000:points=random.Random(42).sample(points,8000)
    result=[]
    for orientation in range(8):
        rows=[]
        for x,y,z in points:
            v=bilinear(vals,n,x,z,orientation)
            if v is not None:rows.append((v,y))
        f=fit_rows(rows)
        if f:result.append({"orientation":orientation,**f})
    return sorted(result,key=lambda f:(-f["inlier_ratio"],f["median_inlier_error_m"]))
def current_candidate(which,report):
    fixture,sha,raw_sha=E03[which]
    receipt=verified_json(report/"island-verification.json",sha)
    if receipt["fixture"]!=fixture or not receipt["compiled_matches_original"]:raise ValueError("E03 verification missing")
    media=root_media();level=ensure_path(media/"levels"/fixture);pre=ensure_path(media/"prebuild")
    info,vals=dds_u16((level/"height_map.dds").read_bytes())
    if vals is None or info.get("sample_sha256")!=raw_sha:raise ValueError("saved compiled height drift")
    xml=ensure_path(pre/(fixture+".xml")).read_bytes()
    if re.search(br"<!\s*(DOCTYPE|ENTITY)",xml,re.I):raise ValueError("unsafe saved XML")
    node=ET.fromstring(xml)
    files=[]
    for p in sorted(level.iterdir()):
        if p.is_file():
            ensure_path(p);files.append({"name":p.name,"bytes":p.stat().st_size,"sha256":digest(p)})
    names={f["name"]:f["bytes"] for f in files}
    return {"fixture":fixture,"height_integrity_exact":True,"descriptor":{k:node.attrib.get(k) for k in ("NumBlocksX","NumBlocksZ","MaxHeight")},
        "compiled_files":files,"scene_files_nonempty":all(names.get(k,0)>0 for k in ("data.stg","data_editor.stg","data_for_ssl.bin")),
        "rendered_geometry_verified":False}
def run(a):
    e01=verified_json(a.e01,E01_SHA)
    out=a.output.parent/"terrain-layers";out.mkdir(exist_ok=False)
    rows=[]
    for which in ("lagner","central"):
        mapname,blocks,n,_=MAPS[which];half=(n-1)/4
        raw,vals,_=samples_from_snapshot(a.snapshot,which)
        rel="subscription/"+mapname+".pak";pak=ensure_path(a.snapshot/"originals"/Path(rel))
        if digest(pak)!=EXPECTED[rel]:raise ValueError("original package drift")
        layer_receipt=next(x for x in e01["maps"] if x["map"]==mapname);manifest={x["layer"]:x for x in layer_receipt["layers"]}
        with open_archive(pak) as z:
            layers=export_layers(z,mapname,out/mapname,manifest)
            ssl=scene_read(z,"[scene]/data_for_ssl.bin",8*1024**2)
            stg=scene_read(z,"[scene]/data.stg",MAX_SCENE)
            groups=ssl_groups(ssl,half);offs=stg_header(stg);materials=material_sets(stg,offs)
            vertices=stg_vertices(stg,offs,half)
            ground=[tuple(v["position"]) for g in groups if g["path"].startswith("plants/") or GROUND.search(g["path"]) for v in g["records"]]
            allpoints=[tuple(v["position"]) for g in groups for v in g["records"]]
            scene={"map":mapname,"stg_offsets":offs,"group_count":len(groups),"groups":groups,"material_sets":materials}
            local=write_new(out/mapname/"scene-inventory.json",json.dumps(scene,indent=2).encode())
            fit={"ground_like_objects":fit_positions(ground,vals,n),"all_ssl_objects":fit_positions(allpoints,vals,n),"stg_candidate_vertices":fit_positions(vertices,vals,n)}
            rows.append({"map":mapname,"height_resolution":[n,n],"candidate_extent_m":[blocks*24,blocks*24],
               "layers":layers,"source_scene_inventory":local,"object_groups":len(groups),"object_instances":len(allpoints),"ground_like_objects":len(ground),
               "stg_header_offsets":offs,"stg_vertex_candidates":len(vertices),"material_sets":materials,
               "scale_estimates":{k:v[:3] for k,v in fit.items()},
               "native_candidate":current_candidate(which,a.lagner if which=="lagner" else a.central),
               "original_world_scale_verified":False})
    r={"schema":"plamer.e03c.layers-and-scale.v1","maps":rows,"status":"original-layer-export-and-scale-diagnostics-complete",
       "limits":"Scene records and physical fits are heuristic. Exports are compiled layer data, not editable source. No original or candidate modified."}
    with a.output.open("x",encoding="utf8") as f:json.dump(r,f,indent=2);f.write("\n")
    summary={**r,"maps":[{**m,"native_candidate":{k:v for k,v in m["native_candidate"].items() if k!="compiled_files"}} for m in rows]}
    print("PLAMER_E03C_AUDIT "+json.dumps(summary,separators=(",",":")))
def self_test():
    raw=bytes([0,1,2,255]);p=png8(2,2,raw);assert p.startswith(b"\x89PNG")
    d=dds_wrap(2,2,struct.pack("<4f",1,2,3,4),"water_height_map");assert len(d)==144
    d=dds_wrap(4,4,bytes(16),"blend_map__cmp");assert len(d)==164
    name=b"plants/spruce_test";rec=struct.pack("<4f",1,2,3,1)+bytes(12)
    groups=ssl_groups(struct.pack("<H",len(name)+1)+name+b"\0"+struct.pack("<I",1)+rec,10)
    assert len(groups)==1 and groups[0]["records"][0]["position"]==[1,2,3]
    rows=[(i/100,128*i/100+2) for i in range(100)];r=fit_rows(rows)
    assert abs(r["fitted_max_height_span_m"]-128)<1e-6 and abs(r["fitted_offset_m"]-2)<1e-6
    print("PLAMER_E03C_SELF_TEST_PASS")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true")
    for name in ("snapshot","e01","lagner","central","output"):p.add_argument("--"+name,type=Path)
    a=p.parse_args()
    if a.self_test:self_test()
    elif all((a.snapshot,a.e01,a.lagner,a.central,a.output)):run(a)
    else:p.error("all paths required")
