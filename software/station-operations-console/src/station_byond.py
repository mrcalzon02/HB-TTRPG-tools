"""Native Linux SS13/BYOND adapter for the local station console.

No package installation, downloads, service creation, shell evaluation or
server launch occurs at import, detect(), or command(). The explicit build()
action invokes an existing local compiler or a recognized upstream build script.
Profile: engine="byond", runtime, entry (.dme or .dmb), port, optional bind,
executable (DreamDaemon), compiler (DreamMaker), args (DreamDaemon options),
data (native world/data folder), name. env returned from command() is overrides
only, not the entire process environment.

Source evidence:
- BYOND command-line DreamMaker on Linux: https://www.byond.com/docs/notes/516.html
- BYOND native hosting options: https://www.byond.com/docs/ref/info.html
  (startup proc; -port, -ip, -safe, -trusted, -params).
- /tg/ native Linux build: https://github.com/tgstation/tgstation/blob/master/tools/build/README.md
- /tg/ public status contract: https://github.com/tgstation/tgstation/blob/master/code/datums/world_topic.dm
  blob fa7f9963a8f883005aff36a613a526215b6540f5.
- BYOND Topic wire protocol: https://github.com/Cyberboss/Byond.TopicSender/blob/master/Byond.TopicSender/TopicClient.cs
  blob 49d0ae52a2227c4b77d2dfc4711fdf7005a839b2; response header
  e6aa994075db9c26430e54047de14a1e572a9de0 and response
  03548c82554a63099a3b9902e0dee572ea6fa927.
"""

from __future__ import annotations

import collections
import ipaddress
import json
import os
from pathlib import Path
import shlex
import shutil
import socket
import struct
import subprocess
import time
import urllib.parse


def _existing_executable(path):
    try:
        p = Path(path).expanduser().resolve(strict=True)
    except (ValueError, OSError, RuntimeError, TypeError):
        return None
    return p if p.is_file() and os.access(p, os.X_OK) else None


def _find(name):
    home = Path.home()
    paths = [shutil.which(name),
             home / "byond/bin" / name, home / ".local/byond/bin" / name,
             home / ".local/bin" / name, Path("/usr/local/byond/bin") / name,
             Path("/opt/byond/bin") / name, Path("/usr/local/bin") / name,
             Path("/usr/bin") / name]
    for candidate in paths:
        if candidate:
            p = _existing_executable(candidate)
            if p:
                return p
    return None


def detect() -> dict:
    """Find executables without executing them; presence is not qualification."""
    daemon = _find("DreamDaemon")
    maker = _find("DreamMaker")
    if daemon:
        maker = _existing_executable(daemon.parent / "DreamMaker") or maker
    return {
        "engine": "byond",
        "available": daemon is not None,
        "build_available": maker is not None,
        "DreamDaemon": str(daemon) if daemon else None,
        "DreamMaker": str(maker) if maker else None,
        "daemon": str(daemon) if daemon else None,
        "compiler": str(maker) if maker else None,
        "message": ("Local executables found; BYOND version, libraries and game compatibility not yet verified."
                    if daemon and maker else
                    "DreamDaemon or DreamMaker is missing. Install/select a compatible native BYOND toolchain; no installation attempted."),
        "status_protocol": "optional native SS13 public BYOND Topic status",
        "data_note": "The game controls its native data directory; BYOND has no universal --data-dir switch.",
        "security_note": "Safe mode is default. Explicit -trusted allows game's ordinary-user file and shell access.",
    }


def _runtime(profile):
    if profile.get("engine", "byond") != "byond":
        raise ValueError("Profile engine is not BYOND.")
    raw = profile.get("runtime")
    if not isinstance(raw, str) or not raw.strip():
        raise ValueError("Choose the local BYOND project runtime directory.")
    try:
        root = Path(raw).expanduser().resolve(strict=True)
    except (OSError, ValueError, RuntimeError) as exc:
        raise ValueError("BYOND runtime directory does not exist.") from exc
    if not root.is_dir():
        raise ValueError("BYOND runtime must be a directory.")
    return root


def _inside(root, raw, label, exists=False):
    if not isinstance(raw, (str, Path)) or not str(raw).strip():
        raise ValueError("Choose the " + label + ".")
    p = Path(raw).expanduser()
    if not p.is_absolute():
        p = root / p
    try:
        p = p.resolve(strict=exists)
        p.relative_to(root)
    except (OSError, ValueError, RuntimeError) as exc:
        raise ValueError(label + " must stay inside the selected runtime.") from exc
    return p


def _entries(profile, for_build=False):
    root = _runtime(profile)
    entry = _inside(root, profile.get("entry"), "BYOND .dme or .dmb entry")
    if entry.suffix.lower() not in (".dme", ".dmb"):
        raise ValueError("BYOND entry must be an explicitly selected .dme or .dmb file.")
    dme = _inside(root, entry if entry.suffix.lower() == ".dme" else entry.with_suffix(".dme"),
                  "DreamMaker source")
    dmb = _inside(root, entry if entry.suffix.lower() == ".dmb" else entry.with_suffix(".dmb"),
                  "DreamDaemon world")
    if for_build:
        if not dme.is_file():
            raise ValueError("No source .dme exists for that world. Imported .dmb-only deployments cannot be rebuilt.")
        if dmb.exists() and not dmb.is_file():
            raise ValueError("Expected .dmb output is not a file.")
    else:
        if not dmb.is_file() or dmb.stat().st_size <= 0:
            raise ValueError("Compiled .dmb world missing or empty. Build its .dme or select an installed .dmb.")
    # BYOND runs with the DMB's native world directory; SS13 forks commonly
    # use data/ and config/ relative to it. Never imply arbitrary data relocation.
    expected = _inside(root, dmb.parent / "data", "native world/data directory")
    configured = profile.get("data")
    if configured not in (None, ""):
        actual = _inside(root, configured, "profile data directory")
        if actual != expected:
            raise ValueError("BYOND uses the selected world's own data/ directory. "
                             "For separate saves, choose a separate runtime/world folder, or use your fork's documented configuration.")
    if expected.exists() and not expected.is_dir():
        raise ValueError("Native world/data is not a directory.")
    return root, dme, dmb


def _tool(profile, root, field, default):
    raw = profile.get(field)
    if raw in (None, ""):
        return _find(default)
    if not isinstance(raw, str):
        raise ValueError("Invalid " + default + " executable setting.")
    # An explicit local executable is permitted. Bare names are PATH-resolved;
    # paths relative to a runtime cannot escape its directory.
    p = Path(raw).expanduser()
    if p.is_absolute():
        candidate = p
    elif "/" in raw or raw.startswith("."):
        candidate = _inside(root, p, default + " executable")
    else:
        candidate = shutil.which(raw)
    exe = _existing_executable(candidate) if candidate else None
    if not exe:
        raise ValueError("Selected " + default + " is not an executable file: " + raw)
    return exe


def _daemon(profile, root):
    daemon = _tool(profile, root, "executable", "DreamDaemon")
    if daemon is None:
        raise ValueError("DreamDaemon not found. Select an installed native BYOND executable.")
    return daemon


def _maker(profile, root):
    if profile.get("compiler"):
        return _tool(profile, root, "compiler", "DreamMaker")
    if profile.get("executable"):
        daemon = _daemon(profile, root)
        maker = _existing_executable(daemon.parent / "DreamMaker")
        if not maker:
            raise ValueError("DreamMaker not found beside the selected DreamDaemon. "
                             "Specify the compatible compiler explicitly.")
        return maker
    daemon = _find("DreamDaemon")
    return (_existing_executable(daemon.parent / "DreamMaker") if daemon else None) or _find("DreamMaker")


def _overrides(executable):
    """Only paths needed by the selected local tool; no credentials exported."""
    bindir = executable.parent
    dirs = [str(bindir)]
    bun = Path.home() / ".bun/bin"
    if _existing_executable(bun / "bun"):
        dirs.append(str(bun))
    dirs.extend(p for p in os.environ.get("PATH", os.defpath).split(os.pathsep) if p)
    result = {"PATH": os.pathsep.join(dict.fromkeys(dirs))}
    libdirs = [p.resolve() for p in (bindir, bindir.parent / "lib")
               if (p / "libbyond.so").is_file()]
    if libdirs:
        values = [str(p) for p in libdirs]
        values.extend(p for p in os.environ.get("LD_LIBRARY_PATH", "").split(os.pathsep) if p)
        result["LD_LIBRARY_PATH"] = os.pathsep.join(dict.fromkeys(values))
    return result


def _port(profile):
    value = profile.get("port")
    if isinstance(value, bool):
        raise ValueError("Choose a valid BYOND TCP port (1024-65535).")
    try:
        port = int(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError("Choose a valid BYOND TCP port (1024-65535).") from exc
    if str(value).strip() != str(port) or not 1024 <= port <= 65535:
        raise ValueError("Choose a valid BYOND TCP port (1024-65535).")
    return port


def _bind(profile):
    value = profile.get("bind") or "127.0.0.1"
    try:
        return str(ipaddress.IPv4Address(value))
    except (TypeError, ValueError) as exc:
        raise ValueError("BYOND bind address must be a numeric IPv4 address.") from exc


_FLAGS = {"-once", "-quiet", "-nologdates", "-verbose", "-webclient", "-nowebclient"}
_SECURITY = {"-safe", "-ultrasafe", "-trusted"}


def _extra_options(profile):
    # Strictly native options with verified semantics. Managed port, bind,
    # world path, data scope, privilege and service process cannot be overridden.
    raw = profile.get("args") or ""
    if not isinstance(raw, str):
        raise ValueError("BYOND extra arguments must be a quoted string.")
    try:
        words = shlex.split(raw, posix=True)
    except ValueError as exc:
        raise ValueError("Invalid quoting in BYOND arguments.") from exc
    security = "-safe"
    chosen_security = False
    opts = []
    i = 0
    while i < len(words):
        option = words[i]
        if option in _SECURITY:
            if chosen_security:
                raise ValueError("Select only one BYOND security mode.")
            security, chosen_security = option, True
        elif option in _FLAGS:
            opts.append(option)
        elif option == "-params":
            i += 1
            if i >= len(words) or not words[i] or words[i].startswith("-") or "\x00" in words[i]:
                raise ValueError("-params needs one quoted BYOND world parameter string.")
            opts.extend(("-params", words[i]))
        else:
            raise ValueError("Unsupported or manager-controlled DreamDaemon argument: " + option)
        i += 1
    return security, opts


def command(profile) -> tuple[list[str], str, dict[str, str]]:
    """Construct an actual DreamDaemon command; never starts it."""
    root, dme, dmb = _entries(profile)
    daemon = _daemon(profile, root)
    port, bind = _port(profile), _bind(profile)
    security, extra = _extra_options(profile)
    argv = [str(daemon), str(dmb), str(port), security]
    if bind != "0.0.0.0":
        argv.extend(("-ip", bind))
    # Explicit wildcard selection uses the engine's normal interface behavior.
    argv.extend(extra)
    return argv, str(dmb.parent), _overrides(daemon)


def _notify(emit, line):
    try:
        emit(line)
    except Exception:
        # Output remains retained in the returned result even if a UI callback fails.
        pass


def _build_tool(root, dme, maker, env):
    # /tg/ and matching local fork layouts advertise the native build wrapper.
    # Don't run an arbitrary script from some unrelated selected .dme basename.
    candidate = root / "tools/build/build.sh"
    if dme == root / "tgstation.dme" and candidate.is_file():
        script = _inside(root, candidate, "/tg/ Linux build wrapper", exists=True)
        if not os.access(script, os.X_OK):
            raise ValueError("Local /tg/ build.sh is not executable. Use an intact source checkout.")
        bootstrap = root / "tools/bootstrap/javascript.sh"
        if bootstrap.is_file():
            bootstrap = _inside(root, bootstrap, "/tg/ JavaScript bootstrap", exists=True)
            if bootstrap.stat().st_size > 65536:
                raise ValueError("Unexpected /tg/ JavaScript bootstrap size; review the local source.")
            code = bootstrap.read_text(errors="replace")
            uses_bun = "BUN_VERSION" in code or "exec bun " in code or "command -v bun" in code
            dependency = "bun" if uses_bun else "node"
        else:
            dependency = "node"
        # The current upstream bootstrap attempts to install Bun if absent.
        # Require the appropriate local runtime before calling the wrapper.
        if not shutil.which(dependency, path=env["PATH"]):
            raise ValueError("This /tg/ build wrapper needs local " + dependency + ". No automatic installation attempted.")

        argv = [str(script)]
        versions = root / "tools/build/dm_versions.json"
        if versions.is_file():
            versions = _inside(root, versions, "/tg/ named compiler versions", exists=True)
            if versions.stat().st_size > 1024 * 1024:
                raise ValueError("Unexpected dm_versions.json size.")
            rows = json.loads(versions.read_text())
            if not isinstance(rows, list):
                raise ValueError("Invalid /tg/ dm_versions.json.")
            matching = []
            defaults = []
            for row in rows:
                if not isinstance(row, dict) or not isinstance(row.get("path"), str):
                    raise ValueError("Invalid named BYOND compiler entry.")
                path = Path(row["path"]).expanduser()
                if not path.is_absolute():
                    path = root / path
                resolved = _existing_executable(path)
                if row.get("default") is True:
                    defaults.append(resolved)
                if resolved == maker and isinstance(row.get("name"), str) and row["name"]:
                    matching.append(row["name"])
            if matching:
                # Upstream explicitly documents this flag for named versions.
                argv.append("--dm-version=" + matching[0])
            elif defaults:
                raise ValueError("The /tg/ repository has a default named compiler other than the selected DreamMaker. "
                                 "Select the matching BYOND version or review dm_versions.json first.")
        return argv, root, "/tg/ native Linux build wrapper"
    return [str(maker), dme.name], dme.parent, "native DreamMaker"


def build(profile, emit=print) -> dict:
    """Explicit local .dme build only; does not start or stop any service.

    The selected fork's own build wrapper may perform its documented project
    dependency work. The adapter itself never acquires BYOND or installs tools.
    """
    tail = collections.deque(maxlen=120)
    rc = None
    try:
        root, dme, dmb = _entries(profile, for_build=True)
        maker = _maker(profile, root)
        if maker is None:
            raise ValueError("DreamMaker not found. Select an existing native BYOND compiler.")
        env = _overrides(maker)
        argv, cwd, method = _build_tool(root, dme, maker, env)
        _notify(emit, "Building using " + method + ": " + shlex.join(argv))
        # Output is live and bounded in the result. No shell evaluation.
        with subprocess.Popen(argv, cwd=cwd, env={**os.environ, **env},
                              stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, text=True, errors="replace",
                              bufsize=1, shell=False) as process:
            for line in process.stdout:
                line = line.rstrip("\r\n")
                tail.append(line[-4096:])
                _notify(emit, line)
            rc = process.wait()
        if rc != 0:
            raise RuntimeError(method + " failed with exit code " + str(rc) +
                               ". Check the build log; any previous compiled world was not deleted by this adapter.")
        output = _inside(root, dmb, "compiled .dmb", exists=True)
        if not output.is_file() or output.stat().st_size <= 0:
            raise RuntimeError(method + " reported success but produced no nonempty selected .dmb.")
        _notify(emit, "Build complete: " + str(output))
        return {"ok": True, "success": True, "output": str(output), "entry": str(output),
                "returncode": rc, "method": method, "log": list(tail),
                "message": "Local BYOND build completed; no server started."}
    except (ValueError, RuntimeError, OSError, TypeError, subprocess.SubprocessError) as exc:
        _notify(emit, "BYOND build failed: " + str(exc))
        return {"ok": False, "success": False, "error": str(exc), "message": str(exc),
                "log": list(tail), "returncode": rc}


def _recv_exact(sock, length, deadline):
    data = bytearray()
    while len(data) < length:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError("BYOND status deadline expired")
        sock.settimeout(remaining)
        piece = sock.recv(length - len(data))
        if not piece:
            raise OSError("BYOND status packet ended early")
        data.extend(piece)
    return bytes(data)


def _decode_status(payload):
    """Decode only actual native status text packets, not arbitrary listener replies."""
    # TopicResponse string tag is 0x06; float 0x2a is not a status response.
    if len(payload) < 3 or payload[0] != 0x06 or payload[-1] != 0:
        return None
    body = payload[1:].rstrip(b"\0")
    if not body or b"\0" in body:
        return None
    try:
        text = body.decode("utf-8")
        if text.lstrip().startswith("{"):
            record = json.loads(text)
            if not isinstance(record, dict):
                return None
        else:
            # Older SS13 forks return list2params query strings.
            pairs = urllib.parse.parse_qs(text, keep_blank_values=True, max_num_fields=200)
            if any(len(values) != 1 for values in pairs.values()):
                return None
            record = {key: values[0] for key, values in pairs.items()}
    except (ValueError, UnicodeError):
        return None

    def count(value):
        if isinstance(value, bool):
            return None
        if isinstance(value, int):
            return value if 0 <= value <= 100000 else None
        if isinstance(value, str) and value.isascii() and value.isdecimal() and len(value) <= 6:
            n = int(value)
            return n if n <= 100000 else None
        return None

    def label(value):
        return value[:200] if isinstance(value, str) and value.strip() else None

    players = count(record.get("players"))
    if players is None or "error" in record:
        return None
    return {"source": "byond-topic-status", "players": players,
            "name": label(record.get("server_name") or record.get("name")),
            "map": label(record.get("map_name") or record.get("map")),
            "gamestate": count(record.get("gamestate")) if isinstance(record.get("gamestate"), int) else label(record.get("gamestate")),
            "soft_max_players": count(record.get("soft_popcap")),
            "popcap": count(record.get("popcap"))}


def status(profile) -> dict | None:
    """Read one local public BYOND status query; unsupported/invalid => None.

    This is not a general query client, and sends no login keys or mutation
    requests. Actual player count is taken only from a valid public status payload.
    """
    try:
        host, port = _bind(profile), _port(profile)
        if host == "0.0.0.0":
            host = "127.0.0.1"
        # Refuse arbitrary external destinations; exact numeric address must be
        # assignable on the local Hub before polling the managed instance.
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as local:
            local.bind((host, 0))
        query = b"?status&format=json"
        content = b"\x00" * 5 + query + b"\x00"
        request = b"\x00\x83" + struct.pack(">H", len(content)) + content
        deadline = time.monotonic() + 1.2
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(max(0.01, deadline - time.monotonic()))
            sock.connect((host, port))
            sock.settimeout(max(0.01, deadline - time.monotonic()))
            sock.sendall(request)
            header = _recv_exact(sock, 4, deadline)
            if header[:2] != b"\x00\x83":
                return None
            length = struct.unpack(">H", header[2:])[0]
            if not 3 <= length <= 65531:
                return None
            return _decode_status(_recv_exact(sock, length, deadline))
    except (ValueError, OSError, TypeError, TimeoutError):
        return None
