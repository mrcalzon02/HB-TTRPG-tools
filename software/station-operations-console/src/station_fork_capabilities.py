"""Read-only, revision-evidenced station fork capability descriptors.

Static source evidence is not installation, compatible compilation, native startup,
or a runtime capability receipt. No access to local files, process APIs or network
is performed here. Every runtime availability remains unverified until a separate
actual runtime probe and operation-specific native readback establish it.
"""
import copy
import json

SCHEMA_VERSION = 1
CAPABILITY_FEATURES = json.loads(r'''{
  "runtime.acquire": "Acquire publisher package/source",
  "runtime.build": "Compile selected source",
  "runtime.start": "Start/stop/restart managed process",
  "runtime.logs": "Read process log",
  "runtime.backup": "Private offline game-data backup",
  "status.players": "Native public player count",
  "status.metrics": "Observed local process metrics",
  "maps.preview": "Static map preview",
  "maps.select": "Select next game map",
  "maps.live": "Native live map geometry",
  "players.live": "Native live player positions",
  "access.list": "Native access record enumeration",
  "access.whitelist": "Whitelist account membership",
  "access.blacklist": "Manual blacklist account membership",
  "access.ban": "Server ban/pardon",
  "round.status": "Native round status",
  "round.start": "Start game round",
  "round.end": "End game round",
  "round.restart": "Restart game round",
  "round.lobby_pause": "Pause/resume lobby countdown",
  "players.kick": "Disconnect player",
  "players.mute": "Mute/unmute player",
  "players.respawn": "Respawn player",
  "admin.roles": "Admin permission/rank management",
  "admin.announce": "Announcement to players",
  "settings.auth": "Native authentication configuration",
  "settings.persistence": "Persistent campaign/save configuration",
  "settings.rotation": "Native map rotation"
}''')
FORK_DESCRIPTORS = json.loads(r'''{
  "ss14": {
    "id": "ss14",
    "name": "Space Station 14 (Wizard's Den)",
    "engine": "ss14",
    "repository": "space-wizards/space-station-14",
    "source_revision": "c6746934cb22a2807f30e7b89618815fadca4327",
    "toolchain": {
      "kind": ".NET SDK",
      "source_version": "10.0.100; latestFeature",
      "minimum_version": null,
      "requirement": "Match selected source revision and toolchain policy; this is a source build pin, not an installed-version claim.",
      "evidence": {
        "url": "https://github.com/space-wizards/space-station-14/blob/c6746934cb22a2807f30e7b89618815fadca4327/global.json",
        "revision": "c6746934cb22a2807f30e7b89618815fadca4327",
        "blob_sha": "512142d2bea1add9d1cf54884a7fde22666bad51"
      }
    },
    "source_evidence": [
      {
        "url": "https://docs.spacestation14.com/en/getting-started/hosting/",
        "revision": null,
        "blob_sha": null
      },
      {
        "url": "https://wizards.cdn.spacestation14.com/fork/wizards/manifest",
        "revision": null,
        "blob_sha": null
      },
      {
        "url": "https://github.com/space-wizards/space-station-14/blob/c6746934cb22a2807f30e7b89618815fadca4327/global.json",
        "revision": "c6746934cb22a2807f30e7b89618815fadca4327",
        "blob_sha": null
      }
    ],
    "capabilities": {
      "runtime.acquire": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_acquisition",
        "protocols": [],
        "requirements": [
          "Exact published artifact/source choice; checksum where available; installed entry validated"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_catalog.py",
            "revision": null,
            "blob_sha": "5dbda04bc43782eee2924837187c98122a6f0af0"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Acquisition is not native startup or source completeness."
      },
      "runtime.build": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_ss14",
        "protocols": [],
        "requirements": [
          "Selected source checkout; matching compiler/SDK; build prerequisites; stopped instance"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "Generic build route exists; fork-specific tooling/compilation unverified."
      },
      "runtime.start": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_ss14",
        "protocols": [],
        "requirements": [
          "Compatible compiled game; matching installed runtime; saved profile; local process and socket identity"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "Manager launches/stops local managed process, not game round lifecycle."
      },
      "runtime.logs": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Owned selected process/profile; local log path"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Local process logs only, not arbitrary native admin log database."
      },
      "runtime.backup": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_backups",
        "protocols": [],
        "requirements": [
          "Stopped consistent instance; verified owner-controlled data directory; sufficient capacity; no external DB backup assumption"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_backups.py",
            "revision": null,
            "blob_sha": "d477a5079984e6e2451a879a88017407f9cc55c5"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Private file backup/restore does not establish coverage of separately hosted SQL or external storage."
      },
      "status.players": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Actual Robust status endpoint on configured HTTP status port; observed process"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Public count may be available independently of positions; no guessed player count."
      },
      "status.metrics": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_metrics",
        "protocols": [],
        "requirements": [
          "Observed owner local process PID and start identity"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_metrics.py",
            "revision": null,
            "blob_sha": "71297be2d3daa4736f8ed122237b823fa8362caf"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Only observed process measurements; no inferred native tick/player count."
      },
      "maps.preview": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Readable local supported SS14 YAML or DMM map; exact decoder format checks"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_maps.py",
            "revision": null,
            "blob_sha": "695711acefb0127ebaef6a15a0d47720086d3cd5"
          }
        ],
        "notes": "Static schematic only, independent of native runtime map."
      },
      "maps.select": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Stopped profile; valid native gameMap prototype ID; matching native config"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_maps.py",
            "revision": null,
            "blob_sha": "695711acefb0127ebaef6a15a0d47720086d3cd5"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Native gameMap selection at launch; no live map mutation."
      },
      "maps.live": {
        "state": "native-adapter-required",
        "availability": "unverified-runtime",
        "adapter": "ss14-native-live",
        "protocols": [
          "station-console-live.v1"
        ],
        "requirements": [
          "Explicit source integration against exact installed fork APIs; rebuilt compatible native server; Linux same-owner PID/freshness proof"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/ss14/StationConsoleLiveTelemetrySystem.cs",
            "revision": null,
            "blob_sha": "5d6aafb8eea17144a3c830e4d4478b3719204600"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/ss14/StationConsoleLiveTelemetrySystem.Grids.cs",
            "revision": null,
            "blob_sha": "cbc036688950b695b60277d15e762a911d40e91e"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_live.py",
            "revision": null,
            "blob_sha": "b693fa37ed87315ff7d31b03fa2571dcb4730761"
          }
        ],
        "notes": "Upstream package is not presumed to include private feed."
      },
      "players.live": {
        "state": "native-adapter-required",
        "availability": "unverified-runtime",
        "adapter": "ss14-native-live",
        "protocols": [
          "station-console-live.v1"
        ],
        "requirements": [
          "Explicit native build integration; actual process identity; fresh private file; player movement verification"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/ss14/StationConsoleLiveTelemetrySystem.cs",
            "revision": null,
            "blob_sha": "5d6aafb8eea17144a3c830e4d4478b3719204600"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/ss14/StationConsoleLiveTelemetrySystem.Grids.cs",
            "revision": null,
            "blob_sha": "cbc036688950b695b60277d15e762a911d40e91e"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_live.py",
            "revision": null,
            "blob_sha": "b693fa37ed87315ff7d31b03fa2571dcb4730761"
          }
        ],
        "notes": "No fabricated positions from player count."
      },
      "access.list": {
        "state": "native-adapter-required",
        "availability": "unverified-runtime",
        "adapter": "ss14-native-access",
        "protocols": [
          "station-console-access-ready.v1",
          "station-console-access-request.v1",
          "station-console-access-response.v1"
        ],
        "requirements": [
          "Matching native DB/manager extensions and explicit opt-in; native readiness"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/ss14/StationConsoleAccessControlSystem.cs",
            "revision": null,
            "blob_sha": "c203f8104fb206888ab4a582a0b202d14d6f2df2"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_access.py",
            "revision": null,
            "blob_sha": "678d4468ae942baf4c44470549cb5d6e42da130a"
          }
        ],
        "notes": "Vanilla/fork DB and cache APIs differ; global lists require typed projections."
      },
      "access.whitelist": {
        "state": "native-adapter-required",
        "availability": "unverified-runtime",
        "adapter": "ss14-native-access",
        "protocols": [],
        "requirements": [
          "Matching native cache/DB APIs; private admin bridge compilation and readiness"
        ],
        "evidence": [
          {
            "url": "https://github.com/space-wizards/space-station-14/blob/c6746934cb22a2807f30e7b89618815fadca4327/Content.Server/Whitelist/WhitelistCommands.cs",
            "revision": "c6746934cb22a2807f30e7b89618815fadca4327",
            "blob_sha": null
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_access.py",
            "revision": null,
            "blob_sha": "678d4468ae942baf4c44470549cb5d6e42da130a"
          }
        ],
        "notes": "Native commands are not an external typed bridge."
      },
      "access.blacklist": {
        "state": "native-adapter-required",
        "availability": "unverified-runtime",
        "adapter": "ss14-native-access",
        "protocols": [],
        "requirements": [
          "Matching native manual-blacklist model; explicit private opt-in; readback"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/ss14/StationConsoleAccessControlSystem.cs",
            "revision": null,
            "blob_sha": "c203f8104fb206888ab4a582a0b202d14d6f2df2"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_access.py",
            "revision": null,
            "blob_sha": "678d4468ae942baf4c44470549cb5d6e42da130a"
          }
        ],
        "notes": "Manual blacklist is policy-condition membership, not a server ban."
      },
      "access.ban": {
        "state": "native-adapter-required",
        "availability": "unverified-runtime",
        "adapter": "ss14-native-access",
        "protocols": [],
        "requirements": [
          "Matching current BanManager/DB shape; private bridge compiled and opted-in"
        ],
        "evidence": [
          {
            "url": "https://github.com/space-wizards/space-station-14/blob/c6746934cb22a2807f30e7b89618815fadca4327/Content.Server/Administration/Commands/BanCommand.cs",
            "revision": "c6746934cb22a2807f30e7b89618815fadca4327",
            "blob_sha": null
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_access.py",
            "revision": null,
            "blob_sha": "678d4468ae942baf4c44470549cb5d6e42da130a"
          }
        ],
        "notes": "Vanilla native ban command is not a manager access endpoint."
      },
      "round.status": {
        "state": "native-adapter-required",
        "availability": "unverified-runtime",
        "adapter": "ss14-native-operator",
        "protocols": [
          "station-console-operator.v1"
        ],
        "requirements": [
          "Matching native GameTicker APIs; explicit private operator opt-in; observed fresh status"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/ss14/StationConsoleOperatorSystem.cs",
            "revision": null,
            "blob_sha": "fc73b7db224f2a639d43e6bf86ae48af575cc942"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_operator.py",
            "revision": null,
            "blob_sha": "6e45ec4c55f00fbe6f99454c9a01443d8f1fbc59"
          }
        ],
        "notes": "No runtime claim without native capability receipt."
      },
      "round.start": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Native valid pre-round lobby; exact GameTicker API"
        ],
        "evidence": [
          {
            "url": "https://github.com/space-wizards/space-station-14/blob/c6746934cb22a2807f30e7b89618815fadca4327/Content.Server/GameTicking/Commands/StartRoundCommand.cs",
            "revision": "c6746934cb22a2807f30e7b89618815fadca4327",
            "blob_sha": null
          }
        ],
        "notes": "Native command exists; manager does not dispatch it."
      },
      "round.end": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "round.restart": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "round.lobby_pause": {
        "state": "native-adapter-required",
        "availability": "unverified-runtime",
        "adapter": "ss14-native-operator",
        "protocols": [
          "station-console-operator.v1"
        ],
        "requirements": [
          "Native capability advertised; active pre-round lobby; founder admission not held; private same-process receipt"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/ss14/StationConsoleOperatorSystem.cs",
            "revision": null,
            "blob_sha": "fc73b7db224f2a639d43e6bf86ae48af575cc942"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_operator.py",
            "revision": null,
            "blob_sha": "6e45ec4c55f00fbe6f99454c9a01443d8f1fbc59"
          }
        ],
        "notes": "No forced restart or broader round state mutation."
      },
      "players.kick": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "players.mute": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "players.respawn": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "admin.roles": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "admin.announce": {
        "state": "native-adapter-required",
        "availability": "unverified-runtime",
        "adapter": "ss14-native-operator",
        "protocols": [
          "station-console-operator.v1"
        ],
        "requirements": [
          "Native announcement capability; same-process private receipt; single-line bounded message"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/ss14/StationConsoleOperatorSystem.cs",
            "revision": null,
            "blob_sha": "fc73b7db224f2a639d43e6bf86ae48af575cc942"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_operator.py",
            "revision": null,
            "blob_sha": "6e45ec4c55f00fbe6f99454c9a01443d8f1fbc59"
          }
        ],
        "notes": "Dispatch is not proof every individual player received message."
      },
      "settings.auth": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Matching native auth CVar, stopped saved profile, actual client acceptance test"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Config generation is not authentication verification."
      },
      "settings.persistence": {
        "state": "fork-specific",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Exact native persistence/save semantics and compatible config"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "Persistence/autosave keys are fork-dependent; no universal save promise."
      },
      "settings.rotation": {
        "state": "fork-specific",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Exact native rotation CVar and available map prototypes"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "Never treat static map preview as live rotation authority."
      }
    }
  },
  "ss14-persistence": {
    "id": "ss14-persistence",
    "name": "SS14 Persistence",
    "engine": "ss14",
    "repository": "michaelchessall/SS14-Persistence",
    "source_revision": "3dae72ba0a83256ee10097a3070ea09d5e63e9b9",
    "toolchain": {
      "kind": ".NET SDK",
      "source_version": "10.0.100; latestFeature",
      "minimum_version": null,
      "requirement": "Match selected source revision and toolchain policy; this is a source build pin, not an installed-version claim.",
      "evidence": {
        "url": "https://github.com/michaelchessall/SS14-Persistence/blob/3dae72ba0a83256ee10097a3070ea09d5e63e9b9/global.json",
        "revision": "3dae72ba0a83256ee10097a3070ea09d5e63e9b9",
        "blob_sha": "512142d2bea1add9d1cf54884a7fde22666bad51"
      }
    },
    "source_evidence": [
      {
        "url": "https://github.com/michaelchessall/SS14-Persistence/tree/3dae72ba0a83256ee10097a3070ea09d5e63e9b9",
        "revision": "3dae72ba0a83256ee10097a3070ea09d5e63e9b9",
        "blob_sha": null
      }
    ],
    "capabilities": {
      "runtime.acquire": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_acquisition",
        "protocols": [],
        "requirements": [
          "Exact published artifact/source choice; checksum where available; installed entry validated"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_catalog.py",
            "revision": null,
            "blob_sha": "5dbda04bc43782eee2924837187c98122a6f0af0"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Acquisition is not native startup or source completeness."
      },
      "runtime.build": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_ss14",
        "protocols": [],
        "requirements": [
          "Selected source checkout; matching compiler/SDK; build prerequisites; stopped instance"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "Generic build route exists; fork-specific tooling/compilation unverified."
      },
      "runtime.start": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_ss14",
        "protocols": [],
        "requirements": [
          "Compatible compiled game; matching installed runtime; saved profile; local process and socket identity"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "Manager launches/stops local managed process, not game round lifecycle."
      },
      "runtime.logs": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Owned selected process/profile; local log path"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Local process logs only, not arbitrary native admin log database."
      },
      "runtime.backup": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_backups",
        "protocols": [],
        "requirements": [
          "Stopped consistent instance; verified owner-controlled data directory; sufficient capacity; no external DB backup assumption"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_backups.py",
            "revision": null,
            "blob_sha": "d477a5079984e6e2451a879a88017407f9cc55c5"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Private file backup/restore does not establish coverage of separately hosted SQL or external storage."
      },
      "status.players": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Actual Robust status endpoint on configured HTTP status port; observed process"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Public count may be available independently of positions; no guessed player count."
      },
      "status.metrics": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_metrics",
        "protocols": [],
        "requirements": [
          "Observed owner local process PID and start identity"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_metrics.py",
            "revision": null,
            "blob_sha": "71297be2d3daa4736f8ed122237b823fa8362caf"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Only observed process measurements; no inferred native tick/player count."
      },
      "maps.preview": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Readable local supported SS14 YAML or DMM map; exact decoder format checks"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_maps.py",
            "revision": null,
            "blob_sha": "695711acefb0127ebaef6a15a0d47720086d3cd5"
          }
        ],
        "notes": "Static schematic only, independent of native runtime map."
      },
      "maps.select": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Stopped profile; valid native gameMap prototype ID; matching native config"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_maps.py",
            "revision": null,
            "blob_sha": "695711acefb0127ebaef6a15a0d47720086d3cd5"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Native gameMap selection at launch; no live map mutation."
      },
      "maps.live": {
        "state": "native-adapter-required",
        "availability": "unverified-runtime",
        "adapter": "ss14-native-live",
        "protocols": [
          "station-console-live.v1"
        ],
        "requirements": [
          "Explicit source integration against exact installed fork APIs; rebuilt compatible native server; Linux same-owner PID/freshness proof"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/ss14/StationConsoleLiveTelemetrySystem.cs",
            "revision": null,
            "blob_sha": "5d6aafb8eea17144a3c830e4d4478b3719204600"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/ss14/StationConsoleLiveTelemetrySystem.Grids.cs",
            "revision": null,
            "blob_sha": "cbc036688950b695b60277d15e762a911d40e91e"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_live.py",
            "revision": null,
            "blob_sha": "b693fa37ed87315ff7d31b03fa2571dcb4730761"
          }
        ],
        "notes": "Upstream package is not presumed to include private feed."
      },
      "players.live": {
        "state": "native-adapter-required",
        "availability": "unverified-runtime",
        "adapter": "ss14-native-live",
        "protocols": [
          "station-console-live.v1"
        ],
        "requirements": [
          "Explicit native build integration; actual process identity; fresh private file; player movement verification"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/ss14/StationConsoleLiveTelemetrySystem.cs",
            "revision": null,
            "blob_sha": "5d6aafb8eea17144a3c830e4d4478b3719204600"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/ss14/StationConsoleLiveTelemetrySystem.Grids.cs",
            "revision": null,
            "blob_sha": "cbc036688950b695b60277d15e762a911d40e91e"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_live.py",
            "revision": null,
            "blob_sha": "b693fa37ed87315ff7d31b03fa2571dcb4730761"
          }
        ],
        "notes": "No fabricated positions from player count."
      },
      "access.list": {
        "state": "native-adapter-required",
        "availability": "unverified-runtime",
        "adapter": "ss14-native-access",
        "protocols": [
          "station-console-access-ready.v1",
          "station-console-access-request.v1",
          "station-console-access-response.v1"
        ],
        "requirements": [
          "Matching native DB/manager extensions and explicit opt-in; native readiness"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/ss14/StationConsoleAccessControlSystem.cs",
            "revision": null,
            "blob_sha": "c203f8104fb206888ab4a582a0b202d14d6f2df2"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_access.py",
            "revision": null,
            "blob_sha": "678d4468ae942baf4c44470549cb5d6e42da130a"
          }
        ],
        "notes": "Vanilla/fork DB and cache APIs differ; global lists require typed projections."
      },
      "access.whitelist": {
        "state": "native-adapter-required",
        "availability": "unverified-runtime",
        "adapter": "ss14-native-access",
        "protocols": [],
        "requirements": [
          "Matching native cache/DB APIs; private admin bridge compilation and readiness"
        ],
        "evidence": [
          {
            "url": "https://github.com/michaelchessall/SS14-Persistence/blob/3dae72ba0a83256ee10097a3070ea09d5e63e9b9/Content.Server/Whitelist/WhitelistCommands.cs",
            "revision": "3dae72ba0a83256ee10097a3070ea09d5e63e9b9",
            "blob_sha": null
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_access.py",
            "revision": null,
            "blob_sha": "678d4468ae942baf4c44470549cb5d6e42da130a"
          }
        ],
        "notes": "Native commands are not an external typed bridge."
      },
      "access.blacklist": {
        "state": "native-adapter-required",
        "availability": "unverified-runtime",
        "adapter": "ss14-native-access",
        "protocols": [],
        "requirements": [
          "Matching native manual-blacklist model; explicit private opt-in; readback"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/ss14/StationConsoleAccessControlSystem.cs",
            "revision": null,
            "blob_sha": "c203f8104fb206888ab4a582a0b202d14d6f2df2"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_access.py",
            "revision": null,
            "blob_sha": "678d4468ae942baf4c44470549cb5d6e42da130a"
          }
        ],
        "notes": "Manual blacklist is policy-condition membership, not a server ban."
      },
      "access.ban": {
        "state": "native-adapter-required",
        "availability": "unverified-runtime",
        "adapter": "ss14-native-access",
        "protocols": [],
        "requirements": [
          "Matching native BanManager/DB APIs; explicit private opt-in; mutation receipt"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/ss14/StationConsoleAccessControlSystem.cs",
            "revision": null,
            "blob_sha": "c203f8104fb206888ab4a582a0b202d14d6f2df2"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_access.py",
            "revision": null,
            "blob_sha": "678d4468ae942baf4c44470549cb5d6e42da130a"
          }
        ],
        "notes": "No raw console command fallback or IP/HWID targeting."
      },
      "round.status": {
        "state": "native-adapter-required",
        "availability": "unverified-runtime",
        "adapter": "ss14-native-operator",
        "protocols": [
          "station-console-operator.v1"
        ],
        "requirements": [
          "Matching native GameTicker APIs; explicit private operator opt-in; observed fresh status"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/ss14/StationConsoleOperatorSystem.cs",
            "revision": null,
            "blob_sha": "fc73b7db224f2a639d43e6bf86ae48af575cc942"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_operator.py",
            "revision": null,
            "blob_sha": "6e45ec4c55f00fbe6f99454c9a01443d8f1fbc59"
          }
        ],
        "notes": "No runtime claim without native capability receipt."
      },
      "round.start": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Native valid pre-round lobby; exact GameTicker API"
        ],
        "evidence": [
          {
            "url": "https://github.com/michaelchessall/SS14-Persistence/blob/3dae72ba0a83256ee10097a3070ea09d5e63e9b9/Content.Server/GameTicking/Commands/StartRoundCommand.cs",
            "revision": "3dae72ba0a83256ee10097a3070ea09d5e63e9b9",
            "blob_sha": null
          }
        ],
        "notes": "Native command exists; manager does not dispatch it."
      },
      "round.end": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Native active round; tested persistence lifecycle"
        ],
        "evidence": [
          {
            "url": "https://github.com/michaelchessall/SS14-Persistence/blob/3dae72ba0a83256ee10097a3070ea09d5e63e9b9/Content.Server/GameTicking/Commands/EndRoundCommand.cs",
            "revision": "3dae72ba0a83256ee10097a3070ea09d5e63e9b9",
            "blob_sha": null
          }
        ],
        "notes": "Native round end is not approved manager operation."
      },
      "round.restart": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Native lifecycle semantics and persistence-safe proof"
        ],
        "evidence": [
          {
            "url": "https://github.com/michaelchessall/SS14-Persistence/blob/3dae72ba0a83256ee10097a3070ea09d5e63e9b9/Content.Server/GameTicking/Commands/RestartRoundCommand.cs",
            "revision": "3dae72ba0a83256ee10097a3070ea09d5e63e9b9",
            "blob_sha": null
          }
        ],
        "notes": "Do not substitute process restart or force native restart."
      },
      "round.lobby_pause": {
        "state": "native-adapter-required",
        "availability": "unverified-runtime",
        "adapter": "ss14-native-operator",
        "protocols": [
          "station-console-operator.v1"
        ],
        "requirements": [
          "Native capability advertised; active pre-round lobby; founder admission not held; private same-process receipt"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/ss14/StationConsoleOperatorSystem.cs",
            "revision": null,
            "blob_sha": "fc73b7db224f2a639d43e6bf86ae48af575cc942"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_operator.py",
            "revision": null,
            "blob_sha": "6e45ec4c55f00fbe6f99454c9a01443d8f1fbc59"
          }
        ],
        "notes": "No forced restart or broader round state mutation."
      },
      "players.kick": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Native player identity and operator authority"
        ],
        "evidence": [
          {
            "url": "https://github.com/space-wizards/RobustToolbox/blob/e8d102ecf967dfa423473c0d8542eb1d86d2a797/Robust.Server/Console/Commands/PlayerCommands.cs",
            "revision": "e8d102ecf967dfa423473c0d8542eb1d86d2a797",
            "blob_sha": null
          }
        ],
        "notes": "No typed kick route in manager."
      },
      "players.mute": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Native map LOOC mute manager; per-account identity; actual readback"
        ],
        "evidence": [
          {
            "url": "https://github.com/michaelchessall/SS14-Persistence/blob/3dae72ba0a83256ee10097a3070ea09d5e63e9b9/Content.Server/_Persistence14/Admin/LoocMuteSystem.cs",
            "revision": "3dae72ba0a83256ee10097a3070ea09d5e63e9b9",
            "blob_sha": null
          }
        ],
        "notes": "LOOC only, not all chat. No typed manager mute route."
      },
      "players.respawn": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Native arrivals/persistence state proof"
        ],
        "evidence": [
          {
            "url": "https://github.com/michaelchessall/SS14-Persistence/blob/3dae72ba0a83256ee10097a3070ea09d5e63e9b9/Content.Server/GameTicking/Commands/RespawnCommand.cs",
            "revision": "3dae72ba0a83256ee10097a3070ea09d5e63e9b9",
            "blob_sha": null
          }
        ],
        "notes": "Native respawn can wipe offline mind; no external dispatch."
      },
      "admin.roles": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Game-client permission authority"
        ],
        "evidence": [
          {
            "url": "https://github.com/michaelchessall/SS14-Persistence/blob/3dae72ba0a83256ee10097a3070ea09d5e63e9b9/Content.Server/Administration/Commands/OpenPermissionsCommand.cs",
            "revision": "3dae72ba0a83256ee10097a3070ea09d5e63e9b9",
            "blob_sha": null
          }
        ],
        "notes": "No manager rank mutation."
      },
      "admin.announce": {
        "state": "native-adapter-required",
        "availability": "unverified-runtime",
        "adapter": "ss14-native-operator",
        "protocols": [
          "station-console-operator.v1"
        ],
        "requirements": [
          "Native announcement capability; same-process private receipt; single-line bounded message"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/ss14/StationConsoleOperatorSystem.cs",
            "revision": null,
            "blob_sha": "fc73b7db224f2a639d43e6bf86ae48af575cc942"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_operator.py",
            "revision": null,
            "blob_sha": "6e45ec4c55f00fbe6f99454c9a01443d8f1fbc59"
          }
        ],
        "notes": "Dispatch is not proof every individual player received message."
      },
      "settings.auth": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Matching native auth CVar, stopped saved profile, actual client acceptance test"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Config generation is not authentication verification."
      },
      "settings.persistence": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Exact compatible persistence-specific CVar/profile settings; saved-state semantics verified"
        ],
        "evidence": [
          {
            "url": "https://github.com/michaelchessall/SS14-Persistence/tree/3dae72ba0a83256ee10097a3070ea09d5e63e9b9",
            "revision": "3dae72ba0a83256ee10097a3070ea09d5e63e9b9",
            "blob_sha": null
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "Persistence project source is not Aster Reach overlays or live qualification."
      },
      "settings.rotation": {
        "state": "fork-specific",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Exact native rotation CVar and available map prototypes"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "Never treat static map preview as live rotation authority."
      }
    }
  },
  "aster-reach": {
    "id": "aster-reach",
    "name": "Black Light: Aster Reach",
    "engine": "ss14",
    "repository": "mrcalzon02/Dens-Mortis",
    "source_revision": null,
    "toolchain": {
      "kind": ".NET SDK",
      "source_version": "10.0.100; latestFeature",
      "minimum_version": null,
      "requirement": "Match selected source revision and toolchain policy; this is a source build pin, not an installed-version claim.",
      "evidence": {
        "url": "https://github.com/michaelchessall/SS14-Persistence/blob/3dae72ba0a83256ee10097a3070ea09d5e63e9b9/global.json",
        "revision": "3dae72ba0a83256ee10097a3070ea09d5e63e9b9",
        "blob_sha": "512142d2bea1add9d1cf54884a7fde22666bad51"
      }
    },
    "source_evidence": [
      {
        "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
        "revision": null,
        "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
      },
      {
        "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/ss14/StationConsoleLiveTelemetrySystem.cs",
        "revision": null,
        "blob_sha": "5d6aafb8eea17144a3c830e4d4478b3719204600"
      },
      {
        "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/ss14/StationConsoleLiveTelemetrySystem.Grids.cs",
        "revision": null,
        "blob_sha": "cbc036688950b695b60277d15e762a911d40e91e"
      },
      {
        "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/ss14/StationConsoleAccessControlSystem.cs",
        "revision": null,
        "blob_sha": "c203f8104fb206888ab4a582a0b202d14d6f2df2"
      },
      {
        "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/ss14/StationConsoleOperatorSystem.cs",
        "revision": null,
        "blob_sha": "fc73b7db224f2a639d43e6bf86ae48af575cc942"
      },
      {
        "url": "https://github.com/mrcalzon02/Dens-Mortis/tree/renovatio/projects/aster-reach",
        "revision": null,
        "blob_sha": null
      }
    ],
    "capabilities": {
      "runtime.acquire": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_acquisition",
        "protocols": [],
        "requirements": [
          "Exact published artifact/source choice; checksum where available; installed entry validated"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_catalog.py",
            "revision": null,
            "blob_sha": "5dbda04bc43782eee2924837187c98122a6f0af0"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Acquisition is not native startup or source completeness."
      },
      "runtime.build": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_ss14",
        "protocols": [],
        "requirements": [
          "Selected source checkout; matching compiler/SDK; build prerequisites; stopped instance"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "Generic build route exists; fork-specific tooling/compilation unverified."
      },
      "runtime.start": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_ss14",
        "protocols": [],
        "requirements": [
          "Compatible compiled game; matching installed runtime; saved profile; local process and socket identity"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "Manager launches/stops local managed process, not game round lifecycle."
      },
      "runtime.logs": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Owned selected process/profile; local log path"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Local process logs only, not arbitrary native admin log database."
      },
      "runtime.backup": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_backups",
        "protocols": [],
        "requirements": [
          "Stopped consistent instance; verified owner-controlled data directory; sufficient capacity; no external DB backup assumption"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_backups.py",
            "revision": null,
            "blob_sha": "d477a5079984e6e2451a879a88017407f9cc55c5"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Private file backup/restore does not establish coverage of separately hosted SQL or external storage."
      },
      "status.players": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Actual Robust status endpoint on configured HTTP status port; observed process"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Public count may be available independently of positions; no guessed player count."
      },
      "status.metrics": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_metrics",
        "protocols": [],
        "requirements": [
          "Observed owner local process PID and start identity"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_metrics.py",
            "revision": null,
            "blob_sha": "71297be2d3daa4736f8ed122237b823fa8362caf"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Only observed process measurements; no inferred native tick/player count."
      },
      "maps.preview": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Readable local supported SS14 YAML or DMM map; exact decoder format checks"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_maps.py",
            "revision": null,
            "blob_sha": "695711acefb0127ebaef6a15a0d47720086d3cd5"
          }
        ],
        "notes": "Static schematic only, independent of native runtime map."
      },
      "maps.select": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Stopped profile; valid native gameMap prototype ID; matching native config"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_maps.py",
            "revision": null,
            "blob_sha": "695711acefb0127ebaef6a15a0d47720086d3cd5"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Native gameMap selection at launch; no live map mutation."
      },
      "maps.live": {
        "state": "native-adapter-source",
        "availability": "unverified-runtime",
        "adapter": "ss14-native-live",
        "protocols": [
          "station-console-live.v1"
        ],
        "requirements": [
          "Matching compiled Aster Reach server; actual owner-local Linux data root; ASTER_REACH_STATION_CONSOLE_LIVE=1; fresh PID-bound native snapshot and observed player movement"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/ss14/StationConsoleLiveTelemetrySystem.cs",
            "revision": null,
            "blob_sha": "5d6aafb8eea17144a3c830e4d4478b3719204600"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/ss14/StationConsoleLiveTelemetrySystem.Grids.cs",
            "revision": null,
            "blob_sha": "cbc036688950b695b60277d15e762a911d40e91e"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_live.py",
            "revision": null,
            "blob_sha": "b693fa37ed87315ff7d31b03fa2571dcb4730761"
          }
        ],
        "notes": "Native publisher source exists against pinned Robust APIs; no native qualification claimed."
      },
      "players.live": {
        "state": "native-adapter-source",
        "availability": "unverified-runtime",
        "adapter": "ss14-native-live",
        "protocols": [
          "station-console-live.v1"
        ],
        "requirements": [
          "Matching compiled Aster Reach server; actual owner-local Linux data root; ASTER_REACH_STATION_CONSOLE_LIVE=1; fresh PID-bound native snapshot and observed player movement"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/ss14/StationConsoleLiveTelemetrySystem.cs",
            "revision": null,
            "blob_sha": "5d6aafb8eea17144a3c830e4d4478b3719204600"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/ss14/StationConsoleLiveTelemetrySystem.Grids.cs",
            "revision": null,
            "blob_sha": "cbc036688950b695b60277d15e762a911d40e91e"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_live.py",
            "revision": null,
            "blob_sha": "b693fa37ed87315ff7d31b03fa2571dcb4730761"
          }
        ],
        "notes": "Native publisher source exists against pinned Robust APIs; no native qualification claimed."
      },
      "access.list": {
        "state": "native-adapter-source",
        "availability": "unverified-runtime",
        "adapter": "ss14-native-access",
        "protocols": [
          "station-console-access-ready.v1",
          "station-console-access-request.v1",
          "station-console-access-response.v1"
        ],
        "requirements": [
          "Compile selected native DB and manager extension set; admin_control explicit profile option; ASTER_REACH_STATION_CONSOLE_ADMIN=1 and exact private admin directory; current readiness/process instance nonce and mutation readback"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/ss14/StationConsoleAccessControlSystem.cs",
            "revision": null,
            "blob_sha": "c203f8104fb206888ab4a582a0b202d14d6f2df2"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_access.py",
            "revision": null,
            "blob_sha": "678d4468ae942baf4c44470549cb5d6e42da130a"
          }
        ],
        "notes": "Source-only typed account access; deny/join policy remains native, no IP/HWID selectors."
      },
      "access.whitelist": {
        "state": "native-adapter-source",
        "availability": "unverified-runtime",
        "adapter": "ss14-native-access",
        "protocols": [
          "station-console-access-ready.v1",
          "station-console-access-request.v1",
          "station-console-access-response.v1"
        ],
        "requirements": [
          "Compile selected native DB and manager extension set; admin_control explicit profile option; ASTER_REACH_STATION_CONSOLE_ADMIN=1 and exact private admin directory; current readiness/process instance nonce and mutation readback"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/ss14/StationConsoleAccessControlSystem.cs",
            "revision": null,
            "blob_sha": "c203f8104fb206888ab4a582a0b202d14d6f2df2"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_access.py",
            "revision": null,
            "blob_sha": "678d4468ae942baf4c44470549cb5d6e42da130a"
          }
        ],
        "notes": "Source-only typed account access; deny/join policy remains native, no IP/HWID selectors."
      },
      "access.blacklist": {
        "state": "native-adapter-source",
        "availability": "unverified-runtime",
        "adapter": "ss14-native-access",
        "protocols": [
          "station-console-access-ready.v1",
          "station-console-access-request.v1",
          "station-console-access-response.v1"
        ],
        "requirements": [
          "Compile selected native DB and manager extension set; admin_control explicit profile option; ASTER_REACH_STATION_CONSOLE_ADMIN=1 and exact private admin directory; current readiness/process instance nonce and mutation readback"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/ss14/StationConsoleAccessControlSystem.cs",
            "revision": null,
            "blob_sha": "c203f8104fb206888ab4a582a0b202d14d6f2df2"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_access.py",
            "revision": null,
            "blob_sha": "678d4468ae942baf4c44470549cb5d6e42da130a"
          }
        ],
        "notes": "Source-only typed account access; deny/join policy remains native, no IP/HWID selectors."
      },
      "access.ban": {
        "state": "native-adapter-source",
        "availability": "unverified-runtime",
        "adapter": "ss14-native-access",
        "protocols": [
          "station-console-access-ready.v1",
          "station-console-access-request.v1",
          "station-console-access-response.v1"
        ],
        "requirements": [
          "Compile selected native DB and manager extension set; admin_control explicit profile option; ASTER_REACH_STATION_CONSOLE_ADMIN=1 and exact private admin directory; current readiness/process instance nonce and mutation readback"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/ss14/StationConsoleAccessControlSystem.cs",
            "revision": null,
            "blob_sha": "c203f8104fb206888ab4a582a0b202d14d6f2df2"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_access.py",
            "revision": null,
            "blob_sha": "678d4468ae942baf4c44470549cb5d6e42da130a"
          }
        ],
        "notes": "Source-only typed account access; deny/join policy remains native, no IP/HWID selectors."
      },
      "round.status": {
        "state": "native-adapter-source",
        "availability": "unverified-runtime",
        "adapter": "ss14-native-operator",
        "protocols": [
          "station-console-operator.v1"
        ],
        "requirements": [
          "Compatible compiled native operator source; explicit operator_control opt-in; fresh same-process status and advertised capability; no held request; pre-round state for pause/resume"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/ss14/StationConsoleOperatorSystem.cs",
            "revision": null,
            "blob_sha": "fc73b7db224f2a639d43e6bf86ae48af575cc942"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_operator.py",
            "revision": null,
            "blob_sha": "6e45ec4c55f00fbe6f99454c9a01443d8f1fbc59"
          }
        ],
        "notes": "Source-only typed operator bridge. No round start/end/restart granted."
      },
      "round.start": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Native valid pre-round lobby; exact GameTicker API"
        ],
        "evidence": [
          {
            "url": "https://github.com/michaelchessall/SS14-Persistence/blob/3dae72ba0a83256ee10097a3070ea09d5e63e9b9/Content.Server/GameTicking/Commands/StartRoundCommand.cs",
            "revision": "3dae72ba0a83256ee10097a3070ea09d5e63e9b9",
            "blob_sha": null
          }
        ],
        "notes": "Native command exists; manager does not dispatch it."
      },
      "round.end": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Native active round; tested persistence lifecycle"
        ],
        "evidence": [
          {
            "url": "https://github.com/michaelchessall/SS14-Persistence/blob/3dae72ba0a83256ee10097a3070ea09d5e63e9b9/Content.Server/GameTicking/Commands/EndRoundCommand.cs",
            "revision": "3dae72ba0a83256ee10097a3070ea09d5e63e9b9",
            "blob_sha": null
          }
        ],
        "notes": "Native round end is not approved manager operation."
      },
      "round.restart": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Native lifecycle semantics and persistence-safe proof"
        ],
        "evidence": [
          {
            "url": "https://github.com/michaelchessall/SS14-Persistence/blob/3dae72ba0a83256ee10097a3070ea09d5e63e9b9/Content.Server/GameTicking/Commands/RestartRoundCommand.cs",
            "revision": "3dae72ba0a83256ee10097a3070ea09d5e63e9b9",
            "blob_sha": null
          }
        ],
        "notes": "Do not substitute process restart or force native restart."
      },
      "round.lobby_pause": {
        "state": "native-adapter-source",
        "availability": "unverified-runtime",
        "adapter": "ss14-native-operator",
        "protocols": [
          "station-console-operator.v1"
        ],
        "requirements": [
          "Compatible compiled native operator source; explicit operator_control opt-in; fresh same-process status and advertised capability; no held request; pre-round state for pause/resume"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/ss14/StationConsoleOperatorSystem.cs",
            "revision": null,
            "blob_sha": "fc73b7db224f2a639d43e6bf86ae48af575cc942"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_operator.py",
            "revision": null,
            "blob_sha": "6e45ec4c55f00fbe6f99454c9a01443d8f1fbc59"
          }
        ],
        "notes": "Source-only typed operator bridge. No round start/end/restart granted."
      },
      "players.kick": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Native player identity and operator authority"
        ],
        "evidence": [
          {
            "url": "https://github.com/space-wizards/RobustToolbox/blob/e8d102ecf967dfa423473c0d8542eb1d86d2a797/Robust.Server/Console/Commands/PlayerCommands.cs",
            "revision": "e8d102ecf967dfa423473c0d8542eb1d86d2a797",
            "blob_sha": null
          }
        ],
        "notes": "No typed kick route in manager."
      },
      "players.mute": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Native map LOOC mute manager; per-account identity; actual readback"
        ],
        "evidence": [
          {
            "url": "https://github.com/michaelchessall/SS14-Persistence/blob/3dae72ba0a83256ee10097a3070ea09d5e63e9b9/Content.Server/_Persistence14/Admin/LoocMuteSystem.cs",
            "revision": "3dae72ba0a83256ee10097a3070ea09d5e63e9b9",
            "blob_sha": null
          }
        ],
        "notes": "LOOC only, not all chat. No typed manager mute route."
      },
      "players.respawn": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Native arrivals/persistence state proof"
        ],
        "evidence": [
          {
            "url": "https://github.com/michaelchessall/SS14-Persistence/blob/3dae72ba0a83256ee10097a3070ea09d5e63e9b9/Content.Server/GameTicking/Commands/RespawnCommand.cs",
            "revision": "3dae72ba0a83256ee10097a3070ea09d5e63e9b9",
            "blob_sha": null
          }
        ],
        "notes": "Native respawn can wipe offline mind; no external dispatch."
      },
      "admin.roles": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Game-client permission authority"
        ],
        "evidence": [
          {
            "url": "https://github.com/michaelchessall/SS14-Persistence/blob/3dae72ba0a83256ee10097a3070ea09d5e63e9b9/Content.Server/Administration/Commands/OpenPermissionsCommand.cs",
            "revision": "3dae72ba0a83256ee10097a3070ea09d5e63e9b9",
            "blob_sha": null
          }
        ],
        "notes": "No manager rank mutation."
      },
      "admin.announce": {
        "state": "native-adapter-source",
        "availability": "unverified-runtime",
        "adapter": "ss14-native-operator",
        "protocols": [
          "station-console-operator.v1"
        ],
        "requirements": [
          "Compatible compiled native operator source; explicit operator_control opt-in; fresh same-process status and advertised capability; no held request; pre-round state for pause/resume"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/ss14/StationConsoleOperatorSystem.cs",
            "revision": null,
            "blob_sha": "fc73b7db224f2a639d43e6bf86ae48af575cc942"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_operator.py",
            "revision": null,
            "blob_sha": "6e45ec4c55f00fbe6f99454c9a01443d8f1fbc59"
          }
        ],
        "notes": "Source-only typed operator bridge. No round start/end/restart granted."
      },
      "settings.auth": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Matching native auth CVar, stopped saved profile, actual client acceptance test"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Config generation is not authentication verification."
      },
      "settings.persistence": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Exact compatible persistence-specific CVar/profile settings; saved-state semantics verified"
        ],
        "evidence": [
          {
            "url": "https://github.com/michaelchessall/SS14-Persistence/tree/3dae72ba0a83256ee10097a3070ea09d5e63e9b9",
            "revision": "3dae72ba0a83256ee10097a3070ea09d5e63e9b9",
            "blob_sha": null
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "Persistence project source is not Aster Reach overlays or live qualification."
      },
      "settings.rotation": {
        "state": "fork-specific",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Exact native rotation CVar and available map prototypes"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "Never treat static map preview as live rotation authority."
      }
    }
  },
  "vgstation14": {
    "id": "vgstation14",
    "name": "/vg/station14",
    "engine": "ss14",
    "repository": "vgstation-coders/vgstation14",
    "source_revision": "212e152970d17740acc36e7149b63152671fffb6",
    "toolchain": {
      "kind": ".NET SDK",
      "source_version": "8.0.100; latestFeature",
      "minimum_version": null,
      "requirement": "Match selected source revision and toolchain policy; this is a source build pin, not an installed-version claim.",
      "evidence": {
        "url": "https://github.com/vgstation-coders/vgstation14/blob/212e152970d17740acc36e7149b63152671fffb6/global.json",
        "revision": "212e152970d17740acc36e7149b63152671fffb6",
        "blob_sha": "391ba3c2a30b9c36244b0700565072079649b2bd"
      }
    },
    "source_evidence": [
      {
        "url": "https://github.com/vgstation-coders/vgstation14/blob/212e152970d17740acc36e7149b63152671fffb6/README.md",
        "revision": "212e152970d17740acc36e7149b63152671fffb6",
        "blob_sha": null
      },
      {
        "url": "https://github.com/vgstation-coders/vgstation14/blob/212e152970d17740acc36e7149b63152671fffb6/global.json",
        "revision": "212e152970d17740acc36e7149b63152671fffb6",
        "blob_sha": null
      }
    ],
    "capabilities": {
      "runtime.acquire": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_acquisition",
        "protocols": [],
        "requirements": [
          "Exact published artifact/source choice; checksum where available; installed entry validated"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_catalog.py",
            "revision": null,
            "blob_sha": "5dbda04bc43782eee2924837187c98122a6f0af0"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Acquisition is not native startup or source completeness."
      },
      "runtime.build": {
        "state": "native-adapter-required",
        "availability": "unverified-runtime",
        "adapter": "ss14-version-aware-build",
        "protocols": [],
        "requirements": [
          ".NET 8 source SDK policy and compatible native output paths; matching fork-specific compiler/launcher test"
        ],
        "evidence": [
          {
            "url": "https://github.com/vgstation-coders/vgstation14/blob/212e152970d17740acc36e7149b63152671fffb6/global.json",
            "revision": "212e152970d17740acc36e7149b63152671fffb6",
            "blob_sha": "391ba3c2a30b9c36244b0700565072079649b2bd"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Current generic manager source layouts may assume .NET10; do not infer compatibility."
      },
      "runtime.start": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_ss14",
        "protocols": [],
        "requirements": [
          "Compatible compiled game; matching installed runtime; saved profile; local process and socket identity"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "Manager launches/stops local managed process, not game round lifecycle."
      },
      "runtime.logs": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Owned selected process/profile; local log path"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Local process logs only, not arbitrary native admin log database."
      },
      "runtime.backup": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_backups",
        "protocols": [],
        "requirements": [
          "Stopped consistent instance; verified owner-controlled data directory; sufficient capacity; no external DB backup assumption"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_backups.py",
            "revision": null,
            "blob_sha": "d477a5079984e6e2451a879a88017407f9cc55c5"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Private file backup/restore does not establish coverage of separately hosted SQL or external storage."
      },
      "status.players": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Actual Robust status endpoint on configured HTTP status port; observed process"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Public count may be available independently of positions; no guessed player count."
      },
      "status.metrics": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_metrics",
        "protocols": [],
        "requirements": [
          "Observed owner local process PID and start identity"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_metrics.py",
            "revision": null,
            "blob_sha": "71297be2d3daa4736f8ed122237b823fa8362caf"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Only observed process measurements; no inferred native tick/player count."
      },
      "maps.preview": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Readable local supported SS14 YAML or DMM map; exact decoder format checks"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_maps.py",
            "revision": null,
            "blob_sha": "695711acefb0127ebaef6a15a0d47720086d3cd5"
          }
        ],
        "notes": "Static schematic only, independent of native runtime map."
      },
      "maps.select": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Stopped profile; valid native gameMap prototype ID; matching native config"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_maps.py",
            "revision": null,
            "blob_sha": "695711acefb0127ebaef6a15a0d47720086d3cd5"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Native gameMap selection at launch; no live map mutation."
      },
      "maps.live": {
        "state": "native-adapter-required",
        "availability": "unverified-runtime",
        "adapter": "ss14-native-live",
        "protocols": [
          "station-console-live.v1"
        ],
        "requirements": [
          "Explicit source integration against exact installed fork APIs; rebuilt compatible native server; Linux same-owner PID/freshness proof"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/ss14/StationConsoleLiveTelemetrySystem.cs",
            "revision": null,
            "blob_sha": "5d6aafb8eea17144a3c830e4d4478b3719204600"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/ss14/StationConsoleLiveTelemetrySystem.Grids.cs",
            "revision": null,
            "blob_sha": "cbc036688950b695b60277d15e762a911d40e91e"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_live.py",
            "revision": null,
            "blob_sha": "b693fa37ed87315ff7d31b03fa2571dcb4730761"
          }
        ],
        "notes": "Upstream package is not presumed to include private feed."
      },
      "players.live": {
        "state": "native-adapter-required",
        "availability": "unverified-runtime",
        "adapter": "ss14-native-live",
        "protocols": [
          "station-console-live.v1"
        ],
        "requirements": [
          "Explicit native build integration; actual process identity; fresh private file; player movement verification"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/ss14/StationConsoleLiveTelemetrySystem.cs",
            "revision": null,
            "blob_sha": "5d6aafb8eea17144a3c830e4d4478b3719204600"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/ss14/StationConsoleLiveTelemetrySystem.Grids.cs",
            "revision": null,
            "blob_sha": "cbc036688950b695b60277d15e762a911d40e91e"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_live.py",
            "revision": null,
            "blob_sha": "b693fa37ed87315ff7d31b03fa2571dcb4730761"
          }
        ],
        "notes": "No fabricated positions from player count."
      },
      "access.list": {
        "state": "native-adapter-required",
        "availability": "unverified-runtime",
        "adapter": "ss14-native-access",
        "protocols": [
          "station-console-access-ready.v1",
          "station-console-access-request.v1",
          "station-console-access-response.v1"
        ],
        "requirements": [
          "Matching native DB/manager extensions and explicit opt-in; native readiness"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/ss14/StationConsoleAccessControlSystem.cs",
            "revision": null,
            "blob_sha": "c203f8104fb206888ab4a582a0b202d14d6f2df2"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_access.py",
            "revision": null,
            "blob_sha": "678d4468ae942baf4c44470549cb5d6e42da130a"
          }
        ],
        "notes": "Vanilla/fork DB and cache APIs differ; global lists require typed projections."
      },
      "access.whitelist": {
        "state": "native-adapter-required",
        "availability": "unverified-runtime",
        "adapter": "ss14-native-access",
        "protocols": [],
        "requirements": [
          "Matching native cache/DB APIs; private admin bridge compilation and readiness"
        ],
        "evidence": [
          {
            "url": "https://github.com/vgstation-coders/vgstation14/blob/212e152970d17740acc36e7149b63152671fffb6/Content.Server/Whitelist/WhitelistCommands.cs",
            "revision": "212e152970d17740acc36e7149b63152671fffb6",
            "blob_sha": null
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_access.py",
            "revision": null,
            "blob_sha": "678d4468ae942baf4c44470549cb5d6e42da130a"
          }
        ],
        "notes": "Native commands are not an external typed bridge."
      },
      "access.blacklist": {
        "state": "native-adapter-required",
        "availability": "unverified-runtime",
        "adapter": "ss14-native-access",
        "protocols": [],
        "requirements": [
          "Matching native manual-blacklist model; explicit private opt-in; readback"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/ss14/StationConsoleAccessControlSystem.cs",
            "revision": null,
            "blob_sha": "c203f8104fb206888ab4a582a0b202d14d6f2df2"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_access.py",
            "revision": null,
            "blob_sha": "678d4468ae942baf4c44470549cb5d6e42da130a"
          }
        ],
        "notes": "Manual blacklist is policy-condition membership, not a server ban."
      },
      "access.ban": {
        "state": "native-adapter-required",
        "availability": "unverified-runtime",
        "adapter": "ss14-native-access",
        "protocols": [],
        "requirements": [
          "Matching native BanManager/DB APIs; explicit private opt-in; mutation receipt"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/ss14/StationConsoleAccessControlSystem.cs",
            "revision": null,
            "blob_sha": "c203f8104fb206888ab4a582a0b202d14d6f2df2"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_access.py",
            "revision": null,
            "blob_sha": "678d4468ae942baf4c44470549cb5d6e42da130a"
          }
        ],
        "notes": "No raw console command fallback or IP/HWID targeting."
      },
      "round.status": {
        "state": "native-adapter-required",
        "availability": "unverified-runtime",
        "adapter": "ss14-native-operator",
        "protocols": [
          "station-console-operator.v1"
        ],
        "requirements": [
          "Matching native GameTicker APIs; explicit private operator opt-in; observed fresh status"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/ss14/StationConsoleOperatorSystem.cs",
            "revision": null,
            "blob_sha": "fc73b7db224f2a639d43e6bf86ae48af575cc942"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_operator.py",
            "revision": null,
            "blob_sha": "6e45ec4c55f00fbe6f99454c9a01443d8f1fbc59"
          }
        ],
        "notes": "No runtime claim without native capability receipt."
      },
      "round.start": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Native valid pre-round lobby; exact GameTicker API"
        ],
        "evidence": [
          {
            "url": "https://github.com/vgstation-coders/vgstation14/blob/212e152970d17740acc36e7149b63152671fffb6/Content.Server/GameTicking/Commands/StartRoundCommand.cs",
            "revision": "212e152970d17740acc36e7149b63152671fffb6",
            "blob_sha": null
          }
        ],
        "notes": "Native command exists; manager does not dispatch it."
      },
      "round.end": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "round.restart": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "round.lobby_pause": {
        "state": "native-adapter-required",
        "availability": "unverified-runtime",
        "adapter": "ss14-native-operator",
        "protocols": [
          "station-console-operator.v1"
        ],
        "requirements": [
          "Native capability advertised; active pre-round lobby; founder admission not held; private same-process receipt"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/ss14/StationConsoleOperatorSystem.cs",
            "revision": null,
            "blob_sha": "fc73b7db224f2a639d43e6bf86ae48af575cc942"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_operator.py",
            "revision": null,
            "blob_sha": "6e45ec4c55f00fbe6f99454c9a01443d8f1fbc59"
          }
        ],
        "notes": "No forced restart or broader round state mutation."
      },
      "players.kick": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "players.mute": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "players.respawn": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "admin.roles": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "admin.announce": {
        "state": "native-adapter-required",
        "availability": "unverified-runtime",
        "adapter": "ss14-native-operator",
        "protocols": [
          "station-console-operator.v1"
        ],
        "requirements": [
          "Native announcement capability; same-process private receipt; single-line bounded message"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/ss14/StationConsoleOperatorSystem.cs",
            "revision": null,
            "blob_sha": "fc73b7db224f2a639d43e6bf86ae48af575cc942"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_operator.py",
            "revision": null,
            "blob_sha": "6e45ec4c55f00fbe6f99454c9a01443d8f1fbc59"
          }
        ],
        "notes": "Dispatch is not proof every individual player received message."
      },
      "settings.auth": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Matching native auth CVar, stopped saved profile, actual client acceptance test"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Config generation is not authentication verification."
      },
      "settings.persistence": {
        "state": "fork-specific",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Exact native persistence/save semantics and compatible config"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "Persistence/autosave keys are fork-dependent; no universal save promise."
      },
      "settings.rotation": {
        "state": "fork-specific",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Exact native rotation CVar and available map prototypes"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "Never treat static map preview as live rotation authority."
      }
    }
  },
  "tgstation": {
    "id": "tgstation",
    "name": "/tg/station",
    "engine": "byond",
    "repository": "tgstation/tgstation",
    "source_revision": "b8bdbb9a81532823e4fa8504bef3fa7efa4463fb",
    "toolchain": {
      "kind": "BYOND build pin",
      "source_version": "516.1694",
      "minimum_version": null,
      "requirement": "Match selected source revision and toolchain policy; this is a source build pin, not an installed-version claim.",
      "evidence": {
        "url": "https://github.com/tgstation/tgstation/blob/b8bdbb9a81532823e4fa8504bef3fa7efa4463fb/dependencies.sh",
        "revision": "b8bdbb9a81532823e4fa8504bef3fa7efa4463fb",
        "blob_sha": "815b913fcacfe95134e8c6eecb18c5dd9032e2a0"
      }
    },
    "source_evidence": [
      {
        "url": "https://github.com/tgstation/tgstation/blob/b8bdbb9a81532823e4fa8504bef3fa7efa4463fb/dependencies.sh",
        "revision": "b8bdbb9a81532823e4fa8504bef3fa7efa4463fb",
        "blob_sha": "815b913fcacfe95134e8c6eecb18c5dd9032e2a0"
      },
      {
        "url": "https://secure.byond.com/download/",
        "revision": null,
        "blob_sha": null
      }
    ],
    "capabilities": {
      "runtime.acquire": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_acquisition",
        "protocols": [],
        "requirements": [
          "Exact published artifact/source choice; checksum where available; installed entry validated"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_catalog.py",
            "revision": null,
            "blob_sha": "5dbda04bc43782eee2924837187c98122a6f0af0"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Acquisition is not native startup or source completeness."
      },
      "runtime.build": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_byond",
        "protocols": [],
        "requirements": [
          "Selected source checkout; matching compiler/SDK; build prerequisites; stopped instance"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_byond.py",
            "revision": null,
            "blob_sha": "66354589b01fa17fc3684524df8bc9bd1e067c06"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "Generic build route exists; fork-specific tooling/compilation unverified."
      },
      "runtime.start": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_byond",
        "protocols": [],
        "requirements": [
          "Compatible compiled game; matching installed runtime; saved profile; local process and socket identity"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_byond.py",
            "revision": null,
            "blob_sha": "66354589b01fa17fc3684524df8bc9bd1e067c06"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "Manager launches/stops local managed process, not game round lifecycle."
      },
      "runtime.logs": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Owned selected process/profile; local log path"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Local process logs only, not arbitrary native admin log database."
      },
      "runtime.backup": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_backups",
        "protocols": [],
        "requirements": [
          "Stopped consistent instance; verified owner-controlled data directory; sufficient capacity; no external DB backup assumption"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_backups.py",
            "revision": null,
            "blob_sha": "d477a5079984e6e2451a879a88017407f9cc55c5"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Private file backup/restore does not establish coverage of separately hosted SQL or external storage."
      },
      "status.players": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Actual observed server identity; supported BYOND Topic response endpoint"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_byond.py",
            "revision": null,
            "blob_sha": "66354589b01fa17fc3684524df8bc9bd1e067c06"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "Optional status; unsupported/malformed values remain unknown."
      },
      "status.metrics": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_metrics",
        "protocols": [],
        "requirements": [
          "Observed owner local process PID and start identity"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_metrics.py",
            "revision": null,
            "blob_sha": "71297be2d3daa4736f8ed122237b823fa8362caf"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Only observed process measurements; no inferred native tick/player count."
      },
      "maps.preview": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Readable local supported SS14 YAML or DMM map; exact decoder format checks"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_maps.py",
            "revision": null,
            "blob_sha": "695711acefb0127ebaef6a15a0d47720086d3cd5"
          }
        ],
        "notes": "Static schematic only, independent of native runtime map."
      },
      "maps.select": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Exact fork native admin authority and state; purpose-built typed adapter and native tests before manager execution"
        ],
        "evidence": [
          {
            "url": "https://github.com/tgstation/tgstation/blob/b8bdbb9a81532823e4fa8504bef3fa7efa4463fb/code/modules/admin/verbs/maprotation.dm",
            "revision": "b8bdbb9a81532823e4fa8504bef3fa7efa4463fb",
            "blob_sha": null
          }
        ],
        "notes": "Native fork game source has related functionality; not a universal BYOND command or executable manager handler."
      },
      "maps.live": {
        "state": "native-adapter-required",
        "availability": "unverified-runtime",
        "adapter": "dm-live",
        "protocols": [
          "station-console-live.v1"
        ],
        "requirements": [
          "Explicit DM source inclusion and native publisher call; BYOND 515 or newer for exact PID; actual profile data path; owner/PID/fresh snapshot proof"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/dm/station_console_live.dm",
            "revision": null,
            "blob_sha": "d38fe1fb6fd50db174b9616614c89d9f745325ff"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_live.py",
            "revision": null,
            "blob_sha": "b693fa37ed87315ff7d31b03fa2571dcb4730761"
          }
        ],
        "notes": "Cannot inject into precompiled DMB or directly claim live support."
      },
      "players.live": {
        "state": "native-adapter-required",
        "availability": "unverified-runtime",
        "adapter": "dm-live",
        "protocols": [
          "station-console-live.v1"
        ],
        "requirements": [
          "Explicit DM source integration; native exact PID; fresh owner-local snapshot; player movement verification"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/dm/station_console_live.dm",
            "revision": null,
            "blob_sha": "d38fe1fb6fd50db174b9616614c89d9f745325ff"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_live.py",
            "revision": null,
            "blob_sha": "b693fa37ed87315ff7d31b03fa2571dcb4730761"
          }
        ],
        "notes": "Native source exporter is not universal or qualified."
      },
      "access.list": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "access.whitelist": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "access.blacklist": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "access.ban": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Exact fork native admin authority and state; purpose-built typed adapter and native tests before manager execution"
        ],
        "evidence": [
          {
            "url": "https://github.com/tgstation/tgstation/blob/b8bdbb9a81532823e4fa8504bef3fa7efa4463fb/code/modules/admin/admin_verbs.dm",
            "revision": "b8bdbb9a81532823e4fa8504bef3fa7efa4463fb",
            "blob_sha": null
          }
        ],
        "notes": "Native fork game source has related functionality; not a universal BYOND command or executable manager handler."
      },
      "round.status": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "round.start": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Exact fork native admin authority and state; purpose-built typed adapter and native tests before manager execution"
        ],
        "evidence": [
          {
            "url": "https://github.com/tgstation/tgstation/blob/b8bdbb9a81532823e4fa8504bef3fa7efa4463fb/code/modules/admin/verbs/server.dm",
            "revision": "b8bdbb9a81532823e4fa8504bef3fa7efa4463fb",
            "blob_sha": null
          }
        ],
        "notes": "Native fork game source has related functionality; not a universal BYOND command or executable manager handler."
      },
      "round.end": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Exact fork native admin authority and state; purpose-built typed adapter and native tests before manager execution"
        ],
        "evidence": [
          {
            "url": "https://github.com/tgstation/tgstation/blob/b8bdbb9a81532823e4fa8504bef3fa7efa4463fb/code/modules/admin/verbs/server.dm",
            "revision": "b8bdbb9a81532823e4fa8504bef3fa7efa4463fb",
            "blob_sha": null
          }
        ],
        "notes": "Native fork game source has related functionality; not a universal BYOND command or executable manager handler."
      },
      "round.restart": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "round.lobby_pause": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "Native Delay Round End affects restart after a round, not the pre-round countdown; no exact lobby pause/resume adapter established."
      },
      "players.kick": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Exact fork native admin authority and state; purpose-built typed adapter and native tests before manager execution"
        ],
        "evidence": [
          {
            "url": "https://github.com/tgstation/tgstation/blob/b8bdbb9a81532823e4fa8504bef3fa7efa4463fb/code/modules/admin/topic.dm",
            "revision": "b8bdbb9a81532823e4fa8504bef3fa7efa4463fb",
            "blob_sha": null
          }
        ],
        "notes": "Native fork game source has related functionality; not a universal BYOND command or executable manager handler."
      },
      "players.mute": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Exact fork native admin authority and state; purpose-built typed adapter and native tests before manager execution"
        ],
        "evidence": [
          {
            "url": "https://github.com/tgstation/tgstation/blob/b8bdbb9a81532823e4fa8504bef3fa7efa4463fb/code/modules/admin/topic.dm",
            "revision": "b8bdbb9a81532823e4fa8504bef3fa7efa4463fb",
            "blob_sha": null
          }
        ],
        "notes": "Native fork game source has related functionality; not a universal BYOND command or executable manager handler."
      },
      "players.respawn": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Exact fork native admin authority and state; purpose-built typed adapter and native tests before manager execution"
        ],
        "evidence": [
          {
            "url": "https://github.com/tgstation/tgstation/blob/b8bdbb9a81532823e4fa8504bef3fa7efa4463fb/code/modules/admin/verbs/admingame.dm",
            "revision": "b8bdbb9a81532823e4fa8504bef3fa7efa4463fb",
            "blob_sha": null
          }
        ],
        "notes": "Native fork game source has related functionality; not a universal BYOND command or executable manager handler."
      },
      "admin.roles": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Exact fork native admin authority and state; purpose-built typed adapter and native tests before manager execution"
        ],
        "evidence": [
          {
            "url": "https://github.com/tgstation/tgstation/blob/b8bdbb9a81532823e4fa8504bef3fa7efa4463fb/code/modules/admin/permissionedit.dm",
            "revision": "b8bdbb9a81532823e4fa8504bef3fa7efa4463fb",
            "blob_sha": null
          }
        ],
        "notes": "Native fork game source has related functionality; not a universal BYOND command or executable manager handler."
      },
      "admin.announce": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Exact fork native admin authority and state; purpose-built typed adapter and native tests before manager execution"
        ],
        "evidence": [
          {
            "url": "https://github.com/tgstation/tgstation/blob/b8bdbb9a81532823e4fa8504bef3fa7efa4463fb/code/modules/admin/verbs/server.dm",
            "revision": "b8bdbb9a81532823e4fa8504bef3fa7efa4463fb",
            "blob_sha": null
          }
        ],
        "notes": "Source provides a temporary join-time admin notice; not a universal broadcast implementation. No typed manager announcement."
      },
      "settings.auth": {
        "state": "fork-specific",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Game-specific native authentication rules and client acceptance test"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "Generic adapter does not map game auth semantics."
      },
      "settings.persistence": {
        "state": "fork-specific",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Fork-specific save/data/SQL implementation"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "No universal persistent campaign support."
      },
      "settings.rotation": {
        "state": "fork-specific",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Exact fork map rotation configuration/build"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "No generic map rotation mutation."
      }
    }
  },
  "goonstation": {
    "id": "goonstation",
    "name": "Goonstation",
    "engine": "byond",
    "repository": "goonstation/goonstation",
    "source_revision": "226bdb2c6b2c22dbde5af63b305fc5845b31436a",
    "toolchain": {
      "kind": "BYOND build pin",
      "source_version": "516.1693",
      "minimum_version": null,
      "requirement": "Match selected source revision and toolchain policy; this is a source build pin, not an installed-version claim.",
      "evidence": {
        "url": "https://github.com/goonstation/goonstation/blob/226bdb2c6b2c22dbde5af63b305fc5845b31436a/buildByond.conf",
        "revision": "226bdb2c6b2c22dbde5af63b305fc5845b31436a",
        "blob_sha": "3a427ec1951ee3f24e2324b7aa64c437d3f1af0a"
      }
    },
    "source_evidence": [
      {
        "url": "https://github.com/goonstation/goonstation/blob/226bdb2c6b2c22dbde5af63b305fc5845b31436a/buildByond.conf",
        "revision": "226bdb2c6b2c22dbde5af63b305fc5845b31436a",
        "blob_sha": "3a427ec1951ee3f24e2324b7aa64c437d3f1af0a"
      },
      {
        "url": "https://secure.byond.com/download/",
        "revision": null,
        "blob_sha": null
      }
    ],
    "capabilities": {
      "runtime.acquire": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_acquisition",
        "protocols": [],
        "requirements": [
          "Exact published artifact/source choice; checksum where available; installed entry validated"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_catalog.py",
            "revision": null,
            "blob_sha": "5dbda04bc43782eee2924837187c98122a6f0af0"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Acquisition is not native startup or source completeness."
      },
      "runtime.build": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_byond",
        "protocols": [],
        "requirements": [
          "Selected source checkout; matching compiler/SDK; build prerequisites; stopped instance"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_byond.py",
            "revision": null,
            "blob_sha": "66354589b01fa17fc3684524df8bc9bd1e067c06"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "Generic build route exists; fork-specific tooling/compilation unverified."
      },
      "runtime.start": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_byond",
        "protocols": [],
        "requirements": [
          "Compatible compiled game; matching installed runtime; saved profile; local process and socket identity"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_byond.py",
            "revision": null,
            "blob_sha": "66354589b01fa17fc3684524df8bc9bd1e067c06"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "Manager launches/stops local managed process, not game round lifecycle."
      },
      "runtime.logs": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Owned selected process/profile; local log path"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Local process logs only, not arbitrary native admin log database."
      },
      "runtime.backup": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_backups",
        "protocols": [],
        "requirements": [
          "Stopped consistent instance; verified owner-controlled data directory; sufficient capacity; no external DB backup assumption"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_backups.py",
            "revision": null,
            "blob_sha": "d477a5079984e6e2451a879a88017407f9cc55c5"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Private file backup/restore does not establish coverage of separately hosted SQL or external storage."
      },
      "status.players": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Actual observed server identity; supported BYOND Topic response endpoint"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_byond.py",
            "revision": null,
            "blob_sha": "66354589b01fa17fc3684524df8bc9bd1e067c06"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "Optional status; unsupported/malformed values remain unknown."
      },
      "status.metrics": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_metrics",
        "protocols": [],
        "requirements": [
          "Observed owner local process PID and start identity"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_metrics.py",
            "revision": null,
            "blob_sha": "71297be2d3daa4736f8ed122237b823fa8362caf"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Only observed process measurements; no inferred native tick/player count."
      },
      "maps.preview": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Readable local supported SS14 YAML or DMM map; exact decoder format checks"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_maps.py",
            "revision": null,
            "blob_sha": "695711acefb0127ebaef6a15a0d47720086d3cd5"
          }
        ],
        "notes": "Static schematic only, independent of native runtime map."
      },
      "maps.select": {
        "state": "fork-specific",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Fork-specific build/config map selector verified"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_maps.py",
            "revision": null,
            "blob_sha": "695711acefb0127ebaef6a15a0d47720086d3cd5"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "DMM source schematic is preview-only; no universal runtime selector."
      },
      "maps.live": {
        "state": "native-adapter-required",
        "availability": "unverified-runtime",
        "adapter": "dm-live",
        "protocols": [
          "station-console-live.v1"
        ],
        "requirements": [
          "Explicit DM source inclusion and native publisher call; BYOND 515 or newer for exact PID; actual profile data path; owner/PID/fresh snapshot proof"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/dm/station_console_live.dm",
            "revision": null,
            "blob_sha": "d38fe1fb6fd50db174b9616614c89d9f745325ff"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_live.py",
            "revision": null,
            "blob_sha": "b693fa37ed87315ff7d31b03fa2571dcb4730761"
          }
        ],
        "notes": "Cannot inject into precompiled DMB or directly claim live support."
      },
      "players.live": {
        "state": "native-adapter-required",
        "availability": "unverified-runtime",
        "adapter": "dm-live",
        "protocols": [
          "station-console-live.v1"
        ],
        "requirements": [
          "Explicit DM source integration; native exact PID; fresh owner-local snapshot; player movement verification"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/dm/station_console_live.dm",
            "revision": null,
            "blob_sha": "d38fe1fb6fd50db174b9616614c89d9f745325ff"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_live.py",
            "revision": null,
            "blob_sha": "b693fa37ed87315ff7d31b03fa2571dcb4730761"
          }
        ],
        "notes": "Native source exporter is not universal or qualified."
      },
      "access.list": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "access.whitelist": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "access.blacklist": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "access.ban": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Exact fork native admin authority and state; purpose-built typed adapter and native tests before manager execution"
        ],
        "evidence": [
          {
            "url": "https://github.com/goonstation/goonstation/blob/226bdb2c6b2c22dbde5af63b305fc5845b31436a/code/modules/admin/admin_verbs.dm",
            "revision": "226bdb2c6b2c22dbde5af63b305fc5845b31436a",
            "blob_sha": null
          }
        ],
        "notes": "Native fork game source has related functionality; not a universal BYOND command or executable manager handler."
      },
      "round.status": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "round.start": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "round.end": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "round.restart": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Exact fork native admin authority and state; purpose-built typed adapter and native tests before manager execution"
        ],
        "evidence": [
          {
            "url": "https://github.com/goonstation/goonstation/blob/226bdb2c6b2c22dbde5af63b305fc5845b31436a/code/modules/admin/admin.dm",
            "revision": "226bdb2c6b2c22dbde5af63b305fc5845b31436a",
            "blob_sha": null
          }
        ],
        "notes": "Native fork game source has related functionality; not a universal BYOND command or executable manager handler."
      },
      "round.lobby_pause": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "players.kick": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "players.mute": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Exact fork native admin authority and state; purpose-built typed adapter and native tests before manager execution"
        ],
        "evidence": [
          {
            "url": "https://github.com/goonstation/goonstation/blob/226bdb2c6b2c22dbde5af63b305fc5845b31436a/code/modules/admin/admin_verbs.dm",
            "revision": "226bdb2c6b2c22dbde5af63b305fc5845b31436a",
            "blob_sha": null
          }
        ],
        "notes": "Native fork game source has related functionality; not a universal BYOND command or executable manager handler."
      },
      "players.respawn": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Exact fork native admin authority and state; purpose-built typed adapter and native tests before manager execution"
        ],
        "evidence": [
          {
            "url": "https://github.com/goonstation/goonstation/blob/226bdb2c6b2c22dbde5af63b305fc5845b31436a/code/modules/admin/admin_verbs.dm",
            "revision": "226bdb2c6b2c22dbde5af63b305fc5845b31436a",
            "blob_sha": null
          }
        ],
        "notes": "Native fork game source has related functionality; not a universal BYOND command or executable manager handler."
      },
      "admin.roles": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "admin.announce": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Exact fork native admin authority and state; purpose-built typed adapter and native tests before manager execution"
        ],
        "evidence": [
          {
            "url": "https://github.com/goonstation/goonstation/blob/226bdb2c6b2c22dbde5af63b305fc5845b31436a/code/modules/admin/admin.dm",
            "revision": "226bdb2c6b2c22dbde5af63b305fc5845b31436a",
            "blob_sha": null
          }
        ],
        "notes": "Native fork game source has related functionality; not a universal BYOND command or executable manager handler."
      },
      "settings.auth": {
        "state": "fork-specific",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Game-specific native authentication rules and client acceptance test"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "Generic adapter does not map game auth semantics."
      },
      "settings.persistence": {
        "state": "fork-specific",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Fork-specific save/data/SQL implementation"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "No universal persistent campaign support."
      },
      "settings.rotation": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Exact fork native admin authority and state; purpose-built typed adapter and native tests before manager execution"
        ],
        "evidence": [
          {
            "url": "https://github.com/goonstation/goonstation/blob/226bdb2c6b2c22dbde5af63b305fc5845b31436a/code/modules/admin/admin_verbs.dm",
            "revision": "226bdb2c6b2c22dbde5af63b305fc5845b31436a",
            "blob_sha": null
          }
        ],
        "notes": "Native fork game source has related functionality; not a universal BYOND command or executable manager handler."
      }
    }
  },
  "paradise": {
    "id": "paradise",
    "name": "Paradise Station",
    "engine": "byond",
    "repository": "ParadiseSS13/Paradise",
    "source_revision": "d18f07cfe26e641e9f02234bacc3411c20f9f223",
    "toolchain": {
      "kind": "BYOND build pin",
      "source_version": "516.1687",
      "minimum_version": null,
      "requirement": "Match selected source revision and toolchain policy; this is a source build pin, not an installed-version claim.",
      "evidence": {
        "url": "https://github.com/ParadiseSS13/Paradise/blob/d18f07cfe26e641e9f02234bacc3411c20f9f223/_build_dependencies.sh",
        "revision": "d18f07cfe26e641e9f02234bacc3411c20f9f223",
        "blob_sha": "eee6d1ced140017ad8fbb23d79511d59a21e5600"
      }
    },
    "source_evidence": [
      {
        "url": "https://github.com/ParadiseSS13/Paradise/blob/d18f07cfe26e641e9f02234bacc3411c20f9f223/_build_dependencies.sh",
        "revision": "d18f07cfe26e641e9f02234bacc3411c20f9f223",
        "blob_sha": "eee6d1ced140017ad8fbb23d79511d59a21e5600"
      },
      {
        "url": "https://secure.byond.com/download/",
        "revision": null,
        "blob_sha": null
      }
    ],
    "capabilities": {
      "runtime.acquire": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_acquisition",
        "protocols": [],
        "requirements": [
          "Exact published artifact/source choice; checksum where available; installed entry validated"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_catalog.py",
            "revision": null,
            "blob_sha": "5dbda04bc43782eee2924837187c98122a6f0af0"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Acquisition is not native startup or source completeness."
      },
      "runtime.build": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_byond",
        "protocols": [],
        "requirements": [
          "Selected source checkout; matching compiler/SDK; build prerequisites; stopped instance"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_byond.py",
            "revision": null,
            "blob_sha": "66354589b01fa17fc3684524df8bc9bd1e067c06"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "Generic build route exists; fork-specific tooling/compilation unverified."
      },
      "runtime.start": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_byond",
        "protocols": [],
        "requirements": [
          "Compatible compiled game; matching installed runtime; saved profile; local process and socket identity"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_byond.py",
            "revision": null,
            "blob_sha": "66354589b01fa17fc3684524df8bc9bd1e067c06"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "Manager launches/stops local managed process, not game round lifecycle."
      },
      "runtime.logs": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Owned selected process/profile; local log path"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Local process logs only, not arbitrary native admin log database."
      },
      "runtime.backup": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_backups",
        "protocols": [],
        "requirements": [
          "Stopped consistent instance; verified owner-controlled data directory; sufficient capacity; no external DB backup assumption"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_backups.py",
            "revision": null,
            "blob_sha": "d477a5079984e6e2451a879a88017407f9cc55c5"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Private file backup/restore does not establish coverage of separately hosted SQL or external storage."
      },
      "status.players": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Actual observed server identity; supported BYOND Topic response endpoint"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_byond.py",
            "revision": null,
            "blob_sha": "66354589b01fa17fc3684524df8bc9bd1e067c06"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "Optional status; unsupported/malformed values remain unknown."
      },
      "status.metrics": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_metrics",
        "protocols": [],
        "requirements": [
          "Observed owner local process PID and start identity"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_metrics.py",
            "revision": null,
            "blob_sha": "71297be2d3daa4736f8ed122237b823fa8362caf"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Only observed process measurements; no inferred native tick/player count."
      },
      "maps.preview": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Readable local supported SS14 YAML or DMM map; exact decoder format checks"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_maps.py",
            "revision": null,
            "blob_sha": "695711acefb0127ebaef6a15a0d47720086d3cd5"
          }
        ],
        "notes": "Static schematic only, independent of native runtime map."
      },
      "maps.select": {
        "state": "fork-specific",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Fork-specific build/config map selector verified"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_maps.py",
            "revision": null,
            "blob_sha": "695711acefb0127ebaef6a15a0d47720086d3cd5"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "DMM source schematic is preview-only; no universal runtime selector."
      },
      "maps.live": {
        "state": "native-adapter-required",
        "availability": "unverified-runtime",
        "adapter": "dm-live",
        "protocols": [
          "station-console-live.v1"
        ],
        "requirements": [
          "Explicit DM source inclusion and native publisher call; BYOND 515 or newer for exact PID; actual profile data path; owner/PID/fresh snapshot proof"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/dm/station_console_live.dm",
            "revision": null,
            "blob_sha": "d38fe1fb6fd50db174b9616614c89d9f745325ff"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_live.py",
            "revision": null,
            "blob_sha": "b693fa37ed87315ff7d31b03fa2571dcb4730761"
          }
        ],
        "notes": "Cannot inject into precompiled DMB or directly claim live support."
      },
      "players.live": {
        "state": "native-adapter-required",
        "availability": "unverified-runtime",
        "adapter": "dm-live",
        "protocols": [
          "station-console-live.v1"
        ],
        "requirements": [
          "Explicit DM source integration; native exact PID; fresh owner-local snapshot; player movement verification"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/dm/station_console_live.dm",
            "revision": null,
            "blob_sha": "d38fe1fb6fd50db174b9616614c89d9f745325ff"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_live.py",
            "revision": null,
            "blob_sha": "b693fa37ed87315ff7d31b03fa2571dcb4730761"
          }
        ],
        "notes": "Native source exporter is not universal or qualified."
      },
      "access.list": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "access.whitelist": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "access.blacklist": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "access.ban": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Exact fork native admin authority and state; purpose-built typed adapter and native tests before manager execution"
        ],
        "evidence": [
          {
            "url": "https://github.com/ParadiseSS13/Paradise/blob/d18f07cfe26e641e9f02234bacc3411c20f9f223/code/modules/admin/admin_verbs.dm",
            "revision": "d18f07cfe26e641e9f02234bacc3411c20f9f223",
            "blob_sha": null
          }
        ],
        "notes": "Native fork game source has related functionality; not a universal BYOND command or executable manager handler."
      },
      "round.status": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "round.start": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "round.end": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Exact fork native admin authority and state; purpose-built typed adapter and native tests before manager execution"
        ],
        "evidence": [
          {
            "url": "https://github.com/ParadiseSS13/Paradise/blob/d18f07cfe26e641e9f02234bacc3411c20f9f223/code/modules/admin/server_verbs.dm",
            "revision": "d18f07cfe26e641e9f02234bacc3411c20f9f223",
            "blob_sha": null
          }
        ],
        "notes": "Native fork game source has related functionality; not a universal BYOND command or executable manager handler."
      },
      "round.restart": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Exact fork native admin authority and state; purpose-built typed adapter and native tests before manager execution"
        ],
        "evidence": [
          {
            "url": "https://github.com/ParadiseSS13/Paradise/blob/d18f07cfe26e641e9f02234bacc3411c20f9f223/code/modules/admin/server_verbs.dm",
            "revision": "d18f07cfe26e641e9f02234bacc3411c20f9f223",
            "blob_sha": null
          }
        ],
        "notes": "Native fork game source has related functionality; not a universal BYOND command or executable manager handler."
      },
      "round.lobby_pause": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "players.kick": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Exact fork native admin authority and state; purpose-built typed adapter and native tests before manager execution"
        ],
        "evidence": [
          {
            "url": "https://github.com/ParadiseSS13/Paradise/blob/d18f07cfe26e641e9f02234bacc3411c20f9f223/code/modules/admin/player_panel.dm",
            "revision": "d18f07cfe26e641e9f02234bacc3411c20f9f223",
            "blob_sha": null
          }
        ],
        "notes": "Native source documents lobby kick controls (all or AFK only); individual target disconnect remains unverified. No manager handler."
      },
      "players.mute": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Exact fork native admin authority and state; purpose-built typed adapter and native tests before manager execution"
        ],
        "evidence": [
          {
            "url": "https://github.com/ParadiseSS13/Paradise/blob/d18f07cfe26e641e9f02234bacc3411c20f9f223/code/modules/admin/mute.dm",
            "revision": "d18f07cfe26e641e9f02234bacc3411c20f9f223",
            "blob_sha": null
          }
        ],
        "notes": "Native fork game source has related functionality; not a universal BYOND command or executable manager handler."
      },
      "players.respawn": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "admin.roles": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Exact fork native admin authority and state; purpose-built typed adapter and native tests before manager execution"
        ],
        "evidence": [
          {
            "url": "https://github.com/ParadiseSS13/Paradise/blob/d18f07cfe26e641e9f02234bacc3411c20f9f223/code/modules/admin/topic.dm",
            "revision": "d18f07cfe26e641e9f02234bacc3411c20f9f223",
            "blob_sha": null
          }
        ],
        "notes": "Native fork game source has related functionality; not a universal BYOND command or executable manager handler."
      },
      "admin.announce": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "settings.auth": {
        "state": "fork-specific",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Game-specific native authentication rules and client acceptance test"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "Generic adapter does not map game auth semantics."
      },
      "settings.persistence": {
        "state": "fork-specific",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Fork-specific save/data/SQL implementation"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "No universal persistent campaign support."
      },
      "settings.rotation": {
        "state": "fork-specific",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Exact fork map rotation configuration/build"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "No generic map rotation mutation."
      }
    }
  },
  "baystation12": {
    "id": "baystation12",
    "name": "Baystation 12",
    "engine": "byond",
    "repository": "Baystation12/Baystation12",
    "source_revision": "2c440766d58b06ce92a579d69bcdefc0cd38ee7b",
    "toolchain": {
      "kind": "BYOND build pin",
      "source_version": "516.1679",
      "minimum_version": null,
      "requirement": "Match selected source revision and toolchain policy; this is a source build pin, not an installed-version claim.",
      "evidence": {
        "url": "https://github.com/Baystation12/Baystation12/blob/2c440766d58b06ce92a579d69bcdefc0cd38ee7b/.github/workflows/test.yml",
        "revision": "2c440766d58b06ce92a579d69bcdefc0cd38ee7b",
        "blob_sha": "32ca910472d29d92c0e60ba5ebbc2a51215b4975"
      }
    },
    "source_evidence": [
      {
        "url": "https://github.com/Baystation12/Baystation12/blob/2c440766d58b06ce92a579d69bcdefc0cd38ee7b/.github/workflows/test.yml",
        "revision": "2c440766d58b06ce92a579d69bcdefc0cd38ee7b",
        "blob_sha": "32ca910472d29d92c0e60ba5ebbc2a51215b4975"
      },
      {
        "url": "https://secure.byond.com/download/",
        "revision": null,
        "blob_sha": null
      }
    ],
    "capabilities": {
      "runtime.acquire": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_acquisition",
        "protocols": [],
        "requirements": [
          "Exact published artifact/source choice; checksum where available; installed entry validated"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_catalog.py",
            "revision": null,
            "blob_sha": "5dbda04bc43782eee2924837187c98122a6f0af0"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Acquisition is not native startup or source completeness."
      },
      "runtime.build": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_byond",
        "protocols": [],
        "requirements": [
          "Selected source checkout; matching compiler/SDK; build prerequisites; stopped instance"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_byond.py",
            "revision": null,
            "blob_sha": "66354589b01fa17fc3684524df8bc9bd1e067c06"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "Generic build route exists; fork-specific tooling/compilation unverified."
      },
      "runtime.start": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_byond",
        "protocols": [],
        "requirements": [
          "Compatible compiled game; matching installed runtime; saved profile; local process and socket identity"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_byond.py",
            "revision": null,
            "blob_sha": "66354589b01fa17fc3684524df8bc9bd1e067c06"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "Manager launches/stops local managed process, not game round lifecycle."
      },
      "runtime.logs": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Owned selected process/profile; local log path"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Local process logs only, not arbitrary native admin log database."
      },
      "runtime.backup": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_backups",
        "protocols": [],
        "requirements": [
          "Stopped consistent instance; verified owner-controlled data directory; sufficient capacity; no external DB backup assumption"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_backups.py",
            "revision": null,
            "blob_sha": "d477a5079984e6e2451a879a88017407f9cc55c5"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Private file backup/restore does not establish coverage of separately hosted SQL or external storage."
      },
      "status.players": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Actual observed server identity; supported BYOND Topic response endpoint"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_byond.py",
            "revision": null,
            "blob_sha": "66354589b01fa17fc3684524df8bc9bd1e067c06"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "Optional status; unsupported/malformed values remain unknown."
      },
      "status.metrics": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_metrics",
        "protocols": [],
        "requirements": [
          "Observed owner local process PID and start identity"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_metrics.py",
            "revision": null,
            "blob_sha": "71297be2d3daa4736f8ed122237b823fa8362caf"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Only observed process measurements; no inferred native tick/player count."
      },
      "maps.preview": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Readable local supported SS14 YAML or DMM map; exact decoder format checks"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_maps.py",
            "revision": null,
            "blob_sha": "695711acefb0127ebaef6a15a0d47720086d3cd5"
          }
        ],
        "notes": "Static schematic only, independent of native runtime map."
      },
      "maps.select": {
        "state": "fork-specific",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Exact native next-map selector, distinct from map-template loading; qualify fork build and selected map"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_maps.py",
            "revision": null,
            "blob_sha": "695711acefb0127ebaef6a15a0d47720086d3cd5"
          }
        ],
        "notes": "Native map-template loader is not a next-round map selector. Static map previews remain separate."
      },
      "maps.live": {
        "state": "native-adapter-required",
        "availability": "unverified-runtime",
        "adapter": "dm-live",
        "protocols": [
          "station-console-live.v1"
        ],
        "requirements": [
          "Explicit DM source inclusion and native publisher call; BYOND 515 or newer for exact PID; actual profile data path; owner/PID/fresh snapshot proof"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/dm/station_console_live.dm",
            "revision": null,
            "blob_sha": "d38fe1fb6fd50db174b9616614c89d9f745325ff"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_live.py",
            "revision": null,
            "blob_sha": "b693fa37ed87315ff7d31b03fa2571dcb4730761"
          }
        ],
        "notes": "Cannot inject into precompiled DMB or directly claim live support."
      },
      "players.live": {
        "state": "native-adapter-required",
        "availability": "unverified-runtime",
        "adapter": "dm-live",
        "protocols": [
          "station-console-live.v1"
        ],
        "requirements": [
          "Explicit DM source integration; native exact PID; fresh owner-local snapshot; player movement verification"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/dm/station_console_live.dm",
            "revision": null,
            "blob_sha": "d38fe1fb6fd50db174b9616614c89d9f745325ff"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_live.py",
            "revision": null,
            "blob_sha": "b693fa37ed87315ff7d31b03fa2571dcb4730761"
          }
        ],
        "notes": "Native source exporter is not universal or qualified."
      },
      "access.list": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "access.whitelist": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "access.blacklist": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "access.ban": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Exact fork native admin authority and state; purpose-built typed adapter and native tests before manager execution"
        ],
        "evidence": [
          {
            "url": "https://github.com/Baystation12/Baystation12/blob/2c440766d58b06ce92a579d69bcdefc0cd38ee7b/code/modules/admin/admin_verbs.dm",
            "revision": "2c440766d58b06ce92a579d69bcdefc0cd38ee7b",
            "blob_sha": null
          }
        ],
        "notes": "Native fork game source has related functionality; not a universal BYOND command or executable manager handler."
      },
      "round.status": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "round.start": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "round.end": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "round.restart": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Exact fork native admin authority and state; purpose-built typed adapter and native tests before manager execution"
        ],
        "evidence": [
          {
            "url": "https://github.com/Baystation12/Baystation12/blob/2c440766d58b06ce92a579d69bcdefc0cd38ee7b/code/modules/admin/admin_verbs.dm",
            "revision": "2c440766d58b06ce92a579d69bcdefc0cd38ee7b",
            "blob_sha": null
          }
        ],
        "notes": "Native fork game source has related functionality; not a universal BYOND command or executable manager handler."
      },
      "round.lobby_pause": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "players.kick": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Exact fork native admin authority and state; purpose-built typed adapter and native tests before manager execution"
        ],
        "evidence": [
          {
            "url": "https://github.com/Baystation12/Baystation12/blob/2c440766d58b06ce92a579d69bcdefc0cd38ee7b/code/modules/admin/topic.dm",
            "revision": "2c440766d58b06ce92a579d69bcdefc0cd38ee7b",
            "blob_sha": null
          }
        ],
        "notes": "Native fork game source has related functionality; not a universal BYOND command or executable manager handler."
      },
      "players.mute": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "players.respawn": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Exact fork native admin authority and state; purpose-built typed adapter and native tests before manager execution"
        ],
        "evidence": [
          {
            "url": "https://github.com/Baystation12/Baystation12/blob/2c440766d58b06ce92a579d69bcdefc0cd38ee7b/code/modules/admin/admin_verbs.dm",
            "revision": "2c440766d58b06ce92a579d69bcdefc0cd38ee7b",
            "blob_sha": null
          }
        ],
        "notes": "Native fork game source has related functionality; not a universal BYOND command or executable manager handler."
      },
      "admin.roles": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Exact fork native admin authority and state; purpose-built typed adapter and native tests before manager execution"
        ],
        "evidence": [
          {
            "url": "https://github.com/Baystation12/Baystation12/blob/2c440766d58b06ce92a579d69bcdefc0cd38ee7b/code/modules/admin/admin_verbs.dm",
            "revision": "2c440766d58b06ce92a579d69bcdefc0cd38ee7b",
            "blob_sha": null
          }
        ],
        "notes": "Native fork game source has related functionality; not a universal BYOND command or executable manager handler."
      },
      "admin.announce": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Exact fork native admin authority and state; purpose-built typed adapter and native tests before manager execution"
        ],
        "evidence": [
          {
            "url": "https://github.com/Baystation12/Baystation12/blob/2c440766d58b06ce92a579d69bcdefc0cd38ee7b/code/modules/admin/admin_verbs.dm",
            "revision": "2c440766d58b06ce92a579d69bcdefc0cd38ee7b",
            "blob_sha": null
          }
        ],
        "notes": "Native fork game source has related functionality; not a universal BYOND command or executable manager handler."
      },
      "settings.auth": {
        "state": "fork-specific",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Game-specific native authentication rules and client acceptance test"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "Generic adapter does not map game auth semantics."
      },
      "settings.persistence": {
        "state": "fork-specific",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Fork-specific save/data/SQL implementation"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "No universal persistent campaign support."
      },
      "settings.rotation": {
        "state": "fork-specific",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Exact fork map rotation configuration/build"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "No generic map rotation mutation."
      }
    }
  },
  "vgstation13": {
    "id": "vgstation13",
    "name": "/vg/station13",
    "engine": "byond",
    "repository": "vgstation-coders/vgstation13",
    "source_revision": "8ddd9927d0fa31bb921ddac76673d0cb293141d9",
    "toolchain": {
      "kind": "BYOND build pin",
      "source_version": "516.1689",
      "minimum_version": null,
      "requirement": "Match selected source revision and toolchain policy; this is a source build pin, not an installed-version claim.",
      "evidence": {
        "url": "https://github.com/vgstation-coders/vgstation13/blob/8ddd9927d0fa31bb921ddac76673d0cb293141d9/dependencies.sh",
        "revision": "8ddd9927d0fa31bb921ddac76673d0cb293141d9",
        "blob_sha": "4c9693510ae20fbd8d3f912f7447ea02c7395a11"
      }
    },
    "source_evidence": [
      {
        "url": "https://github.com/vgstation-coders/vgstation13/blob/8ddd9927d0fa31bb921ddac76673d0cb293141d9/dependencies.sh",
        "revision": "8ddd9927d0fa31bb921ddac76673d0cb293141d9",
        "blob_sha": "4c9693510ae20fbd8d3f912f7447ea02c7395a11"
      },
      {
        "url": "https://secure.byond.com/download/",
        "revision": null,
        "blob_sha": null
      }
    ],
    "capabilities": {
      "runtime.acquire": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_acquisition",
        "protocols": [],
        "requirements": [
          "Exact published artifact/source choice; checksum where available; installed entry validated"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_catalog.py",
            "revision": null,
            "blob_sha": "5dbda04bc43782eee2924837187c98122a6f0af0"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Acquisition is not native startup or source completeness."
      },
      "runtime.build": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_byond",
        "protocols": [],
        "requirements": [
          "Selected source checkout; matching compiler/SDK; build prerequisites; stopped instance"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_byond.py",
            "revision": null,
            "blob_sha": "66354589b01fa17fc3684524df8bc9bd1e067c06"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "Generic build route exists; fork-specific tooling/compilation unverified."
      },
      "runtime.start": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_byond",
        "protocols": [],
        "requirements": [
          "Compatible compiled game; matching installed runtime; saved profile; local process and socket identity"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_byond.py",
            "revision": null,
            "blob_sha": "66354589b01fa17fc3684524df8bc9bd1e067c06"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "Manager launches/stops local managed process, not game round lifecycle."
      },
      "runtime.logs": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Owned selected process/profile; local log path"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Local process logs only, not arbitrary native admin log database."
      },
      "runtime.backup": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_backups",
        "protocols": [],
        "requirements": [
          "Stopped consistent instance; verified owner-controlled data directory; sufficient capacity; no external DB backup assumption"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_backups.py",
            "revision": null,
            "blob_sha": "d477a5079984e6e2451a879a88017407f9cc55c5"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Private file backup/restore does not establish coverage of separately hosted SQL or external storage."
      },
      "status.players": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Actual observed server identity; supported BYOND Topic response endpoint"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_byond.py",
            "revision": null,
            "blob_sha": "66354589b01fa17fc3684524df8bc9bd1e067c06"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "Optional status; unsupported/malformed values remain unknown."
      },
      "status.metrics": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_metrics",
        "protocols": [],
        "requirements": [
          "Observed owner local process PID and start identity"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_metrics.py",
            "revision": null,
            "blob_sha": "71297be2d3daa4736f8ed122237b823fa8362caf"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Only observed process measurements; no inferred native tick/player count."
      },
      "maps.preview": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Readable local supported SS14 YAML or DMM map; exact decoder format checks"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_maps.py",
            "revision": null,
            "blob_sha": "695711acefb0127ebaef6a15a0d47720086d3cd5"
          }
        ],
        "notes": "Static schematic only, independent of native runtime map."
      },
      "maps.select": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Exact fork native admin authority and state; purpose-built typed adapter and native tests before manager execution"
        ],
        "evidence": [
          {
            "url": "https://github.com/vgstation-coders/vgstation13/blob/8ddd9927d0fa31bb921ddac76673d0cb293141d9/code/modules/admin/admin_verbs.dm",
            "revision": "8ddd9927d0fa31bb921ddac76673d0cb293141d9",
            "blob_sha": null
          }
        ],
        "notes": "Native fork game source has related functionality; not a universal BYOND command or executable manager handler."
      },
      "maps.live": {
        "state": "native-adapter-required",
        "availability": "unverified-runtime",
        "adapter": "dm-live",
        "protocols": [
          "station-console-live.v1"
        ],
        "requirements": [
          "Explicit DM source inclusion and native publisher call; BYOND 515 or newer for exact PID; actual profile data path; owner/PID/fresh snapshot proof"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/dm/station_console_live.dm",
            "revision": null,
            "blob_sha": "d38fe1fb6fd50db174b9616614c89d9f745325ff"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_live.py",
            "revision": null,
            "blob_sha": "b693fa37ed87315ff7d31b03fa2571dcb4730761"
          }
        ],
        "notes": "Cannot inject into precompiled DMB or directly claim live support."
      },
      "players.live": {
        "state": "native-adapter-required",
        "availability": "unverified-runtime",
        "adapter": "dm-live",
        "protocols": [
          "station-console-live.v1"
        ],
        "requirements": [
          "Explicit DM source integration; native exact PID; fresh owner-local snapshot; player movement verification"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/dm/station_console_live.dm",
            "revision": null,
            "blob_sha": "d38fe1fb6fd50db174b9616614c89d9f745325ff"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_live.py",
            "revision": null,
            "blob_sha": "b693fa37ed87315ff7d31b03fa2571dcb4730761"
          }
        ],
        "notes": "Native source exporter is not universal or qualified."
      },
      "access.list": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "access.whitelist": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "access.blacklist": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "access.ban": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Exact fork native admin authority and state; purpose-built typed adapter and native tests before manager execution"
        ],
        "evidence": [
          {
            "url": "https://github.com/vgstation-coders/vgstation13/blob/8ddd9927d0fa31bb921ddac76673d0cb293141d9/code/modules/admin/admin_verbs.dm",
            "revision": "8ddd9927d0fa31bb921ddac76673d0cb293141d9",
            "blob_sha": null
          }
        ],
        "notes": "Native fork game source has related functionality; not a universal BYOND command or executable manager handler."
      },
      "round.status": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "round.start": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "round.end": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "round.restart": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Exact fork native admin authority and state; purpose-built typed adapter and native tests before manager execution"
        ],
        "evidence": [
          {
            "url": "https://github.com/vgstation-coders/vgstation13/blob/8ddd9927d0fa31bb921ddac76673d0cb293141d9/code/modules/admin/admin_verbs.dm",
            "revision": "8ddd9927d0fa31bb921ddac76673d0cb293141d9",
            "blob_sha": null
          }
        ],
        "notes": "Native fork game source has related functionality; not a universal BYOND command or executable manager handler."
      },
      "round.lobby_pause": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "players.kick": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "players.mute": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "players.respawn": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Exact fork native admin authority and state; purpose-built typed adapter and native tests before manager execution"
        ],
        "evidence": [
          {
            "url": "https://github.com/vgstation-coders/vgstation13/blob/8ddd9927d0fa31bb921ddac76673d0cb293141d9/code/modules/admin/admin_verbs.dm",
            "revision": "8ddd9927d0fa31bb921ddac76673d0cb293141d9",
            "blob_sha": null
          }
        ],
        "notes": "Native fork game source has related functionality; not a universal BYOND command or executable manager handler."
      },
      "admin.roles": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Exact fork native admin authority and state; purpose-built typed adapter and native tests before manager execution"
        ],
        "evidence": [
          {
            "url": "https://github.com/vgstation-coders/vgstation13/blob/8ddd9927d0fa31bb921ddac76673d0cb293141d9/code/modules/admin/admin_verbs.dm",
            "revision": "8ddd9927d0fa31bb921ddac76673d0cb293141d9",
            "blob_sha": null
          }
        ],
        "notes": "Native fork game source has related functionality; not a universal BYOND command or executable manager handler."
      },
      "admin.announce": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Exact fork native admin authority and state; purpose-built typed adapter and native tests before manager execution"
        ],
        "evidence": [
          {
            "url": "https://github.com/vgstation-coders/vgstation13/blob/8ddd9927d0fa31bb921ddac76673d0cb293141d9/code/modules/admin/admin_verbs.dm",
            "revision": "8ddd9927d0fa31bb921ddac76673d0cb293141d9",
            "blob_sha": null
          }
        ],
        "notes": "Native fork game source has related functionality; not a universal BYOND command or executable manager handler."
      },
      "settings.auth": {
        "state": "fork-specific",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Game-specific native authentication rules and client acceptance test"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "Generic adapter does not map game auth semantics."
      },
      "settings.persistence": {
        "state": "fork-specific",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Fork-specific save/data/SQL implementation"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "No universal persistent campaign support."
      },
      "settings.rotation": {
        "state": "fork-specific",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Exact fork map rotation configuration/build"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "No generic map rotation mutation."
      }
    }
  },
  "opendream": {
    "id": "opendream",
    "name": "OpenDream (engine, not a game)",
    "engine": "opendream",
    "repository": "OpenDreamProject/OpenDream",
    "source_revision": "15761a85e0a32943d79dd54337500de99b1e6ccc",
    "toolchain": {
      "kind": ".NET SDK",
      "source_version": "10.0.100; latestFeature",
      "minimum_version": null,
      "requirement": "Match selected source revision and toolchain policy; this is a source build pin, not an installed-version claim.",
      "evidence": {
        "url": "https://github.com/OpenDreamProject/OpenDream/blob/15761a85e0a32943d79dd54337500de99b1e6ccc/global.json",
        "revision": "15761a85e0a32943d79dd54337500de99b1e6ccc",
        "blob_sha": "512142d2bea1add9d1cf54884a7fde22666bad51"
      }
    },
    "source_evidence": [
      {
        "url": "https://github.com/OpenDreamProject/OpenDream/blob/15761a85e0a32943d79dd54337500de99b1e6ccc/README.md",
        "revision": "15761a85e0a32943d79dd54337500de99b1e6ccc",
        "blob_sha": "ee100228f47f1934b02e1893f013da5f19fb5623"
      },
      {
        "url": "https://github.com/OpenDreamProject/OpenDream/wiki/Differences-Between-OpenDream-and-BYOND",
        "revision": null,
        "blob_sha": null
      }
    ],
    "capabilities": {
      "runtime.acquire": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_acquisition",
        "protocols": [],
        "requirements": [
          "Exact published artifact/source choice; checksum where available; installed entry validated"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_catalog.py",
            "revision": null,
            "blob_sha": "5dbda04bc43782eee2924837187c98122a6f0af0"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Acquisition is not native startup or source completeness."
      },
      "runtime.build": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_opendream",
        "protocols": [],
        "requirements": [
          "Selected source checkout; matching compiler/SDK; build prerequisites; stopped instance"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_opendream.py",
            "revision": null,
            "blob_sha": "0e097a67b249be53efb2060d0d999858369569dd"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "Generic build route exists; fork-specific tooling/compilation unverified."
      },
      "runtime.start": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_opendream",
        "protocols": [],
        "requirements": [
          "Compatible compiled game; matching installed runtime; saved profile; local process and socket identity"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_opendream.py",
            "revision": null,
            "blob_sha": "0e097a67b249be53efb2060d0d999858369569dd"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "Manager launches/stops local managed process, not game round lifecycle."
      },
      "runtime.logs": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Owned selected process/profile; local log path"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Local process logs only, not arbitrary native admin log database."
      },
      "runtime.backup": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_backups",
        "protocols": [],
        "requirements": [
          "Stopped consistent instance; verified owner-controlled data directory; sufficient capacity; no external DB backup assumption"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_backups.py",
            "revision": null,
            "blob_sha": "d477a5079984e6e2451a879a88017407f9cc55c5"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Private file backup/restore does not establish coverage of separately hosted SQL or external storage."
      },
      "status.players": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Actual observed server identity; supported Robust HTTP status endpoint"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_opendream.py",
            "revision": null,
            "blob_sha": "0e097a67b249be53efb2060d0d999858369569dd"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "Optional status; unsupported/malformed values remain unknown."
      },
      "status.metrics": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_metrics",
        "protocols": [],
        "requirements": [
          "Observed owner local process PID and start identity"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_metrics.py",
            "revision": null,
            "blob_sha": "71297be2d3daa4736f8ed122237b823fa8362caf"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Only observed process measurements; no inferred native tick/player count."
      },
      "maps.preview": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Readable local supported SS14 YAML or DMM map; exact decoder format checks"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_maps.py",
            "revision": null,
            "blob_sha": "695711acefb0127ebaef6a15a0d47720086d3cd5"
          }
        ],
        "notes": "Static schematic only, independent of native runtime map."
      },
      "maps.select": {
        "state": "fork-specific",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Fork-specific build/config map selector verified"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_maps.py",
            "revision": null,
            "blob_sha": "695711acefb0127ebaef6a15a0d47720086d3cd5"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "DMM source schematic is preview-only; no universal runtime selector."
      },
      "maps.live": {
        "state": "native-adapter-required",
        "availability": "unverified-runtime",
        "adapter": "dm-live",
        "protocols": [
          "station-console-live.v1"
        ],
        "requirements": [
          "Explicit DM source inclusion and native publisher call; compatible OpenDream implementation; actual profile data path; owner/PID/fresh snapshot proof"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/dm/station_console_live.dm",
            "revision": null,
            "blob_sha": "d38fe1fb6fd50db174b9616614c89d9f745325ff"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_live.py",
            "revision": null,
            "blob_sha": "b693fa37ed87315ff7d31b03fa2571dcb4730761"
          }
        ],
        "notes": "Cannot inject into precompiled DMB or directly claim live support."
      },
      "players.live": {
        "state": "native-adapter-required",
        "availability": "unverified-runtime",
        "adapter": "dm-live",
        "protocols": [
          "station-console-live.v1"
        ],
        "requirements": [
          "Explicit DM source integration; native exact PID; fresh owner-local snapshot; player movement verification"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/dm/station_console_live.dm",
            "revision": null,
            "blob_sha": "d38fe1fb6fd50db174b9616614c89d9f745325ff"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_live.py",
            "revision": null,
            "blob_sha": "b693fa37ed87315ff7d31b03fa2571dcb4730761"
          }
        ],
        "notes": "Native source exporter is not universal or qualified."
      },
      "access.list": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "access.whitelist": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "access.blacklist": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "access.ban": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "round.status": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "round.start": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "round.end": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "round.restart": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "round.lobby_pause": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "players.kick": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "players.mute": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "players.respawn": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "admin.roles": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "admin.announce": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "settings.auth": {
        "state": "fork-specific",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Game-specific native authentication rules and client acceptance test"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "Generic adapter does not map game auth semantics."
      },
      "settings.persistence": {
        "state": "fork-specific",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Fork-specific save/data/SQL implementation"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "No universal persistent campaign support."
      },
      "settings.rotation": {
        "state": "fork-specific",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Exact fork map rotation configuration/build"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "No generic map rotation mutation."
      }
    }
  },
  "vgstation13-opendream": {
    "id": "vgstation13-opendream",
    "name": "/vg/station13 on forked OpenDream",
    "engine": "opendream",
    "repository": "vgstation-coders/vgstation13",
    "source_revision": "8ddd9927d0fa31bb921ddac76673d0cb293141d9",
    "toolchain": {
      "kind": "Fork-specific OpenDream",
      "source_version": "vgstation-coders/OpenDream matching game revision; BYOND compatibility 516.1689",
      "minimum_version": null,
      "requirement": "Match dedicated hosting integration; do not substitute generic OpenDream package without qualification.",
      "evidence": {
        "url": "https://github.com/vgstation-coders/vgstation13/blob/8ddd9927d0fa31bb921ddac76673d0cb293141d9/tools/opendream_server/README.md",
        "revision": "8ddd9927d0fa31bb921ddac76673d0cb293141d9",
        "blob_sha": "cc0da8f773b48ceb715cd19e5b543b0368108c40"
      }
    },
    "source_evidence": [
      {
        "url": "https://github.com/vgstation-coders/vgstation13/blob/8ddd9927d0fa31bb921ddac76673d0cb293141d9/tools/opendream_server/README.md",
        "revision": "8ddd9927d0fa31bb921ddac76673d0cb293141d9",
        "blob_sha": "cc0da8f773b48ceb715cd19e5b543b0368108c40"
      },
      {
        "url": "https://github.com/vgstation-coders/vgstation13/blob/8ddd9927d0fa31bb921ddac76673d0cb293141d9/tools/ci/opendream_map_test.py",
        "revision": "8ddd9927d0fa31bb921ddac76673d0cb293141d9",
        "blob_sha": "ae738d9fe11f9465074e96d9bdbe158c702330c9"
      },
      {
        "url": "https://github.com/vgstation-coders/vgstation13/blob/8ddd9927d0fa31bb921ddac76673d0cb293141d9/dependencies.sh",
        "revision": "8ddd9927d0fa31bb921ddac76673d0cb293141d9",
        "blob_sha": null
      }
    ],
    "capabilities": {
      "runtime.acquire": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_acquisition",
        "protocols": [],
        "requirements": [
          "Exact published artifact/source choice; checksum where available; installed entry validated"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_catalog.py",
            "revision": null,
            "blob_sha": "5dbda04bc43782eee2924837187c98122a6f0af0"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Acquisition is not native startup or source completeness."
      },
      "runtime.build": {
        "state": "native-adapter-required",
        "availability": "unverified-runtime",
        "adapter": "vgstation13-opendream",
        "protocols": [],
        "requirements": [
          "Select vgstation-coders/OpenDream fork/revision, not generic upstream by assumption; matching BYOND compatibility build arguments, Rust-G prerequisites; native compile/boot tests"
        ],
        "evidence": [
          {
            "url": "https://github.com/vgstation-coders/vgstation13/blob/8ddd9927d0fa31bb921ddac76673d0cb293141d9/tools/opendream_server/README.md",
            "revision": "8ddd9927d0fa31bb921ddac76673d0cb293141d9",
            "blob_sha": "cc0da8f773b48ceb715cd19e5b543b0368108c40"
          },
          {
            "url": "https://github.com/vgstation-coders/vgstation13/blob/8ddd9927d0fa31bb921ddac76673d0cb293141d9/tools/ci/opendream_map_test.py",
            "revision": "8ddd9927d0fa31bb921ddac76673d0cb293141d9",
            "blob_sha": "ae738d9fe11f9465074e96d9bdbe158c702330c9"
          }
        ],
        "notes": "Upstream project documents a dedicated build/update pipeline, not an admitted generic manager build."
      },
      "runtime.start": {
        "state": "native-adapter-required",
        "availability": "unverified-runtime",
        "adapter": "vgstation13-opendream",
        "protocols": [],
        "requirements": [
          "Matching compiled fork artifact; dedicated runtime and dependencies; verified native startup and process/listeners"
        ],
        "evidence": [
          {
            "url": "https://github.com/vgstation-coders/vgstation13/blob/8ddd9927d0fa31bb921ddac76673d0cb293141d9/tools/opendream_server/README.md",
            "revision": "8ddd9927d0fa31bb921ddac76673d0cb293141d9",
            "blob_sha": "cc0da8f773b48ceb715cd19e5b543b0368108c40"
          },
          {
            "url": "https://github.com/vgstation-coders/vgstation13/blob/8ddd9927d0fa31bb921ddac76673d0cb293141d9/tools/ci/opendream_map_test.py",
            "revision": "8ddd9927d0fa31bb921ddac76673d0cb293141d9",
            "blob_sha": "ae738d9fe11f9465074e96d9bdbe158c702330c9"
          }
        ],
        "notes": "Fork maintains its own Linux OpenDream hosting tooling; manager does not automatically run its third-party scripts."
      },
      "runtime.logs": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Owned selected process/profile; local log path"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Local process logs only, not arbitrary native admin log database."
      },
      "runtime.backup": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_backups",
        "protocols": [],
        "requirements": [
          "Stopped consistent instance; verified owner-controlled data directory; sufficient capacity; no external DB backup assumption"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_backups.py",
            "revision": null,
            "blob_sha": "d477a5079984e6e2451a879a88017407f9cc55c5"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Private file backup/restore does not establish coverage of separately hosted SQL or external storage."
      },
      "status.players": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Actual observed server identity; supported Robust HTTP status endpoint"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_opendream.py",
            "revision": null,
            "blob_sha": "0e097a67b249be53efb2060d0d999858369569dd"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "Optional status; unsupported/malformed values remain unknown."
      },
      "status.metrics": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": "station_metrics",
        "protocols": [],
        "requirements": [
          "Observed owner local process PID and start identity"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_metrics.py",
            "revision": null,
            "blob_sha": "71297be2d3daa4736f8ed122237b823fa8362caf"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
            "revision": null,
            "blob_sha": "13e151d1e0cc51830890384dd2c2a5c0a10e6cb8"
          }
        ],
        "notes": "Only observed process measurements; no inferred native tick/player count."
      },
      "maps.preview": {
        "state": "manager-source",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Readable local supported SS14 YAML or DMM map; exact decoder format checks"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_maps.py",
            "revision": null,
            "blob_sha": "695711acefb0127ebaef6a15a0d47720086d3cd5"
          }
        ],
        "notes": "Static schematic only, independent of native runtime map."
      },
      "maps.select": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Use fork-specific compiled map artifacts and map vote/boot fallback; native integration proof"
        ],
        "evidence": [
          {
            "url": "https://github.com/vgstation-coders/vgstation13/blob/8ddd9927d0fa31bb921ddac76673d0cb293141d9/tools/opendream_server/README.md",
            "revision": "8ddd9927d0fa31bb921ddac76673d0cb293141d9",
            "blob_sha": "cc0da8f773b48ceb715cd19e5b543b0368108c40"
          },
          {
            "url": "https://github.com/vgstation-coders/vgstation13/blob/8ddd9927d0fa31bb921ddac76673d0cb293141d9/tools/ci/opendream_map_test.py",
            "revision": "8ddd9927d0fa31bb921ddac76673d0cb293141d9",
            "blob_sha": "ae738d9fe11f9465074e96d9bdbe158c702330c9"
          }
        ],
        "notes": "Fork-specific OpenDream map rotation exists; no universal selection route."
      },
      "maps.live": {
        "state": "native-adapter-required",
        "availability": "unverified-runtime",
        "adapter": "dm-live",
        "protocols": [
          "station-console-live.v1"
        ],
        "requirements": [
          "Explicit DM source inclusion and native publisher call; compatible OpenDream implementation; actual profile data path; owner/PID/fresh snapshot proof"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/dm/station_console_live.dm",
            "revision": null,
            "blob_sha": "d38fe1fb6fd50db174b9616614c89d9f745325ff"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_live.py",
            "revision": null,
            "blob_sha": "b693fa37ed87315ff7d31b03fa2571dcb4730761"
          }
        ],
        "notes": "Cannot inject into precompiled DMB or directly claim live support."
      },
      "players.live": {
        "state": "native-adapter-required",
        "availability": "unverified-runtime",
        "adapter": "dm-live",
        "protocols": [
          "station-console-live.v1"
        ],
        "requirements": [
          "Explicit DM source integration; native exact PID; fresh owner-local snapshot; player movement verification"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/README.md",
            "revision": null,
            "blob_sha": "22fc9a1a21b50d1b877d5d66698b474900122fd6"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/adapters/dm/station_console_live.dm",
            "revision": null,
            "blob_sha": "d38fe1fb6fd50db174b9616614c89d9f745325ff"
          },
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_live.py",
            "revision": null,
            "blob_sha": "b693fa37ed87315ff7d31b03fa2571dcb4730761"
          }
        ],
        "notes": "Native source exporter is not universal or qualified."
      },
      "access.list": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "access.whitelist": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "access.blacklist": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "access.ban": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "round.status": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "round.start": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "round.end": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "round.restart": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "round.lobby_pause": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "players.kick": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "players.mute": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "players.respawn": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "admin.roles": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "admin.announce": {
        "state": "unverified",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [],
        "evidence": [],
        "notes": "No fork-specific native adapter or source evidence was established for this capability."
      },
      "settings.auth": {
        "state": "fork-specific",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Game-specific native authentication rules and client acceptance test"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "Generic adapter does not map game auth semantics."
      },
      "settings.persistence": {
        "state": "fork-specific",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Fork-specific save/data/SQL implementation"
        ],
        "evidence": [
          {
            "url": "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_capabilities.py",
            "revision": null,
            "blob_sha": "60c65ba8399268ea39e8c91e2d0151bde678066d"
          }
        ],
        "notes": "No universal persistent campaign support."
      },
      "settings.rotation": {
        "state": "native-reference-only",
        "availability": "unverified-runtime",
        "adapter": null,
        "protocols": [],
        "requirements": [
          "Exact native fork map-vote artifact layout and qualified runtime"
        ],
        "evidence": [
          {
            "url": "https://github.com/vgstation-coders/vgstation13/blob/8ddd9927d0fa31bb921ddac76673d0cb293141d9/tools/opendream_server/README.md",
            "revision": "8ddd9927d0fa31bb921ddac76673d0cb293141d9",
            "blob_sha": "cc0da8f773b48ceb715cd19e5b543b0368108c40"
          }
        ],
        "notes": "Native map voting and updates documented by fork; no automatic external execution."
      }
    }
  }
}''')
CAPABILITY_STATES = (
    "manager-source","native-adapter-source","native-adapter-required",
    "native-reference-only","fork-specific","unverified",
)

def fork_catalog(engine=None):
    """Known descriptors only; no implicit cross-fork compatibility."""
    if engine not in (None,"ss14","byond","opendream"):
        raise ValueError("Unknown engine.")
    return [copy.deepcopy(row) for row in FORK_DESCRIPTORS.values()
            if engine is None or row["engine"]==engine]

def get_fork_descriptor(fork_id,engine=None):
    """Exact fork identity required. Unknown or mismatched identity is rejected."""
    if not isinstance(fork_id,str) or fork_id not in FORK_DESCRIPTORS:
        raise ValueError("Unknown fork; native capabilities cannot be inferred.")
    row=FORK_DESCRIPTORS[fork_id]
    if engine is not None and row["engine"]!=engine:
        raise ValueError("Fork does not match selected engine.")
    return copy.deepcopy(row)

def get_feature(fork_id,feature_id,engine=None):
    row=get_fork_descriptor(fork_id,engine)
    if feature_id not in CAPABILITY_FEATURES:
        raise ValueError("Unknown capability.")
    return copy.deepcopy(row["capabilities"][feature_id])

def manifest():
    """Copy-isolated descriptor manifest; no runtime support claims."""
    return {"schema":"station-console-fork-capabilities.v1","schema_version":SCHEMA_VERSION,
            "features":copy.deepcopy(CAPABILITY_FEATURES),"forks":fork_catalog()}
