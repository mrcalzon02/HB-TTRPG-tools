"""E02i: independently verify persisted source and native compiled height samples."""
import argparse,hashlib,json,math,re,struct,tempfile
from pathlib import Path,PurePosixPath
from inventory import known_folder
from preserve import ensure_path,digest
from tiled_fixture_stage import expected,height_tile
FIXTURE="level_plamer_e02_tile_47624011702"
STAGE_HASH="84b89c1edf668a21b29b94c3035de93584d8384f93c9719109137c16fff7cc5c"
OPEN_HASH="e021a5b18b71f7223338cc25ca542a241a2fddb4ac6cb945721aa6527d17b422"
N=385
MAX=16*1024**2

def verified_json(path,sha):
    ensure_path(path)
    if digest(path).lower()!=sha:raise ValueError("receipt hash mismatch")
    return json.loads(path.read_text(encoding="utf-8-sig"))

def file_bytes(path,limit=MAX):
    ensure_path(path)
    if not path.is_file() or path.stat().st_size>limit:raise ValueError("file size or type")
    return path.read_bytes()

def dds_u16(data):
    if len(data)<128 or data[:4]!=b"DDS " or struct.unpack_from("<I",data,4)[0]!=124:raise ValueError("not a standard DDS")
    flags,h,w,pitch,depth,mips=struct.unpack_from("<6I",data,8)
    pfsize,pfflags,fourcc,bits,red,green,blue,alpha=struct.unpack_from("<8I",data,76)
    info={"width":w,"height":h,"flags":flags,"pitch_or_linear_size":pitch,"depth":depth,"mips":mips,
          "pixel_format_size":pfsize,"pixel_flags":pfflags,"fourcc":fourcc,"rgb_bits":bits,"channel_masks":[red,green,blue,alpha],"file_bytes":len(data)}
    if pfsize!=32 or not(1<=w<=8192 and 1<=h<=8192) or depth not in (0,1) or mips not in (0,1):return info,None
    offset=128
    if pfflags&4 and fourcc==struct.unpack("<I",b"DX10")[0]:
        if len(data)<148:return info,None
        fmt,dim,misc,arr,other=struct.unpack_from("<5I",data,128);offset=148
        info.update({"dxgi_format":fmt,"resource_dimension":dim,"array_size":arr,"misc_flags":misc})
        if fmt!=56 or dim!=3 or arr!=1:return info,None
    elif pfflags&4 and fourcc==81:
        info["encoding"]="D3DFMT_L16"
    elif (pfflags&0x20000 or pfflags&0x40) and bits==16 and red==65535 and green==blue==alpha==0:
        info["encoding"]="legacy-16bit-luminance-or-red"
    else:return info,None
    if len(data)!=offset+2*w*h:return info,None
    raw=data[offset:]
    info.update({"encoding":info.get("encoding","DXGI_R16_UNORM"),"payload_offset":offset,"sample_sha256":hashlib.sha256(raw).hexdigest()})
    return info,[x[0] for x in struct.iter_unpack("<H",raw)]

def transforms(n):
    return [
        ("identity",lambda x,y:(x,y)),("flip_x",lambda x,y:(n-1-x,y)),
        ("flip_y",lambda x,y:(x,n-1-y)),("rotate_180",lambda x,y:(n-1-x,n-1-y)),
        ("transpose",lambda x,y:(y,x)),("rotate_90",lambda x,y:(y,n-1-x)),
        ("rotate_270",lambda x,y:(n-1-y,x)),("anti_transpose",lambda x,y:(n-1-y,n-1-x))]

def compare(values,n,pattern):
    if len(values)!=n*n:raise ValueError("sample count mismatch")
    rows=[]
    for name,fn in transforms(n):
        count=len(values);exact=0;within_one=0;sumerr=0;sumabs=0;maxerr=0;se=0
        sx=sy=sxx=sxy=syy=0
        for y in range(n):
            for x in range(n):
                a,b=fn(x,y);exp=pattern(a,b);obs=values[y*n+x];err=obs-exp
                exact+=err==0;within_one+=abs(err)<=1
                sumerr+=err;sumabs+=abs(err);maxerr=max(maxerr,abs(err));se+=err*err
                sx+=exp;sy+=obs;sxx+=exp*exp;sxy+=exp*obs;syy+=obs*obs
        den=count*sxx-sx*sx;scale=(count*sxy-sx*sy)/den if den else None
        intercept=(sy-scale*sx)/count if scale is not None else None
        rms=math.sqrt(se/count)
        rows.append({"transform":name,"exact":exact,"within_one":within_one,"sample_count":count,
            "max_abs_error":maxerr,"mean_error":sumerr/count,"mean_abs_error":sumabs/count,"rmse":rms,
            "fitted_scale":scale,"fitted_offset":intercept})
    return sorted(rows,key=lambda v:(v["max_abs_error"],v["rmse"]))

def inspect(stage_path,open_path,out):
    s=verified_json(stage_path,STAGE_HASH);o=verified_json(open_path,OPEN_HASH)
    if s["fixture"]!=FIXTURE or o["fixture"]!=FIXTURE or not o["scene_tree_verified"] or not o["fixture_created"] or o["warnings"]:raise ValueError("wrong fixture or failed native open")
    doc=known_folder("Personal",Path.home()/"Documents")
    media=ensure_path(doc/"My Games"/"SnowRunner"/"Media")
    src=ensure_path(media/"prebuild");level=ensure_path(media/"levels"/FIXTURE)
    saved=[];source_mismatch=[];tiles=[];grid=[None]*(N*N)
    for row in s["files"]:
        rel=row["relative"]
        if not re.fullmatch(re.escape(FIXTURE)+r"(?:\.xml|/[A-Za-z0-9_. /-]+)",rel) or ".." in PurePosixPath(rel).parts:raise ValueError("unsafe source path")
        p=ensure_path(src/Path(rel));observed=digest(p).lower()
        if observed==row["sha256"].lower() and p.stat().st_size==row["bytes"]:saved.append(rel)
        else:source_mismatch.append({"relative":rel,"before":row["sha256"],"after":observed,"bytes":p.stat().st_size})
        m=re.fullmatch(re.escape(FIXTURE)+r"/data/([0-3])_([0-3])/_height\.dds",rel)
        if m:
            ix,iy=map(int,m.groups());b=file_bytes(p);w,h,vals=height_tile(b)
            if (w,h)!=((97 if ix==3 else 96),(97 if iy==3 else 96)):raise ValueError("saved tile dimensions changed")
            mismatch=0;max_error=0
            for y in range(h):
                for x in range(w):
                    pos=(iy*96+y)*N+ix*96+x;v=round(vals[y*w+x]*65535)
                    if grid[pos] is not None:raise ValueError("tile overlap")
                    grid[pos]=v;e=abs(v-expected(ix*96+x,iy*96+y));mismatch+=e!=0;max_error=max(max_error,e)
            tiles.append({"tile":[ix,iy],"samples":w*h,"mismatches":mismatch,"max_abs_error":max_error})
    if len(tiles)!=16 or any(x is None for x in grid):raise ValueError("incomplete persisted grid")
    compiled=[]
    for row in o["compiled_files"]:
        rel=row["relative"].replace("\\","/")
        if not re.fullmatch(r"[A-Za-z0-9_.-]+",rel):raise ValueError("unexpected compiled filename")
        p=ensure_path(level/rel)
        observed=digest(p).lower()
        compiled.append({"relative":rel,"bytes":p.stat().st_size,"sha256":observed,"matches_native_receipt":observed==row["sha256"].lower() and p.stat().st_size==row["bytes"]})
    b=file_bytes(level/"height_map.dds");info,values=dds_u16(b)
    comparisons=compare(values,N,expected) if values is not None and (info["width"],info["height"])==(N,N) else []
    best=comparisons[0] if comparisons else None
    source_exact=all(t["mismatches"]==0 for t in tiles)
    stable_compiled=all(x["matches_native_receipt"] for x in compiled)
    equivalent=bool(best and best["max_abs_error"]<=1 and source_exact and stable_compiled)
    r={"schema":"plamer.e02i.compiled-calibration.v1","fixture":FIXTURE,
        "status":"compiled-equivalence-verified" if equivalent else "compiled-equivalence-unresolved",
        "source_files_checked":len(saved)+len(source_mismatch),"unchanged_source_files":len(saved),"changed_source_files":source_mismatch,
        "persisted_height_exact":source_exact,"source_tiles":tiles,"compiled_files":compiled,
        "compiled_receipt_stable":stable_compiled,"compiled_height":info,
        "compiled_min":min(values) if values is not None else None,"compiled_max":max(values) if values is not None else None,
        "orientations":comparisons,"best_transform":best,"compiled_equivalence_verified":equivalent,
        "source_sample_count":N*N,"original_world_max_height_verified":False,
        "limitations":"Native compiler texture equivalence only. Original map world scale, scene geometry, editor visual rendering and gameplay remain separate gates."}
    with out.open("x",encoding="utf8") as f:json.dump(r,f,indent=2);f.write("\n")
    print("PLAMER_E02I_COMPARISON "+json.dumps(r,separators=(",",":")))

def self_test():
    head=bytearray(128);head[:4]=b"DDS ";struct.pack_into("<7I",head,4,124,0x1007,3,3,0,0,0);struct.pack_into("<8I",head,76,32,4,81,0,0,0,0,0)
    v=[100*x+11*y for y in range(3) for x in range(3)]
    info,a=dds_u16(bytes(head)+struct.pack("<9H",*v))
    assert info["width"]==3 and a==v
    assert compare(a,3,lambda x,y:100*x+11*y)[0]["transform"]=="identity"
    print("PLAMER_E02I_SELF_TEST_PASS")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true");p.add_argument("--stage",type=Path);p.add_argument("--opened",type=Path);p.add_argument("--output",type=Path);a=p.parse_args()
    if a.self_test:self_test()
    elif a.stage and a.opened and a.output:inspect(a.stage,a.opened,a.output)
    else:p.error("stage/opened/output required")
