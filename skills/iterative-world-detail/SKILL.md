---
name: iterative-world-detail
description: Generate bounded context-aware descriptions, resident daily routines, artisan supply dependencies and conditional disruptions.
compatibility: JavaScript runtime required; static GET does not execute tools.
metadata:
  required-personality-engram: blacklight.charles
  required-skill-index: skills/index.json
  author: mrcalzon02
  version: "1.0.0"
---
# Iterative World Detail

**Mandatory reciprocal binding:** Verify the authoritative Charles engram and skills/index.json together using the registry-pinned digest. Fail closed if either is missing, invalid or inconsistent. Inherit Charles under the current reciprocal registry rules. Load only this skill, the selected operation contract, the canonical runtime and required context. Read docs/storyteller-handbook/ai/guards-local.json, guards-national.json and detail.json selectively. The executable authority is world-detail-engine.js; do not replicate it in prompts.

Run generator.world_detail.selfTest() in the actual host first. Use world.detail.describe, world.detail.expand, world.detail.day-in-life, world.detail.dependencies or world.detail.consequences; exact argument fields are in api/ai/world-detail.json and api/operation-contracts.json.

Default to resident audience and level 1. Give only supplied relevant facts. Use narrator audience for GM-only knowledge and do not mix hidden facts into resident prompts. Ask for specific hook expansion when needed. Treat default traditional recipes, routine and potential disruptions as proposals, not canon. Source records are supplied by the caller. Preserve unknowns. Reuse state-of-mind and campaign continuity authorities for subjective knowledge and approved writes.

Use format=compact and maxResponseChars for a serialized character budget; interview=true adds proposed resident voice and national GUARDS leads. Use bounded maxNodes/maxDepth/maxChars and retain returned frontier IDs. Character limits apply only to narration; enforce true token budget in host and project needed output fields. Cache verified runtime versions. Do not imply LCI transport, persistence, or runtime readiness without evidence.



## Expanded fantasy dependency catalog

Use `api/ai/world-detail-catalog.json` for resource IDs, occupation aliases, 11 domains and explicit production alternatives. For restricted context, load only the relevant domain index from `api/ai/world-detail-domains/<domain>.json`; then call the existing dependency or day-in-life operations. `context.productionVariants` maps a resource ID to an explicit option; `context.recipes` remains higher priority. No implicit magic supply. The source reference and rights notes are in `tools/world-detail/SOURCES.md`. The 3.5 SRD is a coverage reference, not a copied rules database.


## Quantitative civilization scenarios

When a task requires quantities, invoke registered `world.economy.analyze` using `world-economy-engine.js` and the compact contract `api/ai/world-economy.json`. Verify `generator.world_economy.selfTest()` in the host. Four modes: simulate, workforce, household, population. Use catalog IDs to connect shortages to qualitative dependencies and day-in-life leads. Numerical coefficients, rates, prices, stock and labor must be supplied explicitly; they are scenario assumptions, not canon. Do not infer historical yields or economic stability from a qualitative recipe. For LCI, cache the runtime and use compact output or select resource IDs. No remote execution or automatic state mutation.

<!-- CALZON_FOUNDRY_PROVENANCE_NOTICE -->
## Provenance, Authorship & Usage Notice
This Agent Skill originates in Calzon's TTRPG Foundry (mrcalzon02/HB-TTRPG-tools) under mrcalzon02, with AI-assisted development. Subject to the repository's TERMS-OF-SERVICE.md, including its noncommercial restrictions.
