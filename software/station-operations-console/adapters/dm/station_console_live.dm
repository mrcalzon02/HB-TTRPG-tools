// Station Operations Console optional native DM exporter.
// Include only in a project the owner controls, and explicitly call
// station_ops_console_publish_live("data") (or the chosen game data path)
// from the game's own bounded maintenance scheduler. No automatic startup,
// /world override, client command, Topic handler, process launch, DLL, or
// shell call is installed by this include.
//
// BYOND requires 515+ (world.process, official 515 release notes).
// OpenDream reviewed at 15761a85e0a32943d79dd54337500de99b1e6ccc:
// DreamObjectWorld.cs: process = Environment.ProcessId; timeofday = UTC
// deciseconds; realtime uses a broken Milliseconds component at this pin.
// Its native time2text uses the current UTC date for timeofday values.
// Therefore use timeofday + explicit UTC offset, not realtime.
//
// One actual native turf z level = one map/grid, with half-open bounds and
// half-open horizontal RLE runs. Terrain prototype/density colors are
// diagnostic, not game artwork or a claim about objects, walls, atmos,
// hidden areas, or traversability. All native clients are sampled; those
// without an actual in-world mob location remain explicitly unplaced.
// No IP addresses, secrets, chat, or save contents are collected.
//
// The caller chooses the data directory, relative to the game's own native
// resource root (or an owner-approved absolute native path). OpenDream's
// resource root is the compiled world's directory, NOT necessarily its
// Robust --data-dir. Coordinate the exact OS path with the console.
// No portable atomic rename exists in this verified native API; writes
// delete only the dedicated snapshot filename, then write one complete
// JSON string. The console must reject missing/partial/wrong-schema files
// and must independently compare the operating-system process PID.
// Bounded caps intentionally produce a held, NON-live diagnostic rather
// than a plausible but incomplete map. Large maps need a separate reviewed
// incremental implementation before this adapter is production qualified.

/proc/station_ops_console_native_utc()
	// The date is sampled in time2text; reject midnight rollover between
	// taking the timeofday sample and formatting it.
	var/before = world.timeofday
	if(!isnum(before) || before < 0 || before >= 864000)
		return null
	var/text_value = time2text(before, "YYYY-MM-DDThh:mm:ss", 0)
	var/after = world.timeofday
	if(!isnum(after) || after < before || after >= 864000 || !istext(text_value) || length(text_value) != 19)
		return null
	return "[text_value]Z"

/proc/station_ops_console_pid()
	var/pid = world.process
	// DM numeric values have floating-point precision. Limit to the exact
	// integer representable range, and never invent a fallback PID.
	if(!isnum(pid) || pid <= 0 || pid >= 16777216 || round(pid) != pid)
		return null
	return pid

/proc/station_ops_console_write_payload(filename, list/payload)
	// BYOND text2file appends, while the reviewed OpenDream implementation
	// overwrites. A single fresh write avoids cross-engine append ambiguity.
	// Do not use fcopy staging: the reviewed OpenDream resource loader caches
	// loaded bytes by path, so repeatedly copying one temp file can be stale.
	var/encoded = json_encode(payload)
	if(!istext(encoded) || !length(encoded) || length(encoded) > 8388608)
		return 0
	if(fexists(filename) && !fdel(filename))
		return 0
	return text2file(encoded, filename)

/proc/station_ops_console_hold(filename, reason, native_pid, native_utc)
	// Deliberately not station-console-live.v1. A held snapshot must not be
	// promoted into an empty/partial verified map by an existing reader.
	station_ops_console_write_payload(filename, list(
		"schema" = "station-console-dm-held.v1",
		"generated_at_utc" = native_utc,
		"pid" = native_pid,
		"reason" = reason,
		"complete" = 0))
	return 0

/proc/station_ops_console_publish_live(data_directory)
	if(!istext(data_directory) || !length(data_directory) || length(data_directory) > 512)
		return 0
	var/filename = "[data_directory]/station-console-live.json"
	var/pid = station_ops_console_pid()
	var/started = station_ops_console_native_utc()
	if(isnull(pid) || isnull(started))
		return station_ops_console_hold(filename, "native_pid_or_utc_unavailable", pid, started)
	var/x_count = world.maxx
	var/y_count = world.maxy
	var/z_count = world.maxz
	if(!isnum(x_count) || !isnum(y_count) || !isnum(z_count) || x_count < 1 || y_count < 1 || z_count < 1)
		return station_ops_console_hold(filename, "no_instantiated_world_bounds", pid, started)
	if(x_count > 4096 || y_count > 4096 || z_count > 64 || x_count*y_count*z_count > 131072)
		return station_ops_console_hold(filename, "native_map_cell_limit_exceeded", pid, started)
	var/list/maps = list()
	var/list/legend = list()
	var/list/legend_keys = list()
	var/list/known_levels = list()
	var/total_runs = 0
	var/total_tiles = 0
	for(var/z = 1; z <= z_count; z++)
		var/list/runs = list()
		var/tiles = 0
		var/x_min = x_count
		var/y_min = y_count
		var/x_max = 0
		var/y_max = 0
		for(var/y = 1; y <= y_count; y++)
			var/open_tile_id = null
			var/open_x = 0
			// Extra sentinel column closes a final open run, without sampling
			// outside the real native world bounds.
			for(var/x = 1; x <= x_count + 1; x++)
				var/tile_id = null
				if(x <= x_count)
					var/turf/T = locate(x, y, z)
					if(istype(T, /turf) && T.x == x && T.y == y && T.z == z)
						tiles++
						total_tiles++
						x_min = min(x_min, x)
						y_min = min(y_min, y)
						x_max = max(x_max, x)
						y_max = max(y_max, y)
						var/type_name = "[T.type]"
						var/dense = T.density ? 1 : 0
						var/key = "[type_name]|[dense]"
						tile_id = legend_keys[key]
						if(isnull(tile_id))
							if(legend.len >= 4096)
								return station_ops_console_hold(filename, "native_tile_legend_limit_exceeded", pid, station_ops_console_native_utc())
							tile_id = "t[legend.len+1]"
							legend_keys[key] = tile_id
							legend[tile_id] = list("name" = type_name, "color" = (T.density ? "#66717E" : "#B9C3CF"))
				if(tile_id != open_tile_id)
					if(!isnull(open_tile_id))
						total_runs++
						if(total_runs > 65536)
							return station_ops_console_hold(filename, "native_run_limit_exceeded", pid, station_ops_console_native_utc())
						runs += list(list(y, open_x, x, open_tile_id))
					open_tile_id = tile_id
					open_x = x
		if(tiles > 0)
			var/map_id = "dm-z-[z]"
			var/grid_id = "dm-grid-[z]"
			known_levels["[z]"] = map_id
			var/list/grid = list("id" = grid_id, "name" = "Z [z]",
				"bounds" = list(x_min, y_min, x_max+1, y_max+1),
				"runs" = runs, "tiles" = tiles)
			maps += list(list("id" = map_id, "name" = "Z [z]", "grids" = list(grid)))
	if(!total_tiles || !maps.len)
		return station_ops_console_hold(filename, "no_instantiated_turf_observed", pid, station_ops_console_native_utc())
	var/list/players = list()
	for(var/client/C)
		if(players.len >= 1024)
			return station_ops_console_hold(filename, "native_client_limit_exceeded", pid, station_ops_console_native_utc())
		var/mob/M = C.mob
		var/player_name = "Connected client"
		if(M && istext(M.name) && length(M.name))
			player_name = copytext(M.name, 1, 129)
		else if(istext(C.key) && length(C.key))
			player_name = copytext(C.key, 1, 129)
		// Native client reference is a per-process identity, not a permanent
		// account identifier. No coordinate is inferred from client.eye.
		var/player_id = "dm-client-\ref[C]"
		var/list/player = list("id" = player_id, "name" = player_name,
			"map_id" = null, "grid_id" = null, "x" = null, "y" = null,
			"coordinate_space" = "unplaced", "status" = "unplaced")
		if(M && M.x > 0 && M.x <= x_count && M.y > 0 && M.y <= y_count && M.z > 0 && M.z <= z_count)
			var/map_id = known_levels["[M.z]"]
			var/turf/actual = locate(M.x,M.y,M.z)
			if(!isnull(map_id) && istype(actual,/turf) && actual.x == M.x && actual.y == M.y && actual.z == M.z)
				player["map_id"] = map_id
				player["grid_id"] = "dm-grid-[M.z]"
				player["x"] = M.x
				player["y"] = M.y
				player["coordinate_space"] = "grid"
				player["status"] = "placed"
		players += list(player)
	if(world.maxx != x_count || world.maxy != y_count || world.maxz != z_count)
		return station_ops_console_hold(filename, "native_world_bounds_changed", pid, station_ops_console_native_utc())
	var/finished = station_ops_console_native_utc()
	if(isnull(finished) || station_ops_console_pid() != pid)
		return station_ops_console_hold(filename, "native_finish_identity_unavailable", pid, finished)
	return station_ops_console_write_payload(filename, list(
		"schema" = "station-console-live.v1",
		"generated_at_utc" = finished,
		"pid" = pid,
		"maps" = maps,
		"players" = players,
		"legend" = legend))
