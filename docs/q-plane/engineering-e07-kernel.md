# E07 — internal mathematical kernel consolidation

Base inspected: dca25622a50cdebad746ee84b1af1a9e705a8007. This refactor shares validation and exact rational arithmetic across the six existing modules. It preserves their public schemas, status vocabulary, ordered identity comparison and module-specific limits. No new physical or mathematical law; abstract software engineering only.

## Internal contract

`tools/q-plane/kernel.mjs` is an internal ES module, not a new public API. Canonical rational pairs use BigInt numerator and strictly positive denominator; public rational strings unchanged. Common gcd, normalization, parsing with explicit optional character limit, arithmetic, comparison, floor and ceil. Parsing wrappers preserve geometry's 96-character input limit and transformations' previous unrestricted parser. Internal functions assume valid canonical operands; public validation remains at module boundaries. No new general resource guarantee. Exact keys, dense arrays, plain records, labels, integer ranges, ordered JSON equality and deep freezing are shared. JSON-compatible input contract remains; no hostile objects, cycles or authentication claims.

Changes: transforms and geometry import common rational operations; constraints converts exact integer counts using shared normalization; integration uses signed-safe floor/ceil; all six modules import common validation/status helpers. Dense array validation avoids allocating a temporary index array. No changes to underlying relation, geometry, count or succession models. The public index remains unchanged. Existing input limits and provisional caller-declared bindings preserved.

## Verification

New kernel suite: 13233 in-session assertions across 1,200 large rational fixtures and edge cases. Cross-product identities, canonical form, signed floor/ceil, public arithmetic compatibility and malformed inputs. Executed the new kernel and transformations with import/export wrappers adapted; not standalone Node proof. The CI runner now includes seven suites. Previous E06 independent baseline: 32,995 assertions. Independent E07 CI and measurements must be recorded after successful run; no speedup claim based solely on refactoring. No real-data, complete cross-module validation or physical validation. Next E08 provenance and identity management.

## Independent Node verification — December 7, 2026

[Run 47915247847](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/47915247847), job 146963211923, conclusion success for code commit 5dc0715f70796fb0b856255ca50ff3dcb6c5a421. Node v22.23.5, Linux x64. All 46,228 assertions passed across seven standalone ES-module suites, including all 32,995 pre-refactor assertions. Actual measured costs:

| Suite | Assertions | Elapsed ms | Peak RSS KiB | Final heap bytes |
|---|---:|---:|---:|---:|
| core | 7264 | 418 | 59200 | 5579872 |
| transforms | 7021 | 693 | 66588 | 5328200 |
| constraints | 4574 | 226 | 64712 | 6033880 |
| geometry | 11696 | 1138 | 106836 | 23076072 |
| succession | 2416 | 120 | 65864 | 7493024 |
| integration | 24 | 45 | 53876 | 5772696 |
| kernel | 13233 | 103 | 54920 | 4770704 |

Total subprocess elapsed 2,743 ms; comparable six original suites 2,640 ms (previous single hosted E06 run 2,358 ms); maximum individual RSS 106,836 KiB (104.33 MiB). These are single-run hosted measurements including startup and tests, not controlled performance comparisons. No speedup established; geometry remains a candidate for profiling. Exact public behavior is covered by existing suites, not proven for every possible input. Provisional internal kernel structure and unchanged module-specific limits; no full resource guarantees, model calibration, real-data or physical validation. Concurrent unrelated main changes were reconciled by comparing paths and rebasing prepared blobs without force; all eleven changed blobs matched the prepared version. E08 next: provenance identity registry and stronger adapter contracts.
