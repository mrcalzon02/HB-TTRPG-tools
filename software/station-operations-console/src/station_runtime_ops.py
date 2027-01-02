#!/usr/bin/env python3
"""Station Operations Console: local Linux observations and reversible retention.

No install, privilege escalation, network probing, process signalling, or
automatic cleanup. cleanup() is an explicit owner operation. Only obsolete
verified nonstable generated binaries may be removed; unknown binary trees
are archived recoverably. Save trees, authored source, maps and configuration
are left in place. Unknown releases are never assigned a
semantic version by directory name or modification time.
"""
from __future__ import annotations
import contextlib
import fcntl
import ipaddress
import json
import os
import re
import shlex
import shutil
import socket
import stat
import subprocess
import threading
import time
from pathlib import Path

HOME = Path.home()
_PROC = Path("/proc")
_UID = os.getuid()
_SAMPLE_LOCK = threading.Lock()
_SAMPLES = {}
_SEMVER = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(-[0-9A-Za-z.-]+)?(\+[0-9A-Za-z.-]+)?$")
_HEX40 = re.compile(r"^[a-f0-9]{40}$")
_HEX64 = re.compile(r"^[a-f0-9]{64}$")
_REQUEST = re.compile(r"^[a-f0-9]{32}$")
_LEGACY = re.compile(r"^lci\.aster-reach-02([0-9]{1,3})-(owner-startup-qualification|owner-playtest-launch|owner-startup-delivery)\.v1$")
_RECEIPT_LIMIT = 2 * 1024 * 1024

def _run(*argv, timeout=3):
    try:
        r = subprocess.run(argv, capture_output=True, text=True, timeout=timeout, check=False)
        return r.stdout, r.returncode
    except (OSError, subprocess.SubprocessError):
        return "", None

def _duplicate_free(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError("duplicate receipt key")
        out[key] = value
    return out

def _read_file(path, cap=_RECEIPT_LIMIT, owner_only=False):
    """Read a bounded regular file without following its final symlink."""
    fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK | getattr(os,"O_NOFOLLOW",0))
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode) or st.st_size > cap:
            raise ValueError("not a bounded regular file")
        if owner_only and (st.st_uid != _UID or st.st_mode & 0o022):
            raise ValueError("receipt not owner-controlled")
        with os.fdopen(fd, "rb", closefd=False) as f:
            raw = f.read(cap + 1)
        aft = os.fstat(fd)
        if len(raw) > cap or (st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns) != (aft.st_dev,aft.st_ino,aft.st_size,aft.st_mtime_ns):
            raise ValueError("file changed while reading")
        return raw
    finally:
        os.close(fd)

def _json(path, owner_only=True):
    try:
        # No redirected receipt location, including ancestor symlinks.
        if path.resolve(strict=True) != path:
            return None
        obj = json.loads(_read_file(path,owner_only=owner_only), object_pairs_hook=_duplicate_free)
        return obj if isinstance(obj,dict) else None
    except (OSError, ValueError, UnicodeError):
        return None

def _version_key(v):
    m = _SEMVER.fullmatch(v) if isinstance(v,str) else None
    if not m:
        return None
    return int(m[1]), int(m[2]), int(m[3]), m[4] is None

def _stable(v):
    k = _version_key(v)
    # Aster Reach policy: 0.2.10, .20, .30... only completed positive
    # tenth patch milestones. Prereleases and patch zero aren't milestones.
    return bool(k and k[3] and k[2] > 0 and k[2] % 10 == 0)

def _hex(val, pattern):
    return isinstance(val,str) and pattern.fullmatch(val) is not None

def _receipt_version(runtime, filename, obj):
    """Return (version, project family, receipt) or None.

    Canonical acquisition receipts are written by the acquisition adapter
    only after downloaded/extracted exact bytes are verified and published.
    The explicit runtime ID/path and positive terminal state are checked.
    Legacy Aster Reach native receipts are accepted only with their actual
    positive receipt shape, not loose JSON/name pattern matching.
    """
    schema = obj.get("schema")
    if schema == "station-runtime-acquisition.v1":
        # Canonical acquisition lane writes the receipt beside payload
        # only after download, checked extraction, and atomic publication.
        ver=obj.get("version")
        if isinstance(ver,str) and ver.startswith("v"):ver=ver[1:]
        if (not _version_key(ver) and not _hex(ver,_HEX40)) or filename!=runtime.parent/"station-acquisition.json" or runtime.name!="payload":
            return None
        if obj.get("runtime_relative")!="payload" or obj.get("downloaded_code_executed") is not False:
            return None
        if type(obj.get("download_bytes")) is not int or obj["download_bytes"]<=0 or not _hex(obj.get("archive_sha256"),_HEX64):
            return None
        if type(obj.get("extracted_members")) is not int or obj["extracted_members"]<=0 or type(obj.get("extracted_bytes")) is not int or obj["extracted_bytes"]<0:
            return None
        if type(obj.get("publisher_digest_verified")) is not bool or type(obj.get("compiled")) is not bool:
            return None
        if obj["publisher_digest_verified"] and (not _hex(obj.get("publisher_sha256"),_HEX64) or obj["publisher_sha256"]!=obj["archive_sha256"]):
            return None
        # Keep exact archive binding; no multi-GB rehash during UI polling.
        archive=obj.get("archive_relative")
        if not isinstance(archive,str) or Path(archive).is_absolute() or ".." in Path(archive).parts:return None
        original=runtime.parent/archive
        try:
            if original.resolve(strict=True)!=original or not original.is_file() or original.stat().st_size!=obj["download_bytes"]:return None
        except (OSError,RuntimeError):return None
        family=obj.get("project_id") or obj.get("repository") or obj.get("engine")
        if not isinstance(family,str) or not family.strip():
            return None
        return ver,family.casefold(),filename
    if schema == "station-runtime-release.v1":
        ver=obj.get("version")
        if not _version_key(ver) or obj.get("runtime_id")!=runtime.name or obj.get("verified") is not True:
            return None
        family=obj.get("project") or obj.get("engine")
        if not isinstance(family,str) or not family.strip() or not _hex(obj.get("archive_sha256"),_HEX64):
            return None
        return ver,family.casefold(),filename
    m = _LEGACY.fullmatch(schema) if isinstance(schema,str) else None
    if m is not None:
        if not _hex(obj.get("payload_commit"),_HEX40) or not _hex(obj.get("manifest_sha256"),_HEX64):
            return None
        kind = m[2]
        if kind == "owner-startup-delivery":
            if filename.name != "runner-delivery-receipt.json" or obj.get("fresh_corrected_game_compile_receipt_verified") is not True:
                return None
            if not _hex(obj.get("server_dll_sha256"),_HEX64) or not _hex(obj.get("test_receipt_sha256"),_HEX64):
                return None
        else:
            if obj.get("request_id") != runtime.name or not _hex(runtime.name,_REQUEST):
                return None
            if obj.get("native_ready") is not True or not _hex(obj.get("delivery_receipt_sha256"),_HEX64):
                return None
            if kind == "owner-startup-qualification" and (filename.name!="startup-qualification-receipt.json" or obj.get("cleanup_verified") is not True):
                return None
            if kind == "owner-playtest-launch" and (filename.name!="playtest-launch-receipt.json" or obj.get("status")!="ready-for-owner"):
                return None
        return "0.2."+str(int(m[1])), "aster-reach", filename
    # Historical positive private map qualification has a verified source
    # commit and candidate hash. Its exact receipt filename binds runtime ID.
    # The filename alone is never sufficient.
    old = re.fullmatch(r"aster-reach-02([0-9]{1,3})-private-marked-founder-trial-"+re.escape(runtime.name)+r"\.json",filename.name)
    if old and _hex(runtime.name,_REQUEST) and obj.get("qualified") is True and obj.get("cleanup_verified") is True and obj.get("clean_shutdown_verified") is True and _hex(obj.get("source_commit"),_HEX40) and _hex(obj.get("candidate_sha256"),_HEX64):
        return "0.2."+str(int(old[1])), "aster-reach", filename
    return None

def _release(runtime):
    try:
        runtime = Path(runtime).expanduser().absolute()
        if runtime.resolve(strict=True) != runtime or not runtime.is_dir():
            return None
    except (OSError,RuntimeError):
        return None
    files = [runtime.parent/"station-acquisition.json"]+[runtime/n for n in (
        "station-runtime-acquisition.json","station-runtime-acquisition-receipt.json",
        "acquisition-receipt.json","runtime-release.json","release-receipt.json",
        "runner-delivery-receipt.json","startup-qualification-receipt.json","playtest-launch-receipt.json")]
    # Existing Aster Reach archive stores older qualification receipts in
    # ~/.local/share/LCIArchive/receipts. Only exact runtime-bound paths.
    for parent in runtime.parents:
        if parent.name == "LCIArchive":
            try:
                files.extend(sorted((parent/"receipts").glob("aster-reach-02*-private-marked-founder-trial-"+runtime.name+".json")))
            except OSError:
                pass
            break
    found = []
    for f in files:
        obj = _json(f)
        if obj is not None:
            value = _receipt_version(runtime,f,obj)
            if value:
                found.append(value)
    if len({x[0] for x in found}) != 1:
        return None
    return found[0]

def inspect_version(runtime):
    row = _release(runtime)
    if row is None:
        return {"version":None,"stable":False,"source":None}
    return {"version":row[0],"stable":_stable(row[0]),"source":str(row[2])}

def _samples(key, total, used, factor=100.0):
    with _SAMPLE_LOCK:
        prior = _SAMPLES.get(key)
        _SAMPLES[key] = (total,used)
        if len(_SAMPLES)>2048:
            # insertion ordered; retain latest bounded observations
            for k in list(_SAMPLES)[:512]:
                if k!=key: _SAMPLES.pop(k,None)
    if prior is None or total<=prior[0] or used<prior[1]:
        return None
    return round((used-prior[1])/(total-prior[0])*factor,1)

def _pid_fields(pid):
    if isinstance(pid,bool) or not isinstance(pid,int) or pid <= 0:
        raise ValueError("invalid PID")
    line = (_PROC/str(pid)/"stat").read_text()
    # comm can contain spaces and closing parens. The final ')' delimits it.
    fields=line.rsplit(")",1)[1].split()
    # fields starts at proc field 3: fields 14,15 -> 11,12; field22 ->19.
    return int(fields[19]), int(fields[11])+int(fields[12])

def process_identity(pid):
    """Exact read-only process identity; incompatible/reused PID -> None.
    Use the start tick alongside PID for subsequent comparisons. No signals.
    """
    try:
        start,_ = _pid_fields(pid)
        p=_PROC/str(pid)
        uid=p.stat().st_uid
        # proc pseudo files have reported size zero; cap read directly.
        with (p/"cmdline").open("rb") as f:
            raw=f.read(128*1024+1)
        if len(raw)>128*1024:
            return None
        args=raw.decode(errors="surrogateescape").rstrip("\0").split("\0") if raw else []
        try: cwd=os.readlink(p/"cwd")
        except OSError: cwd=None
        try: exe=os.readlink(p/"exe")
        except OSError: exe=None
        if _pid_fields(pid)[0]!=start or p.stat().st_uid!=uid:
            return None
        return {"pid":pid,"start_ticks":start,"uid":uid,"argv":args,"cwd":cwd,"exe":exe}
    except (ValueError,IndexError,OSError):
        return None

def process_stats(pid):
    out={"cpu":None,"ram":None}
    try:
        if isinstance(pid,bool):return out
        pid=int(pid)
        start,ticks=_pid_fields(pid)
        m=re.search(r"(?m)^VmRSS:\s+(\d+)\s+kB",(_PROC/str(pid)/"status").read_text())
        if _pid_fields(pid)[0]!=start:
            return out
        out["cpu"]=_samples(("pid",pid,start),time.monotonic(),ticks/os.sysconf("SC_CLK_TCK"))
        out["ram"]=int(m[1])//1024 if m else None
    except (ValueError,IndexError,OSError,TypeError):
        pass
    return out

def host_stats():
    out=dict(cpu=None,ram_total=None,ram_used=None,swap_used=None,disk_free=None,rx=None,tx=None,ips="")
    try:
        row=(_PROC/"stat").read_text().splitlines()[0].split()
        nums=[int(x) for x in row[1:9]]
        total=sum(nums); used=total-nums[3]-nums[4]
        out["cpu"]=_samples("host-cpu",total,used)
    except (OSError,ValueError,IndexError):
        pass
    try:
        mem={}
        for line in (_PROC/"meminfo").read_text().splitlines():
            key,value=line.split(":",1)
            mem[key]=int(value.split()[0])
        out["ram_total"]=mem["MemTotal"]//1024
        out["ram_used"]=(mem["MemTotal"]-mem["MemAvailable"])//1024
        out["swap_used"]=(mem.get("SwapTotal",0)-mem.get("SwapFree",0))//1024
    except (OSError,ValueError,IndexError,KeyError): pass
    try: out["disk_free"]=round(shutil.disk_usage(HOME).free/1024**3,1)
    except OSError: pass
    try:
        rx=tx=0; interfaces=[]
        for line in (_PROC/"net/dev").read_text().splitlines()[2:]:
            name,values=line.split(":",1);name=name.strip()
            if name=="lo":continue
            row=list(map(int,values.split()));rx+=row[0];tx+=row[8];interfaces.append(name)
        now=time.monotonic();key=tuple(sorted(interfaces))
        out["rx"]=_samples(("rx",key),now,rx,1/1024)
        out["tx"]=_samples(("tx",key),now,tx,1/1024)
        out["interfaces"]=interfaces
    except (OSError,ValueError,IndexError): pass
    raw,rc=_run("hostname","-I")
    if rc==0:
        ips=[]
        for x in raw.split():
            try: ips.append(str(ipaddress.ip_address(x)))
            except ValueError: pass
        out["ips"]=" ".join(ips)
    return out

def _proc_address(value,v6):
    addr,port=value.split(":")
    raw=bytes.fromhex(addr)
    if v6: raw=b"".join(raw[i:i+4][::-1] for i in range(0,16,4))
    else: raw=raw[::-1]
    host=socket.inet_ntop(socket.AF_INET6 if v6 else socket.AF_INET,raw)
    return ("["+host+"]" if v6 else host)+":"+str(int(port,16))

def listeners():
    """Observed local TCP listen/UDP bound endpoints; no external probes."""
    raw,rc=_run("ss","-H","-lntu")
    if rc==0:return raw.splitlines()
    rows=[]
    for proto in ("tcp","tcp6","udp","udp6"):
        try:
            for line in (_PROC/"net"/proto).read_text().splitlines()[1:]:
                f=line.split()
                if f[3]!=("0A" if proto.startswith("tcp") else "07"):continue
                address=_proc_address(f[1],proto.endswith("6"))
                rows.append(("tcp LISTEN" if proto.startswith("tcp") else "udp UNCONN")+" 0 0 "+address+" *:*")
        except (OSError,ValueError,IndexError):continue
    return rows

def services():
    """Observe common local network/service manager status, no LCI."""
    out={}
    for name in ("network-online.target","NetworkManager.service","systemd-networkd.service","systemd-resolved.service"):
        raw,rc=_run("systemctl","is-active",name,timeout=2)
        out[name]=raw.strip() or "unknown"
    raw,rc=_run("systemctl","--user","is-system-running",timeout=2)
    out["user service manager"]=raw.strip() or "unavailable"
    for prefix in (["systemctl","--user"],["systemctl"]):
        raw,rc=_run(*prefix,"list-units","--all","--type=service","--no-legend","--plain",timeout=3)
        if rc!=0:continue
        for line in raw.splitlines():
            f=line.split()
            if len(f)>=4 and re.search(r"(?i)(station-operations|aster-reach|ss13|ss14|opendream|dreamdaemon|byond)",f[0]):
                out[("user:" if "--user" in prefix else "system:")+f[0]]=f[2]+"/"+f[3]
    return out

# ----- Explicit binary retention and cleanup -----

def _owner_dir(path):
    try:
        st=path.lstat()
        return path.resolve(strict=True)==path and stat.S_ISDIR(st.st_mode) and st.st_uid==_UID and not st.st_mode&0o022
    except (OSError,RuntimeError):return False

def _within(path,base):
    try:path.relative_to(base);return True
    except ValueError:return False

def _strings(value,depth=0):
    if depth>10:return
    if isinstance(value,Path):yield str(value)
    elif isinstance(value,str):yield value
    elif isinstance(value,dict):
        for k,v in value.items():
            if isinstance(k,str):yield k
            yield from _strings(v,depth+1)
    elif isinstance(value,(list,tuple,set)):
        for v in value:yield from _strings(v,depth+1)

def _matches_ref(text,runtime):
    if not isinstance(text,str):return False
    t=text.replace("${HOME}",str(HOME)).replace("$HOME",str(HOME))
    if t.startswith("~"):t=str(HOME)+t[1:]
    # Normal literal paths including quotes and CLI arguments. Directory
    # component boundary prevents matches to a different longer name.
    if re.search(re.escape(str(runtime))+r"(?=$|[/\s\"'=:;,])",t):return True
    # Canonical receipt runtime_id sometimes appears as installation
    # directory rather than payload; preserve exact installation references.
    if runtime.name=="payload":
        if re.search(re.escape(str(runtime.parent))+r"(?=$|[/\s\"'=:;,])",t):return True
        if t==runtime.parent.name:return True
    elif t==runtime.name:return True
    # Resolve an absolute path or symlink if the complete string names one.
    if t.startswith("/") and "\0" not in t:
        try:return _within(Path(t).resolve(),runtime)
        except (OSError,RuntimeError,ValueError):pass
    return False

def _profile_files():
    data=Path(os.environ.get("XDG_DATA_HOME",str(HOME/".local/share"))).expanduser()
    state=Path(os.environ.get("XDG_STATE_HOME",str(HOME/".local/state"))).expanduser()
    for base in (data,state):
        for name in ("aster-reach-manager","station-operations-console","station-operations","station-ops","universal-station-console","station-console"):
            for f in ("profiles.json","instances.json","current.json"):
                yield base/name/f

def _desktop_folders():
    raw,rc=_run("xdg-user-dir","DESKTOP",timeout=2)
    d=Path(raw.strip()) if rc==0 and raw.strip().startswith("/") else HOME/"Desktop"
    data=Path(os.environ.get("XDG_DATA_HOME",str(HOME/".local/share")))
    config=Path(os.environ.get("XDG_CONFIG_HOME",str(HOME/".config")))
    return (d,HOME/"Desktop",data/"applications",config/"autostart",
            config/"systemd/user",Path("/etc/systemd/system"),Path("/usr/share/applications"))

def _shortcut_text(path):
    try:
        # Desktop symlinks may point at a user launch script; resolve only
        # read-only, no command execution and no environment expansion beyond HOME.
        p=path.resolve(strict=True)
        raw=_read_file(p,cap=256*1024).decode(errors="replace")
    except (OSError,ValueError,RuntimeError):return None
    pieces=[raw]
    # Follow a single explicitly named, locally owned script from Exec/
    # ExecStart. No shell, script execution, command substitutions or globbing.
    for line in raw.splitlines():
        if not line.startswith(("Exec=","ExecStart=")):continue
        try:
            words=shlex.split(line.split("=",1)[1])
        except ValueError:continue
        for word in words[:12]:
            w=word.replace("${HOME}",str(HOME)).replace("$HOME",str(HOME))
            if w.startswith("~/"):w=str(HOME)+w[1:]
            if not w.startswith("/") or not w.endswith((".sh",".py",".desktop")):continue
            try:
                script=Path(w).resolve(strict=True)
                if not _within(script,HOME) or script.stat().st_uid!=_UID:continue
                pieces.append(_read_file(script,cap=256*1024).decode(errors="replace"))
            except (OSError,ValueError,RuntimeError):pass
    return "\n".join(pieces)

def _profiles_refs(profiles):
    out=list(_strings(profiles))
    for p in _profile_files():
        try:
            obj=_json(p)
            if obj is not None:out.extend(_strings(obj))
        except OSError:pass
    return out

def _shortcut_refs():
    rows=[];uncertain=[]
    seen=set()
    for folder in _desktop_folders():
        try:
            # user systemd unit files may be in .wants directories; direct
            # unit definitions and enabled symlinks are included.
            files=list(folder.glob("*.desktop"))+list(folder.glob("*.service"))+list(folder.glob("*.wants/*.service"))
        except OSError:continue
        for p in files:
            if p in seen:continue
            seen.add(p)
            raw=_shortcut_text(p)
            if raw is not None:
                rows.append((str(p),raw))
            elif re.search(r"(?i)(aster-reach|ss13|ss14|opendream|dreamdaemon|station-operations)",p.name):
                uncertain.append(str(p))
    return rows,uncertain

def _active_refs():
    rows=[];uncertain=[]
    try: procs=list(_PROC.glob("[0-9]*"))
    except OSError:return [],["/proc unavailable"]
    for p in procs:
        pid=int(p.name)
        info=process_identity(pid)
        if info is None:
            # A racing exited PID is benign. An existing unreadable process
            # owned by this desktop user is an unresolved launch reference.
            try:
                if p.stat().st_uid==_UID:uncertain.append("PID "+p.name)
            except OSError:pass
            continue
        words=info["argv"]
        if not words:continue # kernel thread/zombie
        values=list(words)
        if info["cwd"]:values.append(info["cwd"])
        if info["exe"]:values.append(info["exe"].removesuffix(" (deleted)"))
        if info["cwd"]:
            for arg in words:
                if arg and not arg.startswith("-") and "/" in arg and not arg.startswith("/"):
                    try:values.append(str((Path(info["cwd"])/arg).resolve()))
                    except (OSError,RuntimeError,ValueError):pass
        # If a probable game process has relative launch argv but its cwd
        # is not readable, no safe runtime identity can be ruled out.
        game=any(re.search(r"(?i)(dotnet|Content\.Server|DreamDaemon|OpenDreamServer|Robust\.Server|\.dmb$)",x) for x in words[:8])
        if game and not info["cwd"] and not any(x.startswith("/") for x in words[1:]):
            uncertain.append("game PID "+p.name)
        rows.append((pid,values))
    return rows,uncertain

def _discover(root):
    out=[]
    for p in sorted(root.iterdir()):
        if not _owner_dir(p):continue
        # Canonical acquisitions use installation/payload with sibling
        # receipt. Never infer a runnable release from a source archive.
        if _owner_dir(p/"payload") and (p/"station-acquisition.json").is_file():
            out.append((p/"payload",p.name+"/payload"))
        elif any((p/x).is_dir() for x in ("source/bin","source/obj","sdk","bin","obj")) or any((p/x).is_file() for x in ("Content.Server.dll","OpenDreamServer","DreamDaemon")):
            out.append((p,p.name))
        elif _release(p) is not None:
            out.append((p,p.name))
    return out

def _protected(root, candidates, profiles):
    reasons={p:set() for p,_ in candidates}
    ptexts=_profiles_refs(profiles)
    shortcuts,shortcut_unknown=_shortcut_refs()
    active,proc_unknown=_active_refs()
    # Explicit unresolved station shortcut or same-user process identity
    # conservatively holds every runtime; a hidden launch reference must
    # not cause retirement of an active binary tree.
    if shortcut_unknown or proc_unknown:
        for p in reasons:
            reasons[p].add("unresolved process/shortcut identity")
    for p in reasons:
        if any(_matches_ref(v,p) for v in ptexts):
            reasons[p].add("profile/current configuration")
        for name,raw in shortcuts:
            if _matches_ref(raw,p):reasons[p].add("shortcut/service: "+Path(name).name)
            # Root-only dynamic selection (e.g. shell find newest): retain
            # all unless an explicit candidate path is present.
            elif str(root) in raw.replace("${HOME}",str(HOME)).replace("$HOME",str(HOME)) and not any(_matches_ref(raw,q) for q in reasons):
                reasons[p].add("dynamic runtime shortcut/service")
        for pid,values in active:
            if any(_matches_ref(v,p) for v in values):
                reasons[p].add("running process "+str(pid))
    for link in root.iterdir():
        if link.name.lower() not in ("current","active","latest","selected","production") and not link.is_symlink():continue
        try: target=link.resolve(strict=True)
        except (OSError,RuntimeError):continue
        for p in reasons:
            if _within(target,p) or (p.name=="payload" and target==p.parent):
                reasons[p].add("current alias "+link.name)
    # Highest authenticated semantic release per project/engine family.
    versions={}
    for p in reasons:
        rec=_release(p)
        if rec is None:continue
        key=_version_key(rec[0])
        if key is None:
            # Commit-pinned acquisition is known, but cannot participate
            # in semantic retention ordering.
            reasons[p].add("non-semantic pinned acquisition")
            continue
        if _stable(rec[0]):reasons[p].add("stable tenth-patch checkpoint")
        prev=versions.get(rec[1])
        if prev is None or key>prev:versions[rec[1]]=key
    for p in reasons:
        rec=_release(p)
        if rec and _version_key(rec[0]) is not None and _version_key(rec[0])==versions.get(rec[1]):
            reasons[p].add("newest verified release of project")
    # Preserve the newest complete legacy binary layout as a fallback
    # where older deployments have no formal current marker.
    legacy=[p for p in reasons if (p/"source/bin/Content.Server/Content.Server.dll").is_file()]
    if legacy:
        newest=max(legacy,key=lambda p:p.stat().st_mtime_ns)
        reasons[newest].add("newest retained legacy candidate")
    return reasons

@contextlib.contextmanager
def runtime_lock(root):
    """Owner-local advisory lock; share with manager Start/Restart.
    Foreign tools cannot be forced to honor it: cleanup rechecks actual
    references immediately before and after archival too.
    """
    root=Path(root).expanduser().absolute()
    if not _owner_dir(root):raise ValueError("runtime root is not an owner-controlled actual directory")
    lock_path=root/".station-runtime-ops.lock"
    fd=os.open(lock_path,os.O_CREAT|os.O_RDWR|os.O_NONBLOCK|getattr(os,"O_NOFOLLOW",0),0o600)
    try:
        s=os.fstat(fd)
        if not stat.S_ISREG(s.st_mode) or s.st_uid!=_UID or s.st_nlink!=1 or s.st_mode&0o077:
            raise ValueError("runtime lock is not owner-private")
        fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        yield
    finally:os.close(fd)

def _safe_output(runtime,target):
    """A known generated output, no redirected/mounted tree and no
    campaign-save/database paths. The whole output is renamed, never
    unlinked; SDK/source-build output can contain native assets.
    """
    try:
        if not _within(target,runtime) or target.resolve(strict=True)!=target:return False
        st=target.lstat()
        if st.st_uid!=_UID or st.st_mode&0o022 or target.is_symlink() or os.path.ismount(target):return False
        if stat.S_ISREG(st.st_mode):
            return st.st_nlink==1 and target.suffix.lower() in (".dll",".dmb",".rsc",".exe",".pdb",".json","")
        if not stat.S_ISDIR(st.st_mode):return False
        dev=st.st_dev
        scanned=0
        def fail_walk(err):raise err
        for directory,dirs,files in os.walk(target,followlinks=False,onerror=fail_walk):
            for name in dirs+files:
                scanned+=1
                if scanned>250000:return False
                p=Path(directory)/name
                s=p.lstat()
                # No links, nested mounts, foreign-owned or shared files.
                # Any plausible live save/database prevents moving a tree.
                if s.st_dev!=dev or s.st_uid!=_UID or s.st_mode&0o022 or p.is_symlink() or os.path.ismount(p) or not (stat.S_ISREG(s.st_mode) or stat.S_ISDIR(s.st_mode)):
                    return False
                if stat.S_ISREG(s.st_mode) and (s.st_nlink!=1 or p.suffix.lower() in (".db",".sqlite",".sqlite3",".sav",".save") or p.name.endswith(("-wal","-journal","-shm"))):
                    return False
                if stat.S_ISDIR(s.st_mode) and name.lower() in ("save","saves","savegames","userdata","playerdata","database","data","campaign-saves","maps","worlds"):
                    return False
        return True
    except (OSError,RuntimeError):return False

def _output_targets(runtime):
    selected=[]
    for rel in ("source/bin","source/obj","sdk","bin","obj"):
        p=runtime/rel
        if p.is_dir() and _safe_output(runtime,p):
            selected.append(p)
    # Generic official release assets can expose a root compiled entrypoint.
    # Its exact receipt entry hint authorizes only recognizable compiled
    # files, never source projects, arbitrary assets, config or map trees.
    obj=_json(runtime.parent/"station-acquisition.json") if runtime.name=="payload" else None
    if obj and obj.get("schema")=="station-runtime-acquisition.v1":
        hint=obj.get("entry_hint")
        if isinstance(hint,str):
            try:
                p=(runtime/hint).absolute()
                allowed=p.suffix.lower() in (".dll",".dmb",".exe") or p.name in ("Content.Server","DreamDaemon","DreamMaker","OpenDreamServer","Robust.Server")
                if allowed and p.is_file() and _safe_output(runtime,p) and not any(_within(p,x) for x in selected):
                    selected.append(p)
                    if p.suffix.lower()==".dmb":
                        sibling=p.with_suffix(".rsc")
                        if sibling.is_file() and _safe_output(runtime,sibling):selected.append(sibling)
                    if p.suffix.lower()==".dll":
                        for suffix in (".deps.json",".runtimeconfig.json",".pdb"):
                            sibling=p.with_suffix(suffix)
                            if sibling.is_file() and _safe_output(runtime,sibling):selected.append(sibling)
            except (OSError,ValueError):pass
    return selected

def _safe_delete_output(runtime,target):
    # Known generated binary trees only; preserve any evidence of authored
    # source/maps/config/save. A legacy output tree can move recoverably
    # despite embedded generated resources, but may not be deleted if
    # these ambiguous files exist. Canonical source acquisitions are held
    # by cleanup before reaching this predicate.
    if not _safe_output(runtime,target):return False
    if target.is_file():
        return target.suffix.lower() in (".dll",".dmb",".rsc",".exe",".pdb","") or target.name.endswith((".deps.json",".runtimeconfig.json"))
    try:
        for directory,dirs,files in os.walk(target,followlinks=False,onerror=lambda e: (_ for _ in ()).throw(e)):
            for name in files:
                p=Path(directory)/name;n=name.lower();ext=p.suffix.lower()
                if ext in (".dm",".dme",".dmm",".map",".tmx",".yml",".yaml",".csproj",".fsproj",".vbproj",".sln",
                           ".py",".sh",".toml",".ini",".cfg",".conf",".save",".sav"):
                    return False
                if ext in (".cs",".fs",".vb") and not n.endswith((".g.cs",".assemblyinfo.cs",".assemblyattributes.cs",".globalusings.g.cs")):
                    return False
                if ext==".json" and re.search(r"(?i)(save|campaign|world|map|config)",n) and not n.endswith((".runtimeconfig.json",".deps.json",".runtimeconfig.dev.json")):
                    return False
        return True
    except OSError:return False

def _allocated_bytes(path):
    try:
        st=path.lstat()
        if stat.S_ISREG(st.st_mode):return st.st_blocks*512
        if not stat.S_ISDIR(st.st_mode):return 0
        total=0
        for directory,dirs,files in os.walk(path,followlinks=False,onerror=lambda e: (_ for _ in ()).throw(e)):
            for name in files:
                q=Path(directory)/name;s=q.lstat()
                if stat.S_ISREG(s.st_mode):total+=s.st_blocks*512
        return total
    except OSError:return 0

def _delete_staged(destination,target):
    # Recheck bounded owner-controlled staged path. No deletion through
    # symlinks or fallback shell. rmtree on Linux uses fd-relative symlink
    # attack-resistant removal; refuse platforms lacking that primitive.
    if not _safe_delete_output(destination,target):
        raise ValueError("compiled output no longer safe to delete")
    if target.is_dir():
        if not shutil.rmtree.avoids_symlink_attacks:
            raise ValueError("safe fd-based tree deletion unavailable")
        shutil.rmtree(target)
    else:
        target.unlink()

def _ensure_private(path,base):
    if not _within(path,base):raise ValueError("archive path escaped base")
    current=base
    if not _owner_dir(current):raise ValueError("archive base unsafe")
    for name in path.relative_to(base).parts:
        current=current/name
        try:current.mkdir(mode=0o700)
        except FileExistsError:pass
        if not _owner_dir(current):raise ValueError("archive directory redirected or not owner controlled")

def _write_record(path,data):
    if path.exists():raise ValueError("archive receipt already exists")
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|getattr(os,"O_NOFOLLOW",0),0o600)
    with os.fdopen(fd,"w") as f:
        json.dump(data,f,indent=2);f.write("\n");f.flush();os.fsync(f.fileno())

def cleanup(root,profiles,emit=None):
    """Explicitly clean unreferenced obsolete binary outputs.

    Never delete or copy a whole runtime. Known obsolete nonstable binary
    outputs are moved to a controlled staging tree, reference-checked again,
    then deleted. Unknown legacy outputs are moved recoverably only.
    Source, maps, data, configuration, current and stable releases remain.
    bytes_freed is the observed filesystem free-space change; allocated
    bytes of completed removals are reported separately.
    """
    result={"retained":[],"kept":[],"archived":[],"unknown":[],"held":[],"removed":[],
            "bytes_freed":0,"allocated_bytes_removed":0,"observed_free_delta":0,"note":"Known obsolete compiled outputs removed; unknown binaries archived recoverably."}
    def report(msg):
        if emit is not None:
            try:emit(msg)
            except Exception:pass
    root=Path(root).expanduser().absolute()
    if _UID==0 or not _owner_dir(root) or not _owner_dir(root.parent):
        result["held"].append({"runtime":str(root),"reason":"owner-controlled runtime root required; do not use sudo"})
        return result
    try:
        free_before=shutil.disk_usage(root).free
        with runtime_lock(root):
            candidates=_discover(root)
            reasons=_protected(root,candidates,profiles)
            for p,rel in candidates:
                ident=inspect_version(p)
                if ident["version"] is None:result["unknown"].append(str(p))
                keep=sorted(reasons[p])
                if keep:
                    result["retained"].append({"runtime":str(p),"version":ident["version"],"reasons":keep})
                    report("Retained "+rel+": "+", ".join(keep))
                    continue
                acquisition=_json(p.parent/"station-acquisition.json") if p.name=="payload" else None
                if acquisition and acquisition.get("kind")=="source":
                    result["held"].append({"runtime":str(p),"reason":"source acquisition retained intact"})
                    continue
                targets=_output_targets(p)
                known=ident["version"] is not None
                if known:
                    ambiguous=[q for q in targets if not _safe_delete_output(p,q)]
                    if ambiguous:
                        result["held"].append({"runtime":str(p),"reason":"possible authored source/map/config in output; retained",
                                               "paths":[str(q.relative_to(p)) for q in ambiguous]})
                    targets=[q for q in targets if q not in ambiguous]
                if not targets:
                    result["held"].append({"runtime":str(p),"reason":"no safely identified generated binary outputs"})
                    report("Held "+rel+": no safe binary output")
                    continue
                # Unknown canonical source payloads may contain arbitrary
                # authored source/output layouts. Preserve them whole.
                if p.name=="payload" and ident["version"] is None:
                    result["held"].append({"runtime":str(p),"reason":"unclassified acquired payload; retained intact"})
                    continue
                archive_base=root.parent/("retired-unclassified" if ident["version"] is None else "retired-versions")
                destination=archive_base/rel
                moved=[];deleted=[];attempted_delete=[];allocated=0
                try:
                    if destination.exists() or destination.is_symlink():
                        raise ValueError("retirement destination already exists; reconcile prior archive")
                    # Reopen all references and current version immediately
                    # before any binary move. Directory/version changes hold.
                    if not _owner_dir(p) or inspect_version(p)!=ident or _protected(root,candidates,profiles)[p]:
                        raise ValueError("runtime acquired a protected reference")
                    _ensure_private(destination,root.parent)
                    # Write recovery intent BEFORE any rename; relative list
                    # doubles as recovery instructions if power is lost.
                    pairs=[(q,destination/q.relative_to(p)) for q in targets]
                    intent={"schema":"station-runtime-retirement.v1","runtime":str(p),"version":ident["version"],
                            "source_receipt":ident["source"],"time_utc":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()),
                            "paths":[{"from":str(src),"to":str(dst)} for src,dst in pairs]}
                    _write_record(destination/"retirement-intent.json",intent)
                    for src,dst in pairs:
                        if _protected(root,candidates,profiles)[p] or not _safe_output(p,src):
                            raise ValueError("protected reference or changed binary output appeared")
                        _ensure_private(dst.parent,root.parent)
                        if dst.exists() or dst.is_symlink():raise ValueError("archive target already exists")
                        # rename only: cross-device error holds, no
                        # fallback copy-and-delete and no recursive deletion.
                        os.rename(src,dst)
                        moved.append((src,dst))
                    # External direct launches may not honor our lock.
                    if _protected(root,candidates,profiles)[p]:
                        raise ValueError("protected reference appeared during archival")
                    if known:
                        # Reopen the exact authoritative semantic version;
                        # never delete a stable/unknown/current package.
                        if inspect_version(p)!=ident or not _version_key(ident["version"]) or _stable(ident["version"]):
                            raise ValueError("obsolete semantic release proof changed")
                        _write_record(destination/"deletion-intent.json",{**intent,"status":"delete-verified-compiled-only"})
                        for src,dst in moved:
                            if _protected(root,candidates,profiles)[p] or inspect_version(p)!=ident:
                                raise ValueError("runtime became protected before compiled deletion")
                            size=_allocated_bytes(dst)
                            attempted_delete.append((src,dst))
                            _delete_staged(destination,dst)
                            deleted.append((src,dst));allocated+=size
                        _write_record(destination/"retirement-complete.json",{**intent,"status":"deleted-compiled-output","deleted":True,
                                                                            "allocated_bytes_removed":allocated})
                        result["removed"].append({"runtime":str(p),"version":ident["version"],"receipt":str(destination/"retirement-complete.json"),
                                                  "paths":[str(src.relative_to(p)) for src,_ in deleted],"allocated_bytes_removed":allocated})
                        result["allocated_bytes_removed"]+=allocated
                        report("Removed obsolete compiled outputs from "+rel+" ("+str(allocated)+" allocated bytes)")
                    else:
                        _write_record(destination/"retirement-complete.json",{**intent,"status":"archived","deleted":False})
                        result["archived"].append({"runtime":str(p),"version":None,"archive":str(destination),
                                                  "paths":[str(src.relative_to(p)) for src,_ in moved]})
                        report("Archived unidentified binaries "+rel+" → "+str(destination))
                except (OSError,ValueError,RuntimeError) as e:
                    rollback=[]
                    # Already deleted verified binary output cannot be
                    # restored here. All not-yet-deleted staging moves are
                    # recovered if their original paths remain vacant.
                    for src,dst in reversed(moved):
                        if (src,dst) in attempted_delete:continue
                        try:
                            if not _owner_dir(src.parent) or src.exists() or src.is_symlink() or not dst.exists() or dst.is_symlink():
                                raise ValueError("recovery path conflict")
                            os.rename(dst,src);rollback.append(str(src))
                        except (OSError,ValueError):pass
                    if deleted:
                        result["removed"].append({"runtime":str(p),"version":ident["version"],"receipt":str(destination/"deletion-intent.json"),
                                                  "paths":[str(src.relative_to(p)) for src,_ in deleted],"allocated_bytes_removed":allocated,"partial":True})
                        result["allocated_bytes_removed"]+=allocated
                    result["held"].append({"runtime":str(p),"reason":str(e),"archive":str(destination),
                                           "restored":rollback,"partial_deletion":[str(dst) for src,dst in attempted_delete if (src,dst) not in deleted],
                                           "recovery_required":len(rollback)+len(deleted)!=len(moved)})
                    report("Held "+rel+": "+str(e))
        free_after=shutil.disk_usage(root).free
        result["observed_free_delta"]=free_after-free_before
        result["bytes_freed"]=max(0,result["observed_free_delta"])
    except (OSError,ValueError,RuntimeError) as e:
        result["held"].append({"runtime":str(root),"reason":str(e)})
    result["kept"]=result["retained"]
    return result
