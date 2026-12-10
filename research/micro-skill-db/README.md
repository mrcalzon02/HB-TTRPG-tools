# Micro-Skill Database — Ars Minima
Status: experimental research, v0.9. This is the consolidated local entry point, not a production LCI integration.

## Run
Node.js 22 or compatible, no npm packages needed. From the repository root on the ars-minima branch:

```sh
# Unified entry point
node research/micro-skill-db/msdb.mjs --selftest
node research/micro-skill-db/msdb.mjs --list
node research/micro-skill-db/msdb.mjs --run math.mul@1 '[3,4]'
node research/micro-skill-db/msdb.mjs --expr '2+3(4^2-1)'
# Original module entry points remain available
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

- v0.5 [unified facade](msdb.mjs): backend-aware discovery, execution dispatch, selected-output ancestor extraction, versioned in-memory macro registration and receipt validation.

- v0.6 [persistent store](msdb-store.mjs): immutable SHA-256 objects, versioned references, audit, explicit orphan recovery, saved-macro search and dispatch.

- v0.7 [recursive composition](msdb-compose.mjs): immutable macro references, runtime source fingerprint, typed dependency expansion, composition audit and recovery preflight.

- v0.8 [portable capability bundles](msdb-bundle.mjs): complete pinned dependency closure, bundle and record integrity, destination preflight, immutable incremental import and explicit retry.

- v0.9 [threshold equivalence](msdb-threshold.mjs): exact integer-lattice normal forms, exhaustive finite Boolean-output equivalence, counterexamples and coordinated scaling/bias sweeps.

## Local persistent capability library

Use an explicit local database directory (not the source repository). No external service or authorization is required after source installation. For example:

```sh
node research/micro-skill-db/msdb-store.mjs --selftest
node research/micro-skill-db/msdb-store.mjs --list ./local-msdb
node research/micro-skill-db/msdb-store.mjs --save ./local-msdb macro.multiply_add@1 graph.json
node research/micro-skill-db/msdb-store.mjs --run ./local-msdb macro.multiply_add@1 '[3,4,2]'
node research/micro-skill-db/msdb-store.mjs --audit ./local-msdb
# To explicitly recover an orphan reported by the audit:
# node research/micro-skill-db/msdb-store.mjs --recover ./local-msdb SHA256_HASH
```

Example graph.json (three scalar inputs restricted to [-5,5]):

```json
{"inputs":[{"type":"integer","shape":[],"encoding":"scalar","min":-5,"max":5},{"type":"integer","shape":[],"encoding":"scalar","min":-5,"max":5},{"type":"integer","shape":[],"encoding":"scalar","min":-5,"max":5}],"nodes":[{"id":"product","skill":"math.mul@1","args":["in:0","in:1"]},{"id":"sum","skill":"math.add@1","args":["node:product","in:2"]}],"output":"node:sum"}
```

The store publishes objects/<sha256>.json and refs/<versioned-id>.ref using exclusive temporary files, file fsync and atomic hard-link publication. The two publications are separate: a failure can leave an orphan. Audit reports orphans, pending files and corruption without deleting them. Recovery is explicit and cannot overwrite a conflicting reference. SHA-256 identifies exact serialized record bytes, not semantic equivalence or authorization. Directory fsync is skipped on Windows; actual power-loss durability, Windows and multi-process behavior remain untested. The store assumes a trusted local directory and a hard-link-capable filesystem.

## Recursive persistent composition

For a database containing composed records, use the v0.7 interface instead of the older v0.6 CLI (the old CLI does not recognize composed records).

```sh
node research/micro-skill-db/msdb-compose.mjs --selftest
node research/micro-skill-db/msdb-compose.mjs --save ./local-msdb macro.multiply_add@1 graph.json
node research/micro-skill-db/msdb-compose.mjs --list ./local-msdb
node research/micro-skill-db/msdb-compose.mjs --compose ./local-msdb macro.layered@1 composition.json
node research/micro-skill-db/msdb-compose.mjs --inspect ./local-msdb macro.layered@1
node research/micro-skill-db/msdb-compose.mjs --run ./local-msdb macro.layered@1 '[3,4,2,5]'
node research/micro-skill-db/msdb-compose.mjs --audit ./local-msdb
```

Example composition.json, using the graph.json above. Replace REPLACE_WITH_HASH with the actual hash returned by --save or --list.

```json
{"inputs":[{"type":"integer","shape":[],"encoding":"scalar","min":-5,"max":5},{"type":"integer","shape":[],"encoding":"scalar","min":-5,"max":5},{"type":"integer","shape":[],"encoding":"scalar","min":-5,"max":5},{"type":"integer","shape":[],"encoding":"scalar","min":-5,"max":5}],"nodes":[{"id":"inner","skill":"macro.multiply_add@1","hash":"REPLACE_WITH_HASH","args":["in:0","in:1","in:2"]},{"id":"difference","skill":"math.sub@1","args":["node:inner","in:3"]}],"output":"node:difference"}
```

Compositions reference exact stored record hashes and versioned IDs. The runtime pin is a SHA-256 fingerprint of all seven participating module source files. Changing any of those files blocks existing composed records until explicitly re-registered under a new version. This is an intentionally strict prototype policy; no migration or compatibility negotiation yet. It does not authenticate publishers, pin the Node executable or retroactively pin v0.6 extracted records when run alone. Composition requires range-proven inputs and validates every macro boundary before flattening. Maximum recursion depth 12, visits 256, expanded nodes 128, calls per manifest 128. The dependency audit distinguishes missing or mismatched dependencies from valid closures. Recovery checks the closure before publishing a missing reference.

## Offline capability transfer

Use the same runtime version on both systems. A bundle is a data-only JSON document; it does not contain executable modules, learned weights, or credentials.

```sh
node research/micro-skill-db/msdb-bundle.mjs --selftest
node research/micro-skill-db/msdb-bundle.mjs --export ./local-msdb macro.layered@1 layered.bundle.json
node research/micro-skill-db/msdb-bundle.mjs --preflight ./worker-msdb layered.bundle.json
node research/micro-skill-db/msdb-bundle.mjs --import ./worker-msdb layered.bundle.json
node research/micro-skill-db/msdb-compose.mjs --run ./worker-msdb macro.layered@1 '[3,4,2,5]'
```

Export refuses to overwrite an existing file. The bundle includes a strict participating-runtime fingerprint, root identity/hash, dependency-first records, each exact serialized record hash, and a hash of the complete bundle body. Import verifies closure, order, hashes, contracts, and destination conflicts before publishing records. Limits: 8 MiB bundle, 1 MiB per record, 129 records, depth 12, plus the existing composition limits. Identical records are reused. Publication is atomic per individual immutable object/reference, not across the bundle; a partial import may remain after an I/O failure. Retry the same bundle to reuse completed entries. Preflight is not a lock; concurrent conflicts still fail closed at publication. No signatures, authorization, migration, automatic synchronization or untrusted-code sandbox are provided. A copied bundle requires an independently installed compatible runtime. The seven-module execution fingerprint does not include the transfer utility itself.

## Threshold equivalence and mutation analysis

```sh
node research/micro-skill-db/msdb-threshold.mjs --selftest
node research/micro-skill-db/msdb-threshold.mjs --sweep logic.ge@1
node research/micro-skill-db/msdb-threshold.mjs --sweep logic.and@1
```

For single-threshold units with dyadic coefficients and bounded scalar integer/bit inputs, scale all coefficients onto an integer lattice. Divide the weight vector by its positive greatest common divisor g and use the integer threshold ceil(-bias/g). A matching normal form proves the same decision function, provided the conservative binary64 exactness bound holds. Different forms are not evidence of inequivalence by themselves. Finite-domain enumeration (up to 65,536 cases and a 2,000,000-parameter-operation budget) compares actual binary64 Boolean outputs; an oversized domain remains inconclusive. No candidate is automatically registered or promoted.

A coordinated sweep evaluates 24 scale/bias combinations per skill. For comparison, 13 equivalent and 11 inconclusive; for Boolean AND, 13 equivalent and 11 counterexamples. These are configuration counts, not training steps or estimates of generalization.

Native CI: [Ars Minima workflow](../../.github/workflows/ars-minima-native.yml) runs on the research branch with Ubuntu and Windows, Node 22, and the real composition/storage/bundle and threshold selftests. Workflow added at 5092dc8cb69ab807be4854e5cd1ebd8f799cad8f; native qualification verified below.

## Native cross-process qualification

Run `node research/micro-skill-db/msdb-native-test.mjs` using Node.js 22. The dependency-free harness runs the combined and bundle selftests in separate native processes, saves a leaf and composed capability, exports and imports a bundle into a disposable worker store, independently verifies SHA-256 and exact object bytes, compares source/worker executions, tests duplicate reuse, non-overwrite and tamper rejection, and emits a JSON receipt. Temporary stores are removed in a finally block. The existing Ars Minima Linux/Windows matrix invokes this harness and retains the threshold selftest. Native qualification at a9fa119f77ff0be85d4b40a9cee04a12c19e7340 passed on Linux and Windows (Node v22.23.5): 57 harness checks, 24 subprocesses per platform, 41,839 research + 22 storage + 1,350 composition + 366 bundle + 55 threshold checks. [Run 48459249808](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48459249808). These are per-platform counts, not unique discoveries across both platforms. No runtime module or runtime pin is changed.

## v0.10 bounded wide-domain witness search

Run `node research/micro-skill-db/msdb-witness.mjs --selftest` or `node research/micro-skill-db/msdb-witness.mjs --sweep logic.ge@1`. The analyzer retains v0.9 proofs and exhaustive checks, then probes deterministic diagonal, neighboring, endpoint and pairwise inputs when the result is inconclusive. At most 4,096 probes and 2,000,000 parameter operations in this fallback phase; default 1,024 probes. A witnessed difference disproves equivalence; absence of a witness never proves it. The comparison sweep now yields 13 proved and 11 counterexamples, zero inconclusive; AND remains 13 proved and 11 counterexamples. Example: [0,0] with bias -0.25 changes >= from true to false. Multilayer exhaustive checking succeeds on a 25-case narrow domain, while a wide-domain equivalent two-layer configuration remains inconclusive. No candidate is promoted; no runtime fingerprint changes. 39 fixture assertions passed using retrieved neural/threshold functions with imports and CLI wrappers removed; native CI pending.

## Evidence ledger
| Module | Assertions per selftest |
|---|---:|
| v0.1 | 4,872 |
| v0.2 | 2,717 |
| v0.3 | 22,291 |
| v0.4 | 9,275 |
| v0.5 | 2,684 |
| Prior research assertion total | 41,839 |
| v0.6 local filesystem fixture assertions | 22 |
| v0.7 composition fixture assertions | 1,350 |
| v0.1–v0.5 + v0.7 research assertions | 43,189 |
| v0.8 bundle fixture assertions | 366 |
| v0.9 threshold assertions | 55 |
| v0.10 witness assertions | 39 |
| Cumulative research assertions (excluding v0.6 filesystem fixture and native harness) | 43,649 |
| Native cross-process harness checks | 57 |

Checkpoint 62f61abc0183db3de70882478a49f988b85c9787. All five selftest bodies ran against GitHub-retrieved source in an isolated JavaScript environment with imports/CLI wrappers removed and dependencies explicitly bound. 41,839 assertions passed. Earlier module Node CLI/ESM entry points and CI remain unverified. v0.6 source at 5495e1958f1738620caaa73a4b5c5a30705d28b5 was syntax-checked and imported in Node.js v22.16.0. Its 22 filesystem assertions passed using an injected fixture facade; the tested local Git blob f9f2a280a8cd2ee0f459bd7c7b514e5aff053c78 matches GitHub readback. Real v0.5 facade plus v0.6 store CLI integration was not run because the container cannot resolve GitHub. The extraction experiment tested 1,331 input combinations against the selected original output, plus 1,331 registered-macro executions.

v0.7 checkpoint 91b1ff2875059d30ddcd0f2853cff5307b278f82: 1,350 composition assertions passed against retrieved committed source using actual v0.1–v0.5 functions and an injected in-memory store fixture with synthetic hashes. The 41,839 previous research assertions passed again. The real filesystem and SHA-256 composition integration, native CLI, runtime fingerprint calculation, and changed v0.6 object-lookup path are not independently executed. Local Node v22.16.0 is present but GitHub DNS resolution still fails. The combined native test entry point is included, not yet verified.

v0.8 checkpoint ae59f04c078687866b57f3c9e7ab62eeb311c627: 366 new assertions passed using the retrieved v0.1–v0.7 execution functions, an injected memory store and a deterministic synthetic digest (not SHA-256). A three-record dependency closure round-tripped, with 343 input combinations matching the reference. Tampering, missing/extra records, duplicate IDs, order mismatch, runtime mismatch, conflict and simulated interrupted import were exercised. The 41,839 v0.1–v0.5 assertions also passed again. The native SHA-256, filesystem and CLI paths are included but not independently run in this cycle. The 1,350 v0.7 assertions are carried forward from their previous run.

v0.9 checkpoint 5d17e7b5b47ffece6e9fa8bb6c3c5b3422e21d9c: 55 assertions passed using retrieved neural registry and authored threshold code in isolated JavaScript. Earlier assertion totals are carried forward, not rerun in this iteration. Native CI configured; no run confirmed yet.

## Research boundaries
- Hand-authored neural circuits, not trained models. Runtime reference oracles are retained.
- Algebraic equivalence is not a proof of equal floating-point behavior or equal intermediate contracts.
- Finite perturbation tests do not prove arbitrary weight redundancy. Threshold networks are excluded from polynomial analysis; v0.9 adds a separate bounded threshold proof and finite-enumeration method.
- The affine fusion experiment reduced 9 stored parameters to 4, with 9,261 tested input combinations. No measured speedup is claimed.
- Static trusted experimental inputs only; no untrusted model sandbox.
- The facade unifies access, not the underlying registries. Extracted macro records can now be registered persistently through the v0.6 store adapter; no signed receipts, automatic semantic skill recognition, or live LCI deployment. The extraction sourceRevision identifies the fixed base used for this research implementation, not a cryptographic signature or dynamic graph provenance.

## Consolidated development queue
1. [Initial implementation complete] Unified discovery/execution facade and single test entry point; native Node/CI verification passed for v0.1–v0.9.
2. [Initial implementation complete] Selected-output subgraph extraction and in-memory macro registration. Persistent registry and exact-byte SHA-256 IDs implemented in v0.6; recursive stored macro composition and strict runtime source pinning implemented in v0.7. Dependency-aware portability implemented in v0.8. Native combined CLI and filesystem/SHA integration passed. Next add explicit version migration and independently verify artifact provenance.
3. [Initial implementation complete] Exact bounded Boolean/threshold equivalence in v0.9. v0.10 adds bounded wide-domain counterexample search; next add multi-layer threshold reasoning, stronger polynomial budgets and adversarial tests.
4. [Initial coordinated sweep implemented] Extend mutation searches to broader coordinated changes, pruning and holdout verification; preserve domain contracts.
5. Add cosine and vector configurations with explicit error tolerances and representation adapters.
6. Evaluate learned subnetworks, DNWLE/InterLat adapters, and LCI distribution only after independent execution tests.

Keep this queue updated rather than creating parallel roadmaps. Do not promote experimental configurations solely on successful sample tests.
