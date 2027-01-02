"""Read-only schematic map previews for local station installations.
SS14 tile layout follows RobustToolbox MapChunkSerializer, pinned source:
https://github.com/space-wizards/RobustToolbox/blob/42b098df2900cc73f30bea5030e683f3e5f6b8ed/Robust.Shared/EntitySerialization/MapChunkSerializer.cs
No map editor, native execution, live entity query or arbitrary file reader.
"""
from pathlib import Path
import base64, collections, hashlib, math, os, re, struct, threading

MAX_MAP=64*1024*1024
MAX_CHUNKS=12000
MAX_CELLS=1_500_000
MAX_RUNS=140000
MAX_MARKERS=18000

def root(profile):
    p=Path(profile["runtime"]).expanduser().resolve()
    if not p.is_dir():raise ValueError("Select an installed runtime first.")
    return p

def contained(p,base):
    p=p.resolve()
    if not p.is_relative_to(base):raise ValueError("Map path leaves selected runtime.")
    return p

def plain(s):
    s=s.strip()
    if len(s)>=2 and s[0]==s[-1] and s[0] in "'\"":return s[1:-1]
    return s.split(" #",1)[0].strip()

def resources(profile):
    r=root(profile)
    for p in (r/"source/Resources",r/"Resources",r/"full-source/Resources"):
        if p.is_dir() and p.resolve().is_relative_to(r):return p.resolve()
    raise ValueError("No readable Resources directory in this installation. Preview requires unpacked map files.")

# Metadata is checked on every lookup; unchanged installations skip all YAML
# reads and prototype parsing. Only primitive catalog rows live in the LRU.
CATALOG_CACHE_LIMIT=6
CATALOG_MAP_LIMIT=800
CATALOG_PROTOTYPE_LIMIT=5000
CATALOG_SCAN_LIMIT=120000
MAX_PROTOTYPE=2*1024*1024
MAX_PROTOTYPE_TOTAL=64*1024*1024
_CATALOG_CACHE=collections.OrderedDict()
_CATALOG_LOCK=threading.RLock()

def _stamp(p):
    st=p.stat()
    return (st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns,st.st_ctime_ns)

def _scan(folder,base,suffixes,limit,budget):
    """Bounded metadata walk, without following directory symlinks."""
    found=[];truncated=False
    if not folder.is_dir():return found,False
    try:folder=contained(folder,base)
    except (OSError,ValueError):return found,True
    todo=[folder]
    while todo:
        directory=todo.pop()
        if budget[0]<=0:return found,True
        try:
            with os.scandir(directory) as entries:
                # Bound even a single huge directory; collect at most remaining
                # entries before sorting to ensure deterministic within-budget order.
                batch=[]
                for item in entries:
                    if budget[0]<=0:
                        truncated=True;break
                    budget[0]-=1;batch.append(item)
            for item in sorted(batch,key=lambda e:e.name):
                try:
                    if item.is_dir(follow_symlinks=False):
                        todo.append(Path(item.path));continue
                    if Path(item.name).suffix.lower() not in suffixes:continue
                    candidate=contained(Path(item.path),base)
                    if not candidate.is_file():continue
                    if len(found)>=limit:return found,True
                    found.append((candidate,_stamp(candidate)))
                except (OSError,ValueError):truncated=True
        except OSError:truncated=True
    return found,truncated

def _snapshot(profile):
    r=root(profile);engine=profile.get("engine","ss14")
    budget=[CATALOG_SCAN_LIMIT];protos=[];maps=[];prototype_partial=False
    if engine=="ss14":
        res=resources(profile);mroot=res/"Maps"
        for folder in (res/"Prototypes"/"Maps",res/"Prototypes"/"_AsterReach",res/"Prototypes"/"AsterReach"):
            rows,partial=_scan(folder,res,{".yml",".yaml"},CATALOG_PROTOTYPE_LIMIT-len(protos),budget)
            protos.extend(rows)
            prototype_partial=prototype_partial or partial
        maps,partial=_scan(mroot,r,{".yml",".yaml"},CATALOG_MAP_LIMIT*8,budget)
    else:
        res=None
        # Prefer no hard-coded fork layout: published DMM files can be in
        # different trees. Directory and filename work remains globally capped.
        maps,partial=_scan(r,r,{".dmm"},CATALOG_MAP_LIMIT*8,budget)
    return r,res,engine,protos,maps,partial,prototype_partial

def _snapshot_key(r,res,engine,protos,maps,partial,prototype_partial):
    digest=hashlib.sha256()
    for label,rows in (("p",protos),("m",maps)):
        for p,stamp in sorted(rows,key=lambda row:str(row[0])):
            digest.update(repr((label,str(p),stamp)).encode("utf-8","surrogatepass"))
    return (str(r),str(res),engine,_stamp(r),_stamp(res) if res else None,
            digest.hexdigest(),partial,prototype_partial)

def _row(r,p,stamp,fmt,key,name,registered=False,native_path=None):
    rel=p.relative_to(r).as_posix()
    return {"id":key,"name":name,"path":rel,"format":fmt,"selectable":registered,
        "size_bytes":stamp[2],"mtime_ns":stamp[3],"ctime_ns":stamp[4],
        "kind":"registered_game_map" if registered else ("map_file" if fmt=="ss14" else "dmm_file"),
        "native_map_path":native_path}

def _build_catalog(r,res,engine,protos,maps,partial,prototype_partial):
    out=[];by_id={};ambiguous=set();registered_paths=set()
    if engine=="ss14":
        mroot=(res/"Maps").resolve()
        remaining=MAX_PROTOTYPE_TOTAL
        for path,stamp in sorted(protos,key=lambda row:str(row[0])):
            if stamp[2]>MAX_PROTOTYPE or stamp[2]>remaining:
                prototype_partial=True;continue
            remaining-=stamp[2]
            try:
                # Check metadata before and after the bounded read. A concurrent
                # replacement cannot be persisted under the prior cache key.
                if _stamp(path)!=stamp:
                    prototype_partial=True;continue
                with path.open("rb") as handle:raw=handle.read(MAX_PROTOTYPE+1)
                if len(raw)>MAX_PROTOTYPE or _stamp(path)!=stamp:
                    prototype_partial=True;continue
                for block in re.split(r"(?m)^(?=-\s*type:)",raw.decode("utf-8",errors="replace")):
                    if not re.match(r"-\s*type:\s*gameMap\b",block):continue
                    def field(k):
                        m=re.search(r"(?m)^\s+"+k+r":\s*(.+)$",block)
                        return plain(m.group(1)) if m else ""
                    key=field("id");name=field("mapName") or key;ref=field("mapPath")
                    if not key or not ref or key.startswith("file:"):continue
                    # A native mapPath is resource-relative; only paths under
                    # the selected installation's actual Maps tree are legal.
                    try:candidate=contained(res/ref.lstrip("/"),res)
                    except (OSError,ValueError):continue
                    if not candidate.is_relative_to(mroot) or not candidate.is_file():continue
                    if candidate.suffix.lower() not in (".yml",".yaml"):continue
                    row=_row(r,candidate,_stamp(candidate),"ss14",key,name,True,
                             "/"+candidate.relative_to(res).as_posix())
                    if len(by_id)>=CATALOG_MAP_LIMIT*8 and key not in by_id:
                        prototype_partial=True;continue
                    if key in by_id and by_id[key]["path"]!=row["path"]:
                        ambiguous.add(key)
                    else:by_id.setdefault(key,row)
            except (OSError,ValueError):prototype_partial=True;continue
        for key,row in by_id.items():
            if key in ambiguous:continue
            out.append(row);registered_paths.add(row["path"])
    for path,stamp in maps:
        try:
            rel=path.relative_to(r).as_posix()
            if rel in registered_paths:continue
            fmt="ss14" if engine=="ss14" else "dmm"
            out.append(_row(r,path,stamp,fmt,"file:"+rel,path.stem))
        except ValueError:partial=True
    # Symlink aliases may resolve to the same map; de-duplicate by actual
    # stable row ID without dropping distinct native prototype IDs.
    out=list({row["id"]:row for row in out}.values())
    out.sort(key=lambda p:(not p["selectable"],p["name"].casefold(),p["path"],p["id"]))
    truncated=partial or prototype_partial or len(out)>CATALOG_MAP_LIMIT
    return out[:CATALOG_MAP_LIMIT],truncated,sorted(ambiguous),not prototype_partial

def _catalog_snapshot(profile):
    args=_snapshot(profile)
    key=_snapshot_key(*args)
    base=key[:3]
    with _CATALOG_LOCK:
        hit=_CATALOG_CACHE.get(base)
        if hit and hit[0]==key:
            _CATALOG_CACHE.move_to_end(base)
            return hit[1],hit[2],hit[3],True,hit[4]
    rows,partial,ambiguous,selection_complete=_build_catalog(*args)
    # Avoid caching any bounded/incomplete scan or changed fingerprint. This
    # also means a transient permission failure cannot poison later lookups.
    if not args[-2] and not args[-1] and selection_complete:
        current=_snapshot_key(*_snapshot(profile))
        if current==key:
            with _CATALOG_LOCK:
                _CATALOG_CACHE[base]=(key,rows,partial,ambiguous,selection_complete)
                _CATALOG_CACHE.move_to_end(base)
                while len(_CATALOG_CACHE)>CATALOG_CACHE_LIMIT:_CATALOG_CACHE.popitem(last=False)
        else:
            # The collection may still be useful as a provisional catalogue,
            # but fresh map selection must never rely on unstable metadata.
            partial=True;selection_complete=False
    elif selection_complete and args[-2]:
        # A capped preview-file scan cannot prove which registered map files
        # changed during discovery; keep selection unavailable until complete.
        selection_complete=False
    return rows,partial,ambiguous,False,selection_complete

def _filtered(rows,query="",selectable=None,fmt=None):
    if not isinstance(query,str) or len(query)>256:raise ValueError("Invalid map search.")
    if selectable is not None and type(selectable) is not bool:raise ValueError("Invalid selectability filter.")
    if fmt not in (None,"ss14","dmm"):raise ValueError("Invalid map format filter.")
    q=query.strip().casefold()
    return [dict(row) for row in rows if
        (selectable is None or row["selectable"]==selectable) and
        (fmt is None or row["format"]==fmt) and
        (not q or any(q in row[k].casefold() for k in ("id","name","path","kind")))]

def catalog(profile,query="",selectable=None,fmt=None):
    rows,_,_,_,_=_catalog_snapshot(profile)
    return _filtered(rows,query,selectable,fmt)

def catalog_summary(profile,query="",selectable=None,fmt=None):
    rows,partial,ambiguous,cached,selection_complete=_catalog_snapshot(profile)
    filtered=_filtered(rows,query,selectable,fmt)
    return {"maps":filtered,"total":len(rows),"matched":len(filtered),
        "selectable":sum(row["selectable"] for row in rows),
        "preview_only":sum(not row["selectable"] for row in rows),
        "truncated":partial,"ambiguous_ids":ambiguous[:CATALOG_MAP_LIMIT],
        "cached":cached,"selection_complete":selection_complete,"formats":sorted({row["format"] for row in rows})}

def _validated_row(profile,map_id,selectable=False):
    if not isinstance(map_id,str) or not map_id or len(map_id)>4096:
        raise ValueError("Choose a map in this installation's catalog.")
    rows,partial,ambiguous,_,selection_complete=_catalog_snapshot(profile)
    if map_id in ambiguous:raise ValueError("Map ID has conflicting native registrations.")
    row=next((p for p in rows if p["id"]==map_id),None)
    if row is None:raise ValueError("Choose a map in this installation's catalog.")
    if selectable and (not selection_complete or not row["selectable"] or row["format"]!="ss14"):
        raise ValueError("Map is not a confirmed selectable native game map.")
    r=root(profile);p=contained(r/row["path"],r)
    if not p.is_file() or _stamp(p)[2:]!=(row["size_bytes"],row["mtime_ns"],row["ctime_ns"]):
        raise ValueError("Map changed or is missing; refresh the catalog.")
    if selectable:
        res=resources(profile)
        if not p.is_relative_to((res/"Maps").resolve()):
            raise ValueError("Selectable map path leaves the selected Maps directory.")
    return dict(row),p

def selectable_map(profile,map_id):
    """Validate an exact gameMap prototype ID; preview-only and path IDs fail."""
    return _validated_row(profile,map_id,True)[0]

def color(name):
    low=name.casefold()
    if any(x in low for x in ("asteroid","mineral","rock")):return "#7e705b"
    if any(x in low for x in ("grass","garden","plant","hydroponic")):return "#448a52"
    if any(x in low for x in ("water","ice")):return "#4f86b0"
    if any(x in low for x in ("carpet","wood")):return "#8d6048"
    if any(x in low for x in ("wall","closed","reinforced")):return "#c4ccd4"
    if any(x in low for x in ("steel","plating","metal")):return "#647b8c"
    if "glass" in low:return "#86c3c4"
    if "white" in low or "marble" in low:return "#b3b7b8"
    if "dark" in low or "black" in low:return "#3e4c5c"
    h=sum((i+1)*ord(c) for i,c in enumerate(name))%360
    return "hsl("+str(h)+" 29% 49%)"

def parse_xy(s):
    m=re.fullmatch(r"\s*(-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)\s*,\s*(-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)\s*",s)
    if not m:return None
    x,y=map(float,m.groups());return (x,y) if math.isfinite(x) and math.isfinite(y) and abs(x)<1e6 and abs(y)<1e6 else None

def grid_summary(uid,name,runs,markers,tiles):
    if not runs:return None
    bounds=[min(r[1] for r in runs),min(r[0] for r in runs),max(r[2] for r in runs),max(r[0] for r in runs)+1]
    return {"id":str(uid),"name":name,"bounds":bounds,"runs":runs,"markers":markers,"tiles":tiles}

def ss14_preview(text):
    tilemap={};in_tilemap=False
    for line in text.splitlines():
        if line=="tilemap:":in_tilemap=True;continue
        if in_tilemap:
            m=re.match(r"^\s{2}(\d+):\s*(.+)$",line)
            if not m:break
            tilemap[int(m.group(1))]=plain(m.group(2))
    if not tilemap:raise ValueError("Native map tile dictionary was not found.")
    grids={};placed=[];proto="";uid=None;name="";component="";parent=None;pos=None;chunk=None
    chunks=0;cells=0;total_runs=0;unknown=0
    def finish_chunk():
        nonlocal chunk,chunks,cells,total_runs,unknown
        if not chunk:return
        ch=chunk;chunk=None
        if not all(k in ch for k in ("x","y","tiles")) or uid is None:return
        version=int(ch.get("version",1));size=int(ch.get("size",16))
        if not 1<=size<=64 or not 1<=version<=7:raise ValueError("Unsupported native chunk version or size.")
        stride=7 if version==7 else 6 if version==6 else 4
        try:raw=base64.b64decode(ch["tiles"],validate=True)
        except Exception:raise ValueError("Map contains an invalid native tile block.")
        if len(raw)!=size*size*stride:raise ValueError("Native chunk tile byte count does not match its format.")
        chunks+=1;cells+=size*size
        if chunks>MAX_CHUNKS or cells>MAX_CELLS:raise ValueError("Map exceeds bounded schematic preview capacity.")
        g=grids.setdefault(uid,{"name":name or "Grid "+str(uid),"runs":[],"tiles":0})
        ox,oy=ch["x"]*size,ch["y"]*size
        for y in range(size):
            last=None;begin=0
            def add(end):
                nonlocal total_runs
                if last is None:return
                if tilemap.get(last,"").casefold() in ("space","empty"):return
                g["runs"].append([oy+y,ox+begin,ox+end,last]);g["tiles"]+=end-begin;total_runs+=1
                if total_runs>MAX_RUNS:raise ValueError("Too many distinct tile spans for a preview.")
            for x in range(size):
                at=(y*size+x)*stride
                val=struct.unpack_from("<i" if version>=6 else "<H",raw,at)[0]
                if val not in tilemap:unknown+=1
                if x==0:last=val;begin=0
                elif val!=last:add(x);begin=x;last=val
            add(size)
    def finish_entity():
        finish_chunk()
        if uid is not None and parent is not None and pos is not None and proto:placed.append((parent,pos,proto))
    for line in text.splitlines():
        m=re.match(r"^-\s+proto:\s*(.*)$",line)
        if m:finish_entity();uid=None;proto=plain(m.group(1));name="";parent=None;pos=None;component="";continue
        m=re.match(r"^\s{2}-\s+uid:\s*(-?\d+)",line)
        if m:finish_entity();uid=int(m.group(1));name="";parent=None;pos=None;component="";continue
        m=re.match(r"^\s{4}-\s+type:\s*(.+)$",line)
        if m:finish_chunk();component=plain(m.group(1));continue
        if component=="MetaData" and line.startswith("      name:"):name=plain(line.split(":",1)[1])
        if component=="Transform":
            if line.startswith("      parent:"):
                try:parent=int(plain(line.split(":",1)[1]))
                except ValueError:pass
            elif line.startswith("      pos:"):pos=parse_xy(plain(line.split(":",1)[1]))
        if component=="MapGrid":
            m=re.match(r"^\s+ind:\s*(-?\d+)\s*,\s*(-?\d+)\s*$",line)
            if m:finish_chunk();chunk={"x":int(m.group(1)),"y":int(m.group(2))};continue
            if chunk:
                m=re.match(r"^\s+(tiles|version|size):\s*(.+)$",line)
                if m:chunk[m.group(1)]=plain(m.group(2))
    finish_entity()
    if not grids:raise ValueError("No native MapGrid chunks decoded. This map format may not be supported.")
    markers=collections.defaultdict(list)
    for gid,(x,y),p in placed:
        if gid not in grids:continue
        low=p.casefold()
        kind="wall" if "wall" in low else "door" if "airlock" in low or "door" in low else "window" if "window" in low else "object"
        if len(markers[gid])<MAX_MARKERS:markers[gid].append({"x":x,"y":y,"kind":kind,"name":p[:120]})
    out=[]
    for gid,g in grids.items():
        summary=grid_summary(gid,g["name"],g["runs"],markers[gid],g["tiles"])
        if summary:out.append(summary)
    out.sort(key=lambda x:x["tiles"],reverse=True)
    if not out:raise ValueError("Map has no non-space terrain tiles.")
    legend={str(k):{"name":v,"color":color(v)} for k,v in tilemap.items()}
    return {"grids":out,"legend":legend,"note":"Static schematic of serialized tiles; entity symbols are approximate. Each grid uses its own local coordinates, not live world placement.","unknown_tile_count":unknown}

def dmm_preview(text):
    keyre=re.compile(r'(?m)^"([^"]+)"\s*=\s*\(')
    blockre=re.compile(r'(?ms)^\(\s*(-?\d+),\s*(-?\d+),\s*(-?\d+)\s*\)\s*=\s*\{\s*"\s*\n(.*?)\n"\s*\}')
    definitions=list(keyre.finditer(text))
    blocks=list(blockre.finditer(text))
    if not definitions or not blocks:raise ValueError("This DMM map has no supported coordinate blocks.")
    width=len(definitions[0].group(1));legend={};keys={}
    for i,m in enumerate(definitions):
        if len(m.group(1))!=width:raise ValueError("DMM key width is inconsistent.")
        end=definitions[i+1].start() if i+1<len(definitions) else blocks[0].start()
        definition=text[m.end():end];name=next(iter(re.findall(r"/turf(?:/[A-Za-z0-9_]+)+",definition)),"Unknown turf")
        if re.search(r"/obj/(?:machinery/)?(?:door|structure/window)",definition):name+=" + door/window"
        key=m.group(1);keys[key]=i;legend[str(i)]={"name":name,"color":color(name)}
    grids={};cells=0;total_runs=0
    for b in blocks:
        x0,y0,z=map(int,b.groups()[:3]);lines=b.group(4).splitlines()
        g=grids.setdefault(z,{"runs":[],"tiles":0})
        for n,line in enumerate(lines):
            line=line.strip()
            if not line:continue
            if len(line)%width:raise ValueError("DMM coordinate row length does not match its tile key width.")
            row=[line[i:i+width] for i in range(0,len(line),width)]
            y=y0+len(lines)-1-n;cells+=len(row)
            if cells>MAX_CELLS:raise ValueError("DMM map exceeds bounded preview capacity.")
            last=None;begin=0
            def add(end):
                nonlocal total_runs
                if last is None or "/turf/space" in legend[str(last)]["name"]:return
                g["runs"].append([y,x0+begin,x0+end,last]);g["tiles"]+=end-begin;total_runs+=1
                if total_runs>MAX_RUNS:raise ValueError("Map exceeds preview span limit.")
            for x,key in enumerate(row):
                if key not in keys:raise ValueError("DMM map contains an undefined tile key.")
                val=keys[key]
                if x==0:last=val;begin=0
                elif val!=last:add(x);last=val;begin=x
            add(len(row))
    out=[grid_summary(z,"Z-level "+str(z),g["runs"],[],g["tiles"]) for z,g in grids.items()]
    out=[g for g in out if g];out.sort(key=lambda v:v["tiles"],reverse=True)
    if not out:raise ValueError("DMM map has no non-space terrain tiles.")
    return {"grids":out,"legend":legend,"note":"Static DMM schematic from published turf keys. Not a native sprite render or live server map."}

def preview(profile,map_id):
    selected,p=_validated_row(profile,map_id)
    before=_stamp(p)
    if before[2]>MAX_MAP:raise ValueError("Map exceeds the 64 MiB preview read limit.")
    with p.open("rb") as handle:raw=handle.read(MAX_MAP+1)
    if len(raw)>MAX_MAP or _stamp(p)!=before:
        raise ValueError("Map changed during preview; refresh the catalog.")
    text=raw.decode("utf-8",errors="replace")
    data=ss14_preview(text) if selected["format"]=="ss14" else dmm_preview(text)
    data["map"]=selected
    return data
