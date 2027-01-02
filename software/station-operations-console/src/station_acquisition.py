"""Station release/source acquisition. Network and filesystem only; never runs
downloaded code, installs packages, starts a server, or performs shell commands.

choices(project) lists metadata only. acquire(project, choice_id, root, emit)
downloads one newly selected official GitHub artifact and publishes it atomically.
The catalog is the trust boundary: pass a vetted canonical repository, not a URL
supplied by an arbitrary release or user-editable repository search result.
"""
from __future__ import annotations

import bz2
import ctypes
from contextlib import contextmanager
import errno
import gzip
import hashlib
import json
import lzma
import os
import platform
from datetime import datetime, timezone
from pathlib import Path
import re
import shutil
import stat
import struct
import sys
import tarfile
import unicodedata
import tempfile
from urllib.error import HTTPError, URLError
from urllib.parse import quote, unquote, urlsplit, urljoin
from urllib.request import Request, build_opener, HTTPRedirectHandler
import zipfile

MAX_DOWNLOAD = 4 * 1024**3
MAX_EXPANDED = 12 * 1024**3
MAX_MEMBER = 2 * 1024**3
MAX_ENTRIES = 250_000
MAX_METADATA = 64 * 1024**2
MAX_TAR_OVERHEAD = 512 * 1024**2
MAX_TAR_EXTENDED_HEADER = 1024**2
MAX_API_JSON = 16 * 1024**2
MAX_RELEASES = 200
MAX_ASSETS = 1000
MAX_CDN_BUILDS = 1000
_CDN_HOST = "wizards.cdn.spacestation14.com"
_CDN_ROOT = "https://" + _CDN_HOST + "/fork/wizards"
_CDN_MANIFEST = _CDN_ROOT + "/manifest"
BLOCK = 1024**2
TIMEOUT = 45

_ALLOWED_HOSTS = frozenset({
    "github.com", "api.github.com", "codeload.github.com",
    "release-assets.githubusercontent.com", "objects.githubusercontent.com",
    "github-releases.githubusercontent.com",
    "github-production-release-asset-2e65be.s3.amazonaws.com", _CDN_HOST,
})
_REPO = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9_.-]{0,99})/[A-Za-z0-9](?:[A-Za-z0-9_.-]{0,99})\Z")
_SHA = re.compile(r"[0-9a-f]{40}\Z")
_SHA256 = re.compile(r"[0-9a-f]{64}\Z")
_RESERVED = re.compile(r"(?i)(?:con|prn|aux|nul|com[1-9]|lpt[1-9])(?:\.|$)")
_ARCHIVES = (".tar.gz", ".tar.xz", ".tar.bz2", ".tgz", ".txz", ".tbz2", ".zip", ".tar")
_ARTIFACTS = (".dmb", ".exe", ".msi", ".jar", ".appimage")


class AcquisitionError(RuntimeError):
    """An acquisition refused unsafe, unsupported or incomplete input."""


def _repo(project):
    if not isinstance(project, dict):
        raise AcquisitionError("Project must be a verified catalog entry.")
    value = project.get("github_repo") or project.get("repo") or project.get("repository")
    if isinstance(value, str) and value.startswith("https://github.com/"):
        p = urlsplit(value)
        if p.query or p.fragment or p.username or p.password or p.port not in (None, 443):
            raise AcquisitionError("Invalid catalog repository.")
        value = p.path.strip("/")
        if value.endswith(".git"):
            value = value[:-4]
    if not isinstance(value, str) or not _REPO.fullmatch(value):
        raise AcquisitionError("Missing canonical verified GitHub owner/repository.")
    if any(x in (".", "..") for x in value.split("/")):
        raise AcquisitionError("Invalid catalog repository.")
    return value


def _safe_url(url):
    if not isinstance(url, str) or len(url) > 16_384:
        raise AcquisitionError("Invalid official download URL.")
    p = urlsplit(url)
    if (p.scheme != "https" or p.hostname not in _ALLOWED_HOSTS or p.username or
            p.password or p.fragment or p.port not in (None, 443)):
        raise AcquisitionError("Refused nonofficial or non-HTTPS download redirect.")
    return url


class _OfficialRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        _safe_url(newurl)
        if (urlsplit(req.full_url).hostname == _CDN_HOST) != (urlsplit(newurl).hostname == _CDN_HOST):
            raise AcquisitionError("Refused redirect across package-provider trust boundaries.")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


_OPENER = build_opener(_OfficialRedirect())


def _open(url, accept=None, extra_headers=None):
    headers = {"User-Agent": "AsterStation-LocalAcquisition/1", "Accept-Encoding": "identity"}
    if accept:
        headers["Accept"] = accept
    if extra_headers:
        headers.update(extra_headers)
    return _OPENER.open(Request(_safe_url(url), headers=headers), timeout=TIMEOUT)


def _json(url):
    with _open(url, "application/vnd.github+json") as response:
        _safe_url(response.geturl())
        data = response.read(MAX_API_JSON + 1)
    if len(data) > MAX_API_JSON:
        raise AcquisitionError("GitHub metadata exceeds safe size.")
    return json.loads(data.decode("utf-8"))


def _api(repo, path=""):
    return "https://api.github.com/repos/" + repo + path


def _name_parts(value, allow_root=False):
    if not isinstance(value, str) or not value or len(value) > 1024:
        raise AcquisitionError("Invalid archive member name.")
    if "\\" in value or "\x00" in value or value.startswith("/"):
        raise AcquisitionError("Refused absolute or Windows-style archive path.")
    value = value.rstrip("/")
    while value.startswith("./"):
        value = value[2:]
    if allow_root and value in ("", "."):
        return ()
    parts = tuple(value.split("/"))
    if len(parts) > 48:
        raise AcquisitionError("Archive path nesting exceeds safe limit.")
    for part in parts:
        if (not part or part in (".", "..") or len(part.encode("utf-8")) > 255 or
                part[-1:] in (".", " ") or _RESERVED.match(part) or
                any(ord(c) < 32 or ord(c) == 127 or c in '<>:"|?*' for c in part)):
            raise AcquisitionError("Refused unsafe archive path component.")
    return parts


def _asset_name(name):
    parts = _name_parts(name)
    if len(parts) != 1:
        raise AcquisitionError("Asset filename is not a single safe filename.")
    return parts[0]


def _suffix(name):
    low = name.lower()
    return next((x for x in _ARCHIVES + _ARTIFACTS if low.endswith(x)), None)


def _asset_url(repo, tag, name, url):
    _safe_url(url)
    p = urlsplit(url)
    prefix = "/" + repo
    decoded = unquote(p.path)
    expected_tail = "/releases/download/" + tag + "/" + name
    if (p.hostname != "github.com" or p.query or decoded[:len(prefix)].casefold() != prefix.casefold() or
            decoded[len(prefix):] != expected_tail):
        raise AcquisitionError("Release asset URL does not match the verified repository.")
    return url


def _positive_int(value):
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def _commit(repo, ref):
    if not isinstance(ref, str) or not ref or len(ref) > 512:
        raise AcquisitionError("Invalid repository revision.")
    data = _json(_api(repo, "/commits/" + quote(ref, safe="")))
    sha = data.get("sha") if isinstance(data, dict) else None
    if not isinstance(sha, str) or not _SHA.fullmatch(sha):
        raise AcquisitionError("GitHub did not resolve an exact commit.")
    return sha


def _source_url(repo, sha):
    if not _SHA.fullmatch(sha):
        raise AcquisitionError("Source archive requires an exact commit.")
    return _api(repo, "/zipball/" + sha)


def _cdn_project(project, repo):
    # Exact official upstream only; other forks must not silently receive
    # a different game's binaries under their own project ID.
    return repo.casefold() == "space-wizards/space-station-14"


def _local_platform():
    arch = platform.machine().lower()
    cpu = "x64" if arch in ("x86_64", "amd64") else ("arm64" if arch in ("aarch64", "arm64") else None)
    os_tag = "win" if os.name == "nt" else (
        "linux" if sys.platform.startswith("linux") else ("osx" if sys.platform == "darwin" else None))
    return os_tag + "-" + cpu if os_tag and cpu else None


def _cdn_url(version, key, url):
    resolved = urljoin(_CDN_MANIFEST, url) if isinstance(url, str) else ""
    _safe_url(resolved)
    p = urlsplit(resolved)
    expected = "/fork/wizards/version/" + version + "/file/SS14.Server_" + key + ".zip"
    if p.hostname != _CDN_HOST or p.query or unquote(p.path) != expected:
        raise AcquisitionError("CDN package URL is not the official selected server build.")
    return resolved


def _cdn_choices(project, repo):
    if not _cdn_project(project, repo):
        return []
    key = _local_platform()
    if key is None:
        return []
    manifest = _json(_CDN_MANIFEST)
    builds = manifest.get("builds") if isinstance(manifest, dict) else None
    if not isinstance(builds, dict):
        raise AcquisitionError("Unexpected official SS14 package index.")
    result = []
    for version, row in builds.items():
        if (not isinstance(version, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._+-]{0,127}", version)
                or not isinstance(row, dict)):
            continue
        servers = row.get("server")
        asset = servers.get(key) if isinstance(servers, dict) else None
        if not isinstance(asset, dict):
            continue
        digest, size = asset.get("sha256"), asset.get("size")
        if (not isinstance(digest, str) or not _SHA256.fullmatch(digest.lower()) or
                not _positive_int(size) or size > MAX_DOWNLOAD):
            continue
        try:
            url = _cdn_url(version, key, asset.get("url"))
        except AcquisitionError:
            continue
        result.append({
            "id": "cdn:wizards:" + key + ":" + version,
            "label": version[:16] + " — official packaged server (" + key + ")",
            "kind": "release", "url": url, "version": version,
            "asset_name": "SS14.Server_" + key + ".zip", "size": size,
            "sha": digest.lower(), "provider": "ss14-official-cdn",
            "platform": key, "published_at": str(row.get("time") or ""),
        })
    result.sort(key=lambda x: (x["published_at"], x["version"]), reverse=True)
    return result[:MAX_CDN_BUILDS]


def _verify_repo(repo):
    info = _json(_api(repo))
    if (not isinstance(info, dict) or
            str(info.get("full_name", "")).casefold() != repo.casefold()):
        raise AcquisitionError("GitHub repository identity changed; refresh verified catalog.")
    return info


def choices(project):
    """Return official metadata choices, with no artifact download.

    id is stable for each release/asset or exact source commit. Source release
    tag choices resolve to immutable commit at acquisition. sha is a publisher
    asset SHA256 when available, not a fabricated source archive checksum.
    """
    repo = _repo(project)
    result = []
    try:
        result.extend(_cdn_choices(project, repo))
    except (HTTPError, URLError, AcquisitionError, ValueError, OSError):
        # Package index unavailable; source choices remain visibly not built.
        pass
    try:
        info = _verify_repo(repo)
    except (HTTPError, URLError):
        if result:
            return result
        raise
    seen = {x["id"] for x in result}
    for page in range(1, MAX_RELEASES // 50 + 1):
        try:
            batch = _json(_api(repo, "/releases?per_page=50&page=" + str(page)))
        except HTTPError as error:
            if error.code == 404 or result and error.code in (403, 429):
                break
            raise
        if not isinstance(batch, list):
            raise AcquisitionError("Unexpected GitHub releases metadata.")
        for rel in batch:
            if not isinstance(rel, dict) or rel.get("draft") or not _positive_int(rel.get("id")):
                continue
            rel_id, tag = rel["id"], rel.get("tag_name")
            if not isinstance(tag, str) or not tag or len(tag) > 512 or any(ord(c) < 32 for c in tag):
                continue
            title = str(rel.get("name") or tag)[:160]
            prerelease = bool(rel.get("prerelease"))
            assets = rel.get("assets") or []
            if not isinstance(assets, list):
                raise AcquisitionError("Unexpected GitHub release asset metadata.")
            if len(assets) == 30 and rel.get("assets_url"):
                # Embedded release assets may be truncated; ask the official
                # endpoint using the same verified release ID.
                assets = []
                for ap in range(1, MAX_ASSETS // 100 + 1):
                    chunk = _json(_api(repo, "/releases/" + str(rel_id) + "/assets?per_page=100&page=" + str(ap)))
                    if not isinstance(chunk, list):
                        raise AcquisitionError("Unexpected GitHub asset list.")
                    assets.extend(chunk)
                    if len(chunk) < 100:
                        break
            for asset in assets[:MAX_ASSETS]:
                if not isinstance(asset, dict) or not _positive_int(asset.get("id")) or asset.get("state") not in (None, "uploaded"):
                    continue
                try:
                    name = _asset_name(asset.get("name"))
                    suffix = _suffix(name)
                    size = asset.get("size")
                    if suffix is None or not _positive_int(size) or size > MAX_DOWNLOAD:
                        continue
                    url = _asset_url(repo, tag, name, asset.get("browser_download_url"))
                except AcquisitionError:
                    continue
                key = "asset:" + str(rel_id) + ":" + str(asset["id"])
                if key in seen:
                    continue
                seen.add(key)
                row = {
                    "id": key, "label": tag + " — " + name + (" (prerelease)" if prerelease else ""),
                    "kind": "release", "url": url, "version": tag,
                    "asset_name": name, "size": size, "release_id": rel_id,
                    "asset_id": asset["id"], "prerelease": prerelease,
                }
                digest = asset.get("digest")
                if isinstance(digest, str) and digest.startswith("sha256:") and _SHA256.fullmatch(digest[7:].lower()):
                    row["sha"] = digest[7:].lower()
                result.append(row)
            key = "source-release:" + str(rel_id)
            if key not in seen:
                seen.add(key)
                result.append({
                    "id": key, "label": tag + " — source tag (resolved when acquired; not built)",
                    "kind": "source", "url": _api(repo, "/zipball/" + quote(tag, safe="")),
                    "version": tag, "ref": tag, "release_id": rel_id,
                    "prerelease": prerelease,
                })
        if len(batch) < 50:
            break

    default_branch = info.get("default_branch")
    if isinstance(default_branch, str) and default_branch:
        try:
            sha = _commit(repo, default_branch)
            result.append({
                "id": "source-commit:" + sha,
                "label": default_branch + "@" + sha[:12] + " — source (not built)",
                "kind": "source", "url": _source_url(repo, sha),
                "version": sha, "commit": sha, "ref": default_branch,
            })
        except (HTTPError, URLError):
            if not result:
                raise
    if not result:
        raise AcquisitionError("No supported official release archive or source revision.")
    return result


def _emit(emit, message):
    if emit is not None:
        try:
            emit(message)
        except Exception:
            # A progress display failure cannot turn a verified file into an
            # untracked partial install.
            pass


def _download(url, path, expected_size, expected_sha, emit):
    h = hashlib.sha256()
    total = 0
    next_report = 64 * BLOCK
    with _open(url, "application/octet-stream") as response, path.open("xb") as out:
        _safe_url(response.geturl())
        header = response.headers.get("Content-Length")
        advertised = None
        if header is not None:
            try:
                advertised = int(header)
            except ValueError as e:
                raise AcquisitionError("Invalid download size header.") from e
            if advertised < 0 or advertised > MAX_DOWNLOAD:
                raise AcquisitionError("Download exceeds size limit.")
            if expected_size is not None and advertised != expected_size:
                raise AcquisitionError("Asset size no longer matches official release metadata.")
        for data in iter(lambda: response.read(BLOCK), b""):
            total += len(data)
            if total > MAX_DOWNLOAD or expected_size is not None and total > expected_size:
                raise AcquisitionError("Download exceeded declared or allowed size.")
            out.write(data)
            h.update(data)
            if total >= next_report:
                _emit(emit, "Downloaded {:.1f} MiB".format(total / BLOCK))
                next_report += 64 * BLOCK
        out.flush()
        os.fsync(out.fileno())
    if total == 0 or advertised is not None and total != advertised or expected_size is not None and total != expected_size:
        raise AcquisitionError("Incomplete or empty download.")
    actual = h.hexdigest()
    if expected_sha is not None and actual != expected_sha:
        raise AcquisitionError("Publisher SHA256 mismatch.")
    return total, actual



_CACHE_SCHEMA = "station-acquisition-partial.v1"
_CACHE_META_MAX = 4096


def _cache_identity(url, digest, size):
    _safe_url(url)
    if not isinstance(digest, str) or not _SHA256.fullmatch(digest) or not _positive_int(size) or size > MAX_DOWNLOAD:
        raise AcquisitionError("Resume requires an official SHA256 and exact size.")
    identity = {"schema": _CACHE_SCHEMA, "official_url": url, "sha256": digest, "size": size}
    key = hashlib.sha256(json.dumps(identity, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()
    return key, identity


def _owner_controlled(st, directory=False):
    if directory:
        regular = stat.S_ISDIR(st.st_mode)
    else:
        regular = stat.S_ISREG(st.st_mode) and st.st_nlink == 1
    if not regular:
        raise AcquisitionError("Unsafe partial-cache filesystem object.")
    if os.name != "nt" and (st.st_uid != os.getuid() or st.st_mode & 0o022):
        raise AcquisitionError("Partial cache is not controlled by the local owner.")


def _cache_directory(base):
    path = base / ".station-acquisition-cache"
    try:
        path.mkdir(mode=0o700)
    except FileExistsError:
        pass
    _owner_controlled(path.lstat(), directory=True)
    if path.resolve(strict=True) != path:
        raise AcquisitionError("Redirected partial-cache directory.")
    return path


def _cache_open(path, flags, create=False):
    fd = os.open(path, flags | getattr(os, "O_NOFOLLOW", 0), 0o600) if create else os.open(
        path, flags | getattr(os, "O_NOFOLLOW", 0))
    try:
        st = os.fstat(fd)
        _owner_controlled(st)
        actual = path.lstat()
        _owner_controlled(actual)
        if (st.st_dev, st.st_ino) != (actual.st_dev, actual.st_ino):
            raise AcquisitionError("Partial-cache file identity changed.")
        return fd
    except BaseException:
        os.close(fd)
        raise


@contextmanager
def _cache_lock(directory, key):
    # Advisory lock is released by the OS after cancellation/crash. Lock
    # filename remains but a stale file cannot block later resumption.
    path = directory / (key + ".lock")
    fd = _cache_open(path, os.O_RDWR | os.O_CREAT, create=True)
    locked = False
    try:
        if os.name == "nt":
            import msvcrt
            if os.fstat(fd).st_size == 0:
                os.write(fd, b"\0")
            os.lseek(fd, 0, os.SEEK_SET)
            try:
                msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
            except OSError as exc:
                raise AcquisitionError("This artifact is already being acquired.") from exc
        else:
            import fcntl
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError as exc:
                raise AcquisitionError("This artifact is already being acquired.") from exc
        locked = True
        yield
    finally:
        try:
            if locked:
                if os.name == "nt":
                    os.lseek(fd, 0, os.SEEK_SET)
                    msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
                else:
                    fcntl.flock(fd, fcntl.LOCK_UN)
        finally:
            os.close(fd)


def _strong_etag(value):
    return (isinstance(value, str) and 2 <= len(value) <= 512 and value[0] == '"' and value[-1] == '"' and
            not any(ord(c) < 33 or ord(c) == 127 or ord(c) > 255 or c == '"' for c in value[1:-1]))


def _read_meta(path, identity):
    if not os.path.lexists(path):
        return None
    fd = _cache_open(path, os.O_RDONLY | getattr(os, "O_NONBLOCK", 0))
    try:
        if os.fstat(fd).st_size > _CACHE_META_MAX:
            return None
        with os.fdopen(fd, "rb", closefd=False) as stream:
            raw = stream.read(_CACHE_META_MAX + 1)
        try:
            meta = json.loads(raw.decode("utf-8"))
        except (ValueError, UnicodeError):
            return None
        if not isinstance(meta, dict) or set(meta) != set(identity) | {"etag"}:
            return None
        if any(meta[k] != v for k, v in identity.items()) or not _strong_etag(meta["etag"]):
            return None
        return meta["etag"]
    finally:
        os.close(fd)


def _save_meta(path, identity, etag):
    if not _strong_etag(etag):
        raise AcquisitionError("Resume validator is not a strong ETag.")
    if os.path.lexists(path):
        _owner_controlled(path.lstat())
    fd, temp = tempfile.mkstemp(prefix=".metadata-", dir=path.parent)
    temporary = Path(temp)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as out:
            json.dump({**identity, "etag": etag}, out, sort_keys=True)
            out.write("\n")
            out.flush()
            os.fsync(out.fileno())
        os.replace(temporary, path)
    finally:
        if temporary.exists():
            temporary.unlink()


def _safe_remove(path):
    if os.path.lexists(path):
        _owner_controlled(path.lstat())
        path.unlink()


def _discard_partial(part, metadata):
    _safe_remove(part)
    _safe_remove(metadata)


def _response_status(response):
    status = getattr(response, "status", None)
    return status if status is not None else response.getcode()


def _single_header(response, key):
    get_all = getattr(response.headers, "get_all", None)
    if get_all is not None:
        values = get_all(key, [])
        if len(values) > 1:
            raise AcquisitionError("Ambiguous HTTP response header.")
        return values[0] if values else None
    return response.headers.get(key)


def _content_length(response):
    header = _single_header(response, "Content-Length")
    if header is None:
        return None
    try:
        result = int(header)
    except (ValueError, OverflowError) as exc:
        raise AcquisitionError("Invalid partial download length.") from exc
    if not 0 <= result <= MAX_DOWNLOAD:
        raise AcquisitionError("Partial download length exceeds bounds.")
    return result


def _resume_range(response, offset, size, etag):
    if _response_status(response) != 206 or _single_header(response, "ETag") != etag:
        return False
    value = _single_header(response, "Content-Range")
    if not isinstance(value, str) or len(value) > 128:
        return False
    match = re.fullmatch(r"bytes ([0-9]{1,12})-([0-9]{1,12})/([0-9]{1,12})", value)
    if match is None:
        return False
    start, end, total = (int(x) for x in match.groups())
    if start != offset or end != size - 1 or total != size or _single_header(response, "Content-Encoding") not in (None, "identity"):
        return False
    length = _content_length(response)
    return length is None or length == size - offset


def _stream_partial(response, part, offset, size, emit):
    fd = _cache_open(part, os.O_RDWR | os.O_CREAT, create=True)
    try:
        if os.fstat(fd).st_size != offset:
            raise AcquisitionError("Partial-cache length changed while acquiring.")
        os.lseek(fd, offset, os.SEEK_SET)
        total = offset
        next_report = (offset // (64 * BLOCK) + 1) * (64 * BLOCK)
        with os.fdopen(fd, "r+b", closefd=False) as out:
            try:
                while True:
                    block = response.read(BLOCK)
                    if not block:
                        break
                    if total + len(block) > size:
                        raise AcquisitionError("Partial response exceeded exact expected size.")
                    out.write(block)
                    total += len(block)
                    if total >= next_report:
                        _emit(emit, "Downloaded {:.1f}/{:.1f} MiB".format(total / BLOCK, size / BLOCK))
                        next_report = (total // (64 * BLOCK) + 1) * (64 * BLOCK)
                out.flush()
                os.fsync(out.fileno())
            finally:
                # Preserve bytes already received on cancellation or failure.
                # The next acquisition hashes the complete staged artifact.
                out.flush()
                os.fsync(out.fileno())
        if total != size:
            raise AcquisitionError("Download incomplete; verified-validator partial retained for resume.")
    finally:
        os.close(fd)


def _copy_verified_cache(part, destination, size, digest):
    fd = _cache_open(part, os.O_RDONLY | getattr(os, "O_NONBLOCK", 0))
    try:
        if os.fstat(fd).st_size != size:
            raise AcquisitionError("Partial is not a complete artifact.")
        total = 0
        h = hashlib.sha256()
        with os.fdopen(fd, "rb", closefd=False) as source, destination.open("xb") as out:
            while True:
                block = source.read(BLOCK)
                if not block:
                    break
                total += len(block)
                if total > size:
                    raise AcquisitionError("Cached artifact exceeds expected size.")
                h.update(block)
                out.write(block)
            if total != size or h.hexdigest() != digest:
                raise AcquisitionError("Cached artifact does not match the publisher SHA256.")
            out.flush()
            os.fsync(out.fileno())
        return total, h.hexdigest()
    finally:
        os.close(fd)


def _verified_full_response(response, destination, size, digest, emit):
    h = hashlib.sha256()
    total = 0
    next_report = 64 * BLOCK
    with destination.open("xb") as out:
        for block in iter(lambda: response.read(BLOCK), b""):
            total += len(block)
            if total > size:
                raise AcquisitionError("Full response exceeded exact expected size.")
            h.update(block)
            out.write(block)
            if total >= next_report:
                _emit(emit, "Downloaded {:.1f}/{:.1f} MiB".format(total / BLOCK, size / BLOCK))
                next_report += 64 * BLOCK
        if total != size or h.hexdigest() != digest:
            raise AcquisitionError("Full download does not match publisher size/SHA256.")
        out.flush()
        os.fsync(out.fileno())
    return total, h.hexdigest()


def _download_resumable(url, destination, size, digest, emit, directory):
    """Keep a bounded validator-backed partial until complete SHA verification.

    An absent/weak validator does not qualify for partial reuse. The ordinary
    verified full-download path remains available without keeping its bytes.
    """
    key, identity = _cache_identity(url, digest, size)
    part, meta = directory / (key + ".part"), directory / (key + ".json")
    with _cache_lock(directory, key):
        validator = _read_meta(meta, identity)
        offset = 0
        if os.path.lexists(part):
            st = part.lstat()
            _owner_controlled(st)
            offset = st.st_size
        if offset > size or offset and validator is None:
            _discard_partial(part, meta)
            offset = 0
            validator = None
        if offset == size:
            try:
                return _copy_verified_cache(part, destination, size, digest)
            except AcquisitionError:
                # A corrupt complete cache cannot become the next prefix.
                _discard_partial(part, meta)
                if destination.exists():
                    destination.unlink()
                offset = 0
                validator = None
        if offset:
            _emit(emit, "Resuming {:.1f} MiB of prior download".format(offset / BLOCK))
            restart = False
            try:
                with _open(url, "application/octet-stream",
                           {"Range": "bytes={}-".format(offset), "If-Range": validator}) as response:
                    _safe_url(response.geturl())
                    status = _response_status(response)
                    if _resume_range(response, offset, size, validator):
                        _stream_partial(response, part, offset, size, emit)
                    elif status in (200, 206):
                        # Ignored range, changed ETag or malformed Content-Range.
                        # Never append. Try a fresh full response, keeping the old
                        # prefix until replacement metadata is valid.
                        restart = True
                    else:
                        raise AcquisitionError("Invalid range response; prior partial retained, no append.")
            except HTTPError as exc:
                if exc.code == 416:
                    exc.close()
                    restart = True
                else:
                    raise
            if not restart:
                try:
                    return _copy_verified_cache(part, destination, size, digest)
                except AcquisitionError:
                    _discard_partial(part, meta)
                    if destination.exists():
                        destination.unlink()
                    raise
            _emit(emit, "Server cannot resume that validator; restarting from byte zero")
            # Keep old prior bytes until a valid new response can replace them.
            offset = 0
            validator = None

        # Begin a new full response. Only keep partial bytes when the official
        # response provides a strong validator and matching known total size.
        with _open(url, "application/octet-stream") as response:
            _safe_url(response.geturl())
            if _response_status(response) != 200 or _single_header(response, "Content-Encoding") not in (None, "identity"):
                raise AcquisitionError("Expected a complete unencoded 200 download response.")
            length = _content_length(response)
            if length is not None and length != size:
                raise AcquisitionError("Official response size changed.")
            etag = _single_header(response, "ETag")
            if not _strong_etag(etag):
                _emit(emit, "No strong remote validator; downloading without resume cache")
                result = _verified_full_response(response, destination, size, digest, emit)
                _discard_partial(part, meta)
                return result
            _discard_partial(part, meta)
            _save_meta(meta, identity, etag)
            _stream_partial(response, part, 0, size, emit)
        try:
            return _copy_verified_cache(part, destination, size, digest)
        except AcquisitionError:
            _discard_partial(part, meta)
            if destination.exists():
                destination.unlink()
            raise


def _remove_completed_cache(directory, url, digest, size):
    # Keep validated partials across failed extraction/cancellation; once an
    # installation has atomically published its own archive, avoid a duplicate.
    key, identity = _cache_identity(url, digest, size)
    part, meta = directory / (key + ".part"), directory / (key + ".json")
    try:
        with _cache_lock(directory, key):
            if _read_meta(meta, identity) is not None and os.path.lexists(part) and part.lstat().st_size == size:
                _discard_partial(part, meta)
    except (OSError, AcquisitionError):
        pass


class _ArchiveTree:
    def __init__(self, root):
        self.root = root
        self.names = {}
        self.entries = 0
        self.bytes = 0

    def target(self, name, directory, size):
        self.entries += 1
        if self.entries > MAX_ENTRIES:
            raise AcquisitionError("Archive has too many members.")
        if size < 0 or size > MAX_MEMBER or self.bytes + size > MAX_EXPANDED:
            raise AcquisitionError("Archive exceeds expanded file limits.")
        parts = _name_parts(name, allow_root=directory)
        if not parts:
            if size:
                raise AcquisitionError("Archive root directory has data.")
            return None
        for i in range(1, len(parts) + 1):
            path = parts[:i]
            key = tuple(unicodedata.normalize("NFC", p).casefold() for p in path)
            isdir = i < len(parts) or directory
            previous = self.names.get(key)
            if previous is not None and (previous[0] != path or previous[1] != isdir or not isdir):
                raise AcquisitionError("Archive contains colliding or duplicate paths.")
            self.names[key] = (path, isdir)
        if len(self.names) > MAX_ENTRIES * 2:
            raise AcquisitionError("Archive contains too many distinct paths.")
        target = self.root.joinpath(*parts)
        if directory:
            if size:
                raise AcquisitionError("Archive directory has data.")
            target.mkdir(parents=True, exist_ok=True)
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            self.bytes += size
        return target


def _copy_exact(source, target, size, mode):
    left = size
    with target.open("xb") as out:
        while left:
            data = source.read(min(BLOCK, left))
            if not data:
                raise AcquisitionError("Archive member is truncated.")
            out.write(data)
            left -= len(data)
        if source.read(1):
            raise AcquisitionError("Archive member exceeds declared size.")
    # No setuid/setgid or inherited executable permission escalation.
    os.chmod(target, 0o755 if mode & 0o111 else 0o644)


def _zip_limits(path):
    """Bound ZipFile central-directory allocation before opening the archive."""
    length = path.stat().st_size
    with path.open("rb") as f:
        end_size = min(length, 65557)
        f.seek(length - end_size)
        end = f.read(end_size)
        i = end.rfind(b"PK\x05\x06")
        if i < 0 or i + 22 > len(end):
            raise AcquisitionError("ZIP end-of-directory record not found.")
        sig, disk, cd_disk, on_disk, count, cd_size, cd_offset, comment = struct.unpack(
            "<4s4H2LH", end[i:i + 22])
        if i + 22 + comment != len(end) or disk or cd_disk or on_disk != count:
            raise AcquisitionError("Invalid or multipart ZIP.")
        if count == 0xffff or cd_size == 0xffffffff or cd_offset == 0xffffffff:
            eocd = length - end_size + i
            if eocd < 20:
                raise AcquisitionError("Invalid ZIP64 locator.")
            f.seek(eocd - 20)
            sig, disk, pos, disks = struct.unpack("<4sLQL", f.read(20))
            if sig != b"PK\x06\x07" or disk or disks != 1 or pos + 56 > eocd - 20:
                raise AcquisitionError("Invalid ZIP64 directory.")
            f.seek(pos)
            sig, record_size, _, _, disk, cd_disk, on_disk, count, cd_size, cd_offset = struct.unpack(
                "<4sQ2H2L4Q", f.read(56))
            if sig != b"PK\x06\x06" or record_size < 44 or record_size > MAX_METADATA or disk or cd_disk or on_disk != count:
                raise AcquisitionError("Invalid ZIP64 directory record.")
        if count > MAX_ENTRIES or cd_size > MAX_METADATA or cd_offset + cd_size > length:
            raise AcquisitionError("ZIP central directory exceeds bounds.")


def _extract_zip(path, tree):
    _zip_limits(path)
    with zipfile.ZipFile(path) as archive:
        infos = archive.infolist()
        if len(infos) > MAX_ENTRIES:
            raise AcquisitionError("ZIP has too many members.")
        for info in infos:
            mode = (info.external_attr >> 16) & 0xffff
            typ = stat.S_IFMT(mode)
            directory = info.is_dir()
            if (info.orig_filename != info.filename or info.flag_bits & 1 or typ not in (0, stat.S_IFREG, stat.S_IFDIR) or
                    typ == stat.S_IFDIR and not directory or typ == stat.S_IFREG and directory):
                raise AcquisitionError("Refused ZIP link, encrypted member or special file.")
            target = tree.target(info.filename, directory, info.file_size)
            if target is not None and not directory:
                with archive.open(info, "r") as content:
                    _copy_exact(content, target, info.file_size, mode)


class _SafeTarInfo(tarfile.TarInfo):
    @classmethod
    def frombuf(cls, buf, encoding, errors):
        info = super().frombuf(buf, encoding, errors)
        if info.size < 0 or info.size > MAX_MEMBER:
            raise AcquisitionError("TAR member exceeds safe bounds.")
        if info.type == tarfile.GNUTYPE_SPARSE:
            raise AcquisitionError("Refused sparse TAR member.")
        if info.type in (tarfile.XHDTYPE, tarfile.XGLTYPE, tarfile.GNUTYPE_LONGNAME, tarfile.GNUTYPE_LONGLINK) and info.size > MAX_TAR_EXTENDED_HEADER:
            raise AcquisitionError("TAR extended header exceeds safe bounds.")
        return info


class _BoundedInput:
    def __init__(self, raw):
        self.raw = raw
        self.total = 0

    def read(self, size=-1):
        if size < 0:
            raise AcquisitionError("Unbounded TAR read refused.")
        data = self.raw.read(size)
        self.total += len(data)
        if self.total > MAX_EXPANDED + MAX_TAR_OVERHEAD:
            raise AcquisitionError("TAR decompressed stream exceeds bounds.")
        return data


def _extract_tar(path, tree, suffix):
    opener = gzip.open if suffix in (".tar.gz", ".tgz") else (
        bz2.open if suffix in (".tar.bz2", ".tbz2") else (
            lzma.open if suffix in (".tar.xz", ".txz") else open))
    with opener(path, "rb") as raw, tarfile.open(fileobj=_BoundedInput(raw), mode="r|", tarinfo=_SafeTarInfo) as archive:
        for info in archive:
            if not (info.isdir() or info.isfile()) or info.issparse():
                raise AcquisitionError("Refused TAR link, sparse member or special file.")
            target = tree.target(info.name, info.isdir(), info.size)
            if target is not None and info.isfile():
                source = archive.extractfile(info)
                if source is None:
                    raise AcquisitionError("Unreadable TAR member.")
                with source:
                    _copy_exact(source, target, info.size, info.mode)


def _extract(path, payload, suffix):
    tree = _ArchiveTree(payload)
    if suffix == ".zip":
        _extract_zip(path, tree)
    elif suffix in _ARCHIVES:
        _extract_tar(path, tree, suffix)
    else:
        raise AcquisitionError("Unsupported archive type.")
    if tree.bytes <= 0:
        raise AcquisitionError("Archive has no extracted files.")
    return tree.entries, tree.bytes


def _entry_hint(payload, engine, kind):
    files = []
    for path in payload.rglob("*"):
        if path.is_file():
            relative = path.relative_to(payload)
            files.append(relative)
    if not files:
        return None
    files.sort(key=lambda p: (len(p.parts), p.as_posix().casefold(), p.as_posix()))
    lower_engine = engine.casefold()
    if "byond" in lower_engine or "ss13" in lower_engine:
        wanted = (".dmb", ".dme")
        for suffix in wanted:
            for path in files:
                if path.suffix.lower() == suffix:
                    return path.as_posix()
    preferred = ("content.server.dll", "content.server.exe", "ss14.server.dll", "robust.server.dll",
                 "runserver.sh", "runserver.bat", "content.server.csproj")
    for name in preferred:
        for path in files:
            if path.name.lower() == name:
                return path.as_posix()
    for suffix in (".dmb", ".dme", ".csproj", ".sln"):
        for path in files:
            if path.suffix.lower() == suffix:
                return path.as_posix()
    return files[0].as_posix() if kind == "artifact" and len(files) == 1 else None


def _publish_noreplace(stage, target):
    # Windows rename is natively no-replace. Linux renameat2 and macOS
    # renamex_np give atomic no-clobber semantics, including an external race.
    # Do not fall back to POSIX rename that overwrites an empty destination.
    if os.name == "nt":
        os.rename(stage, target)
        return
    libc = ctypes.CDLL(None, use_errno=True)
    source, dest = os.fsencode(stage), os.fsencode(target)
    if sys.platform.startswith("linux") and hasattr(libc, "renameat2"):
        func = libc.renameat2
        func.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint]
        func.restype = ctypes.c_int
        status = func(-100, source, -100, dest, 1)
    elif sys.platform == "darwin" and hasattr(libc, "renamex_np"):
        func = libc.renamex_np
        func.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_uint]
        func.restype = ctypes.c_int
        status = func(source, dest, 4)
    else:
        raise AcquisitionError("Atomic non-overwriting publish is unavailable on this operating system.")
    if status:
        code = ctypes.get_errno()
        if code in (errno.ENOSYS, errno.EINVAL, errno.EOPNOTSUPP):
            raise AcquisitionError("Filesystem does not support atomic non-overwriting publish.")
        raise OSError(code, os.strerror(code), str(target))


def _slug(value):
    value = re.sub(r"[^a-z0-9_-]+", "-", str(value).casefold()).strip("_-")
    return value[:64] or "station"


def acquire(project, choice_id, root, emit=None):
    """Explicitly acquire a selected official artifact/source revision.

    Returns runtime directory, actual version, engine, kind, entry_hint and
    manifest path. Source is acquired, not compiled or immediately runnable.
    Every call rechecks official choice metadata and will not silently select
    a different release or overwrite a previous installation.
    """
    repo = _repo(project)
    if not isinstance(choice_id, str) or len(choice_id) > 512:
        raise AcquisitionError("Invalid selected acquisition choice.")
    # An exact default-branch commit stays selectable even if HEAD advances.
    # Validate the requested commit through the repository's official API.
    if choice_id.startswith("source-commit:"):
        sha = choice_id.split(":", 1)[1]
        _verify_repo(repo)
        if not _SHA.fullmatch(sha) or _commit(repo, sha) != sha:
            raise AcquisitionError("Selected source commit is unavailable.")
        selected = {"id": choice_id, "kind": "source", "version": sha,
                    "url": _source_url(repo, sha), "commit": sha}
    else:
        listings = _cdn_choices(project, repo) if choice_id.startswith("cdn:") else choices(project)
        selected = next((row for row in listings if row["id"] == choice_id), None)
        if selected is None:
            raise AcquisitionError("Selected release or asset is no longer available.")
    kind = selected["kind"]
    version = selected["version"]
    commit = None
    if kind == "source":
        commit = selected.get("commit") or _commit(repo, selected["ref"])
        url = _source_url(repo, commit)
        name = "source-" + commit[:12] + ".zip"
        expected_size = None
        expected_sha = None
    else:
        name = _asset_name(selected["asset_name"])
        url = selected["url"]
        expected_size = selected["size"]
        expected_sha = selected.get("sha")
    suffix = _suffix(name)
    if suffix is None:
        raise AcquisitionError("Selected artifact format is unsupported.")
    engine = str(project.get("engine") or project.get("family") or "unknown")
    base = Path(root).expanduser()
    base.mkdir(parents=True, exist_ok=True)
    base = base.resolve(strict=True)
    if not base.is_dir():
        raise AcquisitionError("Acquisition root is not a directory.")
    digest = hashlib.sha256((repo.casefold() + "\0" + choice_id).encode("utf-8")).hexdigest()[:16]
    target = base / (_slug(project.get("id") or repo) + "-" + _slug(version) + "-" + digest)
    if os.path.lexists(target):
        raise FileExistsError("This selected acquisition is already installed: " + str(target))
    if expected_size is not None and shutil.disk_usage(base).free < expected_size + 64 * BLOCK:
        raise AcquisitionError("Insufficient local disk space for download.")
    stage = Path(tempfile.mkdtemp(prefix=".station-acquire-", dir=base))
    published = False
    cache_directory = None
    try:
        payload = stage / "payload"
        payload.mkdir()
        archive_path = stage / ("download" + suffix)
        _emit(emit, "Downloading " + repo + " " + version)
        if expected_sha is not None and expected_size is not None:
            cache_directory = _cache_directory(base)
            count, actual_sha = _download_resumable(url, archive_path, expected_size, expected_sha, emit, cache_directory)
        else:
            _emit(emit, "No publisher SHA256 and exact size together; resume cache disabled")
            count, actual_sha = _download(url, archive_path, expected_size, expected_sha, emit)
        if suffix in _ARCHIVES:
            _emit(emit, "Inspecting and extracting verified archive bytes")
            entries, expanded = _extract(archive_path, payload, suffix)
            installed_kind = kind
        else:
            # A single binary/installer is retained as an inert artifact, not
            # treated as an installed runtime or launched.
            os.rename(archive_path, payload / name)
            entries, expanded = 1, count
            installed_kind = "artifact"
        hint = _entry_hint(payload, engine, installed_kind)
        manifest = {
            "schema": "station-runtime-acquisition.v1",
            "project_id": str(project.get("id") or repo),
            "project_name": str(project.get("name") or project.get("label") or repo),
            "runtime": "payload", "entry": hint,
            "acquired_at": datetime.now(timezone.utc).isoformat(),
            "repository": repo, "choice_id": choice_id, "kind": installed_kind,
            "requested_kind": kind, "version": version, "commit": commit,
            "provider": selected.get("provider", "github"), "platform": selected.get("platform"),
            "build_required": kind == "source",
            "source_submodules_included": False if kind == "source" else None,
            "source_notes": ("Pinned source archive; git submodule contents are not included. "
                             "Additional approved dependency acquisition/build may be required."
                             if kind == "source" else None),
            "engine": engine, "official_url": url, "asset_name": name,
            "download_bytes": count, "archive_sha256": actual_sha,
            "publisher_sha256": expected_sha,
            "publisher_digest_verified": expected_sha is not None,
            "resume_eligible": expected_sha is not None and expected_size is not None,
            "extracted_members": entries, "extracted_bytes": expanded,
            "entry_hint": hint, "runtime_relative": "payload",
            "archive_relative": archive_path.name if suffix in _ARCHIVES else None,
            "downloaded_code_executed": False, "compiled": False,
        }
        with (stage / "station-acquisition.json").open("x", encoding="utf-8", newline="\n") as output:
            json.dump(manifest, output, indent=2, ensure_ascii=False)
            output.write("\n")
            output.flush()
            os.fsync(output.fileno())
        _publish_noreplace(stage, target)
        published = True
        if cache_directory is not None:
            _remove_completed_cache(cache_directory, url, expected_sha, expected_size)
        _emit(emit, "Acquired " + repo + " " + version)
        return {
            "runtime": str(target / "payload"), "version": version, "engine": engine,
            "kind": installed_kind, "entry_hint": hint, "entry": hint,
            "manifest": str(target / "station-acquisition.json"), "commit": commit,
            "archive_sha256": actual_sha, "publisher_digest_verified": expected_sha is not None,
            "provider": selected.get("provider", "github"), "build_required": kind == "source",
            "project_id": str(project.get("id") or repo), "project_name": str(project.get("name") or project.get("label") or repo),
        }
    finally:
        if not published:
            shutil.rmtree(stage, ignore_errors=True)
