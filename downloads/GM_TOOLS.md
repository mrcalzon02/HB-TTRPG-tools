# Calzon’s GM tools

Extract the ZIP and open **tools/initiative-tracker.html** in a browser to run an encounter offline. Choose high or low initiative, add participants, settle ties, and advance turns. Export JSON to keep your place between sessions.

For the writing, dice, and campaign tools, open a terminal in the extracted folder. These commands use Python 3.10 or newer and work offline. On Windows, you can use `py -3` in place of `python`.

[Download the GM tools ZIP](https://raw.githubusercontent.com/mrcalzon02/HB-TTRPG-tools/main/downloads/foundry-gm-tools.zip) · [Use the World Hooks generator in your browser](https://mrcalzon02.github.io/HB-TTRPG-tools/index.html?view=generators&generator=world-hooks#generators)

## Try a scene

```text
python tools/gm-quickstart.py demo
```

The clerk hears the captain promise a dawn sailing and doubts the claim. The mate’s separate conversation with the captain stays outside the clerk’s account. The annotated scene supplies the witnesses and beliefs. You can edit a copy to build your own example.

```text
python tools/gm-quickstart.py roll 2d6+1
python tools/storyteller_guidance.py detail
python skills/interpersonal-theory-of-mind-modeling/scene_recall.py --help
```

The dice command rolls on your machine. The handbook lookup returns whole topics under a byte budget. The actor-recall command reads a scene ledger at a chosen point in its history. [Scene format and examples](https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/skills/interpersonal-theory-of-mind-modeling/SCENE_MEMORY.md) · [Storyteller’s Handbook](https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/docs/storyteller-handbook/README.md)

## Check a character's viewpoint and preferences

Use the offline character profile checker (see `skills/interpersonal-theory-of-mind-modeling/CHARACTER_PROFILE.md` in the ZIP)
for what the viewpoint character has noticed, how they regard the other person,
and which authored traits or preferences might matter in this scene.

## Trace a world detail

The optional Node.js command uses the bundled world-detail engine. Save the following as `flour.json`.

```json
{"roots":["flour"],"maxDepth":1,"maxNodes":3}
```

In a Linux or macOS terminal, run `node tools/world-detail/cli.mjs dependencies < flour.json`. In PowerShell, use `Get-Content -Raw flour.json | node tools/world-detail/cli.mjs dependencies`. The result names the mill and grain, marks assumptions, and lists resources left to investigate. The same command accepts four other operations for scene descriptions, daily routines, individual details and disruptions. See `tools/world-detail/README.md`.

## Keep a character between sessions

Choose a folder for your campaign. These commands create or update files in `my-campaign` and return the saved character.

```text
python skills/tabletop-sandbox-data-management/scripts/tabletop_state.py --root my-campaign init
python skills/tabletop-sandbox-data-management/scripts/tabletop_state.py --root my-campaign upsert-character clerk --name "Dock Clerk"
python skills/tabletop-sandbox-data-management/scripts/tabletop_state.py --root my-campaign set-stat clerk resolve 7
python skills/tabletop-sandbox-data-management/scripts/tabletop_state.py --root my-campaign get-character clerk
```

## Connect an assistant

The included connector runs under the caller’s account and communicates with an MCP client through standard input and output. Its dependency installation requires internet access or a local wheel cache. The setup guide includes a client configuration and a smoke test that makes actual tool calls. [Connector setup and calls](https://github.com/mrcalzon02/HB-TTRPG-tools/blob/main/tools/foundry-mcp/README.md)

In the extracted ZIP, open `tools/foundry-mcp/README.md` for setup or `docs/storyteller-handbook/README.md` to read the handbook offline.
