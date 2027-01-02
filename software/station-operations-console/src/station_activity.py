#!/usr/bin/env python3
"""Bounded local operator activity receipts for Station Operations Console.

This is deliberately not a game/chat/console-log mirror. Call it only for
actual operator actions and observed outcomes. No arbitrary text, player
records, chat/announcements, credentials, environment, command arguments,
file paths or error strings are ever serialized. Local profile/correlation
references are domain-separated hashes, not raw identifiers.
"""
from __future__ import annotations
import ctypes
import datetime
import fcntl
import hashlib
import json
import math
import os
import re
import stat
import uuid
from pathlib import Path

_SCHEMA="station-operator-activity.v1"
_SEGMENT_BYTES=256*1024
_MAX_ARCHIVES=4
_MAX_LINE=2048
_MAX_SEQ=2**63-1
_UID=os.getuid()
_LOCK=".activity.lock"
_ACTIVE="events.jsonl"
_ROTATING=".rotation-oldest.jsonl"
_FLAGS=os.O_RDONLY|os.O_NONBLOCK|os.O_CLOEXEC|getattr(os,"O_NOFOLLOW",0)
_DIR_FLAGS=os.O_RDONLY|os.O_DIRECTORY|os.O_CLOEXEC|getattr(os,"O_NOFOLLOW",0)
_HEX32=re.compile(r"^[a-f0-9]{32}$")
_HEX64=re.compile(r"^[a-f0-9]{64}$")
_REF_INPUT=re.compile(r"^[A-Za-z0-9_.:-]{1,128}$")
_CORRELATION=re.compile(r"(?i)^(?:[a-f0-9]{32}|[a-f0-9]{64}|[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12})$")
_OPERATIONS=frozenset({
    "start","stop","restart","save-profile","remove-profile","create-profile",
    "acquire","build","backup","verify-backup","restore","pin-backup","unpin-backup",
    "retention-preview","retention-apply","cleanup","announce","pause-lobby","resume-lobby",
    "operator-kick","operator-announce","operator-pause-lobby","operator-resume-lobby","operator-status",
    "connectivity-check","launch-client","install","update","map-select",
    "export-config","import-config","runtime-select","native-request","save","delete-profile","profile-save",
    "download","install-release","acquisition","backup-verify","backup-pin","backup-retention","retention-plan",
    "operator-request","launch","connect","start-server","stop-server","restart-server"
})
_STATUSES=frozenset({
    "requested","started","succeeded","failed","held","cancelled","applied",
    "dispatched","rejected","error","complete","verified","restored","archived","removed",
    "retained","running","stopped","unavailable","pending","ok","success","done","queued","in_progress","ready"
})
_DETAILS=frozenset({
    "completed","not-available","identity-mismatch","port-in-use","stale","busy",
    "failed-verification","permission-denied","cancelled-by-owner","not-qualified",
    "invalid-input","held-by-native","io-error","unsupported","partial","no-change",
    "already-running","not-running","not-authorized","pending","unknown","timed-out",
    "checksum-mismatch","capacity-limit","source-retained","no-native-response"
})
_ORIGINS=frozenset({"manager","native","backup","acquisition","adapter","retention","installer"})
_METRICS=frozenset({"bytes","bytes_freed","files","elapsed_seconds","pid","udp_port","status_port",
                    "items","removed","retained","archived","count","attempt","exit_code"})
_KEYS=frozenset({"schema","sequence","event_id","created_at_utc","operation","status","origin",
                 "profile_ref","correlation_ref","detail_code","metrics"})

def _need(ok,msg):
    if not ok:raise ValueError(msg)

def _utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat().replace("+00:00","Z")

def _canonical(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode()

def _pairs(pairs):
    out={}
    for k,v in pairs:
        _need(k not in out,"duplicate activity receipt field")
        out[k]=v
    return out

def _digest(domain,value):
    return hashlib.sha256(("station-console-activity:"+domain+":").encode()+value.encode()).hexdigest()

def profile_ref(profile):
    """Hash only an explicit safe local profile key, never a full profile."""
    if profile is None:return None
    if isinstance(profile,dict):
        value=profile.get("key") or profile.get("id") or profile.get("profile_id")
        if value is None:return None
    elif isinstance(profile,str):value=profile
    else:raise ValueError("invalid local profile reference")
    _need(isinstance(value,str) and _REF_INPUT.fullmatch(value) is not None,"invalid local profile reference")
    return _digest("profile",value)

def _correlation_ref(value):
    if value is None:return None
    _need(isinstance(value,str) and _CORRELATION.fullmatch(value) is not None,"invalid operation correlation ID")
    return _digest("operation",value.lower())

def _metric_values(metrics):
    if metrics is None:return {}
    _need(isinstance(metrics,dict) and set(metrics)<=_METRICS,"unsupported activity metrics")
    result={}
    for k,v in metrics.items():
        _need(type(v) in (int,float),"activity metrics must be actual numbers")
        _need(-_MAX_SEQ<=v<=_MAX_SEQ and math.isfinite(v),"activity metric outside range")
        if k=="elapsed_seconds":
            _need(v>=0,"invalid elapsed duration")
            result[k]=round(v,6)
        else:
            _need(type(v) is int,"activity count must be an integer")
            if k=="exit_code":_need(-255<=v<=255,"invalid exit code")
            elif k in ("udp_port","status_port"):_need(1<=v<=65535,"invalid port")
            elif k=="pid":_need(v>0,"invalid process identity")
            else:_need(v>=0,"negative activity metric")
            result[k]=v
    return result

def _validate(row):
    _need(isinstance(row,dict) and set(row)==_KEYS and row["schema"]==_SCHEMA,"invalid activity receipt schema")
    _need(type(row["sequence"]) is int and 1<=row["sequence"]<=_MAX_SEQ and
          isinstance(row["event_id"],str) and _HEX32.fullmatch(row["event_id"]),"invalid activity receipt identity")
    stamp=row["created_at_utc"]
    _need(isinstance(stamp,str) and len(stamp)<=64 and stamp.endswith(("Z","+00:00")),"invalid activity timestamp")
    d=datetime.datetime.fromisoformat(stamp.replace("Z","+00:00"))
    _need(d.utcoffset()==datetime.timedelta(0),"invalid activity timestamp")
    _need(isinstance(row["operation"],str) and row["operation"] in _OPERATIONS,"unsupported activity operation")
    _need(isinstance(row["status"],str) and row["status"] in _STATUSES,"unsupported activity status")
    _need(isinstance(row["origin"],str) and row["origin"] in _ORIGINS,"unsupported activity origin")
    _need(row["detail_code"] is None or isinstance(row["detail_code"],str) and row["detail_code"] in _DETAILS,
          "unsupported activity detail code")
    for k in ("profile_ref","correlation_ref"):
        v=row[k]
        _need(v is None or isinstance(v,str) and _HEX64.fullmatch(v),"invalid activity reference")
    _need(_metric_values(row["metrics"])==row["metrics"],"invalid activity metrics")
    return row

def _path(value):
    _need(isinstance(value,(str,Path)) and bool(str(value)),"activity directory required")
    p=Path(value).expanduser().absolute()
    _need(".." not in p.parts and "\0" not in str(p),"invalid activity directory")
    return p

def _dir(path):
    st=path.lstat()
    _need(stat.S_ISDIR(st.st_mode) and path.resolve(strict=True)==path and st.st_uid==_UID and not st.st_mode&0o022,
          "activity directory is not owner-controlled")
    return path

def _create_root(path):
    missing=[];base=path
    while not os.path.lexists(base):
        missing.append(base);base=base.parent
    _dir(base)
    for p in reversed(missing):
        try:p.mkdir(mode=0o700)
        except FileExistsError:pass
        _dir(p)
    return _dir(path)

def _private(st):
    return stat.S_ISREG(st.st_mode) and st.st_uid==_UID and st.st_nlink==1 and not st.st_mode&0o077

def _identity(st):
    return st.st_dev,st.st_ino,st.st_mode,st.st_uid,st.st_nlink,st.st_size,st.st_mtime_ns,st.st_ctime_ns

def _segment(index):
    return _ACTIVE if index==0 else "events."+str(index)+".jsonl"

def _stat(fd,name):
    try:return os.stat(name,dir_fd=fd,follow_symlinks=False)
    except FileNotFoundError:return None

def _lock(fd,create):
    flags=os.O_RDWR if create else os.O_RDONLY
    if create:flags|=os.O_CREAT
    try:lock=os.open(_LOCK,flags|os.O_NONBLOCK|os.O_CLOEXEC|getattr(os,"O_NOFOLLOW",0),0o600,dir_fd=fd)
    except FileNotFoundError:return None
    try:
        _need(_private(os.fstat(lock)),"invalid private activity lock")
        fcntl.flock(lock,fcntl.LOCK_EX if create else fcntl.LOCK_SH)
        return lock
    except Exception:
        os.close(lock);raise

def _read_segment(fd,name):
    seen=_stat(fd,name)
    if seen is None:return [],None
    _need(_private(seen) and 0<=seen.st_size<=_SEGMENT_BYTES,"unsafe or oversized activity segment")
    file=os.open(name,_FLAGS,dir_fd=fd)
    try:
        st=os.fstat(file)
        _need(_identity(st)==_identity(seen),"activity segment changed before read")
        with os.fdopen(file,"rb",closefd=False) as f:raw=f.read(_SEGMENT_BYTES+1)
        after=os.fstat(file);actual=_stat(fd,name)
        _need(actual is not None and _identity(after)==_identity(st)==_identity(actual) and len(raw)==st.st_size,
              "activity segment changed while reading")
        _need(not raw or raw.endswith(b"\n"),"incomplete activity receipt; retain segment")
        rows=[]
        for line in raw.splitlines():
            _need(0<len(line)<=_MAX_LINE,"invalid activity receipt length")
            row=_validate(json.loads(line,object_pairs_hook=_pairs))
            _need(_canonical(row)==line,"noncanonical activity receipt")
            rows.append(row)
        return rows,_identity(st)
    finally:os.close(file)

def _read_all(fd):
    _need(_stat(fd,_ROTATING) is None,"activity rotation held; preserve staged oldest segment")
    rows=[];identities={}
    # Oldest retained segment first, active last. Sequence is independent
    # from wall-clock corrections and file modification times.
    for i in range(_MAX_ARCHIVES,-1,-1):
        part,identity=_read_segment(fd,_segment(i))
        if identity is not None:identities[i]=identity
        rows.extend(part)
    _need(all(rows[i]["sequence"]==rows[i-1]["sequence"]+1 for i in range(1,len(rows))),
          "activity sequence gap or replay")
    _need(len({r["event_id"] for r in rows})==len(rows),"duplicate activity receipt ID")
    return rows,identities

def _rename_new(fd,src,dst):
    libc=ctypes.CDLL(None,use_errno=True)
    method=getattr(libc,"renameat2",None)
    _need(method is not None,"atomic activity rotation unavailable")
    method.argtypes=(ctypes.c_int,ctypes.c_char_p,ctypes.c_int,ctypes.c_char_p,ctypes.c_uint)
    method.restype=ctypes.c_int
    if method(fd,os.fsencode(src),fd,os.fsencode(dst),1)!=0:
        n=ctypes.get_errno()
        raise OSError(n,"activity rotation failed")

def _rotate(fd,identities):
    # Only the oldest recognized and verified log segment is removed.
    # Stage it until rotation succeeds, so a syscall failure does not
    # discard an earlier segment. Keep any interrupted stage for review.
    _need(_stat(fd,_ROTATING) is None,"activity rotation held")
    oldest=identities.get(_MAX_ARCHIVES)
    if oldest is not None:
        name=_segment(_MAX_ARCHIVES);st=_stat(fd,name)
        _need(st is not None and _identity(st)==oldest,"oldest activity segment changed")
        _rename_new(fd,name,_ROTATING)
    for i in range(_MAX_ARCHIVES-1,-1,-1):
        prior=identities.get(i)
        if prior is None:continue
        src=_segment(i);dst=_segment(i+1);st=_stat(fd,src)
        _need(st is not None and _identity(st)==prior and _stat(fd,dst) is None,
              "activity rotation path changed")
        _rename_new(fd,src,dst)
    os.fsync(fd)
    if oldest is not None:
        staged=_stat(fd,_ROTATING)
        _need(staged is not None and _private(staged) and (staged.st_dev,staged.st_ino,staged.st_size,staged.st_mtime_ns)==
              (oldest[0],oldest[1],oldest[5],oldest[6]),"staged oldest activity segment changed")
        os.unlink(_ROTATING,dir_fd=fd);os.fsync(fd)

def record(root,operation,status,profile=None,*,detail_code=None,correlation=None,metrics=None,origin="manager"):
    """Append one actual operator receipt; reject freeform/unsupported data."""
    _need(_UID!=0,"run activity logging as desktop owner, not root")
    row={"schema":_SCHEMA,"sequence":1,"event_id":uuid.uuid4().hex,"created_at_utc":_utc(),
         "operation":operation,"status":status,"origin":origin,"profile_ref":profile_ref(profile),
         "correlation_ref":_correlation_ref(correlation),"detail_code":detail_code,"metrics":_metric_values(metrics)}
    _validate(row)
    # Invalid inputs are rejected before a directory or lock is created.
    path=_create_root(_path(root));fd=os.open(path,_DIR_FLAGS)
    lock=None
    try:
        lock=_lock(fd,True)
        _need(lock is not None,"activity lock unavailable")
        rows,identities=_read_all(fd)
        row["sequence"]=rows[-1]["sequence"]+1 if rows else 1
        row["created_at_utc"]=_utc()
        _validate(row)
        raw=_canonical(row)+b"\n"
        _need(len(raw)<=_MAX_LINE and len(raw)<=_SEGMENT_BYTES,"activity receipt too large")
        current=identities.get(0)
        if current is not None and current[5]+len(raw)>_SEGMENT_BYTES:
            _rotate(fd,identities);current=None
        flags=os.O_WRONLY|os.O_APPEND|os.O_NONBLOCK|os.O_CLOEXEC|getattr(os,"O_NOFOLLOW",0)
        if current is None:flags|=os.O_CREAT|os.O_EXCL
        target=os.open(_ACTIVE,flags,0o600,dir_fd=fd)
        try:
            st=os.fstat(target)
            _need(_private(st) and (current is None and st.st_size==0 or current is not None and _identity(st)==current),
                  "activity append target changed")
            _need(st.st_size+len(raw)<=_SEGMENT_BYTES,"activity segment limit exceeded")
            written=0
            while written<len(raw):
                n=os.write(target,raw[written:]);_need(n>0,"activity append incomplete");written+=n
            os.fsync(target)
            after=os.fstat(target);actual=_stat(fd,_ACTIVE)
            _need(actual is not None and _identity(after)==_identity(actual) and
                  after.st_size==st.st_size+len(raw),"activity append readback differs")
        finally:os.close(target)
        os.fsync(fd)
        return row
    finally:
        if lock is not None:os.close(lock)
        os.close(fd)

def _observe(root):
    path=_path(root)
    if not os.path.lexists(path):return [],0,0
    path=_dir(path);fd=os.open(path,_DIR_FLAGS);lock=None
    try:
        lock=_lock(fd,False)
        if lock is None:
            # No writer lock has ever existed: do not create one for a read.
            _need(not any(_stat(fd,_segment(i)) is not None for i in range(_MAX_ARCHIVES+1)),
                  "unbound activity segments; retain without reading")
            return [],0,0
        rows,identities=_read_all(fd)
        return rows,sum(x[5] for x in identities.values()),len(identities)
    finally:
        if lock is not None:os.close(lock)
        os.close(fd)

def list_events(root,limit=100,profile=None):
    """Newest-first retained receipts, read-only; missing directory -> []."""
    _need(type(limit) is int and 1<=limit<=10000,"invalid activity history limit")
    ref=profile_ref(profile)
    rows,_,_=_observe(root)
    if profile is not None:
        _need(ref is not None,"explicit local profile reference required")
        rows=[r for r in rows if r["profile_ref"]==ref]
    return list(reversed(rows))[:limit]

def activity_summary(root,profile=None):
    """Actual retained history/rotation capacity, not all-time event counts."""
    ref=profile_ref(profile)
    rows,stored,segments=_observe(root)
    if profile is not None:
        _need(ref is not None,"explicit local profile reference required")
        rows=[r for r in rows if r["profile_ref"]==ref]
    operations={};statuses={}
    for r in rows:
        operations[r["operation"]]=operations.get(r["operation"],0)+1
        statuses[r["status"]]=statuses.get(r["status"],0)+1
    return {"retained_events":len(rows),"first_sequence":rows[0]["sequence"] if rows else None,
            "last_sequence":rows[-1]["sequence"] if rows else None,
            "first_at_utc":rows[0]["created_at_utc"] if rows else None,"last_at_utc":rows[-1]["created_at_utc"] if rows else None,
            "by_operation":operations,"by_status":statuses,"stored_bytes":stored,"segments":segments,
            "capacity_bytes":(_MAX_ARCHIVES+1)*_SEGMENT_BYTES,"profile_ref":ref}
