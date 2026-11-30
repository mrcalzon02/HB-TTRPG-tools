# Iterative world detail engine

A dependency-free JavaScript implementation for browser, Node and other JavaScript-capable hosts. The static site exposes discovery only. LCI needs a host adapter to invoke this runtime.

## Run
```js
const tool = require("./world-detail-engine.js");
console.log(tool.selfTest());
console.log(tool.dayInLife({context:{person:{occupation:"fletcher"},settlement:{type:"hamlet",weather:"heavy rain"}},level:1,maxNodes:12}));
console.log(tool.dependencies({roots:["axe"],maxDepth:5,maxNodes:30}));
console.log(tool.expand({kind:"dependency",hook:"ore",maxDepth:2}));
```


The offline Node CLI accepts one request object on standard input and writes the complete JSON result. To inspect a mill dependency from the repository root:

```sh
printf '%s' '{"roots":["flour"],"maxDepth":1,"maxNodes":3}' | node tools/world-detail/cli.mjs dependencies --max-bytes 2048
```

Use any of the five operation names below. The CLI enforces a 64 KiB input ceiling and a 4 KiB default result budget. Set `--max-bytes` between 1 and 65536 to change the result budget. If the complete result exceeds it, the CLI reports the size on standard error and exits with code 2.

In a browser load world-detail-engine.js and use generator.world_detail. Operations: describe, expand, dayInLife, dependencies, consequences. See api/ai/world-detail.json for exact context shape and the standard Foundry operation registry for calls.

## Design
- GUARDS local: Grub, Upkeep, Accommodation, Relationships, Downtime, Shifts. National: Geography, Utility, Authority, Resources, Danger, Society. Set interview:true for a proposed first-person voice and six national GUARDS leads; authority questions require host resolution.
- Level 0–4 controls the amount of selected description. Relevant facts must be supplied; no arbitrary detail creation or secret promotion. Fact visibility is public or observer-specific; unspecified visibility defaults to withheld. Narrator output may include hidden information, and must not be passed to an in-character prompt.
- Traditional default recipes are explicitly hypothetical, replaceable by setting recipes (stone points, pegs, magic, industrial processes, imports). No assumption that all professions are present locally. A role may be household work, itinerant, shared or remote.
- Dependency traces are breadth-first with deduplication and a frontier. Maintenance loops are not errors. A known import is a boundary by default. Impact is conditional exposure, not a predicted shortage duration or population model.
- Character limits bound narration only. Node, depth and fact counts bound major structured outputs. Set format:'compact' and maxResponseChars (160–20000) for a bounded serialized response with explicit omissions. The host must enforce actual token budgets and may project only required fields; cache engine/catalog by verified commit. Do not repeatedly send the catalog in prompts.
- No canon mutation; use existing campaign continuity and State of Mind tools for promotion, resident records and subjective state. Do not interpret a proposed routine as established testimony.

## Next integrations
LCI tool registration/transport, source-backed recipe packs and alternatives, richer national GUARDS reasoning, canonical fact-store adapters, first-person narration with explicit belief access, browser workbench, persistent branch/hook state, actual token measurement and further contextual tests. None are claimed deployed here.
