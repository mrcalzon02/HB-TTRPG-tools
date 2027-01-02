"""Read-only schematic map previews for local station installations.
SS14 tile layout follows RobustToolbox MapChunkSerializer, pinned source:
https://github.com/space-wizards/RobustToolbox/blob/42b098df2900cc73f30bea5030e683f3e5f6b8ed/Robust.Shared/EntitySerialization/MapChunkSerializer.cs
No map editor, native execution, live entity query or arbitrary file reader.
"""
from pathlib import Path
import base64, collections, math, re, struct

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

def catalog(profile):
    r=root(profile)
    out=[]
    if profile.get("engine","ss14")=="ss14":
        res=resources(profile);mroot=res/"Maps"
        if not mroot.is_dir():return []
        seen=set();protos=res/"Prototypes"
        for folder in (protos/"Maps",protos/"_AsterReach",protos/"AsterReach"):
            if not folder.is_dir():continue
            for path in folder.rglob("*.yml"):
                try:
                    if not path.resolve().is_relative_to(res) or path.stat().st_size>2*1024*1024:continue
                    for block in re.split(r"(?m)^(?=-\s*type:)",path.read_text(errors="replace")):
                        if not re.match(r"-\s*type:\s*gameMap\b",block):continue
                        def field(k):
                            m=re.search(r"(?m)^\s+"+k+r":\s*(.+)$",block);return plain(m.group(1)) if m else ""
                        key=field("id");name=field("mapName") or key;ref=field("mapPath")
                        if not key or key in seen or not ref:continue
                        candidate=contained(res/ref.lstrip("/"),res)
                        if not candidate.is_relative_to(mroot.resolve()) or not candidate.is_file():continue
                        out.append({"id":key,"name":name,"path":candidate.relative_to(r).as_posix(),"format":"ss14","selectable":True})
                        seen.add(key)
                except (OSError,ValueError):continue
        linked={x["path"] for x in out}
        # Actual unregistered station/shuttle/ruin maps remain previewable,
        # but cannot be selected as a game.map CVar unless they have a prototype ID.
        for f in mroot.rglob("*"):
            if len(out)>=800:break
            if f.suffix.lower() not in (".yml",".yaml"):continue
            try:
                p=contained(f,r);rel=p.relative_to(r).as_posix()
                if not p.is_file() or rel in linked:continue
                out.append({"id":"file:"+rel,"name":p.stem,"path":rel,"format":"ss14","selectable":False})
            except (OSError,ValueError):continue
    else:
        for f in r.rglob("*.dmm"):
            if len(out)>=800:break
            try:
                p=contained(f,r);rel=p.relative_to(r).as_posix()
                if not p.is_file():continue
                out.append({"id":"file:"+rel,"name":p.stem,"path":rel,"format":"dmm","selectable":False})
            except (OSError,ValueError):continue
    return sorted(out,key=lambda p:(not p["selectable"],p["name"].casefold(),p["path"]))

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
    selected=next((p for p in catalog(profile) if p["id"]==map_id),None)
    if not selected:raise ValueError("Choose a map in this installation's catalog.")
    p=contained(root(profile)/selected["path"],root(profile))
    if p.stat().st_size>MAX_MAP:raise ValueError("Map exceeds the 64 MiB preview read limit.")
    text=p.read_text(encoding="utf-8",errors="replace")
    data=ss14_preview(text) if selected["format"]=="ss14" else dmm_preview(text)
    data["map"]=selected
    return data
