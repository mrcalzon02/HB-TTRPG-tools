# Restoration plan

## Required editable terrain recovery
The owner believes the original terrain source files are unavailable and explicitly requires editable maps to place and relocate zones and complete the full scenario. Compiled-package JSON-only fixes are diagnostic, not a substitute for editable terrain. Both existing maps, their terrain, roads, buildings, vegetation, water, materials and mission layout must be preserved or faithfully reconstructed. No blank replacement maps accepted as recovered originals.

| Gate | Deliverable | Acceptance |
|---|---|---|
| E01 | Terrain resource recovery | Verify original PAK hashes, identify height/water/mask textures and format; extract owner data only; losslessly export confirmed R16 samples to 16-bit PNG; record uncertainty in orientation, dimensions, scale and offset. |
| E02 | Native calibration fixture | Current SnowRunner Editor creates a separate small reference map and real loading/delivery/gateway locators. Save, rebuild and pack. Compare source PNG/XML with compiled data to calibrate axes, quantization, scale and placement. |
| E03 | Editable terrain | Recover height, water and material layers where possible; use native source import; compare relief, scale, coastlines and roads against preserved game maps; no claim of exact recovery from height texture alone. |
| E04 | Editable scene and zones | Recover or reconstruct scene models, roads, vegetation, collision and locators using validated native formats and reference assets. Preserve owner-authored layout; verify placement above terrain and clearance in editor. |
| E05 | Full scenario qualification | Both maps open, edit, save, reopen, rebuild and pack in current editor; test trailer placement, loading/unloading, garages, gateways and all scenario objectives in isolated saves. |

Saber documents single-channel 16-bit _height_source.png import, source map XML/texture directories, automatic XML-only backups, and bundled original-game reference source sections. The editor's stock reference archive is not a complete editable version of Plamer. No unsupported binary edits or unreviewed third-party executable downloads.

### Size calibration constraint (owner recollection)
One map used the minimum editor size and the other maximum editor size; identify exact native dimensions before importing. The smaller recovered height texture is Lagner Bay (865 x 865); the larger is Central Plamer (2497 x 2497). Treat their association with min/max editor settings as a working hypothesis, not a validated source dimension. Official docs specify 24 metres per block, maximum 84 blocks per axis (2016 m), and recommend at least 5 x 5 blocks; the recommended minimum is not necessarily the actual minimum allowed by the editor. Do not resize compiled textures or normalize elevation values until a current native fixture establishes source dimensions, compiled texture padding/cropping, axis orientation and max-height scale. Use an asymmetric marker/ramp in the fixture and compare the exported/compiled sample values and landmarks.

## Scope and rules
Preserve the maps, existing terrain, assets and campaign design. Fix demonstrably broken functionality. Loading/unloading zones, trailer spawns and gateway arrivals are separate systems until evidence connects them. Do not conflate cargo, trailer store, garage or transition issues. Work from installed build and editor output, not guessed schemas. Keep original game packages read-only and use a dedicated test save.

| Gate | Deliverable | Acceptance |
|---|---|---|
| P00 | Inventory | Steam app/build, editor, Downloads source/package candidates, subscribed package candidates, reference archive inventory; unknowns explicit. |
| P01 | Preservation | Local immutable original snapshot(s), byte-count and SHA-256 manifest, independent rehash, adequate disk capacity, source/package classification; no original modified. |
| P02 | Reference engineering | Locally read archive metadata, inspect readable vanilla map/zone/objective examples; record game build, source member identifier, field/type/relationships and editor-generated minimal fixture when compiled content is inaccessible. No proprietary content published. |
| P03 | Compatibility audit | Map source locator XML, zone and objective JSON, region/gateway cross-references, names, transforms, terrain heights, collision clearance; classify failures and distinguish observed from inferred. |
| P04 | First logistics repair | One reproducible loading/unloading or trailer placement failure; minimal backed-up patch; official editor pack from editable recovered source and real game test showing trailer above terrain, clear of truck, usable loading and delivery. |
| P05 | Gateway repair | If affected, one bidirectional transition, solo truck, attached drawbar and long semitrailer, winched vehicle, save/reload; compare against verified reference. |
| P06 | Remaining facilities | Repeat validated patterns by facility, watchpoints, garages, trailer stores, cargo inventory and manual crane positions. |
| P07 | Campaign and regression | Objectives, dependencies, completion, persistence and applicable multiplayer. Capture headed evidence. |
| P08 | Release | Reproducible package, owner-source commit, logs, screenshots/video, known limitations, explicit release authorization. |

At each gate record base/patch SHA, installed build, exact source files, tests and results, next action. Do not label an inventory or package as a gameplay pass. No destructive changes without a verified snapshot and working copy. Keep all edits scoped to Plamer, use main, fast-forward only. Public archive holds reviewed owner-authored source and derived field references; raw vanilla archives, personal saves, mod.io credentials, private diagnostic files, and unreviewed Downloads material stay off GitHub.
