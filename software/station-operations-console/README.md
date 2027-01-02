# Universal Station Operations Console

A local Linux desktop hosting and acquisition manager for **Space Station 14**, **Space Station 13/BYOND**, and **OpenDream**. Development preview.

## Download and install

[Download the executable Python archive](https://raw.githubusercontent.com/mrcalzon02/HB-TTRPG-tools/main/software/station-operations-console/station_operations_console.pyz) (84,620 bytes).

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
- Explicit stable-version cleanup: preserve running/referenced/current builds and tenth-patch stable checkpoints, remove confirmed obsolete build binaries, archive unclassified legacy outputs recoverably. Campaign saves, maps, and source remain untouched.
- No external operating service is required. Network access is used for explicit acquisition requests and game services you choose to run.

## Engines and licensing

This app contains the manager's source only. Game servers, maps, proprietary BYOND distributions, third-party game assets and user data are not included. Follow each official project's build steps and license terms. Published game assets and software are selected from official upstream sources; downloads are not executed until the user chooses a build or launch action. Some SS13 forks do not publish runnable binaries; their sources must be built with compatible installed toolchains.

## Source and reproducible packaging

Nine Python source modules live in [src/](src/); acquisition fixtures live under [tests/](tests/).

```bash
cd software/station-operations-console
PYTHONPATH=src python3 -m unittest discover -s tests
python3 -m zipapp src -o station_operations_console.pyz --compress -p '/usr/bin/env python3'
```

The checked-in package's SHA-256 is in [SHA256SUMS](SHA256SUMS). A repackage may differ byte-for-byte because ZIP timestamps and compression implementations differ.

## Verification

The nine packaged modules passed Python syntax and import checks, the ZIP application's help entry ran, five offline acquisition and eleven live-feed reader fixtures passed, and external-process discovery passed. Native static map terrain was decoded from an authored map. Native live map/player publishing remains uncompiled/unverified. Native server operation on each supported fork and its dependencies has not yet been independently qualified. This is a local hosting development preview, not a claim that every SS13 fork builds or runs unchanged.

## Development track

[Independent master development plan](MASTER_DEVELOPMENT_PLAN.md) · [Six-lane execution workboard](DEVELOPMENT_LEDGER.json). Stable releases are separate from any particular server or game project.
