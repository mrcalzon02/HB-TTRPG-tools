import json
import os
from pathlib import Path
import stat
import tempfile
import unittest

import station_portable_profile as p


class PortableProfileTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.profile = {"engine": "ss14", "port": 12143, "status_port": 12144,
                        "auth": 2, "bind": "192.168.0.159", "map": "AsterReach",
                        "preset": "Extended", "cpus": 2.5, "memory": 8192,
                        "whitelist": True, "advertise": False, "persistence": True,
                        "autosave": True, "pause": False, "rotation": True,
                        "admin_control": True, "operator_control": False,
                        "name": "SECRET", "runtime": "/home/SECRET", "data": "/data/SECRET",
                        "args": "--password SECRET", "token": "SECRET"}

    def test_portable_roundtrip_preview_only(self):
        target = self.root / "profile.json"
        result = p.export(self.profile, target)
        self.assertEqual(result["status"], "exported")
        self.assertEqual(stat.S_IMODE(target.stat().st_mode), 0o600)
        original = target.read_bytes()
        for secret in (b"SECRET", b"192.168.0.159", b"/home/", b"password"):
            self.assertNotIn(secret, original)
        report = p.preview_import(target)
        self.assertEqual(report["status"], "preview-only")
        self.assertFalse(report["saved"])
        self.assertFalse(report["started"])
        self.assertEqual(report["profile"]["bind_scope"], "specific")
        self.assertEqual(report["profile"]["map"], "AsterReach")
        self.assertEqual(report["profile"]["cpus"], 2.5)
        self.assertEqual(report["profile"]["memory"], 8192)
        self.assertEqual(report["profile"]["auth"], 2)
        self.assertTrue(report["profile"]["admin_control"])
        self.assertIn("review-local-control-authority", report["required_local_choices"])
        self.assertEqual(target.read_bytes(), original)

    def test_untrusted_values_dropped_on_export(self):
        cfg = dict(self.profile, map="../../secret.yml", preset="/private/secret", cpus=float("nan"),
                   memory=-1, port=True, auth=True, whitelist="SECRET", advertise=1)
        result = p.sanitize(cfg)["profile"]
        for field in ("map", "preset", "cpus", "memory", "port", "auth", "whitelist", "advertise"):
            self.assertNotIn(field, result)

    def test_existing_destination_unchanged(self):
        target = self.root / "profile.json"
        target.write_text("keep")
        with self.assertRaises(FileExistsError):
            p.export(self.profile, target)
        self.assertEqual(target.read_text(), "keep")
        self.assertEqual(list(self.root.iterdir()), [target])

    def test_symlink_hardlink_refused(self):
        target = self.root / "profile.json"
        p.export(self.profile, target)
        link = self.root / "link.json"
        link.symlink_to(target)
        with self.assertRaises(OSError):
            p.preview_import(link)
        link.unlink()
        os.link(target, link)
        with self.assertRaises(ValueError):
            p.preview_import(target)
        with self.assertRaises(ValueError):
            p.preview_import(link)

    def test_private_file_required(self):
        target = self.root / "profile.json"
        p.export(self.profile, target)
        target.chmod(0o644)
        with self.assertRaises(ValueError):
            p.preview_import(target)

    def test_invalid_import_never_applies(self):
        target = self.root / "profile.json"
        cases = [
            {"schema": p.SCHEMA, "profile": {"engine": "ss14", "bind_scope": "loopback", "args": "SECRET"}},
            {"schema": p.SCHEMA, "profile": {"engine": "ss14", "bind_scope": "loopback", "map": "/secret"}},
            {"schema": p.SCHEMA, "profile": {"engine": "ss14", "bind_scope": "loopback", "auth": True}},
            {"schema": p.SCHEMA, "profile": {"engine": "ss14", "bind_scope": "loopback", "cpus": 10**200}},
        ]
        for row in cases:
            target.write_text(json.dumps(row))
            target.chmod(0o600)
            with self.assertRaises(ValueError):
                p.preview_import(target)
        target.write_text('{"schema":"station-console-portable-profile.v1","profile":{"engine":"ss14","engine":"byond","bind_scope":"loopback"}}')
        with self.assertRaises(ValueError):
            p.preview_import(target)

if __name__ == "__main__":
    unittest.main()
