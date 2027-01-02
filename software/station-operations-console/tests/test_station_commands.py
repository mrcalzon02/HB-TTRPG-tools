"""Offline catalogue contract tests; no server, network or shell execution.
Run beside station_commands.py: python3 -m unittest -v test_station_commands
"""
import unittest
import station_commands as commands

BASE_IDS = [
  "instance_status",
  "instance_start",
  "instance_stop",
  "instance_restart",
  "instance_logs",
  "engine_status",
  "instance_profile",
  "map_catalog",
  "map_preview",
  "map_live",
  "instance_build",
  "instance_cleanup",
  "runtime_discover",
  "runtime_acquire",
  "access_list",
  "whitelist_add",
  "whitelist_remove",
  "blacklist_add",
  "blacklist_remove",
  "server_ban",
  "server_unban",
  "whitelist_enable",
  "whitelist_disable",
  "round_start",
  "round_end",
  "round_restart_normal",
  "round_restart_now",
  "round_delay",
  "round_force_preset",
  "round_set_preset",
  "round_latejoin",
  "round_ready_all",
  "native_map_select",
  "native_map_list",
  "native_map_load",
  "native_map_save",
  "native_grid_save",
  "native_maps",
  "native_grids",
  "native_player_list",
  "native_kick",
  "native_admin_who",
  "native_player_panel",
  "native_role_ban",
  "native_role_unban",
  "native_panic_bunker",
  "native_chat_toggle",
  "native_announcement",
  "native_clock",
  "native_network_audit",
  "native_memory",
  "native_gc",
  "native_save_config",
  "native_safe_shutdown",
  "byond_compile",
  "byond_host",
  "byond_port",
  "byond_goon_start",
  "byond_goon_map",
  "byond_tg_config",
  "byond_tg_data_backup",
  "byond_connect_url",
  "opendream_compile",
  "opendream_host",
  "opendream_connect",
  "opendream_map_settings"
]

class CommandCatalogueTests(unittest.TestCase):
    def test_original_ids_and_unique_rows(self):
        self.assertEqual([r["id"] for r in commands.COMMANDS[:len(BASE_IDS)]],BASE_IDS)
        self.assertEqual(len(commands.COMMAND_BY_ID),len(commands.COMMANDS))
        self.assertGreaterEqual(len(commands.COMMANDS),133)

    def test_new_reference_only_no_dispatch(self):
        required={"id","label","description","engine","category","kind","parameters",
                  "native_command","native_api","evidence","supported","typed_operation",
                  "requires","availability"}
        for row in commands.COMMANDS:
            self.assertTrue(required <= row.keys(),row["id"])
            self.assertIn(row["kind"],("read-only","mutation"))
            self.assertTrue(row["evidence"],row["id"])
            self.assertTrue(all(link.startswith("https://") for link in row["evidence"]),row["id"])
            self.assertEqual(row["supported"],row["typed_operation"] is not None,row["id"])
            if "operation" in row:
                self.assertEqual(row["operation"],row["typed_operation"])
            self.assertFalse(row["parameters"]["additionalProperties"])
        for row in commands.COMMANDS[len(BASE_IDS):]:
            self.assertIn("operation",row)
            self.assertEqual(row["operation"],row["typed_operation"])
            self.assertFalse(row["supported"])
            self.assertIsNone(row["typed_operation"])
            self.assertEqual(row["availability"],"documented-only")

    def test_fork_filter_keeps_generic_and_excludes_unrelated(self):
        tg=commands.command_catalog(fork="tgstation")
        ids={r["id"] for r in tg}
        self.assertIn("instance_status",ids)
        self.assertIn("tgstation_kick",ids)
        self.assertIn("byond_tg_config",ids)
        self.assertNotIn("goonstation_mute",ids)
        self.assertNotIn("byond_goon_map",ids)
        self.assertNotIn("native_respawn",ids)
        pers=commands.command_catalog(fork="ss14-persistence")
        self.assertIn("persistence_looc_mute",{r["id"] for r in pers})
        self.assertNotIn("tgstation_kick",{r["id"] for r in pers})
        with self.assertRaises(ValueError):
            commands.command_catalog(engine="ss14",fork="tgstation")

    def test_search_and_availability(self):
        rows=commands.command_catalog(engine="byond",query="mute",category="moderation")
        self.assertTrue(rows)
        self.assertTrue(all(not r["supported"] for r in rows))
        self.assertIn("paradise_mute",{r["id"] for r in rows})
        self.assertFalse(commands.command_catalog(engine="byond",query="mute",supported_only=True))
        self.assertEqual(commands.command_catalog(fork="goonstation",query="restart",supported_only=True)[0]["id"],"instance_restart")

    def test_copy_isolation(self):
        row=commands.get_command("tgstation_kick")
        row["supported"]=True
        row["parameters"]["properties"]["target"]["type"]="mutated"
        self.assertFalse(commands.get_command("tgstation_kick")["supported"])
        self.assertEqual(commands.get_command("tgstation_kick")["parameters"]["properties"]["target"]["type"],"string")
        listing=commands.command_catalog(fork="tgstation")
        listing[0]["description"]="changed"
        self.assertNotEqual(commands.get_command(listing[0]["id"])["description"],"changed")

if __name__=="__main__":unittest.main()
