"""Offline acceptance tests for manager process identity, metrics and typed native operations.

All process identities/listeners are synthetic; no system service, process
signal, remote status request, game file mutation, or native engine executes.
"""
from __future__ import annotations
import importlib.util
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch, Mock

SRC=Path(__file__).resolve().parents[1]/"src"
sys.path.insert(0,str(SRC))
import station_runtime_ops as ops
import station_capabilities as capabilities

def load_manager():
    spec=importlib.util.spec_from_file_location("_station_console_for_offline_tests",SRC/"__main__.py")
    module=importlib.util.module_from_spec(spec)
    sys.modules[spec.name]=module
    spec.loader.exec_module(module)
    return module

M=load_manager()

class OfflineManagerAcceptance(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.root=Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)
        self.runtime=self.root/"runtime"
        self.data=self.root/"save-a"
        self.other=self.root/"save-b"
        for p in (self.runtime,self.data,self.other):
            p.mkdir()
        self.entry=self.runtime/"Content.Server"
        self.entry.write_bytes(b"compiled fixture")
        self.entry.chmod(0o700)
        self.profile=M.normalize({"name":"A","engine":"ss14","runtime":str(self.runtime),
                                  "data":str(self.data),"entry":"Content.Server",
                                  "bind":"127.0.0.1","port":12143,"status_port":12144})
        # All direct OS and network operations fail immediately unless an
        # individual test replaces the call with its specific synthetic fixture.
        guard=patch.object(ops,"process_identity",side_effect=AssertionError("unexpected actual process identity read"))
        guard.start()
        self.addCleanup(guard.stop)
        for target in ("subprocess.run","subprocess.Popen","os.kill",
                       "urllib.request.build_opener","http.client.HTTPConnection"):
            guard=patch(target,side_effect=AssertionError("unexpected external operation: "+target))
            guard.start()
            self.addCleanup(guard.stop)

    def record(self,pid,data=None,ticks=100,**more):
        return {**self.profile,"pid":pid,"data":str(data or self.data),
                "start_ticks":ticks,"udp_ports":[12143],"tcp_ports":[12144],
                "config":None,**more}

    def test_external_process_matches_exact_runtime_and_save(self):
        records=[self.record(11),self.record(12,self.other),
                 self.record(13,runtime=str(self.root/"not-selected"))]
        with patch.object(M,"observed_ss14",return_value=records):
            self.assertEqual(M.external_ss14(self.profile),[11])
            self.assertEqual(M.external_ss14({**self.profile,"data":str(self.other)}),[12])
            self.assertEqual(M.external_ss14({**self.profile,"engine":"byond"}),[])

    def test_external_stop_rejects_reused_pid_before_signal(self):
        row=self.record(11,ticks=100)
        with patch.object(M,"info",return_value=(11,{"external":True})), \
             patch.object(M,"observed_ss14",return_value=[row]), \
             patch.object(ops,"process_identity",return_value={"uid":os.getuid(),"start_ticks":101}):
            with self.assertRaises(ValueError):
                M.stop("a",self.profile)

    def test_external_stop_rejects_different_save_before_signal(self):
        row=self.record(11,self.other)
        with patch.object(M,"info",return_value=(11,{"external":True})), \
             patch.object(M,"observed_ss14",return_value=[row]), \
             patch.object(ops,"process_identity",return_value={"uid":os.getuid(),"start_ticks":100}):
            with self.assertRaises(ValueError):
                M.stop("a",self.profile)

    def test_ambiguous_process_does_not_stop(self):
        with patch.object(M,"info",return_value=(None,{"ambiguous":True})):
            with self.assertRaises(ValueError):
                M.stop("a",self.profile)

    def test_process_metrics_do_not_reuse_cpu_sample_after_pid_reincarnation(self):
        proc=self.root/"proc"
        p=proc/"11"
        p.mkdir(parents=True)
        (p/"status").write_text("VmRSS: 2048 kB\n")
        with patch.object(ops,"_PROC",proc),patch.object(ops,"_SAMPLES",{}), \
             patch.object(ops,"_pid_fields",side_effect=[(100,10),(100,10),
                 (100,20),(100,20),(200,900),(200,900)]), \
             patch.object(ops.time,"monotonic",side_effect=[1.0,2.0,3.0]), \
             patch.object(ops.os,"sysconf",return_value=100):
            a=ops.process_stats(11)
            b=ops.process_stats(11)
            c=ops.process_stats(11)
        self.assertIsNone(a["cpu"])
        self.assertEqual(a["ram"],2)
        self.assertEqual(b["cpu"],10.0)
        self.assertIsNone(c["cpu"])

    def test_process_metrics_hold_identity_change_mid_sample(self):
        proc=self.root/"proc"
        p=proc/"11"
        p.mkdir(parents=True)
        (p/"status").write_text("VmRSS: 2048 kB\n")
        with patch.object(ops,"_PROC",proc),patch.object(ops,"_SAMPLES",{}), \
             patch.object(ops,"_pid_fields",side_effect=[(100,10),(101,11)]):
            self.assertEqual(ops.process_stats(11),{"cpu":None,"ram":None})

    def test_profile_diagnostics_cannot_treat_stale_live_status_as_identity(self):
        o={"pid":11,"running":True,"process_identity_verified":True,
           "owned_listeners":{"pid":12,"game_port":12143,"status_port":12144,"bind":"127.0.0.1"},
           "status_pid":12,"status":{"verified":True,"players":0},
           "live":{"pid":12,"available":True,"schema":"station-console-live.v1"}}
        d=capabilities.diagnostics(self.profile,o)
        self.assertTrue(d["actual_runtime_verified"])
        self.assertFalse(d["network_bind_verified"])
        self.assertFalse(d["status_endpoint_verified"])
        self.assertFalse(d["live_snapshot_verified"])
        self.assertIsNone(d["health"]["player_count"])

    def test_profile_diagnostics_retains_actual_zero_player_count(self):
        o={"pid":11,"running":True,"process_identity_verified":True,
           "owned_listeners":{"pid":11,"game_port":12143,"status_port":12144,"bind":"127.0.0.1"},
           "status_pid":11,"status":{"verified":True,"players":0}}
        d=capabilities.diagnostics(self.profile,o)
        self.assertTrue(d["status_endpoint_verified"])
        self.assertEqual(d["health"]["player_count"],0)

    def snapshot_fixture(self, sockets, native=None, status=None, ident=True, changed=False):
        identity={"pid":11,"uid":os.getuid(),"start_ticks":100,
                  "argv":[str(self.entry),"--data-dir",str(self.data)],"cwd":str(self.runtime)}
        # Observe no real host. Preserve the distinction between PID-owned
        # sockets and busy sockets reported systemwide by the OS.
        with patch.object(M,"load",return_value={"a":self.profile}), \
             patch.object(M,"observed_ss14",return_value=[]), \
             patch.object(M,"info",return_value=(11,{})), \
             patch.object(M,"observed_process",return_value=(identity,8.2) if ident else (None,None)), \
             patch.object(ops,"process_identity",return_value={**identity,"start_ticks":101 if changed else 100}), \
             patch.object(M,"owned_sockets",return_value=sockets), \
             patch.object(M,"status",return_value=status) as status_probe, \
             patch.object(ops,"listeners",return_value=["tcp LISTEN 0 0 127.0.0.1:12144 0.0.0.0:*"]), \
             patch.object(ops,"process_stats",return_value={"cpu":12.4,"ram":128}) as proc_stats, \
             patch.object(ops,"host_stats",return_value={"cpu":3.0}), \
             patch.object(ops,"services",return_value={}), \
             patch.object(M.liveops,"read",return_value=native or {"available":False}), \
             patch.object(M.operatorops,"status",return_value={"available":False}), \
             patch.object(M.metricsops,"record") as metrics:
            result=M.snapshot()
            return result["instances"]["a"],metrics.call_args.args[0]["profiles"]["a"],status_probe.call_count,proc_stats.call_count

    def test_snapshot_does_not_query_foreign_owned_busy_endpoint(self):
        row,series,probes,stats=self.snapshot_fixture(
            {99:[{"protocol":"tcp","port":12144,"bind":"127.0.0.1"}]},
            status={"players":9})
        self.assertTrue(row["tcp"])      # occupied, not owned
        self.assertEqual(probes,0)
        self.assertIsNone(row["status"])
        self.assertIsNone(row["status_pid"])
        self.assertIsNone(row["owned_listeners"]["status_port"])
        self.assertFalse(series["native"]["available"])
        self.assertIsNone(series["native"]["connected_sessions"])

    def test_snapshot_owned_endpoint_zero_count_and_stale_live(self):
        owned={11:[{"protocol":"udp","port":12143,"bind":"127.0.0.1"},
                   {"protocol":"tcp","port":12144,"bind":"127.0.0.1"}]}
        row,series,probes,stats=self.snapshot_fixture(owned,status={"players":0},
                                                        native={"available":False,"reason":"stale"})
        self.assertEqual(probes,1)
        self.assertEqual(row["status_pid"],11)
        self.assertTrue(row["status"]["verified"])
        self.assertEqual(row["owned_listeners"]["game_port"],12143)
        self.assertIsNone(row["live"])
        self.assertEqual(series["native"]["connected_sessions"],0)
        self.assertEqual(series["process"]["cpu"],12.4)

    def test_snapshot_unverified_identity_does_not_emit_process_or_native_metrics(self):
        owned={11:[{"protocol":"tcp","port":12144,"bind":"127.0.0.1"}]}
        row,series,probes,stats=self.snapshot_fixture(owned,status={"players":7},ident=False)
        self.assertEqual(probes,0)
        self.assertEqual(stats,0)
        self.assertFalse(row["process_identity_verified"])
        self.assertIsNone(row["owned_listeners"])
        self.assertFalse(series["native"]["available"])
        self.assertFalse(series["process"]["available"])

    def commands_fixture(self,profile=None,operator=None,access=False):
        # Actual catalog schema, no native mailbox or service process.
        with patch.object(M,"info",return_value=(11,{})), \
             patch.object(M,"observed_process",return_value=({"pid":11,"uid":os.getuid(),"start_ticks":100},8.2)), \
             patch.object(M.accessops,"ready",return_value=access), \
             patch.object(M.operatorops,"status",return_value=operator or {"available":False}):
            return M.commands_for("a",profile or self.profile)

    def test_command_catalog_excludes_profile_spoof_and_freeform_shell(self):
        rows=self.commands_fixture()
        self.assertTrue(rows)
        for row in rows:
            props=row["parameters"]["properties"]
            self.assertNotIn("key",props)
            self.assertNotIn("profile",props)
            self.assertNotIn("key",row["parameters"]["required"])
            self.assertNotIn("profile",row["parameters"]["required"])
        with patch.object(M,"commands_for",return_value=rows), \
             patch.object(M,"api",side_effect=AssertionError("unexpected dispatch")):
            with self.assertRaises(ValueError):
                M.typed_command("a",self.profile,{"id":"shell","parameters":{"command":"echo unsafe"}})
            supported=next(x for x in rows if x.get("operation")=="start" and x["supported"])
            for params in ({"key":"b"},{"profile":{"data":str(self.other)}},{"command":"echo unsafe"}):
                with self.assertRaises(ValueError):
                    M.typed_command("a",self.profile,{"id":supported["id"],"parameters":params})

    def test_native_disabled_and_held_commands_do_not_dispatch(self):
        disabled=self.commands_fixture()
        disabled_rows=[x for x in disabled if (x.get("operation") or "").startswith(("access:","operator:"))]
        self.assertTrue(disabled_rows)
        self.assertTrue(all(not x["supported"] for x in disabled_rows))
        with patch.object(M,"commands_for",return_value=disabled), \
             patch.object(M.accessops,"request",side_effect=AssertionError("unexpected access request")), \
             patch.object(M.operatorops,"request",side_effect=AssertionError("unexpected operator request")):
            for row in disabled_rows:
                with self.assertRaises(ValueError):
                    M.typed_command("a",self.profile,{"id":row["id"],"parameters":{}})
        held=self.commands_fixture({**self.profile,"operator_control":True},
            {"available":True,"capabilities":["announce","pause-lobby","resume-lobby"],
             "run_level":"PreRoundLobby","request_held":True})
        self.assertFalse(next(x for x in held if x["id"]=="operator_announce")["supported"])
        self.assertFalse(next(x for x in held if x["id"]=="operator_pause-lobby")["supported"])
        self.assertTrue(next(x for x in held if x["id"]=="operator_status")["supported"])

    def test_owner_profile_is_injected_by_typed_command_and_not_caller(self):
        rows=self.commands_fixture()
        preview=next(x for x in rows if x.get("operation")=="map_preview" and x["supported"])
        with patch.object(M,"commands_for",return_value=rows), \
             patch.object(M,"api",return_value={"ok":True}) as api:
            result=M.typed_command("a",self.profile,{"id":preview["id"],"parameters":{"map_id":"FixtureMap"}})
        self.assertEqual(result,{"ok":True})
        api.assert_called_once_with("map_preview",{"key":"a","profile":self.profile,"map_id":"FixtureMap"})

    def test_native_announce_validates_typed_parameters_and_uses_exact_profile(self):
        profile={**self.profile,"operator_control":True}
        rows=self.commands_fixture(profile,
            {"available":True,"capabilities":["announce"],"run_level":"InRound"})
        with patch.object(M,"commands_for",return_value=rows), \
             patch.object(M,"info",return_value=(11,{})), \
             patch.object(M,"observed_process",return_value=({"pid":11,"uid":os.getuid(),"start_ticks":100},8.2)), \
             patch.object(M.operatorops,"request",return_value={"available":True}) as req:
            for bad in ({"message":True},{"message":"x"*513},{"message":"hello","key":"b"},{}):
                with self.assertRaises(ValueError):
                    M.typed_command("a",profile,{"id":"operator_announce","parameters":bad})
            req.assert_not_called()
            result=M.typed_command("a",profile,{"id":"operator_announce","parameters":{"message":"hello"}})
            self.assertTrue(result["available"])
            req.assert_called_once_with(profile,11,"announce","hello",confirm=True)

    def test_metrics_api_does_not_leak_other_profile_series(self):
        series={"host.cpu":[[1,2]],"profile.a.cpu":[[1,3]],"profile.ab.cpu":[[1,4]],
                "profile.b.cpu":[[1,5]],"profile.a-private.cpu":[[1,6]]}
        with patch.object(M,"load",return_value={"a":self.profile}), \
             patch.object(M.metricsops,"history",return_value={"series":series}):
            result=M.api("metrics",{"key":"a","range_seconds":3600})
        self.assertEqual(set(result["series"]),{"host.cpu","profile.a.cpu"})
        self.assertEqual(set(result["keys"]),set(result["series"]))

    def test_observed_process_external_exact_scope_and_start_ticks(self):
        identity={"pid":11,"uid":os.getuid(),"start_ticks":100}
        with patch.object(ops,"process_identity",return_value=identity), \
             patch.object(Path,"read_text",return_value="100.0 0.0"), \
             patch.object(M.os,"sysconf",return_value=100):
            for row in (self.record(11,self.other),self.record(11,ticks=101),
                        self.record(11,runtime=str(self.root/"wrong-runtime"))):
                self.assertEqual(M.observed_process(11,"a",self.profile,{"external":True,"observed":row}),(None,None))
            result,uptime=M.observed_process(11,"a",self.profile,{"external":True,"observed":self.record(11)})
            self.assertEqual(result,identity)
            self.assertEqual(uptime,99.0)
            self.assertEqual(M.observed_process(11,"a",self.profile,{"ambiguous":True}),(None,None))

    def test_observed_managed_process_requires_exact_cgroup_component(self):
        identity={"pid":11,"uid":os.getuid(),"start_ticks":100}
        def matching(p,*a,**kw):
            if p.name=="cgroup":return "0::/user.slice/"+M.unit("a")+"\n"
            if p==Path("/proc/uptime"):return "100.0 0.0"
            raise AssertionError("unexpected file read")
        def wrong(p,*a,**kw):
            if p.name=="cgroup":return "0::/user.slice/prefix-"+M.unit("a")+"-other\n"
            raise AssertionError("unexpected uptime read before identity established")
        with patch.object(ops,"process_identity",return_value=identity),patch.object(M.os,"sysconf",return_value=100):
            with patch.object(Path,"read_text",matching):
                self.assertEqual(M.observed_process(11,"a",self.profile,{})[0],identity)
            with patch.object(Path,"read_text",wrong):
                self.assertEqual(M.observed_process(11,"a",self.profile,{}),(None,None))
        with patch.object(ops,"process_identity",return_value={**identity,"uid":os.getuid()+1}):
            self.assertEqual(M.observed_process(11,"a",self.profile,{}),(None,None))

    def test_snapshot_pid_reuse_discards_all_initial_native_observations(self):
        owned={11:[{"protocol":"udp","port":12143,"bind":"127.0.0.1"},
                   {"protocol":"tcp","port":12144,"bind":"127.0.0.1"}]}
        row,series,probes,stats=self.snapshot_fixture(owned,status={"players":7},changed=True,
           native={"available":True,"connected_sessions":7,"maps_truncated":False,"maps":[{}]})
        self.assertEqual(probes,1)
        self.assertEqual(stats,1)
        self.assertFalse(row["process_identity_verified"])
        self.assertIsNone(row["status"])
        self.assertIsNone(row["live"])
        self.assertIsNone(row["owned_listeners"])
        self.assertIsNone(row["cpu"])
        self.assertFalse(series["native"]["available"])
        self.assertFalse(series["process"]["available"])

    def test_typed_native_dispatch_rechecks_profile_identity_at_request(self):
        profile={**self.profile,"operator_control":True}
        rows=self.commands_fixture(profile,{"available":True,"capabilities":["announce"],"run_level":"InRound"})
        with patch.object(M,"commands_for",return_value=rows), \
             patch.object(M,"info",return_value=(11,{"ambiguous":True})), \
             patch.object(M,"observed_process",return_value=(None,None)) as identity, \
             patch.object(M.operatorops,"request",return_value={"available":False,"reason":"stopped"}) as req:
            out=M.typed_command("a",profile,{"id":"operator_announce","parameters":{"message":"hello"}})
            self.assertFalse(out["available"])
            identity.assert_called_once_with(11,"a",profile,{"ambiguous":True})
            # The lower adapter receives None so it cannot write to a live
            # mailbox after the verified profile identity disappeared.
            req.assert_called_once_with(profile,None,"announce","hello",confirm=True)

    def test_live_map_wrong_identity_never_reads_game_feed(self):
        with patch.object(M,"load",return_value={"a":self.profile}), \
             patch.object(M,"info",return_value=(11,{"ambiguous":True})), \
             patch.object(M,"observed_process",return_value=(None,None)), \
             patch.object(M.liveops,"read",side_effect=AssertionError("unexpected native feed")):
            result=M.api("live_map",{"key":"a"})
        self.assertFalse(result["available"])
        self.assertEqual(result["maps"],[])



if __name__=="__main__":
    unittest.main()
