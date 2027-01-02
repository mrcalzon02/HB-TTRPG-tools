"""Local OpenDream adapter for Station Operations Console (stdlib only).

Authority: this module resolves local paths and constructs an argv plan; the
caller alone chooses when a local build or launch executes. No download,
installer, shell, elevation, server start, or runtime probing occurs on import,
detect(), or command(). OpenDream JSON is not a BYOND .dmb.

Reviewed upstream OpenDream 15761a85e0a32943d79dd54337500de99b1e6ccc
(README, DMCompiler/Program.cs, DMCompiler/DMCompiler.cs,
OpenDreamRuntime/EntryPoint.cs and DreamManager.Connections.cs,
OpenDreamShared/OpenDreamCVars.cs, OpenDreamPackageTool/ServerPackaging.cs);
pinned RobustToolbox 3016c8cb6795caea943b9b5f6112e6452a2323a4
(Robust.Server/CommandLineArgs.cs, Robust.Shared/CVars.cs,
Robust.Server/ServerStatus/StatusHost.cs). Current package binaries are
framework-dependent .NET 10, but existence is not proof of runtime readiness.
"""
from __future__ import annotations

import http.client
import ipaddress
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess

_COMPILER = ("DMCompiler", "DMCompiler.exe", "DMCompiler.dll")
_SERVER = ("OpenDreamServer", "OpenDreamServer.exe", "OpenDreamServer.dll",
           "Robust.Server", "Robust.Server.exe", "Robust.Server.dll")
_RESERVED = {"opendream.json_path", "net.port", "net.bindto", "status.bind",
             "hub.advertise", "net.upnp", "opendream.topic_port",
             "opendream.debug_adapter_launched"}


def _get(profile, key, default=None):
    if hasattr(profile, "get"):
        return profile.get(key, default)
    return getattr(profile, key, default)


def _text(value, what):
    if not isinstance(value, str) or not value.strip() or "\x00" in value:
        raise ValueError(f"{what} must be a nonempty string")
    return value


def _resolve_path(value, root, what, *, inside=False, exists=True):
    if isinstance(value, os.PathLike):
        value = os.fspath(value)
    p = Path(_text(value, what)).expanduser()
    if not p.is_absolute():
        p = root / p
    try:
        p = p.resolve(strict=exists)
    except OSError as exc:
        raise FileNotFoundError(f"{what} not found: {p}") from exc
    if inside:
        try:
            p.relative_to(root)
        except ValueError as exc:
            raise ValueError(f"{what} must be inside the selected runtime directory: {p}") from exc
    return p


def _runtime(profile):
    if _get(profile, "engine", "opendream") != "opendream":
        raise ValueError("OpenDream adapter requires engine=opendream")
    root = _resolve_path(_get(profile, "runtime"), Path.cwd(), "runtime")
    if not root.is_dir():
        raise NotADirectoryError(f"OpenDream runtime is not a directory: {root}")
    return root


def _entry(profile, root):
    p = _resolve_path(_get(profile, "entry"), root, "entry", inside=True)
    if not p.is_file() or p.suffix not in (".dme", ".json", ".dll"):
        raise ValueError("OpenDream entry must be an existing .dme, .json, or server .dll")
    if p.suffix == ".dll" and p.name not in _SERVER:
        raise ValueError("DLL entry must be OpenDreamServer.dll or Robust.Server.dll, not a DM world")
    return p


def _args(profile, key="args"):
    value = _get(profile, key, [])
    if value is None or value == "":
        return []
    if isinstance(value, str):
        # Current Station Operations Console profile normalization stores
        # quoted argument text. Split it into literal argv; never invoke a
        # shell. Subsequent engine option checks still enforce managed paths.
        try:
            value = shlex.split(value, posix=True)
        except ValueError as exc:
            raise ValueError(f"Invalid quoting in {key}") from exc
    if not isinstance(value, (list, tuple)):
        raise ValueError(f"{key} must be an argument list or quoted argument text, not a shell command")
    return [_text(x, "argument") for x in value]


def _kind(p):
    name = p.name.lower()
    if name in {x.lower() for x in _COMPILER}:
        return "compiler"
    if name in {x.lower() for x in _SERVER}:
        return "server"
    return None


def _is_candidate(p, kind):
    if not p.is_file() or _kind(p) != kind:
        return False
    if kind == "server" and p.name.lower().startswith("robust.server"):
        # The generic Robust host is also shipped by SS14. The actual
        # OpenDream package stages this module under Resources/Assemblies.
        if not ((p.parent / "Resources" / "Assemblies" / "OpenDreamRuntime.dll").is_file()
                or (p.parent / "OpenDreamRuntime.dll").is_file()):
            return False
    return p.suffix.lower() == ".dll" or os.access(p, os.X_OK)


def _find(kind, root=None, explicit=None):
    names = _COMPILER if kind == "compiler" else _SERVER
    directories = []
    if explicit not in (None, ""):
        p = _resolve_path(explicit, root or Path.cwd(), "OpenDream executable")
        if _kind(p) is None or not _is_candidate(p, _kind(p)):
            raise ValueError(f"Not a usable local OpenDream compiler/server executable: {p}")
        if _kind(p) == kind:
            return p
        directories.extend([p.parent, p.parent.parent])
    if root is not None:
        directories.extend((root, root / "bin", root / "bin" / "DMCompiler",
                            root / "bin" / "Content.Server", root / "DMCompiler",
                            root / "OpenDreamServer"))
        for stem in ("DMCompiler", "OpenDreamServer"):
            for platform in ("linux-x64", "linux-arm64", "win-x64"):
                directories.append(root / f"{stem}_{platform}")
    for folder in directories:
        for name in names:
            p = folder / name
            if _is_candidate(p, kind):
                return p.resolve()
    for name in names:
        found = shutil.which(name)
        if found:
            p = Path(found).resolve()
            # Preserve the executable's resolved native basename; a generic
            # Robust host without an OpenDream assembly is not sufficient.
            if _is_candidate(p, kind):
                return p
    return None


def _launcher(path):
    if path.suffix.lower() == ".dll":
        dotnet = shutil.which("dotnet")
        if not dotnet:
            raise FileNotFoundError("dotnet is required for the selected OpenDream .dll; install a compatible local .NET runtime first")
        return [os.path.abspath(dotnet), str(path)]
    return [str(path)]


def detect():
    """Report local PATH evidence only; no process starts or version claims."""
    compiler = _find("compiler")
    server = _find("server")
    dotnet = shutil.which("dotnet")
    compiler_ready = bool(compiler and (compiler.suffix.lower() != ".dll" or dotnet))
    server_ready = bool(server and (server.suffix.lower() != ".dll" or dotnet))
    return {"engine": "opendream", "available": server_ready,
            "compiler": str(compiler) if compiler else None,
            "server": str(server) if server else None,
            "dotnet": dotnet, "can_build": compiler_ready,
            "can_start": server_ready, "verified_runtime": False,
            "note": "PATH presence only; select an explicit local runtime for unpacked binaries."}


def _world(profile, root, entry, args, *, allow_missing=False):
    if entry.suffix == ".dme":
        p = entry.with_suffix(".json")
    elif entry.suffix == ".json":
        p = entry
    else:
        # A server DLL is a host, not a game. Require the explicit compiled
        # world, via world_json/world or a first positional JSON argument.
        world = _get(profile, "world_json", _get(profile, "world"))
        if world is None and args and args[0].endswith(".json"):
            world = args.pop(0)
        if world is None:
            raise ValueError("An OpenDream .dll entry requires world_json or the first args element to name a compiled .json world")
        p = _resolve_path(world, root, "world_json", inside=True, exists=not allow_missing)
    p = _resolve_path(str(p), root, "compiled world", inside=True, exists=not allow_missing)
    if p.suffix != ".json" or (not allow_missing and (not p.is_file() or p.stat().st_size == 0)):
        raise ValueError("Compiled OpenDream world must be a nonempty .json file")
    return p


def _compile_args(profile):
    # Exact parser allows these flags but all file inputs remain the single
    # explicitly selected DME. No output override or unknown flag guessing.
    args = _args(profile, "compiler_args")
    flags = {"--verbose", "--notices-enabled", "--suppress-unimplemented",
             "--suppress-unsupported", "--dump-preprocessor", "--no-standard",
             "--no-opts"}
    pos = 0
    while pos < len(args):
        a = args[pos]
        if a in flags or a.startswith("--version="):
            pos += 1
        elif a == "--define" and pos + 1 < len(args) and not args[pos + 1].startswith("-"):
            pos += 2
        else:
            raise ValueError(f"Unsupported or incomplete OpenDream compiler argument: {a}")
    return args


def build(profile, emit=lambda _: None):
    """Compile the explicitly selected DME with an installed local compiler.

    Build is the only operation in this module that runs a process. It returns
    observed results rather than treating a zero exit alone as final proof.
    No acquisition, elevated actions, host build, or server start is attempted.
    """
    try:
        root = _runtime(profile)
        entry = _entry(profile, root)
        if entry.suffix != ".dme":
            world = _world(profile, root, entry, _args(profile))
            return {"ok": True, "status": "precompiled", "built": False,
                    "output": str(world), "returncode": None}
        if entry.with_suffix(".json").is_symlink():
            raise ValueError("Refusing to overwrite a symbolic-link compiler output")
        world = _world(profile, root, entry, [], allow_missing=True)
        if world.exists() and not world.is_file():
            raise ValueError(f"Compiler output path is not a file: {world}")
        compiler = _find("compiler", root, _get(profile, "compiler") or _get(profile, "executable"))
        if compiler is None:
            raise FileNotFoundError("DMCompiler was not found in the selected runtime or PATH; select an existing OpenDream compiler")
        argv = _launcher(compiler) + _compile_args(profile) + [str(entry)]
        before = world.stat() if world.exists() else None
        saved = False
        tail = []
        emit(f"OpenDream compiling {entry.name}")
        with subprocess.Popen(argv, cwd=str(entry.parent), stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                              errors="replace", shell=False) as child:
            assert child.stdout is not None
            for line in child.stdout:
                line = line.rstrip("\r\n")
                emit(line)
                tail.append(line)
                if len(tail) > 40:
                    del tail[0]
                # The upstream compiler records success text even in certain
                # serialization failure cases. Require its actual saved path.
                if line == f"Saved to {world}":
                    saved = True
            code = child.wait()
        after = world.stat() if world.is_file() else None
        fresh = bool(after and after.st_size > 0 and
                     (before is None or (after.st_mtime_ns, after.st_size, after.st_ino) !=
                      (before.st_mtime_ns, before.st_size, before.st_ino)))
        ok = bool(code == 0 and saved and fresh)
        return {"ok": ok, "status": "compiled" if ok else "compile-failed",
                "built": ok, "output": str(world), "returncode": code,
                "argv": argv, "diagnostics": tail,
                "detail": "Actual compiler save and fresh nonempty artifact" if ok
                else "No verified new nonempty artifact; compiler output may be incomplete. Do not launch."}
    except (OSError, ValueError) as exc:
        emit(str(exc))
        return {"ok": False, "status": "blocked", "built": False,
                "error": str(exc), "returncode": None}


def _server_args(args):
    # The exact Robust parser consumes paired options. Do not allow a
    # trailing user option to absorb adapter arguments or override the
    # selected world, port, bind address, or private publication policy.
    checked = []
    i = 0
    while i < len(args):
        option = args[i]
        if option not in ("--config-file", "--mount-dir", "--mount-zip", "--loglevel", "--cvar"):
            raise ValueError(f"Unsupported OpenDream server argument: {option}")
        if i + 1 >= len(args) or args[i+1].startswith("--"):
            raise ValueError(f"Missing value for server argument: {option}")
        value = args[i+1]
        if option == "--cvar":
            key, eq, val = value.partition("=")
            if not eq or not key or key.lower() in _RESERVED:
                raise ValueError(f"Reserved or malformed OpenDream CVar: {key}")
        checked.extend((option, value))
        i += 2
    return checked


def _validated_port(value, name):
    try:
        if isinstance(value, bool) or not isinstance(value, (int, str)):
            raise ValueError
        result = int(value)
        if not 1 <= result <= 65535:
            raise ValueError
        return result
    except (TypeError, ValueError):
        raise ValueError(f"OpenDream {name} must be an integer from 1 through 65535") from None


def _endpoint(profile):
    port = _validated_port(_get(profile, "port", 1212), "port")
    raw_status_port = _get(profile, "status_port")
    status_port = port if raw_status_port in (None, "") else _validated_port(raw_status_port, "status_port")
    try:
        bind = str(ipaddress.ip_address(_get(profile, "bind") or "127.0.0.1"))
    except (TypeError, ValueError):
        raise ValueError("OpenDream bind must be one explicit IPv4 or IPv6 address") from None
    return bind, port, status_port


def command(profile):
    """Return (argv, cwd, env) for an explicit local runtime; do not start it."""
    root = _runtime(profile)
    entry = _entry(profile, root)
    args = _args(profile)
    world = _world(profile, root, entry, args)
    if entry.suffix == ".dll":
        if not _is_candidate(entry, "server"):
            raise ValueError(f"Not an OpenDream server assembly: {entry}")
        server = entry
    else:
        server = _find("server", root, _get(profile, "executable"))
    if server is None:
        raise FileNotFoundError("No local OpenDreamServer or OpenDream-packaged Robust.Server found; select its installed executable")
    bind, port, status_port = _endpoint(profile)
    # StatusHost defaults to wildcard if not set separately. Match the
    # explicit bind; IPv4 wildcard is used only on explicit 0.0.0.0.
    http_host = "*" if bind == "0.0.0.0" else f"[{bind}]" if ":" in bind else bind
    data = _resolve_path(_get(profile, "data") or str(root / "data"), root, "data directory", exists=False)
    if data.exists() and not data.is_dir():
        raise NotADirectoryError(f"Data directory is not a directory: {data}")
    argv = _launcher(server) + _server_args(args) + ["--data-dir", str(data)]
    for key, value in (("opendream.json_path", str(world)), ("net.port", str(port)),
                       ("net.bindto", bind), ("status.bind", f"{http_host}:{status_port}"),
                       ("hub.advertise", "false"), ("net.upnp", "false"),
                       ("opendream.topic_port", "0"), ("opendream.debug_adapter_launched", "0")):
        argv.extend(("--cvar", f"{key}={value}"))
    # OpenDream uses the compiled JSON's directory as its native content
    # resource root. Start from the actual packaged server folder so its
    # assemblies/config/resources are found. No filesystem mutation here.
    # Environment mapping is overrides only; the coordinator merges these
    # with its inherited execution environment without exposing it in plans.
    return argv, str(server.parent), {}


def status(profile):
    """Read the runtime's actual Robust GET /status player count, or None.

    The pinned StatusHost.Handlers.cs uses the native player manager's
    PlayerCount for the "players" field. A failed read is unknown, never 0.
    No redirect/proxy discovery, process counting, or guessing from a PID.
    """
    if _get(profile, "engine", "opendream") != "opendream":
        return None
    conn = None
    try:
        bind, _, status_port = _endpoint(profile)
        host = "127.0.0.1" if bind == "0.0.0.0" else "::1" if bind == "::" else bind
        conn = http.client.HTTPConnection(host, status_port, timeout=1.5)
        conn.request("GET", "/status", headers={"Accept": "application/json"})
        response = conn.getresponse()
        if response.status != 200:
            return None
        raw = response.read(65537)
        if len(raw) > 65536:
            return None
        info = json.loads(raw)
        if not isinstance(info, dict):
            return None
        count = info.get("players")
        if type(count) is not int or count < 0:
            return None
        result = {"players": count, "player_count": count, "source": "native /status",
                  "verified": True}
        if isinstance(info.get("name"), str):
            result["name"] = info["name"]
        return result
    except (OSError, ValueError, TypeError, UnicodeError, http.client.HTTPException):
        return None
    finally:
        if conn is not None:
            conn.close()
