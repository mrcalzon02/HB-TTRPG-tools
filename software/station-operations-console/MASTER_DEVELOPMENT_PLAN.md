# Universal Station Operations Console — independent master development plan

**Owner directive:** 2027-01-01. This is an independent desktop server-operations product, not a subsystem of a particular game or another management service. Its primary job is to acquire, configure, launch, monitor, maintain, and recover Space Station servers with minimal manual intervention.

## Release and acceptance policy

- Maintain the Console's own semantic version series. Every **tenth patch** is a candidate stable milestone (e.g. 0.1.10, 0.1.20); promote only after actual acceptance. Retain one qualified copy of each stable milestone, the active release and its saves; retire obsolete intermediate compiled builds. Keep authored maps, source history, independent saves, receipts and user preferences separate from runtime binaries.
- Source, syntax checks, offline fixture tests, native engine launch, actual operator use, and independent save/reopen are separate evidence levels. Do not imply that a game or fork is supported because the catalogue knows its repository.
- Every user-facing action should either work directly or provide a concise concrete blocker. Routine operation uses the existing local owner session; no redundant password confirmations. Acquisition and execution are separate intentional actions. Never silently open a router, advertise to a public hub, bypass game authentication, or grant admin rights.
- The desktop service binds only to loopback by default. No unrelated service status or unrelated project data in the interface.

## P0 — core hosting, recovery, and truthful status

| Work package | Required operator functionality | Native acceptance |
|---|---|---|
| Profiles & instances | Named profiles; version, engine, save and map identities; clone settings without cloning live data; edit startup presets; launch, graceful stop, restart, independent instances; explicit runtime pick and auto-select detected active server. | Adopt an existing same-owner process; recover UI after restart; launch two separate saves on distinct ports; no duplicate process or mixed data. |
| Version & installation | Official download sources; platform and version selectors; source vs runnable binary visibly distinguished; checksum/signature evidence; resumed download and progress, cancellation and resumable staging; local cache reuse; immutable install receipt. | Actual publisher download, checksum, correct extraction, actual installed server startup; malformed archive and failed download leave no false installation. |
| Engine adapters | SS14 native .NET package and source checkout, BYOND DreamMaker/DreamDaemon, OpenDream compiler/server. Optional official runtime toolchain acquisition (with license and supported version); exact binary and dependency detection; native per-fork entry selection. | One actual owner-run build/start/stop per declared compatible engine; fork-specific prerequisites recognized. Never run a source archive as an executable. |
| Process ownership | Discover existing servers irrespective of selected profile, actual runtime/save/ports, same-user process identity; manage tracked instances without killing unrelated tasks; clear status for booting, running, ready, stopped, crashed, held. | External start from desktop shortcut, adoption, actual native process/status, graceful stop and restart; locks and data custody preserved. |
| Port and connectivity | TCP/UDP actual listeners and conflicts; bind choices; native status endpoint, connection URI; local, LAN and explicitly configured public diagnostics; browser launcher link; interface and access settings as documented by each engine. | Verify actual bind and matching process; local client connection. Public access/advertisement requires an explicit operator decision; no default firewall/router changes. |
| Live monitoring | Host/process CPU, RAM, swap, disk, throughput, uptime, restart count; actual native player count, availability indicator and logs. Resource limits per instance and readable warnings. | Real PID-bound metrics over time, native status counts; unknown remains unknown, never inferred zero. |
| Log console and recovery | Live log tail, severity/text/date filters, saved log history, export/redaction, crash message and latest error context; direct links to runtime/settings; orderly retry and restore. | Trigger a controlled failed startup; existing saves untouched; visible actionable reason; successful retry. |

## P1 — maps, players and operator-grade native administration

| Work package | Feature backlog |
|---|---|
| Map library | Dedicated map tab: discover map prototype IDs and actual files, named map cards, searchable map and fork filters, static overview directly from selected native SS14 chunks or DM map data and owner-selected saved snapshots; native resource fidelity (see dedicated acceptance below), Z-level/grid selector, dimensions/tile counts, zoom/fit/pan, landmarks if explicitly serialized, next-start map selection, clear preview-only entries, per-profile favorite maps, map rotation/preset controls. |
| Live map feed | Opt-in native read-only same-owner local telemetry, actual loaded map/grid catalogue, current live terrain and transforms, map/world overview, per-grid preview, distinct static/live indications, timestamp and staleness, explicit truncation, no simulated missing maps. Match process PID and native data directory; never expose player locations via unauthenticated LAN/public endpoint. |
| Player tracking | Native connected players with character display name, current map/grid and coordinates, player selector and tab/previous/next controls, center/follow player, jump to map, general and focused views, EVA/map-world placement, unplaced or disconnected status, player counts where available. Keep character telemetry private; no account IDs/IPs in public or debug output. |
| Player and moderation administration | Engine-supported admin API/console only: roster, role/observer/connection status, ping and join/leave timeline, server messages, notes, mute/kick/ban/whitelist, permissions and delegated roles; optional native administrative follow/teleport actions only when explicitly authorized and auditable. No authentication bypass; avoid transmitting credentials into logs. Separate destructive actions with meaningful scope confirmation, not repeated routine re-authentication. |
| Live map/session actions | Native round timer/run level, pause/resume where supported, round reset/restart and scheduled maintenance with player notice; controlled map rotation and lobby/late-join options; actual game-provided server health and tick rate; goal is native operation, not inferred labels. Preserve persistent campaigns unless explicitly resetting a selected save. |
| Configuration | Typed engine-specific settings: ports/auth/whitelist/advertise, map presets, server name, limits, round settings, fork-specific paths and supported config keys. Form and expert raw file preview, backup/diff before applying, validation errors, revert to known configuration, immutable defaults, optional per-world overrides; never accidentally overwrite a different profile. |
| Save & backup workflow | Named campaign saves independent of runtime; one-click safe checkpoint/manual backup, timed retained backups, storage inventory, incremental checksum manifests, save export/import for selected profile, test restore to a separate directory, actual save/reopen proof, backup destination and space limits; no deleting player data during runtime cleanup. |
| Version maintenance | Human-readable release labels, stable every tenth, current/pinned locks, one-click obsolete build cleanup with exact active/config/data references, bytes reclaimed, unknown version archive, optional storage drive destination, verify archive completeness and next-version rollback; keep source history and save compatibility distinct. |

## P2 — fleet operations, quality of life and distribution

- **Operator dashboard:** overview of all instances and ports, per-instance and aggregate network/storage/CPU graph, pinned favorites, searchable inventory, clear status colors with text, compact and large-screen layouts, keyboard navigation, log shortcuts, contextual links to fork wikis, dark/light themes, timestamps in local timezone.
- **Job orchestration:** durable queue for acquire/build/install/start/stop/backup/cleanup, live progress, cancel and resume where safe, error retry, dependency-aware execution, concurrency limits on shared CPUs/RAM/storage, exact repeat prevention and recovery after console process restart.
- **Updates and self-service:** discover publisher versions, compare release notes, select staged update, retain verified stable checkpoint, check save/engine compatibility, one-click staged install and safe switch, rollback on actual failure, review before public changes; app self-update with actual version labels and no unrelated service dependency.
- **Storage & network tools:** estimate required disk and bandwidth, multi-drive workspace roots, safe relocation of compiled products, local cache/de-duplication where license permits, detect port usages, LAN connection copy/QR code, documented public-host diagnostics and private default, no firewall auto-edits.
- **Engine-specific plugin contract:** adapters publish capabilities and supported options, optional native telemetry observer, feature-unavailable messages, toolchain versions/installation pointers, verified fork build instructions with map configuration, source-submodule checkout and dependency acquisition; official catalogue extension process.
- **Operational reporting:** uptime and incident summaries, basic performance history, export CSV/JSON, configurable threshold alerts (disk/RAM/crash/port loss), optional log rotation, no mandatory telemetry relay or external account.
- **Distribution:** reproducible source and downloadable app in Software collection; Linux desktop shortcut and update lifecycle first; evaluate Windows native service backend/desktop installer and macOS after Linux acceptance. No implied platform support before actual validation.
- **Accessibility:** tooltips/short help per setting, sensible defaults, responsive maps and UI, clear keyboard focus, color-independent status, screen-reader labels, understandable prerequisites and errors.
- **Testing and security:** native engine smoke tests, exact map parser fixtures, stale/incorrect PID feed refusal, executable provenance, safe ZIP extraction, no shell injection through settings, local request token and same-host checks, path isolation, runtime ownership/cleanup safety, backup/restore and upgrade fixtures; real operator feedback drives acceptance.

## Six-lane construction

| Lane | Primary ownership | Immediate next |
|---|---|---|
| B27 | Official catalogue, engine distributions, map/grid discovery | Native grid feed, source acquisition docs and map/version catalog parity. |
| B29 | Acquisition, version and dependency pipeline, retained data validation | Official assets, resumable downloads, source submodule acquisition and offline fixture expansion. |
| B38 | Operator interface, maps and player navigation | Live/static Maps mode, all-player list, focused follow view and responsive operator controls. |
| B43 | Native SS14 and BYOND hosting/runtime mechanics | Native private map/player feed; actual engine startup and process adoption. |
| B44 | OpenDream/DM adapter, engine-specific configuration and administration | Verified native telemetry and real supported fork capability matrix. |
| B46 | Host metrics, runtime custody, live reading and recovery | Strict fresh native telemetry, stable-runtime retirement, backup/restore foundations. |
| Architect | Dependencies, exact integration, user-visible releases and acceptance | Keep independent Console workboard and package; verify native readiness before claiming support. |

## Current implementation boundary

Initial downloadable preview includes local profiles, native launch adapters, nine official project entries, publisher build acquisition, host telemetry, version retention, and logs. External SS14 process detection has been repaired in public source and package. Static map preview, live-map browsing and player follow UI are implemented in the 0.1.2 preview. The native SS14 and optional DM publishers are source-only and require a native build and real operator qualification. Actual SS14/SS13/OpenDream player positions require a compiled and enabled native publisher; existing unmodified official packages do not provide that feed. This status must remain explicit until native tests and owner operation prove otherwise.

## Completion rule

A feature is done when the operator can actually perform the intended action through the Console on the supported engine, its observable effect is correct, failure/rollback behavior is practical, and the matching guide text is accurate. Complete work is recorded against the exact source/package version, native environment, result and remaining blocker. A broad source index or feature count alone is not completion.


## 0.1.3 preview checkpoint

Integrated real process-scoped statistics and 10 live graph views, command catalogue with typed manager operations, native private SS14 access and operator adapter sources, exact map selection, resumable acquisition, verified backup/restore and selected retention. 76 offline tests pass; native compile and actual server/player/permission operation are outstanding. Next scope: durable graph history, fork-specific command coverage (133 source-evidenced catalogue records already authored, separate integration), activity receipts and process acceptance checks. No game restart or deployment by this release.


## 0.1.4 preview checkpoint

Added the 133-record engine/fork command catalogue, fork filter, persistent private bounded graph history, and operator activity receipts with an explicit retained history view. 120 offline tests passed including 21 process/dispatch acceptance cases. Native game adapters remain uncompiled; no live server was restarted. Next: native exact-account kick support, engine/fork capability descriptors, and sanitized diagnostics export. The stable checkpoint remains every tenth patch after actual qualification.


## 0.1.5 preview checkpoint

Implemented sanitized diagnostics export, local PID/socket-ownership connectivity classification, an 11-fork × 28-capability source-pinned descriptor manifest, and exact-account native kick source with fresh PID/boot/account-correlated private receipts. Manager and UI expose only typed operations; the native kick is disabled until a compatible server is compiled and opt-in. 150 offline tests passed; no native game or host changed. Next: CSV metrics export and native runtime qualification, followed by further compatible engine management tools.


## 0.1.6 preview checkpoint

Added per-profile and host CSV graph history/summary export, observed/missing sample coverage and finite-value aggregates; portable settings JSON export and strictly preview-only import; sanitized connectivity details in diagnostic JSON and valid multicore process CPU. All 177 offline regression tests passed, including thirteen independent scoped export/dispatch acceptance checks. No live changes. Native connected-account roster source materialized as held game composition 85; manager integration, native qualification, threshold alerts and exact publisher-specific BYOND status queries remain next.


## Native saved-map preview fidelity (owner requirement, 2027-01-02 UTC)

The Static Map tab must display the actual selected map as serialized by its own engine and installed fork, independent of whether a server is running. Do not use generic artwork, a stock map image, a reconstruction from another fork, or live telemetry as a substitute for saved state.

- **Saved source:** discover native registered SS14 map prototype paths and unpacked map YAML; support explicitly selected owner-local persistent map/save snapshots as separate entries where the engine exposes native readable map files. For BYOND/OpenDream use the selected source tree's DMM and compatible native saved-map format where available. Distinguish original start map, selected saved snapshot, and active live map; display actual source identity, last write time and grid/Z-level. Do not silently use a pristine map when a different saved snapshot is selected.
- **Native fidelity:** resolve tile names/variants, grid transforms, rotation and position, entity prototypes and saved overrides from the selected installation. Resolve native tiles and sprites (RSI states/directions/layers or DMI icons/states) from matching installed resources, using a native render/export path when necessary. Position saved entities with actual serialized transforms and nesting rules; never invent geometry, equipment or state. Label the existing color-coded schematic separately, and explicitly indicate unavailable assets, unsupported formats or unrepresented entities.
- **Operator workflow:** list map files and saved snapshots, preview the actual selected file without starting a server or changing it, refresh after file edits, pan/zoom/fit and select native grids/Z-levels; allow side-by-side static versus live views only with a fresh native publisher. Preserve exact map provenance when switching profiles; cache only against source changes.
- **Acceptance:** compare a real multi-grid SS14 map and a real multi-Z DMM against matching engine/editor renders; check tile coordinates, orientation, grid placement, walls/doors, machines, and modified saved map geometry. Verify a saved-map edit appears on refresh, a different selected save does not reuse an old preview, and offline rendering makes no network request or game-state mutation. Missing or unsupported data is visibly reported.

Existing 0.1.6 source already reads native registered map YAML/serialized chunks and DMM turf keys, with metadata-based catalog invalidation. Its output is explicitly schematic, approximate entity markers, and grid-local coordinates, not an exact game-sprite/world render. Saved-snapshot discovery and native visual fidelity are outstanding; do not label them shipped until the real-map acceptance above succeeds. B27 owns source discovery and provenance, B38 owns static display/navigation and resource rendering, B43/B44 own native engine parity, B46 owns invalidation and offline custody. B29 owns fixtures and comparative readback. Architect integrates after the current independent game qualification without interrupting it.
