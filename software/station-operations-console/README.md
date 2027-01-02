# Universal Station Operations Console

A local Linux desktop hosting and acquisition manager for **Space Station 14**, **Space Station 13/BYOND**, and **OpenDream**. Version 0.1.6 development preview.

## Download and install

[Download the executable Python archive](https://raw.githubusercontent.com/mrcalzon02/HB-TTRPG-tools/main/software/station-operations-console/station_operations_console.pyz) (211,166 bytes).

Requirements: Linux with Python 3.11 or later, a desktop browser, and a working normal-user systemd session. Run as your desktop user, not root:

```bash
python3 ~/Downloads/station_operations_console.pyz --install
```

Open **Station Operations Console** from the desktop or Applications. Re-running the installer replaces only a matching previous console process; running game services are not stopped. The console detects existing same-user SS14 processes, resolves their actual runtime, config and save directory, and creates a detected profile when those are identifiable. The console binds only to loopback; it does not open firewall or router ports. It does not install game engines automatically.

## Features

- Named server profiles, map/preset and SS14 authentication/whitelist options, configurable ports and resource limits.
- Official project catalogue with nine entries, native SS14 publisher builds, GitHub release assets and pinned source acquisitions. Source alternatives may require submodules and their project's own build environment.
- Native BYOND DreamDaemon/DreamMaker and OpenDream compiler/server integration with game-specific entry paths.
- Dedicated map browser with actual SS14 tile/DMM schematics, selectable SS14 map IDs, native loaded-map and player follow controls. Live positions require a compatible opt-in game publisher; [native adapter source and integration](adapters/README.md).
- Start, stop, restart, build, live process and resource statistics, native status queries where supported, network listening ports and server logs.
- Live rolling host and per-instance graphs: CPU, memory, network transfer, disk, uptime, observed players and native tick rate when exposed. History is retained locally in a bounded private file when available; memory-only sampling continues if persistence is unavailable.
- Native typed whitelist, manual blacklist and ban/unban management; announcements, lobby countdown pause/resume, round status and exact-account kick require the matching opt-in SS14 adapter. Native list membership is not itself proof of universal connection denial.
- Typed command catalogue (133 core reference entries plus five native operator records where applicable); documented-only commands remain disabled. No arbitrary console execution.
- Local connectivity troubleshooting and sanitized JSON diagnostic export; no external reachability or authentication claim without observations. Eleven fork descriptors with 28 source-qualified capability fields apiece and explicit SDK/BYOND requirements; not runtime certification.
- Export current-profile and host statistics to explicit new history or summary CSV files, with observed and missing sample counts and honest downsampling coverage. Portable settings JSON export and preview-only import, without local paths, raw arguments or automatic launching.
- Operator activity tab: bounded, owner-private structured receipts, per-profile/fork filtering, no raw player or credential data.
- Resumable acquisition, stopped-server verified backup and restore to separate data, backup inventory, verification, pinning and selected retention.
- Explicit stable-version cleanup: preserve running/referenced/current builds and tenth-patch stable checkpoints, remove confirmed obsolete build binaries, archive unclassified legacy outputs recoverably. Campaign saves, maps, and source remain untouched.
- No external operating service is required. Network access is used for explicit acquisition requests and game services you choose to run.

## Engines and licensing

This app contains the manager's source only. Game servers, maps, proprietary BYOND distributions, third-party game assets and user data are not included. Follow each official project's build steps and license terms. Published game assets and software are selected from official upstream sources; downloads are not executed until the user chooses a build or launch action. Some SS13 forks do not publish runnable binaries; their sources must be built with compatible installed toolchains.

## Source and reproducible packaging

Twenty Python source modules live in [src/](src/); acquisition fixtures live under [tests/](tests/).

```bash
cd software/station-operations-console
PYTHONPATH=src python3 -m unittest discover -s tests
python3 -m zipapp src -o station_operations_console.pyz --compress -p '/usr/bin/env python3'
```

The checked-in package's SHA-256 is in [SHA256SUMS](SHA256SUMS). A repackage may differ byte-for-byte because ZIP timestamps and compression implementations differ.

## Verification

All twenty packaged Python modules compile, 177 offline regression tests passed, JavaScript syntax passed, and the ZIP application help entry ran. Native live map/player, access-control and operator publishers remain source-only, uncompiled and unverified. Native server hosting on each supported fork still requires qualification. The graph history uses actual available samples; missing measurements remain unknown.

## Development track

[Independent master development plan](MASTER_DEVELOPMENT_PLAN.md) · [Six-lane execution workboard](DEVELOPMENT_LEDGER.json). Stable releases are separate from any particular server or game project.
