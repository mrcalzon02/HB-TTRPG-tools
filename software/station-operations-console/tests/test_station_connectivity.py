import json
import socket
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import station_connectivity as c


class ConnectivityTests(unittest.TestCase):
    def setUp(self):
        self.profile = {"engine": "ss14", "port": 12143, "status_port": 12144,
                        "bind": "127.0.0.1", "auth": 2, "name": "SECRET"}
        self.obs = {"identity": "verified", "tables": {"tcp": True, "tcp6": True, "udp": True, "udp6": True},
                    "sockets": [{"protocol": "udp", "port": 12143, "address": "127.0.0.1", "ownership": "target"},
                                {"protocol": "tcp", "port": 12144, "address": "0.0.0.0", "ownership": "target"}]}

    def test_actual_target_and_bind_mismatch(self):
        report = c.classify(self.profile, self.obs, {"verified": True, "mode": 0})
        self.assertEqual(report["endpoints"][0]["category"], "target-listener-observed")
        self.assertEqual(report["endpoints"][1]["category"], "target-bound-differently")
        self.assertEqual(report["auth"]["category"], "auth-mode-mismatch")
        self.assertEqual(report["external_reachability"], "not-tested")
        self.assertNotIn("127.0.0.1", json.dumps(report))
        self.assertNotIn("SECRET", json.dumps(report))

    def test_unverified_target_never_attributed(self):
        self.obs["identity"] = "identity-not-pinned"
        report = c.classify(self.profile, self.obs, {"verified": True, "mode": 2})
        self.assertEqual(report["endpoints"][0]["category"], "local-port-occupied-target-not-proven")
        self.assertEqual(report["auth"]["category"], "actual-auth-unknown")

    def test_missing_socket_distinguishes_incomplete_tables(self):
        self.obs["sockets"] = []
        self.obs["tables"]["tcp6"] = False
        report = c.classify(self.profile, self.obs)
        self.assertEqual(report["endpoints"][0]["category"], "no-local-socket-observed")
        self.assertEqual(report["endpoints"][1]["category"], "socket-observation-incomplete")

    def test_other_local_socket_never_claimed_conflict_or_external_reachability(self):
        self.obs["sockets"].append({"protocol": "udp", "port": 12143, "address": "::", "ownership": "different-owner"})
        report = c.classify(self.profile, self.obs)
        self.assertEqual(report["endpoints"][0]["category"], "target-and-other-local-sockets")
        self.assertIsNone(report["endpoints"][0]["observed"][1]["bind_match"])
        self.assertEqual(report["application_handshake"], "not-tested")

    def test_proc_parse_filters_nonlisteners(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "table"
            addr = "0100007F" if sys.byteorder == "little" else "7F000001"
            path.write_text("header\n"
                            f"0: {addr}:2F6F 00000000:0000 0A a b c 1000 0 123\n"
                            f"1: {addr}:2F6F 00000000:0000 01 a b c 1000 0 456\n")
            rows = c._table(path, "tcp", socket.AF_INET)
            self.assertEqual(rows, [{"protocol": "tcp", "port": 12143, "address": "127.0.0.1",
                                     "uid": 1000, "inode": 123}])

    def test_export_no_overwrite(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(c, "observe", return_value=self.obs):
            path = Path(directory) / "connectivity.json"
            result = c.export(self.profile, path)
            self.assertEqual(result["status"], "exported")
            data = path.read_text()
            self.assertNotIn("127.0.0.1", data)
            with self.assertRaises(FileExistsError):
                c.export(self.profile, path)
            self.assertEqual(path.read_text(), data)

if __name__ == "__main__":
    unittest.main()
