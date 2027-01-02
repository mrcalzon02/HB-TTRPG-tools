"""Offline fake-clock tests for the station metrics history.
The values below are synthetic input fixtures, never host/game observations.
"""
from datetime import datetime,timedelta,timezone
from concurrent.futures import ThreadPoolExecutor
import unittest

from station_metrics import MetricsHistory, profile_key


class Clock:
    def __init__(self):
        self.elapsed=0.0
        self.base=datetime(2027,1,1,tzinfo=timezone.utc)
    def monotonic(self):
        return self.elapsed
    def utc(self):
        return self.base+timedelta(seconds=self.elapsed)
    def advance(self,seconds):
        self.elapsed+=seconds


def values(result,key):
    return [p["value"] for p in result["series"][key]]


class MetricsHistoryFixtures(unittest.TestCase):
    def setUp(self):
        self.clock=Clock()
        self.history=MetricsHistory(monotonic=self.clock.monotonic,utc_now=self.clock.utc)

    def test_actual_units_native_counts_and_process_start_uptime(self):
        birth=(self.clock.base-timedelta(seconds=60)).timestamp()
        sample={
            "host":{"cpu":32.5,"ram_total":16384,"ram_used":4096,"swap_used":17,
                    "disk_free":100,"rx":2.0,"tx":3.0},
            "profiles":[{"id":"fixture","pid":123,
                "process":{"pid":123,"cpu":240.5,"ram":512,"start_epoch":birth},
                "native":{"available":True,"connected_sessions":3,"unplaced_players":1,
                          "maps_truncated":False,"maps":[{"id":"1"},{"id":"2"}],"tick_rate":60.0}}],
        }
        self.assertTrue(self.history.record(sample))
        result=self.history.history()
        self.assertEqual(values(result,"host.cpu"),[32.5])
        self.assertEqual(result["units"]["host.ram_used"],"MiB")
        self.assertEqual(result["units"]["host.rx"],"KiB/s")
        self.assertEqual(result["units"]["host.disk_free"],"GiB")
        for key,expected in (("pid",123),("cpu",240.5),("ram",512),("players",3),
                             ("maps",2),("tick_rate",60),("uptime",60),("unplaced_players",1)):
            self.assertEqual(values(result,profile_key("fixture",key)),[expected])
        self.assertEqual(result["series"]["host.cpu"][0]["timestamp_utc"],"2027-01-01T00:00:00Z")

    def test_two_second_throttle_and_stopped_native_gaps(self):
        self.assertTrue(self.history.record({"host":{"cpu":10,"rx":1},"profiles":{
            "test":{"pid":55,"process":{"cpu":1,"ram":2},
                    "live":{"available":True,"connected_sessions":0,"maps_truncated":False,"maps":[]}}}}))
        self.clock.advance(1.9)
        self.assertFalse(self.history.record({"host":{"cpu":99}}))
        self.clock.advance(.1)
        self.assertTrue(self.history.record({"host":{"cpu":20,"rx":None},"profiles":{
            "test":{"pid":None,"process":{"cpu":999,"ram":999},
                    "live":{"available":False,"connected_sessions":999,"tick_rate":999}}}}))
        result=self.history.history()
        self.assertEqual(values(result,"host.cpu"),[10,20])
        self.assertEqual(values(result,"host.rx"),[1,None])
        self.assertEqual(values(result,profile_key("test","players")),[0,None])
        self.assertEqual(values(result,profile_key("test","cpu")),[1,None])
        self.assertEqual(values(result,profile_key("test","tick_rate")),[None,None])

    def test_incomplete_native_catalogue_and_wrong_pid_not_measurements(self):
        self.assertTrue(self.history.record({"profiles":[{"id":"test","pid":100,
            "process":{"pid":99,"cpu":50,"ram":100},
            "native":{"available":True,"pid":99,"connected_sessions":5,"tick_rate":60}}]}))
        self.clock.advance(2)
        self.assertTrue(self.history.record({"profiles":[{"id":"test","pid":100,
            "process":{"cpu":50,"ram":100},
            "native":{"available":True,"connected_sessions":4,"maps_truncated":True,"maps":[{"id":"1"}]}}]}))
        result=self.history.history()
        self.assertEqual(values(result,profile_key("test","cpu")),[None,50])
        self.assertEqual(values(result,profile_key("test","players")),[None,4])
        self.assertEqual(values(result,profile_key("test","maps")),[None,None])
        self.assertEqual(values(result,profile_key("test","tick_rate")),[None,None])

    def test_non_numeric_invalid_values_remain_null_no_inferred_uptime(self):
        self.assertTrue(self.history.record({"host":{"cpu":True,"ram_used":-1,"rx":float("nan"),
            "tx":10**1000},"profiles":[{"id":"test","pid":5,
              "started_at_utc":"2020-01-01T00:00:00Z",
              "process":{"cpu":float("inf"),"ram":"1"},
              "native":{"available":True,"connected_sessions":True,"tick_rate":-1}}]}))
        result=self.history.history()
        for key in ("host.cpu","host.ram_used","host.rx","host.tx",
                    profile_key("test","uptime"),profile_key("test","cpu"),
                    profile_key("test","ram"),profile_key("test","players"),profile_key("test","tick_rate")):
            self.assertEqual(values(result,key),[None])

    def test_explicit_observed_process_start_time(self):
        start=(self.clock.base-timedelta(seconds=15)).isoformat()
        self.assertTrue(self.history.record({"profiles":{"test":{"pid":5,
            "process":{"started_at_utc":start}}}}))
        self.assertEqual(self.history.history(profile_key("test","uptime"))["points"][0]["value"],15)

    def test_capacity_and_retention_limits(self):
        ring=MetricsHistory(retention_seconds=6,max_samples=2,max_values=100,max_series=100,
                            monotonic=self.clock.monotonic,utc_now=self.clock.utc)
        for value in (10,20,30):
            self.assertTrue(ring.record({"host":{"cpu":value}}))
            self.clock.advance(2)
        result=ring.history("host.cpu")
        self.assertEqual([x["value"] for x in result["points"]],[20,30])
        self.assertEqual(result["stored_samples"],2)
        self.assertEqual(result["dropped_for_capacity"],1)
        self.clock.advance(10)
        self.assertEqual(ring.history("host.cpu")["points"],[])
        self.assertEqual(ring.history()["stored_samples"],0)

    def test_value_and_series_budget_under_profile_churn(self):
        ring=MetricsHistory(max_values=30,max_series=20,
                            monotonic=self.clock.monotonic,utc_now=self.clock.utc)
        self.assertTrue(ring.record({"profiles":{"one":{"pid":100}}}))
        self.clock.advance(2)
        self.assertTrue(ring.record({"profiles":{"two":{"pid":101}}}))
        result=ring.history()
        self.assertEqual(result["stored_samples"],1)
        self.assertNotIn(profile_key("one","pid"),result["keys"])
        self.assertEqual(values(result,profile_key("two","pid")),[101])

    def test_downsample_preserves_actual_extreme_and_missing_gap(self):
        for i in range(20):
            value=100 if i==7 else None if i==8 else i
            self.assertTrue(self.history.record({"host":{"cpu":value}}))
            self.clock.advance(2)
        result=self.history.history("host.cpu",max_points=8)
        actual=[p["value"] for p in result["points"]]
        self.assertLessEqual(len(actual),8)
        self.assertIn(100,actual)
        self.assertIn(None,actual)
        self.assertEqual(actual[0],0)
        self.assertEqual(actual[-1],19)
        self.assertTrue(result["downsampled"])

    def test_duplicate_profile_identity_is_unavailable_not_arbitrary_first(self):
        self.assertTrue(self.history.record({"profiles":[
            {"id":"a/b","pid":1,"cpu":10},
            {"id":"a/b","pid":2,"cpu":20}]}))
        result=self.history.history()
        self.assertTrue(result["profiles_truncated"])
        self.assertEqual(values(result,profile_key("a/b","pid")),[None])

    def test_thread_safe_throttle_and_copy_of_return_values(self):
        with ThreadPoolExecutor(max_workers=8) as pool:
            accepted=list(pool.map(lambda _:self.history.record({"host":{"cpu":42}}),range(16)))
        self.assertEqual(sum(accepted),1)
        result=self.history.history("host.cpu")
        result["points"][0]["value"]=999
        self.assertEqual(self.history.history("host.cpu")["points"][0]["value"],42)


if __name__=="__main__":
    unittest.main()
