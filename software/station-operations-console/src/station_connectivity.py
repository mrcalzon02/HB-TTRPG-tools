"""Station Console local connectivity diagnosis. Observations only; no socket probes or mutation."""
from __future__ import annotations

import datetime
import ipaddress
import json
import os
from pathlib import Path
import re
import socket
import sys

SCHEMA = "station-console-connectivity.v1"
MAX_ROWS = 50000
MAX_FDS = 20000
MAX_FILE = 8 * 1024 * 1024
_PROC = Path("/proc")
_SOCKET = re.compile(r"socket:\[([0-9]+)\]\Z")
AUTH_MODES = {"required", "optional", "disabled", "unknown"}
ENGINES = {"ss14", "ss13", "robust", "byond", "opendream"}


def _port(value):
    return value if type(value) is int and 1 <= value <= 65535 else None


def _address(value):
    if not isinstance(value, str) or len(value) > 80:
        return None
    try:
        return str(ipaddress.ip_address(value))
    except ValueError:
        return None


def _mode(value):
    if type(value) is bool:
        return "required" if value else "disabled"
    if isinstance(value, str) and value.lower() in AUTH_MODES:
        return value.lower()
    return "unknown"


def _read(path, bound=MAX_FILE):
    with path.open("rb") as file:
        data = file.read(bound + 1)
    if len(data) > bound:
        raise ValueError("local observation exceeds bound")
    return data.decode("ascii")


def _identity(pid):
    if type(pid) is not int or not 0 < pid < 2**31:
        return None
    try:
        folder = _PROC / str(pid)
        uid = folder.stat().st_uid
        # comm field can contain spaces and parentheses; suffix starts at last ')'.
        suffix = _read(folder / "stat", 8192).rsplit(")", 1)[1].split()
        return {"pid": pid, "uid": uid, "start_ticks": int(suffix[19]),
                "namespace": os.readlink(folder / "ns/net")}
    except (OSError, UnicodeError, ValueError, IndexError):
        return None


def _local_address(value, family):
    address, port = value.rsplit(":", 1)
    packed = bytes.fromhex(address)
    if family == socket.AF_INET:
        if len(packed) != 4:
            raise ValueError("invalid IPv4")
        if sys.byteorder == "little":
            packed = packed[::-1]
    else:
        if len(packed) != 16:
            raise ValueError("invalid IPv6")
        if sys.byteorder == "little":
            packed = b"".join(packed[i:i + 4][::-1] for i in range(0, 16, 4))
    return socket.inet_ntop(family, packed), int(port, 16)


def _table(path, protocol, family):
    lines = _read(path).splitlines()
    if not lines or len(lines) > MAX_ROWS + 1:
        raise ValueError("invalid or oversized local socket table")
    rows = []
    for line in lines[1:]:
        fields = line.split()
        if len(fields) < 10:
            raise ValueError("incomplete socket table row")
        # TCP genuinely LISTEN; UDP unconnected bound sockets only, not connected client sockets.
        if fields[3] != ("0A" if protocol == "tcp" else "07"):
            continue
        address, port = _local_address(fields[1], family)
        if port == 0:
            continue
        inode = int(fields[9])
        rows.append({"protocol": protocol, "port": port, "address": address,
                     "uid": int(fields[7]), "inode": inode})
    return rows


def _socket_inodes(pid):
    result = set()
    folder = _PROC / str(pid) / "fd"
    with os.scandir(folder) as entries:
        for index, entry in enumerate(entries):
            if index >= MAX_FDS:
                raise ValueError("process fd count exceeds bound")
            try:
                link = os.readlink(entry.path)
            except FileNotFoundError:
                raise ValueError("process fd inventory changed")
            match = _SOCKET.fullmatch(link)
            if match:
                result.add(int(match.group(1)))
    return result


def observe(pid=None, expected_identity=None):
    """Read local namespace and target process fds. No DNS, network connections, or signaling."""
    current_uid = os.geteuid()
    expected = expected_identity if isinstance(expected_identity, dict) else {}
    before = _identity(pid)
    identity_state = "no-target" if pid is None else "unverified"
    if before is not None:
        if before["uid"] != current_uid:
            identity_state = "different-owner"
        elif expected.get("pid") != pid or expected.get("start_ticks") != before["start_ticks"] or expected.get("uid") != current_uid:
            identity_state = "identity-not-pinned"
        else:
            try:
                if before["namespace"] != os.readlink(_PROC / "self/ns/net"):
                    identity_state = "different-network-namespace"
                else:
                    identity_state = "verified"
            except OSError:
                pass
    tables = {}
    rows = []
    for protocol, filename, family in (("tcp", "tcp", socket.AF_INET), ("tcp", "tcp6", socket.AF_INET6),
                                        ("udp", "udp", socket.AF_INET), ("udp", "udp6", socket.AF_INET6)):
        name = filename
        try:
            found = _table(_PROC / "self/net" / filename, protocol, family)
            tables[name] = True
            rows.extend(found)
        except (OSError, UnicodeError, ValueError, IndexError):
            tables[name] = False
    inodes = set()
    if identity_state == "verified":
        try:
            inodes = _socket_inodes(pid)
            if _identity(pid) != before:
                identity_state = "process-changed"
        except (OSError, ValueError):
            identity_state = "fd-observation-incomplete"
    if identity_state != "verified":
        inodes.clear()
    public_rows = []
    for row in rows:
        ownership = "unattributed"
        if row["uid"] != current_uid:
            ownership = "different-owner"
        elif identity_state == "verified" and row["inode"] in inodes:
            ownership = "target"
        elif identity_state == "verified":
            ownership = "not-target"
        public_rows.append({k: row[k] for k in ("protocol", "port", "address")} | {"ownership": ownership})
    return {"identity": identity_state, "tables": tables, "sockets": public_rows}


def _endpoints(profile):
    engine = profile.get("engine")
    if not isinstance(engine, str) or engine.lower() not in ENGINES:
        engine = "unknown"
    else:
        engine = engine.lower()
    # SS14 native Robust game uses UDP and HTTP status TCP; BYOND game TCP.
    # Manager-configured expected transport; not an engine compatibility claim.
    default_protocol = "udp" if engine in ("ss14", "robust", "opendream") else "tcp" if engine == "byond" else None
    result = []
    for role, pkey, proto in (("game", "game_port", default_protocol), ("status", "status_port", "tcp")):
        raw = profile.get(pkey)
        if role == "game" and raw is None:
            raw = profile.get("port")
        configured = profile.get(role + "_protocol", proto)
        protocol = configured if isinstance(configured, str) and configured in {"tcp", "udp"} else None
        bind_raw = profile.get(role + "_bind", profile.get("bind_address", profile.get("bind")))
        result.append({"role": role, "port": _port(raw), "protocol": protocol,
                       "bind": _address(bind_raw), "bind_supplied": bind_raw is not None})
    return engine, result


def _scope(address):
    value = ipaddress.ip_address(address)
    if value.is_unspecified:
        return "wildcard"
    if value.is_loopback:
        return "loopback"
    if value.is_link_local:
        return "link-local"
    if value.is_private:
        return "private"
    return "other"


def _bind_match(configured, observed):
    if configured is None:
        return None
    wanted, actual = ipaddress.ip_address(configured), ipaddress.ip_address(observed)
    if wanted.version != actual.version:
        # IPv6 wildcard dual-stack behavior depends on a per-socket option not observed here.
        return None
    if wanted == actual:
        return True
    # Wildcard instead of a specific bind is a mismatch of exposure intent.
    return False


def classify(profile, observed, observed_auth=None):
    if not isinstance(profile, dict) or not isinstance(observed, dict):
        raise ValueError("profile and observations must be objects")
    engine, endpoints = _endpoints(profile)
    identity = observed.get("identity", "unverified")
    if not isinstance(identity, str) or identity not in {"verified", "no-target", "unverified", "different-owner", "identity-not-pinned",
                         "different-network-namespace", "process-changed", "fd-observation-incomplete"}:
        identity = "unverified"
    tables = observed.get("tables") if isinstance(observed.get("tables"), dict) else {}
    sockets = observed.get("sockets") if isinstance(observed.get("sockets"), list) else []
    result = []
    for ep in endpoints:
        port, proto = ep["port"], ep["protocol"]
        matches = []
        for row in sockets[:MAX_ROWS * 4]:
            if not isinstance(row, dict) or row.get("port") != port or row.get("protocol") != proto:
                continue
            address = _address(row.get("address"))
            if address is None:
                continue
            ownership = row.get("ownership")
            if not isinstance(ownership, str) or ownership not in {"target", "not-target", "different-owner", "unattributed"}:
                ownership = "unattributed"
            if ownership == "target" and identity != "verified":
                ownership = "unattributed"
            matches.append({"scope": _scope(address), "family": ipaddress.ip_address(address).version,
                            "ownership": ownership, "bind_match": _bind_match(ep["bind"], address)})
        complete = proto is not None and tables.get(proto) is True and tables.get(proto + "6") is True
        targets = [m for m in matches if m["ownership"] == "target"]
        others = [m for m in matches if m["ownership"] != "target"]
        if port is None or proto is None:
            category = "endpoint-not-configured"
        elif ep["bind_supplied"] and ep["bind"] is None:
            category = "bind-not-verifiable"
        elif targets:
            if all(m["bind_match"] is False for m in targets):
                category = "target-bound-differently"
            elif others:
                category = "target-and-other-local-sockets"
            else:
                category = "target-listener-observed"
        elif others:
            category = "local-port-occupied-target-not-proven"
        elif complete:
            category = "no-local-socket-observed"
        else:
            category = "socket-observation-incomplete"
        result.append({"role": ep["role"], "port": port, "protocol": proto, "category": category,
                       "configured_bind_scope": _scope(ep["bind"]) if ep["bind"] is not None else None,
                       "table_complete": complete, "observed": matches[:64],
                       "observations_truncated": len(matches) > 64})
    # Config alone can never establish what the server actually requires.
    expected_auth = _mode(profile.get("auth_mode", profile.get("auth_required")))
    # Preserve native numeric modes literally; do not infer enum semantics.
    if expected_auth == "unknown" and engine in ("ss14", "robust") and type(profile.get("auth")) is int and profile["auth"] in (0, 1, 2):
        expected_auth = profile["auth"]
    auth = "actual-auth-unknown"
    effective_auth = "unknown"
    if isinstance(observed_auth, dict) and identity == "verified" and observed_auth.get("verified") is True:
        effective_auth = _mode(observed_auth.get("mode"))
        if effective_auth == "unknown" and engine in ("ss14", "robust") and type(observed_auth.get("mode")) is int and observed_auth["mode"] in (0, 1, 2):
            effective_auth = observed_auth["mode"]
        if expected_auth != "unknown" and effective_auth != "unknown" and type(expected_auth) is type(effective_auth):
            auth = "auth-mode-match" if expected_auth == effective_auth else "auth-mode-mismatch"
    return {"schema": SCHEMA, "generated_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "engine": engine, "identity": identity, "endpoints": result,
            "auth": {"configured": expected_auth, "observed": effective_auth, "category": auth,
                     "whitelist_configured": profile.get("whitelist") if type(profile.get("whitelist")) is bool else None},
            "external_reachability": "not-tested", "application_handshake": "not-tested"}


def diagnose(profile, pid=None, *, observed_identity=None, observed_auth=None):
    return classify(profile, observe(pid, observed_identity), observed_auth)


def export(profile, destination, pid=None, *, observed_identity=None, observed_auth=None):
    """Use the existing safe owner-local report writer pattern. Do not expose raw proc data."""
    from station_diagnostics import _open_owned_directory
    import secrets
    report = diagnose(profile, pid, observed_identity=observed_identity, observed_auth=observed_auth)
    data = json.dumps(report, sort_keys=True, indent=2, allow_nan=False).encode() + b"\n"
    target = Path(os.path.abspath(os.fspath(destination)))
    if target.suffix != ".json":
        raise ValueError("choose a new .json destination")
    fd = _open_owned_directory(target.parent)
    temp = None
    try:
        name = ".station-connectivity-" + secrets.token_hex(16) + ".tmp"
        raw = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC,
                      0o600, dir_fd=fd)
        temp = name
        with os.fdopen(raw, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.link(temp, target.name, src_dir_fd=fd, dst_dir_fd=fd, follow_symlinks=False)
        os.unlink(temp, dir_fd=fd)
        temp = None
        os.fsync(fd)
    finally:
        if temp is not None:
            try:
                os.unlink(temp, dir_fd=fd)
            except FileNotFoundError:
                pass
        os.close(fd)
    return {"status": "exported", "path": str(target), "bytes": len(data), "schema": SCHEMA}
