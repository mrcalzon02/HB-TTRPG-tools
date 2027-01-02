# Native station live telemetry adapters

The console reads an opt-in, **same-owner, PID-bound local JSON file** named `station-console-live.json` in the actual server profile's data directory. It accepts a fresh schema `station-console-live.v1` snapshot only, rejects stale/wrong-PID/unsafe files and never reconstructs positions from the public player count. No public HTTP telemetry endpoint is introduced.

## SS14: Aster Reach / compatible Robust-based source builds

Include both files in the native server project's `Content.Server/_AsterReach/Telemetry/` source directory:

- [StationConsoleLiveTelemetrySystem.cs](ss14/StationConsoleLiveTelemetrySystem.cs)
- [StationConsoleLiveTelemetrySystem.Grids.cs](ss14/StationConsoleLiveTelemetrySystem.Grids.cs)

They are authored against the Aster Reach pinned Robust APIs. Compile the matching native server and client as required by the game. The Console sets `ASTER_REACH_STATION_CONSOLE_LIVE=1` for its SS14 launches. The publisher writes privately permissioned, atomically replaced data into the actual server user-data directory on Linux. It captures actual connected sessions and grid/map positions, not NPCs or guessed player placement. Grid geometry and player locations reflect native snapshots (3 s cadence, bounded capture), and explicitly report truncation/unplaced status. An unchanged official SS14 package will still have static maps and native player count but no private live-map feed.

## BYOND / OpenDream

The optional [DM exporter](dm/station_console_live.dm) is a source include for an explicitly integrated, compatible game. It is not injected into a running game and cannot be added to an existing precompiled DMB by this console. A project owner must include it and deliberately call its publisher on an appropriate native interval. Native BYOND version 515+ and compatible OpenDream builds are required for an exact server PID. The DM destination must be the actual chosen game data directory, whose path conventions vary by fork. The reader rejects incomplete writes instead of claiming an atomic native publication.

## Qualification

The console's map decoder and input validation have offline checks. Both game-native publishers are **source-only**; compilation, actual live process startup, file creation, player movement and map transitions require native engine/owner verification before functional live support is claimed. Never point the console at a synthetic record to present it as gameplay telemetry.

## Native access and operator adapters (0.1.3 preview)

The SS14 access and operator bridges are source-only. The access bridge is built against compatible native database, whitelist and ban-manager extensions; its records are included as integration reference, not a drop-in patch for arbitrary upstream builds. Build the game with matching native API implementations. Explicitly enable private administrator or operator controls in the saved profile before start. Native list, whitelist membership and manual blacklist membership are separate from server bans. Operator support includes native round status, observed tick rate, announcement dispatch and pre-round lobby pause/resume; no arbitrary console or forced persistent round restart. Existing server releases lacking these adapters report unavailable.

0.1.5 extends the private operator mailbox with an exact nonzero native account UUID and explicit reason for kick. Native session/channel is rechecked before disconnect; applied means immediate channel state readback, dispatched means disconnect was requested. Neither claims client receipt. No ban is created. Old native adapters do not expose kick.
