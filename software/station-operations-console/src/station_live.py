#!/usr/bin/env python3
"""Read-only native station live-map snapshot adapter.

The game must publish station-console-live.v1 in the actual running profile's
data directory. No network listener, game modification, map reconstruction,
fallback positions or synthetic player count. Invalid, old or unavailable
native data yields a clear unavailable result and no geometry/player rows.
"""
from __future__ import annotations
import datetime
import json
import math
import os
import re
import stat
import time
from pathlib import Path

_NAME="station-console-live.json"
_SCHEMA="station-console-live.v1"
_MAX_BYTES=8*1024*1024
_MAX_MAPS=64
_MAX_GRIDS=512
_MAX_PLAYERS=4096
_MAX_GEOMETRY_ROWS=120000
_MAX_EXPANDED_TILES=2000000
_MAX_AXIS=4096
_MAX_POS=1000000
_MAX_AGE=5.0
_PROC=Path("/proc")

def _unavailable(reason,age=None):
    return {"available":False,"reason":reason,"age_seconds":age,"maps":[],"players":[],"legend":{}}

def _require(ok,msg):
    if not ok:raise ValueError(msg)

def _pairs(rows):
    out={}
    for k,v in rows:
        _require(k not in out,"duplicate snapshot property")
        out[k]=v
    return out

def _reject_constant(_):
    raise ValueError("non-finite JSON value")

def _int(v,lo=-_MAX_POS,hi=_MAX_POS):
    _require(type(v) is int and lo<=v<=hi,"integer outside allowed range")
    return v

def _coord(v):
    _require(type(v) in (int,float) and math.isfinite(v) and abs(v)<=_MAX_POS,"invalid coordinate")
    return v

def _label(v,cap=128):
    _require(isinstance(v,str) and 0<len(v)<=cap and not any(ord(c)<32 or 127<=ord(c)<=159 or 0xD800<=ord(c)<=0xDFFF for c in v),"invalid snapshot label")
    return v

def _id(v):
    if type(v) is int:
        _int(v,0,2**53-1)
        return str(v)
    return _label(v,96)

def _tile(v):
    if type(v) is int:
        _int(v,0,2**31-1)
        return str(v)
    return _label(v,96)

def _pid_start(pid):
    """Exact process-start identity and approximate birth UTC from /proc."""
    _require(type(pid) is int and pid>0,"no observed game process")
    proc=_PROC/str(pid)
    _require(proc.stat().st_uid==os.getuid(),"game process not owned by desktop user")
    row=(proc/"stat").read_text().rsplit(")",1)[1].split()
    _require(row[0] not in ("Z","X","x"),"game process has exited")
    ticks=int(row[19])
    up=float((_PROC/"uptime").read_text().split()[0])
    born=time.time()-up+ticks/os.sysconf("SC_CLK_TCK")
    _require(ticks>0 and math.isfinite(born),"process identity unavailable")
    return ticks,born

def _profile_data(profile):
    _require(isinstance(profile,dict),"profile has no data directory")
    values=[profile[k] for k in ("data","data_dir","data_path") if k in profile and profile[k]]
    _require(bool(values) and all(isinstance(x,(str,Path)) for x in values),"profile has no data directory")
    paths=[Path(x).expanduser().absolute() for x in values]
    _require(all(x==paths[0] for x in paths),"ambiguous profile data directory")
    p=paths[0]
    _require(p.resolve(strict=True)==p,"redirected profile data directory")
    st=p.lstat()
    _require(stat.S_ISDIR(st.st_mode) and st.st_uid==os.getuid() and not st.st_mode&0o022,
             "profile data directory is not owner-controlled")
    return p

def _snapshot_file(data):
    """Bound reads, owner and inode readback, reject final/ancestor symlinks."""
    target=data/_NAME
    before_dir=data.lstat()
    flags=os.O_RDONLY|os.O_NONBLOCK|getattr(os,"O_NOFOLLOW",0)
    fd=os.open(target,flags)
    try:
        st=os.fstat(fd)
        _require(stat.S_ISREG(st.st_mode) and st.st_uid==os.getuid() and st.st_nlink==1 and not st.st_mode&0o022,
                 "live snapshot is not an owner-controlled regular file")
        _require(0<st.st_size<=_MAX_BYTES,"live snapshot size limit")
        with os.fdopen(fd,"rb",closefd=False) as f:raw=f.read(_MAX_BYTES+1)
        aft=os.fstat(fd);actual=target.lstat();after_dir=data.lstat()
        ident=lambda q:(q.st_dev,q.st_ino,q.st_size,q.st_mtime_ns,q.st_ctime_ns,q.st_mode,q.st_uid)
        _require(len(raw)==st.st_size and len(raw)<=_MAX_BYTES and ident(st)==ident(aft)==ident(actual),
                 "live snapshot changed while reading")
        _require((before_dir.st_dev,before_dir.st_ino)==(after_dir.st_dev,after_dir.st_ino) and
                 data.resolve(strict=True)==data,"profile data directory changed")
        return raw,st.st_mtime
    finally:os.close(fd)

def _timestamp(obj):
    values=[obj[k] for k in ("timestamp_utc","generated_at_utc","updated_at_utc","generated_utc","captured_at_utc","timestamp") if k in obj]
    _require(bool(values) and all(isinstance(x,str) and len(x)<=64 and x==values[0] for x in values),
             "missing or ambiguous UTC timestamp")
    raw=values[0]
    _require(raw.endswith(("Z","+00:00")),"snapshot timestamp is not UTC")
    stamp=datetime.datetime.fromisoformat(raw.replace("Z","+00:00"))
    _require(stamp.utcoffset()==datetime.timedelta(0),"snapshot timestamp is not UTC")
    utc=stamp.timestamp()
    _require(math.isfinite(utc),"invalid UTC timestamp")
    return utc

def _bounds(value):
    # Native static-map contract, exclusive upper limits.
    _require(isinstance(value,list) and len(value)==4,"invalid grid bounds")
    x0,y0,x1,y1=(_int(x) for x in value)
    _require(0<=x1-x0<=_MAX_AXIS and 0<=y1-y0<=_MAX_AXIS,"grid bounds exceed limits")
    return x0,y0,x1,y1

def _legend(value):
    _require(isinstance(value,dict) and len(value)<=4096,"tile legend exceeds limit")
    out={}
    for key,item in value.items():
        tile=_tile(key)
        _require(tile not in out and isinstance(item,dict) and set(item)=={"name","color"},"invalid tile legend item")
        color=item["color"]
        _require(isinstance(color,str) and re.fullmatch(r"#[0-9a-fA-F]{6}",color) is not None,"invalid tile legend color")
        out[tile]={"name":_label(item["name"]),"color":color}
    return out

def _flag(value,default=False):
    if value is None:return default
    _require(type(value) is bool,"invalid truncation indicator")
    return value

def _geometry(obj):
    maps=obj.get("maps")
    players=obj.get("players")
    legend=_legend(obj.get("tile_legend",obj.get("legend",{})))
    if "tile_legend" in obj and "legend" in obj:
        _require(_legend(obj["legend"])==legend,"ambiguous tile legend")
    _require(isinstance(maps,list) and len(maps)<=_MAX_MAPS,"map count exceeds limit")
    _require(isinstance(players,list) and len(players)<=_MAX_PLAYERS,"player count exceeds limit")
    maps_truncated=_flag(obj.get("maps_truncated"))
    known={};grid_sizes={};map_truncation={};out=[];grid_count=rows_count=expanded=declared=0
    for m in maps:
        _require(isinstance(m,dict) and all(k in m for k in ("id","name","grids")),"invalid map row")
        mid=_id(m["id"]);name=_label(m["name"])
        _require(mid not in known and isinstance(m["grids"],list),"duplicate map or invalid grid list")
        known[mid]=set();map_truncation[mid]=_flag(m.get("truncated"));grids=[]
        for g in m["grids"]:
            grid_count+=1
            _require(grid_count<=_MAX_GRIDS and isinstance(g,dict) and
                     all(k in g for k in ("id","name","bounds","runs","tiles")),"grid count or schema exceeds limit")
            gid=_id(g["id"]);gname=_label(g["name"])
            _require(gid not in known[mid],"duplicate grid ID")
            known[mid].add(gid)
            x0,y0,x1,y1=_bounds(g["bounds"])
            runs=g["runs"];tiles=_int(g["tiles"],0,_MAX_EXPANDED_TILES)
            truncated=_flag(g.get("truncated"))
            declared+=tiles
            _require(declared<=_MAX_EXPANDED_TILES,"declared tile limit")
            _require(tiles==0 or (x1>x0 and y1>y0),"nonempty grid has empty bounds")
            _require(isinstance(runs,list) and len(runs)<=_MAX_GEOMETRY_ROWS-rows_count,"geometry row limit")
            rows_count+=len(runs)
            occupied={};out_runs=[];observed=0
            for value in runs:
                _require(isinstance(value,list) and len(value)==4,"invalid compact tile geometry")
                y,xstart,xend,tile=value
                y=_int(y,y0,y1-1);xstart=_int(xstart,x0,x1-1);xend=_int(xend,xstart+1,x1)
                native_tile=tile;tile=_tile(tile)
                _require(tile in legend,"unrecognized native tile ID")
                length=xend-xstart
                observed+=length;expanded+=length
                _require(expanded<=_MAX_EXPANDED_TILES,"expanded tile limit")
                occupied.setdefault(y,[]).append((xstart,xend))
                out_runs.append([y,xstart,xend,native_tile])
            for spans in occupied.values():
                spans.sort()
                _require(all(spans[i][0]>=spans[i-1][1] for i in range(1,len(spans))),"overlapping tile geometry")
            _require(observed<=tiles and (truncated or observed==tiles),"native tile count disagrees with runs")
            row={"id":gid,"name":gname,"bounds":[x0,y0,x1,y1],"runs":out_runs,"tiles":tiles,"truncated":truncated}
            # Actual optional grid transforms are retained, never synthesized.
            if "origin" in g:
                origin=g["origin"];_require(isinstance(origin,list) and len(origin)==2,"invalid grid origin")
                row["origin"]=[_coord(origin[0]),_coord(origin[1])]
            if "rotation" in g:row["rotation"]=_coord(g["rotation"])
            if "tile_size" in g:
                row["tile_size"]=_int(g["tile_size"],1,64)
                grid_sizes[mid,gid]=row["tile_size"]
            grids.append(row)
        out.append({"id":mid,"name":name,"grids":grids,"truncated":map_truncation[mid]})
    result_players=[];player_ids=set()
    for p in players:
        _require(isinstance(p,dict) and all(k in p for k in ("id","name","map_id","grid_id","x","y")),"invalid player row")
        pid=_id(p["id"]);name=_label(p["name"])
        _require(not re.fullmatch(r"(?i)[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}",pid),
                 "account identifier not permitted in player snapshot")
        _require(pid not in player_ids,"duplicate player ID");player_ids.add(pid)
        mid=None if p["map_id"] in (None,"") else _id(p["map_id"])
        gid=None if p["grid_id"] in (None,"") else _id(p["grid_id"])
        space=p.get("coordinate_space")
        if space is None and obj.get("coordinate_space")=="grid-local-units-or-map-world" and mid is not None:
            space="grid" if gid is not None else "map"
        if mid is None:
            _require(gid is None and p["x"] is None and p["y"] is None and
                     (space=="unplaced" or p.get("status")=="unplaced"),"invalid unplaced player")
            _require(p.get("tile_size") is None,"unplaced player cannot contain tile size")
            result_players.append({"id":pid,"name":name,"map_id":None,"grid_id":None,"x":None,"y":None,
                                   "coordinate_space":"unplaced","status":"unplaced","tile_size":None,"position_available":False})
        elif gid is None:
            _require((mid in known or maps_truncated) and space=="map" and p.get("status","placed")=="placed" and
                     p.get("tile_size") is None,"gridless player requires actual map coordinates")
            result_players.append({"id":pid,"name":name,"map_id":mid,"grid_id":None,
                                   "x":_coord(p["x"]),"y":_coord(p["y"]),"coordinate_space":"map",
                                   "status":"placed","tile_size":None,"position_available":mid in known})
        else:
            exact=mid in known and gid in known[mid]
            omitted=(mid not in known and maps_truncated) or (mid in known and map_truncation[mid])
            _require((exact or omitted) and space in (None,"grid") and p.get("status","placed")=="placed",
                     "player references unknown map/grid")
            tile_size=None if p.get("tile_size") is None else _int(p["tile_size"],1,64)
            if tile_size is not None and (mid,gid) in grid_sizes:
                _require(tile_size==grid_sizes[mid,gid],"player/grid tile size disagreement")
            result_players.append({"id":pid,"name":name,"map_id":mid,"grid_id":gid,
                                   "x":_coord(p["x"]),"y":_coord(p["y"]),"coordinate_space":"grid",
                                   "status":"placed","tile_size":tile_size,"position_available":exact})
    connected=len(result_players)
    unplaced=sum(p["status"]=="unplaced" for p in result_players)
    if "connected_sessions" in obj:
        _require(type(obj["connected_sessions"]) is int and obj["connected_sessions"]==connected,"native connected count disagrees")
    if "unplaced_players" in obj:
        _require(type(obj["unplaced_players"]) is int and obj["unplaced_players"]==unplaced,"native unplaced count disagrees")
    return out,result_players,legend,maps_truncated,connected,unplaced

def read(profile,pid):
    """Return fresh native snapshot or a reason, never cache stale geometry."""
    age=None
    try:
        start,born=_pid_start(pid)
        data=_profile_data(profile)
        raw,mtime=_snapshot_file(data)
        obj=json.loads(raw,object_pairs_hook=_pairs,parse_constant=_reject_constant)
        _require(isinstance(obj,dict) and obj.get("schema")==_SCHEMA,"unrecognized native live snapshot schema")
        _require(type(obj.get("pid")) is int and obj["pid"]==pid,"native live snapshot PID mismatch")
        timestamp=_timestamp(obj)
        now=time.time()
        age=round(now-timestamp,3)
        _require(0<=now-timestamp<=_MAX_AGE,"native live snapshot is stale or future-dated")
        _require(0<=now-mtime<=_MAX_AGE and abs(mtime-timestamp)<=2.0,"native live file timestamp disagrees")
        _require(timestamp>=born-1.0,"snapshot predates the observed process")
        if "process_start_ticks" in obj:
            _require(type(obj["process_start_ticks"]) is int and obj["process_start_ticks"]==start,
                     "native live snapshot process-start identity mismatch")
        maps,players,legend,maps_truncated,connected,unplaced=_geometry(obj)
        after,_=_pid_start(pid)
        _require(after==start,"game process changed during live read")
        final_age=time.time()-timestamp
        _require(0<=final_age<=_MAX_AGE,"native live snapshot expired while validating")
        return {"available":True,"reason":"Fresh native game snapshot","age_seconds":round(final_age,3),
                "maps":maps,"players":players,"legend":legend,"maps_truncated":maps_truncated,
                "connected_sessions":connected,"unplaced_players":unplaced}
    except FileNotFoundError:
        return _unavailable("No native live snapshot or observed process; install a compatible game-side publisher",age)
    except (OSError,ValueError,TypeError,KeyError,IndexError,OverflowError,UnicodeError,RecursionError) as e:
        # Fixed concise validation reasons only; do not expose private paths
        # or raw snapshot/exception content originating in user/game data.
        reason=str(e) if type(e) is ValueError and str(e) in _REASONS else "Native live snapshot unavailable or failed validation"
        return _unavailable(reason,age)

_REASONS={
    "no observed game process","game process not owned by desktop user","game process has exited","process identity unavailable",
    "profile has no data directory","ambiguous profile data directory","redirected profile data directory",
    "profile data directory is not owner-controlled","live snapshot is not an owner-controlled regular file",
    "live snapshot size limit","live snapshot changed while reading","profile data directory changed",
    "unrecognized native live snapshot schema","native live snapshot PID mismatch","missing or ambiguous UTC timestamp",
    "snapshot timestamp is not UTC","invalid UTC timestamp","native live snapshot is stale or future-dated",
    "native live file timestamp disagrees","snapshot predates the observed process","native live snapshot process-start identity mismatch",
    "game process changed during live read","native live snapshot expired while validating","duplicate snapshot property",
    "non-finite JSON value","integer outside allowed range","invalid coordinate","invalid snapshot label","invalid grid bounds schema",
    "invalid grid bounds","grid bounds exceed limits","invalid tile geometry schema","invalid compact tile geometry",
    "invalid tile geometry row","invalid legend row","invalid tile legend","tile legend exceeds limit","duplicate tile legend ID",
    "invalid tile legend item","invalid tile legend color","map count exceeds limit","player count exceeds limit","invalid map row",
    "duplicate map or invalid grid list","grid count or schema exceeds limit","duplicate grid ID","geometry row limit","expanded tile limit",
    "overlapping tile geometry","invalid player row","duplicate player or unknown map/grid",
    "invalid truncation indicator","ambiguous tile legend","declared tile limit","nonempty grid has empty bounds",
    "unrecognized native tile ID","native tile count disagrees with runs","invalid grid origin","duplicate player ID",
    "invalid unplaced player","gridless player requires actual map coordinates","player references unknown map/grid",
    "account identifier not permitted in player snapshot","unplaced player cannot contain tile size","player/grid tile size disagreement",
    "native connected count disagrees","native unplaced count disagrees"
}
