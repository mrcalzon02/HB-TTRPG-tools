"""Offline optional station-metrics persistence tests.
All readings and clocks are synthetic; no live host or native game is sampled.
"""
from datetime import datetime,timedelta,timezone
import errno
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import station_metrics as metrics


class Clock:
    def __init__(self,base=None):
        self.base=base or datetime(2027,1,1,tzinfo=timezone.utc)
        self.elapsed=0.0
    def monotonic(self):
        return self.elapsed
    def utc(self):
        return self.base+timedelta(seconds=self.elapsed)
    def advance(self,seconds):
        self.elapsed+=seconds


@unittest.skipUnless(os.name=="posix" and hasattr(os,"O_NOFOLLOW"),
                     "private ownership verified on POSIX only")
class MetricsPersistenceFixtures(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name).resolve()
        os.chmod(self.root,0o700)
        self.path=self.root/"metrics.json"
        self.clock=Clock()
        self.instances=[]

    def history(self,clock=None,**kwargs):
        clock=clock or self.clock
        ring=metrics.MetricsHistory(monotonic=clock.monotonic,utc_now=clock.utc,**kwargs)
        self.instances.append(ring)
        return ring

    def tearDown(self):
        for ring in self.instances:
            ring.disable_persistence(flush=False)

    def private_write(self,path,raw):
        path.write_bytes(raw)
        os.chmod(path,0o600)

    def test_save_restart_and_restore_exact_utc_null_and_profile_readings(self):
        first=self.history()
        self.assertTrue(first.configure_persistence(self.path)["enabled"])
        self.assertFalse(self.path.exists())
        self.assertTrue(first.record({"host":{"cpu":12,"rx":None},"profiles":{
            "fixture":{"pid":100,"process":{"cpu":50,"ram":77},
                       "native":{"available":True,"connected_sessions":3}}}}))
        self.assertEqual(self.path.stat().st_mode & 0o777,0o600)
        self.clock.advance(2)
        self.assertTrue(first.record({"host":{"cpu":13,"rx":4},"profiles":{
            "fixture":{"pid":None,"native":{"available":False}}}}))
        self.assertTrue(first.flush_persistence())
        self.assertFalse(first.disable_persistence()["enabled"])
        reboot=Clock(self.clock.base+timedelta(seconds=10))
        second=self.history(reboot)
        state=second.configure_persistence(self.path)
        self.assertTrue(state["enabled"])
        self.assertEqual(state["loaded_samples"],2)
        result=second.history()
        self.assertEqual([p["value"] for p in result["series"]["host.cpu"]],[12,13])
        self.assertEqual([p["value"] for p in result["series"]["host.rx"]],[None,4])
        self.assertEqual([p["value"] for p in result["series"][metrics.profile_key("fixture","players")]],[3,None])
        self.assertEqual(result["series"]["host.cpu"][0]["timestamp_utc"],"2027-01-01T00:00:00Z")
        self.assertTrue(second.record({"host":{"cpu":14}}))
        self.assertEqual([p["value"] for p in second.history("host.cpu")["points"]],[12,13,14])

    def test_retention_and_future_utc_filtered_without_inventing_samples(self):
        first=self.history()
        first.configure_persistence(self.path)
        first.record({"host":{"cpu":42}})
        first.disable_persistence()
        for offset in (25*3600,-3600):
            with self.subTest(offset=offset):
                ring=self.history(Clock(self.clock.base+timedelta(seconds=offset)))
                state=ring.configure_persistence(self.path)
                self.assertTrue(state["enabled"])
                self.assertEqual(state["filtered_samples"],1)
                self.assertEqual(ring.history()["sample_count"],0)
                # Do not rewrite file during this fixture's second recovery.
                ring.disable_persistence(flush=False)

    def test_malformed_private_history_quarantined_and_new_samples_recover(self):
        broken=b'{"schema": invalid'
        self.private_write(self.path,broken)
        ring=self.history()
        state=ring.configure_persistence(self.path)
        self.assertTrue(state["enabled"])
        self.assertTrue(state["recovered_malformed"])
        self.assertEqual(ring.history()["sample_count"],0)
        archived=list(self.root.glob("metrics.json.corrupt-*"))
        self.assertEqual(len(archived),1)
        self.assertEqual(archived[0].read_bytes(),broken)
        self.assertFalse(self.path.exists())
        self.assertTrue(ring.record({"host":{"cpu":9}}))
        current=json.loads(self.path.read_text(encoding="utf-8"))
        self.assertEqual(current["schema"],"station-metrics-persistence.v1")
        self.assertEqual(ring.history("host.cpu")["points"][0]["value"],9)
        self.assertEqual(archived[0].read_bytes(),broken)

    def test_invalid_metric_value_not_loaded(self):
        document={"schema":"station-metrics-persistence.v1",
            "saved_at_utc":"2027-01-01T00:00:00Z","keys":["host.cpu"],
            "samples":[["2027-01-01T00:00:00Z",[[0,True]],False]]}
        self.private_write(self.path,json.dumps(document).encode("utf-8"))
        ring=self.history()
        state=ring.configure_persistence(self.path)
        self.assertTrue(state["recovered_malformed"])
        self.assertEqual(ring.history("host.cpu")["points"],[])

    def test_symlink_or_nonprivate_history_never_followed_or_quarantined(self):
        target=self.root/"other.json"
        self.private_write(target,b"other user data")
        self.path.symlink_to(target)
        ring=self.history()
        state=ring.configure_persistence(self.path)
        self.assertFalse(state["enabled"])
        self.assertEqual(target.read_bytes(),b"other user data")
        self.assertTrue(self.path.is_symlink())
        self.path.unlink()
        self.private_write(self.path,b"not private")
        os.chmod(self.path,0o644)
        state=ring.configure_persistence(self.path)
        self.assertFalse(state["enabled"])
        self.assertEqual(self.path.read_bytes(),b"not private")
        self.assertEqual(list(self.root.glob("metrics.json.corrupt-*")),[])

    def test_conflicting_manager_lifetime_lock_refused_then_released(self):
        first=self.history()
        second=self.history()
        self.assertTrue(first.configure_persistence(self.path)["enabled"])
        state=second.configure_persistence(self.path)
        self.assertFalse(state["enabled"])
        self.assertIn("Another manager",state["last_error"])
        first.disable_persistence(flush=False)
        self.assertTrue(second.configure_persistence(self.path)["enabled"])

    def test_disk_error_preserves_accepted_live_measurement(self):
        ring=self.history()
        ring.configure_persistence(self.path)
        with patch.object(metrics,"_atomic_save_history",side_effect=OSError(errno.ENOSPC,"disk full")):
            self.assertTrue(ring.record({"host":{"cpu":71}}))
        self.assertFalse(self.path.exists())
        self.assertEqual(ring.history("host.cpu")["points"][0]["value"],71)
        self.assertIn("disk full",ring.persistence_status()["last_error"])
        self.assertTrue(ring.flush_persistence())
        self.assertIsNone(ring.persistence_status()["last_error"])

    def test_serialized_file_limit_refuses_save_without_losing_memory(self):
        ring=self.history()
        ring.configure_persistence(self.path)
        with patch.object(metrics,"MAX_PERSIST_BYTES",100):
            self.assertTrue(ring.record({"host":{"cpu":41}}))
            self.assertFalse(self.path.exists())
            self.assertIn("file limit",ring.persistence_status()["last_error"])
        self.assertEqual(ring.history("host.cpu")["points"][0]["value"],41)
        self.assertTrue(ring.flush_persistence())

    def test_disable_and_reenable_same_history_does_not_duplicate_samples(self):
        ring=self.history()
        ring.configure_persistence(self.path)
        ring.record({"host":{"cpu":53}})
        ring.disable_persistence()
        state=ring.configure_persistence(self.path)
        self.assertEqual(state["loaded_samples"],0)
        self.assertEqual(ring.history()["sample_count"],1)

    def test_quarantine_limit_preserves_original_instead_of_deleting(self):
        for i in range(metrics.MAX_QUARANTINES):
            self.private_write(self.root/("metrics.json.corrupt-"+str(i)),b"retained")
        broken=b'malformed metrics file'
        self.private_write(self.path,broken)
        ring=self.history()
        state=ring.configure_persistence(self.path)
        self.assertFalse(state["enabled"])
        self.assertIn("quarantine limit",state["last_error"])
        self.assertEqual(self.path.read_bytes(),broken)

    def test_expired_history_pruned_from_next_durable_save(self):
        ring=self.history(retention_seconds=6)
        ring.configure_persistence(self.path)
        ring.record({"host":{"cpu":12}})
        self.clock.advance(8)
        self.assertTrue(ring.flush_persistence())
        persisted=json.loads(self.path.read_text(encoding="utf-8"))
        self.assertEqual(persisted["samples"],[])
        self.assertEqual(ring.history()["sample_count"],0)


if __name__=="__main__":
    unittest.main()
