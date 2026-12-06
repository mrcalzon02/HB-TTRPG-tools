"""P01: preserve exact owner-provided Plamer candidates, inspect safe metadata.
No extraction, editing, game launch, uploads, or writes to source directories.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import struct
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from inventory import known_folder, safe, steam_libraries, text_file, vdf_value, APP_ID

MAX_TOTAL = 4 * 1024**3
MAX_CONFIG = 2 * 1024**2
MAX_CD = 32 * 1024**2
MAX_MEMBERS = 60000
DOWNLOADS = ("plamer.6.zip", "plamer.6(1).zip")
PACKAGE_EXT = {".pak", ".zip", ".7z", ".rar"}
CONFIG_NAMES = {"zone_settings.json", "objective_settings.json", "_zones.xml"}
CHUNK = 1024**2

def ensure_path(p):
    for a in (p, *p.parents):
        if not safe(a):
            raise ValueError("missing or reparse-point path")
    return p

def digest(p):
    h = hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(CHUNK), b""):
            h.update(b)
    return h.hexdigest()

def preserve(src, dst):
    ensure_path(src)
    if not src.is_file():
        raise ValueError("not a regular file")
    before = src.stat()
    if before.st_size > MAX_TOTAL:
        raise ValueError("source size limit")
    dst.parent.mkdir(parents=True, exist_ok=True)
    h = hashlib.sha256()
    count = 0
    with src.open("rb") as reader, dst.open("xb") as writer:
        for b in iter(lambda: reader.read(CHUNK), b""):
            count += len(b)
            if count > before.st_size:
                raise ValueError("source grew during copy")
            writer.write(b)
            h.update(b)
        writer.flush()
        os.fsync(writer.fileno())
    after = src.stat()
    expected = h.hexdigest()
    if (count != before.st_size or before.st_size != after.st_size
            or before.st_mtime_ns != after.st_mtime_ns
            or digest(dst) != expected or digest(src) != expected):
        raise ValueError("snapshot/source verification mismatch")
    return {"bytes": count, "sha256": expected, "verified": True}

def zip_layout(p):
    """Read bounded EOCD metadata, including nonstandard PAK diagnostics."""
    size = p.stat().st_size
    result = {"bytes": size, "format": "not-inspected"}
    with p.open("rb") as f:
        start = max(0, size - 65557)
        f.seek(start)
        tail = f.read(65557)
        off = tail.rfind(b"PK\x05\x06")
        if off < 0 or len(tail) - off < 22:
            result["format"] = "eocd-not-found"
            return result
        _, disk, cd_disk, disk_count, count, cd_size, cd_off, comment = struct.unpack_from("<4s4H2LH", tail, off)
        eocd = start + off
        result.update({"disk": disk, "cd_disk": cd_disk, "entries_on_disk": disk_count,
                       "declared_entries": count, "central_directory_bytes": cd_size,
                       "declared_central_directory_offset": cd_off,
                       "comment_bytes": comment, "trailing_bytes": size - (eocd + 22 + comment)})
        sigs = {}
        for name, pos in (("declared_cd", cd_off), ("adjacent_cd", eocd - cd_size)):
            if 0 <= pos <= size - 4:
                f.seek(pos)
                sigs[name] = f.read(4).hex()
        result["directory_signatures"] = sigs
        if (disk or cd_disk or disk_count != count or count > MAX_MEMBERS
                or cd_size > MAX_CD or cd_off + cd_size > size
                or result["trailing_bytes"] < 0):
            result["format"] = "nonstandard-or-limit"
        elif "504b0102" not in sigs.values() and count:
            result["format"] = "nonstandard-central-directory-signature"
        else:
            result["format"] = "zip-candidate"
    return result

def safe_member(name):
    n = name.replace("\\", "/")
    if (len(n) > 300 or n.startswith("/") or ":" in n
            or any(part == ".." for part in n.split("/"))
            or any(ord(c) < 32 for c in n)):
        return None
    return n

def parse_config(z, info):
    if info.file_size > MAX_CONFIG or info.flag_bits & 1:
        return {"parse": "deferred-size-or-encrypted"}
    try:
        with z.open(info) as f:
            data = f.read(MAX_CONFIG + 1)
        if len(data) > MAX_CONFIG:
            return {"parse": "deferred-size"}
        if info.filename.lower().endswith(".json"):
            duplicates = 0
            def pairs(items):
                nonlocal duplicates
                obj = {}
                for k, v in items:
                    if k in obj:
                        duplicates += 1
                    obj[k] = v
                return obj
            obj = json.loads(data, object_pairs_hook=pairs)
            keys = [k for k in obj if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]{0,79}", k)] if isinstance(obj, dict) else []
            return {"parse": "json-valid" if not duplicates else "json-duplicate-keys",
                    "root_type": type(obj).__name__, "top_level_keys": keys[:50],
                    "duplicate_keys": duplicates}
        # XML parsing is limited to small candidate files with no DTD/entities.
        if re.search(br"<!\s*(DOCTYPE|ENTITY)", data.replace(b"\x00", b""), re.I):
            return {"parse": "xml-dtd-deferred"}
        root = ET.fromstring(data)
        tag = root.tag if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_.:-]{0,79}", root.tag) else "<other>"
        return {"parse": "xml-valid", "root_tag": tag, "children": len(root)}
    except json.JSONDecodeError as e:
        return {"parse": "json-invalid", "line": e.lineno, "column": e.colno}
    except ET.ParseError as e:
        return {"parse": "xml-invalid", "line": e.position[0], "column": e.position[1]}
    except (OSError, ValueError, RuntimeError, NotImplementedError, zipfile.BadZipFile):
        return {"parse": "unreadable"}

def inspect_archive(p, *, owner_package):
    result = zip_layout(p)
    if result["format"] != "zip-candidate":
        return result
    try:
        with zipfile.ZipFile(p) as z:
            entries = z.infolist()
            if len(entries) > MAX_MEMBERS:
                result["format"] = "member-limit"
                return result
            result["format"] = "zip-readable-directory"
            result["entries"] = len(entries)
            result["encrypted_entries"] = sum(bool(x.flag_bits & 1) for x in entries)
            result["zone_settings_count"] = sum(x.filename.replace("\\", "/").rsplit("/",1)[-1].lower() == "zone_settings.json" for x in entries)
            result["objective_settings_count"] = sum(x.filename.replace("\\", "/").rsplit("/",1)[-1].lower() == "objective_settings.json" for x in entries)
            result["zone_locator_count"] = sum(x.filename.replace("\\", "/").rsplit("/",1)[-1].lower() == "_zones.xml" for x in entries)
            result["level_xml_count"] = sum(bool(re.search(r"(^|/)level_[^/]+\.xml$", x.filename.replace("\\","/"), re.I)) for x in entries)
            if owner_package:
                result["members"] = []
                result["members_truncated"] = len(entries) > 250
                for info in entries[:250]:
                    name = safe_member(info.filename)
                    if name is None:
                        result["members"].append({"name": "<unsafe-member-name>", "deferred": True})
                        continue
                    row = {"name": name, "bytes": info.file_size, "compressed": info.compress_size,
                           "compression": info.compress_type, "encrypted": bool(info.flag_bits & 1)}
                    leaf = name.rsplit("/", 1)[-1].lower()
                    if leaf in CONFIG_NAMES or (leaf.startswith("level_") and leaf.endswith(".xml")):
                        row.update(parse_config(z, info))
                    result["members"].append(row)
    except (OSError, ValueError, RuntimeError, NotImplementedError, zipfile.BadZipFile):
        result["format"] = "directory-unreadable"
    return result

def enumerate_packages(root):
    if not root.is_dir():
        return []
    ensure_path(root)
    todo = [(root, 0)]
    packages = []
    seen = 0
    while todo:
        p, level = todo.pop()
        seen += 1
        if seen > 1000:
            raise ValueError("subscription enumeration limit")
        if not safe(p):
            raise ValueError("subscription reparse point or missing entry")
        if p.is_dir():
            if level >= 6:
                raise ValueError("subscription depth limit")
            with os.scandir(p) as entries:
                for entry in entries:
                    if len(todo) + seen >= 1000:
                        raise ValueError("subscription enumeration limit")
                    todo.append((Path(entry.path), level+1))
        elif p.is_file() and p.suffix.lower() in PACKAGE_EXT:
            packages.append((p, Path("subscription") / p.relative_to(root)))
    return sorted(packages, key=lambda x: str(x[1]))

def run(out):
    home = Path.home()
    downloads = known_folder("{374DE290-123F-4565-9164-39C4925E467B}", home / "Downloads")
    docs = known_folder("Personal", home / "Documents")
    subscription = docs / "My Games" / "SnowRunner" / "base" / "Mods" / ".modio" / "mods" / "1689169"
    candidates = [(downloads / n, Path("downloads") / n) for n in DOWNLOADS if (downloads / n).is_file()]
    candidates += enumerate_packages(subscription)
    if not any(rel.parts[0] == "downloads" for _, rel in candidates):
        raise ValueError("no previously observed Downloads copy")
    if not any(rel.parts[0] == "subscription" for _, rel in candidates):
        raise ValueError("no subscribed package")
    for src, _ in candidates:
        ensure_path(src)
    total = sum(p.stat().st_size for p, _ in candidates)
    if total > MAX_TOTAL:
        raise ValueError("snapshot total size limit")
    ensure_path(out.parent)
    if shutil.disk_usage(out.parent).free < total + 2 * 1024**3:
        raise ValueError("insufficient space for snapshot and reserve")
    out.mkdir(exist_ok=False)
    report = {"schema": "plamer.p01.preservation.v1", "checkpoint": "P01",
              "status": "snapshot-in-progress", "files": [], "vanilla": [],
              "scope": "named Downloads archives and mod.io 1689169 packages only"}
    try:
        for src, rel in candidates:
            dst = out / "originals" / rel
            meta = preserve(src, dst)
            entry = {"relative": rel.as_posix(), **meta}
            entry["archive"] = inspect_archive(dst, owner_package=True)
            report["files"].append(entry)
        groups = {}
        for f in report["files"]:
            groups.setdefault(f["sha256"], []).append(f["relative"])
        report["duplicate_groups"] = [v for v in groups.values() if len(v)>1]
        report["snapshot_bytes"] = sum(f["bytes"] for f in report["files"])
        report["status"] = "snapshot-verified"
        for library in steam_libraries():
            manifest = text_file(library / "steamapps" / ("appmanifest_"+APP_ID+".acf"))
            name = vdf_value(manifest,"installdir")
            if not name or name in (".","..") or any(c in name for c in "/\\:"):
                continue
            p = library / "steamapps" / "common" / name / "preload" / "paks" / "client" / "initial.pak"
            if p.is_file() and safe(p):
                ensure_path(p)
                report["vanilla"].append({"build_id": vdf_value(manifest,"buildid"),
                    "relative": "preload/paks/client/initial.pak", **inspect_archive(p, owner_package=False)})
        report["status"] = "snapshot-verified-reference-probed"
    finally:
        with (out / "receipt.json").open("x", encoding="utf-8") as f:
            json.dump(report, f, indent=2, ensure_ascii=True)
            f.write("\n")
        print("PLAMER_P01_RECEIPT " + json.dumps(report, ensure_ascii=True, separators=(",",":")))
    return report

def self_test():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        src = root / "source.zip"
        with zipfile.ZipFile(src,"w") as z:
            z.writestr("level_plamer/zone_settings.json",'{"zones":[]}')
            z.writestr("level_plamer/objective_settings.json",'{"x":1,"x":2}')
            z.writestr("../unsafe.txt","not extracted")
            z.writestr("level_plamer/_zones.xml","<Zones/>")
        dst = root / "snapshot" / "source.zip"
        copied = preserve(src,dst)
        assert copied["verified"] and digest(src)==digest(dst)
        result = inspect_archive(dst,owner_package=True)
        assert result["format"]=="zip-readable-directory",result
        assert result["zone_locator_count"]==1
        assert result["members"][1]["parse"]=="json-duplicate-keys"
        assert result["members"][2]["name"]=="<unsafe-member-name>"
        assert result["members"][3]["parse"]=="xml-valid"
        assert "members" not in inspect_archive(dst,owner_package=False)
        try:
            preserve(src,dst)
        except FileExistsError:
            pass
        else:
            raise AssertionError("overwrite was allowed")
        print("PLAMER_P01_SELF_TEST_PASS")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test",action="store_true")
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    if args.self_test:
        self_test()
    elif args.output:
        run(args.output)
    else:
        parser.error("--output required")

if __name__=="__main__":
    main()
