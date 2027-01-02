"""Offline manager acceptance for version 0.1.6 export, source and native-control scopes.

No live system service, native game, network, real process or proprietary
game data is accessed. Only synthetic snapshots and temporary files are used.
"""
from __future__ import annotations
import csv
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys
import tempfile
import unittest
from unittest.mock import patch

SRC=Path(__file__).resolve().parents[1]/"src"
sys.path.insert(0,str(SRC))
import station_connectivity as connectivity
import station_metrics as metrics

spec=importlib.util.spec_from_file_location("_station_console_export_acceptance",SRC/"__main__.py")
M=importlib.util.module_from_spec(spec)
sys.modules[spec.name]=M
spec.loader.exec_module(M)

ACCOUNT="12345678-1234-4321-8123-123456789abc"
FORBIDDEN=("PRIVATE_USERNAME", "PRIVATE_TOKEN", "PRIVATE_OTHER_SAVE", "198.51.100.42",
           "203.0.113.55", "private-interface", "OTHER_PROFILE_MARKER")
STAMP="2027-01-01T12:00:00Z"

class ExportAcceptance(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.runtime=self.root/"runtime"
        self.runtime.mkdir()
        self.data=self.root/"data-a"
        self.data.mkdir()
        self.profile=M.normalize({"engine":"ss14","name":"PRIVATE_USERNAME",
             "runtime":str(self.runtime),"data":str(self.data),"entry":"Content.Server",
             "bind":"198.51.100.42","port":12143,"status_port":12144,
             "operator_control":True,"auth":1,"args":"PRIVATE_TOKEN"})
        self.other=M.normalize({**self.profile,"name":"OTHER_PROFILE_MARKER",
              "data":str(self.root/"PRIVATE_OTHER_SAVE"),"port":31234,"status_port":31235})
        self.profiles={"a":self.profile,"ab":self.other}
        self.census={
          "profiles":self.profiles,
          "host":{"cpu":12.5,"ram_total":16384,"ram_used":8192,
                   "ips":"203.0.113.55","interfaces":["private-interface"],"secret":"PRIVATE_TOKEN"},
          "services":{"game":"running","raw":"PRIVATE_TOKEN"},
          "listeners":["tcp LISTEN 0 0 203.0.113.55:31235 users:((PRIVATE_USERNAME,pid=99))"],
          "instances":{
             "a":{"pid":11,"process_identity_verified":True,"actual_port":12143,"actual_status_port":12144,
                  "cpu":25.0,"ram":512,"uptime":5.0,"status":{"verified":True,"players":0,"name":"PRIVATE_USERNAME"},
                  "owned_listeners":{"pid":11,"game_port":12143,"status_port":12144,"bind":"198.51.100.42"},
                  "operator":{"available":False},"live":None,"secret":"PRIVATE_TOKEN"},
             "ab":{"pid":99,"process_identity_verified":True,"cpu":99,"ram":9999,
                   "actual_port":31234,"actual_status_port":31235,"status":{"verified":True,"players":987},
                   "owned_listeners":{"pid":99,"game_port":31234,"status_port":31235,"bind":"203.0.113.55"},
                   "live":{"available":True,"connected_sessions":987,"name":"OTHER_PROFILE_MARKER"}}}}
        self.identity={"pid":11,"uid":os.getuid(),"start_ticks":100}
        self.local_observed={"identity":"verified","tables":{"tcp":True,"tcp6":True,"udp":True,"udp6":True},
                  "sockets":[{"port":12143,"protocol":"udp","address":"198.51.100.42","ownership":"target"},
                             {"port":12144,"protocol":"tcp","address":"198.51.100.42","ownership":"target"},
                             {"port":31235,"protocol":"tcp","address":"203.0.113.55","ownership":"not-target"}]}
        self.report=connectivity.classify(self.profile,self.local_observed)
        self.export_connectivity=json.loads(json.dumps(self.report))
        self.export_connectivity["raw_route"]="203.0.113.55"
        self.export_connectivity["endpoints"][0]["raw_address"]="198.51.100.42"
        self.export_connectivity["endpoints"][0]["observed"][0]["owner"]="PRIVATE_USERNAME"
        self.export_connectivity["auth"]["token"]="PRIVATE_TOKEN"
        for target in ("subprocess.run","subprocess.Popen","socket.socket","os.kill",
                       "urllib.request.build_opener"):
            g=patch(target,side_effect=AssertionError("Unexpected host action: "+target))
            g.start()
            self.addCleanup(g.stop)
        g=patch.object(M,"load",return_value=self.profiles)
        g.start();self.addCleanup(g.stop)
        g=patch.object(M,"operator_receipt",return_value=None)
        g.start();self.addCleanup(g.stop)

    def diag_export(self,target):
        with patch.object(M,"snapshot",return_value=self.census), \
             patch.object(M,"info",return_value=(11,{})), \
             patch.object(M,"observed_process",return_value=(self.identity,5.0)), \
             patch.object(M.connectivityops,"diagnose",return_value=self.export_connectivity):
            return M.api("diagnostics_export",{"key":"a","destination":str(target)})

    def test_selected_profile_diagnostics_export_excludes_raw_host_and_other_data(self):
        target=self.root/"report.json"
        receipt=self.diag_export(target)
        self.assertEqual(receipt["status"],"exported")
        self.assertEqual(receipt["path"],str(target))
        self.assertEqual(receipt["bytes"],target.stat().st_size)
        self.assertEqual(stat.S_IMODE(target.stat().st_mode),0o600)
        raw=target.read_text()
        parsed=json.loads(raw)
        self.assertEqual(len(parsed["profiles"]),1)
        row=parsed["profiles"][0]
        self.assertEqual(row["engine"],"ss14")
        self.assertEqual(row["process"]["players"],0)
        self.assertEqual(row["process"]["pid"],11)
        self.assertEqual({p["port"] for p in parsed["ports"]},{12143,12144})
        for forbidden in FORBIDDEN:
            self.assertNotIn(forbidden,raw)
        self.assertNotIn("31235",raw)
        self.assertNotIn("31234",raw)
        local=parsed["local_connectivity"]
        self.assertEqual(local["identity"],"verified")
        self.assertEqual(local["external_reachability"],"not-tested")
        self.assertEqual(local["application_handshake"],"not-tested")
        self.assertEqual({e["port"] for e in local["endpoints"]},{12143,12144})
        self.assertNotIn("raw_route",local)
        self.assertNotIn("raw_address",local["endpoints"][0])
        self.assertNotIn("owner",local["endpoints"][0]["observed"][0])
        self.assertNotIn("token",local["auth"])

    def test_diagnostics_export_rejects_symlink_parent_and_destination(self):
        original=self.root/"original.json"
        original.write_text("unchanged")
        alias=self.root/"linked.json"
        alias.symlink_to(original)
        with self.assertRaises((ValueError,OSError)):
            self.diag_export(alias)
        self.assertTrue(alias.is_symlink())
        self.assertEqual(original.read_text(),"unchanged")
        real_parent=self.root/"real"
        real_parent.mkdir()
        linked_parent=self.root/"alias"
        linked_parent.symlink_to(real_parent,target_is_directory=True)
        with self.assertRaises((ValueError,OSError)):
            self.diag_export(linked_parent/"report.json")
        self.assertFalse((real_parent/"report.json").exists())

    def test_diagnostics_export_unverified_process_does_not_credit_metrics(self):
        self.census["instances"]["a"]["process_identity_verified"]=False
        target=self.root/"held.json"
        self.diag_export(target)
        row=json.loads(target.read_text())["profiles"][0]
        self.assertEqual(row["state"],"unknown")
        self.assertNotIn("pid",row["process"])
        self.assertIsNone(row["process"].get("players"))
        self.assertEqual(json.loads(target.read_text())["ports"],[])

    def test_diagnostics_export_rejects_relative_destination_and_existing_file(self):
        target=self.root/"already.json"
        target.write_text("original bytes")
        with self.assertRaises((ValueError,OSError)):
            self.diag_export(target)
        self.assertEqual(target.read_text(),"original bytes")
        with self.assertRaises((ValueError,OSError)):
            self.diag_export(Path("relative.json"))
        with self.assertRaises((ValueError,OSError)):
            self.diag_export(self.root/"wrong.txt")
        self.assertFalse((self.root/"wrong.txt").exists())

    def test_connectivity_classifier_is_scope_only_and_never_claims_remote_reachability(self):
        text=json.dumps(self.report)
        for forbidden in FORBIDDEN:
            self.assertNotIn(forbidden,text)
        self.assertEqual(self.report["external_reachability"],"not-tested")
        self.assertEqual(self.report["application_handshake"],"not-tested")
        self.assertEqual(self.report["auth"]["category"],"actual-auth-unknown")
        self.assertEqual({x["port"] for x in self.report["endpoints"]},{12143,12144})
        self.assertTrue(all(x["category"]=="target-listener-observed" for x in self.report["endpoints"]))
        bad=connectivity.classify(self.profile,{**self.local_observed,"identity":"process-changed"})
        self.assertTrue(all(x["category"]=="local-port-occupied-target-not-proven" for x in bad["endpoints"]))

    def metric_history(self):
        def points(value):
            return [{"timestamp_utc":STAMP,"value":value}]
        series={"host.cpu":points(12.5),"profile.a.cpu":points(25.0),
                "profile.a.players":points(0),"profile.a.ram":points(None),
                "profile.ab.cpu":points(99),"profile.ab.players":points(987),
                "profile.a-private.cpu":points(31.5)}
        return {"schema":"station-metrics-history.v1","series":series,"keys":list(series),
                "units":{k:metrics._unit(k) for k in series},"range_seconds":3600}

    def csv_export(self,target,view="history"):
        with patch.object(M.metricsops,"history",return_value=self.metric_history()):
            return M.api("metrics_export",{"key":"a","range_seconds":3600,"view":view,"destination":str(target)})

    def test_csv_selected_profile_and_host_only_no_foreign_prefix(self):
        target=self.root/"metrics.csv"
        receipt=self.csv_export(target)
        self.assertEqual(receipt["status"],"exported")
        self.assertEqual(receipt["path"],str(target))
        self.assertEqual(stat.S_IMODE(target.stat().st_mode),0o600)
        raw=target.read_text()
        self.assertIn("host.cpu",raw)
        self.assertIn("profile.a.cpu",raw)
        self.assertIn("profile.a.players",raw)
        self.assertNotIn("profile.ab.",raw)
        self.assertNotIn("profile.a-private.",raw)
        self.assertNotIn("987",raw)
        # CSV must be parseable, not a hand-built comma-joined pseudo-format.
        self.assertGreater(len(list(csv.reader(raw.splitlines()))),1)

    def test_summary_csv_has_same_scope_and_rejects_unknown_view(self):
        target=self.root/"summary.csv"
        self.csv_export(target,"summary")
        raw=target.read_text()
        self.assertIn("host.cpu",raw)
        self.assertIn("profile.a.cpu",raw)
        self.assertNotIn("profile.ab.",raw)
        self.assertNotIn("profile.a-private.",raw)
        bogus=self.root/"bogus.csv"
        with self.assertRaises((ValueError,OSError)):
            self.csv_export(bogus,"arbitrary")
        self.assertFalse(bogus.exists())

    def test_csv_rejects_relative_existing_or_symlink_destination(self):
        p=self.root/"prior.csv"
        p.write_text("prior")
        with self.assertRaises((ValueError,OSError)):
            self.csv_export(p)
        self.assertEqual(p.read_text(),"prior")
        alias=self.root/"alias.csv"
        alias.symlink_to(p)
        with self.assertRaises((ValueError,OSError)):
            self.csv_export(alias)
        self.assertTrue(alias.is_symlink())
        with self.assertRaises((ValueError,OSError)):
            self.csv_export("relative.csv")

    def test_portable_export_is_scoped_and_import_preview_does_not_save_or_start(self):
        target=self.root/"portable.json"
        with patch.object(M,"save_all",side_effect=AssertionError("preview modified profiles")), \
             patch.object(M,"launch",side_effect=AssertionError("preview launched game")):
            receipt=M.api("profile_export",{"key":"a","profile":self.other,"destination":str(target)})
            self.assertEqual(receipt["status"],"exported")
            self.assertEqual(receipt["path"],str(target))
            self.assertEqual(stat.S_IMODE(target.stat().st_mode),0o600)
            raw=target.read_text()
            for forbidden in FORBIDDEN:
                self.assertNotIn(forbidden,raw)
            saved=json.loads(raw)["profile"]
            self.assertEqual(saved["port"],12143)
            self.assertEqual(saved["status_port"],12144)
            self.assertEqual(saved["bind_scope"],"specific")
            for private in ("data","runtime","name","args","entry","executable","connect","bind"):
                self.assertNotIn(private,saved)
            preview=M.api("profile_import_preview",{"source":str(target)})
            self.assertEqual(preview["status"],"preview-only")
            self.assertFalse(preview["saved"])
            self.assertFalse(preview["started"])
            self.assertEqual(preview["profile"],saved)
            self.assertIn("select-runtime",preview["required_local_choices"])
            self.assertIn("select-data-directory",preview["required_local_choices"])
            self.assertIn("review-local-control-authority",preview["required_local_choices"])

    def test_portable_export_is_absolute_no_overwrite(self):
        p=self.root/"prior-profile.json"
        p.write_text("prior")
        for dest in ("relative.json",str(p)):
            with self.assertRaises((ValueError,OSError)):
                M.api("profile_export",{"key":"a","destination":dest})
        self.assertEqual(p.read_text(),"prior")

    def test_fork_source_descriptors_filtered_by_selected_engine(self):
        profiles={"ss14":self.profile,"byond":{**self.profile,"engine":"byond"},
                  "opendream":{**self.profile,"engine":"opendream"}}
        with patch.object(M,"load",return_value=profiles):
            for key in profiles:
                with self.subTest(key=key):
                    result=M.api("fork_capabilities",{"key":key,"engine":"ss14" if key!="ss14" else "byond"})
                    self.assertEqual(result["schema"],"station-console-fork-capabilities.v1")
                    self.assertTrue(result["descriptors"])
                    self.assertTrue(all(x["engine"]==key for x in result["descriptors"]))
                    for row in result["descriptors"]:
                        for cap in row["capabilities"].values():
                            self.assertEqual(cap["availability"],"unverified-runtime")

    def commands(self,operator_status,profile=None):
        with patch.object(M,"info",return_value=(11,{})), \
             patch.object(M,"observed_process",return_value=(self.identity,5.0)), \
             patch.object(M.operatorops,"status",return_value=operator_status), \
             patch.object(M.accessops,"ready",return_value=False):
            return M.commands_for("a",profile or self.profile)

    def test_kick_available_only_fresh_native_capability_and_not_held(self):
        cases=({"available":False},{"available":True,"capabilities":["announce"]},
               {"available":True,"capabilities":["kick"],"request_held":True})
        for status in cases:
            rows=self.commands(status)
            row=next(x for x in rows if x["id"]=="operator_kick")
            self.assertFalse(row["supported"])
            with patch.object(M,"commands_for",return_value=rows), \
                 patch.object(M.operatorops,"request",side_effect=AssertionError("disabled kick dispatched")):
                with self.assertRaises(ValueError):
                    M.typed_command("a",self.profile,{"id":"operator_kick","parameters":{"account_id":ACCOUNT,"message":"reason"}})
        supported=self.commands({"available":True,"capabilities":["kick"]})
        row=next(x for x in supported if x["id"]=="operator_kick")
        self.assertTrue(row["supported"])
        self.assertEqual(set(row["parameters"]["required"]),{"account_id","message"})
        for engine in ("byond","opendream"):
            rows=self.commands({"available":True,"capabilities":["kick"]},{**self.profile,"engine":engine})
            self.assertFalse(any(x["id"]=="operator_kick" for x in rows))

    def test_kick_dispatch_uses_saved_profile_and_exact_typed_parameters(self):
        rows=self.commands({"available":True,"capabilities":["kick"]})
        with patch.object(M,"commands_for",return_value=rows), \
             patch.object(M,"info",return_value=(11,{})), \
             patch.object(M,"observed_process",return_value=(self.identity,5.0)), \
             patch.object(M.operatorops,"request",return_value={"available":True,"ok":True,"status":"dispatched"}) as req:
            params={"account_id":ACCOUNT,"message":"reason"}
            with self.assertRaises(ValueError):
                M.api("command_action",{"key":"a","id":"operator_kick","parameters":{**params,"profile":self.other}})
            req.assert_not_called()
            result=M.api("command_action",{"key":"a","id":"operator_kick","profile":self.other,"parameters":params})
            self.assertEqual(result["status"],"dispatched")
            req.assert_called_once_with(self.profile,11,"kick","reason",confirm=True,account_id=ACCOUNT)

if __name__=="__main__":
    unittest.main()
