# Foundry tools for a local MCP client

A desktop or command-line MCP client starts this Python process on the same machine. Each request operates on the arguments supplied by that client. The connector keeps no campaign files and opens no listening port.

| Tool | Input | Result |
| --- | --- | --- |
| `roll_dice` | `{"command":"2d6+1"}` | Individual dice, subtotal, modifier, total and randomness source from the Foundry roller. |
| `recall_scene` | One annotated scene, `actor_id`, a `cue` and optional `limit` | Cue-matched dialogue from that actor’s hearing. Each result retains its source memory ID and flags a shortened quotation. |
| `review_actor_at_scene` | One ledger, `actor_id`, exactly one of `as_of` or `before`, optional `limit` | The recorded observations, statements and beliefs available at that boundary. Multi-scene ledgers require the reviewed list of scene IDs in `scene_order`. |
| `review_character_profile` | One [reviewed scene snapshot](../../skills/interpersonal-theory-of-mind-modeling/CHARACTER_PROFILE.md), observer and subject IDs, and optional context | Directional character profile, observed traits, impressions and preference cues. No scene outcome or reciprocity inference. |
| `storyteller_guidance` | `{"topic_ids":["detail"]}` or an empty list for discovery | Up to four handbook topics as compact, revision-tagged JSON, with a maximum of 1,250 bytes of tool content. |

The client supplies the scene or ledger as JSON. It controls where its own copy is stored. A request can include up to 64 KiB of scene JSON or 512 KiB of ledger JSON.

## Set up

Unzip the portable kit or check out the public repository. Keep its `tools/` and `skills/` directories and the `docs/storyteller-handbook/ai/` data directory together. From the extracted root, use Python 3.10 or newer.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r tools/foundry-mcp/requirements.txt
.venv/bin/python -I -B tools/foundry-mcp/smoke.py
```

On Windows, create the environment with `py -3 -m venv .venv` and run the last two commands with `.venv\Scripts\python.exe`. The smoke client performs MCP initialization, lists tools, calls them and checks their results. A stdio server launched directly waits for a client message.

For an offline install, first collect dependencies on a connected machine with the same OS, architecture and Python version. Run `python -m pip download --only-binary=:all: -r tools/foundry-mcp/requirements.txt -d wheelhouse`. Carry the wheelhouse alongside the kit, then run the virtual environment’s Python with `-m pip install --no-index --find-links wheelhouse -r tools/foundry-mcp/requirements.txt`. Normal tool calls need only the installed environment.

## Configure your client

Use absolute paths to the virtual environment and extracted server. For a client accepting an `mcpServers` configuration, the entry looks like this.

```json
{
  "mcpServers": {
    "foundry": {
      "command": "/absolute/path/to/kit/.venv/bin/python",
      "args": ["-I", "-B", "/absolute/path/to/kit/tools/foundry-mcp/server.py"]
    }
  }
}
```

On Windows use absolute paths such as `C:/Foundry/.venv/Scripts/python.exe` and `C:/Foundry/tools/foundry-mcp/server.py`. Restart or reload the MCP client and call `roll_dice` with `{"command":"2d6+1"}`. The runnable example in [smoke.py](smoke.py) supplies a small scene with a speaker, a listener and a bystander. The Foundry owns the [dice rules](../../skills/tabletop-dice-rolling/SKILL.md) and [scene-memory rules](../../skills/interpersonal-theory-of-mind-modeling/SKILL.md).
