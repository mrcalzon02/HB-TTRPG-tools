# E07 — internal mathematical kernel consolidation

Base inspected: dca25622a50cdebad746ee84b1af1a9e705a8007. This refactor shares validation and exact rational arithmetic across the six existing modules. It preserves their public schemas, status vocabulary, ordered identity comparison and module-specific limits. No new physical or mathematical law; abstract software engineering only.

## Internal contract

`tools/q-plane/kernel.mjs` is an internal ES module, not a new public API. Canonical rational pairs use BigInt numerator and strictly positive denominator; public rational strings unchanged. Common gcd, normalization, parsing with explicit optional character limit, arithmetic, comparison, floor and ceil. Parsing wrappers preserve geometry's 96-character input limit and transformations' previous unrestricted parser. Internal functions assume valid canonical operands; public validation remains at module boundaries. No new general resource guarantee. Exact keys, dense arrays, plain records, labels, integer ranges, ordered JSON equality and deep freezing are shared. JSON-compatible input contract remains; no hostile objects, cycles or authentication claims.

Changes: transforms and geometry import common rational operations; constraints converts exact integer counts using shared normalization; integration uses signed-safe floor/ceil; all six modules import common validation/status helpers. Dense array validation avoids allocating a temporary index array. No changes to underlying relation, geometry, count or succession models. The public index remains unchanged. Existing input limits and provisional caller-declared bindings preserved.

## Verification

New kernel suite: 13233 in-session assertions across 1,200 large rational fixtures and edge cases. Cross-product identities, canonical form, signed floor/ceil, public arithmetic compatibility and malformed inputs. Executed the new kernel and transformations with import/export wrappers adapted; not standalone Node proof. The CI runner now includes seven suites. Previous E06 independent baseline: 32,995 assertions. Independent E07 CI and measurements must be recorded after successful run; no speedup claim based solely on refactoring. No real-data, complete cross-module validation or physical validation. Next E08 provenance and identity management.
