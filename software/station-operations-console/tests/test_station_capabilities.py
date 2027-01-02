"""Source-only regression fixtures for static engine/profile diagnostics."""
import sys
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
import station_capabilities as cap
import station_opendream as od


class CapabilitiesTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.root=Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)
        # Diagnostic code must not spawn a compiler, server, version probe,
        # system service or HTTP status request.
        self.popen=patch("subprocess.Popen",side_effect=AssertionError("unexpected process"))
        self.run=patch("subprocess.run",side_effect=AssertionError("unexpected process"))
        self.http=patch("http.client.HTTPConnection",side_effect=AssertionError("unexpected network"))
        for guard in (self.popen,self.run,self.http):
            guard.start()
            self.addCleanup(guard.stop)

    def file(self,rel,content=b"fixture",execute=False):
        p=self.root/rel
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes(content)
        if execute:
            p.chmod(0o700)
        return p

    def profile(self,engine,**changes):
        p={"engine":engine,"runtime":str(self.root),"data":str(self.root/"data"),
           "entry":"","executable":"","args":"","bind":"127.0.0.1",
           "port":12143,"status_port":12144}
        p.update(changes)
        return p

    def test_opendream_normalized_args_and_distinct_status_data(self):
        self.file("world/game.dme",b"// fixture")
        self.file("bin/DMCompiler",execute=True)
        self.file("bin/OpenDreamServer",execute=True)
        p=self.profile("opendream",entry="world/game.dme",
                       map="UnknownGameMap",args="--cvar 'game.hostname=Fixture Name'")
        a=cap.diagnostics(p)
        self.assertTrue(a["build_candidate"])
        self.assertFalse(a["start_candidate"])
        self.assertEqual(a["network"]["native_status_port"],12144)
        self.assertEqual(a["artifact"],str(self.root/"world/game.json"))
        self.assertFalse(a["artifact_present"])
        self.assertFalse(a["actual_runtime_verified"])
        self.file("world/game.json",b"{}")
        b=cap.diagnostics(p)
        self.assertTrue(b["start_candidate"])
        self.assertEqual(b["resource_root"],str(self.root/"world"))
        self.assertIsNone(b["dm_exporter_relative_path"])
        self.assertEqual(b["map_selection_state"],"compiled_world_or_game_specific")
        self.assertIn("dm_map_not_mapped",[x["code"] for x in b["findings"]])
        self.assertFalse((self.root/"data").exists())
        argv,cwd,env=od.command(p)
        self.assertIn("game.hostname=Fixture Name",argv)
        self.assertIn("net.port=12143",argv)
        self.assertIn("status.bind=127.0.0.1:12144",argv)
        self.assertEqual(env,{})
        self.assertEqual(cwd,str(self.root/"bin"))
        # Core profile normalizes the default argument/executable fields to
        # empty strings, not None or a list. This must still launch-plan.
        self.assertTrue(cap.diagnostics({**p,"args":""})["start_candidate"])
        self.assertFalse(cap.diagnostics({**p,"args":"--data-dir /unexpected"})["start_candidate"])

    def test_byond_exact_native_data_and_topic_port(self):
        maker=self.file("tools/DreamMaker",execute=True)
        daemon=self.file("tools/DreamDaemon",execute=True)
        self.file("world/game.dme")
        self.file("world/game.dmb")
        p=self.profile("byond",entry="world/game.dmb",executable=str(daemon),compiler=str(maker))
        bad=cap.diagnostics(p)
        self.assertFalse(bad["start_candidate"])
        self.assertIn("byond_data_mismatch",[x["code"] for x in bad["findings"]])
        correct={**p,"data":str(self.root/"world/data")}
        good=cap.diagnostics(correct)
        self.assertTrue(good["start_candidate"])
        self.assertTrue(good["build_candidate"])
        self.assertEqual(good["network"]["transport"],"tcp")
        self.assertEqual(good["network"]["native_status_port"],12143)
        self.assertIn("byond_status_same_port",[x["code"] for x in good["findings"]])
        self.assertFalse(good["live_snapshot_verified"])
        self.assertFalse((self.root/"world/data").exists())

    def test_ss14_native_map_config_without_writing_or_assuming_preset(self):
        self.file("Content.Server",execute=True)
        cfg=self.file("server_config.toml",b"[database]\nengine=\"sqlite\"\nsqlite_dbpath=\"/some/absolute/db.sqlite\"\n")
        self.file("Resources/Prototypes/Maps/test.yml",b"- type: gameMap\n  id: FixtureMap\n  mapName: Fixture\n  mapPath: /Maps/test.yml\n")
        self.file("Resources/Maps/test.yml",b"fixture")
        original=cfg.read_bytes()
        bad=cap.diagnostics(self.profile("ss14",entry="Content.Server",data=str(self.root/"other-save"),map="FixtureMap"))
        self.assertFalse(bad["start_candidate"])
        self.assertIn("ss14_shared_database",[x["code"] for x in bad["findings"]])
        good=cap.diagnostics(self.profile("ss14",entry="Content.Server",map="FixtureMap",preset="Unverified"))
        self.assertTrue(good["start_candidate"])
        self.assertEqual(good["map_selection_state"],"observed_gameMap_id")
        self.assertEqual(good["build"]["state"],"not_applicable")
        self.assertIn("ss14_preset_unverified",[x["code"] for x in good["findings"]])
        self.assertEqual(cfg.read_bytes(),original)
        self.assertFalse((self.root/"data").exists())

    def test_invalid_ports_and_entry_scope_are_not_ready(self):
        bad=cap.diagnostics(self.profile("ss14",port=99))
        self.assertFalse(bad["start_candidate"])
        self.file("world/game.dme")
        out=cap.diagnostics(self.profile("opendream",entry="../outside.json"))
        self.assertFalse(out["start_candidate"])
        self.assertFalse(out["actual_runtime_verified"])

    def test_operator_facilities_do_not_infer_from_layout_or_status(self):
        self.file("world/game.dmb")
        daemon=self.file("tools/DreamDaemon",execute=True)
        for name in ("config/config.txt","config/maps.txt","config/admins.txt","config/admin_ranks.txt"):
            self.file(name,b"DO NOT READ CONTENT")
        p=self.profile("byond",entry="world/game.dmb",executable=str(daemon),data=str(self.root/"world/data"))
        self.file("world/data/station-console-live.json",b"not an actual feed")
        base=cap.diagnostics(p,{"pid":123,"running":True,"actual_port":12143,"tcp":True,
                                  "status":{"verified":True,"players":0}})
        facilities=base["operator_facilities"]
        self.assertTrue(facilities["local_config_paths_present"]["tg_style_layout_candidate"])
        self.assertEqual(facilities["facilities"]["access_control"]["availability"],"candidate_files_only")
        self.assertFalse(facilities["effective_access_verified"])
        self.assertFalse(facilities["generic_admin_channel"])
        self.assertFalse(base["actual_runtime_verified"])
        self.assertFalse(base["network_bind_verified"])
        self.assertFalse(base["status_endpoint_verified"])
        self.assertIsNone(base["health"]["player_count"])
        self.assertTrue(base["telemetry"]["file_present"])
        self.assertFalse(base["telemetry"]["snapshot_verified"])

    def test_observed_process_pid_ownership_and_actual_version_are_distinct(self):
        p=self.profile("opendream",entry="world/game.json")
        self.file("world/game.json",b"{}")
        self.file("bin/OpenDreamServer",execute=True)
        observed={"pid":321,"running":True,"process_identity_verified":True,
                  "actual_port":5555,"udp":True,"tcp":True,
                  "owned_listeners":{"pid":321,"game_port":12143,"status_port":12144,"bind":"127.0.0.1"},
                  "status_pid":321,"status":{"verified":True,"players":0},
                  "engine_version":{"verified":True,"pid":321,"value":"0.1.0"},
                  "live":{"available":True,"pid":321,"schema":"station-console-live.v1"}}
        actual=cap.diagnostics(p,observed)
        self.assertTrue(actual["actual_runtime_verified"])
        self.assertTrue(actual["network_bind_verified"])
        self.assertTrue(actual["status_endpoint_verified"])
        self.assertEqual(actual["network"]["observed_game_port"],12143)
        self.assertEqual(actual["health"]["player_count"],0)
        self.assertEqual(actual["operator_facilities"]["engine_version"]["value"],"0.1.0")
        self.assertTrue(actual["live_snapshot_verified"])
        # Wrong PID ownership, status identity and live generation cannot be
        # accepted even when everything else is marked running.
        wrong={**observed,"owned_listeners":{**observed["owned_listeners"],"pid":999},
               "engine_version":{**observed["engine_version"],"pid":999},
               "live":{**observed["live"],"pid":999}}
        result=cap.diagnostics(p,wrong)
        self.assertTrue(result["actual_runtime_verified"])
        self.assertFalse(result["network_bind_verified"])
        self.assertFalse(result["status_endpoint_verified"])
        self.assertFalse(result["live_snapshot_verified"])
        self.assertFalse(result["health"]["engine_version_verified"])
        self.assertIsNone(result["network"]["observed_game_port"])
        self.assertFalse(cap.diagnostics(p,{**observed,"ambiguous":True})["actual_runtime_verified"])

    def test_byond_observed_pre515_version_refuses_pid_feed(self):
        daemon=self.file("tools/DreamDaemon",execute=True)
        self.file("world/game.dmb")
        p=self.profile("byond",entry="world/game.dmb",executable=str(daemon),data=str(self.root/"world/data"))
        o={"pid":123,"running":True,"process_identity_verified":True,
           "engine_version":{"pid":123,"verified":True,"value":"514.1589"},
           "live":{"available":True,"pid":123,"schema":"station-console-live.v1"}}
        out=cap.diagnostics(p,o)
        self.assertEqual(out["telemetry"]["compatibility"],"unsupported_version")
        self.assertFalse(out["live_snapshot_verified"])
        self.assertTrue(out["health"]["engine_version_verified"])

    def test_ss14_access_and_round_guidance_are_not_remote_commands(self):
        self.file("Content.Server",execute=True)
        d=cap.diagnostics(self.profile("ss14",entry="Content.Server",args="--cvar example.setting=true"))
        rows=d["operator_facilities"]["facilities"]
        self.assertFalse(any(x["console_executable"] for x in rows.values()))
        self.assertEqual(rows["access_control"]["availability"],"profile_startup_only")
        self.assertEqual(rows["round"]["availability"],"upstream_fork_unverified")
        self.assertNotIn("ss14_args_pinned_gap",[f["code"] for f in d["findings"]])
        self.assertIn("ss14_args_configured",[f["code"] for f in d["findings"]])
        self.assertFalse(d["operator_facilities"]["native_access_adapter"]["runtime_verified"])
        self.file("data/.station-console-admin/station-console-access-ready.json",b"presence only")
        candidate=cap.diagnostics(self.profile("ss14",entry="Content.Server"))
        self.assertEqual(candidate["operator_facilities"]["native_access_adapter"]["availability"],"candidate_ready_file")
        self.assertFalse(candidate["operator_facilities"]["effective_access_verified"])
        verified=cap.diagnostics(self.profile("ss14",entry="Content.Server"),
            {"pid":22,"running":True,"process_identity_verified":True,
             "access_control":{"pid":22,"verified":True,"schema":"station-console-access-ready.v1"}})
        self.assertTrue(verified["operator_facilities"]["native_access_adapter"]["runtime_verified"])
        self.assertFalse(verified["operator_facilities"]["effective_access_verified"])



if __name__=="__main__":
    unittest.main()
