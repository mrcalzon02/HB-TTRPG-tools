#!/usr/bin/env python3
"""Offline disposable-directory activity-receipt fixture."""
import hashlib
import json
import os
import tempfile
import unittest
import uuid
from pathlib import Path
from unittest.mock import patch

import station_activity as activity


@unittest.skipIf(os.getuid()==0,"desktop-owner receipt operations are not root operations")
class StationActivityTest(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(prefix="station-activity-offline-")
        self.addCleanup(self.temp.cleanup)
        self.base=Path(self.temp.name).resolve()
        self.root=self.base/"activity"
        self.stamp=patch.object(activity,"_utc",return_value="2027-01-01T12:00:00Z")
        self.stamp.start();self.addCleanup(self.stamp.stop)
        self.counter=0
        def next_id():
            self.counter+=1
            return uuid.UUID(int=self.counter)
        self.ids=patch.object(activity.uuid,"uuid4",side_effect=next_id)
        self.ids.start();self.addCleanup(self.ids.stop)

    def receipt(self,op="start",status="succeeded",profile="station-A",**kw):
        return activity.record(self.root,op,status,profile,**kw)

    def test_actual_schema_sequence_summary_and_no_private_or_raw_text(self):
        profile={"key":"station-A","name":"Private Character Name","data":"/private/save-location",
                 "password":"SECRET-PASSWORD","api_key":"SECRET-API-KEY",
                 "announcement":"SECRET-ANNOUNCEMENT"}
        corr="af91d72c-94d5-4d13-9aea-38cf93db1c32"
        first=self.receipt(profile=profile,correlation=corr,origin="native",detail_code="completed",
                           metrics={"pid":1234,"udp_port":1212,"elapsed_seconds":1.125})
        second=self.receipt("backup","verified","station-B",origin="backup",metrics={"bytes":1024,"files":2})
        third=self.receipt("operator-pause-lobby","held","station-A",origin="native",detail_code="held-by-native")
        self.assertEqual([first["sequence"],second["sequence"],third["sequence"]],[1,2,3])
        self.assertEqual(first["schema"],"station-operator-activity.v1")
        self.assertEqual(first["created_at_utc"],"2027-01-01T12:00:00Z")
        self.assertEqual(first["profile_ref"],activity.profile_ref("station-A"))
        self.assertEqual(first["correlation_ref"],hashlib.sha256(("station-console-activity:operation:"+corr).encode()).hexdigest())
        raw=(self.root/"events.jsonl").read_text()
        for secret in ("station-A","Private Character Name","/private/save-location","SECRET-PASSWORD",
                       "SECRET-API-KEY","SECRET-ANNOUNCEMENT",corr):
            self.assertNotIn(secret,raw)
        rows=[json.loads(line) for line in raw.splitlines()]
        self.assertEqual(rows,[first,second,third])
        self.assertEqual([x["sequence"] for x in activity.list_events(self.root)],[3,2,1])
        self.assertEqual([x["sequence"] for x in activity.list_events(self.root,profile="station-A")],[3,1])
        self.assertEqual([x["sequence"] for x in activity.list_events(self.root,limit=1)],[3])
        summary=activity.activity_summary(self.root)
        self.assertEqual(summary["retained_events"],3)
        self.assertEqual(summary["by_operation"],{"start":1,"backup":1,"operator-pause-lobby":1})
        self.assertEqual(summary["by_status"],{"succeeded":1,"verified":1,"held":1})
        self.assertEqual(summary["first_sequence"],1)
        self.assertEqual(summary["last_sequence"],3)
        self.assertEqual(summary["stored_bytes"],(self.root/"events.jsonl").stat().st_size)
        self.assertEqual(activity.activity_summary(self.root,"station-B")["retained_events"],1)

    def test_read_only_missing_history_and_invalid_input_never_creates_directory(self):
        self.assertEqual(activity.list_events(self.root),[])
        self.assertEqual(activity.activity_summary(self.root)["retained_events"],0)
        self.assertFalse(self.root.exists())
        for kwargs in (
            {"op":"SECRET-COMMAND"},
            {"status":"SECRET-ERROR"},
            {"detail_code":"SECRET-EXCEPTION"},
            {"origin":"SECRET-ORIGIN"},
            {"correlation":"SECRET-TOKEN"},
            {"metrics":{"announcement":"SECRET MESSAGE"}},
            {"metrics":{"player_name":"Private Player"}},
            {"metrics":{"pid":True}},
            {"metrics":{"elapsed_seconds":float("nan")}},
        ):
            with self.assertRaises(ValueError):
                self.receipt(**kwargs)
            self.assertFalse(self.root.exists())

    def test_rotation_bounded_and_retains_contiguous_latest_receipts(self):
        # Tiny fixture cap forces actual renameat2 rotation without host load.
        with patch.object(activity,"_SEGMENT_BYTES",1100),patch.object(activity,"_MAX_ARCHIVES",2):
            self.receipt()
            sentinel=self.root/"unrelated-save-file"
            sentinel.write_bytes(b"not an activity log")
            for i in range(2,25):
                self.receipt("start","succeeded",metrics={"count":i})
            rows=activity.list_events(self.root,10000)
            self.assertEqual(rows[0]["sequence"],24)
            self.assertGreater(rows[-1]["sequence"],1)
            self.assertEqual([r["sequence"] for r in rows],list(range(24,rows[-1]["sequence"]-1,-1)))
            files=[p for p in self.root.glob("events*.jsonl")]
            self.assertLessEqual(len(files),3)
            self.assertTrue(all(p.stat().st_size<=1100 for p in files))
            summary=activity.activity_summary(self.root)
            self.assertLessEqual(summary["stored_bytes"],3300)
            self.assertEqual(summary["capacity_bytes"],3300)
            self.assertEqual(summary["retained_events"],len(rows))
            self.assertFalse((self.root/".rotation-oldest.jsonl").exists())
            self.assertEqual(sentinel.read_bytes(),b"not an activity log")

    def test_partial_receipt_holds_existing_segment_without_rewrite(self):
        self.receipt()
        file=self.root/"events.jsonl"
        with file.open("ab") as f:f.write(b'{"interrupted":')
        raw=file.read_bytes()
        with self.assertRaisesRegex(ValueError,"incomplete"):
            activity.list_events(self.root)
        with self.assertRaisesRegex(ValueError,"incomplete"):
            self.receipt()
        self.assertEqual(file.read_bytes(),raw)

    def test_symlink_and_hardlink_segments_refused(self):
        self.root.mkdir(mode=0o700)
        outside=self.base/"owner-data"
        outside.write_bytes(b"do not alter");outside.chmod(0o600)
        link=self.root/"events.jsonl"
        link.symlink_to(outside)
        with self.assertRaisesRegex(ValueError,"unsafe"):
            self.receipt()
        self.assertEqual(outside.read_bytes(),b"do not alter")
        self.assertTrue(link.is_symlink())
        link.unlink()
        os.link(outside,link)
        with self.assertRaisesRegex(ValueError,"unsafe"):
            self.receipt()
        self.assertEqual(outside.read_bytes(),b"do not alter")
        self.assertEqual(outside.stat().st_nlink,2)

    def test_interrupted_rotation_is_held_not_fabricated_or_degraded(self):
        self.receipt()
        staged=self.root/".rotation-oldest.jsonl"
        staged.write_bytes(b"retained prior stage");staged.chmod(0o600)
        raw=(self.root/"events.jsonl").read_bytes()
        with self.assertRaisesRegex(ValueError,"rotation held"):
            activity.list_events(self.root)
        with self.assertRaisesRegex(ValueError,"rotation held"):
            self.receipt()
        self.assertEqual((self.root/"events.jsonl").read_bytes(),raw)
        self.assertEqual(staged.read_bytes(),b"retained prior stage")

    def test_group_writable_segment_refused(self):
        self.receipt()
        file=self.root/"events.jsonl";file.chmod(0o660)
        before=file.read_bytes()
        with self.assertRaisesRegex(ValueError,"unsafe"):
            activity.list_events(self.root)
        with self.assertRaisesRegex(ValueError,"unsafe"):
            self.receipt()
        self.assertEqual(file.read_bytes(),before)


if __name__=="__main__":
    unittest.main()
