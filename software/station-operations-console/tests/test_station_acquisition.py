"""Offline station acquisition tests. No external download or code execution."""
import hashlib
import io
import json
import os
from pathlib import Path
import stat
import tarfile
import tempfile
import unittest
from unittest.mock import patch
import zipfile

import station_acquisition as sa


class AcquisitionFixtures(unittest.TestCase):
    def test_official_cdn_selection_and_wrong_host_rejected(self):
        version = "a" * 40
        good = "https://wizards.cdn.spacestation14.com/fork/wizards/version/" + version + "/file/SS14.Server_linux-x64.zip"
        manifest = {"builds": {
            version: {"time": "2027-01-01T00:00:00Z", "server": {"linux-x64": {
                "url": good, "sha256": "A" * 64, "size": 900}}},
            "wrong": {"server": {"linux-x64": {
                "url": "https://example.invalid/anything.zip", "sha256": "B" * 64, "size": 900}}},
        }}
        project = {"repo": "space-wizards/space-station-14", "engine": "SS14"}
        with patch.object(sa, "_json", return_value=manifest), patch.object(sa, "_local_platform", return_value="linux-x64"):
            rows = sa._cdn_choices(project, sa._repo(project))
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["url"], good)
            self.assertEqual(rows[0]["sha"], "a" * 64)
            self.assertEqual(rows[0]["id"], "cdn:wizards:linux-x64:" + version)
            self.assertEqual(sa._cdn_choices({"repo": "someone/other"}, "someone/other"), [])
        with self.assertRaises(sa.AcquisitionError):
            sa._safe_url("http://github.com/owner/repo")
        with self.assertRaises(sa.AcquisitionError):
            sa._asset_url("owner/repo", "v1", "Server.zip",
                "https://github.com/owner/repo/releases/download/V1/Server.zip")

    def test_zip_safe_extract_and_refuse_bad_members(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            safe = base / "safe.zip"
            with zipfile.ZipFile(safe, "w") as z:
                z.writestr("server/Content.Server.dll", b"not executable fixture bytes")
            output = base / "payload"
            output.mkdir()
            self.assertEqual(sa._extract(safe, output, ".zip"), (1, len(b"not executable fixture bytes")))
            self.assertTrue((output / "server" / "Content.Server.dll").is_file())
            for i, names in enumerate((("../escape",), ("C:/escape",), ("A.txt", "a.txt"))):
                archive = base / ("bad" + str(i) + ".zip")
                with zipfile.ZipFile(archive, "w") as z:
                    for name in names:
                        z.writestr(name, b"bad")
                dest = base / ("bad" + str(i))
                dest.mkdir()
                with self.assertRaises(sa.AcquisitionError):
                    sa._extract(archive, dest, ".zip")
            symlink = base / "link.zip"
            with zipfile.ZipFile(symlink, "w") as z:
                info = zipfile.ZipInfo("link")
                info.create_system = 3
                info.external_attr = (stat.S_IFLNK | 0o777) << 16
                z.writestr(info, "../escape")
            dest = base / "links"
            dest.mkdir()
            with self.assertRaises(sa.AcquisitionError):
                sa._extract(symlink, dest, ".zip")
            self.assertFalse((base / "escape").exists())

    def test_tar_safe_extract_and_reject_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            good = base / "good.tar.gz"
            with tarfile.open(good, "w:gz") as tar:
                info = tarfile.TarInfo("project/main.dme")
                info.size = 3
                tar.addfile(info, io.BytesIO(b"abc"))
            dest = base / "good"
            dest.mkdir()
            self.assertEqual(sa._extract(good, dest, ".tar.gz"), (1, 3))
            self.assertEqual((dest / "project/main.dme").read_bytes(), b"abc")
            bad = base / "bad.tar"
            with tarfile.open(bad, "w") as tar:
                info = tarfile.TarInfo("hard")
                info.type = tarfile.LNKTYPE
                info.linkname = "../outside"
                tar.addfile(info)
            dest = base / "bad"
            dest.mkdir()
            with self.assertRaises(sa.AcquisitionError):
                sa._extract(bad, dest, ".tar")

    def test_download_rejects_hash_or_size_mismatch(self):
        class Response(io.BytesIO):
            def __init__(self):
                super().__init__(b"actual bytes")
                self.headers = {"Content-Length": "12"}
            def geturl(self):
                return "https://github.com/owner/repo/releases/download/v1/file.zip"
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            with patch.object(sa, "_open", side_effect=lambda *args: Response()):
                n, digest = sa._download("https://github.com/owner/repo/releases/download/v1/file.zip",
                    base / "good", 12, hashlib.sha256(b"actual bytes").hexdigest(), None)
                self.assertEqual(n, 12)
                self.assertEqual(digest, hashlib.sha256(b"actual bytes").hexdigest())
                with self.assertRaises(sa.AcquisitionError):
                    sa._download("https://github.com/owner/repo/releases/download/v1/file.zip",
                        base / "bad", 12, "0" * 64, None)
                with self.assertRaises(sa.AcquisitionError):
                    sa._download("https://github.com/owner/repo/releases/download/v1/file.zip",
                        base / "wrong-size", 11, None, None)

    def test_acquire_mocked_official_release_manifest_and_no_overwrite(self):
        row = {"id":"asset:1:2", "kind":"release", "version":"v1.2.3",
               "asset_name":"Server.zip", "size":1, "url":"https://github.com/owner/repo/releases/download/v1.2.3/Server.zip"}
        project = {"id":"fixture", "name":"Fixture Station", "repo":"owner/repo", "engine":"SS14"}
        def fake_download(url, path, size, sha, emit):
            with zipfile.ZipFile(path, "w") as z:
                z.writestr("Content.Server.dll", b"fixture")
            data = path.read_bytes()
            return len(data), hashlib.sha256(data).hexdigest()
        with tempfile.TemporaryDirectory() as tmp, patch.object(sa, "choices", return_value=[row]), patch.object(sa, "_download", side_effect=fake_download):
            try:
                result = sa.acquire(project, row["id"], tmp, None)
            except sa.AcquisitionError as exc:
                if "atomic" in str(exc).lower():
                    self.skipTest("Platform has no atomic no-replace publish")
                raise
            runtime = Path(result["runtime"])
            receipt = Path(result["manifest"])
            self.assertEqual(receipt.parent, runtime.parent)
            self.assertEqual(receipt.name, "station-acquisition.json")
            data = json.loads(receipt.read_text(encoding="utf-8"))
            self.assertEqual(data["schema"], "station-runtime-acquisition.v1")
            self.assertEqual(data["runtime"], "payload")
            self.assertEqual(data["project_id"], "fixture")
            self.assertEqual(data["version"], "v1.2.3")
            self.assertFalse(data["downloaded_code_executed"])
            self.assertEqual(result["entry_hint"], "Content.Server.dll")
            with self.assertRaises(FileExistsError):
                sa.acquire(project, row["id"], tmp, None)
            self.assertEqual((runtime / "Content.Server.dll").read_bytes(), b"fixture")


if __name__ == "__main__":
    unittest.main()
