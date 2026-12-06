"""Plamer P00: bounded metadata-only inventory. No game/source writes."""
import argparse
import hashlib
import json
import os
import re
import stat
import sys
import tempfile
import zipfile
from pathlib import Path

APP_ID = "1465360"
MATCH = re.compile(r"plamer|palmer", re.I)
ARCHIVES = {".pak", ".zip", ".7z", ".rar"}
CONFIGS = {"_zones.xml", "zone_settings.json", "objective_settings.json", "user_name_of_map.txt"}
MAX_WALK = 18000
MAX_ARCHIVE_FILES = 80
MAX_ARCHIVE_SIZE = 8 * 1024**3
MAX_HASH = 16 * 1024**2

def safe(p):
    try:
        s = p.lstat()
        return not p.is_symlink() and not (getattr(s, "st_file_attributes", 0) & 0x400)
    except OSError:
        return False

def walk(root, depth=5, cap=MAX_WALK):
    stack = [(root, 0)]
    seen = 0
    while stack and seen < cap:
        p, level = stack.pop()
        if not safe(p):
            continue
        seen += 1
        yield p
        if level < depth and p.is_dir():
            try:
                # Bounded enumeration; do not follow symlinks or junctions.
                with os.scandir(p) as entries:
                    for entry in entries:
                        if len(stack) + seen >= cap:
                            break
                        stack.append((Path(entry.path), level + 1))
            except OSError:
                continue

def text_file(path, limit=2 * 1024**2):
    if safe(path) and path.is_file() and path.stat().st_size <= limit:
        return path.read_text(encoding="utf-8-sig", errors="replace")
    return ""

def registry_value(key, name):
    if os.name != "nt":
        return None
    import winreg
    for hive in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
        try:
            with winreg.OpenKey(hive, key) as h:
                value, _ = winreg.QueryValueEx(h, name)
                if isinstance(value, str):
                    return Path(os.path.expandvars(value))
        except OSError:
            continue
    return None

def known_folder(name, fallback):
    key = r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders"
    candidate = registry_value(key, name)
    return candidate if candidate and candidate.is_dir() else fallback

def vdf_value(text, key):
    match = re.search(r'"' + re.escape(key) + r'"\s+"([^"\r\n]+)"', text, re.I)
    return match.group(1) if match else None

def steam_libraries():
    roots = []
    for p in (registry_value(r"Software\Valve\Steam", "SteamPath"),
              registry_value(r"SOFTWARE\WOW6432Node\Valve\Steam", "InstallPath"),
              Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")) / "Steam",
              Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Steam"):
        if p and p.is_dir():
            roots.append(p)
            vdf = text_file(p / "steamapps" / "libraryfolders.vdf")
            for entry in re.findall(r'"path"\s+"([^"\r\n]+)"', vdf, re.I):
                roots.append(Path(entry.replace("\\\\", "\\")))
    return list(dict.fromkeys(roots))

def file_meta(p, root):
    item = {"relative": p.relative_to(root).as_posix(), "bytes": p.stat().st_size}
    if p.suffix.lower() in {".xml", ".json", ".txt"} and item["bytes"] <= MAX_HASH:
        with p.open("rb") as f:
            item["sha256"] = hashlib.sha256(f.read(MAX_HASH + 1)).hexdigest()
    return item

def archive_info(p):
    # No extraction, decompression, or archive-member contents.
    info = {"bytes": p.stat().st_size, "format": "uninspected", "plamer_name_matches": 0,
            "zone_settings_entries": 0, "objective_settings_entries": 0,
            "zone_locator_entries": 0, "map_xml_entries": 0}
    if info["bytes"] > MAX_ARCHIVE_SIZE:
        info["format"] = "size-limit"
        return info
    try:
        # Bound the ZIP central directory before zipfile builds the member list.
        # ZIP64/oversized/unsupported archives are explicitly deferred.
        with p.open("rb") as f:
            f.seek(max(0, info["bytes"] - 65557))
            tail = f.read(65557)
        off = tail.rfind(b"PK\x05\x06")
        if off < 0 or len(tail) - off < 22:
            info["format"] = "unsupported-or-not-zip"
            return info
        import struct
        _, disk, start_disk, disk_count, total, cd_size, cd_off, comment = struct.unpack_from("<4s4H2LH", tail, off)
        if disk or start_disk or disk_count != total or total == 65535 or cd_size > 32 * 1024**2 or cd_off + cd_size > info["bytes"] or off + 22 + comment != len(tail):
            info["format"] = "central-directory-limit"
            return info
        with zipfile.ZipFile(p, "r") as archive:
            info["format"] = "zip"
            members = archive.infolist()
            info["entries"] = len(members)
            for member in members:
                name = member.filename.replace("\\", "/")
                leaf = name.rsplit("/", 1)[-1].lower()
                info["plamer_name_matches"] += bool(MATCH.search(name))
                info["zone_settings_entries"] += leaf == "zone_settings.json"
                info["objective_settings_entries"] += leaf == "objective_settings.json"
                info["zone_locator_entries"] += leaf == "_zones.xml"
                info["map_xml_entries"] += leaf.startswith("level_") and leaf.endswith(".xml")
    except (OSError, ValueError, zipfile.BadZipFile, NotImplementedError):
        info["format"] = "unreadable-or-unsupported"
    return info

def inspect_root(root, mode):
    report = {"present": root.is_dir(), "visited": 0, "candidates": [], "archives_checked": 0, "limit_hit": False}
    if not report["present"]:
        return report
    for p in walk(root, depth=7 if mode != "download" else 5):
        report["visited"] += 1
        if report["visited"] >= MAX_WALK:
            report["limit_hit"] = True
        if not p.is_file():
            continue
        rel = p.relative_to(root).as_posix()
        matched = bool(MATCH.search(rel))
        leaf = p.name.lower()
        if leaf in CONFIGS or (leaf.startswith("level_") and leaf.endswith(".xml")):
            # For Downloads only report named project candidates. In the editor's
            # specific source directories all map config names are relevant.
            if (matched or mode in {"prebuild", "levels"}) and len(report["candidates"]) < 200:
                report["candidates"].append({"kind": "map-config", **file_meta(p, root)})
        elif p.suffix.lower() in ARCHIVES and (matched or mode in {"mods", "subscribed", "levels"}):
            if report["archives_checked"] >= MAX_ARCHIVE_FILES:
                report["limit_hit"] = True
                continue
            report["archives_checked"] += 1
            detail = archive_info(p)
            if matched or detail["plamer_name_matches"] or mode in {"mods", "levels"}:
                if len(report["candidates"]) < 200:
                    report["candidates"].append({"kind": "package", "relative": rel, **detail})
            elif detail["format"] != "zip":
                report["unidentified_archives"] = report.get("unidentified_archives", 0) + 1
        if len(report["candidates"]) >= 200:
            report["limit_hit"] = True
    return report

def inventory():
    home = Path.home()
    downloads = known_folder("{374DE290-123F-4565-9164-39C4925E467B}", home / "Downloads")
    documents = known_folder("Personal", home / "Documents")
    user = documents / "My Games" / "SnowRunner"
    report = {"schema": "plamer.p00.inventory.v1", "stage": "P00", "steam_installs": [],
              "roots": {}, "notes": ["Metadata only. Candidates require owner-source confirmation.",
              "Archive-name matching is not proof of subscription identity; opaque packages require P01 inspection.",
              "This inventory does not prove the installed build is the latest available or that the map runs."]}
    for library in steam_libraries():
        manifest = library / "steamapps" / ("appmanifest_" + APP_ID + ".acf")
        vdf = text_file(manifest)
        if not vdf or vdf_value(vdf, "appid") != APP_ID:
            continue
        dirname = vdf_value(vdf, "installdir")
        if not dirname or dirname in {".", ".."} or "/" in dirname or "\\" in dirname or ":" in dirname:
            continue
        game = library / "steamapps" / "common" / dirname
        install = {"build_id": vdf_value(vdf, "buildid"), "state_flags": vdf_value(vdf, "StateFlags"),
                   "game_directory_present": game.is_dir(), "editors": [], "reference_archives": []}
        if game.is_dir():
            for p in walk(game, depth=5, cap=MAX_WALK):
                if not p.is_file():
                    continue
                if p.suffix.lower() == ".exe" and "editor" in p.name.lower():
                    install["editors"].append(file_meta(p, game))
                if p.name.lower() == "initial.pak":
                    install["reference_archives"].append({"relative": p.relative_to(game).as_posix(), **archive_info(p)})
                if len(install["editors"]) >= 30 and len(install["reference_archives"]) >= 5:
                    break
        report["steam_installs"].append(install)
    roots = {"downloads": (downloads, "download"), "prebuild": (user / "Media" / "prebuild", "prebuild"),
             "levels": (user / "Media" / "levels", "levels"), "local_mods": (user / "Media" / "Mods", "mods"),
             "subscribed": (user / "base" / "Mods" / ".modio" / "mods", "subscribed")}
    for name, (root, mode) in roots.items():
        report["roots"][name] = inspect_root(root, mode)
    log = user / "base" / "logs" / "ModMapError.txt"
    report["packing_log_present"] = safe(log) and log.is_file()
    report["status"] = "inventory-collected" if report["steam_installs"] else "blocked-steam-install-not-found"
    return report

def self_test():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        project = root / "Plamer"
        project.mkdir()
        (project / "_zones.xml").write_text("<Zones/>", encoding="utf-8")
        (project / "zone_settings.json").write_text("{}", encoding="utf-8")
        (root / "unrelated-secret.json").write_text("never read this", encoding="utf-8")
        with zipfile.ZipFile(project / "mod.pak", "w") as z:
            z.writestr("levels/level_plamer/zone_settings.json", "{}")
        r = inspect_root(root, "download")
        assert len(r["candidates"]) == 3, r
        package = next(x for x in r["candidates"] if x["kind"] == "package")
        assert package["zone_settings_entries"] == 1 and package["plamer_name_matches"] == 1
        assert all("secret" not in x["relative"] for x in r["candidates"])
        assert vdf_value('"buildid" "12345"', "buildid") == "12345"
        print("PLAMER_P00_SELF_TEST_PASS")

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--self-test", action="store_true")
    p.add_argument("--output", type=Path)
    args = p.parse_args()
    if args.self_test:
        self_test()
        return
    if not args.output:
        p.error("--output required")
    result = inventory()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=True)
        f.write("\n")
    print("PLAMER_P00_INVENTORY " + json.dumps(result, ensure_ascii=True, separators=(",", ":")))
    if result["status"].startswith("blocked"):
        sys.exit(2)

if __name__ == "__main__":
    main()
