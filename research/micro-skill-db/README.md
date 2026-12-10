# Micro-Skill Database — Ars Minima
Status: experimental research, v0.4. This is the consolidated local entry point, not a production LCI integration.

## Run
Node.js 22 or compatible, no npm packages needed. From the repository root on the ars-minima branch:

```sh
node research/micro-skill-db/msdb-pilot.mjs
node research/micro-skill-db/msdb-precedence.mjs --selftest
node research/micro-skill-db/msdb-neural.mjs --selftest
node research/micro-skill-db/msdb-structure.mjs --selftest
node research/micro-skill-db/msdb-precedence.mjs --plan '2+3(4^2-1)'
node research/micro-skill-db/msdb-precedence.mjs --run '2+3(4^2-1)'
node research/micro-skill-db/msdb-neural.mjs --list square
node research/micro-skill-db/msdb-structure.mjs --sensitivity math.mul@1
```

## Module map
- v0.1 [recursive skill registry](msdb-pilot.mjs): exact and affine modes; explicit fallback; recursive macro DAGs.
- v0.2 [regulatory compiler](msdb-precedence.mjs): integer expression grammar, precedence, associativity, preview and execution traces.
- v0.3 [typed neural registry](msdb-neural.mjs): integer and Boolean ports, square and threshold activations, range inspection and runtime differential checking.
- v0.4 [structural equivalence](msdb-structure.mjs): exact rational polynomial normal form, deterministic mutation counterexamples, range-proven integer affine fusion.

## Evidence ledger
| Module | Assertions per selftest |
|---|---:|
| v0.1 | 4,872 |
| v0.2 | 2,717 |
| v0.3 | 22,291 |
| v0.4 | 9,275 |
| Total | 39,155 |

Checkpoint 0fd7e5cbb9f1dc12aa41c195c9f69b21a1e3e03c. All four selftest bodies ran in an isolated JavaScript environment against GitHub-retrieved source or the newly authored code. The v0.4 selftest was rerun from committed source. The v0.2 expression compiler was also exercised against the real v0.1 backend (result 47). Node CLI/ESM entry points and CI were not run: the local container could not resolve raw.githubusercontent.com.

## Research boundaries
- Hand-authored neural circuits, not trained models. Runtime reference oracles are retained.
- Algebraic equivalence is not a proof of equal floating-point behavior or equal intermediate contracts.
- Finite perturbation tests do not prove arbitrary weight redundancy. Threshold networks are excluded from polynomial analysis.
- The affine fusion experiment reduced 9 stored parameters to 4, with 9,261 tested input combinations. No measured speedup is claimed.
- Static trusted experimental inputs only; no untrusted model sandbox.
- Existing modules remain separate; no live LCI deployment or DNWLE/InterLat adapter.

## Consolidated development queue
1. Unified discovery/execution facade and single test entry point; integrate v0.2, v0.3 and v0.4 without breaking old contracts.
2. Extract reusable subgraphs and register versioned macro-skills with provenance, input/output types, and equivalence receipts.
3. Add exact Boolean/threshold equivalence on bounded domains; strengthen polynomial budgets and adversarial tests.
4. Extend mutation searches to coordinated changes, pruning and holdout verification; preserve domain contracts.
5. Add cosine and vector configurations with explicit error tolerances and representation adapters.
6. Evaluate learned subnetworks, DNWLE/InterLat adapters, and LCI distribution only after independent execution tests.

Keep this queue updated rather than creating parallel roadmaps. Do not promote experimental configurations solely on successful sample tests.
