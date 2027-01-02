"""Verified station operations reference, not a console or shell dispatcher.

Supported means a typed manager/native-adapter source path exists; it does not
prove that a chosen installed build contains the adapter or passed native tests.
Documented-only rows MUST remain non-executable until a dedicated typed handler
is implemented. Native command labels are references, never interpolated commands.
"""
import copy
import json

SCHEMA_VERSION = 1
COMMANDS = json.loads(r'''[
  {
    "id": "instance_status",
    "label": "Instance status",
    "description": "Observe managed processes, player counts when supplied by native status, and runtime monitoring.",
    "engine": "all",
    "category": "diagnostics",
    "kind": "read-only",
    "parameters": {
      "type": "object",
      "properties": {},
      "required": [],
      "additionalProperties": false
    },
    "native_command": null,
    "evidence": [
      "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
      "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_runtime_ops.py"
    ],
    "native_api": null,
    "supported": true,
    "typed_operation": "snapshot",
    "requires": "Selected locally managed instance.",
    "availability": "manager-wired",
    "operation": "snapshot"
  },
  {
    "id": "instance_start",
    "label": "Start server",
    "description": "Launch the selected installed server using its typed startup profile.",
    "engine": "all",
    "category": "maintenance",
    "kind": "mutation",
    "parameters": {
      "type": "object",
      "properties": {
        "key": {
          "type": "string",
          "description": "Saved profile identifier",
          "maxLength": 128
        }
      },
      "required": [
        "key"
      ],
      "additionalProperties": false
    },
    "native_command": null,
    "evidence": [
      "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py"
    ],
    "native_api": null,
    "supported": true,
    "typed_operation": "start",
    "requires": "Selected locally managed instance.",
    "availability": "manager-wired",
    "operation": "start"
  },
  {
    "id": "instance_stop",
    "label": "Stop server",
    "description": "Stop the selected managed game process; not an in-game round-end operation.",
    "engine": "all",
    "category": "maintenance",
    "kind": "mutation",
    "parameters": {
      "type": "object",
      "properties": {
        "key": {
          "type": "string",
          "description": "Saved profile identifier",
          "maxLength": 128
        }
      },
      "required": [
        "key"
      ],
      "additionalProperties": false
    },
    "native_command": null,
    "evidence": [
      "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py"
    ],
    "native_api": null,
    "supported": true,
    "typed_operation": "stop",
    "requires": "Selected locally managed instance.",
    "availability": "manager-wired",
    "operation": "stop"
  },
  {
    "id": "instance_restart",
    "label": "Restart server process",
    "description": "Stop then launch the selected managed instance; not an in-game restart-round command.",
    "engine": "all",
    "category": "maintenance",
    "kind": "mutation",
    "parameters": {
      "type": "object",
      "properties": {
        "key": {
          "type": "string",
          "description": "Saved profile identifier",
          "maxLength": 128
        }
      },
      "required": [
        "key"
      ],
      "additionalProperties": false
    },
    "native_command": null,
    "evidence": [
      "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py"
    ],
    "native_api": null,
    "supported": true,
    "typed_operation": "restart",
    "requires": "Selected locally managed instance.",
    "availability": "manager-wired",
    "operation": "restart"
  },
  {
    "id": "instance_logs",
    "label": "View server logs",
    "description": "Read current selected instance's local log.",
    "engine": "all",
    "category": "diagnostics",
    "kind": "read-only",
    "parameters": {
      "type": "object",
      "properties": {
        "key": {
          "type": "string",
          "description": "Saved profile identifier",
          "maxLength": 128
        }
      },
      "required": [
        "key"
      ],
      "additionalProperties": false
    },
    "native_command": null,
    "evidence": [
      "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py"
    ],
    "native_api": null,
    "supported": true,
    "typed_operation": "logs",
    "requires": "Selected locally managed instance.",
    "availability": "manager-wired",
    "operation": "logs"
  },
  {
    "id": "engine_status",
    "label": "Engine availability",
    "description": "Inspect installed SS14, BYOND and OpenDream tools and supported runtime paths.",
    "engine": "all",
    "category": "diagnostics",
    "kind": "read-only",
    "parameters": {
      "type": "object",
      "properties": {},
      "required": [],
      "additionalProperties": false
    },
    "native_command": null,
    "evidence": [
      "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py"
    ],
    "native_api": null,
    "supported": true,
    "typed_operation": "engine_status",
    "requires": "Selected locally managed instance.",
    "availability": "manager-wired",
    "operation": "engine_status"
  },
  {
    "id": "instance_profile",
    "label": "Configure startup",
    "description": "Save validated instance startup settings while the process is stopped. No arbitrary console argument dispatch.",
    "engine": "all",
    "category": "settings",
    "kind": "mutation",
    "parameters": {
      "type": "object",
      "properties": {
        "key": {
          "type": "string",
          "description": "Saved profile identifier",
          "maxLength": 128
        },
        "profile": {
          "type": "object",
          "description": "Validated startup settings"
        }
      },
      "required": [
        "key",
        "profile"
      ],
      "additionalProperties": false
    },
    "native_command": null,
    "evidence": [
      "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py"
    ],
    "native_api": null,
    "supported": true,
    "typed_operation": "save",
    "requires": "Selected locally managed instance.",
    "availability": "manager-wired",
    "operation": "save"
  },
  {
    "id": "map_catalog",
    "label": "Browse installed maps",
    "description": "Inspect installed map files and selectable native game map prototypes; DMM preview is not a universal map selector.",
    "engine": "all",
    "category": "maps",
    "kind": "read-only",
    "parameters": {
      "type": "object",
      "properties": {
        "profile": {
          "type": "object",
          "description": "Saved startup profile; validated by manager"
        }
      },
      "required": [
        "profile"
      ],
      "additionalProperties": false
    },
    "native_command": null,
    "evidence": [
      "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
      "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_maps.py"
    ],
    "native_api": null,
    "supported": true,
    "typed_operation": "map_catalog",
    "requires": "Selected locally managed instance.",
    "availability": "manager-wired",
    "operation": "map_catalog"
  },
  {
    "id": "map_preview",
    "label": "Preview installed map",
    "description": "Read a selected local map's schematic without starting or changing a game instance.",
    "engine": "all",
    "category": "maps",
    "kind": "read-only",
    "parameters": {
      "type": "object",
      "properties": {
        "profile": {
          "type": "object"
        },
        "map_id": {
          "type": "string",
          "description": "Exact catalogue ID",
          "maxLength": 4096
        }
      },
      "required": [
        "profile",
        "map_id"
      ],
      "additionalProperties": false
    },
    "native_command": null,
    "evidence": [
      "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
      "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_maps.py"
    ],
    "native_api": null,
    "supported": true,
    "typed_operation": "map_preview",
    "requires": "Selected locally managed instance.",
    "availability": "manager-wired",
    "operation": "map_preview"
  },
  {
    "id": "map_live",
    "label": "Live maps and players",
    "description": "Read fresh native map/player snapshots where a supported telemetry adapter is present. Does not make raw IP/HWID available.",
    "engine": "ss14",
    "category": "maps",
    "kind": "read-only",
    "parameters": {
      "type": "object",
      "properties": {
        "key": {
          "type": "string",
          "description": "Saved profile identifier",
          "maxLength": 128
        }
      },
      "required": [
        "key"
      ],
      "additionalProperties": false
    },
    "native_command": null,
    "evidence": [
      "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
      "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_live.py"
    ],
    "native_api": null,
    "supported": true,
    "typed_operation": "live_map",
    "requires": "Selected locally managed instance.",
    "availability": "manager-wired",
    "operation": "live_map"
  },
  {
    "id": "instance_build",
    "label": "Build game source",
    "description": "Compile an already installed source profile using its corresponding engine, rather than executing arbitrary shell commands.",
    "engine": "all",
    "category": "maintenance",
    "kind": "mutation",
    "parameters": {
      "type": "object",
      "properties": {
        "key": {
          "type": "string",
          "description": "Saved profile identifier",
          "maxLength": 128
        }
      },
      "required": [
        "key"
      ],
      "additionalProperties": false
    },
    "native_command": null,
    "evidence": [
      "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py"
    ],
    "native_api": null,
    "supported": true,
    "typed_operation": "build",
    "requires": "Selected locally managed instance.",
    "availability": "manager-wired",
    "operation": "build"
  },
  {
    "id": "instance_cleanup",
    "label": "Clean obsolete development builds",
    "description": "Use the manager's bounded cleanup policy. Current/referenced releases and saves are preserved.",
    "engine": "all",
    "category": "maintenance",
    "kind": "mutation",
    "parameters": {
      "type": "object",
      "properties": {},
      "required": [],
      "additionalProperties": false
    },
    "native_command": null,
    "evidence": [
      "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
      "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_runtime_ops.py"
    ],
    "native_api": null,
    "supported": true,
    "typed_operation": "cleanup",
    "requires": "Selected locally managed instance.",
    "availability": "manager-wired",
    "operation": "cleanup"
  },
  {
    "id": "runtime_discover",
    "label": "Discover local runtimes",
    "description": "Find existing local runtime installations and usable profiles.",
    "engine": "all",
    "category": "maintenance",
    "kind": "read-only",
    "parameters": {
      "type": "object",
      "properties": {},
      "required": [],
      "additionalProperties": false
    },
    "native_command": null,
    "evidence": [
      "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py"
    ],
    "native_api": null,
    "supported": true,
    "typed_operation": "discover",
    "requires": "Selected locally managed instance.",
    "availability": "manager-wired",
    "operation": "discover"
  },
  {
    "id": "runtime_acquire",
    "label": "Acquire selected published build",
    "description": "Fetch a verified source or packaged server choice through the acquisition catalogue; never execute downloaded code during acquisition.",
    "engine": "all",
    "category": "maintenance",
    "kind": "mutation",
    "parameters": {
      "type": "object",
      "properties": {
        "project_id": {
          "type": "string",
          "description": "Catalogue project ID",
          "maxLength": 128
        },
        "choice_id": {
          "type": "string",
          "description": "Verified acquisition choice ID",
          "maxLength": 128
        }
      },
      "required": [
        "project_id",
        "choice_id"
      ],
      "additionalProperties": false
    },
    "native_command": null,
    "evidence": [
      "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/__main__.py",
      "https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/software/station-operations-console/src/station_acquisition.py"
    ],
    "native_api": null,
    "supported": true,
    "typed_operation": "acquire",
    "requires": "Selected locally managed instance.",
    "availability": "manager-wired",
    "operation": "acquire"
  },
  {
    "id": "access_list",
    "label": "List access records",
    "description": "Paginated actual whitelist/manual blacklist and server bans, optionally scoped to exact account. Manual blacklist membership is conditional under native connection policy.",
    "engine": "ss14",
    "category": "moderation",
    "kind": "read-only",
    "parameters": {
      "type": "object",
      "properties": {
        "target": {
          "type": [
            "string",
            "null"
          ],
          "description": "Account name or UUID; null means global catalogue",
          "maxLength": 128
        },
        "whitelist_offset": {
          "type": "integer",
          "description": "Whitelist page offset",
          "minimum": 0,
          "maximum": 1000000
        },
        "blacklist_offset": {
          "type": "integer",
          "description": "Manual blacklist page offset",
          "minimum": 0,
          "maximum": 1000000
        },
        "ban_offset": {
          "type": "integer",
          "description": "Server ban page offset",
          "minimum": 0,
          "maximum": 1000000
        },
        "limit": {
          "type": "integer",
          "description": "Rows per list",
          "minimum": 1,
          "maximum": 256
        }
      },
      "required": [],
      "additionalProperties": false
    },
    "native_command": null,
    "evidence": [
      "https://github.com/michaelchessall/SS14-Persistence/blob/3dae72ba0a83256ee10097a3070ea09d5e63e9b9/Content.Server/Database/ServerDbManager.cs"
    ],
    "native_api": "Typed EF list projections",
    "supported": true,
    "typed_operation": "access:list",
    "requires": "Requires the opt-in owner-local Linux Aster Reach native access adapter in the running build; availability is checked at runtime. Source implementation is not native qualification.",
    "availability": "native-adapter-source",
    "operation": "access:list"
  },
  {
    "id": "whitelist_add",
    "label": "Add whitelist account",
    "description": "Add exact account membership and reconcile native whitelist cache.",
    "engine": "ss14",
    "category": "moderation",
    "kind": "mutation",
    "parameters": {
      "type": "object",
      "properties": {
        "target": {
          "type": "string",
          "description": "Exact account name or UUID",
          "maxLength": 128
        }
      },
      "required": [
        "target"
      ],
      "additionalProperties": false
    },
    "native_command": "whitelistadd",
    "evidence": [
      "https://github.com/michaelchessall/SS14-Persistence/blob/3dae72ba0a83256ee10097a3070ea09d5e63e9b9/Content.Server/Whitelist/WhitelistCommands.cs"
    ],
    "native_api": "WhitelistManager",
    "supported": true,
    "typed_operation": "access:whitelist_add",
    "requires": "Requires the opt-in owner-local Linux Aster Reach native access adapter in the running build; availability is checked at runtime. Source implementation is not native qualification.",
    "availability": "native-adapter-source",
    "operation": "access:whitelist_add"
  },
  {
    "id": "whitelist_remove",
    "label": "Remove whitelist account",
    "description": "Remove exact account membership; this does not automatically disconnect all existing players.",
    "engine": "ss14",
    "category": "moderation",
    "kind": "mutation",
    "parameters": {
      "type": "object",
      "properties": {
        "target": {
          "type": "string",
          "description": "Exact account name or UUID",
          "maxLength": 128
        }
      },
      "required": [
        "target"
      ],
      "additionalProperties": false
    },
    "native_command": "whitelistremove",
    "evidence": [
      "https://github.com/michaelchessall/SS14-Persistence/blob/3dae72ba0a83256ee10097a3070ea09d5e63e9b9/Content.Server/Whitelist/WhitelistCommands.cs"
    ],
    "native_api": "WhitelistManager",
    "supported": true,
    "typed_operation": "access:whitelist_remove",
    "requires": "Requires the opt-in owner-local Linux Aster Reach native access adapter in the running build; availability is checked at runtime. Source implementation is not native qualification.",
    "availability": "native-adapter-source",
    "operation": "access:whitelist_remove"
  },
  {
    "id": "blacklist_add",
    "label": "Add manual blacklist entry",
    "description": "Add native manual blacklist membership; this is distinct from a server ban and applies under configured whitelist policy.",
    "engine": "ss14",
    "category": "moderation",
    "kind": "mutation",
    "parameters": {
      "type": "object",
      "properties": {
        "target": {
          "type": "string",
          "description": "Exact account name or UUID",
          "maxLength": 128
        }
      },
      "required": [
        "target"
      ],
      "additionalProperties": false
    },
    "native_command": "blacklistadd",
    "evidence": [
      "https://github.com/michaelchessall/SS14-Persistence/blob/3dae72ba0a83256ee10097a3070ea09d5e63e9b9/Content.Server/Connection/Whitelist/BlacklistCommands.cs"
    ],
    "native_api": "IServerDbManager.AddToBlacklistAsync",
    "supported": true,
    "typed_operation": "access:blacklist_add",
    "requires": "Requires the opt-in owner-local Linux Aster Reach native access adapter in the running build; availability is checked at runtime. Source implementation is not native qualification.",
    "availability": "native-adapter-source",
    "operation": "access:blacklist_add"
  },
  {
    "id": "blacklist_remove",
    "label": "Remove manual blacklist entry",
    "description": "Remove native manual blacklist membership without changing unrelated ban records.",
    "engine": "ss14",
    "category": "moderation",
    "kind": "mutation",
    "parameters": {
      "type": "object",
      "properties": {
        "target": {
          "type": "string",
          "description": "Exact account name or UUID",
          "maxLength": 128
        }
      },
      "required": [
        "target"
      ],
      "additionalProperties": false
    },
    "native_command": "blacklistremove",
    "evidence": [
      "https://github.com/michaelchessall/SS14-Persistence/blob/3dae72ba0a83256ee10097a3070ea09d5e63e9b9/Content.Server/Connection/Whitelist/BlacklistCommands.cs"
    ],
    "native_api": "IServerDbManager.RemoveFromBlacklistAsync",
    "supported": true,
    "typed_operation": "access:blacklist_remove",
    "requires": "Requires the opt-in owner-local Linux Aster Reach native access adapter in the running build; availability is checked at runtime. Source implementation is not native qualification.",
    "availability": "native-adapter-source",
    "operation": "access:blacklist_remove"
  },
  {
    "id": "server_ban",
    "label": "Ban account",
    "description": "Native account-level ban with reason, optional expiry, native insertion and validated readback. No address or hardware ban selectors.",
    "engine": "ss14",
    "category": "moderation",
    "kind": "mutation",
    "parameters": {
      "type": "object",
      "properties": {
        "target": {
          "type": "string",
          "description": "Account name or UUID",
          "maxLength": 128
        },
        "reason": {
          "type": "string",
          "description": "Reason",
          "maxLength": 512
        },
        "duration_minutes": {
          "type": [
            "integer",
            "null"
          ],
          "description": "Minutes; null permanent",
          "minimum": 1,
          "maximum": 525600
        }
      },
      "required": [
        "target",
        "reason"
      ],
      "additionalProperties": false
    },
    "native_command": "ban",
    "evidence": [
      "https://github.com/michaelchessall/SS14-Persistence/blob/3dae72ba0a83256ee10097a3070ea09d5e63e9b9/Content.Server/Administration/Commands/BanCommand.cs"
    ],
    "native_api": "IBanManager",
    "supported": true,
    "typed_operation": "access:ban",
    "requires": "Requires the opt-in owner-local Linux Aster Reach native access adapter in the running build; availability is checked at runtime. Source implementation is not native qualification.",
    "availability": "native-adapter-source",
    "operation": "access:ban"
  },
  {
    "id": "server_unban",
    "label": "Pardon server ban",
    "description": "Pardon one exact native server-ban record by its numeric ID; history remains.",
    "engine": "ss14",
    "category": "moderation",
    "kind": "mutation",
    "parameters": {
      "type": "object",
      "properties": {
        "target": {
          "type": "string",
          "description": "Native positive integer ban ID",
          "maxLength": 12
        }
      },
      "required": [
        "target"
      ],
      "additionalProperties": false
    },
    "native_command": "pardon",
    "evidence": [
      "https://github.com/michaelchessall/SS14-Persistence/blob/3dae72ba0a83256ee10097a3070ea09d5e63e9b9/Content.Server/Administration/Commands/PardonCommand.cs"
    ],
    "native_api": "IServerDbManager.AddUnbanAsync",
    "supported": true,
    "typed_operation": "access:unban",
    "requires": "Requires the opt-in owner-local Linux Aster Reach native access adapter in the running build; availability is checked at runtime. Source implementation is not native qualification.",
    "availability": "native-adapter-source",
    "operation": "access:unban"
  },
  {
    "id": "whitelist_enable",
    "label": "Enable whitelist (runtime)",
    "description": "Enable native whitelist CVar for current process; does not save unrelated configuration or promise universal deny.",
    "engine": "ss14",
    "category": "moderation",
    "kind": "mutation",
    "parameters": {
      "type": "object",
      "properties": {},
      "required": [],
      "additionalProperties": false
    },
    "native_command": null,
    "evidence": [
      "https://github.com/michaelchessall/SS14-Persistence/blob/3dae72ba0a83256ee10097a3070ea09d5e63e9b9/Content.Server/Whitelist/WhitelistCommands.cs"
    ],
    "native_api": "IConfigurationManager.SetCVar(CCVars.WhitelistEnabled)",
    "supported": true,
    "typed_operation": "access:whitelist_enable",
    "requires": "Requires the opt-in owner-local Linux Aster Reach native access adapter in the running build; availability is checked at runtime. Source implementation is not native qualification.",
    "availability": "native-adapter-source",
    "operation": "access:whitelist_enable"
  },
  {
    "id": "whitelist_disable",
    "label": "Disable whitelist (runtime)",
    "description": "Disable native whitelist CVar in current process only. Existing access records remain intact.",
    "engine": "ss14",
    "category": "moderation",
    "kind": "mutation",
    "parameters": {
      "type": "object",
      "properties": {},
      "required": [],
      "additionalProperties": false
    },
    "native_command": null,
    "evidence": [
      "https://github.com/michaelchessall/SS14-Persistence/blob/3dae72ba0a83256ee10097a3070ea09d5e63e9b9/Content.Server/Whitelist/WhitelistCommands.cs"
    ],
    "native_api": "IConfigurationManager.SetCVar(CCVars.WhitelistEnabled)",
    "supported": true,
    "typed_operation": "access:whitelist_disable",
    "requires": "Requires the opt-in owner-local Linux Aster Reach native access adapter in the running build; availability is checked at runtime. Source implementation is not native qualification.",
    "availability": "native-adapter-source",
    "operation": "access:whitelist_disable"
  },
  {
    "id": "round_start",
    "label": "Start game round",
    "description": "From the pre-round lobby only; invokes native GameTicker.StartRound.",
    "engine": "ss14",
    "category": "round",
    "kind": "mutation",
    "parameters": {
      "type": "object",
      "properties": {},
      "required": [],
      "additionalProperties": false
    },
    "native_command": "startround",
    "evidence": [
      "https://github.com/michaelchessall/SS14-Persistence/blob/3dae72ba0a83256ee10097a3070ea09d5e63e9b9/Content.Server/GameTicking/Commands/StartRoundCommand.cs"
    ],
    "native_api": "GameTicker.StartRound",
    "supported": false,
    "typed_operation": null,
    "requires": "Native game admin authority; no manager dispatch exists.",
    "availability": "documented-only",
    "operation": null
  },
  {
    "id": "round_end",
    "label": "End game round",
    "description": "End an active game round through native game lifecycle. Aster Reach continuity gates require separate work.",
    "engine": "ss14",
    "category": "round",
    "kind": "mutation",
    "parameters": {
      "type": "object",
      "properties": {},
      "required": [],
      "additionalProperties": false
    },
    "native_command": "endround",
    "evidence": [
      "https://github.com/michaelchessall/SS14-Persistence/blob/3dae72ba0a83256ee10097a3070ea09d5e63e9b9/Content.Server/GameTicking/Commands/EndRoundCommand.cs"
    ],
    "native_api": "GameTicker.EndRound",
    "supported": false,
    "typed_operation": null,
    "requires": "Native game admin authority; no manager dispatch exists.",
    "availability": "documented-only",
    "operation": null
  },
  {
    "id": "round_restart_normal",
    "label": "Restart round normally",
    "description": "Ends an active round through RoundEndSystem; unlike restarting the server process.",
    "engine": "ss14",
    "category": "round",
    "kind": "mutation",
    "parameters": {
      "type": "object",
      "properties": {},
      "required": [],
      "additionalProperties": false
    },
    "native_command": "restartround",
    "evidence": [
      "https://github.com/michaelchessall/SS14-Persistence/blob/3dae72ba0a83256ee10097a3070ea09d5e63e9b9/Content.Server/GameTicking/Commands/RestartRoundCommand.cs"
    ],
    "native_api": "RoundEndSystem.EndRound",
    "supported": false,
    "typed_operation": null,
    "requires": "Native game admin authority; no manager dispatch exists.",
    "availability": "documented-only",
    "operation": null
  },
  {
    "id": "round_restart_now",
    "label": "Restart round immediately",
    "description": "Invokes native GameTicker.RestartRound; may override normal round-end flow, so not enabled in the manager.",
    "engine": "ss14",
    "category": "round",
    "kind": "mutation",
    "parameters": {
      "type": "object",
      "properties": {},
      "required": [],
      "additionalProperties": false
    },
    "native_command": "restartroundnow",
    "evidence": [
      "https://github.com/michaelchessall/SS14-Persistence/blob/3dae72ba0a83256ee10097a3070ea09d5e63e9b9/Content.Server/GameTicking/Commands/RestartRoundCommand.cs"
    ],
    "native_api": "GameTicker.RestartRound",
    "supported": false,
    "typed_operation": null,
    "requires": "Native game admin authority; no manager dispatch exists.",
    "availability": "documented-only",
    "operation": null
  },
  {
    "id": "round_delay",
    "label": "Modify lobby start delay",
    "description": "Native pre-round delay adjustment; game command also supports pause/resume with no arguments.",
    "engine": "ss14",
    "category": "round",
    "kind": "mutation",
    "parameters": {
      "type": "object",
      "properties": {
        "seconds": {
          "type": "integer",
          "description": "Signed non-zero delay adjustment in seconds",
          "minimum": -86400,
          "maximum": 86400,
          "not": {
            "const": 0
          }
        }
      },
      "required": [
        "seconds"
      ],
      "additionalProperties": false
    },
    "native_command": "delaystart",
    "evidence": [
      "https://github.com/michaelchessall/SS14-Persistence/blob/3dae72ba0a83256ee10097a3070ea09d5e63e9b9/Content.Server/GameTicking/Commands/DelayStartCommand.cs"
    ],
    "native_api": null,
    "supported": false,
    "typed_operation": null,
    "requires": "Native game admin authority; no manager dispatch exists.",
    "availability": "documented-only",
    "operation": null
  },
  {
    "id": "round_force_preset",
    "label": "Choose next round preset",
    "description": "Select a valid prototype preset in pre-round lobby.",
    "engine": "ss14",
    "category": "round",
    "kind": "mutation",
    "parameters": {
      "type": "object",
      "properties": {
        "preset": {
          "type": "string",
          "description": "GamePreset prototype ID",
          "maxLength": 128
        }
      },
      "required": [
        "preset"
      ],
      "additionalProperties": false
    },
    "native_command": "forcepreset",
    "evidence": [
      "https://github.com/michaelchessall/SS14-Persistence/blob/3dae72ba0a83256ee10097a3070ea09d5e63e9b9/Content.Server/GameTicking/Commands/ForcePresetCommand.cs"
    ],
    "native_api": null,
    "supported": false,
    "typed_operation": null,
    "requires": "Native game admin authority; no manager dispatch exists.",
    "availability": "documented-only",
    "operation": null
  },
  {
    "id": "round_set_preset",
    "label": "Set preset rotation",
    "description": "Set a native game preset for an optional number of rounds and optional decoy prototype.",
    "engine": "ss14",
    "category": "round",
    "kind": "mutation",
    "parameters": {
      "type": "object",
      "properties": {
        "preset": {
          "type": "string",
          "description": "GamePreset ID",
          "maxLength": 128
        },
        "rounds": {
          "type": "integer",
          "description": "Optional number of rounds",
          "minimum": -1,
          "maximum": 10000
        },
        "decoy": {
          "type": "string",
          "description": "Optional decoy GamePreset ID",
          "maxLength": 128
        }
      },
      "required": [
        "preset"
      ],
      "additionalProperties": false
    },
    "native_command": "setgamepreset",
    "evidence": [
      "https://github.com/michaelchessall/SS14-Persistence/blob/3dae72ba0a83256ee10097a3070ea09d5e63e9b9/Content.Server/GameTicking/Commands/SetGamePresetCommand.cs"
    ],
    "native_api": null,
    "supported": false,
    "typed_operation": null,
    "requires": "Native game admin authority; no manager dispatch exists.",
    "availability": "documented-only",
    "operation": null
  },
  {
    "id": "round_latejoin",
    "label": "Set late-join restriction",
    "description": "Enable or disable disallowing late joins through native game state.",
    "engine": "ss14",
    "category": "round",
    "kind": "mutation",
    "parameters": {
      "type": "object",
      "properties": {
        "disallow": {
          "type": "boolean",
          "description": "Disallow late join"
        }
      },
      "required": [
        "disallow"
      ],
      "additionalProperties": false
    },
    "native_command": "toggledisallowlatejoin",
    "evidence": [
      "https://github.com/michaelchessall/SS14-Persistence/blob/3dae72ba0a83256ee10097a3070ea09d5e63e9b9/Content.Server/GameTicking/Commands/ToggleDisallowLateJoinCommand.cs"
    ],
    "native_api": null,
    "supported": false,
    "typed_operation": null,
    "requires": "Native game admin authority; no manager dispatch exists.",
    "availability": "documented-only",
    "operation": null
  },
  {
    "id": "round_ready_all",
    "label": "Set all ready states",
    "description": "Set crew ready state in bulk via native admin command.",
    "engine": "ss14",
    "category": "round",
    "kind": "mutation",
    "parameters": {
      "type": "object",
      "properties": {
        "ready": {
          "type": "boolean",
          "description": "Ready state"
        }
      },
      "required": [
        "ready"
      ],
      "additionalProperties": false
    },
    "native_command": "readyall",
    "evidence": [
      "https://github.com/michaelchessall/SS14-Persistence/blob/3dae72ba0a83256ee10097a3070ea09d5e63e9b9/Content.Server/Administration/Commands/ReadyAllCommand.cs"
    ],
    "native_api": null,
    "supported": false,
    "typed_operation": null,
    "requires": "Native game admin authority; no manager dispatch exists.",
    "availability": "documented-only",
    "operation": null
  },
  {
    "id": "native_map_select",
    "label": "Force next map (native)",
    "description": "Set game.map to a native known gameMap prototype; distinct from loading a file into a running map.",
    "engine": "ss14",
    "category": "maps",
    "kind": "mutation",
    "parameters": {
      "type": "object",
      "properties": {
        "map_id": {
          "type": "string",
          "description": "Native gameMap prototype ID; empty clears preference",
          "maxLength": 128
        }
      },
      "required": [
        "map_id"
      ],
      "additionalProperties": false
    },
    "native_command": "forcemap",
    "evidence": [
      "https://github.com/michaelchessall/SS14-Persistence/blob/3dae72ba0a83256ee10097a3070ea09d5e63e9b9/Content.Server/GameTicking/Commands/ForceMapCommand.cs"
    ],
    "native_api": "IConfigurationManager.SetCVar(CCVars.GameMap)",
    "supported": false,
    "typed_operation": null,
    "requires": "Native game admin authority; no manager dispatch exists.",
    "availability": "documented-only",
    "operation": null
  },
  {
    "id": "native_map_list",
    "label": "List game-map prototypes",
    "description": "List currently loaded native gameMap prototype IDs and names.",
    "engine": "ss14",
    "category": "maps",
    "kind": "read-only",
    "parameters": {
      "type": "object",
      "properties": {},
      "required": [],
      "additionalProperties": false
    },
    "native_command": "listgamemaps",
    "evidence": [
      "https://github.com/michaelchessall/SS14-Persistence/blob/3dae72ba0a83256ee10097a3070ea09d5e63e9b9/Content.Server/Administration/Commands/LoadGameMapCommand.cs"
    ],
    "native_api": "IPrototypeManager.EnumeratePrototypes",
    "supported": false,
    "typed_operation": null,
    "requires": "Native game admin authority; no manager dispatch exists.",
    "availability": "documented-only",
    "operation": null
  },
  {
    "id": "native_map_load",
    "label": "Load game-map prototype",
    "description": "Load or merge a native prototype onto a chosen map. Not executable in the manager; can alter live campaign state.",
    "engine": "ss14",
    "category": "maps",
    "kind": "mutation",
    "parameters": {
      "type": "object",
      "properties": {
        "map_id": {
          "type": "integer",
          "description": "Map ID",
          "minimum": 1,
          "maximum": 1000000
        },
        "prototype": {
          "type": "string",
          "description": "gameMap prototype ID",
          "maxLength": 128
        }
      },
      "required": [
        "map_id",
        "prototype"
      ],
      "additionalProperties": false
    },
    "native_command": "loadgamemap",
    "evidence": [
      "https://github.com/michaelchessall/SS14-Persistence/blob/3dae72ba0a83256ee10097a3070ea09d5e63e9b9/Content.Server/Administration/Commands/LoadGameMapCommand.cs"
    ],
    "native_api": null,
    "supported": false,
    "typed_operation": null,
    "requires": "Native game admin authority; no manager dispatch exists.",
    "availability": "documented-only",
    "operation": null
  },
  {
    "id": "native_map_save",
    "label": "Save native map",
    "description": "Serialize a selected map into server user data; initialized map save requires native explicit force. No arbitrary path route enabled.",
    "engine": "ss14",
    "category": "maps",
    "kind": "mutation",
    "parameters": {
      "type": "object",
      "properties": {
        "map_id": {
          "type": "integer",
          "description": "Native map ID",
          "minimum": 1,
          "maximum": 1000000
        },
        "filename": {
          "type": "string",
          "description": "Server-relative user-data filename",
          "maxLength": 240
        }
      },
      "required": [
        "map_id",
        "filename"
      ],
      "additionalProperties": false
    },
    "native_command": "savemap",
    "evidence": [
      "https://github.com/space-wizards/RobustToolbox/blob/e8d102ecf967dfa423473c0d8542eb1d86d2a797/Robust.Server/Console/Commands/MapCommands.cs"
    ],
    "native_api": null,
    "supported": false,
    "typed_operation": null,
    "requires": "Native game admin authority; no manager dispatch exists.",
    "availability": "documented-only",
    "operation": null
  },
  {
    "id": "native_grid_save",
    "label": "Save native grid",
    "description": "Serialize a selected grid into server user data; not a campaign backup by itself.",
    "engine": "ss14",
    "category": "maps",
    "kind": "mutation",
    "parameters": {
      "type": "object",
      "properties": {
        "grid_id": {
          "type": "string",
          "description": "Native network entity ID",
          "maxLength": 128
        },
        "filename": {
          "type": "string",
          "description": "Server-relative user-data filename",
          "maxLength": 240
        }
      },
      "required": [
        "grid_id",
        "filename"
      ],
      "additionalProperties": false
    },
    "native_command": "savegrid",
    "evidence": [
      "https://github.com/space-wizards/RobustToolbox/blob/e8d102ecf967dfa423473c0d8542eb1d86d2a797/Robust.Server/Console/Commands/MapCommands.cs"
    ],
    "native_api": null,
    "supported": false,
    "typed_operation": null,
    "requires": "Native game admin authority; no manager dispatch exists.",
    "availability": "documented-only",
    "operation": null
  },
  {
    "id": "native_maps",
    "label": "List loaded maps",
    "description": "List native loaded map IDs.",
    "engine": "ss14",
    "category": "maps",
    "kind": "read-only",
    "parameters": {
      "type": "object",
      "properties": {},
      "required": [],
      "additionalProperties": false
    },
    "native_command": "lsmap",
    "evidence": [
      "https://github.com/space-wizards/RobustToolbox/blob/e8d102ecf967dfa423473c0d8542eb1d86d2a797/Robust.Shared/Console/Commands/MapCommands.cs"
    ],
    "native_api": null,
    "supported": false,
    "typed_operation": null,
    "requires": "Native game admin authority; no manager dispatch exists.",
    "availability": "documented-only",
    "operation": null
  },
  {
    "id": "native_grids",
    "label": "List loaded grids",
    "description": "List native loaded grid identities.",
    "engine": "ss14",
    "category": "maps",
    "kind": "read-only",
    "parameters": {
      "type": "object",
      "properties": {},
      "required": [],
      "additionalProperties": false
    },
    "native_command": "lsgrid",
    "evidence": [
      "https://github.com/space-wizards/RobustToolbox/blob/e8d102ecf967dfa423473c0d8542eb1d86d2a797/Robust.Shared/Console/Commands/MapCommands.cs"
    ],
    "native_api": null,
    "supported": false,
    "typed_operation": null,
    "requires": "Native game admin authority; no manager dispatch exists.",
    "availability": "documented-only",
    "operation": null
  },
  {
    "id": "native_player_list",
    "label": "Native player diagnostics",
    "description": "Native listplayers command includes connection details; not exposed through manager. Prefer privacy-safe live player telemetry.",
    "engine": "ss14",
    "category": "players",
    "kind": "read-only",
    "parameters": {
      "type": "object",
      "properties": {},
      "required": [],
      "additionalProperties": false
    },
    "native_command": "listplayers",
    "evidence": [
      "https://github.com/space-wizards/RobustToolbox/blob/e8d102ecf967dfa423473c0d8542eb1d86d2a797/Robust.Server/Console/Commands/PlayerCommands.cs"
    ],
    "native_api": null,
    "supported": false,
    "typed_operation": null,
    "requires": "Native game admin authority; no manager dispatch exists.",
    "availability": "documented-only",
    "operation": null
  },
  {
    "id": "native_kick",
    "label": "Kick connected player",
    "description": "Disconnect exact connected username. No typed bridge currently exists; not a ban.",
    "engine": "ss14",
    "category": "moderation",
    "kind": "mutation",
    "parameters": {
      "type": "object",
      "properties": {
        "target": {
          "type": "string",
          "description": "Connected player name",
          "maxLength": 128
        },
        "reason": {
          "type": "string",
          "description": "Optional kick reason",
          "maxLength": 512
        }
      },
      "required": [
        "target"
      ],
      "additionalProperties": false
    },
    "native_command": "kick",
    "evidence": [
      "https://github.com/space-wizards/RobustToolbox/blob/e8d102ecf967dfa423473c0d8542eb1d86d2a797/Robust.Server/Console/Commands/PlayerCommands.cs"
    ],
    "native_api": null,
    "supported": false,
    "typed_operation": null,
    "requires": "Native game admin authority; no manager dispatch exists.",
    "availability": "documented-only",
    "operation": null
  },
  {
    "id": "native_admin_who",
    "label": "List connected administrators",
    "description": "Inspect active native administrators.",
    "engine": "ss14",
    "category": "players",
    "kind": "read-only",
    "parameters": {
      "type": "object",
      "properties": {},
      "required": [],
      "additionalProperties": false
    },
    "native_command": "adminwho",
    "evidence": [
      "https://github.com/michaelchessall/SS14-Persistence/blob/3dae72ba0a83256ee10097a3070ea09d5e63e9b9/Content.Server/Administration/Commands/AdminWhoCommand.cs"
    ],
    "native_api": null,
    "supported": false,
    "typed_operation": null,
    "requires": "Native game admin authority; no manager dispatch exists.",
    "availability": "documented-only",
    "operation": null
  },
  {
    "id": "native_player_panel",
    "label": "Open native player panel",
    "description": "Client-side admin UI for a target; requires in-game admin session.",
    "engine": "ss14",
    "category": "players",
    "kind": "read-only",
    "parameters": {
      "type": "object",
      "properties": {
        "target": {
          "type": "string",
          "description": "Exact account name or UUID",
          "maxLength": 128
        }
      },
      "required": [
        "target"
      ],
      "additionalProperties": false
    },
    "native_command": "playerpanel",
    "evidence": [
      "https://github.com/michaelchessall/SS14-Persistence/blob/3dae72ba0a83256ee10097a3070ea09d5e63e9b9/Content.Server/Administration/Commands/PlayerPanelCommand.cs",
      "https://github.com/michaelchessall/SS14-Persistence/blob/3dae72ba0a83256ee10097a3070ea09d5e63e9b9/Content.Shared/Administration/AdminCommandSyntax.cs"
    ],
    "native_api": null,
    "supported": false,
    "typed_operation": null,
    "requires": "Native game admin authority; no manager dispatch exists.",
    "availability": "documented-only",
    "operation": null
  },
  {
    "id": "native_role_ban",
    "label": "Restrict role",
    "description": "Native role/antagonist ban; distinct from server access ban. No typed manager operation.",
    "engine": "ss14",
    "category": "moderation",
    "kind": "mutation",
    "parameters": {
      "type": "object",
      "properties": {
        "target": {
          "type": "string",
          "description": "Account name or UUID",
          "maxLength": 128
        },
        "role": {
          "type": "string",
          "description": "Job or antagonist prototype ID",
          "maxLength": 128
        },
        "reason": {
          "type": "string",
          "description": "Reason",
          "maxLength": 512
        },
        "duration_minutes": {
          "type": "integer",
          "description": "Optional native duration in minutes; 0 permanent",
          "minimum": 0,
          "maximum": 525600
        }
      },
      "required": [
        "target",
        "role",
        "reason"
      ],
      "additionalProperties": false
    },
    "native_command": "roleban",
    "evidence": [
      "https://github.com/michaelchessall/SS14-Persistence/blob/3dae72ba0a83256ee10097a3070ea09d5e63e9b9/Content.Server/Administration/Commands/RoleBanCommand.cs"
    ],
    "native_api": null,
    "supported": false,
    "typed_operation": null,
    "requires": "Native game admin authority; no manager dispatch exists.",
    "availability": "documented-only",
    "operation": null
  },
  {
    "id": "native_role_unban",
    "label": "Pardon role restriction",
    "description": "Pardon one native role-ban ID; not the server-ban pardon operation.",
    "engine": "ss14",
    "category": "moderation",
    "kind": "mutation",
    "parameters": {
      "type": "object",
      "properties": {
        "ban_id": {
          "type": "integer",
          "description": "Native role ban ID",
          "minimum": 1,
          "maximum": 1000000
        }
      },
      "required": [
        "ban_id"
      ],
      "additionalProperties": false
    },
    "native_command": "roleunban",
    "evidence": [
      "https://github.com/michaelchessall/SS14-Persistence/blob/3dae72ba0a83256ee10097a3070ea09d5e63e9b9/Content.Server/Administration/Commands/RoleUnbanCommand.cs"
    ],
    "native_api": null,
    "supported": false,
    "typed_operation": null,
    "requires": "Native game admin authority; no manager dispatch exists.",
    "availability": "documented-only",
    "operation": null
  },
  {
    "id": "native_panic_bunker",
    "label": "Configure panic bunker",
    "description": "Native access restriction toggle. Distinct from ordinary whitelist; no manager setter enabled.",
    "engine": "ss14",
    "category": "settings",
    "kind": "mutation",
    "parameters": {
      "type": "object",
      "properties": {
        "enabled": {
          "type": "boolean",
          "description": "Enable panic bunker"
        }
      },
      "required": [
        "enabled"
      ],
      "additionalProperties": false
    },
    "native_command": "panicbunker",
    "evidence": [
      "https://github.com/michaelchessall/SS14-Persistence/blob/3dae72ba0a83256ee10097a3070ea09d5e63e9b9/Content.Server/Administration/Commands/PanicBunkerCommand.cs"
    ],
    "native_api": null,
    "supported": false,
    "typed_operation": null,
    "requires": "Native game admin authority; no manager dispatch exists.",
    "availability": "documented-only",
    "operation": null
  },
  {
    "id": "native_chat_toggle",
    "label": "Set chat availability",
    "description": "Enable/disable one native chat type without arbitrary CVar mutation.",
    "engine": "ss14",
    "category": "settings",
    "kind": "mutation",
    "parameters": {
      "type": "object",
      "properties": {
        "channel": {
          "type": "string",
          "description": "Chat type",
          "enum": [
            "Dead",
            "LOOC",
            "OOC"
          ]
        },
        "enabled": {
          "type": "boolean",
          "description": "Enable selected channel"
        }
      },
      "required": [
        "channel",
        "enabled"
      ],
      "additionalProperties": false
    },
    "native_command": "togglechat",
    "evidence": [
      "https://github.com/michaelchessall/SS14-Persistence/blob/3dae72ba0a83256ee10097a3070ea09d5e63e9b9/Content.Server/Chat/Commands/ToggleChatCommand.cs"
    ],
    "native_api": null,
    "supported": false,
    "typed_operation": null,
    "requires": "Native game admin authority; no manager dispatch exists.",
    "availability": "documented-only",
    "operation": null
  },
  {
    "id": "native_announcement",
    "label": "Announce to players",
    "description": "Open game-client announcement UI; upstream command cannot be run from server shell. No manager broadcast endpoint.",
    "engine": "ss14",
    "category": "announcements",
    "kind": "mutation",
    "parameters": {
      "type": "object",
      "properties": {},
      "required": [],
      "additionalProperties": false
    },
    "native_command": "announceui",
    "evidence": [
      "https://github.com/michaelchessall/SS14-Persistence/blob/3dae72ba0a83256ee10097a3070ea09d5e63e9b9/Content.Server/Administration/Commands/AnnounceUiCommand.cs"
    ],
    "native_api": null,
    "supported": false,
    "typed_operation": null,
    "requires": "Native game admin authority; no manager dispatch exists.",
    "availability": "documented-only",
    "operation": null
  },
  {
    "id": "native_clock",
    "label": "Inspect simulation time",
    "description": "Read paused state, current tick and simulation/real time.",
    "engine": "ss14",
    "category": "diagnostics",
    "kind": "read-only",
    "parameters": {
      "type": "object",
      "properties": {},
      "required": [],
      "additionalProperties": false
    },
    "native_command": "showtime",
    "evidence": [
      "https://github.com/space-wizards/RobustToolbox/blob/e8d102ecf967dfa423473c0d8542eb1d86d2a797/Robust.Server/Console/Commands/SysCommands.cs"
    ],
    "native_api": null,
    "supported": false,
    "typed_operation": null,
    "requires": "Native game admin authority; no manager dispatch exists.",
    "availability": "documented-only",
    "operation": null
  },
  {
    "id": "native_network_audit",
    "label": "Inspect network callbacks",
    "description": "Read native callback audit output for troubleshooting; not a connectivity test or exposed arbitrary network query.",
    "engine": "ss14",
    "category": "diagnostics",
    "kind": "read-only",
    "parameters": {
      "type": "object",
      "properties": {},
      "required": [],
      "additionalProperties": false
    },
    "native_command": "netaudit",
    "evidence": [
      "https://github.com/space-wizards/RobustToolbox/blob/e8d102ecf967dfa423473c0d8542eb1d86d2a797/Robust.Server/Console/Commands/SysCommands.cs"
    ],
    "native_api": null,
    "supported": false,
    "typed_operation": null,
    "requires": "Native game admin authority; no manager dispatch exists.",
    "availability": "documented-only",
    "operation": null
  },
  {
    "id": "native_memory",
    "label": "Inspect runtime memory",
    "description": "Inspect native engine memory stats.",
    "engine": "ss14",
    "category": "diagnostics",
    "kind": "read-only",
    "parameters": {
      "type": "object",
      "properties": {},
      "required": [],
      "additionalProperties": false
    },
    "native_command": "mem",
    "evidence": [
      "https://github.com/space-wizards/RobustToolbox/blob/e8d102ecf967dfa423473c0d8542eb1d86d2a797/Robust.Shared/Console/Commands/GcCommands.cs"
    ],
    "native_api": null,
    "supported": false,
    "typed_operation": null,
    "requires": "Native game admin authority; no manager dispatch exists.",
    "availability": "documented-only",
    "operation": null
  },
  {
    "id": "native_gc",
    "label": "Request garbage collection",
    "description": "Invoke native garbage collection; may cause server pauses.",
    "engine": "ss14",
    "category": "maintenance",
    "kind": "mutation",
    "parameters": {
      "type": "object",
      "properties": {},
      "required": [],
      "additionalProperties": false
    },
    "native_command": "gc",
    "evidence": [
      "https://github.com/space-wizards/RobustToolbox/blob/e8d102ecf967dfa423473c0d8542eb1d86d2a797/Robust.Shared/Console/Commands/GcCommands.cs"
    ],
    "native_api": null,
    "supported": false,
    "typed_operation": null,
    "requires": "Native game admin authority; no manager dispatch exists.",
    "availability": "documented-only",
    "operation": null
  },
  {
    "id": "native_save_config",
    "label": "Save native config",
    "description": "Persist native CVar configuration; can write unrelated runtime changes, so not exposed through manager.",
    "engine": "ss14",
    "category": "settings",
    "kind": "mutation",
    "parameters": {
      "type": "object",
      "properties": {},
      "required": [],
      "additionalProperties": false
    },
    "native_command": "saveconfig",
    "evidence": [
      "https://github.com/space-wizards/RobustToolbox/blob/e8d102ecf967dfa423473c0d8542eb1d86d2a797/Robust.Shared/Console/Commands/ConfigurationCommands.cs"
    ],
    "native_api": null,
    "supported": false,
    "typed_operation": null,
    "requires": "Native game admin authority; no manager dispatch exists.",
    "availability": "documented-only",
    "operation": null
  },
  {
    "id": "native_safe_shutdown",
    "label": "Native shutdown",
    "description": "Native graceful server shutdown, with optional message. Manager stop is a separate OS process operation.",
    "engine": "ss14",
    "category": "maintenance",
    "kind": "mutation",
    "parameters": {
      "type": "object",
      "properties": {
        "message": {
          "type": "string",
          "description": "Optional shutdown message",
          "maxLength": 512
        }
      },
      "required": [],
      "additionalProperties": false
    },
    "native_command": "shutdown",
    "evidence": [
      "https://github.com/space-wizards/RobustToolbox/blob/e8d102ecf967dfa423473c0d8542eb1d86d2a797/Robust.Server/Console/Commands/SysCommands.cs"
    ],
    "native_api": null,
    "supported": false,
    "typed_operation": null,
    "requires": "Native game admin authority; no manager dispatch exists.",
    "availability": "documented-only",
    "operation": null
  },
  {
    "id": "byond_compile",
    "label": "Compile DM project",
    "description": "DreamMaker compiles installed DM/DME source into a game artifact; manager uses the selected local compiler.",
    "engine": "byond",
    "category": "maintenance",
    "kind": "mutation",
    "parameters": {
      "type": "object",
      "properties": {
        "key": {
          "type": "string",
          "description": "Saved profile identifier",
          "maxLength": 128
        }
      },
      "required": [
        "key"
      ],
      "additionalProperties": false
    },
    "native_command": "DreamMaker",
    "evidence": [
      "https://secure.byond.com/download/",
      "https://github.com/tgstation/tgstation/blob/master/.github/guides/RUNNING_A_SERVER.md"
    ],
    "native_api": null,
    "supported": true,
    "typed_operation": "build",
    "requires": "Matching installed BYOND toolchain and stopped managed instance.",
    "availability": "manager-wired",
    "operation": "build"
  },
  {
    "id": "byond_host",
    "label": "Host compiled BYOND game",
    "description": "DreamDaemon runs a selected DMB with configured port. Game administration remains fork-specific.",
    "engine": "byond",
    "category": "maintenance",
    "kind": "mutation",
    "parameters": {
      "type": "object",
      "properties": {
        "key": {
          "type": "string",
          "description": "Saved profile identifier",
          "maxLength": 128
        }
      },
      "required": [
        "key"
      ],
      "additionalProperties": false
    },
    "native_command": "DreamDaemon",
    "evidence": [
      "https://secure.byond.com/download/",
      "https://github.com/tgstation/tgstation/blob/master/.github/guides/RUNNING_A_SERVER.md"
    ],
    "native_api": null,
    "supported": true,
    "typed_operation": "start",
    "requires": "Compiled artifact and matching installed BYOND runtime.",
    "availability": "manager-wired",
    "operation": "start"
  },
  {
    "id": "byond_port",
    "label": "Set BYOND game port",
    "description": "Set chosen instance's startup port in the typed profile, not an in-game action.",
    "engine": "byond",
    "category": "settings",
    "kind": "mutation",
    "parameters": {
      "type": "object",
      "properties": {
        "key": {
          "type": "string",
          "description": "Saved profile ID",
          "maxLength": 128
        },
        "profile": {
          "type": "object",
          "description": "Startup profile with validated port"
        }
      },
      "required": [
        "key",
        "profile"
      ],
      "additionalProperties": false
    },
    "native_command": null,
    "evidence": [
      "https://wiki.ss13.co/Hosting_a_server",
      "https://github.com/tgstation/tgstation/blob/master/.github/guides/RUNNING_A_SERVER.md"
    ],
    "native_api": null,
    "supported": true,
    "typed_operation": "save",
    "requires": "Stopped managed instance.",
    "availability": "manager-wired",
    "operation": "save"
  },
  {
    "id": "byond_goon_start",
    "label": "Start Goonstation round",
    "description": "Goonstation documents a fork-specific in-game start-now verb. Not portable to other SS13 forks.",
    "engine": "byond",
    "category": "round",
    "kind": "mutation",
    "parameters": {
      "type": "object",
      "properties": {},
      "required": [],
      "additionalProperties": false
    },
    "native_command": "start-now",
    "evidence": [
      "https://wiki.ss13.co/Hosting_a_server"
    ],
    "native_api": null,
    "supported": false,
    "typed_operation": null,
    "requires": "Goonstation only; in-game host/admin permission.",
    "availability": "documented-only",
    "operation": null
  },
  {
    "id": "byond_goon_map",
    "label": "Override Goonstation map",
    "description": "Goonstation's documented source override requires editing its configuration and recompilation; DMM preview alone cannot select it.",
    "engine": "byond",
    "category": "maps",
    "kind": "mutation",
    "parameters": {
      "type": "object",
      "properties": {
        "map_id": {
          "type": "string",
          "description": "Goonstation map identifier",
          "maxLength": 128
        }
      },
      "required": [
        "map_id"
      ],
      "additionalProperties": false
    },
    "native_command": null,
    "evidence": [
      "https://wiki.ss13.co/Hosting_a_server"
    ],
    "native_api": null,
    "supported": false,
    "typed_operation": null,
    "requires": "Goonstation source build; deliberate owner edit and rebuild.",
    "availability": "documented-only",
    "operation": null
  },
  {
    "id": "byond_tg_config",
    "label": "Configure /tg/ game settings",
    "description": "/tg/ documents server configuration and map rotation; exact paths and keys vary by fork.",
    "engine": "byond",
    "category": "settings",
    "kind": "mutation",
    "parameters": {
      "type": "object",
      "properties": {},
      "required": [],
      "additionalProperties": false
    },
    "native_command": null,
    "evidence": [
      "https://github.com/tgstation/tgstation/blob/master/.github/guides/RUNNING_A_SERVER.md",
      "https://github.com/tgstation/tgstation/blob/master/config/config.txt"
    ],
    "native_api": null,
    "supported": false,
    "typed_operation": null,
    "requires": "/tg/ or verified derivative; no universal config mutation.",
    "availability": "documented-only",
    "operation": null
  },
  {
    "id": "byond_tg_data_backup",
    "label": "Back up /tg/ configuration and data",
    "description": "Publisher advises retaining config and data before update; manager archive/cleanup does not imply full game data backup.",
    "engine": "byond",
    "category": "maintenance",
    "kind": "mutation",
    "parameters": {
      "type": "object",
      "properties": {},
      "required": [],
      "additionalProperties": false
    },
    "native_command": null,
    "evidence": [
      "https://github.com/tgstation/tgstation/blob/master/.github/guides/RUNNING_A_SERVER.md"
    ],
    "native_api": null,
    "supported": false,
    "typed_operation": null,
    "requires": "Stopped or consistent backup; fork-specific data and SQL awareness.",
    "availability": "documented-only",
    "operation": null
  },
  {
    "id": "byond_connect_url",
    "label": "BYOND client connection",
    "description": "BYOND documentation uses byond:// host and port; it does not support OpenDream client interoperability.",
    "engine": "byond",
    "category": "players",
    "kind": "read-only",
    "parameters": {
      "type": "object",
      "properties": {},
      "required": [],
      "additionalProperties": false
    },
    "native_command": null,
    "evidence": [
      "https://secure.byond.com/developer/articles/publish"
    ],
    "native_api": null,
    "supported": false,
    "typed_operation": null,
    "requires": "Use observed server host/port and native BYOND client.",
    "availability": "documented-only",
    "operation": null
  },
  {
    "id": "opendream_compile",
    "label": "Compile DM to OpenDream JSON",
    "description": "Use installed DMCompiler for compatible project; compilation does not prove runtime or entire fork compatibility.",
    "engine": "opendream",
    "category": "maintenance",
    "kind": "mutation",
    "parameters": {
      "type": "object",
      "properties": {
        "key": {
          "type": "string",
          "description": "Saved profile identifier",
          "maxLength": 128
        }
      },
      "required": [
        "key"
      ],
      "additionalProperties": false
    },
    "native_command": "DMCompiler",
    "evidence": [
      "https://github.com/OpenDreamProject/OpenDream/blob/master/README.md"
    ],
    "native_api": null,
    "supported": true,
    "typed_operation": "build",
    "requires": "Compatible DM source and installed OpenDream compiler.",
    "availability": "manager-wired",
    "operation": "build"
  },
  {
    "id": "opendream_host",
    "label": "Host compiled OpenDream game",
    "description": "Launch the selected compiled JSON with installed Robust/OpenDream server, not BYOND DreamDaemon.",
    "engine": "opendream",
    "category": "maintenance",
    "kind": "mutation",
    "parameters": {
      "type": "object",
      "properties": {
        "key": {
          "type": "string",
          "description": "Saved profile identifier",
          "maxLength": 128
        }
      },
      "required": [
        "key"
      ],
      "additionalProperties": false
    },
    "native_command": "Robust.Server / OpenDreamServer",
    "evidence": [
      "https://github.com/OpenDreamProject/OpenDream/blob/master/README.md"
    ],
    "native_api": null,
    "supported": true,
    "typed_operation": "start",
    "requires": "Compiled JSON and installed OpenDream runtime.",
    "availability": "manager-wired",
    "operation": "start"
  },
  {
    "id": "opendream_connect",
    "label": "OpenDream client compatibility",
    "description": "OpenDream and BYOND clients cannot join each other's servers. Use supported OpenDream/SS14 client path.",
    "engine": "opendream",
    "category": "players",
    "kind": "read-only",
    "parameters": {
      "type": "object",
      "properties": {},
      "required": [],
      "additionalProperties": false
    },
    "native_command": null,
    "evidence": [
      "https://github.com/OpenDreamProject/OpenDream/blob/master/README.md"
    ],
    "native_api": null,
    "supported": false,
    "typed_operation": null,
    "requires": "Native compatible client; no interchangeability claim.",
    "availability": "documented-only",
    "operation": null
  },
  {
    "id": "opendream_map_settings",
    "label": "OpenDream game settings and maps",
    "description": "The DM project defines maps, rounds and admin verbs; no universal OpenDream game-map or moderation command is assumed.",
    "engine": "opendream",
    "category": "maps",
    "kind": "mutation",
    "parameters": {
      "type": "object",
      "properties": {},
      "required": [],
      "additionalProperties": false
    },
    "native_command": null,
    "evidence": [
      "https://github.com/OpenDreamProject/OpenDream/blob/master/README.md",
      "https://github.com/OpenDreamProject/OpenDream/wiki/Differences-Between-OpenDream-and-BYOND"
    ],
    "native_api": null,
    "supported": false,
    "typed_operation": null,
    "requires": "Fork-specific compatible game source and native administrative bridge.",
    "availability": "documented-only",
    "operation": null
  }
]''')
COMMAND_BY_ID = {row["id"]: row for row in COMMANDS}

def command_catalog(engine=None, query="", category=None, supported_only=False):
    """Return copy-isolated records; all-engine manager actions remain visible."""
    if engine not in (None,"all","ss14","byond","opendream"):
        raise ValueError("Unknown station engine.")
    if not isinstance(query,str) or len(query)>256:
        raise ValueError("Invalid command search.")
    if category is not None and category not in {r["category"] for r in COMMANDS}:
        raise ValueError("Unknown operation category.")
    if type(supported_only) is not bool:
        raise ValueError("Invalid availability filter.")
    term=query.strip().casefold()
    return [copy.deepcopy(row) for row in COMMANDS
        if (engine in (None,"all") or row["engine"] in (engine,"all"))
        and (category is None or row["category"]==category)
        and (not supported_only or row["supported"])
        and (not term or any(term in str(row[k] or "").casefold() for k in
                             ("id","label","description","native_command","category")))]

def get_command(command_id):
    """Return one reference record or None. This function does not dispatch."""
    row=COMMAND_BY_ID.get(command_id)
    return copy.deepcopy(row) if row else None
