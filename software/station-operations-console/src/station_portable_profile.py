"""Portable sanitized Station Console profile; import is a preview, never a launch."""
from __future__ import annotations

import ipaddress
import json
import math
import os
from pathlib import Path
import re
import stat

from station_diagnostics import _open_owned_directory

SCHEMA = "station-console-portable-profile.v1"
MAX_BYTES = 16 * 1024
ENGINES = {"ss14", "byond", "opendream"}
IDENTIFIER = re.compile(r"[A-Za-z][A-Za-z0-9_-]{0,95}\Z")
FLAG_KEYS = ("whitelist", "advertise", "persistence", "autosave", "pause",
             "rotation", "admin_control", "operator_control")
NUMBER_KEYS = {"port": (1, 65535), "status_port": (1, 65535), "memory": (0, 1048576)}
IDENTIFIER_KEYS = ("map", "preset")
BIND_SCOPES = {"loopback", "wildcard", "specific", "unknown"}


def _identifier(value):
    return value if isinstance(value, str) and IDENTIFIER.fullmatch(value) else None


def _scope(value):
    if isinstance(value, str) and 0 < len(value) <= 80:
        try:
            address = ipaddress.ip_address(value)
            if address.is_loopback:
                return "loopback"
            if address.is_unspecified:
                return "wildcard"
            return "specific"
        except ValueError:
            pass
    return "unknown"


def sanitize(profile):
    """Construct a closed schema, discarding paths, raw arguments and all unknown fields."""
    if not isinstance(profile, dict):
        raise ValueError("profile must be an object")
    engine = profile.get("engine")
    if not isinstance(engine, str) or engine not in ENGINES:
        raise ValueError("profile engine is not supported")
    result = {"engine": engine}
    for key, (minimum, maximum) in NUMBER_KEYS.items():
        value = profile.get(key)
        if type(value) is int and minimum <= value <= maximum:
            result[key] = value
    cpus = profile.get("cpus")
    if type(cpus) in (int, float) and 0 <= cpus <= 4096 and math.isfinite(cpus):
        result["cpus"] = cpus
    if engine == "ss14" and type(profile.get("auth")) is int and profile["auth"] in (0, 1, 2):
        result["auth"] = profile["auth"]
    for key in FLAG_KEYS:
        if type(profile.get(key)) is bool:
            result[key] = profile[key]
    for key in IDENTIFIER_KEYS:
        value = _identifier(profile.get(key))
        if value is not None:
            result[key] = value
    result["bind_scope"] = _scope(profile.get("bind", profile.get("bind_address")))
    return {"schema": SCHEMA, "profile": result}


def _validate_envelope(envelope):
    if not isinstance(envelope, dict) or set(envelope) != {"schema", "profile"} or envelope["schema"] != SCHEMA:
        raise ValueError("unrecognized portable profile schema")
    profile = envelope["profile"]
    if not isinstance(profile, dict):
        raise ValueError("invalid portable profile")
    engine = profile.get("engine")
    allowed = {"engine", "bind_scope", "cpus", *NUMBER_KEYS, *FLAG_KEYS, *IDENTIFIER_KEYS}
    if engine == "ss14":
        allowed.add("auth")
    if set(profile) - allowed:
        raise ValueError("unsupported portable profile fields")
    if not isinstance(engine, str) or engine not in ENGINES:
        raise ValueError("unsupported portable profile engine")
    scope = profile.get("bind_scope")
    if not isinstance(scope, str) or scope not in BIND_SCOPES:
        raise ValueError("invalid portable bind scope")
    for key, (minimum, maximum) in NUMBER_KEYS.items():
        if key in profile and (type(profile[key]) is not int or not minimum <= profile[key] <= maximum):
            raise ValueError("invalid numeric profile setting")
    if "cpus" in profile and (type(profile["cpus"]) not in (int, float) or not 0 <= profile["cpus"] <= 4096 or not math.isfinite(profile["cpus"])):
        raise ValueError("invalid CPU limit")
    if "auth" in profile and (type(profile["auth"]) is not int or profile["auth"] not in (0, 1, 2)):
        raise ValueError("invalid native auth mode")
    for key in FLAG_KEYS:
        if key in profile and type(profile[key]) is not bool:
            raise ValueError("invalid boolean profile setting")
    for key in IDENTIFIER_KEYS:
        if key in profile and _identifier(profile[key]) is None:
            raise ValueError("invalid portable identifier")
    return dict(profile)


def _unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON property")
        result[key] = value
    return result


def _reject_constant(value):
    raise ValueError("non-finite JSON value")


def export(profile, destination):
    """Write only a new owner-private .json file; no saved profile mutation."""
    import secrets
    data = json.dumps(sanitize(profile), sort_keys=True, indent=2, ensure_ascii=True,
                      allow_nan=False).encode("utf-8") + b"\n"
    if len(data) > MAX_BYTES:
        raise ValueError("portable profile exceeds size bound")
    target = Path(os.path.abspath(os.fspath(destination)))
    if target.suffix != ".json":
        raise ValueError("choose a new .json destination")
    fd = _open_owned_directory(target.parent)
    temp = None
    try:
        name = ".station-profile-" + secrets.token_hex(16) + ".tmp"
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
        if temp:
            try:
                os.unlink(temp, dir_fd=fd)
            except FileNotFoundError:
                pass
        os.close(fd)
    return {"status": "exported", "path": str(target), "bytes": len(data), "schema": SCHEMA}


def _identity(info):
    return (info.st_dev, info.st_ino, info.st_uid, info.st_size, info.st_mtime_ns,
            info.st_ctime_ns, info.st_nlink, info.st_mode)


def preview_import(source):
    """Read owner-controlled portable metadata only. Nothing is saved, launched or opened on network."""
    target = Path(os.path.abspath(os.fspath(source)))
    if target.suffix != ".json":
        raise ValueError("select a portable profile .json")
    parent_fd = _open_owned_directory(target.parent)
    try:
        fd = os.open(target.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC,
                     dir_fd=parent_fd)
        with os.fdopen(fd, "rb") as stream:
            before = os.fstat(stream.fileno())
            if not stat.S_ISREG(before.st_mode) or before.st_uid != os.geteuid() or before.st_nlink != 1 or before.st_mode & 0o077:
                raise ValueError("portable profile must be owner-private regular file")
            if before.st_size > MAX_BYTES:
                raise ValueError("portable profile exceeds size bound")
            data = stream.read(MAX_BYTES + 1)
            after = os.fstat(stream.fileno())
            named = os.stat(target.name, dir_fd=parent_fd, follow_symlinks=False)
            if len(data) > MAX_BYTES or len(data) != before.st_size or _identity(before) != _identity(after) or _identity(after) != _identity(named):
                raise ValueError("portable profile changed while reading")
    finally:
        os.close(parent_fd)
    try:
        envelope = json.loads(data.decode("utf-8"), object_pairs_hook=_unique_pairs,
                              parse_constant=_reject_constant)
    except (UnicodeError, json.JSONDecodeError, RecursionError) as error:
        raise ValueError("malformed portable profile") from error
    profile = _validate_envelope(envelope)
    # Preserve requested flags for review, never automatically turn them on.
    review = ["select-runtime", "select-data-directory", "select-local-bind", "review-auth-and-public-exposure"]
    if profile.get("map") or profile.get("preset"):
        review.append("verify-local-map-and-preset")
    if profile.get("operator_control") is True or profile.get("admin_control") is True:
        review.append("review-local-control-authority")
    return {"schema": SCHEMA, "status": "preview-only", "profile": profile,
            "required_local_choices": review, "saved": False, "started": False}


export_profile = export
