"""Offline station-console telemetry reader fixtures, not live player evidence."""
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import tempfile
import unittest

import station_live


def native_record(pid=None, instant=None):
    return {
        "schema": "station-console-live.v1",
        "generated_at_utc": (instant or datetime.now(timezone.utc)).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f") + "0+00:00",
        "pid": os.getpid() if pid is None else pid,
        "coordinate_space": "grid-local-units-or-map-world",
        "maps_truncated": False,
        "maps": [
            {
                "id": "1", "name": "Fixture map", "truncated": False,
                "grids": [
                    {
                        "id": "9", "name": "Fixture grid", "bounds": [0, 0, 2, 1],
                        "runs": [[0, 0, 2, 1]], "tiles": 2, "truncated": False,
                        "origin": [5.0, 6.0], "rotation": 0.0, "tile_size": 1,
                    },
                ],
            },
        ],
        "tile_legend": {"1": {"name": "Fixture tile", "color": "#aabbcc"}},
        "players": [
            {"id": "10", "name": "Synthetic fixture", "map_id": "1", "grid_id": "9",
             "x": 0.5, "y": 0.5},
        ],
    }


@unittest.skipUnless(os.name == "posix" and Path("/proc/self").exists(),
                     "native station telemetry reader requires Linux process ownership")
class StationLiveReaderFixtures(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        os.chmod(self.root, 0o700)
        self.path = self.root / "station-console-live.json"
        self.profile = {"data": str(self.root)}
        self.pid = os.getpid()

    def write(self, value):
        self.path.write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")
        os.chmod(self.path, 0o600)

    def read(self):
        return station_live.read(self.profile, self.pid)

    def refused(self):
        result = self.read()
        self.assertFalse(result["available"])
        self.assertTrue(result["reason"])
        self.assertFalse(result["maps"])
        self.assertFalse(result["players"])

    def test_fresh_same_owner_native_schema_fixture_is_parsed(self):
        # Synthetic fixture only; current test process owns the file and PID.
        # This does not establish that a station game or any actual player ran.
        self.write(native_record())
        result = self.read()
        self.assertTrue(result["available"], result["reason"])
        self.assertEqual(len(result["maps"]), 1)
        self.assertEqual(len(result["players"]), 1)
        self.assertEqual(result["players"][0]["name"], "Synthetic fixture")
        self.assertGreaterEqual(result["age_seconds"], 0)
        self.assertTrue(result["legend"])
        self.assertTrue(result["players"][0]["position_available"])
        self.assertEqual(result["players"][0]["coordinate_space"], "grid")

    def test_stale_native_record_not_accepted_even_with_current_mtime(self):
        self.write(native_record(instant=datetime.now(timezone.utc)-timedelta(hours=2)))
        self.refused()

    def test_wrong_pid_not_accepted(self):
        self.write(native_record(pid=self.pid+1))
        self.refused()

    def test_record_symlink_not_followed(self):
        target = self.root / "elsewhere.json"
        target.write_text(json.dumps(native_record()), encoding="utf-8")
        os.chmod(target, 0o600)
        self.path.symlink_to(target)
        self.refused()

    def test_malformed_and_wrong_schema_not_accepted(self):
        self.path.write_bytes(b'{"schema":')
        os.chmod(self.path, 0o600)
        self.refused()
        value = native_record()
        value["schema"] = "untrusted.other.v1"
        self.write(value)
        self.refused()

    def test_out_of_bounds_tile_run_not_accepted(self):
        value = native_record()
        value["maps"][0]["grids"][0]["runs"] = [[0, 0, 3, 1]]
        value["maps"][0]["grids"][0]["tiles"] = 3
        self.write(value)
        self.refused()

    def test_nonfinite_player_position_not_accepted(self):
        value = native_record()
        value["players"][0]["x"] = float("nan")
        self.write(value)
        self.refused()

    def test_truncated_map_retains_actual_player_without_fake_placement(self):
        value = native_record()
        value["maps"][0]["truncated"] = True
        value["players"][0]["grid_id"] = "999"
        self.write(value)
        result = self.read()
        self.assertTrue(result["available"], result["reason"])
        self.assertEqual(len(result["players"]), 1)
        self.assertFalse(result["players"][0]["position_available"])
        value["maps"][0]["truncated"] = False
        self.write(value)
        self.refused()

    def test_timestamp_must_match_file_and_observed_process_identity(self):
        value = native_record()
        self.write(value)
        old = self.path.stat().st_mtime - 60
        os.utime(self.path, (old, old))
        self.refused()
        value["process_start_ticks"] = 0
        self.write(value)
        self.refused()

    def test_oversized_snapshot_not_accepted(self):
        self.path.write_bytes(b" " * (station_live._MAX_BYTES + 1))
        os.chmod(self.path, 0o600)
        self.refused()

    def test_untrusted_world_writable_record_not_accepted(self):
        self.write(native_record())
        os.chmod(self.path, 0o666)
        self.refused()


if __name__ == "__main__":
    unittest.main()
