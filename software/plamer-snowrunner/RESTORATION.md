# Restoration plan

## Scope and rules
Preserve the maps, existing terrain, assets and campaign design. Fix demonstrably broken functionality. Loading/unloading zones, trailer spawns and gateway arrivals are separate systems until evidence connects them. Do not conflate cargo, trailer store, garage or transition issues. Work from installed build and editor output, not guessed schemas. Keep original game packages read-only and use a dedicated test save.

| Gate | Deliverable | Acceptance |
|---|---|---|
| P00 | Inventory | Steam app/build, editor, Downloads source/package candidates, subscribed package candidates, reference archive inventory; unknowns explicit. |
| P01 | Preservation | Local immutable original snapshot(s), byte-count and SHA-256 manifest, independent rehash, adequate disk capacity, source/package classification; no original modified. |
| P02 | Reference engineering | Locally read archive metadata, inspect readable vanilla map/zone/objective examples; record game build, source member identifier, field/type/relationships and editor-generated minimal fixture when compiled content is inaccessible. No proprietary content published. |
| P03 | Compatibility audit | Map source locator XML, zone and objective JSON, region/gateway cross-references, names, transforms, terrain heights, collision clearance; classify failures and distinguish observed from inferred. |
| P04 | First logistics repair | One reproducible loading/unloading or trailer placement failure; minimal backed-up patch; official editor pack and real game test showing trailer above terrain, clear of truck, usable loading and delivery. |
| P05 | Gateway repair | If affected, one bidirectional transition, solo truck, attached drawbar and long semitrailer, winched vehicle, save/reload; compare against verified reference. |
| P06 | Remaining facilities | Repeat validated patterns by facility, watchpoints, garages, trailer stores, cargo inventory and manual crane positions. |
| P07 | Campaign and regression | Objectives, dependencies, completion, persistence and applicable multiplayer. Capture headed evidence. |
| P08 | Release | Reproducible package, owner-source commit, logs, screenshots/video, known limitations, explicit release authorization. |

At each gate record base/patch SHA, installed build, exact source files, tests and results, next action. Do not label an inventory or package as a gameplay pass. No destructive changes without a verified snapshot and working copy. Keep all edits scoped to Plamer, use main, fast-forward only. Public archive holds reviewed owner-authored source and derived field references; raw vanilla archives, personal saves, mod.io credentials, private diagnostic files, and unreviewed Downloads material stay off GitHub.
