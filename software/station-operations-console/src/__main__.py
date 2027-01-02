#!/usr/bin/env python3
"""Universal Station Operations Console. Local Linux desktop. Python 3.11+."""
from __future__ import annotations
import argparse, concurrent.futures, fcntl, hashlib, http.server, hmac, ipaddress, json, os, re, secrets, shlex
import shutil, signal, socket, subprocess, sys, threading, time, tomllib, urllib.parse, urllib.request, webbrowser
from pathlib import Path
import station_acquisition as acquisition
import station_catalog as catalog
import station_byond as byond
import station_opendream as opendream
import station_runtime_ops as ops
import station_maps as mapops
import station_live as liveops
import station_backups as backupsops
import station_capabilities as capops
import station_access as accessops
import station_operator as operatorops
import station_metrics as metricsops
import station_commands as commandops
import station_activity as activityops
import station_diagnostics as diagnosticsops
import station_fork_capabilities as forkops
import station_connectivity as connectivityops
import station_metrics_export as metricexport
import station_portable_profile as portableops
from station_ui import PAGE

HOME=Path.home()
OLD=HOME/".local/share/aster-reach-manager"
STATE=HOME/".local/share/station-operations-console"
LEGACY=HOME/".local/share/LCIArchive/projects/aster-reach/runtime"
INSTALLS=STATE/"installations"
PROFILES=STATE/"profiles.json"
TOKEN=secrets.token_urlsafe(32)
MUTEX=threading.RLock()
JOBS={}
POOL=concurrent.futures.ThreadPoolExecutor(max_workers=3,thread_name_prefix="station-job")
PROJECTS={p["id"]:p for p in catalog.PROJECTS}
ENGINES={"byond":byond,"opendream":opendream}
LOCK=None

def run(*args,timeout=10):
    return subprocess.run(args,capture_output=True,text=True,timeout=timeout)
def put(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_name(path.name+".tmp-"+secrets.token_hex(5));tmp.write_text(data,encoding="utf-8");tmp.replace(path)
def load():
    return json.loads(PROFILES.read_text()) if PROFILES.exists() else {}
def save_all(p):
    put(PROFILES,json.dumps(p,indent=2,ensure_ascii=False))
def unit(key):
    return "station-console-"+key+".service"
def valid_key(key):
    if not re.fullmatch(r"[a-z0-9-]{1,64}",key):raise ValueError("Invalid profile ID")
    return key
def path(v):
    return Path(str(v)).expanduser().resolve()
def inside(root,p):
    if not p.is_relative_to(root):raise ValueError("Entry must be inside the selected installation")
    return p
def valid_port(v):
    n=int(v)
    if not 1024<=n<=65535:raise ValueError("Ports must be 1024–65535.")
    return n
def normalize(p):
    q=dict(p);q["engine"]=str(p.get("engine","ss14")).lower()
    if q["engine"] not in ("ss14","byond","opendream"):raise ValueError("Choose a supported engine.")
    q["runtime"]=str(path(p["runtime"]))
    if not Path(q["runtime"]).is_dir():raise ValueError("Installation directory does not exist.")
    q["data"]=str(path(p.get("data") or Path(q["runtime"])/"data"))
    q["name"]=str(p.get("name","Station"))[:100];q["entry"]=str(p.get("entry","") or "")
    q["executable"]=str(p.get("executable","") or "");q["args"]=p.get("args","") or ""
    if isinstance(q["args"],list):q["args"]=shlex.join([str(a) for a in q["args"]])
    shlex.split(q["args"])
    q["port"]=valid_port(p.get("port",12143));q["status_port"]=valid_port(p.get("status_port",q["port"]))
    q["bind"]=str(ipaddress.IPv4Address(p.get("bind","127.0.0.1")))
    for k in ("map","preset"):
        q[k]=str(p.get(k,"") or "")
        if q[k] and not re.fullmatch(r"[A-Za-z0-9_.-]{1,150}",q[k]):raise ValueError("Invalid "+k)
    q["auth"]=int(p.get("auth",1));q["connect"]=str(p.get("connect","") or "")
    if q["auth"] not in (0,1,2):raise ValueError("Invalid SS14 auth mode.")
    for k in ("whitelist","advertise","persistence","autosave","pause","rotation","admin_control","operator_control"):q[k]=bool(p.get(k,False))
    for k in ("cpus","memory"):
        q[k]=int(p.get(k,0) or 0)
        if q[k]<0:raise ValueError("Resource limits must be nonnegative.")
    return q

def ss14_layout(p,need_binary=True):
    d=path(p["runtime"]);src=d/"source" if (d/"source").is_dir() else d
    candidates=[]
    if p.get("entry"):candidates.append(inside(d,(d/p["entry"]).resolve()))
    for sub in ("bin/Content.Server","Content.Server/bin/Release/net10.0","Content.Server/bin/Debug/net10.0",""):
        for name in ("Content.Server","Content.Server.dll","Robust.Server","Robust.Server.dll"):
            candidates.append(src/sub/name)
    for name in ("Content.Server","Content.Server.dll","Robust.Server","Robust.Server.dll"):
        candidates.append(d/name)
    entry=next((x for x in candidates if x.is_file() and (x.suffix==".dll" or os.access(x,os.X_OK))),None)
    if need_binary and not entry:raise ValueError("No SS14 or Robust server executable in this installation. Select the actual entry, or Build a source checkout.")
    exe=Path(p["executable"]).expanduser() if p.get("executable") else d/"sdk/dotnet"
    exe=str(exe) if os.access(exe,os.X_OK) else shutil.which("dotnet")
    if entry and entry.suffix==".dll" and not exe:
        native=entry.with_suffix("")
        if native.is_file() and os.access(native,os.X_OK):entry=native
        else:raise ValueError("Microsoft .NET runtime/SDK is missing. Select installed dotnet.")
    config=next((x for x in (d/"server_config.toml",src/"server_config.toml",src/"bin/Content.Server/server_config.toml") if x.is_file()),None)
    return d,src,entry,exe,config

def ss14_base(p):
    d,src,entry,exe,cfg=ss14_layout(p,False)
    c=tomllib.loads(cfg.read_text()) if cfg else {}
    n=c.get("net",{});g=c.get("game",{});s=c.get("status",{})
    port=int(n.get("port",12143));status_port=port
    try:status_port=int(str(s.get("bind","127.0.0.1:"+str(port))).rsplit(":",1)[1])
    except (TypeError,ValueError,IndexError):pass
    return dict(name=g.get("hostname","Space Station 14"),runtime=str(d),data=str(d/"data"),engine="ss14",
        entry=str(entry.relative_to(d)) if entry and entry.is_relative_to(d) else "",
        executable="",args="",port=port,status_port=status_port,bind=n.get("bindto","127.0.0.1"),
        map=g.get("map",""),preset=g.get("defaultpreset",""),auth=c.get("auth",{}).get("mode",1),
        whitelist=c.get("whitelist",{}).get("enabled",False),advertise=False,persistence=g.get("usepersistence",False),
        autosave=g.get("autosaveenabled",False),pause=g.get("auto_pause_empty",False),rotation=g.get("map_rotation",False),connect=s.get("connectaddress",""),cpus=0,memory=0)

def patch_toml(raw,updates):
    parsed=tomllib.loads(raw);lines=raw.splitlines();current=None;sections={}
    for i,l in enumerate(lines):
        m=re.match(r"^\s*\[([A-Za-z0-9_-]+)\]\s*(?:#.*)?$",l)
        if m:current=m.group(1);sections[current]=i;continue
        m=re.match(r"^\s*([A-Za-z0-9_-]+)\s*=",l)
        if current and m and (current,m.group(1)) in updates:
            lines[i]=m.group(1)+" = "+json.dumps(updates[(current,m.group(1))],ensure_ascii=False)
    for section in reversed(list(dict.fromkeys(s for s,k in updates))):
        new=[k+" = "+json.dumps(v,ensure_ascii=False) for (s,k),v in updates.items() if s==section and k not in parsed.get(s,{})]
        if not new:continue
        if section in sections:
            i=sections[section]+1;lines[i:i]=new
            sections={m.group(1):i for i,l in enumerate(lines) if (m:=re.match(r"^\s*\[([A-Za-z0-9_-]+)\]\s*(?:#.*)?$",l))}
        else:lines+=["","["+section+"]"]+new
    result="\n".join(lines)+"\n";final=tomllib.loads(result)
    for (s,k),v in updates.items():
        if final.get(s,{}).get(k)!=v:raise ValueError("Failed to set "+s+"."+k)
    return result

def ss14_command(key,p):
    d,src,entry,exe,base=ss14_layout(p);directory=STATE/"instances"/key
    raw=base.read_text() if base else "";c=tomllib.loads(raw)
    db=c.get("database",{})
    if db.get("engine")=="sqlite" and Path(str(db.get("sqlite_dbpath","db.sqlite"))).is_absolute() and path(p["data"])!=d/"data":
        raise ValueError("Absolute database path is shared; choose a separate database before starting another save.")
    host=p["bind"] if p["bind"]!="0.0.0.0" else "127.0.0.1"
    update={("net","bindto"):p["bind"],("net","port"):p["port"],("net","upnp"):False,("status","bind"):p["bind"]+":"+str(p["status_port"]),("status","connectaddress"):p["connect"] or "udp://"+host+":"+str(p["port"]),("auth","mode"):p["auth"],("whitelist","enabled"):p["whitelist"],("hub","advertise"):p["advertise"],("log","path"):str(directory/"logs")}
    for field,cvar in (("persistence","usepersistence"),("autosave","autosaveenabled"),("pause","auto_pause_empty"),("rotation","map_rotation")):
        if cvar in c.get("game",{}) or p[field]:update[("game",cvar)]=p[field]
    if p["map"]:update[("game","map")]=p["map"]
    if p["preset"]:update[("game","defaultpreset")]=p["preset"]
    (directory/"logs").mkdir(parents=True,exist_ok=True);config=directory/"server_config.toml";put(config,patch_toml(raw,update))
    argv=([exe,str(entry)] if entry.suffix==".dll" else [str(entry)])+["--config-file",str(config),"--data-dir",p["data"]]
    extras=shlex.split(p["args"])
    if any(x in ("--config-file","--data-dir") or x.startswith(("--config-file=","--data-dir=")) for x in extras):raise ValueError("Extra arguments cannot override managed config/data paths.")
    for i,word in enumerate(extras):
        cv=extras[i+1] if word=="--cvar" and i+1<len(extras) else word.removeprefix("--cvar=") if word.startswith("--cvar=") else None
        if cv and cv.split("=",1)[0] in ("net.port","net.bindto","status.bind","status.connectaddress","auth.mode","whitelist.enabled","hub.advertise","net.upnp","game.map","game.defaultpreset"):raise ValueError("Use managed form controls for "+cv.split("=",1)[0])
    argv+=extras
    env={}
    if (d/"sdk").is_dir():env["DOTNET_ROOT"]=str(d/"sdk")
    return argv,str(src),env

def maps(p):
    if p.get("engine","ss14")!="ss14":return []
    d,src,_,_,_=ss14_layout(p,False);root=src/"Resources/Prototypes";found=set()
    for folder in (root/"Maps",root/"_AsterReach",root/"AsterReach"):
        if not folder.is_dir():continue
        for f in folder.rglob("*.yml"):
            try:
                if f.stat().st_size>2*1024*1024:continue
                for block in re.split(r"(?m)^(?=-\s*type:)",f.read_text(errors="replace")):
                    if re.match(r"-\s*type:\s*gameMap\b",block):
                        m=re.search(r"(?m)^\s+id:\s*([A-Za-z0-9_.-]+)\s*(?:#.*)?$",block)
                        if m:found.add(m.group(1))
            except OSError:pass
    if p.get("map"):found.add(p["map"])
    return sorted(found)

def available_ss14():
    return {"available":bool(shutil.which("dotnet")) or any((d/"sdk/dotnet").is_file() for d in LEGACY.glob("*")),
            "dotnet":shutil.which("dotnet"),"notes":"Packaged server or installed .NET runtime; source builds require .NET SDK and matching client."}

def build_ss14(p,emit):
    d,src,entry,exe,_=ss14_layout(p,False)
    if not exe:raise ValueError("Install the .NET SDK required by this project, or point to an existing SDK.")
    if (src/".gitmodules").is_file() and (src/".git").exists():
        command_output(["git","-C",str(src),"submodule","update","--init","--recursive"],src,emit)
    projects=[src/"Content.Server/Content.Server.csproj",src/"Content.Client/Content.Client.csproj"]
    if not all(x.is_file() for x in projects):raise ValueError("This is not a full source checkout; use its packaged executable.")
    for x in projects:command_output([str(exe),"build",str(x),"-c","Release","--nologo"],src,emit)
    # Respect the project's actual bin layout, including custom target frameworks.
    matches=sorted(src.glob("Content.Server/bin/Release/**/Content.Server.dll"),key=lambda x:x.stat().st_mtime,reverse=True)
    fixed=src/"bin/Content.Server/Content.Server.dll"
    if fixed.is_file():matches.insert(0,fixed)
    if not matches:raise RuntimeError("Build finished without a recognizable Content.Server.dll.")
    return {"entry":str(matches[0].relative_to(d)),"message":"Server and matching client compiled."}

def command_output(argv,cwd,emit):
    with subprocess.Popen([str(x) for x in argv],cwd=str(cwd),stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,bufsize=1) as proc:
        for line in proc.stdout:emit(line.rstrip()[:1500])
        code=proc.wait()
        if code:raise RuntimeError("Command exited "+str(code))

def acquired_od_tools():
    result={}
    for f in INSTALLS.glob("*/station-acquisition.json"):
        try:
            m=json.loads(f.read_text())
            if m.get("engine")!="opendream":continue
            root=f.parent/"payload"
            for field,names in (("executable",("OpenDreamServer","Robust.Server","OpenDreamServer.dll","Robust.Server.dll")),("compiler",("DMCompiler","DMCompiler.dll"))):
                if field in result:continue
                for name in names:
                    matches=[x for x in root.rglob(name) if x.is_file() and (x.suffix==".dll" or os.access(x,os.X_OK))]
                    if len(matches)==1:result[field]=str(matches[0]);break
        except (OSError,ValueError):continue
    return result

def manifest(d):
    for f in (d/"station-runtime-acquisition.json",d/"station-acquisition.json",d/"acquisition.json",d/".station-acquisition.json",d.parent/"station-runtime-acquisition.json",d.parent/"station-acquisition.json"):
        try:
            o=json.loads(f.read_text())
            if isinstance(o,dict) and str(o.get("schema","")).startswith("station-runtime-acquisition"):return o
        except (OSError,ValueError):pass
    return {}

def installed():
    out=[]
    # Legacy routines: identify current/stable versions, and use the existing profile as authoritative.
    for d in sorted(LEGACY.glob("*"),key=lambda x:x.stat().st_mtime,reverse=True):
        try:
            p=ss14_base({"runtime":str(d)})
            if not p["entry"]:continue
            v=ops.inspect_version(d);p.update({k:v.get(k) for k in ("version","stable")});out.append(p)
        except (OSError,ValueError,TypeError):pass
    # Acquired source or release payload is recorded independently of the old SS14 tree.
    for f in list(INSTALLS.glob("*/station-acquisition.json"))+list(INSTALLS.glob("*/station-runtime-acquisition.json")):
        if len(f.relative_to(INSTALLS).parts)>5:continue
        try:
            o=json.loads(f.read_text())
            if not isinstance(o,dict) or not str(o.get("schema","")).startswith("station-runtime-acquisition"):continue
            pointer=o.get("runtime") or o.get("runtime_relative") or "payload"
            r=path(pointer) if Path(str(pointer)).is_absolute() else (f.parent/str(pointer)).resolve()
            if not r.is_relative_to(INSTALLS.resolve()) or not r.is_dir():continue
            engine=o.get("engine","ss14");entry=o.get("entry") or o.get("entry_hint") or ""
            p=ss14_base({"runtime":str(r)}) if engine=="ss14" else {"runtime":str(r),"data":str(r/"data"),"engine":engine}
            p.update(name=o.get("project_name") or o.get("name") or o.get("project_id") or r.name,version=o.get("version"),stable=ops.inspect_version(r).get("stable"),entry=entry or p.get("entry",""))
            p.setdefault("port",12143 if engine=="ss14" else 1337);p.setdefault("status_port",p["port"]);p.setdefault("bind","127.0.0.1");out.append(p)
        except (OSError,ValueError,TypeError):continue
    # The legacy dropdown is not an archive browser. Current, profile-linked and one per stable version remain visible.
    saved={p["runtime"] for p in load().values()}; legacy=[]; ordinary=[]; stable_seen=set()
    for p in out:
        r=path(p["runtime"])
        if not r.is_relative_to(LEGACY):ordinary.append(p);continue
        v=p.get("version")
        if not legacy or p["runtime"] in saved or external_ss14(p) or (p.get("stable") and v not in stable_seen):
            legacy.append(p)
            if p.get("stable") and v:stable_seen.add(v)
    by_path={p["runtime"]:p for p in legacy+ordinary}
    # Include manually registered installations even if not acquired by the console.
    for p in load().values():by_path.setdefault(p["runtime"],p)
    return list(by_path.values())

def profile_from_acquired(project,result):
    d=path(result["runtime"]);engine=str(result.get("engine") or project["engine"])
    base=ss14_base({"runtime":str(d)}) if engine=="ss14" else {}
    pp=load();used={int(p.get("port",0)) for p in pp.values()}
    port=12143 if engine=="ss14" else 1337
    while port in used:port+=1
    entry=result.get("entry") or result.get("entry_hint") or base.get("entry","")
    name=project["name"]+" "+str(result.get("version",""))[:45]
    data_dir=d/"data"
    if engine=="byond" and entry and Path(str(entry)).suffix.lower() in (".dme",".dmb"):
        data_dir=(d/str(entry)).parent/"data"
    p=normalize({**base,"runtime":str(d),"data":str(data_dir),"engine":engine,"entry":entry,"version":result.get("version"),
                 "name":name,"port":port,"status_port":port,"bind":"127.0.0.1","advertise":False,"args":"","cpus":0,"memory":0})
    key=project["id"]+"-"+hashlib.sha256(str(d).encode()).hexdigest()[:12];key=valid_key(key[:64])
    with MUTEX:
        pp=load();pp.setdefault(key,p);save_all(pp)
    return key

def arg_value(argv,flag):
    for i,a in enumerate(argv):
        if a==flag and i+1<len(argv):return argv[i+1]
        if a.startswith(flag+"="):return a.split("=",1)[1]
    return None

_OBS_CACHE=(0.0,[])
_OBS_MUTEX=threading.Lock()
def observed_ss14(fresh=False):
    """Discover real same-owner servers independently of any manager profile."""
    global _OBS_CACHE
    with _OBS_MUTEX:
        if not fresh and time.monotonic()-_OBS_CACHE[0]<1.2:return _OBS_CACHE[1]
        roots=[path(p["runtime"]) for p in load().values()]
        roots += [p.resolve() for p in LEGACY.glob("*") if p.is_dir()]
        roots += [p.resolve() for p in INSTALLS.glob("*/payload") if p.is_dir()]
        try:socket_lines=run("ss","-H","-lntup",timeout=3).stdout.splitlines()
        except (OSError,subprocess.SubprocessError):socket_lines=[]
        ports={}
        for line in socket_lines:
            f=line.split()
            if len(f)<5:continue
            try:n=int(f[4].rsplit(":",1)[-1])
            except (ValueError,IndexError):continue
            for pid in re.findall(r"\bpid=(\d+)",line):
                ports.setdefault(int(pid),[]).append((f[0].lower(),n,f[4]))
        names={"content.server","content.server.dll","robust.server","robust.server.dll"}
        found=[]
        for proc in Path("/proc").glob("[0-9]*"):
            try:
                if proc.stat().st_uid!=os.getuid():continue
                ident=ops.process_identity(int(proc.name))
                if not ident or ident["uid"]!=os.getuid() or not ident["cwd"]:continue
                argv=ident["argv"];cwd=Path(ident["cwd"])
                if not argv or any("opendream.json_path" in a for a in argv):continue
                # dotnet <assembly> and self-contained server apphost, absolute or relative.
                raw=next((a for a in argv[:6] if Path(a).name.casefold() in names),None)
                if not raw and ident.get("exe") and Path(ident["exe"]).name.casefold() in names:raw=ident["exe"]
                if not raw:continue
                entry=(cwd/raw).resolve()
                if not entry.is_file():continue
                configarg=arg_value(argv,"--config-file")
                config=(cwd/configarg).resolve() if configarg else None
                candidates=[r for r in roots if entry.is_relative_to(r)]
                if config and entry.is_relative_to(config.parent):candidates.append(config.parent)
                if (cwd/"Resources").is_dir() and entry.is_relative_to(cwd):candidates.append(cwd)
                if candidates:runtime=max(candidates,key=lambda r:len(r.parts))
                elif entry.parent.name=="Content.Server" and entry.parent.parent.name=="bin":
                    runtime=entry.parent.parent.parent
                else:runtime=entry.parent
                if runtime.name=="source" and (runtime.parent/"sdk").is_dir():runtime=runtime.parent
                if not config:
                    config=next((p for p in (runtime/"server_config.toml",cwd/"server_config.toml",entry.parent/"server_config.toml") if p.is_file()),None)
                c={}
                if config and config.is_file():
                    try:c=tomllib.loads(config.read_text())
                    except (OSError,ValueError):pass
                dataarg=arg_value(argv,"--data-dir")
                data=str((cwd/dataarg).resolve()) if dataarg else None
                # No DATA cookie or filename heuristic is used for adoption.
                net=c.get("net",{});st=c.get("status",{});g=c.get("game",{});a=c.get("auth",{})
                override={}
                for i,val in enumerate(argv):
                    cv=argv[i+1] if val=="--cvar" and i+1<len(argv) else val.removeprefix("--cvar=") if val.startswith("--cvar=") else None
                    if cv and "=" in cv:k,v=cv.split("=",1);override[k]=v
                def number(v):
                    try:n=int(v);return n if 1<=n<=65535 else None
                    except (ValueError,TypeError):return None
                configured_game=number(override.get("net.port",net.get("port")))
                bind=str(override.get("net.bindto",net.get("bindto","127.0.0.1")))
                status_bind=str(override.get("status.bind",st.get("bind","")))
                configured_status=number(status_bind.rsplit(":",1)[-1]) if ":" in status_bind else None
                sockets=ports.get(ident["pid"],[])
                udp=sorted({n for proto,n,_ in sockets if proto.startswith("udp")})
                tcp=sorted({n for proto,n,_ in sockets if proto.startswith("tcp")})
                game_port=configured_game if configured_game in udp or not udp else udp[0] if len(udp)==1 else None
                http_port=configured_status if configured_status in tcp or not tcp else tcp[0] if len(tcp)==1 else None
                if game_port is None and len(udp)==1:game_port=udp[0]
                if http_port is None and len(tcp)==1:http_port=tcp[0]
                found.append({"pid":ident["pid"],"start_ticks":ident["start_ticks"],"engine":"ss14",
                    "runtime":str(runtime),"entry":str(entry),"data":data,"config":str(config) if config else None,
                    "port":game_port,"status_port":http_port,"bind":bind,"name":g.get("hostname") or "Detected SS14",
                    "map":g.get("map",""),"preset":g.get("defaultpreset",""),"auth":a.get("mode",1),
                    "whitelist":c.get("whitelist",{}).get("enabled",False),"advertise":c.get("hub",{}).get("advertise",False),
                    "persistence":g.get("usepersistence",False),"autosave":g.get("autosaveenabled",False),
                    "pause":g.get("auto_pause_empty",False),"rotation":g.get("map_rotation",False),
                    "connect":st.get("connectaddress",""),"udp_ports":udp,"tcp_ports":tcp})
            except (OSError,ValueError,TypeError,IndexError):continue
        _OBS_CACHE=(time.monotonic(),found);return found

def external_ss14(p,fresh=False):
    if p.get("engine","ss14")!="ss14":return []
    runtime=path(p["runtime"]);data=path(p["data"])
    return [r["pid"] for r in observed_ss14(fresh) if r["data"] and path(r["runtime"])==runtime and path(r["data"])==data]

def adopt_observed(pp,records):
    """Register real, fully scoped running installations; incomplete rows stay visible but unmanaged."""
    changed=False
    for r in records:
        if not r["data"] or not r["port"] or not r["status_port"]:continue
        if r["port"]<1024 or r["status_port"]<1024:continue
        if any(p.get("engine","ss14")=="ss14" and path(p["runtime"])==path(r["runtime"]) and path(p["data"])==path(r["data"]) for p in pp.values()):continue
        try:
            p=normalize({**r,"name":r["name"]+" (detected)","cpus":0,"memory":0})
            # Remove volatile process evidence from stored configuration.
            for field in ("pid","start_ticks","udp_ports","tcp_ports","config"):p.pop(field,None)
            key="detected-"+hashlib.sha256((p["runtime"]+"\0"+p["data"]).encode()).hexdigest()[:16]
            pp[key]=p;changed=True
        except (ValueError,TypeError,OSError):continue
    if changed:save_all(pp)
    return pp

def info(key,p):
    try:
        r=run("systemctl","--user","show",unit(key),"-p","MainPID","-p","ActiveState","-p","SubState","-p","Result",timeout=3)
        vals=dict(x.split("=",1) for x in r.stdout.splitlines() if "=" in x)
        pid=int(vals.get("MainPID",0))
    except (OSError,ValueError,subprocess.SubprocessError): vals={};pid=0
    if pid<=0:
        ext=external_ss14(p)
        if len(ext)==1:
            pid=ext[0];vals["ActiveState"]="active";vals["external"]=True
            vals["observed"]=next((r for r in observed_ss14() if r["pid"]==pid),None)
        elif len(ext)>1:vals["ambiguous"]=True
    return pid or None,vals

def status(p):
    if p["engine"] in ENGINES:
        fn=getattr(ENGINES[p["engine"]],"status",None)
        if fn:
            try:return fn(p)
            except Exception:return None
        return None
    try:
        host=p["bind"] if p["bind"]!="0.0.0.0" else "127.0.0.1"
        opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with opener.open(f"http://{host}:{p['status_port']}/status",timeout=.85) as r:
            data=json.loads(r.read(65536))
            return {k:data.get(k) for k in ("name","players","map","run_level","soft_max_players")}
    except Exception:return None

def port_busy(port,protocol,ls):
    return any(x.split() and x.split()[0].lower().startswith(protocol) and re.search(r":"+str(port)+r"(?:\s|$)",x) for x in ls)

def launch(key,p):
    with MUTEX:
        r=path(p["runtime"])
        if r.is_relative_to(LEGACY):
            with ops.runtime_lock(LEGACY):return launch_locked(key,p)
        if r.is_relative_to(INSTALLS):
            with ops.runtime_lock(INSTALLS):return launch_locked(key,p)
        return launch_locked(key,p)

def launch_locked(key,p):
    p=normalize(p);pid,meta=info(key,p)
    if pid or meta.get("ambiguous"):raise ValueError("Instance is already running.")
    if any(path(other["data"])==path(p["data"]) and info(k,other)[0] for k,other in load().items() if k!=key):
        raise ValueError("Another running station uses this data directory.")
    ls=ops.listeners();protocol="tcp" if p["engine"]=="byond" else "udp"
    if port_busy(p["port"],protocol,ls) or (p["engine"]!="byond" and port_busy(p["status_port"],"tcp",ls)):
        raise ValueError("Requested game/status port is already occupied.")
    path(p["data"]).mkdir(parents=True,exist_ok=True)
    if p["engine"]=="opendream":
        for k,v in acquired_od_tools().items():
            if not p.get(k):p[k]=v
    argv,cwd,env=ss14_command(key,p) if p["engine"]=="ss14" else ENGINES[p["engine"]].command(p)
    service=["systemd-run","--user","--quiet","--collect","--unit="+unit(key),"--service-type=exec",
             "--working-directory="+str(cwd),"--property=TimeoutStopSec=90","--property=KillSignal=SIGTERM","--property=Restart=no","--property=UMask=0077"]
    if p["cpus"]:service+=["--property=CPUQuota="+str(p["cpus"]*100)+"%"]
    if p["memory"]:service+=["--property=MemoryMax="+str(p["memory"])+"M"]
    # Native adapters are opt-in and write only to this server\'s private user-data directory.
    if p["engine"]=="ss14":
        env={**env,"ASTER_REACH_STATION_CONSOLE_LIVE":"1"}
        if p.get("operator_control"):
            env["ASTER_REACH_STATION_CONSOLE_OPERATOR"]="1"
        if p.get("admin_control"):
            adm=path(p["data"])/".station-console-admin";adm.mkdir(mode=0o700,exist_ok=True)
            if adm.resolve()!=adm or adm.stat().st_uid!=os.getuid() or adm.stat().st_mode&0o077:raise ValueError("Private native admin directory must be owned by the desktop user with mode 0700.")
            env.update({"ASTER_REACH_STATION_CONSOLE_ADMIN":"1","ASTER_REACH_STATION_CONSOLE_ADMIN_DIR":str(adm)})
    service+=["--setenv="+str(k)+"="+str(v) for k,v in env.items()]
    r=run(*service,"--",*[str(x) for x in argv],timeout=20)
    if r.returncode:raise RuntimeError(r.stderr.strip() or "Could not launch server.")
    return "Start requested. Actual process and listener status will update."

def stop(key,p):
    pid,meta=info(key,p)
    if meta.get("ambiguous"):raise ValueError("Multiple exact external processes; stop from their original terminal.")
    if not pid:return "Already stopped."
    if meta.get("external"):
        before=next((r for r in observed_ss14(True) if r["pid"]==pid and r["data"] and path(r["runtime"])==path(p["runtime"]) and path(r["data"])==path(p["data"])),None)
        ident=ops.process_identity(pid)
        if not before or not ident or ident["start_ticks"]!=before["start_ticks"]:raise ValueError("External process changed; refresh.")
        os.kill(pid,signal.SIGTERM)
    else:
        r=run("systemctl","--user","stop","--no-block",unit(key))
        if r.returncode:raise RuntimeError(r.stderr.strip() or "Stop request failed.")
    return "Graceful stop requested."

def logs(key,p):
    r=run("journalctl","--user","-u",unit(key),"-n","150","--no-pager","-o","short-iso",timeout=5)
    if r.stdout.strip() and "-- No entries --" not in r.stdout:return r.stdout[-28000:]
    for f in (path(p["runtime"])/"logs/server.stdout",path(p["runtime"])/"logs/server.stderr"):
        if f.is_file():
            with f.open("rb") as stream:stream.seek(max(0,f.stat().st_size-28000));return stream.read().decode(errors="replace")
    return "No recorded server output."

def emit_job(jid,msg):
    with MUTEX:
        j=JOBS[jid];j["message"]=str(msg)[:2000];j["log"]=(j.get("log","")+str(msg)+"\n")[-16000:]

def operator_receipt(operation,status,key=None):
    try:activityops.record(STATE/"activity",operation,status,key)
    except (OSError,ValueError):pass # Logging cannot misreport or prevent an already-authorized operator action.

def job(action,label,fn,profile_key=None):
    jid=secrets.token_hex(8)
    with MUTEX:
        if any(j["state"]=="running" and ((profile_key and j.get("profile_id")==profile_key) or (not profile_key and j["label"]==label)) for j in JOBS.values()):raise ValueError("An operation is already running for "+label)
        JOBS[jid]={"state":"running","action":action,"profile_id":profile_key,"label":label,"message":"Working…","log":"","started":time.time()}
        # Only terminal jobs are evicted.
        for k,j in list(JOBS.items())[:-40]:
            if j["state"]!="running":JOBS.pop(k,None)
    receipt_name={"Acquire":"acquire","Build":"build","Restart":"restart","Backup":"backup","Restore":"restore","Verify backup":"verify-backup","Backup retention":"retention-apply","Cleanup":"cleanup"}.get(action)
    def worker():
        if receipt_name:operator_receipt(receipt_name,"started",profile_key)
        try:
            v=fn(lambda m:emit_job(jid,m))
            with MUTEX:JOBS[jid].update(state="succeeded",result=v,message=(v.get("message") if isinstance(v,dict) else str(v)) or "Done",finished=time.time())
            if receipt_name:operator_receipt(receipt_name,"succeeded",profile_key)
        except Exception as e:
            with MUTEX:JOBS[jid].update(state="failed",message=str(e),finished=time.time())
            if receipt_name:operator_receipt(receipt_name,"failed",profile_key)
    POOL.submit(worker)
    return {"job_id":jid,"message":action+" started: "+label}

def owned_sockets():
    result={}
    try:lines=run("ss","-H","-lntup",timeout=3).stdout.splitlines()
    except (OSError,subprocess.SubprocessError):return result
    for line in lines:
        f=line.split()
        if len(f)<5:continue
        try:host,port=f[4].rsplit(":",1);port=int(port)
        except (ValueError,IndexError):continue
        for raw in re.findall(r"\bpid=(\d+)",line):
            result.setdefault(int(raw),[]).append({"protocol":f[0].lower(),"port":port,"bind":host})
    return result

def observed_process(pid,key=None,p=None,meta=None):
    if not pid:return None,None
    ident=ops.process_identity(pid)
    if not ident or ident.get("uid")!=os.getuid():return None,None
    if key is not None:
        if (meta or {}).get("ambiguous"):return None,None
        if (meta or {}).get("external"):
            record=(meta or {}).get("observed") or {}
            if not record.get("data") or record.get("start_ticks")!=ident["start_ticks"] or path(record["runtime"])!=path(p["runtime"]) or path(record["data"])!=path(p["data"]):return None,None
        else:
            try:
                groups=(Path("/proc")/str(pid)/"cgroup").read_text()
                if not any(unit(key) in line.rsplit(":",1)[-1].split("/") for line in groups.splitlines()):return None,None
            except OSError:return None,None
    try:
        uptime=float(Path("/proc/uptime").read_text().split()[0])-ident["start_ticks"]/os.sysconf("SC_CLK_TCK")
        uptime=max(0,round(uptime,1))
    except (OSError,ValueError,IndexError):uptime=None
    return ident,uptime

SNAPSHOT_LOCK=threading.Lock()

def snapshot():
    with SNAPSHOT_LOCK:return _snapshot()

def _snapshot():
    records=observed_ss14(True)
    with MUTEX:pp=adopt_observed(load(),records);jobs={k:dict(v) for k,v in JOBS.items()}
    ls=ops.listeners();rows={};sockets=owned_sockets()
    for key,p in pp.items():
        pid,meta=info(key,p);actual=next((r for r in records if r["pid"]==pid),None);effective={**p,**{k:actual[k] for k in ("port","status_port","bind") if actual.get(k)}} if actual else p
        ident,uptime=observed_process(pid,key,p,meta);bound=sockets.get(pid,[]) if ident else []
        gameproto="tcp" if p["engine"]=="byond" else "udp";status_port=effective["port"] if p["engine"]=="byond" else effective["status_port"]
        game_owned=next((v for v in bound if v["protocol"].startswith(gameproto) and v["port"]==effective["port"]),None)
        status_owned=next((v for v in bound if v["protocol"].startswith("tcp") and v["port"]==status_port),None)
        st=status(effective) if ident and status_owned else None
        if isinstance(st,dict):st={**st,"verified":True}
        ps=ops.process_stats(pid) if ident else {}
        live_summary=None
        if ident:
            native_live=liveops.read(p,pid)
            if native_live.get("available"):
                live_summary={"available":True,"pid":pid,"schema":"station-console-live.v1","age_seconds":native_live.get("age_seconds"),"connected_sessions":native_live.get("connected_sessions"),"maps_truncated":native_live.get("maps_truncated"),"map_count":len(native_live.get("maps",[])) if native_live.get("maps_truncated") is False else None}
        operator=operatorops.status(p,pid) if ident and p.get("operator_control") else {"available":False}
        if ident and (ops.process_identity(pid) or {}).get("start_ticks")!=ident["start_ticks"]:
            ident=None;uptime=None;st=None;ps={};live_summary=None;operator={"available":False};game_owned=status_owned=None
        rows[key]={"operator":operator,"pid":pid,"running":bool(pid),"status":st,"cpu":ps.get("cpu"),"ram":ps.get("ram"),
                   "udp":port_busy(effective["port"],"udp",ls),"tcp":port_busy(effective["port"] if p["engine"]=="byond" else effective["status_port"],"tcp",ls),
                   "actual_port":effective["port"],"actual_status_port":effective["status_port"],
                   "process_identity_verified":bool(ident),"uptime":uptime,"status_pid":pid if st is not None and status_owned else None,
                   "owned_listeners":{"pid":pid,"game_port":game_owned["port"] if game_owned else None,"status_port":status_owned["port"] if status_owned else None,"bind":game_owned["bind"] if game_owned else None} if ident else None,"live":live_summary,
                   "service":meta,"ambiguous":bool(meta.get("ambiguous"))}
    host=ops.host_stats()
    metric_rows={}
    for key,row in rows.items():
        live=row.get("live") or {}; native=row.get("operator") or {}; st=row.get("status") or {}; pid=row.get("pid")
        count=live.get("connected_sessions") if live.get("available") else st.get("players") if st.get("verified") else None
        metric_rows[key]={"pid":pid,"process":{"pid":pid,"available":row["process_identity_verified"],"cpu":row.get("cpu"),"ram":row.get("ram"),"uptime":row.get("uptime")},"native":{"available":bool(live.get("available") or native.get("available") or st.get("verified")),"pid":pid,"connected_sessions":count,"map_count":live.get("map_count"),"tick_rate":native.get("observed_ticks_per_second")}}
    metricsops.record({"host":host,"profiles":metric_rows})
    return {"profiles":pp,"instances":rows,"host":host,"services":ops.services(),"listeners":ls,
        "processes":records+[{"pid":v["pid"],"profile":k,"engine":pp[k]["engine"],"name":pp[k]["name"],"data":pp[k]["data"]} for k,v in rows.items() if v["pid"] and not any(r["pid"]==v["pid"] for r in records)],"jobs":jobs}

def commands_for(key,p,fork=None):
    rows=commandops.command_catalog(engine=p["engine"],fork=fork)
    pid,meta=info(key,p)
    if not observed_process(pid,key,p,meta)[0]:pid=None
    access_ready=False
    try:
        if p.get("admin_control") and pid:
            access_ready=accessops.ready(p,pid)
    except (OSError,ValueError,TypeError,AttributeError):pass
    opstatus=operatorops.status(p,pid)
    for row in rows:
        operation=row.get("operation") or row.get("typed_operation") or ""
        row["operation"]=operation or None
        if operation.startswith("access:") and not access_ready:
            row.update(supported=False,availability="native-adapter-required")
        if operation=="save":
            row.update(supported=False,availability="Use profile settings")
        schema=row["parameters"]
        for reserved in ("key","profile"):
            schema["properties"].pop(reserved,None)
            if reserved in schema["required"]:schema["required"].remove(reserved)
    if p["engine"]=="ss14":
        for action,label in (("status","Native round status"),("announce","Announce to server"),("pause-lobby","Pause lobby countdown"),("resume-lobby","Resume lobby countdown"),("kick","Kick exact native account")):
            props={"message":{"type":"string","description":"Reason" if action=="kick" else "Announcement","maxLength":512}} if action in ("announce","kick") else {}
            if action=="kick":props["account_id"]={"type":"string","description":"Exact hyphenated native account UUID (not character name)","maxLength":36}
            ok=opstatus.get("available") and (action=="status" or action in opstatus.get("capabilities",[]) and not opstatus.get("request_held"))
            if action in ("pause-lobby","resume-lobby"):ok=ok and opstatus.get("run_level")=="PreRoundLobby" and not opstatus.get("founder_admission_held")
            rows.append({"id":"operator_"+action,"label":label,"description":"Private native operator bridge; compatible server build and opt-in required.","engine":"ss14","category":"players" if action=="kick" else "round","kind":"read-only" if action=="status" else "mutation","parameters":{"type":"object","properties":props,"required":list(props),"additionalProperties":False},"supported":bool(ok),"operation":"operator:"+action,"availability":"native-ready" if ok else "native-adapter-required"})
    return rows

def typed_command(key,p,data):
    row=next((r for r in commands_for(key,p) if r["id"]==data.get("id")),None)
    if not row or not row["supported"]:raise ValueError("This operation is not currently supported.")
    parameters=data.get("parameters",{})
    if not isinstance(parameters,dict):raise ValueError("Expected typed parameters.")
    schema=row["parameters"];props=schema["properties"]
    if set(parameters)-set(props):raise ValueError("Unexpected command parameters.")
    params=dict(parameters)
    for name in schema["required"]:
        if name not in params:raise ValueError("Missing required parameter "+name)
    for name,v in params.items():
        rule=props[name];types=rule.get("type");types=types if isinstance(types,list) else [types]
        valid=any(t=="null" and v is None or t=="string" and isinstance(v,str) or t=="integer" and type(v) is int or t=="number" and type(v) in (int,float) or t=="boolean" and type(v) is bool or t=="object" and isinstance(v,dict) for t in types)
        if not valid:raise ValueError("Invalid parameter "+name)
        if isinstance(v,str) and len(v)>rule.get("maxLength",4096):raise ValueError("Parameter too long: "+name)
        if type(v) in (int,float) and not rule.get("minimum",-10**12)<=v<=rule.get("maximum",10**12):raise ValueError("Parameter out of range: "+name)
    op=row["operation"];params["key"]=key
    if op in ("map_catalog","map_preview"):params["profile"]=p
    if op.startswith("access:"):
        params["operation"]=op.split(":",1)[1]
        return api("access_status" if params["operation"]=="list" else "access_action",params)
    if op.startswith("operator:"):
        action=op.split(":",1)[1];pid,meta=info(key,p)
        if not observed_process(pid,key,p,meta)[0]:pid=None
        if action=="status":return operatorops.status(p,pid)
        operator_receipt("operator-"+action,"requested",key)
        if action=="kick":result=operatorops.request(p,pid,action,params.get("message"),confirm=True,account_id=params.get("account_id"))
        else:result=operatorops.request(p,pid,action,params.get("message"),confirm=True)
        operator_receipt("operator-"+action,result.get("status","unavailable") if result.get("available") else "unavailable",key)
        return result
    if op not in {"snapshot","start","stop","restart","logs","engine_status","map_catalog","map_preview","live_map","build","cleanup","discover","acquire"}:raise ValueError("No typed handler.")
    return api(op,params)

def api(action,data):
    receipt_ops={"start":"start","stop":"stop","save":"save-profile","pin_backup":"pin-backup","access_action":"native-request"}
    operation=receipt_ops.get(action)
    key=data.get("key")
    if operation:
        try:key=valid_key(key)
        except (ValueError,TypeError):key=None
        if key:operator_receipt(operation,"requested",key)
    try:result=_api(action,data)
    except Exception:
        if operation and key:operator_receipt(operation,"failed",key)
        raise
    if operation and key:
        state="dispatched" if action in ("start","stop") else "unavailable" if isinstance(result,dict) and result.get("available") is False else "rejected" if isinstance(result,dict) and result.get("ok") is False else "applied"
        operator_receipt(operation,state,key)
    return result

def explicit_local_output(value,suffix):
    if not isinstance(value,str) or not Path(value).is_absolute() or ".." in Path(value).parts or Path(value).suffix.lower()!=suffix or any(ord(c)<32 for c in value):raise ValueError("Choose an explicit absolute "+suffix+" path in an owner-controlled directory.")
    return value

def _api(action,data):
    if action=="profile_import_preview":return portableops.preview_import(explicit_local_output(data["source"],".json"))
    if action=="snapshot":return snapshot()
    if action=="activity":
        key=data.get("key") or None
        if key is not None:
            key=valid_key(key)
            if key not in load():raise ValueError("Unknown profile.")
        return {"events":activityops.list_events(STATE/"activity",min(500,data.get("limit",100)),key),"summary":activityops.activity_summary(STATE/"activity",key)}
    if action=="discover":return {"runtimes":installed()}
    if action=="catalog":return {"projects":list(PROJECTS.values()),"engine_references":getattr(catalog,"ENGINE_REFERENCES",{})}
    if action=="choices":return {"choices":acquisition.choices(PROJECTS[data["project_id"]])}
    if action=="acquire":
        project=PROJECTS[data["project_id"]];choice=data["choice_id"]
        def acquire_now(emit):
            result=acquisition.acquire(project,choice,INSTALLS,emit)
            key=profile_from_acquired(project,result)
            return {**result,"profile_id":key,"message":"Acquired "+project["name"]+"; profile created. Build source if needed, then Start."}
        return job("Acquire",project["name"],acquire_now)
    if action=="diagnose_profile":return {"diagnostics":capops.diagnostics(data["profile"])}
    if action=="engine_status":
        e={"ss14":available_ss14(),**{k:eng.detect() for k,eng in ENGINES.items()}}
        tools=acquired_od_tools()
        if tools:e["opendream"].update({"available":bool(tools.get("executable")),**tools})
        return {"engines":e}
    if action=="maps":return {"maps":maps(data["profile"])}
    if action=="map_catalog":return mapops.catalog_summary(data["profile"],query=str(data.get("query","")),selectable=data.get("selectable"),fmt=data.get("fmt"))
    if action=="map_preview":return mapops.preview(data["profile"],data["map_id"])
    if action=="live_map":
        key=valid_key(data["key"]);p=load()[key];pid,meta=info(key,p)
        if not observed_process(pid,key,p,meta)[0]:return {"available":False,"reason":"No verified matching server process.","maps":[],"players":[],"legend":{}}
        result=liveops.read(p,pid)
        if not result.get("available") and p["engine"]=="ss14":
            result["reason"]=str(result.get("reason","No fresh telemetry."))+" The native private map/player feed must be included in the server build."
        return result
    if action=="cleanup":
        def clean(emit):
            results=[ops.cleanup(r,load(),emit) for r in (LEGACY,INSTALLS) if r.is_dir()]
            removed=sum(len(r.get("removed",[])) for r in results);archived=sum(len(r.get("archived",[])) for r in results)
            freed=sum(r.get("bytes_freed",0) for r in results)
            return {"message":f"Removed {removed} obsolete builds, archived {archived} unidentified builds; {freed/1024**3:.2f} GiB freed. Saves not removed.","results":results}
        return job("Cleanup","Development runtimes",clean)
    key=valid_key(data["key"])
    if action=="save":
        p=normalize(data["profile"])
        with MUTEX:
            pp=load()
            if p["engine"]=="ss14" and p["map"] and (key not in pp or pp[key].get("map")!=p["map"]):mapops.selectable_map(p,p["map"])
            if key in pp and info(key,pp[key])[0] and p!=pp[key]:raise ValueError("Stop the instance before changing startup options.")
            pp[key]=p;save_all(pp)
        return {"profile":p}
    with MUTEX:p=load()[key]
    if action=="profile_export":return portableops.export(p,explicit_local_output(data["destination"],".json"))
    if action=="fork_capabilities":return {"descriptors":forkops.fork_catalog(p["engine"]),"schema":"station-console-fork-capabilities.v1"}
    if action=="diagnostics_export":
        target=data["destination"]
        if not isinstance(target,str) or not Path(target).is_absolute() or ".." in Path(target).parts or any(ord(c)<32 for c in target):raise ValueError("Choose a new absolute .json path in an owner-controlled directory.")
        actual=snapshot();row=actual["instances"].get(key,{})
        verified=row.get("process_identity_verified") is True
        status=row.get("status") or {};live=row.get("live") or {};operator=row.get("operator") or {}
        count=live.get("connected_sessions") if live.get("available") else status.get("players") if status.get("verified") else None
        state="running" if verified else "unknown" if row.get("pid") else "stopped"
        process={"pid":row.get("pid") if verified else None,"cpu":row.get("cpu") if verified else None,"ram":row.get("ram") if verified else None,"uptime_seconds":row.get("uptime") if verified else None,"players":count if verified else None}
        report={"host":actual["host"],"profiles":[{"engine":p["engine"],"state":state,"running":verified if state!="unknown" else None,"port":row.get("actual_port",p["port"]),"status_port":row.get("actual_status_port",p["status_port"]),"process":process,"native_ready":True if operator.get("available") or live.get("available") else None}],"listeners":[],"services":{}}
        owned=row.get("owned_listeners") or {}
        if verified:
            if owned.get("game_port"):report["listeners"].append({"protocol":"tcp" if p["engine"]=="byond" else "udp","port":owned["game_port"]})
            if owned.get("status_port"):report["listeners"].append({"protocol":"tcp","port":owned["status_port"]})
        pid,meta=info(key,p);ident,_=observed_process(pid,key,p,meta)
        report["local_connectivity"]=connectivityops.diagnose(p,pid if ident else None,observed_identity=ident)
        return diagnosticsops.export(report,target)
    if action=="commands":return {"commands":commands_for(key,p,data.get("fork") or None),"forks":commandops.FORKS}
    if action=="command_action":return typed_command(key,p,data)
    if action=="metrics_export":
        target=data["destination"];view=data.get("view")
        if not isinstance(target,str) or not Path(target).is_absolute() or ".." in Path(target).parts or any(ord(c)<32 for c in target):raise ValueError("Choose a new absolute .csv path in an owner-controlled directory.")
        result=metricsops.history(None,data.get("range_seconds",3600),4000)
        series={k:v for k,v in result["series"].items() if k.startswith("host.") or k.startswith("profile."+key+".")}
        return metricexport.export_snapshot(target,{**result,"series":series,"keys":list(series)},view=view)
    if action=="metrics":
        result=metricsops.history(None,data.get("range_seconds",3600),720)
        series={k:v for k,v in result["series"].items() if k.startswith("host.") or k.startswith("profile."+key+".")}
        return {**result,"series":series,"keys":list(series),"persistence":metricsops.persistence_status()}
    if action=="backup_inventory":return backupsops.backup_inventory(STATE/"backups",{**p,"key":key})
    if action=="verify_backup":return job("Verify backup",p["name"],lambda emit:backupsops.verify_backup({**p,"key":key},STATE/"backups",data["backup_id"],emit),profile_key=key)
    if action=="pin_backup":
        if type(data.get("pinned")) is not bool:raise ValueError("Explicit pin state required.")
        return backupsops.pin_backup(STATE/"backups",{**p,"key":key},data["backup_id"],data["pinned"])
    if action=="retention_preview":return backupsops.retention_preview(STATE/"backups",{**p,"key":key},data.get("keep_newest",3))
    if action=="retention_apply":
        if data.get("confirm") is not True:raise ValueError("Explicit selected backup deletion required.")
        return job("Backup retention",p["name"],lambda emit:backupsops.retention_apply(STATE/"backups",{**p,"key":key},data["plan_id"],data["backup_ids"],data.get("keep_newest",3),emit),profile_key=key)
    if action=="start":
        with MUTEX:
            if any(j["state"]=="running" and j.get("profile_id")==key for j in JOBS.values()):raise ValueError("Finish the active profile operation before starting.")
            return {"message":launch(key,p)}
    if action=="stop":return {"message":stop(key,p)}
    if action=="logs":return {"log":logs(key,p)}
    if action=="diagnostics":
        row=snapshot()["instances"].get(key,{})
        pid,meta=info(key,p);ident,_=observed_process(pid,key,p,meta)
        connectivity=connectivityops.diagnose(p,pid if ident else None,observed_identity=ident)
        try:report=capops.diagnostics(p,row)
        except TypeError:report=capops.diagnostics(p)
        return {"diagnostics":report,"local_connectivity":connectivity}
    if action in ("access_status","access_action"):
        pid,meta=info(key,p)
        if not observed_process(pid,key,p,meta)[0]:pid=None
        op="list" if action=="access_status" else str(data["operation"])
        result=accessops.request(p,pid,op,str(data.get("target") or ""),str(data.get("reason") or ""),data.get("duration_minutes"),whitelist_offset=data.get("whitelist_offset",0),blacklist_offset=data.get("blacklist_offset",0),ban_offset=data.get("ban_offset",0),limit=data.get("limit",128))
        if op in ("whitelist_enable","whitelist_disable") and result.get("ok") and result.get("available"):
            with MUTEX:
                pp=load();pp[key]["whitelist"]=bool(result["whitelist_enabled"]);save_all(pp)
        return result
    if action=="backups":return {"backups":backupsops.list_backups(STATE/"backups",{**p,"key":key})}
    if action in ("backup","restore"):
        if info(key,p)[0] or any(r["data"] and path(r["data"])==path(p["data"]) for r in observed_ss14(True)):
            raise ValueError("Stop all servers using this save before backup or restore.")
        scoped={**p,"key":key};backup_root=STATE/"backups"
        if action=="backup":
            def checkpoint(emit):
                if info(key,p)[0]:raise ValueError("Server started before backup; stop it first.")
                return backupsops.backup(scoped,backup_root,str(data.get("label","")),emit)
            return job("Backup",p["name"],checkpoint,profile_key=key)
        def restore_new(emit):
            if info(key,p)[0]:raise ValueError("Source instance started; stop it first.")
            result=backupsops.restore(scoped,backup_root,str(data["backup_id"]),data["destination"],emit)
            if not isinstance(result,dict):raise RuntimeError("Restore did not report a result.")
            if result.get("ok") is False:raise RuntimeError(str(result.get("error","Restore failed.")))
            destination=result.get("destination") or result.get("data") or data["destination"]
            if p["engine"]=="byond":
                return {**result,"message":"Restored to separate directory. BYOND requires a separate world/runtime and its documented data path before hosting this copy."}
            with MUTEX:
                pp=load();used={int(x["port"]) for x in pp.values()};port=int(p["port"])+1
                while port in used and port<65535:port+=1
                if port>65535 or port in used:raise ValueError("No available profile port; restored data is retained.")
                newkey="restored-"+secrets.token_hex(6);pp[newkey]=normalize({**p,"name":p["name"]+" (restored)","data":str(path(destination)),"port":port,"status_port":port,"advertise":False});save_all(pp)
            return {**result,"profile_id":newkey,"message":"Restored to a new save and created a separate stopped profile. Original save unchanged."}
        return job("Restore",p["name"],restore_new,profile_key=key)
    if action=="restart":
        def restart(emit):
            emit(stop(key,p));deadline=time.monotonic()+90
            while info(key,p)[0] and time.monotonic()<deadline:time.sleep(.5)
            if info(key,p)[0]:raise RuntimeError("Server still stopping; retry when fully stopped.")
            return {"message":launch(key,p)}
        return job("Restart",p["name"],restart,profile_key=key)
    if action=="build":
        if info(key,p)[0]:raise ValueError("Stop this instance before compiling.")
        def build(emit):
            bp=dict(p)
            if bp["engine"]=="opendream":
                for k,v in acquired_od_tools().items():
                    if not bp.get(k):bp[k]=v
            r=build_ss14(bp,emit) if bp["engine"]=="ss14" else ENGINES[bp["engine"]].build(bp,emit)
            if isinstance(r,dict) and r.get("ok") is False:raise RuntimeError(str(r.get("error") or "Build failed"))
            entry=(r.get("entry") or r.get("artifact") or r.get("output_path") or r.get("output")) if isinstance(r,dict) else None
            if entry:
                with MUTEX:
                    pp=load();pp[key]["entry"]=str(entry);save_all(pp)
            return r if isinstance(r,dict) else {"message":"Build completed."}
        return job("Build",p["name"],build,profile_key=key)
    raise ValueError("Unknown operation")

class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def samehost(self):return self.headers.get("Host")==f"127.0.0.1:{self.server.server_port}"
    def reply(self,code,obj):
        b=json.dumps(obj,ensure_ascii=False,default=str).encode();self.send_response(code);self.send_header("Content-Type","application/json; charset=utf-8");self.send_header("Cache-Control","no-store");self.send_header("Content-Length",str(len(b)));self.end_headers();self.wfile.write(b)
    def do_GET(self):
        u=urllib.parse.urlsplit(self.path)
        if not self.samehost() or u.path!="/" or not hmac.compare_digest(urllib.parse.parse_qs(u.query).get("token",[""])[0],TOKEN):
            self.send_error(403);return
        b=PAGE.replace("__TOKEN__",TOKEN).encode()
        self.send_response(200);self.send_header("Content-Type","text/html; charset=utf-8");self.send_header("Cache-Control","no-store");self.send_header("Referrer-Policy","no-referrer");self.send_header("X-Frame-Options","DENY");self.send_header("Content-Length",str(len(b)));self.end_headers();self.wfile.write(b)
    def do_POST(self):
        if not self.samehost() or not hmac.compare_digest(self.headers.get("X-Aster-Token",""),TOKEN):self.reply(403,{"error":"Local session required"});return
        try:
            length=int(self.headers.get("Content-Length","0"))
            if not 0<=length<=65536:raise ValueError("Request too large.")
            data=json.loads(self.rfile.read(length))
            if not isinstance(data,dict):raise ValueError("Expected JSON object.")
            self.reply(200,api(self.path.removeprefix("/api/"),data))
        except Exception as e:self.reply(400,{"error":str(e)})

def install():
    src=Path(sys.argv[0]).resolve();dest=STATE/"station_console.pyz"
    if src!=dest:shutil.copy2(src,dest)
    desktop=run("xdg-user-dir","DESKTOP").stdout.strip() or str(HOME/"Desktop")
    body="[Desktop Entry]\nType=Application\nName=Station Operations Console\nExec=/usr/bin/python3 \""+str(dest)+"\"\nTerminal=false\nIcon=network-server\nCategories=Game;System;\n"
    for p in (HOME/".local/share/applications/station-console.desktop",Path(desktop)/"Station-Operations-Console.desktop"):
        put(p,body);p.chmod(0o755)
        if p.parent==Path(desktop) and shutil.which("gio"):run("gio","set",str(p),"metadata::trusted","true")
    # Replace the old manager shortcut only; never touch the independent Start SS14 launcher.
    for p in (HOME/".local/share/applications/aster-reach-manager.desktop",Path(desktop)/"Aster-Reach-Manager.desktop"):
        if p.is_file():
            try:
                if "aster_reach_manager.py" in p.read_text():p.unlink()
            except OSError:pass
    print("Installed Station Operations Console.",flush=True)

def replace_running_console():
    """When explicitly installing, restart only the prior console, never game processes."""
    lockpath=str(STATE/"manager.lock")
    holders=[]
    for proc in Path("/proc").glob("[0-9]*"):
        try:
            pid=int(proc.name)
            if pid==os.getpid() or proc.stat().st_uid!=os.getuid():continue
            if not any(os.readlink(fd)==lockpath for fd in (proc/"fd").iterdir()):continue
            ident=ops.process_identity(pid)
            if ident and any(re.fullmatch(r"station_operations_console(?: ?\(\d+\))?\.pyz",Path(a).name) for a in ident["argv"]):
                holders.append(ident)
        except (OSError,ValueError,TypeError):continue
    if len(holders)!=1:return False
    # Do not interrupt known ongoing acquisition/build work.
    try:
        url=(STATE/"session").read_text().strip();u=urllib.parse.urlsplit(url)
        if u.hostname=="127.0.0.1" and u.scheme=="http":
            token=urllib.parse.parse_qs(u.query).get("token",[""])[0]
            endpoint=f"http://127.0.0.1:{u.port}/api/snapshot"
            req=urllib.request.Request(endpoint,data=b"{}",headers={"Content-Type":"application/json","X-Aster-Token":token},method="POST")
            with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req,timeout=5) as response:
                old=json.loads(response.read(2*1024*1024))
            if any(j.get("state")=="running" for j in old.get("jobs",{}).values()):
                print("A console job is running; finish it, then rerun the installer.",flush=True);return False
    except Exception:
        pass
    ident=holders[0];now=ops.process_identity(ident["pid"])
    if not now or now["uid"]!=ident["uid"] or now["start_ticks"]!=ident["start_ticks"]:return False
    os.kill(ident["pid"],signal.SIGTERM)
    for _ in range(50):
        try:fcntl.flock(LOCK,fcntl.LOCK_EX|fcntl.LOCK_NB);return True
        except BlockingIOError:time.sleep(.2)
    return False

def main():
    global LOCK
    if os.getuid()==0:raise SystemExit("Run as the desktop user, not root.")
    parser=argparse.ArgumentParser(description="Universal Station Operations Console");parser.add_argument("--install",action="store_true");args=parser.parse_args()
    os.umask(0o077);STATE.mkdir(parents=True,exist_ok=True);INSTALLS.mkdir(exist_ok=True)
    if args.install:install()
    LOCK=(STATE/"manager.lock").open("a")
    try:fcntl.flock(LOCK,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except BlockingIOError:
        if not (args.install and replace_running_console()):
            webbrowser.open((STATE/"session").read_text().strip());return
    if not PROFILES.exists():
        pp={}
        if (OLD/"profiles.json").is_file():
            try:
                for k,p in json.loads((OLD/"profiles.json").read_text()).items():
                    pp[valid_key(k)]=normalize({**p,"engine":"ss14"})
            except (OSError,ValueError,TypeError):pass
        if not pp:
            for p in installed():
                if p.get("engine")=="ss14":
                    pp["aster-reach"]=normalize(p);break
        save_all(pp)
    metricsops.configure_persistence(STATE/"metrics-history.json")
    def sample_metrics():
        while True:
            try:snapshot()
            except Exception:pass
            time.sleep(4)
    threading.Thread(target=sample_metrics,daemon=True,name="station-metrics").start()
    with http.server.ThreadingHTTPServer(("127.0.0.1",0),Handler) as server:
        url=f"http://127.0.0.1:{server.server_port}/?token="+TOKEN
        put(STATE/"session",url);print("Station console ready.",flush=True);webbrowser.open(url)
        try:server.serve_forever()
        except KeyboardInterrupt:pass
        finally:(STATE/"session").unlink(missing_ok=True)
if __name__=="__main__":main()
