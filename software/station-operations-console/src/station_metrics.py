"""Bounded, thread-safe in-memory station statistics history.

The manager supplies actual sampled values from its existing host/process/native
readers. This module samples no host state itself, contacts no network, and
never turns an unavailable measurement into zero. UTC is receipt time; the
monotonic clock controls cadence/retention even across UTC clock changes.
"""
from __future__ import annotations

from collections import Counter, deque
from datetime import datetime, timezone
import math
import threading
import time
from urllib.parse import quote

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

    def _drop(self):
        _, _, values, _ = self._samples.popleft()
        self._value_count -= len(values)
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
            self._last = now
            self._value_count += len(values)
            self._keys.update(values.keys())
            self._prune(now)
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
        }
        if key is not None:
            result["key"] = key
            result["unit"] = _unit(key)
            result["points"] = series[key]
        return result


_HISTORY = MetricsHistory()


def record(snapshot):
    """Record if at least two monotonic seconds elapsed; return accepted flag."""
    return _HISTORY.record(snapshot)


def history(key=None, range_seconds=3600, max_points=DEFAULT_HISTORY_POINTS):
    """Read a bounded UTC series snapshot; missing measurements remain null."""
    return _HISTORY.history(key,range_seconds,max_points)
