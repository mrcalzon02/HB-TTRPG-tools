"""Offline CSV export tests: synthetic metrics only, no host/game sampling."""
import csv
import io
import math
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import station_metrics_export as export


def point(timestamp,value):
    return {"timestamp_utc":timestamp,"value":value}


T0="2027-01-01T00:00:00.1234567Z"
T1="2027-01-01T00:00:02Z"
T2="2027-01-01T00:00:04+00:00"


def snapshot():
    return {
        "sample_count":3,"range_seconds":60,"downsampled":False,
        "units":{"host.cpu":"%","host.ram_used":"MiB"},
        "series":{
            "host.cpu":[point(T0,10),point(T1,None),point(T2,20)],
            "host.ram_used":[point(T0,None),point(T1,None),point(T2,None)],
        },
    }


class MetricsCsvFixtures(unittest.TestCase):
    def test_actual_timestamps_null_blanks_and_observed_aggregates(self):
        result=export.build_csv(snapshot())
        rows=list(csv.DictReader(io.StringIO(result["history_csv"])))
        cpu=[r for r in rows if r["metric"]=="host.cpu"]
        self.assertEqual([r["timestamp_utc"] for r in cpu],[T0,T1,T2])
        self.assertEqual([r["value"] for r in cpu],["10","","20"])
        aggregate=result["aggregates"]["host.cpu"]
        self.assertEqual((aggregate["observed_count"], aggregate["missing_count"]),(2,1))
        self.assertEqual((aggregate["min"],aggregate["max"],aggregate["mean"]),(10,20,15))
        self.assertEqual(aggregate["coverage"],"full_retained_range")
        absent=result["aggregates"]["host.ram_used"]
        self.assertEqual(absent["observed_count"],0)
        self.assertEqual(absent["missing_count"],3)
        self.assertIsNone(absent["min"])
        self.assertIsNone(absent["max"])
        self.assertIsNone(absent["mean"])
        summary=list(csv.DictReader(io.StringIO(result["summary_csv"])))
        row=next(x for x in summary if x["metric"]=="host.ram_used")
        self.assertEqual((row["min"],row["max"],row["mean"]),("","",""))
        self.assertEqual(result["exported_rows"],6)

    def test_nonfinite_values_never_create_numeric_statistics(self):
        source={"sample_count":4,"downsampled":False,
            "series":{"host.cpu":[point(T0,float("nan")),point(T1,float("inf")),point(T2,0),
                                   point("2027-01-01T00:00:06Z",None)]}}
        result=export.build_csv(source)
        aggregate=result["aggregates"]["host.cpu"]
        self.assertEqual(aggregate["nonfinite_count"],2)
        self.assertEqual(aggregate["missing_count"],1)
        self.assertEqual(aggregate["observed_count"],1)
        self.assertEqual((aggregate["min"],aggregate["max"],aggregate["mean"]),(0,0,0))
        rows=list(csv.DictReader(io.StringIO(result["history_csv"])))
        self.assertEqual([r["value"] for r in rows],["","","0",""])

    def test_downsampled_range_is_not_falsely_complete(self):
        source={"sample_count":100,"range_seconds":3600,"downsampled":True,
            "series":{"host.cpu":[point(T0,2),point(T2,8)]}}
        result=export.build_csv(source)
        aggregate=result["aggregates"]["host.cpu"]
        self.assertEqual(aggregate["coverage"],"exported_observations_only")
        self.assertEqual(aggregate["observed_count"],2)
        self.assertEqual((aggregate["min"],aggregate["max"],aggregate["mean"]),(2,8,5))
        self.assertEqual(result["retained_sample_count"],100)

    def test_invalid_nonnumeric_utc_or_spreadsheet_formula_refused(self):
        for source in (
            {"series":{"host.cpu":[point(T0,"12")]}},
            {"series":{"host.cpu":[point("2027-01-01T00:00:00-09:00",12)]}},
            {"series":{"=danger":[point(T0,12)]}},
            {"series":{"host.cpu":[point(T0,True)]}},
            {"sample_count":0,"series":{"host.cpu":[point(T0,1)]}},
        ):
            with self.subTest(source=source):
                with self.assertRaises(export.MetricsExportError):
                    export.build_csv(source)

    def test_large_finite_values_have_finite_mean(self):
        result=export.build_csv({"series":{"host.cpu":[point(T0,1e308),point(T1,1e308)]}})
        mean=result["aggregates"]["host.cpu"]["mean"]
        self.assertTrue(math.isfinite(mean))
        self.assertEqual(mean,1e308)

    def test_export_point_and_byte_limits(self):
        with patch.object(export,"MAX_EXPORT_ROWS",2):
            with self.assertRaises(export.MetricsExportError):
                export.build_csv(snapshot())
        with patch.object(export,"MAX_EXPORT_BYTES",15):
            with self.assertRaises(export.MetricsExportError):
                export.build_csv(snapshot())

    def test_public_history_api_and_atomic_explicit_destination(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            history=root/"history.csv"
            summary=root/"summary.csv"
            with patch.object(export.station_metrics,"history",return_value=snapshot()) as reader:
                result=export.export_csv(history,"host.cpu",60,3)
                reader.assert_called_once_with("host.cpu",60,3)
                self.assertEqual(result["file"],str(history.resolve()))
                self.assertEqual(result["view"],"history")
                self.assertEqual(result["aggregates"]["host.cpu"]["observed_count"],2)
                original=history.read_bytes()
                with self.assertRaises(FileExistsError):
                    export.export_csv(history,"host.cpu",60,3)
                self.assertEqual(history.read_bytes(),original)
                result=export.export_csv(summary,view="summary")
                self.assertEqual(result["view"],"summary")
                columns=next(csv.reader(io.StringIO(summary.read_text(encoding="utf-8"))))
                self.assertIn("observed_count",columns)
                self.assertIn("coverage",columns)
            self.assertFalse(any(p.name.startswith(".history.csv.tmp-") for p in root.iterdir()))


if __name__=="__main__":
    unittest.main()
