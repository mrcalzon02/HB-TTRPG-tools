"""Read-only Station Operations Console profile capability diagnostics.

Pinned review: HB-TTRPG-tools d37d0a06f279ad46bca05e976b4c0a9fe46fbf64,
src/__main__.py, station_byond.py, station_maps.py and station_live.py;
OpenDream adapter 0e097a67b249be53efb2060d0d999858369569dd. This is a local
path/command-planning diagnostic, not installation, compilation, runtime
qualification or a listener probe. Never invoke SS14's config-writing
ss14_command() from this module. Public engine adapters for BYOND/OpenDream
only construct argv; their native build/status operations are not called.
"""
from __future__ import annotations

import ipaddress
import os
from pathlib import Path
import re
import shlex
import shutil
import tomllib

import station_byond
import station_opendream
import station_maps

_FIELDS = ("map", "preset", "auth", "whitelist", "advertise", "persistence",
           "autosave", "pause", "rotation", "connect")
_GAME_CVARS = {"persistence": "usepersistence", "autosave": "autosaveenabled",
               "pause": "auto_pause_empty", "rotation": "map_rotation"}
_ENGINE = {
    "ss14": {"label": "Space Station 14", "transport": "udp",
             "status": "Robust HTTP /status on configured TCP status port",
             "map": "native gameMap prototype; static Resources map preview",
             "data": "native --data-dir", "live": "requires matching in-game native feed",
             "features": {**{k: "managed native config" for k in ("auth","whitelist","advertise","connect")},
                          "map": "native gameMap ID", "preset": "native game preset ID",
                          **{k: "fork-dependent game CVar" for k in _GAME_CVARS}}},
    "byond": {"label": "BYOND / SS13", "transport": "tcp",
              "status": "optional fork-supported BYOND Topic on the game port",
              "map": "DMM source preview only; runtime map choice is game-specific",
              "data": "native DMB world directory/data", "live": "requires explicit DM feed integration (BYOND 515+)",
              "features": {k: "game-specific; not mapped by the generic adapter" for k in _FIELDS}},
    "opendream": {"label": "OpenDream / SS13", "transport": "udp",
                  "status": "Robust HTTP /status on configured TCP status port",
                  "map": "compiled DM world; DMM source preview only",
                  "data": "Robust --data-dir separate from DM resource root",
                  "live": "requires explicit DM feed integration",
                  "features": {**{k: "game-specific; not mapped by the generic adapter" for k in _FIELDS},
                               "advertise": "generic adapter forces off"}},
}
_BINARY_NAMES = {"Content.Server", "Content.Server.dll", "Robust.Server", "Robust.Server.dll"}


def _path(value, base=None):
    if not isinstance(value, (str, Path)) or not str(value).strip():
        raise ValueError("Missing local path")
    p = Path(value).expanduser()
    if not p.is_absolute() and base is not None:
        p = base / p
    return p.resolve()


def _inside(path, root):
    if not path.is_relative_to(root):
        raise ValueError("Entry must stay inside the selected runtime")
    return path


def _file(p):
    return p is not None and p.is_file()


def _executable(p):
    return _file(p) and os.access(p, os.X_OK)


def _nonempty(p):
    return _file(p) and p.stat().st_size > 0


def _port(value):
    if isinstance(value, bool) or not isinstance(value, (int, str)):
        raise ValueError("Ports must be integers from 1024 through 65535")
    p = int(value)
    if not 1024 <= p <= 65535:
        raise ValueError("Ports must be integers from 1024 through 65535")
    return p


def _finding(out, code, severity, message, scope):
    out["findings"].append({"code": code, "severity": severity,
                            "message": message, "scope": scope})


def _phase(out, name, state, message, **details):
    out[name] = {"state": state, "message": message, **details}


def _tools(out, compiler=None, server=None, dotnet=None):
    out["tools"] = {"compiler": str(compiler) if compiler else None,
                    "server": str(server) if server else None,
                    "dotnet": str(dotnet) if dotnet else None}


def _binary_state(out, artifact, source=None):
    out["artifact"] = str(artifact) if artifact else None
    out["artifact_present"] = _nonempty(artifact)
    out["source_entry"] = str(source) if source else None
    if source and _file(source) and _nonempty(artifact):
        if source.stat().st_mtime_ns > artifact.stat().st_mtime_ns:
            _finding(out, "entry_newer", "warning",
                     "The selected source entry is newer than the compiled world. Rebuild before starting; dependency freshness is not inferred.",
                     "build")


def _ss14(profile, root, data, out):
    # Mirrors the pinned pure part of ss14_layout(). Do not import/call
    # __main__.ss14_command(): it creates logs and writes generated TOML.
    src = _inside((root / "source").resolve(), root) if (root / "source").is_dir() else root
    candidates = []
    explicit = None
    if profile.get("entry"):
        explicit = _inside(_path(profile["entry"], root), root)
        candidates.append(explicit)
    for sub in ("bin/Content.Server", "Content.Server/bin/Release/net10.0",
                "Content.Server/bin/Debug/net10.0", ""):
        candidates.extend(src/sub/name for name in ("Content.Server","Content.Server.dll","Robust.Server","Robust.Server.dll"))
    candidates.extend(root/name for name in ("Content.Server","Content.Server.dll","Robust.Server","Robust.Server.dll"))
    entry = None
    for p in candidates:
        actual = p.resolve()
        if not actual.is_relative_to(root):
            continue
        if actual.is_file() and (actual.suffix == ".dll" or os.access(actual, os.X_OK)):
            entry = actual
            break
    explicit_dotnet = _path(profile["executable"]) if profile.get("executable") else root/"sdk/dotnet"
    dotnet = explicit_dotnet if _executable(explicit_dotnet) else shutil.which("dotnet")
    if entry and entry.suffix == ".dll" and not dotnet and _executable(entry.with_suffix("")):
        entry = entry.with_suffix("")
    projects = [src/"Content.Server/Content.Server.csproj", src/"Content.Client/Content.Client.csproj"]
    project_source = projects[0] if all(_file(x) for x in projects) else None
    _binary_state(out, entry)
    out["source_entry"] = str(project_source) if project_source else None
    _tools(out, dotnet if project_source else None, entry, dotnet)
    if explicit and entry != explicit:
        _finding(out,"ss14_entry_fallback","warning","The explicitly selected server entry was unavailable; the adapter found a fallback candidate." if entry else "The explicitly selected server entry was unavailable and no fallback was found.","start")
    if project_source and dotnet:
        _phase(out,"build","candidate","Server and client project files plus dotnet are present; SDK compatibility and native build are unverified.")
    elif project_source:
        _phase(out,"build","blocked","Source is present, but the local dotnet SDK executable is not available.")
    else:
        _phase(out,"build","not_applicable","No complete server/client source checkout was identified; imported prebuilt packages need no compile.")
    if not _nonempty(entry):
        _phase(out,"start","blocked","No nonempty native SS14 server entry was identified.")
    elif entry.suffix == ".dll" and not dotnet:
        _phase(out,"start","blocked","The selected DLL needs a local dotnet runtime.")
    elif entry.name not in _BINARY_NAMES:
        _phase(out,"start","unknown","Explicit executable exists, but its SS14 compatibility is not established.")
    else:
        _phase(out,"start","candidate","Native server entry and required launcher files are present; actual runtime and listeners are unverified.",entry=str(entry))
    config = next((p for p in (root/"server_config.toml",src/"server_config.toml",src/"bin/Content.Server/server_config.toml")
                   if p.is_file() and p.resolve().is_relative_to(root)),None)
    out["config_file"] = str(config) if config else None
    raw = {}
    if config:
        try:
            if config.stat().st_size > 2*1024*1024:
                raise ValueError("configuration exceeds bounded read")
            with config.open("rb") as f:
                raw = tomllib.load(f)
        except (ValueError,OSError):
            _finding(out,"ss14_config_invalid","error","The selected native server_config.toml cannot be read as bounded TOML.","start")
            _phase(out,"start","blocked","Native configuration is unreadable or malformed.")
            raw = {}
    db = raw.get("database", {})
    if isinstance(db,dict) and db.get("engine")=="sqlite" and Path(str(db.get("sqlite_dbpath","db.sqlite"))).is_absolute() and data != root/"data":
        _finding(out,"ss14_shared_database","error","The native configuration uses an absolute SQLite database path; another data directory would not isolate that database.","start")
        _phase(out,"start","blocked","The configured absolute database path is shared.")
    game = raw.get("game",{})
    if not isinstance(game,dict):
        game = {}
    for field,key in _GAME_CVARS.items():
        if profile.get(field) and key not in game:
            _finding(out,"ss14_fork_cvar_"+field,"warning",f"{field} maps to game.{key}, but this CVar is not present in the inspected base configuration; support is not verified.","config")
    if profile.get("preset"):
        _finding(out,"ss14_preset_unverified","info","Preset ID is sent to game.defaultpreset; existence is not proven by the base configuration.","config")
    if profile.get("args"):
        _finding(out,"ss14_args_configured","info","Extra startup arguments are requests, subject to the core's managed-path, network and protected CVar override guards. Actual accepted arguments are unverified.","config")
    if profile.get("map"):
        try:
            items = station_maps.catalog(profile)
            match = next((m for m in items if m.get("id")==profile["map"] and m.get("selectable") is True),None)
            out["map_selection_state"] = "observed_gameMap_id" if match else "unverified"
            if not match:
                _finding(out,"ss14_map_unverified","warning","No matching selectable native gameMap prototype was found in the readable Resources catalogue.","config")
        except (OSError,ValueError):
            out["map_selection_state"] = "unknown"
            _finding(out,"ss14_map_unknown","warning","The native map catalogue could not establish this map ID; packaged resources may not be unpacked.","config")
    else:
        out["map_selection_state"] = "native_default"
    out["resource_root"] = str(src/"Resources") if (src/"Resources").is_dir() else None
    out["telemetry_hook"] = "console requests opt-in environment; a server must implement the matching native exporter"


def _byond(profile, root, data, out):
    entry = _inside(_path(profile.get("entry"),root),root)
    if entry.suffix.lower() not in (".dme",".dmb"):
        raise ValueError("Select a BYOND .dme source or .dmb compiled world")
    source = _inside(entry if entry.suffix.lower()==".dme" else entry.with_suffix(".dme"),root)
    artifact = _inside(entry if entry.suffix.lower()==".dmb" else entry.with_suffix(".dmb"),root)
    _binary_state(out,artifact,source if source.is_file() else None)
    out["resource_root"] = str(artifact.parent)
    native_data = _inside((artifact.parent/"data").resolve(),root)
    if data != native_data:
        _finding(out,"byond_data_mismatch","error",
                 "The BYOND adapter requires the selected DMB world's native data/ folder; a separate profile data path does not relocate game saves.","start")
    maker=daemon=None
    try:
        maker=station_byond._maker(profile,root)
    except ValueError as exc:
        _finding(out,"byond_compiler","warning",str(exc),"build")
    try:
        daemon=station_byond._daemon(profile,root)
    except ValueError as exc:
        _finding(out,"byond_daemon","error",str(exc),"start")
    _tools(out,maker,daemon)
    try:
        station_byond._entries(profile,for_build=True)
        _phase(out,"build","candidate" if maker else "blocked",
               "Source and native compiler candidate are present; toolchain/fork build compatibility is unverified." if maker else "DreamMaker was not found.")
    except ValueError as exc:
        _phase(out,"build","not_applicable" if not source.is_file() and artifact.is_file() else "blocked",str(exc))
    try:
        station_byond.command(profile)
        _phase(out,"start","candidate","Native DreamDaemon argv can be planned; actual runtime and listeners are unverified.")
    except (ValueError,OSError) as exc:
        _phase(out,"start","blocked",str(exc))
    try:
        safety,_=station_byond._extra_options(profile)
        if safety=="-ultrasafe":
            _finding(out,"byond_telemetry_io","warning","Ultra-safe mode disallows native file access; the optional telemetry exporter requires a compatible file policy.","live")
        elif safety=="-trusted":
            _finding(out,"byond_trusted","warning","Trusted mode allows the selected game ordinary-user file/shell access; only use trusted reviewed game code.","config")
    except ValueError:
        pass
    out["telemetry_hook"]="explicit per-game DM include/call required; no auto-injection"


def _opendream(profile,root,data,out):
    entry=station_opendream._entry(profile,root)
    # Pure validation of exactly the same explicit compiled-world resolver.
    args=station_opendream._args(profile)
    artifact=station_opendream._world(profile,root,entry,args,allow_missing=(entry.suffix==".dme"))
    source=entry if entry.suffix==".dme" else artifact.with_suffix(".dme")
    _binary_state(out,artifact,source if source.is_file() else None)
    out["resource_root"]=str(artifact.parent)
    out["dm_exporter_data_note"]="DM file paths resolve from the compiled JSON directory, not the Robust --data-dir. Pass the selected data path explicitly to the game exporter."
    try:
        out["dm_exporter_relative_path"]=data.relative_to(artifact.parent).as_posix()
    except ValueError:
        out["dm_exporter_relative_path"]=None
        _finding(out,"opendream_data_distinction","info","Console data is outside the DM JSON resource root; the explicit game exporter must write to that approved path.","live")
    compiler=server=None
    try:
        compiler=station_opendream._find("compiler",root,profile.get("compiler") or profile.get("executable"))
    except (ValueError,OSError) as exc:
        _finding(out,"opendream_compiler","warning",str(exc),"build")
    try:
        server=entry if entry.suffix==".dll" else station_opendream._find("server",root,profile.get("executable"))
    except (ValueError,OSError) as exc:
        _finding(out,"opendream_server","error",str(exc),"start")
    dotnet=shutil.which("dotnet")
    _tools(out,compiler,server,dotnet)
    if entry.suffix==".dme":
        if compiler and (compiler.suffix.lower()!=".dll" or dotnet):
            _phase(out,"build","candidate","DME and native DMCompiler candidate are present; actual compilation and .NET compatibility are unverified.")
        else:
            _phase(out,"build","blocked","No usable local DMCompiler/required dotnet executable was found.")
    else:
        _phase(out,"build","not_applicable","Selected entry names a precompiled JSON world/host; select the .dme entry to rebuild.")
        if source.is_file():
            out["alternate_source_entry"]=str(source)
    try:
        station_opendream.command(profile)
        _phase(out,"start","candidate","OpenDream native argv can be planned; actual runtime and listeners are unverified.")
    except (ValueError,OSError) as exc:
        _phase(out,"start","blocked",str(exc))
    out["telemetry_hook"]="explicit per-game DM include/call required; no auto-injection"


# Native facilities are guidance only. No arbitrary remote console or admin
# credential access is implemented here. Evidence links identify the upstream
# reference rather than claiming any selected local fork has the same revision.
_SS14_ADMIN = "https://docs.spacestation14.com/en/community/admin/admin-tooling.html"
_SS14_CONSOLE = "https://docs.spacestation14.com/en/general-development/tips/debugging-tools.html"
_TG_GUIDE = "https://github.com/tgstation/tgstation/blob/master/.github/guides/RUNNING_A_SERVER.md"
_TG_CONFIG = "https://github.com/tgstation/tgstation/blob/master/config/config.txt"
_TG_DEPS = "https://github.com/tgstation/tgstation/blob/master/dependencies.sh"
_BYOND_515 = "https://www.byond.com/docs/notes/515.html"
_OD_PID = "https://github.com/OpenDreamProject/OpenDream/blob/15761a85e0a32943d79dd54337500de99b1e6ccc/OpenDreamRuntime/Objects/Types/DreamObjectWorld.cs"


def _facility(label, availability, detail, source=None):
    return {"label":label,"availability":availability,"detail":detail,
            "source":source,"console_executable":False}


def _exists_inside(root, relative):
    if root is None:
        return False
    try:
        candidate=(root/relative)
        return candidate.resolve().is_relative_to(root) and candidate.is_file()
    except (OSError,RuntimeError):
        return False


def _facilities(engine, root, profile):
    rows={}
    files={}
    if engine=="ss14":
        rows["round"]=_facility("Round controls","upstream_fork_unverified",
            "Authorized in-game administrator UI offers start/end/restart. restartroundnow is a native console command; this console does not send it.",_SS14_CONSOLE)
        rows["map"]=_facility("Map selection","profile_startup_only",
            "Native gameMap identifiers and supplied map/preset CVars are startup requests. In-game map/round changes require authorized native controls; this is not a live map switch.",_SS14_ADMIN)
        rows["players"]=_facility("Player administration","upstream_fork_unverified",
            "Native Admin UI and player overlay are permission checked by the running game. Live map telemetry is a separate read-only feed.",_SS14_ADMIN)
        rows["access_control"]=_facility("Native authentication and whitelist","profile_startup_only",
            "Auth and whitelist startup values are not proof of effective access rules or an administrator session. Native administrator permissions remain game-owned.",_SS14_ADMIN)
        rows["config"]=_facility("Native settings","profile_startup_only",
            "Use stopped-instance native configuration through the console, or the game's own authorized CVar interface. list/help enumerate commands actually registered in the game.",_SS14_CONSOLE)
    else:
        candidates=("config/config.txt","config/admins.txt","config/admin_ranks.txt",
                    "config/maps.txt","dependencies.sh",".github/guides/RUNNING_A_SERVER.md")
        files={r:_exists_inside(root,r) for r in candidates}
        tg_layout=all(files[x] for x in ("config/config.txt","config/maps.txt","config/admins.txt","config/admin_ranks.txt"))
        # Layout alone cannot establish provenance or a compiled game's verb
        # availability, especially when running the same source in OpenDream.
        qualifier="Observed compatible file layout, but fork identity and running verbs are unverified. " if tg_layout else "No matching full /tg/-style configuration layout observed. "
        rows["round"]=_facility("Round controls","fork_specific_unverified",
            qualifier+"Use the selected game's authorized in-game management interface. BYOND/OpenDream engines do not define SS13 round verbs.",_TG_GUIDE)
        rows["map"]=_facility("Map rotation","fork_specific_unverified",
            qualifier+"For /tg/-style games the project documents map rotation in config/config.txt and config/maps.txt. DMM previews are not a live map switch.",_TG_CONFIG)
        rows["players"]=_facility("Player administration","fork_specific_unverified",
            "Use the selected game's native admin interface. Engine status/count, if available, is not an authorized player management channel.",_TG_GUIDE)
        rows["access_control"]=_facility("Native access and operator roles",
            "candidate_files_only" if tg_layout else "fork_specific_unverified",
            qualifier+"The /tg/ guide documents config/admins.txt and config/admin_ranks.txt. Only path presence is inspected; no role contents, credentials, bans or permissions are opened.",_TG_GUIDE)
        rows["config"]=_facility("Native settings","fork_specific_unverified",
            qualifier+"The /tg/ guide documents configuration files and separately maintained persistent data. Generic adapters do not edit them or infer authentication.",_TG_GUIDE)
        if engine=="opendream":
            rows["config"]["detail"]+=" Robust engine CVars and the compiled game's own configuration are distinct."
        files["tg_style_layout_candidate"]=tg_layout
    return {"facilities":rows,"local_config_paths_present":files,
            "generic_admin_channel":False,"effective_access_verified":False,
            "native_game_commands_verified":False,
            "engine_version":{"state":"unknown","value":None,
                "detail":"Executable presence and upstream requirements do not establish installed or running version; no version subprocess was executed."},
            "version_reference":_TG_DEPS if engine!="ss14" else _SS14_CONSOLE}


def _observed_pid(o):
    pid=o.get("pid")
    if o.get("ambiguous") is True or o.get("running") is not True or type(pid) is not int or pid<=0:
        return None
    # The core's info() supplies PID identity, but bare PID or port-busy fields
    # alone don't prove tracked same-process observation. New observation
    # producers can explicitly establish identity and PID-owned listeners.
    return pid if o.get("process_identity_verified") is True else None


def _health(observed):
    o=observed if isinstance(observed,dict) else {}
    pid=_observed_pid(o)
    listeners=o.get("owned_listeners") or {}
    if not isinstance(listeners,dict) or listeners.get("pid")!=pid:
        listeners={}
    def observed_port(key):
        value=listeners.get(key)
        return value if pid and type(value) is int and 1024<=value<=65535 else None
    game=observed_port("game_port")
    status_port=observed_port("status_port")
    bind=None
    if game and listeners.get("bind"):
        try:
            bind=str(ipaddress.IPv4Address(listeners["bind"]))
        except (ValueError,TypeError):
            pass
    status=o.get("status")
    status_verified=bool(pid and status_port and o.get("status_pid")==pid and
                         isinstance(status,dict) and status.get("verified") is True)
    players=None
    if status_verified:
        n=status.get("players", status.get("player_count"))
        if type(n) is int and n>=0:
            players=n
    version=o.get("engine_version")
    version_verified=bool(pid and isinstance(version,dict) and version.get("pid")==pid
                          and version.get("verified") is True and
                          isinstance(version.get("value"),str) and 0<len(version["value"])<=96
                          and not any(ord(c)<32 for c in version["value"]))
    return {"state":"observed_process" if pid else "unverified","pid":pid,
            "process_verified":bool(pid),"bind_verified":bool(game and bind),
            "status_verified":status_verified,"game_port":game,"status_port":status_port,
            "bind":bind,"player_count":players,"engine_version":version["value"] if version_verified else None,
            "engine_version_verified":version_verified,
            "detail":"Only supplied same-process identity, PID-owned listener and status evidence is accepted. Configured ports and occupied ports do not prove ownership."}


def _access_adapter(engine,data,observed):
    if engine!="ss14":
        return {"availability":"fork_specific_unverified","protocol":None,
                "ready_file_present":False,"runtime_verified":False}
    # Path presence only; do not open request/response/ready files here.
    ready=data/".station-console-admin/station-console-access-ready.json"
    present=ready.is_file() and not ready.is_symlink() and not ready.parent.is_symlink()
    o=observed if isinstance(observed,dict) else {}
    pid=_observed_pid(o)
    evidence=o.get("access_control")
    verified=bool(pid and isinstance(evidence,dict) and evidence.get("pid")==pid
                  and evidence.get("verified") is True and evidence.get("schema")=="station-console-access-ready.v1")
    return {"availability":"observed_ready" if verified else ("candidate_ready_file" if present else "requires_opt_in_native_build"),
            "protocol":"station-console-access-ready.v1","ready_file_present":present,"runtime_verified":verified,
            "source_blob":"c203f8104fb206888ab4a582a0b202d14d6f2df2",
            "detail":"Optional Aster Reach Linux native bridge supports typed whitelist and ban operations, not arbitrary console. Existing ready-file presence does not prove active authorization."}


def _telemetry(engine, observed, present):
    o=observed if isinstance(observed,dict) else {}
    pid=_observed_pid(o)
    live=o.get("live")
    # The trusted caller must supply the actual successful station_live.read()
    # attestation identifying the same live process; file existence is not it.
    verified=bool(pid and isinstance(live,dict) and live.get("available") is True
                  and live.get("pid")==pid and live.get("schema")=="station-console-live.v1")
    source={"ss14":_SS14_ADMIN,"byond":_BYOND_515,"opendream":_OD_PID}[engine]
    version=_health(o)["engine_version"]
    compatible="requires_explicit_exporter"
    if engine=="byond" and version:
        m=re.match(r"^(\d+)(?:\.|$)",version)
        if m and int(m.group(1))<515:
            compatible="unsupported_version"
    return {"schema":"station-console-live.v1","expected_exporter":"in-game native SS14 exporter" if engine=="ss14" else "explicit optional DM exporter",
            "compatibility":compatible,"minimum_byond_major":515 if engine=="byond" else None,
            "file_present":present,"snapshot_verified":verified and compatible!="unsupported_version",
            "snapshot_pid":pid if verified and compatible!="unsupported_version" else None,
            "source":source,"detail":"Live maps require a fresh same-process validated feed; the engine HTTP/Topic status and static map catalogue cannot substitute for it."}


def diagnostics(profile, observed=None):
    """Return a JSON-serializable local diagnostic; never start/probe a host."""
    p=dict(profile)
    engine=str(p.get("engine","ss14")).lower()
    spec=_ENGINE.get(engine)
    out={"schema":"station-console-capabilities.v1","engine":engine,
         "findings":[],"local_inspection_only":True,"actual_runtime_verified":False,
         "network_bind_verified":False,"status_endpoint_verified":False,"live_snapshot_verified":False,
         "build":{"state":"unknown","message":"Not inspected"},"start":{"state":"unknown","message":"Not inspected"}}
    if spec is None:
        _finding(out,"engine_unknown","error","Select SS14, BYOND or OpenDream.","profile")
        return out
    out["capabilities"]={**spec,"features":dict(spec["features"])}
    out["operator_facilities"] = _facilities(engine, None, None)
    out["operator_facilities"]["native_access_adapter"]={"availability":"unknown","runtime_verified":False}
    out["health"] = _health(observed)
    out["telemetry"] = _telemetry(engine, observed, False)
    try:
        p["engine"]=engine
        root=_path(p.get("runtime"))
        if not root.is_dir():
            raise ValueError("Installation directory does not exist")
        data=_path(p.get("data") or root/"data")
        p["runtime"]=str(root);p["data"]=str(data)
        p["port"]=_port(p.get("port",12143));p["status_port"]=_port(p.get("status_port") or p["port"])
        p["bind"]=str(ipaddress.IPv4Address(p.get("bind") or "127.0.0.1"))
        raw_args=p.get("args") or ""
        if isinstance(raw_args,(list,tuple)):
            if not all(isinstance(a,str) for a in raw_args):
                raise ValueError("Arguments must be strings")
            raw_args=shlex.join(raw_args)
        if not isinstance(raw_args,str):
            raise ValueError("Arguments must be quoted text or a list of strings")
        shlex.split(raw_args)
        p["args"]=raw_args
        if data.exists() and not data.is_dir():
            raise ValueError("Selected data path is not a directory")
        out["runtime"]=str(root);out["data"]=str(data)
        out["data_exists"]=data.is_dir()
        out["expected_live_file"]=str(data/"station-console-live.json")
        # Presence is only a directory-entry observation, never a verified
        # same-process live snapshot. Do not read or show game contents.
        feed=data/"station-console-live.json"
        out["live_file_present"]=feed.is_file() and not feed.is_symlink()
        out["telemetry"]=_telemetry(engine, observed, out["live_file_present"])
        out["operator_facilities"]=_facilities(engine, root, p)
        out["operator_facilities"]["native_access_adapter"]=_access_adapter(engine,data,observed)
        out["network"]={"bind":p["bind"],"game_port":p["port"],"transport":spec["transport"],
                        "requested_status_port":p["status_port"],
                        "native_status_port":p["port"] if engine=="byond" else p["status_port"],
                        "status_protocol":spec["status"],"observed_game_port":None,"observed_status_port":None}
        if p["bind"]=="0.0.0.0":
            _finding(out,"wildcard_bind","warning","Profile requests all IPv4 interfaces; this is not loopback-only. Actual listening scope remains unverified.","network")
        if engine=="byond" and p["status_port"]!=p["port"]:
            _finding(out,"byond_status_same_port","warning","BYOND's optional native Topic status uses its game TCP port, not the separate status-port field.","network")
        if engine!="ss14":
            if p.get("map") or p.get("preset"):
                _finding(out,"dm_map_not_mapped","warning","Map/preset settings do not select a runtime map in the generic DM adapter; use the selected source/compiled world or documented fork configuration.","config")
            for field in ("whitelist","persistence","autosave","pause","rotation","connect"):
                if p.get(field):
                    _finding(out,"dm_game_specific_"+field,"warning",f"{field} is game-specific and is not automatically configured by this generic DM adapter.","config")
            if p.get("advertise"):
                _finding(out,"dm_advertise_unmapped","warning","This generic DM profile does not implement the SS14 hub advertise toggle; OpenDream explicitly forces it off.","config")
            out["map_selection_state"]="compiled_world_or_game_specific"
        {"ss14":_ss14,"byond":_byond,"opendream":_opendream}[engine](p,root,data,out)
    except (ValueError,TypeError,OSError,RuntimeError) as exc:
        _finding(out,"profile_blocked","error",str(exc),"profile")
        _phase(out,"start","blocked",str(exc))
        _phase(out,"build","unknown","Profile could not be resolved")
    # Config fields and unowned port occupancy do not establish actual bound listeners.
    health=out["health"]
    if health["engine_version_verified"]:
        out["operator_facilities"]["engine_version"]={"state":"observed","value":health["engine_version"],"detail":"Supplied same-process version evidence."}
    out["actual_runtime_verified"]=health["process_verified"]
    out["network_bind_verified"]=health["bind_verified"]
    out["status_endpoint_verified"]=health["status_verified"]
    out["live_snapshot_verified"]=out["telemetry"]["snapshot_verified"]
    if "network" in out:
        out["network"]["observed_game_port"]=health["game_port"]
        out["network"]["observed_status_port"]=health["status_port"]
        out["network"]["observed_bind"]=health["bind"]
    out["build_candidate"]=out["build"]["state"]=="candidate"
    out["start_candidate"]=out["start"]["state"]=="candidate"
    return out


capabilities=diagnostics
