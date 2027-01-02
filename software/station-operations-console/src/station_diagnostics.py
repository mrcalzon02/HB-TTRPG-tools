"""Owner-local Station Console diagnostic report. Explicit export; no probes or live changes."""
from __future__ import annotations

import datetime
import ipaddress
import json
import math
import os
import re
import stat
import tempfile
from pathlib import Path

SCHEMA = "station-console-diagnostics.v1"
MAX_PROFILES = 128
MAX_PORTS = 1024
MAX_BYTES = 512 * 1024
ENGINES = {"ss14", "ss13", "byond", "opendream", "robust", "unknown"}
STATES = {"ready", "running", "stopped", "starting", "stopping", "available", "unavailable",
          "unknown", "healthy", "unhealthy", "active", "inactive", "failed", "degraded",
          "not-found", "listening", "held", "offline", "online", "configured", "unconfigured"}
HOST_FIELDS = ("cpu", "ram_total", "ram_used", "swap_used", "disk_free", "rx", "tx")
PROCESS_FIELDS = ("cpu", "ram", "rss_mib", "threads", "players", "player_count", "uptime_seconds")
BOOL_FIELDS = ("ready", "running", "available", "reachable", "listening", "authenticated", "configured")
SERVICES = {"ss14", "ss13", "opendream", "byond", "robust", "dotnet", "systemd", "network", "game", "status", "auth"}
SEMVER = re.compile(r"v?[0-9]{1,5}\.[0-9]{1,5}\.[0-9]{1,5}(?:[-+][a-zA-Z0-9.-]{1,32})?\Z")
COMMIT = re.compile(r"[0-9a-f]{40,64}\Z")
LISTENER = re.compile(r"(tcp|udp)(?:[46])?\s+(?:\S+\s+)?(?:\[[0-9a-fA-F:%.]+\]|[0-9a-fA-F:.%*]+):([0-9]{1,5})\Z")


def _number(value, max_value=10**15):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    if isinstance(value, float) and not math.isfinite(value):
        return None
    if value < 0 or value > max_value:
        return None
    return value


def _port(value):
    return value if type(value) is int and 1 <= value <= 65535 else None


def _state(value):
    return value if isinstance(value, str) and value in STATES else "unknown"


def _engine(value):
    if isinstance(value, str):
        v = value.lower()
        if v in ENGINES:
            return v
    return "unknown"


def _version(value):
    # Never pass arbitrary text or semver metadata; it could encode a path or secret.
    if isinstance(value, str) and COMMIT.fullmatch(value):
        return value
    if isinstance(value, str) and SEMVER.fullmatch(value):
        return re.split(r"[-+]", value, maxsplit=1)[0]
    return None


def _metrics(row, fields):
    if not isinstance(row, dict):
        return {}
    return {key: _number(row[key], 100.0 if key == "cpu" else 10**15)
            for key in fields if key in row}


def _flags(row):
    if not isinstance(row, dict):
        return {}
    return {key: row[key] for key in BOOL_FIELDS if type(row.get(key)) is bool}


def _ports(rows):
    """Retain protocol/number only; no bind address, routes, PID owner, or raw listener line."""
    if not isinstance(rows, (tuple, list)):
        return []
    found = set()
    for row in rows[:MAX_PORTS]:
        if isinstance(row, dict):
            proto = row.get("protocol")
            port = _port(row.get("port"))
        elif isinstance(row, str) and len(row) <= 200:
            match = LISTENER.fullmatch(row)
            if match is None:
                continue
            proto, port = match.group(1), _port(int(match.group(2)))
        else:
            continue
        if isinstance(proto, str) and proto in ("tcp", "udp") and port is not None:
            found.add((proto, port))
    return [{"protocol": protocol, "port": port} for protocol, port in sorted(found)]


def _profile(row, index):
    process = row.get("process")
    if not isinstance(process, dict):
        process = row.get("process_stats")
        if not isinstance(process, dict):
            process = {}
    version = row.get("version")
    if isinstance(version, dict):
        version = version.get("version")
    result = {"profile_index": index, "engine": _engine(row.get("engine")),
              "version": _version(version), "state": _state(row.get("state", row.get("status"))),
              "process": _metrics(process, PROCESS_FIELDS), "flags": _flags(row)}
    pid = process.get("pid", row.get("pid"))
    if type(pid) is int and 0 < pid < 2**31:
        result["process"]["pid"] = pid
    for key in ("port", "game_port", "status_port", "auth_port", "web_port"):
        if _port(row.get(key)) is not None:
            result[key] = row[key]
    for key in ("engine_ready", "native_ready", "auth_ready"):
        if type(row.get(key)) is bool:
            result[key] = row[key]
    return result


def build_snapshot(snapshot):
    """Export only fixed typed data. The caller supplies actual observed manager snapshot."""
    if not isinstance(snapshot, dict):
        raise ValueError("diagnostic snapshot must be an object")
    host = snapshot.get("host", snapshot.get("host_stats", {}))
    profiles = snapshot.get("profiles", [])
    if isinstance(profiles, dict):
        profiles = list(profiles.values())
    if not isinstance(profiles, (list, tuple)):
        profiles = []
    services = snapshot.get("services", {})
    service_states = {}
    if isinstance(services, dict):
        for key in sorted(SERVICES):
            value = services.get(key)
            if isinstance(value, str):
                service_states[key] = _state(value)
            elif isinstance(value, dict):
                service_states[key] = {"state": _state(value.get("state", value.get("status"))), **_flags(value)}
            elif type(value) is bool:
                service_states[key] = {"available": value}
    result = {
        "schema": SCHEMA,
        "generated_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "host": _metrics(host, HOST_FIELDS),
        "ports": _ports(snapshot.get("listeners", snapshot.get("ports", []))),
        "profiles": [_profile(row, index) for index, row in enumerate(profiles[:MAX_PROFILES], 1)
                     if isinstance(row, dict)],
        "profiles_truncated": len(profiles) > MAX_PROFILES,
        "services": service_states,
    }
    return result


def _open_owned_directory(path):
    """Resolve components with directory fds; never follow a symlink."""
    absolute = Path(os.path.abspath(os.fspath(path)))
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC
    fd = os.open("/", flags)
    try:
        for part in absolute.parts[1:]:
            nxt = os.open(part, flags, dir_fd=fd)
            os.close(fd)
            fd = nxt
        info = os.fstat(fd)
        if info.st_uid != os.geteuid() or info.st_mode & 0o022:
            raise ValueError("destination directory must be owner-controlled and not group/world writable")
        return fd
    except Exception:
        os.close(fd)
        raise


def export(snapshot, destination):
    """Write a new owner-private JSON file. Existing files and symlinks are never replaced."""
    payload = json.dumps(build_snapshot(snapshot), ensure_ascii=True, allow_nan=False,
                         sort_keys=True, indent=2).encode("utf-8") + b"\n"
    if len(payload) > MAX_BYTES:
        raise ValueError("diagnostic snapshot exceeds export bound")
    target = Path(destination)
    if target.suffix != ".json" or target.name in ("", ".", ".."):
        raise ValueError("choose a new .json file")
    target = Path(os.path.abspath(os.fspath(target)))
    fd = _open_owned_directory(target.parent)
    temporary = None
    published = False
    try:
        # Exclusive random name; the final link is atomic and never overwrites.
        import secrets
        temporary = ".station-diagnostic-" + secrets.token_hex(16) + ".tmp"
        tmp_fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL |
                         os.O_NOFOLLOW | os.O_CLOEXEC, 0o600, dir_fd=fd)
        with os.fdopen(tmp_fd, "wb") as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        os.link(temporary, target.name, src_dir_fd=fd, dst_dir_fd=fd, follow_symlinks=False)
        published = True
        os.unlink(temporary, dir_fd=fd)
        temporary = None
        os.fsync(fd)
    finally:
        if temporary is not None:
            try:
                os.unlink(temporary, dir_fd=fd)
            except FileNotFoundError:
                pass
        os.close(fd)
    return {"status": "exported", "path": str(target), "bytes": len(payload), "schema": SCHEMA}


export_diagnostics = export
