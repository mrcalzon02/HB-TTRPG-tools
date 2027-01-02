"""Bounded, thread-safe in-memory station statistics history.

The manager supplies actual sampled values from its existing host/process/native
readers. This module samples no host state itself, contacts no network, and
never turns an unavailable measurement into zero. UTC is receipt time; the
monotonic clock controls cadence/retention even across UTC clock changes.
"""
from __future__ import annotations

import atexit
from collections import Counter, deque
from datetime import datetime, timezone
import json
import math
import os
from pathlib import Path
import stat
import tempfile
import threading
import time
from urllib.parse import quote, unquote

MIN_INTERVAL_SECONDS = 2.0
RETENTION_SECONDS = 24 * 60 * 60
MAX_SAMPLES = 43201
MAX_VALUES = 1_000_000
MAX_SERIES = 2048
MAX_PROFILE_SCAN = 1024
MAX_PROFILES = 128
MAX_HISTORY_VALUES = 200_000
DEFAULT_HISTORY_POINTS = 720
MAX_HISTORY_POINTS = 4000
MAX_PERSIST_BYTES = 64 * 1024**2
MAX_QUARANTINES = 2
DEFAULT_SAVE_INTERVAL_SECONDS = 30.0
_PERSIST_SCHEMA = "station-metrics-persistence.v1"

# Existing native sampling units: process CPU may exceed 100% on multicore.
_HOST_METRICS = {
    "cpu": ("%", 100),
    "ram_total": ("MiB", 10**12),
    "ram_used": ("MiB", 10**12),
    "swap_total": ("MiB", 10**12),
    "swap_used": ("MiB", 10**12),
    "disk_total": ("GiB", 10**12),
    "disk_used": ("GiB", 10**12),
    "disk_free": ("GiB", 10**12),
    "rx": ("KiB/s", 10**12),
    "tx": ("KiB/s", 10**12),
}
_PROFILE_METRICS = {
    "pid": ("PID", 2**31 - 1),
    "cpu": ("%", 10**6),
    "ram": ("MiB", 10**12),
    "players": ("sessions", 10**7),
    "maps": ("maps", 10**7),
    "tick_rate": ("ticks/s", 10**6),
    "uptime": ("seconds", 10**12),
    "unplaced_players": ("sessions", 10**7),
}


def _number(value, maximum=10**12):
    # bool is intentionally not a measurement even though bool subclasses int.
    if type(value) not in (int, float) or not 0 <= value <= maximum or not math.isfinite(value):
        return None
    return value


def _integer(value, maximum, *, positive=False):
    if type(value) is not int or not (1 if positive else 0) <= value <= maximum:
        return None
    return value


def _mapping(value):
    return value if isinstance(value, dict) else {}


def _first(source, *keys):
    # An explicitly unavailable measurement must not be replaced by a stale
    # alias. Aliases are for differing producers, not speculative fallback.
    for key in keys:
        if key in source:
            return source[key]
    return None


def _profile_id(value):
    if (not isinstance(value, str) or not value or len(value) > 128 or
            any(ord(c) < 32 or 127 <= ord(c) < 160 or 0xD800 <= ord(c) <= 0xDFFF for c in value)):
        return None
    return value


def profile_key(profile_id, metric):
    """Canonical per-profile series key; profile ID, not display name."""
    if _profile_id(profile_id) is None or metric not in _PROFILE_METRICS:
        raise ValueError("Unknown or invalid profile metric.")
    return "profile." + quote(profile_id, safe="-_~") + "." + metric


def _unit(key):
    if key.startswith("host."):
        return _HOST_METRICS.get(key[5:], ("", 0))[0]
    if key.startswith("profile."):
        return _PROFILE_METRICS.get(key.rsplit(".", 1)[-1], ("", 0))[0]
    return ""


def _utcstamp(value):
    if isinstance(value, datetime):
        if value.tzinfo is None or value.utcoffset() is None:
            return None
        return value.astimezone(timezone.utc)
    if not isinstance(value, str) or len(value) > 64:
        return None
    try:
        value = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if value.tzinfo is None or value.utcoffset() is None:
            return None
        return value.astimezone(timezone.utc)
    except (TypeError, ValueError, OverflowError):
        return None


def _profile_rows(snapshot):
    rows = snapshot.get("profiles")
    if rows is None:
        rows = snapshot.get("servers")
    if isinstance(rows, dict):
        return ((key, value) for key, value in rows.items())
    if isinstance(rows, list):
        return ((None, value) for value in rows)
    return ()


def _process_uptime(process, row, timestamp):
    value = _number(_first(process, "uptime_seconds", "uptime"))
    if value is not None:
        return value
    value = _number(row.get("process_uptime_seconds"))
    if value is not None:
        return value
    # Only explicit process-birth observations qualify. Do not infer from a
    # player join, profile creation, GUI launch button, or server name.
    epoch = _first(process, "start_epoch", "process_start_epoch")
    if epoch is None:
        epoch = row.get("process_start_epoch")
    if _number(epoch) is not None:
        delta = timestamp.timestamp() - epoch
        return _number(delta)
    start = _first(process, "started_at_utc", "process_started_at_utc")
    if start is None:
        start = row.get("process_started_at_utc")
    parsed = _utcstamp(start)
    if parsed is not None:
        return _number((timestamp - parsed).total_seconds())
    return None


def _native_values(native, pid):
    values = {"players": None, "maps": None, "tick_rate": None, "unplaced_players": None}
    if pid is None or native.get("available") is not True:
        return values
    if "pid" in native and _integer(native["pid"], 2**31 - 1, positive=True) != pid:
        return values
    # The native publisher's connected_sessions is a real numeric report.
    # Do not count local clients, NPCs, or a truncated/unavailable player list.
    values["players"] = _integer(_first(native, "connected_sessions", "player_count", "players_count"), 10**7)
    values["unplaced_players"] = _integer(native.get("unplaced_players"), 10**7)
    if values["players"] is not None and values["unplaced_players"] is not None and values["unplaced_players"] > values["players"]:
        values["unplaced_players"] = None
    values["maps"] = _integer(_first(native, "map_count", "maps_count"), 10**7)
    if not any(k in native for k in ("map_count", "maps_count")):
        # The exact native map catalogue is complete only when the publisher
        # explicitly says it was not capped. This is a truthful count of
        # actual reported map rows, never a guess from geometry.
        maps = native.get("maps")
        if native.get("maps_truncated") is False and isinstance(maps, list):
            ids = [m.get("id") for m in maps if isinstance(m, dict)]
            if len(ids)==len(maps) and all(type(x) in (str,int) and str(x) for x in ids) and len(set(str(x) for x in ids))==len(ids):
                values["maps"] = _integer(len(maps), 10**7)
    values["tick_rate"] = _number(_first(native, "tick_rate", "ticks_per_second", "server_tick_rate"), 10**6)
    return values


def _normalize(snapshot, timestamp):
    if "host" in snapshot or "host_stats" in snapshot:
        host = _mapping(_first(snapshot,"host","host_stats"))
    else:
        host = snapshot
    values = {"host." + key: _number(host.get(key), bound)
              for key, (_, bound) in _HOST_METRICS.items()}
    counted = 0
    truncated = False
    seen = set()
    for scanned, (provided_id, row) in enumerate(_profile_rows(snapshot)):
        if scanned >= MAX_PROFILE_SCAN:
            truncated = True
            break
        if not isinstance(row, dict):
            continue
        profile = _mapping(row.get("profile"))
        supplied_id = _first(row, "id", "profile_id")
        if supplied_id is None:
            supplied_id = profile.get("id") if profile else provided_id
        identifier = _profile_id(supplied_id)
        if identifier is None:
            continue
        if provided_id is not None and provided_id!=identifier:
            truncated=True
            continue
        if identifier in seen:
            # Ambiguous duplicate identity: do not keep the first process as
            # if it were uniquely observed for this profile.
            truncated = True
            for metric in _PROFILE_METRICS:
                values[profile_key(identifier, metric)] = None
            continue
        if counted >= MAX_PROFILES:
            truncated = True
            break
        seen.add(identifier)
        counted += 1
        process = _mapping(_first(row,"process","process_stats")) if ("process" in row or "process_stats" in row) else row
        pid = _integer(_first(row, "pid", "server_pid"), 2**31 - 1, positive=True)
        if not any(k in row for k in ("pid", "server_pid")):
            pid = _integer(process.get("pid"), 2**31 - 1, positive=True)
        actual_process = pid is not None and (
            "pid" not in process or _integer(process["pid"], 2**31 - 1, positive=True) == pid)
        # An explicit false process availability also overrides old fields.
        actual_process = actual_process and process.get("available") is not False
        profile_values = {
            "pid": pid,
            "cpu": _number(process.get("cpu"), 10**6) if actual_process else None,
            "ram": _number(process.get("ram"), 10**12) if actual_process else None,
            "uptime": _process_uptime(process, row, timestamp) if actual_process else None,
        }
        native = _mapping(_first(row,"native","live","telemetry"))
        profile_values.update(_native_values(native, pid))
        for metric, value in profile_values.items():
            values[profile_key(identifier, metric)] = value
    return values, truncated


def _point(timestamp, value):
    return {"timestamp_utc": timestamp, "value": value}


def _downsample(rows, limit):
    if len(rows) <= limit:
        return rows
    if limit <= 1:
        return rows[-1:]
    chosen = {0, len(rows)-1}
    if limit <= 5:
        # Keep an explicit gap rather than implying continuity through missing
        # measurements. Remaining slots preserve evenly sampled actual values.
        gap = next((i for i, row in enumerate(rows[1:-1], 1) if row[1] is None), None)
        if gap is not None and len(chosen) < limit:
            chosen.add(gap)
        for i in range(1, limit-1):
            if len(chosen) >= limit:
                break
            chosen.add(i*(len(rows)-1)//(limit-1))
    else:
        # Select min/max actual observations, an explicit null if present, and
        # the last observation per bucket. No averaging or invented readings.
        buckets = max(1, (limit-2)//4)
        interior = len(rows)-2
        for bucket in range(buckets):
            start = 1 + bucket*interior//buckets
            end = 1 + (bucket+1)*interior//buckets
            if start >= end:
                continue
            numeric = [i for i in range(start,end) if rows[i][1] is not None]
            if numeric:
                chosen.add(min(numeric, key=lambda i: rows[i][1]))
                chosen.add(max(numeric, key=lambda i: rows[i][1]))
            gap = next((i for i in range(start,end) if rows[i][1] is None), None)
            if gap is not None:
                chosen.add(gap)
            chosen.add(end-1)
    return [rows[i] for i in sorted(chosen)]



class PersistenceError(RuntimeError):
    """Optional disk history unavailable; in-memory metrics still operate."""


class MalformedHistory(PersistenceError):
    """A private history file failed bounded schema validation."""


def _private_directory(path):
    if path.resolve(strict=False)!=path:
        raise PersistenceError("Metrics history directory is redirected.")
    path.mkdir(parents=True, mode=0o700, exist_ok=True)
    if path.resolve(strict=True) != path:
        raise PersistenceError("Metrics history directory is redirected.")
    st = path.lstat()
    if not stat.S_ISDIR(st.st_mode) or st.st_uid != os.getuid() or st.st_mode & 0o022:
        raise PersistenceError("Metrics history directory is not owner-controlled.")


def _private_file_status(path):
    st = path.lstat()
    if (not stat.S_ISREG(st.st_mode) or st.st_uid != os.getuid() or
            st.st_nlink != 1 or st.st_mode & 0o077):
        raise PersistenceError("Metrics history file is not a private owner-controlled regular file.")
    return st


def _same_inode(a,b):
    return (a.st_dev,a.st_ino)==(b.st_dev,b.st_ino)


def _history_path(value):
    if os.name!="posix" or not hasattr(os,"getuid") or not hasattr(os,"O_NOFOLLOW"):
        raise PersistenceError("Private disk history ownership is not verified on this platform; memory history remains available.")
    path=Path(value).expanduser().absolute()
    if path.name in ("",".",".."):
        raise PersistenceError("Choose a file for optional metrics history.")
    _private_directory(path.parent)
    if os.path.lexists(path):
        _private_file_status(path)
    return path


def _acquire_history_lock(path):
    import fcntl
    lock=path.with_name("."+path.name+".lock")
    fd=os.open(lock,os.O_RDWR|os.O_CREAT|os.O_NOFOLLOW,0o600)
    try:
        opened=os.fstat(fd)
        actual=_private_file_status(lock)
        if not _same_inode(opened,actual):
            raise PersistenceError("Metrics persistence lock identity changed.")
        try:
            fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise PersistenceError("Another manager owns this metrics history; memory history remains available.") from exc
        return fd
    except BaseException:
        os.close(fd)
        raise


def _sync_directory(path):
    fd=os.open(path,os.O_RDONLY|getattr(os,"O_DIRECTORY",0)|os.O_NOFOLLOW)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _json_pairs(items):
    result={}
    for key,value in items:
        if key in result:
            raise MalformedHistory("Duplicate metrics history property.")
        result[key]=value
    return result


def _reject_constant(_):
    raise MalformedHistory("Non-finite metrics history value.")


def _read_history_file(path):
    original=_private_file_status(path)
    if not 0<original.st_size<=MAX_PERSIST_BYTES:
        raise MalformedHistory("Metrics history file size exceeds limits.")
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
    try:
        opened=os.fstat(fd)
        if not _same_inode(original,opened) or opened.st_nlink!=1 or opened.st_uid!=os.getuid() or opened.st_mode&0o077:
            raise PersistenceError("Metrics history file identity changed.")
        with os.fdopen(fd,"rb",closefd=False) as stream:
            raw=stream.read(MAX_PERSIST_BYTES+1)
        after=os.fstat(fd)
        current=_private_file_status(path)
        if (len(raw)!=opened.st_size or len(raw)>MAX_PERSIST_BYTES or not _same_inode(opened,current) or
                (opened.st_size,opened.st_mtime_ns,opened.st_ctime_ns)!=(after.st_size,after.st_mtime_ns,after.st_ctime_ns)):
            raise PersistenceError("Metrics history changed while reading.")
        try:
            return json.loads(raw,object_pairs_hook=_json_pairs,parse_constant=_reject_constant),original
        except (ValueError,UnicodeError,RecursionError,OverflowError) as exc:
            if isinstance(exc,MalformedHistory):
                raise
            raise MalformedHistory("Malformed metrics history JSON.") from exc
    finally:
        os.close(fd)


def _known_metric(key):
    if not isinstance(key,str) or not key or len(key)>2048:
        return False
    if key.startswith("host."):
        return key[5:] in _HOST_METRICS
    if not key.startswith("profile.") or "." not in key[8:]:
        return False
    encoded,metric=key[8:].rsplit(".",1)
    try:
        identifier=unquote(encoded,errors="strict")
        return _profile_id(identifier) is not None and metric in _PROFILE_METRICS and profile_key(identifier,metric)==key
    except (ValueError,UnicodeError):
        return False


def _valid_measurement(key,value):
    if value is None:
        return True
    if key.startswith("host."):
        return _number(value,_HOST_METRICS[key[5:]][1]) is not None
    metric=key.rsplit(".",1)[-1]
    limit=_PROFILE_METRICS[metric][1]
    if metric=="pid":
        return _integer(value,limit,positive=True) is not None
    if metric in ("players","maps","unplaced_players"):
        return _integer(value,limit) is not None
    return _number(value,limit) is not None


def _persist_timestamp(value):
    if not isinstance(value,str) or not value.endswith(("Z","+00:00")):
        return None
    return _utcstamp(value)


def _decode_history(document,now_mono,now_utc,retention):
    if (not isinstance(document,dict) or set(document)!={"schema","saved_at_utc","keys","samples"} or
            document.get("schema")!=_PERSIST_SCHEMA or _persist_timestamp(document.get("saved_at_utc")) is None):
        raise MalformedHistory("Unknown or invalid metrics history schema.")
    keys=document["keys"]
    rows=document["samples"]
    if (not isinstance(keys,list) or len(keys)>MAX_SERIES or
            not all(_known_metric(k) for k in keys) or len(set(keys))!=len(keys) or
            not isinstance(rows,list) or len(rows)>MAX_SAMPLES):
        raise MalformedHistory("Metrics history catalogue exceeds bounds.")
    # A backwards UTC jump may leave actual previous readings future-dated;
    # discard those individual readings, rather than forge a current time.
    samples=[];filtered=0;total=0
    for row in rows:
        if not isinstance(row,list) or len(row)!=3 or type(row[2]) is not bool:
            raise MalformedHistory("Invalid metrics history sample.")
        timestamp=_persist_timestamp(row[0])
        if timestamp is None:
            raise MalformedHistory("Metrics history contains an invalid sample timestamp.")
        entries=row[1]
        if not isinstance(entries,list) or not 1<=len(entries)<=len(keys):
            raise MalformedHistory("Metrics history sample exceeds catalogue.")
        values={}
        total+=len(entries)
        if total>MAX_VALUES:
            raise MalformedHistory("Metrics history value count exceeds bounds.")
        for item in entries:
            if (not isinstance(item,list) or len(item)!=2 or type(item[0]) is not int or
                    not 0<=item[0]<len(keys)):
                raise MalformedHistory("Invalid metrics history value index.")
            key=keys[item[0]]
            if key in values or not _valid_measurement(key,item[1]):
                raise MalformedHistory("Invalid or duplicate persisted measurement.")
            values[key]=item[1]
        age=(now_utc-timestamp).total_seconds()
        if not math.isfinite(age) or age<0 or age>retention:
            filtered+=1;continue
        samples.append((now_mono-age,row[0],values,row[2]))
    return sorted(samples,key=lambda row:row[0]),filtered


def _encode_history(samples,saved_at):
    keys=sorted({key for _,_,values,_ in samples for key in values})
    indices={key:i for i,key in enumerate(keys)}
    return {"schema":_PERSIST_SCHEMA,"saved_at_utc":saved_at,"keys":keys,
            "samples":[[timestamp,[[indices[key],value] for key,value in values.items()],truncated]
                       for _,timestamp,values,truncated in samples]}


def _atomic_save_history(path,document):
    _private_directory(path.parent)
    expected=_private_file_status(path) if os.path.lexists(path) else None
    fd,name=tempfile.mkstemp(prefix="."+path.name+".tmp-",dir=path.parent)
    temporary=Path(name)
    try:
        with os.fdopen(fd,"wb") as out:
            total=0
            encoder=json.JSONEncoder(ensure_ascii=False,allow_nan=False,separators=(",",":"))
            for chunk in encoder.iterencode(document):
                data=chunk.encode("utf-8")
                total+=len(data)
                if total>MAX_PERSIST_BYTES:
                    raise PersistenceError("Metrics history serialization exceeds file limit.")
                out.write(data)
            out.write(b"\n")
            if total+1>MAX_PERSIST_BYTES:
                raise PersistenceError("Metrics history serialization exceeds file limit.")
            out.flush();os.fsync(out.fileno())
        if expected is None:
            if os.path.lexists(path):
                raise PersistenceError("Metrics history destination appeared during save.")
        elif not _same_inode(expected,_private_file_status(path)):
            raise PersistenceError("Metrics history destination changed during save.")
        os.replace(temporary,path)
        _sync_directory(path.parent)
    finally:
        if temporary.exists():
            temporary.unlink()


def _quarantine_history(path,expected):
    original=_private_file_status(path)
    if not _same_inode(expected,original) or (expected.st_size,expected.st_mtime_ns,expected.st_ctime_ns)!=(original.st_size,original.st_mtime_ns,original.st_ctime_ns):
        raise PersistenceError("Malformed metrics history changed before recovery.")
    count=0
    for entry in path.parent.iterdir():
        if not entry.name.startswith(path.name+".corrupt-"):
            continue
        count+=1
        if count>=MAX_QUARANTINES:
            raise PersistenceError("Malformed history retained; recovery quarantine limit reached.")
    fd,name=tempfile.mkstemp(prefix=path.name+".corrupt-",dir=path.parent)
    os.close(fd)
    quarantine=Path(name)
    moved=False
    try:
        if not _same_inode(original,_private_file_status(path)):
            raise PersistenceError("Malformed metrics history changed before recovery.")
        # Only replace our own exclusive empty placeholder. Preserve all
        # malformed user bytes, never unlink the original as a recovery shortcut.
        os.replace(path,quarantine);moved=True
        _sync_directory(path.parent)
    finally:
        if not moved and quarantine.exists():
            quarantine.unlink()


class MetricsHistory:
    """Bounded local history. Fake clocks can be supplied to offline fixtures."""
    def __init__(self, *, retention_seconds=RETENTION_SECONDS, max_samples=MAX_SAMPLES,
                 max_values=MAX_VALUES, max_series=MAX_SERIES, monotonic=None, utc_now=None):
        if (type(retention_seconds) not in (int,float) or not math.isfinite(retention_seconds) or
                not MIN_INTERVAL_SECONDS <= retention_seconds <= RETENTION_SECONDS or
                type(max_samples) is not int or not 1 <= max_samples <= MAX_SAMPLES or
                type(max_values) is not int or not 1 <= max_values <= MAX_VALUES or
                type(max_series) is not int or not 1 <= max_series <= MAX_SERIES):
            raise ValueError("Invalid metrics history bounds.")
        self.retention_seconds = float(retention_seconds)
        self.max_samples = max_samples
        self.max_values = max_values
        self.max_series = max_series
        self._clock = monotonic or time.monotonic
        self._utc = utc_now or (lambda: datetime.now(timezone.utc))
        self._lock = threading.RLock()
        self._samples = deque()
        self._value_count = 0
        self._keys = Counter()
        self._last = None
        self._dropped = 0
        self._revision = 0
        self._persist_lock = threading.RLock()
        self._persist_path = None
        self._persist_fd = None
        self._persist_interval = DEFAULT_SAVE_INTERVAL_SECONDS
        self._saved_revision = -1
        self._saved_mono = None
        self._attempted_mono = None
        self._saved_utc = None
        self._loaded_samples = 0
        self._filtered_samples = 0
        self._recovered = False
        self._persist_error = None

    def _drop(self):
        _, _, values, _ = self._samples.popleft()
        self._value_count -= len(values)
        self._revision += 1
        for key in values:
            self._keys[key] -= 1
            if self._keys[key] == 0:
                del self._keys[key]

    def _prune(self, now):
        while self._samples and now-self._samples[0][0] > self.retention_seconds:
            self._drop()
        # Max values and keys remain bounded even with many profiles or IDs
        # changing over time. Dropped history is visible in metadata.
        while self._samples and (
                len(self._samples) > self.max_samples or
                self._value_count > self.max_values or len(self._keys) > self.max_series):
            self._drop()
            self._dropped += 1


    def _persistence_status_locked(self):
        return {
            "enabled":self._persist_path is not None,
            "save_interval_seconds":self._persist_interval,
            "last_saved_utc":self._saved_utc,
            "last_error":self._persist_error,
            "loaded_samples":self._loaded_samples,
            "filtered_samples":self._filtered_samples,
            "recovered_malformed":self._recovered,
        }

    def persistence_status(self):
        with self._lock:
            return self._persistence_status_locked()

    def _merge_loaded(self,samples,now):
        # Do not duplicate exact samples if a previously configured history is
        # disabled/re-enabled in the same manager. Distinct actual readings
        # sharing a UTC time across a clock correction remain distinct.
        current={}
        for _,stamp,values,truncated in self._samples:
            current.setdefault(stamp,[]).append((values,truncated))
        added=[]
        for row in samples:
            _,stamp,values,truncated=row
            if any(old==values and flag==truncated for old,flag in current.get(stamp,())):
                continue
            added.append(row)
        merged=sorted([*self._samples,*added],key=lambda row:row[0])
        self._samples=deque(merged)
        self._keys=Counter(key for _,_,values,_ in merged for key in values)
        self._value_count=sum(len(values) for _,_,values,_ in merged)
        if merged:
            latest=merged[-1][0]
            self._last=latest if self._last is None else max(self._last,latest)
        self._revision+=1
        self._prune(now)
        added_ids={id(row) for row in added}
        return sum(id(row) in added_ids for row in self._samples)

    def configure_persistence(self,path,save_interval_seconds=DEFAULT_SAVE_INTERVAL_SECONDS):
        """Opt in to a private retained local file; return explicit status."""
        if (type(save_interval_seconds) not in (int,float) or not math.isfinite(save_interval_seconds) or
                not MIN_INTERVAL_SECONDS<=save_interval_seconds<=600):
            raise ValueError("Invalid metrics persistence interval.")
        with self._persist_lock:
            fd=None
            try:
                target=_history_path(path)
                with self._lock:
                    if self._persist_path==target:
                        self._persist_interval=float(save_interval_seconds)
                        return self._persistence_status_locked()
                    if self._persist_path is not None:
                        raise PersistenceError("A metrics history is already configured; disable it before changing paths.")
                fd=_acquire_history_lock(target)
                now=self._clock()
                stamp=_utcstamp(self._utc())
                if type(now) not in (int,float) or not math.isfinite(now) or stamp is None:
                    raise PersistenceError("Local metrics clock unavailable.")
                loaded=[];filtered=0;recovered=False
                if os.path.lexists(target):
                    original=_private_file_status(target)
                    try:
                        document,_=_read_history_file(target)
                        loaded,filtered=_decode_history(document,now,stamp,self.retention_seconds)
                    except MalformedHistory:
                        # Only structurally malformed *private* history is
                        # quarantined. Permission/link/identity failures are
                        # not interpreted as permission to move someone's file.
                        _quarantine_history(target,original)
                        recovered=True
                with self._lock:
                    count=self._merge_loaded(loaded,now)
                    self._persist_path=target
                    self._persist_fd=fd
                    fd=None
                    self._persist_interval=float(save_interval_seconds)
                    self._saved_revision=-1
                    self._saved_mono=None
                    self._attempted_mono=None
                    self._saved_utc=None
                    self._loaded_samples=count
                    self._filtered_samples=filtered
                    self._recovered=recovered
                    self._persist_error=None
                    return self._persistence_status_locked()
            except (PersistenceError,OSError,TypeError) as exc:
                with self._lock:
                    self._persist_error=(str(exc) if isinstance(exc,PersistenceError)
                        else getattr(exc,"strerror",None) or "Metrics persistence path or IO unavailable.")
                    return self._persistence_status_locked()
            finally:
                if fd is not None:
                    os.close(fd)

    def flush_persistence(self):
        """Atomic save if configured and dirty; no native/server side effect."""
        if not self._persist_lock.acquire(blocking=False):
            return False
        try:
            with self._lock:
                path=self._persist_path
                if path is None:
                    return False
                now=self._clock()
                stamp=_utcstamp(self._utc())
                if type(now) not in (int,float) or not math.isfinite(now) or stamp is None:
                    self._persist_error="Local metrics clock unavailable."
                    return False
                self._prune(now)
                self._attempted_mono=now
                if self._revision==self._saved_revision:
                    return True
                revision=self._revision
                samples=tuple(self._samples)
                saved_at=stamp.isoformat().replace("+00:00","Z")
            # Serialisation and fsync do not hold the live sampling lock.
            try:
                document=_encode_history(samples,saved_at)
                _atomic_save_history(path,document)
            except (PersistenceError,OSError,ValueError,UnicodeError,RecursionError) as exc:
                with self._lock:
                    self._persist_error=(str(exc) if isinstance(exc,PersistenceError)
                        else getattr(exc,"strerror",None) or "Metrics history save failed.")
                return False
            with self._lock:
                self._saved_revision=revision
                self._saved_mono=now
                self._saved_utc=saved_at
                self._persist_error=None
            return True
        finally:
            self._persist_lock.release()

    def disable_persistence(self,flush=True):
        """Release optional file ownership; retained memory remains unchanged."""
        with self._persist_lock:
            if flush and self._persist_path is not None and not self.flush_persistence():
                return self.persistence_status()
            with self._lock:
                fd=self._persist_fd
                self._persist_fd=None
                self._persist_path=None
                if fd is not None:
                    os.close(fd)
                return self._persistence_status_locked()

    def record(self, snapshot):
        if not isinstance(snapshot, dict):
            return False
        with self._lock:
            now = self._clock()
            if type(now) not in (int, float) or not math.isfinite(now):
                return False
            if self._last is not None and now-self._last < MIN_INTERVAL_SECONDS:
                return False
            stamp = _utcstamp(self._utc())
            if stamp is None:
                return False
            values, truncated = _normalize(snapshot, stamp)
            if len(values) > self.max_values or len(values) > self.max_series:
                # Do not insert a partially selected sample under a misleading
                # complete profile label. Configured caps report refusal.
                self._prune(now)
                self._dropped += 1
                return False
            timestamp = stamp.isoformat().replace("+00:00", "Z")
            self._samples.append((now, timestamp, values, truncated))
            self._revision+=1
            self._last = now
            self._value_count += len(values)
            self._keys.update(values.keys())
            self._prune(now)
            due=self._persist_path is not None and (
                self._attempted_mono is None or now-self._attempted_mono>=self._persist_interval)
        if due:
            # Optional durability failure must not turn a valid live reading
            # into a failed sample. Status exposes the actual disk failure.
            self.flush_persistence()
        return True

    def history(self, key=None, range_seconds=3600, max_points=DEFAULT_HISTORY_POINTS):
        if (type(range_seconds) not in (int,float) or not math.isfinite(range_seconds) or range_seconds <= 0 or
                type(max_points) is not int or max_points < 1):
            raise ValueError("Invalid graph history range or point limit.")
        if key is not None and (not isinstance(key,str) or len(key)>2048):
            raise ValueError("Invalid metric key.")
        window = min(float(range_seconds), self.retention_seconds)
        max_points = min(max_points, MAX_HISTORY_POINTS)
        with self._lock:
            now = self._clock()
            self._prune(now)
            rows = tuple(row for row in self._samples if 0 <= now-row[0] <= window)
            keys = sorted({k for _,_,values,_ in rows for k in values}) if key is None else [key]
            dropped = self._dropped
            stored_samples = len(self._samples)
            stamp = _utcstamp(self._utc())
            persistence=self._persistence_status_locked()
        # Construct mutable return data outside the lock, from a frozen sample
        # tuple and private dicts never mutated or exposed by record().
        limit = min(max_points, max(1, MAX_HISTORY_VALUES//max(1,len(keys))))
        series = {}
        downsampled = False
        for metric in keys:
            actual = [(timestamp, values.get(metric)) for _,timestamp,values,_ in rows]
            selected = _downsample(actual,limit)
            downsampled |= len(selected)<len(actual)
            series[metric] = [_point(timestamp,value) for timestamp,value in selected]
        result = {
            "schema":"station-metrics-history.v1",
            "generated_at_utc":stamp.isoformat().replace("+00:00","Z") if stamp else None,
            "range_seconds":window,
            "sample_count":len(rows),
            "stored_samples":stored_samples,
            "retention_seconds":self.retention_seconds,
            "min_interval_seconds":MIN_INTERVAL_SECONDS,
            "dropped_for_capacity":dropped,
            "profiles_truncated":any(row[3] for row in rows),
            "downsampled":downsampled,
            "points_per_series_limit":limit,
            "keys":keys,
            "units":{metric:_unit(metric) for metric in keys},
            "series":series,
            "persistence":persistence,
        }
        if key is not None:
            result["key"] = key
            result["unit"] = _unit(key)
            result["points"] = series[key]
        return result


_HISTORY = MetricsHistory()
atexit.register(_HISTORY.flush_persistence)


def configure_persistence(path,save_interval_seconds=DEFAULT_SAVE_INTERVAL_SECONDS):
    """Enable optional local persistence without changing sample semantics."""
    return _HISTORY.configure_persistence(path,save_interval_seconds)


def persistence_status():
    return _HISTORY.persistence_status()


def flush_persistence():
    return _HISTORY.flush_persistence()


def disable_persistence(flush=True):
    return _HISTORY.disable_persistence(flush)


def record(snapshot):
    """Record if at least two monotonic seconds elapsed; return accepted flag."""
    return _HISTORY.record(snapshot)


def history(key=None, range_seconds=3600, max_points=DEFAULT_HISTORY_POINTS):
    """Read a bounded UTC series snapshot; missing measurements remain null."""
    return _HISTORY.history(key,range_seconds,max_points)
