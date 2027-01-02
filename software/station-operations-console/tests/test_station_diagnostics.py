import json
import os
from pathlib import Path
import stat
import tempfile
import unittest

import station_diagnostics as d


class DiagnosticTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)
        self.snapshot = {
            "host": {"cpu": 11.5, "ram_total": 8000, "disk_free": 10, "ips": ["192.168.1.2"],
                     "rx": float("nan"), "tx": "SECRET", "hostname": "private"},
            "profiles": {"PRIVATE_PROFILE_NAME": {"engine": "ss14", "state": "running",
                "version": "0.2.21+private-SECRET", "pid": 1, "game_port": 12143,
                "auth_port": "SECRET", "engine_ready": True,
                "process": {"cpu": 1.2, "ram": 800, "players": 3, "args": ["secret"], "cwd": "/secret"},
                "name": "SECRET", "path": "/secret", "players": ["PERSON", "OTHER"]}},
            "listeners": [{"protocol": "tcp", "port": 12143, "address": "192.168.1.2"},
                          "udp 0.0.0.0:12143", "tcp secret:443", "https://secret"],
            "services": {"dotnet": {"state": "active", "command": "SECRET"}, "private": "SECRET"},
            "logs": ["SECRET"], "token": "SECRET",
        }

    def test_export_real_typed_json_no_sensitive_data(self):
        result = d.export(self.snapshot, self.root / "report.json")
        file = self.root / "report.json"
        data = file.read_text()
        report = json.loads(data)
        self.assertEqual(result["status"], "exported")
        self.assertEqual(report["schema"], "station-console-diagnostics.v1")
        self.assertEqual(report["host"]["cpu"], 11.5)
        self.assertIsNone(report["host"]["rx"])
        self.assertIsNone(report["host"]["tx"])
        self.assertEqual(report["profiles"][0]["version"], "0.2.21")
        self.assertEqual(report["profiles"][0]["process"]["players"], 3)
        self.assertEqual(report["ports"], [{"port": 12143, "protocol": "tcp"},
                                          {"port": 12143, "protocol": "udp"}])
        self.assertEqual(report["services"], {"dotnet": {"state": "active"}})
        for secret in ("SECRET", "/secret", "192.168.1.2", "PRIVATE_PROFILE_NAME", "PERSON", "private-"):
            self.assertNotIn(secret, data)
        self.assertEqual(stat.S_IMODE(file.stat().st_mode), 0o600)

    def test_no_overwrite(self):
        target = self.root / "report.json"
        target.write_text("retained")
        with self.assertRaises(FileExistsError):
            d.export(self.snapshot, target)
        self.assertEqual(target.read_text(), "retained")
        self.assertEqual(list(self.root.iterdir()), [target])

    def test_symlink_destination_held(self):
        actual = self.root / "actual"
        actual.write_text("retained")
        target = self.root / "report.json"
        target.symlink_to(actual)
        with self.assertRaises(FileExistsError):
            d.export(self.snapshot, target)
        self.assertEqual(actual.read_text(), "retained")

    def test_symlink_directory_held(self):
        target = self.root / "actual"
        target.mkdir()
        link = self.root / "link"
        link.symlink_to(target, target_is_directory=True)
        with self.assertRaises(OSError):
            d.export(self.snapshot, link / "report.json")
        self.assertEqual(list(target.iterdir()), [])

    def test_world_writable_parent_held(self):
        p = self.root / "shared"
        p.mkdir()
        p.chmod(0o777)
        with self.assertRaises(ValueError):
            d.export(self.snapshot, p / "report.json")

    def test_invalid_values_and_cap(self):
        src = {"profiles": [{"engine": {"bad": "SECRET"}, "state": "secret",
                             "version": "credential_123", "pid": True, "port": False,
                             "process": {"ram": -10, "cpu": 1000001}}] * 200}
        result = d.build_snapshot(src)
        self.assertTrue(result["profiles_truncated"])
        self.assertEqual(len(result["profiles"]), d.MAX_PROFILES)
        first = result["profiles"][0]
        self.assertEqual(first["engine"], "unknown")
        self.assertEqual(first["state"], "unknown")
        self.assertIsNone(first["version"])
        self.assertNotIn("pid", first["process"])
        self.assertIsNone(first["process"]["ram"])
        self.assertIsNone(first["process"]["cpu"])
        self.assertNotIn("port", first)

    def test_multicore_process_cpu_and_connectivity_allowlist(self):
        src={"host":{"cpu":101.5},"profiles":[{"engine":"ss14","process":{"cpu":101.5}}],
             "local_connectivity":{"engine":"ss14","identity":"verified","external_reachability":"SECRET",
                 "endpoints":[{"role":"game","port":12143,"protocol":"udp","category":"target-listener-observed",
                               "configured_bind_scope":"loopback","table_complete":True,
                               "observed":[{"scope":"loopback","family":4,"ownership":"target","bind_match":True,"address":"SECRET"}],"token":"SECRET"}],
                 "auth":{"configured":1,"category":"actual-auth-unknown","password":"SECRET"}}}
        result=d.build_snapshot(src)
        self.assertIsNone(result["host"]["cpu"])
        self.assertEqual(result["profiles"][0]["process"]["cpu"],101.5)
        self.assertEqual(result["local_connectivity"]["external_reachability"],"not-tested")
        self.assertEqual(result["local_connectivity"]["endpoints"][0]["observed"][0]["ownership"],"target")
        self.assertNotIn("SECRET",json.dumps(result))

if __name__ == "__main__":
    unittest.main()
