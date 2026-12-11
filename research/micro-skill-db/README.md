# Micro-Skill Database — Ars Minima
Status: experimental research, v0.59. This is the consolidated local entry point, not a production LCI integration.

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

Run `node research/micro-skill-db/msdb-witness.mjs --selftest` or `node research/micro-skill-db/msdb-witness.mjs --sweep logic.ge@1`. The analyzer retains v0.9 proofs and exhaustive checks, then probes deterministic diagonal, neighboring, endpoint and pairwise inputs when the result is inconclusive. At most 4,096 probes and 2,000,000 parameter operations in this fallback phase; default 1,024 probes. A witnessed difference disproves equivalence; absence of a witness never proves it. The comparison sweep now yields 13 proved and 11 counterexamples, zero inconclusive; AND remains 13 proved and 11 counterexamples. Example: [0,0] with bias -0.25 changes >= from true to false. Multilayer exhaustive checking succeeds on a 25-case narrow domain, while a wide-domain equivalent two-layer configuration remains inconclusive. No candidate is promoted; no runtime fingerprint changes. 39 fixture assertions passed using retrieved neural/threshold functions with imports and CLI wrappers removed; native CI passed (run 48460042423).

## v0.11 native dynamic capability registration

**Architectural requirement:** MSDB is an extensible capability library, not a hard-coded inventory. New authored, generated, discovered, and evolved capabilities must be registrable without modifying engine source. Every candidate carries a versioned identity, provenance, executable definition, typed contract, qualification evidence, and optional neural implementation. Discovery, qualification, and publication are distinct stages. No automatic promotion of unqualified candidates.

The [extension engine](msdb-extension.mjs) implements this requirement for finite scalar integer/Boolean declarative graphs. The extension namespace is `macro.ext.NAME@VERSION` (an immutable store-compatible identity, not a restriction to multi-operation skills). Use a dedicated extension directory, separate from v0.6–v0.8 macro stores. The extension catalog discovers built-ins and registered extensions; a pinned extension can call another extension. Extracted v0.5 graphs can be converted via the programmatic `registerExtracted` API or CLI. No edits to the built-in neural registry are needed.

```sh
node research/micro-skill-db/msdb-extension.mjs --selftest
node research/micro-skill-db/msdb-extension.mjs --register ./local-extensions macro.ext.double@1 double.json
node research/micro-skill-db/msdb-extension.mjs --list ./local-extensions
node research/micro-skill-db/msdb-extension.mjs --inspect ./local-extensions macro.ext.double@1
node research/micro-skill-db/msdb-extension.mjs --run ./local-extensions macro.ext.double@1 '[3]' neural
node research/micro-skill-db/msdb-extension.mjs --audit ./local-extensions
```

Example double.json:

```json
{"description":"Double a bounded integer","provenance":{"origin":"generated","source":"authored arithmetic specification"},"inputs":[{"type":"integer","shape":[],"encoding":"scalar","min":-3,"max":3}],"output":{"type":"integer","shape":[],"encoding":"scalar","min":-6,"max":6},"nodes":[{"id":"d","op":"add","args":["in:0","in:0"]}],"result":"node:d","examples":[{"args":[-3],"expected":-6},{"args":[2],"expected":4}],"neural":{"inputs":[{"type":"integer","shape":[],"encoding":"scalar","min":-3,"max":3}],"output":{"type":"integer","shape":[],"encoding":"scalar","min":-6,"max":6},"topology":[{"weights":[[2]],"bias":[0],"activation":"identity"}]}}
```

Use `--register-extracted DIR ID FILE` with a JSON object containing `record` (a v0.5 extracted macro record) and `examples` (independently supplied expected results). The supported DSL operations are add/sub/mul/neg/ge/eq/and/or/not/select/const and content-pinned call. Optional neural configurations use existing identity/square/threshold activation support. Registration exhaustively evaluates all declared inputs (maximum 4,096 combinations) and verifies supplied examples and optional neural equivalence; total shared qualification work budget 2,000,000 steps, graph nodes 64, dependency depth 8, dependency records 32. Evidence and pins are rechecked on load/execute. Qualification is relative to the declared program and examples, not proof of an independently intended semantic specification. Arbitrary code, new activation types, broad-domain proofs, dynamic extension bundle transport, shared storage with older macros, migration, and automatic semantic recognition are not implemented. Runtime source changes require explicit re-registration; no silent promotion.

v0.11 implementation checkpoint 33c9bee5324217a120029bdc1af595fefe822ebc: 23 assertions passed with retrieved committed source, actual base facade and an injected memory store using synthetic hashes. Three registered capabilities (new program/neural double, recursive quadruple, converted extracted graph) were demonstrated. The previous 41,839 base research assertions were rerun and passed. Native extension workflow added at f07b44537d85fb15f7fb86f1a2177bdeb5e9466c; its result must be read back independently. The earlier native v0.9 Linux/Windows qualification is confirmed by run 48459163713.

## v0.12 portable extension bundles

Use a compatible engine installation on each machine:

```sh
node research/micro-skill-db/msdb-extension-bundle.mjs --selftest
node research/micro-skill-db/msdb-extension-bundle.mjs --export ./local-extensions macro.ext.quadruple@1 quad.json
node research/micro-skill-db/msdb-extension-bundle.mjs --preflight ./worker-extensions quad.json
node research/micro-skill-db/msdb-extension-bundle.mjs --import ./worker-extensions quad.json
```

The data-only bundle preserves versioned identities, exact record hashes, source engine fingerprint and dependency-first definitions. A scratch store independently requalifies every definition before any capability is published to the destination, verifies reconstructed hashes and checks immutable name conflicts. Existing identical records are reused; interrupted publication can be retried. Export refuses to overwrite an existing file. Preflight may create empty catalog directories but does not publish capabilities to the destination. Bundle size is capped at 8 MiB, dependency depth at 8, and records at 32; existing extension qualification limits apply per registration. Publication is not globally transactional or locked, hashes are not signatures, and scratch requalification does not establish intended semantics beyond the declared program and examples. Same-engine transport only: migration across changed engine fingerprints requires a separate explicit protocol. No existing runtime source was modified. Implementation at 23b0de51e9bfa871ce6e7da5a517c20a28636a25; function-body syntax checked, native selftest pending. 

Native v0.10 verification: run [48460042423](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48460042423) completed successfully on Linux and Windows, including witness tests. The v0.11 workflow at 086bde5e206b88182c7938b795da624191a28157 also reported success ([48461167020](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48461167020)).

## v0.13 explicit cross-engine migration

On the original engine checkout, install the compatible migration utility without changing the fingerprinted runtime modules. Capture the root and all pinned dependencies:

```sh
node research/micro-skill-db/msdb-migrate.mjs --capture ./old-extensions macro.ext.quadruple@1 upgrade.json
```

Retain the printed capsule hash from the trusted source separately. On the new engine, using a separate destination directory:

```sh
node research/micro-skill-db/msdb-migrate.mjs --plan ./new-extensions upgrade.json EXPECTED_CAPSULE_HASH
node research/micro-skill-db/msdb-migrate.mjs --migrate ./new-extensions upgrade.json EXPECTED_CAPSULE_HASH
```

The capsule includes the old engine fingerprint, dependency closure and exhaustive reference outputs (program and optional neural backend). The target increments each version by one, remaps dependency IDs and hashes in dependency-first order, requalifies in scratch storage and compares every recorded output before destination publication. Version collisions, identical engine pins, reference mismatches, malformed capsules and immutable destination conflicts fail closed. The JSON lineage receipt includes old/new IDs and hashes, both engine pins, source capsule and bundle hashes, target bundle hash and tested case count. Save the receipt externally; it is not automatically persisted. The old store and capsule are retained. Retry reuses identical published records.

Limits: 256 input combinations total across the closure, 8 MiB capsule, existing extension registration and bundle limits. This conservative cap limits repeated per-input requalification; there is no broad-domain migration proof, arbitrary schema conversion or support for changing definitions. Hashes provide integrity, not authentication; use a trusted source runtime and independently communicated capsule hash. The test uses the same implementation with distinct test pins, not two genuinely changed engine implementations. No runtime fingerprint bypass or existing runtime changes. Implementation at facac13d67f69e312c5cd506fb932ac22f2df05b; function-body syntax checked; native CI pending.

Native v0.12 qualification: [run 48461487170](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48461487170) passed on Ubuntu and Windows, including 20 extension-bundle checks and all earlier tests. The cumulative count excludes the 22 storage checks and 57 native harness checks.

## v0.14 candidate pipeline and verified affine synthesis

The [candidate pipeline](msdb-candidate.mjs) separates qualification from publication. It uses a read-through overlay on the existing extension store: existing dependencies remain available, but candidate writes are intercepted. No capability is published during preview. Destination directories may be created.

```sh
node research/micro-skill-db/msdb-candidate.mjs --selftest
node research/micro-skill-db/msdb-candidate.mjs --qualify ./local-extensions macro.ext.example@1 definition.json report.json
node research/micro-skill-db/msdb-candidate.mjs --generate-affine ./local-extensions macro.ext.affine@1 definition.json affine-report.json
node research/micro-skill-db/msdb-candidate.mjs --publish ./local-extensions affine-report.json
```

The affine generator evaluates the declared program at the lower corner of its finite integer input domain and at neighboring basis points, derives a candidate single-layer identity-activation network, and submits it to exhaustive qualification over the complete declared domain. Singleton input dimensions receive zero weights. Nonlinear programs are not presumed to be affine: a failed equivalence check returns a rejected candidate and reason, without publishing it. This is deterministic synthesis from a supplied executable specification, not discovery from arbitrary neural weights or a learned model.

Reports retain the candidate definition, engine fingerprint, expected immutable record hash and qualification evidence. Explicit publication verifies report integrity, reruns qualification against current dependencies, checks the immutable identity, and verifies the resulting record hash. Report hashes do not authenticate publishers; this is a trusted-local pipeline. Existing extension runtime sources are unchanged, preserving their fingerprint. Affine generation currently targets previously unused identities; publishing an identical qualified report is idempotent. Work limits and semantics are inherited from the extension engine. No arbitrary executable code or automatic promotion.

v0.14 checkpoint c0c88f363b01d2cece359deb320ff92ae1a77cdc: 68 assertions passed against retrieved extension/neural source with a memory store and synthetic digest. The synthesized network for 2a+b has weights [2,1] and bias 0, passed all 49 input cases, and was explicitly published; a nonlinear multiplication candidate was rejected with counterexample [-2,-2], expected 4, actual 3. A subsequent capability reused the published skill. Two skills were published in the fixture. Native CI added at a554e46a0cd750d06728141741f0dc9e1d5e6117; pending independent result verification.

Native verification update: v0.12 extension bundle transfer and recovery passed on both Ubuntu and Windows ([run 48461487170](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48461487170)), including all earlier integration steps.

## v0.15 nested cosine experimental qualification

```sh
node research/micro-skill-db/msdb-cosine.mjs --selftest
node research/micro-skill-db/msdb-cosine.mjs --qualify ./local-extensions macro.ext.example@1 config.json
```

The adapter evaluates bounded scalar affine/cosine layers, decodes to integer or Boolean values with an explicit absolute residual tolerance (0 through 0.25), and exhaustively compares against a qualified extension program. A report includes reference identity/hash, parameter count, cosine count, layer count, tested domain coverage, maximum observed residual and first rejection witness. Limits: 4,096 candidate input combinations, 2,000,000 candidate parameter operations, 16 layers, width 32, phase/intermediate magnitude 1e6; reference execution has its own existing qualification costs. The candidate parameter budget does not bound total oracle work. The implementation is experimental and does not publish cosine weights or change existing runtime fingerprints.

Three hand-authored examples: XOR (cos(pi*(a+b)), then (1-z)/2), nested bit identity (cos(pi*x), then cos(pi*(z+1)/2), then (1+z)/2), and bounded signed integer parity (cos(pi*x), then (1-z)/2). Across 4, 2 and 9 cases respectively, decoded outputs match independent fixture oracles; maximum observed residual was zero on the fixture platform. Inversion and bias drift are rejected. 29 checks passed using an injected independent oracle/store fixture, not the actual extension runtime. Native real-store qualification passed on both platforms (run 48466243582). Implementation at 6122b7424b92e9386dfb881249d6aed1870c75a4. No continuous-domain proof, learned model, vector support, evolutionary training or automatic publication is claimed.

Native verification: [v0.13 run 48462618889](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48462618889) passed on Linux and Windows, including 18 migration checks using distinct test pins with the same implementation. [v0.14 run 48462804716](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48462804716) reported success including candidate qualification.

## v0.16 quadratic graph-to-neural synthesis

The [quadratic generator](msdb-quadratic.mjs) propagates exact BigInt polynomial coefficients through declarative integer add, sub, neg, mul and const nodes. Supported intermediate polynomial degree is at most two; coefficient magnitudes are capped at 1,000,000. Unsupported operations or higher degrees are explicitly rejected. The generator builds square-activation hidden units and an identity output using shared diagonal terms or polarization, choosing the smaller supported hidden layer. Affine results use one identity layer. Every candidate must pass the existing exhaustive finite-domain qualification pipeline before explicit publication.

```sh
node research/micro-skill-db/msdb-quadratic.mjs --selftest
node research/micro-skill-db/msdb-quadratic.mjs --generate ./local-extensions macro.ext.product@1 product.json product-report.json
node research/micro-skill-db/msdb-candidate.mjs --publish ./local-extensions product-report.json
```

Example product.json:

```json
{"description":"Bounded integer product","provenance":{"origin":"authored","source":"multiplication specification"},"inputs":[{"type":"integer","shape":[],"encoding":"scalar","min":-3,"max":3},{"type":"integer","shape":[],"encoding":"scalar","min":-3,"max":3}],"output":{"type":"integer","shape":[],"encoding":"scalar","min":-9,"max":9},"nodes":[{"id":"m","op":"mul","args":["in:0","in:1"]}],"result":"node:m","examples":[{"args":[2,3],"expected":6},{"args":[-2,3],"expected":-6}]}
```

At e0339fa6f1f70978838f3b821a18021d16f6e8a1, 116 assertions passed against committed source with the actual extension/candidate engines and a memory-backed store using a synthetic digest. The product uses 9 stored parameters (two square units); the mixed quadratic ab+a²−2b+3 uses 17 parameters. Each passed 49 input cases, then was explicitly published and retested. Cubic degree was rejected; a zero polynomial and affine simplification were qualified without publication. The selected construction minimizes hidden units only between two available templates, not all possible architectures. No new runtime activation types, automatic promotion, learned-weight discovery, arbitrary polynomial depth or live LCI integration. Existing runtime pins are unchanged.

Native verification update: [run 48462804716](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48462804716) passed on Ubuntu and Windows, including v0.13 migration and v0.14 candidate synthesis. The new quadratic step was added to the same matrix at a333762dda1e36f20d6899715dd0d96fe3c1196e; v0.16 native qualification passed on both platforms (run 48466243582).

## v0.17 multi-architecture synthesis and selection

The [selector](msdb-selector.mjs) evaluates affine, quadratic, supplied neural, Boolean minterm and bounded Boolean threshold candidates using the same finite-domain qualification pipeline. Only fully qualified candidates are ranked. Identical neural configurations are deduplicated. The objective can be stored parameter count, estimated dense operations, or layer count, with deterministic tie breaks. Dense operation estimates count weight multiplications, additions and non-identity activations, not measured latency, requalification costs or hardware overhead.

```sh
node research/micro-skill-db/msdb-selector.mjs --selftest
node research/micro-skill-db/msdb-selector.mjs --select ./local-extensions macro.ext.selected@1 definition.json parameters selected-report.json
node research/micro-skill-db/msdb-candidate.mjs --publish ./local-extensions selected-report.json
```

Boolean synthesis constructs a threshold detector for each true minterm and combines them with a threshold OR. For up to six Boolean inputs it also searches a bounded single-threshold family (weights 0, ±1, ±2; integer biases within ±2n; maximum 20,000 attempts). A failed bounded search is not a proof of nonrepresentability. Constants are handled by a threshold unit. If no supported neural candidate qualifies, the original qualified program is retained as an explicit fallback. The selector does not publish automatically. The optional report file contains the winner or fallback; inspect the selection output before publishing. Cosine candidates remain experimental and outside this publication-capable selector. No runtime source fingerprint changes.

At 0c194d786ffa88d364a763e1de605479b41110e4, 24 assertions passed using retrieved neural, extension, candidate and quadratic sources with a memory-backed store and synthetic digest. Addition selected affine (3 parameters), multiplication quadratic (9), Boolean AND a single threshold (3), XOR a two-layer minterm network (9), and a cubic expression retained its program fallback. The XOR winner was explicitly published in the fixture and executed across all four inputs. A supplied incorrect network was rejected; duplicate affine/quadratic configurations were identified. Native selector CI added at 097b701c81f1de4337c481d3df0708ae2f940cd3; both platforms passed (run 48467618860).

Native verification update: [run 48466321425](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48466321425) passed on Windows and Ubuntu, including both quadratic synthesis and experimental nested cosine qualification.

## v0.17 immutable experimental cosine candidate library

```sh
node research/micro-skill-db/msdb-cosine-library.mjs --selftest
node research/micro-skill-db/msdb-cosine-library.mjs --preview ./cos-candidates ./local-extensions cos.example@1 macro.ext.example@1 config.json > candidate-report.json
node research/micro-skill-db/msdb-cosine-library.mjs --publish ./cos-candidates ./local-extensions candidate-report.json
node research/micro-skill-db/msdb-cosine-library.mjs --inspect ./cos-candidates ./local-extensions cos.example@1
node research/micro-skill-db/msdb-cosine-library.mjs --run ./cos-candidates ./local-extensions cos.example@1 '[true,false]'
node research/micro-skill-db/msdb-cosine-library.mjs --audit ./cos-candidates ./local-extensions
```

Separate experimental namespace and directory. Preview qualifies against the existing program reference without publishing a candidate. Explicit publication requalifies and writes an immutable versioned report using exclusive temporary creation, file fsync and hard-link publication. Repeating identical publication is idempotent; a different report at the same ID fails. Every read verifies the report hash, engine/adapter source pin, reference content hash and full finite-domain qualification evidence; execution additionally checks the actual result against the program oracle. Audit exposes blocked and pending entries without deleting them. Report files are limited to 1 MiB, audits to 1,024 directory entries, and the earlier cosine qualification limits remain in force. The report pin includes the cosine adapter and library source; upgrading either requires fresh qualification. This is a trusted local experimental catalog, not a replacement for the extension store, a signed distribution format or a speed-optimized backend. Windows directory fsync is skipped; actual power-loss recovery is not established. Exact report equality can reject otherwise valid configurations with platform-dependent residuals. CLI preview uses stdout redirection; use a fresh report path.

Implementation at 7d5ffa11899775043ca62b2b20a66fc1f38a7381. Function-body syntax checked with the module URL substituted; native filesystem selftest passed on both platforms (run 48467618860). Existing engine and cosine adapter sources unchanged. Native v0.15 cosine and v0.16 quadratic synthesis steps both passed on Linux and Windows in [run 48466243582](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48466243582).

## v0.18 shared-layer vector cosine qualification

```sh
node research/micro-skill-db/msdb-vector.mjs --selftest
node research/micro-skill-db/msdb-vector.mjs --qualify ./local-extensions vector.json
```

A vector configuration contains common scalar input ports, shared affine/cosine layers, and an ordered tuple of two to eight named output coordinates. Each coordinate specifies its scalar output port, residual tolerance, reference capability ID and exact immutable reference hash. The final layer has one row and bias per output. Qualification projects each coordinate to the existing scalar cosine checker, then independently evaluates the shared multi-output network against all reference programs on every declared input combination. The vector's ordered results, residuals and intermediate layer traces are available programmatically. The 4,096-case and 2,000,000 candidate-parameter-operation budgets include scalar projections plus joint execution, not total reference qualification work.

Initial experiment: XOR and XNOR share cos(pi*(a+b)), followed by distinct affine output decoders. Separate scalar configurations store 10 parameters; the shared configuration stores 7 (30% reduction), and evaluates one cosine instead of two per joint inference. These are structural counts, not measured runtime speedup. Both coordinates and all four joint input combinations matched independent fixture oracles. Inverted output, wrong reference hash, malformed output shape, duplicate coordinate name, numerical drift and invalid inputs are rejected. 20 checks passed using retrieved scalar cosine functions and a synthetic independent oracle/store fixture. Native extension-store CI passed on both platforms (run 48468141373). Implementation at 7d68a11ea838dcb298ec2f976593b794a22b5c3d.

This is a tuple of bounded discrete outputs, not general tensors or continuous-vector equivalence. It does not publish vector weights into the scalar cosine catalog or extension database. Existing engine fingerprints remain unchanged; no trained network or live LCI deployment is claimed.

Native verification: [run 48467618860](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48467618860) passed on both Windows and Ubuntu, including 18 persistent cosine library assertions and 24 selector assertions. The concurrent selector and cosine library both used the v0.17 label; they are separate modules and counted separately.

## v0.19 capability-preserving structural evolution

The [evolution engine](msdb-evolve.mjs) applies bounded deterministic greedy search to an already qualified neural seed. It generates individual node pruning, identical-unit merging with outgoing weight consolidation, affine-layer fusion, coordinated square and threshold rescaling, and zero-weight/bias candidates. Every proposal must pass the existing exhaustive finite-domain program/neural qualification before ranking. The lexicographic objective is stored parameters, estimated dense operations, layers, nonzero weights, then absolute parameter magnitude. Identical topology proposals are skipped. Improvement lineage and rejection reasons are retained in the evolution output; the winner is a normal candidate report, not automatically published.

```sh
node research/micro-skill-db/msdb-evolve.mjs --selftest
node research/micro-skill-db/msdb-evolve.mjs --evolve ./local-extensions macro.ext.optimized@1 seed.json optimized-report.json
node research/micro-skill-db/msdb-candidate.mjs --publish ./local-extensions optimized-report.json
```

Use a fresh versioned identity and a declarative definition or a candidate report containing a neural seed. If a candidate report is used, its definition is treated as a new proposal and independently qualified; it is not a trusted provenance receipt. Default limits: 128 evaluated candidates and 8 rounds; configurable API bounds 256 and 16. The additional 20-million estimated qualification-work cap counts candidate parameters plus program nodes times domain cases; it is not a hard wall-clock or total dependency/audit-work bound. Existing extension limits still apply. The complete evolution output includes all considered mutations and lineage; the optional output file contains only the winner report. No genetic population, crossover, randomized training, universal equivalence, global optimality, measured speedup, or automatic publication is claimed. No fingerprinted runtime module changed.

At 9c7516eabdb1d0f2b8fc6e7a23a96e5effa422e2, 77 fixture assertions passed using retrieved actual neural, extension, candidate and selector functions with a memory-backed store and synthetic digest. Doubling: 10 to 2 parameters, 12 to 2 estimated operations, 7 input cases. Product: 17 to 9 parameters, 28 to 14 estimated operations, 49 input cases. AND threshold: [8,8], bias -16 became [1,1], bias -2 in three rounds, with unchanged topology; the round budget stopped further search. Across the three experiments 81 unique candidate evaluations included 56 rejections. The doubling/product winners were explicitly published and executed over their full declared domains in the fixture. Native evolution CI added at e6efb9a4fb30be64fc7e9edc34b2702ccfedfb29; result pending.

Native verification update: [run 48467570032](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48467570032) confirmed selector success on Windows and Ubuntu. [Run 48468141373](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48468141373) confirmed the v0.18 vector step on both platforms.

## v0.20 shared cosine vector structural compression

```sh
node research/micro-skill-db/msdb-vector-compress.mjs --selftest
node research/micro-skill-db/msdb-vector-compress.mjs --compress ./local-extensions vector.json compressed.json
```

The compressor proposes removal of hidden units, merging identical affine/cosine units, and merging cosine units whose entire affine phase (weights and bias) is sign-inverted. Cosine is even, so the latter is a candidate for sharing; successor weights are combined and the redundant column removed. Floating-point differences are not assumed away: each accepted change must pass the existing independent-coordinate and joint finite-domain qualification. Greedy ranking minimizes stored parameter count. The initial configuration is retained unchanged. Reports include the accepted lineage, rejected attempts and witnesses, structural counts and stop condition. Default 64 candidate attempts and 8 rounds, capped at 128 and 16 respectively; estimated candidate work capped at 20 million parameter operations, excluding reference execution overhead. No automatic publication, continuous-domain proof, global optimum or measured speedup.

The four-unit XOR/XNOR fixture compressed from 22 to 7 parameters (68.18% reduction), and four cosine activations to one (75% reduction), across three accepted changes: sign-symmetric merge, identical merge and pruning. Ten candidates were evaluated; four were rejected. All four joint inputs matched the original independent reference programs. 21 assertions passed using retrieved cosine/vector functions with synthetic oracle/store fixtures; native qualification pending. Implementation at d0f835ae3e47324d28c9cc2eadbad9f1c41a54c1. No existing runtime sources or fingerprints changed.

Native v0.18 vector qualification passed on Windows and Ubuntu ([run 48468141373](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48468141373)). Concurrent scalar structural evolution v0.19 is retained separately; this module addresses experimental cosine/vector compression rather than replacing it.

## v0.21 persistent vector capability library

```sh
node research/micro-skill-db/msdb-vector-library.mjs --selftest
node research/micro-skill-db/msdb-vector-library.mjs --preview ./vectors ./local-extensions vec.example@1 vector.json original-report.json
node research/micro-skill-db/msdb-vector-library.mjs --publish ./vectors ./local-extensions original-report.json
node research/micro-skill-db/msdb-vector-library.mjs --compress-preview ./vectors ./local-extensions vec.example@2 vector.json compressed-report.json
node research/micro-skill-db/msdb-vector-library.mjs --publish ./vectors ./local-extensions compressed-report.json
node research/micro-skill-db/msdb-vector-library.mjs --inspect ./vectors ./local-extensions vec.example@2
node research/micro-skill-db/msdb-vector-library.mjs --run ./vectors ./local-extensions vec.example@2 '[true,false]'
node research/micro-skill-db/msdb-vector-library.mjs --audit ./vectors ./local-extensions
```

A separate experimental vector catalog preserves immutable versioned configuration reports, coordinate names and contracts, pinned reference identities, full joint qualification evidence, and SHA-256 report integrity. Explicit publication reruns qualification; a changed report cannot overwrite an existing identity. Compression preview produces a qualified successor candidate and a separate structural compression receipt, without publishing either automatically. Save the compression receipt separately if lineage is needed: it is returned by preview but not embedded in the candidate record. Publication uses exclusive temporary-file creation, file fsync and hard-link publication; directory fsync is skipped on Windows. Audit identifies blocked or pending records; every execution requalifies and compares the joint result against all scalar program references. The adapter pin includes the established engine pin and scalar cosine, vector and vector-library sources. Reports are limited to 1 MiB; audit to 1,024 entries. This is a trusted local catalog, not signed distribution or production LCI integration. Exact evidence equality can reject platform-dependent residual changes. Hard-link support is required, and actual power-loss durability is not established.

The native selftest is designed to retain original and compressed XOR/XNOR variants (17 and 7 parameters), execute the successor across all four inputs, and reject identity conflicts, altered evidence, reference mismatches and changed adapter pins. Implementation at dd0d170487b1b5f5e2a0acb3a87e617151628a45; function-body syntax checked with module URL substituted, native execution passed (23 checks on both platforms, run 48468935945). Existing runtime fingerprints unchanged.

Native v0.20 compression verification: [run 48468568675](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48468568675) passed on Windows and Ubuntu, including all preceding regression tests.

## v0.22 seeded population-based neural evolution

The [population engine](msdb-population.mjs) extends v0.19 structural mutations with deterministic seeded proposal ordering, row-level crossover between identical layer shapes and activations, bounded weight/bias perturbations, elitist survival, and topology-signature diversity retention. All surviving individuals pass full existing finite-domain qualification. Diversity is based on activation and dimension signatures, not a proof of behavioral or representational diversity. Crossover between incompatible shapes is rejected. The winner is a regular candidate report and is not automatically published.

```sh
node research/micro-skill-db/msdb-population.mjs --selftest
node research/micro-skill-db/msdb-population.mjs --search ./local-extensions macro.ext.population@1 seed.json winner-report.json 9876
node research/micro-skill-db/msdb-candidate.mjs --publish ./local-extensions winner-report.json
```

API defaults: population 6, generations 6, candidates 192, seed 12345. Bounds: population 2–12, generations 1–16, evaluated candidates 1–384, unsigned 32-bit seed; each parent contributes at most 128 structural proposals per generation. Buffered topology JSON character count is capped at 8 Mi characters per generation; this is not an actual heap-memory bound. Qualification estimate capped at 20 million parameter/node-case units, excluding dependency, audit and other overhead. The report retains generation membership, parent serials, methods, rejected reasons, evaluation counts and termination condition. The optional winner file contains only the candidate report. Exact reproducibility was tested within one fixture environment with a fixed seed; no cross-platform bitwise determinism claim.

At 2a7357bb598b62d84f556726d15188e247c3400a, 41 assertions passed against committed source with actual existing qualification and mutation functions, an in-memory store and synthetic digest. The product experiment (seed 9876, 8 generations, population 6) evaluated 189 distinct candidates, qualified 46 and rejected 143, including 9 evaluated crossover proposals. Three topology signatures survived from generation 2 onward. Parameters fell from 17 to 9, estimated dense operations from 28 to 14; the winner was published and independently executed across all 25 declared inputs in the fixture. A repeated seeded run returned an identical report. Native population CI added at 9ba4988ab8b04486723313743e59ae7d87b76963; native qualification passed on both platforms (run 48469127086). No fingerprinted runtime changes, measured speedup, global optimum or performance beyond the finite domain claimed.

## v0.23 seeded vector cosine population evolution

```sh
node research/micro-skill-db/msdb-vector-population.mjs --selftest
node research/micro-skill-db/msdb-vector-population.mjs --search ./local-extensions vec.example@3 seeds.json winner-report.json 9876
node research/micro-skill-db/msdb-vector-library.mjs --publish ./vectors ./local-extensions winner-report.json
```

Accepts one or more independently qualified seed configurations (or existing candidate report configurations) with identical input/output contracts and reference pins. Seeded proposal ordering combines structural merges/pruning, cosine phase inversion, compatible row crossover and parameter perturbation. Only fully qualified joint-output candidates enter the population. Elite ranking prioritizes parameters, cosine count and depth; alternative topology signatures are retained before filling remaining slots. The winner may be exported as a standard vector candidate report for explicit publication. The full evolutionary receipt is returned separately on stdout, not stored in the candidate record.

Defaults: RNG seed 9876, population 6, generations 6, candidates 128. Bounds: unsigned 32-bit seed, population 2–8, generations 1–12, candidates 1–256, up to 96 structural proposals per parent per generation, 4 Mi JSON characters queued per generation and 20 million estimated candidate parameter operations. Estimates exclude seed qualification, repeated reference execution and other overhead; not a heap or wall-clock limit. No automatic promotion, global optimum or continuous-domain proof.

At ca52711bd69a85fd19b591fc682fab740f932b9a, 21 assertions passed against retrieved scalar cosine and vector functions using independent oracle/store fixtures with synthetic reference hashes. Seed 9876, 8 generations: 136 distinct mutation/crossover evaluations, 41 qualified and 95 rejected, including 3 crossover attempts. Four topology signatures survived from generation 3 onward. The winner reduced 22 parameters to 7 and four cosine units to one, matching all four joint input cases. Repeat search returned an identical report in the fixture. Native CI pending; no native publication or actual learned model claimed. Existing engine and adapter fingerprints unchanged.

Native readback: v0.21 vector library passed 23 checks on both platforms ([run 48468935945](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48468935945)); v0.22 scalar population search also passed on both platforms ([run 48469127086](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48469127086)).

## v0.24 automatic finite-domain capability characterization

The [discovery engine](msdb-discovery.mjs) observes supported isolated scalar neural configurations over their complete declared finite integer/Boolean domain. It records network and behavior hashes separately, observed input/output pairs, matching built-in reference operations, ambiguity, affine coefficients when applicable, and constant behavior. Different network structures can have identical observed behavior hashes when their declared contracts and complete output tables agree. Hashes identify serialized content and are not authentication or semantic proof.

```sh
node research/micro-skill-db/msdb-discovery.mjs --selftest
node research/micro-skill-db/msdb-discovery.mjs --characterize isolated-network.json
node research/micro-skill-db/msdb-discovery.mjs --prepare ./local-extensions macro.ext.discovered@1 isolated-network.json options.json discovery-report.json
node research/micro-skill-db/msdb-candidate.mjs --publish ./local-extensions discovery-report.json
```

The network file supplies inputs, output and topology using the existing scalar neural format. Three explicit preparation pathways are available:

- Known reference: options such as {"hypothesis":"math.add@1"} select one of the matched built-in operations, qualified against its programmatic specification.
- Observed table: {"hypothesis":"observed-table","examples":[{"args":[true,false],"expected":true}]} constructs a bounded declarative lookup/decision graph from observed behavior and requires externally supplied expected examples. This is a behavior-derived specification, not independent semantic proof.
- Supplied program reference: {"reference": DEFINITION} uses an externally supplied declarative capability definition with the same contracts and compares its behavior to the neural configuration over the entire domain.

Preparation produces a normal candidate report without publishing. Discovery classification, source network hash, behavior hash, matched IDs, observed case count and evidence scope are also retained in the definition metadata during publication. This metadata is generated by the discovery tool; the generic extension engine does not independently authenticate discovery provenance. Multiple matches require explicit hypothesis selection, and absence of a built-in match does not establish novelty across the broader library.

Limits: 8 scalar inputs, 4,096 observed cases, 2 million estimated network parameter-case units, existing neural validation bounds and 64 declarative nodes for reconstructed tables. Unknown or invalid outputs are rejected. Observed-table synthesis can exceed the graph budget and fail; reference work is additional to the observation estimate. Affine detection is descriptive and limited to the declared finite domain. No arbitrary tensor or learned-model loading, automatic subnetwork isolation, global semantic interpretation, or automatic publication.

At 0ac5efcc0dfe898088250fa6da44b6343084a2ba, 55 assertions passed against committed source using retrieved neural, extension and candidate functions, an injected memory store and synthetic digest. Addition was recognized over 25 inputs; distinct neural implementations shared a behavior hash; a zero-only domain matched addition, subtraction and multiplication simultaneously; XOR was reconstructed over four inputs and also qualified against a separately supplied program. Incorrect hypotheses, examples, reference behavior and invalid/oversized networks were rejected. Two fixture capabilities were explicitly published, and discovery metadata survived publication. Native discovery CI added at 218ea7b4da4283cc7f0b123edafeaaeea67e166f; final native result pending. No existing fingerprinted engine sources changed.

Native verification update: [run 48469127086](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48469127086) passed v0.22 population evolution on Ubuntu and Windows. [Run 48469375456](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48469375456) passed the v0.23 vector population workflow on both platforms.

## v0.25 vector evolutionary checkpoints

```sh
node research/micro-skill-db/msdb-vector-checkpoint.mjs --selftest
node research/micro-skill-db/msdb-vector-checkpoint.mjs --start ./local-extensions seeds.json checkpoint-1.json 9876
node research/micro-skill-db/msdb-vector-checkpoint.mjs --verify ./local-extensions checkpoint-1.json
node research/micro-skill-db/msdb-vector-checkpoint.mjs --resume ./local-extensions checkpoint-1.json checkpoint-2.json 123
node research/micro-skill-db/msdb-vector-checkpoint.mjs --export-seeds ./local-extensions checkpoint-2.json survivors.json
```

Population results now expose full final survivor configurations and evidence, not only the winner and shape history. An immutable checkpoint includes initial seeds, search settings, complete result and survivor population, search-source fingerprint, parent checkpoint hash and SHA-256 receipt hash. Verification independently reruns the entire bounded search and compares the receipt exactly. Resume requalifies all previous survivors and starts a new bounded search linked to the parent; it is a warm start, not restoration of the original PRNG or visited set, and may revisit prior candidates. It does not recover an interrupted in-progress generation. The parent hash is a link, not proof that the parent file exists; retain parent receipts separately. Portable seed exports require matching independently provisioned scalar reference capabilities.

Files are capped at 8 MiB and published with exclusive temporary creation, fsync and hard link; identical writes are reusable, divergent writes refused. Windows directory fsync is skipped. Replay requires compatible source fingerprints and numerics; this is a trusted local format rather than signed provenance. No automatic capability publication. Existing scalar/cosine/vector execution pins unchanged; the checkpoint search pin includes population and checkpoint sources. Function-body syntax checked with module URL substitution, native filesystem and replay selftest pending. Source at 43ae637a629198d4b65eb0c8c14c83e4612cc9de; survivor export at c7072dd561f7fcfa1c69f0841f57c4263bbcd21c.

Native v0.23 vector population qualification passed on both platforms ([run 48469375456](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48469375456)). Concurrent discovery work is preserved separately.

## v0.26 portable vector checkpoints and reference closures

```sh
node research/micro-skill-db/msdb-checkpoint-bundle.mjs --selftest
node research/micro-skill-db/msdb-checkpoint-bundle.mjs --pack ./local-extensions checkpoint-1.json portable.json
node research/micro-skill-db/msdb-checkpoint-bundle.mjs --preflight ./worker-extensions portable.json
node research/micro-skill-db/msdb-checkpoint-bundle.mjs --unpack ./worker-extensions portable.json restored.json
node research/micro-skill-db/msdb-vector-checkpoint.mjs --resume ./worker-extensions restored.json next.json 123
```

A same-engine portable envelope includes the checkpoint, exact engine/search fingerprints, and dependency bundles for each pinned scalar reference used by the seed population. Shared dependency records are deduplicated for preflight and import. Preflight reconstructs the entire dependency closure in a scratch store, verifies immutable hashes, checks destination conflicts, and independently replays the checkpoint before any destination capability is published. Import publishes in dependency-first order, verifies destination replay, and writes the restored checkpoint separately. Interrupted import can be retried; matching records are reused. The CLI checks an existing checkpoint output for conflicts before import. Publication is not globally transactional; a file write or concurrent destination change can leave partially published references. Parent checkpoints are not bundled. No cross-engine migration, signed authentication, automatic candidate promotion or live LCI deployment.

Bounds: 8 MiB envelope, up to eight unique scalar roots and 64 combined records, existing per-root bundle limits and checkpoint/search budgets. The planned native selftest transfers two scalar references sharing a common leaf (three unique records), verifies replay, warm-start continuation, deterministic repack, conflict rejection and interrupted import recovery. Source at 27efe7f9a9afc6c6b9fcefc1c2232a84821642e7; function-body syntax checked, native execution pending. No runtime fingerprinted source changed.

Native verification: [run 48472067570](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48472067570) passed on Windows and Ubuntu, including 55 capability characterization assertions and 17 checkpoint replay/continuation assertions. The ledger incorporates both without counting earlier tests twice.

## v0.27 neural substructure isolation and source equivalence

The [isolation engine](msdb-isolate.mjs) automatically extracts original-input ancestor closures for individual internal neural units. It follows nonzero incoming weights backward, preserves the relevant original input contracts and layer activations, and checks that the extracted network reproduces the source unit on every declared source input. This is an original-input projection, not a claim that correlated intermediate activations can be treated as freely independent inputs. Supported extracted outputs are bounded integers and threshold bits; constant-only closures and fractional targets are explicitly skipped.

```sh
node research/micro-skill-db/msdb-isolate.mjs --selftest
node research/micro-skill-db/msdb-isolate.mjs --scan network.json
node research/micro-skill-db/msdb-isolate.mjs --isolate network.json 0 0
node research/micro-skill-db/msdb-isolate.mjs --prepare ./local-extensions macro.ext.isolated_sum@1 network.json 0 0 options.json isolated-report.json
node research/micro-skill-db/msdb-candidate.mjs --publish ./local-extensions isolated-report.json
```

Layer and unit indices are zero-based. Scan considers hidden units, groups characterized results by complete declared behavior hash, and records skipped targets and stop conditions. Direct isolation can also target the final unit. Preparation requires the same explicit hypothesis or external reference/examples as v0.24. The published definition retains source network hash, target indices, ancestor units, original input mapping, source and projected coverage, and evidence scope. Generic metadata is not authenticated. No automatic publication or fingerprinted runtime change.

Bounds: eight original scalar inputs, 4,096 source input combinations, 2 million estimated parameter-case work per isolation; scan defaults to 32 targets and supports up to 64, with an 8 million estimated work cap. These estimates cover source-prefix and extracted-network evaluations, not all characterization/reference overhead. Output bounds are inferred from complete declared finite source coverage, not proven outside it. No arbitrary trained-model loading, continuous/vector extraction, independently specified internal-cut domains or semantic novelty proof.

Implementation at 8420717d0106867ef77056478c2bc41090f38303: 51 assertions passed using retrieved actual neural, discovery and candidate modules, a memory-backed store and synthetic digest. A 49-parameter network was scanned across 125 source inputs; seven of nine hidden targets were characterized, two skipped, and six distinct behavior groups found. A three-parameter addition closure was extracted with original inputs [0,1], qualified across 25 projected inputs, explicitly published and executed across its full domain. Final module at 5961dd0deacdd66c6a13ab4b9737f71f3c0cb44c also enforces the scan input budget. Native workflow step added at 129e6ff386037b510e474f66721f52a8f0d67057; latest native result pending.

Native verification update: [run 48472056531](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48472056531) passed v0.24 discovery on Ubuntu and Windows; [run 48472067570](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48472067570) also passed v0.25 vector checkpoint replay and continuation.

## v0.28 exact vector generation-boundary recovery

```sh
node research/micro-skill-db/msdb-vector-resume.mjs --selftest
node research/micro-skill-db/msdb-vector-resume.mjs --start ./local-extensions seed-spec.json state-0.json
node research/micro-skill-db/msdb-vector-resume.mjs --advance ./local-extensions state-0.json state-3.json EXPECTED_STATE_HASH 3
node research/micro-skill-db/msdb-vector-resume.mjs --advance ./local-extensions state-3.json state-final.json EXPECTED_STATE_HASH 8
node research/micro-skill-db/msdb-vector-resume.mjs --replay ./local-extensions state-final.json EXPECTED_STATE_HASH
```

Seed spec is an object with `seeds` (array of vector configurations) and optional `settings` (seed, populationSize, generations, maxCandidates). Save the printed stateHash independently in a trusted channel. Each generation boundary retains exact PRNG state, next individual serial, selected population and evidence, visited topology keys, attempts, generation history, cumulative estimated work and original fixed search budgets. Advance validates the trusted digest and engine/search fingerprint, requalifies surviving configurations, and continues from the stored generation without reevaluating previously visited mutation candidates. Independent replay recomputes the entire prefix, detecting altered history even if a new digest was calculated. Fast continuation assumes the independently trusted expected digest; self-reported hashes are not authentication. Immutable state outputs use the earlier checkpoint writer. A multi-generation advance only saves the final requested boundary; use one generation per CLI call for interruption recovery. No mid-generation recovery or untrusted checkpoint sandbox.

Separate search-state schema and source fingerprint preserve v0.23/v0.25/v0.26 compatibility. The implementation derives its proposal and selection logic from v0.23; future maintenance must keep their semantics aligned where intended. Limits: 8 MiB state, 12 generations, 256 candidates, 20 million estimated candidate parameter operations (excluding survivor requalification and reference overhead). State size can terminate a run before the candidate budget is exhausted; retain prior boundary files. The stored visited keys are complete topology JSON, not lossy fingerprints.

At 76a6cafa0bba6bcca5bb0276c2f6694348f1e7dc, 21 assertions passed against actual retrieved vector/cosine functions, independent fixture oracles and a synthetic digest. The seed-9876 eight-generation run evaluated 136 candidates. After serialization at generation 3 (59 evaluated), continuation performed the remaining 77 evaluations and produced a byte-identical final JSON state to uninterrupted execution, retaining a seven-parameter winner. Tampering, forged digest replay, completed state and invalid advance limits were rejected. Native SHA-256, filesystem CLI and real-store qualification pending; fixture comparison is not cross-platform determinism proof. No existing execution or search fingerprint changed.

Native v0.26 checkpoint transport passed 21 assertions on both platforms ([run 48472969484](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48472969484)). Concurrent v0.27 isolation fixture results retained.

## v0.29 persistent catalog capability recognition

The [recognition engine](msdb-recognition.mjs) compares characterized isolated neural configurations against built-in reference operations and the supplied persistent dynamic extension catalog. It checks compatible input contracts and matching output types, evaluates each reference program across the complete observed input domain, retains counterexamples, and distinguishes exact declared contract matches from matches restricted to a narrower observed domain. Equivalent identities are all reported; no arbitrary winner is selected.

```sh
node research/micro-skill-db/msdb-recognition.mjs --selftest
node research/micro-skill-db/msdb-recognition.mjs --search ./local-extensions network.json
node research/micro-skill-db/msdb-recognition.mjs --prepare ./local-extensions macro.ext.recognized@1 network.json reference-options.json recognized-report.json
node research/micro-skill-db/msdb-candidate.mjs --publish ./local-extensions recognized-report.json
```

Optional search options: {"maxRecords":32,"maxCalls":256}. Explicit preparation options: {"referenceId":"macro.ext.existing@1","referenceHash":"EXACT_64_HEX_HASH","maxCalls":256}. Preparation rechecks the reference match and builds a programmatic call pinned to the existing capability's immutable ID/hash, preserving dependency closure. The candidate retains the source network hash, observed behavior hash, reference identity/hash and domain scope. Publication remains explicit.

Search limits: defaults 32 catalog records and 256 reference calls; configurable maximum 64 records and 4,096 calls. The catalog audit and reference inspections may themselves requalify records and are not bounded by the reference-call cap. Blocked references, omitted records and unfinished comparisons make coverage incomplete; absence of a match is never proof of novelty beyond the searched references. Search is against a supplied scalar extension catalog, not yet the separate legacy, cosine or vector catalogs. The implementation uses live reference execution, not a persistent behavior index. Existing runtime fingerprints are unchanged.

At ded304ebd46b40d948f4d70c33e4ec8b1e16f338, 28 assertions passed using retrieved actual neural, extension, candidate and discovery modules, a memory-backed store and synthetic digest. Two independently registered XOR identities matched all four inputs, XNOR was rejected by a counterexample, and an incompatible negation contract was excluded. Nine reference calls completed that search; a one-call limit correctly reported inconclusive. A discovered neural implementation was explicitly published with a pinned XOR dependency and independently executed over all four inputs in the fixture. Wrong hashes, insufficient reference budget and blocked references were tested. Final module version reconciled at 5cf78b488e42eed9307e124b17a46f6c5464c2bf. Native CI step added at 5f57ccf26617f8879d790001e27906453caa06ee; native result pending.

Native verification update: [run 48473133532](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48473133532) passed on Windows and Ubuntu, including v0.26 portable checkpoint reference closures and v0.27 neural isolation.

## v0.30 portable exact evolutionary state

```sh
node research/micro-skill-db/msdb-state-bundle.mjs --selftest
node research/micro-skill-db/msdb-state-bundle.mjs --pack ./local-extensions state-3.json EXPECTED_STATE_HASH portable-state.json
node research/micro-skill-db/msdb-state-bundle.mjs --preflight ./worker-extensions portable-state.json EXPECTED_STATE_HASH
node research/micro-skill-db/msdb-state-bundle.mjs --unpack ./worker-extensions portable-state.json EXPECTED_STATE_HASH restored-state.json
node research/micro-skill-db/msdb-vector-resume.mjs --advance ./worker-extensions restored-state.json final.json EXPECTED_STATE_HASH 8
```

The envelope transports the exact v0.28 search state and pinned scalar reference dependency closures. An independently trusted state hash is mandatory for packing, preflight and unpacking; an envelope hash alone does not authenticate the state. Preflight checks the complete dependency set, reconstructs it in a scratch store, and independently replays the saved generation prefix before destination publication. Import deduplicates shared records, verifies destination replay, and restores the immutable state file. Resume preserves PRNG, visited keys, histories and remaining budgets. Import can be retried after a partial publication; it is not a global transaction. No remote worker orchestration, cross-engine transport, automatic merge of divergent populations or signed provenance. Envelope capped at 8 MiB, eight roots and 64 unique records. Exact replay requires compatible numerics.

Source at ebe9956d608164fb21431c56c34e91aae5c27640. Function-body syntax checked; native test pending. The test is designed to compare an uninterrupted eight-generation source search with a three-generation state transferred to a distinct filesystem reference store and continued to completion; verifies shared dependencies, deterministic repacking, conflicts, altered state, independently replayed forged history and interrupted-import recovery. No new test assertions counted until execution. No existing runtime/search fingerprint changed.

Native readback: v0.28 exact recovery passed both platforms ([run 48475715591](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48475715591)); v0.29 catalog recognition passed its native workflow ([run 48475841693](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48475841693)). Concurrent catalog-index work preserved separately.

## v0.30 unified capability indexing and retrieval

The [unified index](msdb-index.mjs) provides a read-only searchable metadata snapshot across built-in capabilities, legacy extracted/composed macros, dynamic scalar extensions, experimental cosine configurations and experimental vector configurations. It uses the existing catalog inspection/audit APIs without changing their runtime fingerprints or combining their storage directories. Each entry records its source-qualified key, immutable content/report identity where available, execution representation, contracts, dependencies or references, and structural fingerprints where applicable. Discovery-derived behavior hashes are explicitly labeled unverified metadata; the index does not assert cross-catalog semantic equivalence.

Create a catalog configuration file containing the directories actually in use:

```json
{"legacy":"./legacy","extension":"./extensions","cosine":"./cosines","vector":"./vectors"}
```

Omit unconfigured sources; cosine/vector require the extension reference directory. Configured directories must be separate. Connecting to a missing directory creates an empty directory; indexing never publishes capabilities. Build a fresh snapshot at a new path, then search it without re-executing or requalifying the catalog:

```sh
node research/micro-skill-db/msdb-index.mjs --build catalogs.json index.json
node research/micro-skill-db/msdb-index.mjs --search index.json search.json
node research/micro-skill-db/msdb-index.mjs --selftest
```

Search options include query (case-insensitive AND of whitespace-separated tokens across row metadata), source, status, referenceId, contentHash, structuralHash, claimedBehaviorHash, offset and limit. For example {"query":"xor","source":"extension","offset":0,"limit":25}. Results carry the snapshot hash, per-source coverage, completeness, total matches and next offset. Blocked sources/records, pending publication, unpublished objects, omitted records and unconfigured sources are visible; incomplete coverage is not a proof of absence. A snapshot is content-hashed, not signed, and must be rebuilt after catalog changes. Status describes availability at indexing time, not authorization or current execution availability. Live execution remains delegated to the corresponding engine.

Limits: 1,024 indexed rows by default, configurable API maximum 4,096; page size 1–100; snapshot files at most 8 MiB. The row limit does not bound the underlying source audits or requalification work. Structural hashes are representation-specific; no universal canonicalization, authenticated distribution, persisted inverted index, automatic dispatch or live LCI integration is claimed.

At dca65f80c454516dd99c6e3e23b5f3d3b7fbed06, 15 assertions passed on the index functions with injected catalog fixtures and a synthetic digest. The native selftest additionally creates real legacy, scalar, cosine and vector stores, publishes five test records, builds a unified snapshot, verifies all five source groups, reference lookup, legacy contracts and SHA-256 integrity. These five native assertions are not counted until native execution is verified. CI step added at 88ac78dd6a230434b54fda031d8f8932db694324; native status pending.

Native verification update: [run 48475841693](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48475841693) passed on Windows and Ubuntu, including persistent capability recognition and exact vector generation-boundary recovery.

## v0.32 independent-process exact evolutionary handoff

```sh
node research/micro-skill-db/msdb-state-native-test.mjs
```

The dedicated integration harness invokes the actual extension, exact-recovery and transport CLIs in fresh Node processes with bounded subprocess timeouts and output buffers. It provisions a source capability store, records a generation-three boundary, runs an uninterrupted control, packs the state, preflights a separate empty destination store, imports dependencies and resumes to generation eight. It compares the persisted final state bytes, checks exact state and bundle digests, replays the final state, checks all four truth-table inputs through the destination reference programs, verifies idempotent import and repack, and rejects corruption, incorrect trusted hashes and conflicting output paths without replacing existing files. The harness uses isolated temporary directories on one host, not a networked or cross-OS handoff. Existing execution fingerprints unchanged.

Source at 1e9537b84bdead5646767d2eea8785df426ab762; function-body syntax checked, native subprocess execution pending. Target: 59 prior candidate evaluations, 77 continued, identical final state bytes. The harness is recorded separately from research selftest totals.

Native verification update: [run 48476523301](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48476523301) passed on Windows and Ubuntu, including 27 exact-state transport assertions and the unified index (15 fixture checks plus five native integration checks). Both concurrent v0.30 modules are retained and counted independently; v0.32 reserves a distinct label for the handoff harness.

## v0.33 unified live-checked invocation

The [dispatch interface](msdb-dispatch.mjs) resolves a source-qualified capability key (or unambiguous versioned ID) from a verified index snapshot, inspects the live catalog, validates current content identity and contracts, selects a supported backend, and produces a content-hashed invocation plan. Execution independently reconstructs that plan, delegates to the appropriate existing engine, checks returned identity where provided, checks live identity again after execution and validates typed results. Experimental cosine/vector backends require explicit opt-in. No automatic fallback to a different backend or capability occurs. Built-in plans bind the current engine fingerprint and live metadata; the older index snapshot does not contain a built-in source fingerprint.

```json
{"selection":"builtin:math.add@1","args":[1,2],"backend":"auto"}
```

```sh
node research/micro-skill-db/msdb-dispatch.mjs --plan catalogs.json index.json request.json invocation.json
node research/micro-skill-db/msdb-dispatch.mjs --execute catalogs.json index.json invocation.json
node research/micro-skill-db/msdb-dispatch.mjs --invoke catalogs.json index.json request.json
node research/micro-skill-db/msdb-dispatch.mjs --selftest
```

The receipt records the index hash, engine pin, source, ID, exact content identity, arguments, backend, live contracts and dependency references. Ambiguous unqualified IDs, stale content, missing sources, unsupported backends, invalid arguments and altered receipts fail closed. For experimental execution set "allowExperimental":true in the request. This is trusted local mathematical execution, not an authorization or external-action framework. Pre/post checks do not provide a cross-process transaction or prevent a concurrent change during execution. Snapshot/plan hashes are integrity checks, not authentication. Pilot/expression built-ins without typed contracts retain their existing backend argument checks. Existing runtime fingerprints are unchanged.

At 002a1934f767d4a00299ccba3441524fe8c7f50c, 19 assertions passed against the dispatch functions with injected backend fixtures and a synthetic digest. The native selftest creates actual legacy, scalar, cosine and vector records and invokes all five catalog source types, including built-ins. Five additional native assertions are pending verification. CI step added at 7789833ad082d6ac3d756675918dc06084001b7e; module version reconciled at 6e1dd98019d795e90af756bcbd93e24e3fcb0d88. Native index integration passed on both Windows and Ubuntu in [run 48476550933](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48476550933).

## v0.34 bounded portable worker assignments

```sh
node research/micro-skill-db/msdb-work.mjs --selftest
node research/micro-skill-db/msdb-work.mjs --issue ./local-extensions state-0.json CURRENT_HEAD job-1 worker-a 3 assignment.json
node research/micro-skill-db/msdb-work.mjs --execute ./worker-extensions assignment.json TRUSTED_ASSIGNMENT_HASH result.json
node research/micro-skill-db/msdb-work.mjs --verify ./local-extensions assignment.json TRUSTED_ASSIGNMENT_HASH result.json
node research/micro-skill-db/msdb-work.mjs --accept ./local-extensions assignment.json TRUSTED_ASSIGNMENT_HASH result.json CURRENT_HEAD next-state.json
```

Assignments seal a replay-qualified portable parent state, job/worker labels, exact engine/search fingerprints and a maximum generation allocation within the original search budget. Workers import and verify reference closures before advancing the search; results retain parent/assignment hashes, actual generation and candidate counts, estimated work and final exact state. Acceptance independently replays the assigned interval and rejects changed receipts, incorrect assignments or a stale caller-supplied current head. Early termination is allowed only as determined by the existing deterministic search. Repeating the same assignment is deterministic; immutable output files use the established checkpoint writer. Result verification reruns the computation rather than trusting worker-reported usage. The 8 MiB envelope limit can constrain assignments more tightly than standalone states.

This is a file-based coordination protocol, not a network scheduler, atomic shared-head service, signed worker identity, lease or concurrency-control implementation. The caller must serialize head acceptance and retain trusted assignment hashes separately; worker labels are not credentials. No parallel speedup claimed because independent verification repeats the search. Existing execution/search fingerprints unchanged. Source at 11848a44408efb74278c5ec2f186e1beb3afc70d; function-body syntax checked; native tests pending. Planned fixture chains a three-generation and five-generation allocation across two independent destination stores, verifies 59/77 candidate counts, exact final state, duplicate execution, forged usage and stale results.

Native v0.32 handoff passed 99 harness checks across 30 subprocesses per platform ([run 48477574751](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48477574751)), including byte-identical final persisted states. Harness checks are recorded separately from the research selftest total. Concurrent v0.33 dispatch work preserved.

## v0.35 typed cross-backend macro-skill execution graphs

The [graph engine](msdb-graph.mjs) compiles a bounded, ordered computational DAG using live typed descriptors from the unified dispatcher. Nodes use source-qualified capability keys, optional exact content pins, explicit backend choices, and references to original inputs or preceding node outputs. Vector outputs are routed by named coordinate, not treated as an untyped scalar. Every compiled step binds the live content identity, runtime fingerprint, contracts and dependencies. Graph plans are content-hashed and independently recompiled before execution.

Example graph definition (requires the named built-in capabilities in the index):

```json
{"schema":"msdb.graph@1","inputs":[{"type":"boolean","shape":[],"encoding":"bit"}],"nodes":[{"id":"first","selection":"builtin:logic.not@1","args":["in:0"]},{"id":"second","selection":"builtin:logic.not@1","args":["node:first"]}],"outputs":[{"name":"result","ref":"node:second"}]}
```

Use `node:ID:COORDINATE` to select a named vector output, and set `allowExperimental:true` to permit experimental cosine/vector nodes. Inputs and outputs are scalar integer or Boolean ports. Type mismatches and disjoint ranges are rejected during compilation; partially overlapping ranges require explicit `allowGuards:true`. Before executing a guarded node, actual arguments must satisfy its input contract. All nodes execute in listed order, including unused nodes. The first runtime failure stops execution and returns the completed prefix trace, failed node, reason and no final outputs. Preflight failures throw without executing graph nodes.

```sh
node research/micro-skill-db/msdb-graph.mjs --compile catalogs.json index.json graph.json graph-plan.json
node research/micro-skill-db/msdb-graph.mjs --run catalogs.json index.json graph-plan.json args.json
node research/micro-skill-db/msdb-graph.mjs --invoke catalogs.json index.json graph.json args.json
node research/micro-skill-db/msdb-graph.mjs --selftest
```

Limits: at most 16 original inputs, 32 nodes, 16 named graph outputs, 64 arguments per node and eight vector coordinates; existing engine budgets still apply. Untyped pilot/expression backends are not eligible. Node-count limits do not bound total dependency qualification time. Execution is sequential, local and computational; no parallel worker scheduling, transactional rollback, authorization, durable graph registration or external side effects are provided. The graph receipt pins the live descriptors at compile time, not a cryptographic authorization. No fingerprinted execution engine sources changed; the dispatcher exposes a new live descriptor method.

At fc3dd943e341252d81909cb444945fdb739f1061, 31 assertions passed using retrieved real dispatcher/index functions with injected backend fixtures and a synthetic digest. The Boolean graph routed XOR/XNOR coordinates across vector, scalar extension and built-in nodes and matched all four inputs. A separate built-in/legacy integer chain demonstrated explicit range guards, with a deterministic failure at the second node after one completed node. Ambiguous/unsupported vector references, forward edges, duplicate nodes, changed content pins, stale plans, missing opt-in and invalid inputs were exercised. Native selftest prepares a five-node chain spanning all five actual catalog types and checks its result and trace on all four Boolean inputs (12 additional assertions, not counted until native verification). CI added at becb78c644c70caab51a76c86d8793b0b9591974; final module at 218feaea4430253d74badcdd21cc504e69e0ae37. Native v0.33 dispatch and v0.32 handoff passed in [run 48477745600](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48477745600).

## v0.36 persistent coordinator ledger

```sh
node research/micro-skill-db/msdb-coordinator.mjs --selftest
node research/micro-skill-db/msdb-coordinator.mjs --init ./ledger ./local-extensions state-0.json TRUSTED_STATE_HASH
node research/micro-skill-db/msdb-coordinator.mjs --assign ./ledger ./local-extensions job-1 worker-a 3 assignment.json
node research/micro-skill-db/msdb-work.mjs --execute ./worker-extensions assignment.json TRUSTED_ASSIGNMENT_HASH result.json
node research/micro-skill-db/msdb-coordinator.mjs --receive ./ledger ./local-extensions result.json
node research/micro-skill-db/msdb-coordinator.mjs --status ./ledger ./local-extensions
node research/micro-skill-db/msdb-coordinator.mjs --export-head ./ledger ./local-extensions next-state.json
```

A local append-only chain of immutable genesis, issue and acceptance events is the authority for current research state. Every event contains the previous event hash, sequence, engine/search fingerprints and content digest. The current head is reconstructed by replay; accepted results are independently verified using v0.34. Exclusive hard-link publication of each numbered event slot provides optimistic conflict detection: concurrent divergent writers cannot replace the same slot, and must reload and retry. Identical events are reusable. No separate mutable head pointer is required. Assignment identities are immutable; repeating an identical request returns its stored assignment, while reusing the ID with different settings fails. Repeated accepted receipts are idempotent; competing results based on an older head are stale. A failed assignment export can be retried by job ID.

Bounds: 64 committed events, 8 MiB per event, 128 additional pending entries. A full scan replays all accepted intervals and can be expensive; no measured performance improvement. Pending temporary files are reported rather than removed. A trusted local filesystem with hard-link support is required. Hash chains alone do not prevent privileged rewriting or tail truncation; retain independent head/event anchors if tamper evidence across restarts is required. No network locking, worker authentication, signed receipts, actual power-loss proof or cross-process contention stress test yet. Source at c58a644df6e08b1e93bf5a358ed0f09d674cc2dd; function-body syntax checked, native qualification pending. The selftest covers reopening, two accepted jobs, competing stale work, retries, changed receipt rejection, pending files, corruption and sequence gaps. Existing runtime fingerprints unchanged.

Native v0.34 worker assignments passed 21 assertions on both platforms ([run 48479733873](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48479733873)); concurrent v0.35 typed cross-backend graph execution passed its native workflow ([run 48479895995](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48479895995)).

## v0.37 external ledger anchors and concurrent acceptance harness

```sh
node research/micro-skill-db/msdb-ledger-anchor.mjs --capture ./ledger ./local-extensions anchor.json
node research/micro-skill-db/msdb-ledger-anchor.mjs --verify ./ledger ./local-extensions anchor.json TRUSTED_ANCHOR_HASH
node research/micro-skill-db/msdb-coordinator-native-test.mjs
```

The anchor seals a fully replay-verified ledger prefix: event count, last event hash, research head, generation and engine/search pins. Retain the anchor file and its expected SHA-256 independently of the ledger. Verification permits legitimate append-only extensions but rejects truncation below the anchored count, altered prefix history, invalid chain data and incompatible fingerprints. This is external integrity evidence, not signed provenance or protection against an attacker who controls both the ledger and trusted anchor. Verification is explicit, not yet integrated into every coordinator operation. It does not prevent truncation of unanchored suffixes.

The native harness provisions two competing assignments at the same head and launches their receipt submissions in simultaneous independent Node processes. Exactly one must commit, the other must report a stale assignment or concurrent publication conflict. Reopening must show one acceptance event and one stale job; retries must not add another event. A separate legitimate divergent ledger exercises prefix substitution rejection, and temporary removal of the tail exercises anchored truncation rejection. The harness uses local filesystem processes, not independent hosts, and does not force a collision at a specific instruction or establish power-loss durability.

Anchor source at d130664f2354d59c88f7fee19404b4ae2bb5f8f3; concurrent harness at 0ebc609fc2352db7b614ac3ef432c2213d5eadc7. Function-body syntax checks passed, native contention/anchor qualification pending. Existing fingerprints and coordinator source unchanged. Native v0.36 coordinator passed 22 assertions, and concurrent v0.35 graph execution passed 31 fixture and 12 additional native integration checks, on both platforms in [run 48480175803](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48480175803). Count the additional native checks once, not per OS.

## v0.38 immutable heterogeneous macro-skill registration

The [graph library](msdb-graph-library.mjs) previews and registers versioned macro-skills under `graph.*@N` identities in a separate persistent directory. Preview pins every graph node to the selected backend and exact content identity, enumerates the complete declared finite input domain, rejects any failing execution, and compares supplied expected examples. The record binds runtime/adapter fingerprints, ordered live node descriptors and dependencies, named output contracts, and a complete observed behavior hash. Publication independently requalifies the record. Identical publication is idempotent; different content under the same ID is rejected.

```sh
node research/micro-skill-db/msdb-graph-library.mjs --preview ./graphs catalogs.json index.json graph.example@1 graph.json examples.json > graph-record.json
node research/micro-skill-db/msdb-graph-library.mjs --publish ./graphs catalogs.json index.json graph-record.json
node research/micro-skill-db/msdb-graph-library.mjs --inspect ./graphs catalogs.json index.json graph.example@1
node research/micro-skill-db/msdb-graph-library.mjs --run ./graphs catalogs.json index.json graph.example@1 args.json
node research/micro-skill-db/msdb-graph-library.mjs --audit ./graphs catalogs.json index.json
node research/micro-skill-db/msdb-graph-library.mjs --selftest
```

Examples are an array of objects such as `[{"args":[true],"expected":[true]}]` (expected values are ordered by the declared graph outputs). Limits: 256 input combinations, 1,024 aggregate graph-node executions per qualification, 1–64 expected examples, 1 MiB per stored record, 1,024 directory entries, plus existing graph/engine limits. Qualification counts are not CPU/time bounds because engine inspection and requalification add work. Records use exclusive temporary-file creation, file fsync and hard-link publication. Directory fsync is omitted on Windows; power-loss durability is not established. Preview stdout redirection should use a fresh file path.

A record can be imported against a different valid index snapshot if every live dependency descriptor and adapter fingerprint is identical; unrelated catalog changes do not change the record. This is portable receipt requalification, not yet a self-contained dependency bundle. Missing or changed dependencies block execution. Every read requalifies the full record; execution then checks live bindings again. Evidence establishes finite-domain totality and agreement with supplied examples, not intended semantics for all unlabelled inputs. Recursive graph nodes, unified graph indexing/dispatch, complete dependency transport and production LCI integration remain pending. No runtime-fingerprinted engine source changed.

At 7264381300a48d076d3f5d3e4782fd28efe089a1, 21 assertions passed with actual retrieved dispatcher/index/graph functions, injected backend/storage fixtures and a synthetic digest. Tested immutable conflicts, tampering, adapter mismatch, budget limits, wrong/duplicate examples, portable receipt publication on a changed index, and both Boolean inputs of a registered double-negation graph. Native selftest uses actual scalar extension and built-in engines, persistent filesystem storage, reopening and import into a separate graph directory against another index; eight additional assertions pending native execution. CI added at ac459afd0d5fc2af40fb6d33e8b5fc409de48731; version reconciled at d7277f291467dfd52f75663f3460ed3b4565014f. Native v0.35 graph execution and v0.34 worker assignment both passed in [run 48479895995](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48479895995).

## v0.39 independent evolutionary islands and verified reconciliation

```sh
node research/micro-skill-db/msdb-islands.mjs --selftest
node research/micro-skill-db/msdb-islands.mjs --issue ./local-extensions parent.json TRUSTED_STATE_HASH islands.json plan.json
node research/micro-skill-db/msdb-islands.mjs --execute ./worker-a plan.json TRUSTED_PLAN_HASH a a-result.json
node research/micro-skill-db/msdb-islands.mjs --execute ./worker-b plan.json TRUSTED_PLAN_HASH b b-result.json
node research/micro-skill-db/msdb-islands.mjs --reconcile ./local-extensions plan.json TRUSTED_PLAN_HASH merged.json a-result.json b-result.json
```

An island plan carries a replay-qualified parent, pinned reference closures and two to four independently seeded search allocations. Each allocation uses the full parent survivor population as its initial seeds, with fresh PRNG, visited set, and explicitly authorized budgets. It is a new search, not exact continuation. Island settings require unique IDs and RNG seeds, 2–8 population slots (at least the parent count), 1–12 generations and 1–256 candidates per island, with at most 512 total allocated candidates. Existing per-search estimated work and state size limits still apply. Workers independently import the parent and run their assigned island. Results are hash-sealed and replayed before acceptance; reconciliation requires all planned results exactly once.

The merger retains parent and island survivors, deduplicates exact topology JSON, records origin island/result hash and serial, requalifies joint behavior, ranks by parameters/cosines/depth with deterministic tie breaking, preserves distinct topology signatures where capacity permits, then fills remaining slots. The receipt and its seeds are order-independent with respect to arrival order. It does not merge internal PRNG or visited histories or auto-publish capabilities; start a fresh search from the reconciled seeds. No actual network scheduling, parallel execution speedup, cross-engine support, or untrusted-code sandbox. The 8 MiB envelope limit applies independently to plans, results and reconciliation receipts.

Source at 02d79dadaf3760bbda751a2fda90909c97685e81; function-body syntax checked, native island qualification pending. Test covers two seed-distinct worker stores, complete result coverage, duplicate/forged receipts, deterministic order-independent reconciliation and a fresh search from qualified merged seeds. Existing fingerprints unchanged.

Native v0.37 concurrent coordinator/anchor harness passed 66 checks over 25 subprocesses per platform ([run 48483809909](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48483809909)). Later concurrent v0.38 graph registration run 48483917328 failed on both OSes at the graph ID validator; current graph-library source has a concurrent correction to the over-escaped storage regex. Full regression confirmation pending; no graph library native checks added here.

## v0.40 bounded recursive macro-skill composition

The [composition engine](msdb-graph-compose.mjs) accepts graph definitions with pinned registered macro-skill nodes (`selection:"graph:graph.example@1"`, exact `contentHash`, optional `backend:"graph"`). Each child output is referenced as `node:ID:OUTPUT_NAME`, even for a single named output. The compiler recursively checks child identity, input contracts, experimental/guard opt-in and transitive composition metadata, then expands the child into existing typed leaf invocations with deterministic node names. The expanded graph is qualified and registered through the existing graph library. Original composition source and deduplicated child identities/hashes are retained as metadata.

```sh
node research/micro-skill-db/msdb-graph-compose.mjs --preview ./graphs catalogs.json index.json graph.composed@1 composition.json examples.json > composed-record.json
node research/micro-skill-db/msdb-graph-compose.mjs --publish ./graphs catalogs.json index.json composed-record.json
node research/micro-skill-db/msdb-graph-compose.mjs --verify ./graphs catalogs.json index.json graph.composed@1
node research/micro-skill-db/msdb-graph-compose.mjs --run ./graphs catalogs.json index.json graph.composed@1 args.json
node research/micro-skill-db/msdb-graph-compose.mjs --selftest
```

Limits: six nested expansion levels, 16 child visits, 32 expanded leaf nodes, existing finite-domain qualification and graph limits. Child inputs must be proved contained within the child's declared domain; partial range overlap at child boundaries is rejected even with graph guards enabled. Child execution policies cannot be escalated by implicit expansion. Cycle and forward-reference detection fail closed. Composition verification regenerates the expansion and dependency metadata before execution. The strict composition interface checks child record availability; the existing plain graph library can still execute the flattened graph if its leaf bindings remain valid, even if a historical child record is missing. This is bounded static expansion, not unrestricted runtime recursion, conditional control flow, or distributed execution. Full self-contained graph transport and unified graph indexing remain pending.

At ed09d667890beccfc56d9e6935898ee173109734, 16 assertions passed using retrieved actual dispatcher, index, graph and graph-library functions, injected backend/storage fixtures and a synthetic digest. The triple-negation composition expanded to three leaf nodes with two transitive child identities; both Boolean inputs matched, and cycle, wrong/missing child hash, forward edge, visit budget and missing-child execution were tested. CI step added at 47b02d0c328be87fc88b3689ba3eee098fbc9fe5; native module execution pending.

Persistence correction: native run [48483917328](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48483917328) failed on both platforms with "versioned graph ID required" due to over-escaped filesystem ID/filename regex literals. Corrected at 3ef75f7962d5786db6747c53e6104b96489a6ed0 and checked both regex literals from committed source. Repair run [48484585960](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48484585960) passed the graph registration step on Ubuntu at the time of recording; Windows remained in progress. The correction changes the graph-library adapter fingerprint, so records produced with the defective adapter require fresh qualification. Existing core execution engine fingerprints remain unchanged.

## v0.41 persistent evolutionary island rounds

```sh
node research/micro-skill-db/msdb-island-round.mjs --selftest
node research/micro-skill-db/msdb-island-round.mjs --init ./round ./local-extensions TRUSTED_PLAN_HASH plan.json
node research/micro-skill-db/msdb-island-round.mjs --submit ./round ./local-extensions TRUSTED_PLAN_HASH b-result.json
node research/micro-skill-db/msdb-island-round.mjs --status ./round ./local-extensions TRUSTED_PLAN_HASH
node research/micro-skill-db/msdb-island-round.mjs --submit ./round ./local-extensions TRUSTED_PLAN_HASH a-result.json
node research/micro-skill-db/msdb-island-round.mjs --finalize ./round ./local-extensions TRUSTED_PLAN_HASH merged.json
node research/micro-skill-db/msdb-island-round.mjs --next ./round ./local-extensions TRUSTED_PLAN_HASH settings.json islands.json next-plan.json
```

Each round has an immutable independently pinned plan and one immutable verified result slot per island. Results may arrive in any order; retries reuse identical records. Status reconstructs progress from persisted files, replays stored results and, when present, independently reproduces the reconciliation and linked successor. Finalization requires all planned islands and writes a single immutable merge receipt; a different population size cannot silently replace that receipt. The successor is a fresh search from the reconciled seeds, with explicitly supplied search settings and island allocations. Its receipt binds the previous plan and reconciliation hashes to the next plan; initialize the next round in a separate directory. No automatic scheduling, cross-round budget enforcement, lease expiry, partial population promotion or cross-host deployment. Each file retains the established 8 MiB limit; status replays work and can be expensive. Independent plan hashes must be retained outside round storage; deletion of an unanchored result or successor file is not independently detected. Concurrent independent result slots use exclusive hard-link writes, but no new contention stress test yet.

Source at 162dfa3d67d80d2c387c5c6ba6d147e9db0b2a77; function-body syntax checked, native qualification pending. Planned test reopens a partially completed round, accepts out-of-order results, verifies immutable retries, rejects premature reconciliation and conflicting finalization, links and executes a second round, and detects result corruption. Existing runtime fingerprints unchanged.

Native v0.39 island search passed 25 assertions on both platforms ([run 48484702763](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48484702763)): two four-generation searches evaluated 59 candidates each; eight unique retained configurations reconciled to six survivors, four shape signatures and a seven-parameter winner. The corrected v0.38 graph library passed eight additional native integration checks in the same run. Concurrent v0.40 recursive graph composition passed its native workflow ([run 48484820289](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48484820289)); no uncounted additional integration checks assumed here.

## v0.42 portable heterogeneous macro-skill dependency bundles

The [graph transport module](msdb-graph-bundle.mjs) collects a registered graph's transitive child records in dependency-first order, extracts exact leaf identities, and includes legacy and scalar extension bundles plus cosine/vector reports. Experimental reference extensions are included even if not explicitly invoked as graph nodes. Built-ins are reconstructed from matching engine fingerprints. The complete envelope is sealed with a transport fingerprint and SHA-256 content hash.

```sh
node research/micro-skill-db/msdb-graph-bundle.mjs --pack ./graphs catalogs.json graph.example@1 portable.json
node research/micro-skill-db/msdb-graph-bundle.mjs --preflight ./worker-graphs worker-catalogs.json portable.json
node research/micro-skill-db/msdb-graph-bundle.mjs --unpack ./worker-graphs worker-catalogs.json portable.json
node research/micro-skill-db/msdb-graph-bundle.mjs --selftest
```

Preflight reconstructs the full package in a fresh scratch catalog, requalifies every graph and leaf, regenerates the envelope and checks exact equality. Only then does it check destination identities for conflicts. Import installs scalar/legacy dependencies before experimental reports and child graphs before parents, verifies readback and repacks the destination root. Repeated publication is immutable/idempotent. Destination directories must be configured for all required sources. Preflight may create empty directories, but does not publish destination capabilities. Destination publication is not atomic across the entire package; interrupted imports may leave immutable records and should be audited before retry. Separate per-root legacy/extension bundles can duplicate common dependency bytes; roots are deduplicated, but this is not a globally deduplicated transport format.

Limits: 8 MiB envelope, 16 graph records, 32 leaf roots, six graph dependency levels, existing per-root bundle and qualification limits. No signature-based authentication, cross-engine conversion, network transfer, or transaction guarantee. Scratch verification can be expensive. Existing core and graph adapter fingerprints are unchanged.

At 9ac7e66344715625f4c1a0bce27e47b3724b4ad8, 12 fixture assertions passed using injected transport contexts and synthetic digest. They cover dependency order, scratch-only preflight, repeated import, exact repacking, conflict rejection, altered hashes, missing/extra dependencies and invalid leaf payloads. The native selftest is designed to transport a two-graph hierarchy with an actual scalar reference and cosine report into a fresh destination and check all four Boolean inputs, preflight and repacking (nine additional assertions pending native verification). Legacy/vector transport paths are implemented but are not exercised by that new native fixture. CI added at ab2034257a331e23833db16ecf3f16b51f82b838.

Native verification update: [run 48484820289](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48484820289) passed recursive graph composition, graph registration and independent evolutionary islands on Windows and Ubuntu.

## v0.43 cross-round budget accounting and adaptive island allocation

```sh
node research/micro-skill-db/msdb-campaign.mjs --selftest
node research/micro-skill-db/msdb-campaign.mjs --audit ./local-extensions campaign.json
node research/micro-skill-db/msdb-campaign.mjs --propose ./local-extensions campaign.json settings.json proposal.json
node research/micro-skill-db/msdb-campaign.mjs --authorize ./local-extensions campaign.json proposal.json TRUSTED_PROPOSAL_HASH next-plan.json
```

The campaign manifest supplies the independently trusted initial plan hash, ordered round directory list and explicit policy (maxCandidates 1–8192, maxRounds 1–16, minPerIsland 1–256). Audit reconstructs each verified round, verifies successor links, rejects duplicate directories/plans and allocations beyond the remaining campaign ceiling, and reports actual candidate evaluations, estimated work, and unspent pending allocations. An issued but not yet initialized successor reserves its entire candidate allowance. Completed allocations release unused capacity. The proposal settings object supplies candidates, seed, generations and populationSize. Adaptive allocation first gives each island the exploration floor; remaining candidates are distributed deterministically with weight 1 + count of exclusively contributed non-parent survivor configurations. The 256 per-island and 512 per-round ceilings remain. This is a simple survivor-credit heuristic, not proven optimal resource allocation. Island ID "parent" should be avoided because the merge uses that origin label for parent configurations.

Authorization independently regenerates the proposal against current verified history and requires its separately trusted hash before publishing the immutable successor. This is an optional policy wrapper; direct round commands can bypass it. The caller must retain and protect the manifest and trusted hashes, include all linked rounds, and serialize competing campaign operations; there is no global hard resource quota or remote scheduler. Candidate counts exclude verification replay and seed qualification; estimated work is not wall-clock, energy or token usage. If successor export fails after authorization, the saved round next.json retains the nextPlan; the proposal is no longer eligible for authorization. Cross-round audit is intentionally replay-heavy. Existing runtime fingerprints unchanged.

Source at 5070b460ae8211dad3ed852f981855b460e1a722; function-body syntax checked; native qualification pending. The selftest exercises two rounds, reserved capacity, exploration floors, deterministic weighting, trusted proposal hashes, aggregate budget exhaustion, duplicate directories and successor accounting.

Native v0.41 persistent rounds passed 29 checks in [run 48486830782](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48486830782) on both platforms: 118 first-round and 48 second-round candidate evaluations, six survivors each, seven-parameter winner. Concurrent v0.42 graph closure transport passed [run 48486957445](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48486957445); additional native checks not assumed or counted here.

## v0.44 unified six-source retrieval and strict graph invocation

The [unified adapter](msdb-unified.mjs) extends the existing five-source index with a sixth source for registered heterogeneous macro-skills, without modifying existing graph or execution engine fingerprints. Graph rows expose named output contracts, exact content identities, observed finite-domain behavior fingerprints, structural fingerprints, and pinned leaf and child dependencies. Strict composition verification is performed during indexing and invocation; missing child records block composed graphs even if flattened leaf execution is still possible.

```sh
node research/micro-skill-db/msdb-unified.mjs --build ./graphs catalogs.json unified-index.json
node research/micro-skill-db/msdb-unified.mjs --search unified-index.json search.json
node research/micro-skill-db/msdb-unified.mjs --plan ./graphs catalogs.json unified-index.json request.json invocation.json
node research/micro-skill-db/msdb-unified.mjs --execute ./graphs catalogs.json unified-index.json invocation.json
node research/micro-skill-db/msdb-unified.mjs --invoke ./graphs catalogs.json unified-index.json request.json
node research/micro-skill-db/msdb-unified.mjs --selftest
```

A request such as `{"selection":"graph:graph.example@1","args":[true],"backend":"graph"}` selects a registered graph; existing source-qualified leaf selections use the original dispatcher. Graph results are ordered arrays corresponding to named outputs, even for a single result. Graphs whose definitions permit experimental execution require explicit `allowExperimental:true` on the request, conservatively even when no experimental node is present. Unified plans bind both index hashes, current live descriptor, arguments and (for leaves) the original invocation receipt. Execution reconstructs the plan and checks live identity, result contracts and strict graph lineage. A change to the base index requires rebuilding the unified snapshot. Unqualified IDs must resolve uniquely.

Limits: 4,096 total indexed rows, existing snapshot/record file limits, graph and composition execution/qualification limits. The snapshot does not grant authorization; content hashes are not signatures. Index building and graph inspection requalify records and can be expensive. No distributed execution, automatic graph publication or production LCI integration. The adapter is a separate interface; the original five-source dispatcher remains unchanged.

At cd428a8129786c832cd15b209d1dc4b35f1859f4, 16 assertions passed using actual retrieved index, dispatch, graph, graph-library and composition functions with injected backend/storage fixtures and a synthetic digest. Tests cover search by child dependency, built-in and registered graph invocation, typed named outputs, immutable invocation integrity, input/backend rejection, experimental opt-in, row limits and strict missing-child rejection. Native selftest creates persistent nested graphs and a six-source snapshot, invokes built-in and graph capabilities and verifies missing-child blocking (six additional assertions pending). CI added at 7f62d00602d945b331df7f056ed3c435ce96a978.

Native verification update: [run 48486957445](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48486957445) passed graph closure transport and persistent evolutionary island rounds on both Windows and Ubuntu. Transport's legacy and vector integration regression fixtures remain outstanding.

## v0.45 persistent managed campaign policy

```sh
node research/micro-skill-db/msdb-managed-campaign.mjs --selftest
node research/micro-skill-db/msdb-managed-campaign.mjs --policy INITIAL_PLAN_HASH limits.json policy.json
node research/micro-skill-db/msdb-managed-campaign.mjs --init ./campaign ./local-extensions TRUSTED_POLICY_HASH policy.json plan.json
node research/micro-skill-db/msdb-managed-campaign.mjs --status ./campaign ./local-extensions TRUSTED_POLICY_HASH
node research/micro-skill-db/msdb-managed-campaign.mjs --submit ./campaign ./local-extensions TRUSTED_POLICY_HASH result.json
node research/micro-skill-db/msdb-managed-campaign.mjs --finalize ./campaign ./local-extensions TRUSTED_POLICY_HASH
node research/micro-skill-db/msdb-managed-campaign.mjs --propose ./campaign ./local-extensions TRUSTED_POLICY_HASH settings.json proposal.json
node research/micro-skill-db/msdb-managed-campaign.mjs --authorize ./campaign ./local-extensions TRUSTED_POLICY_HASH proposal.json TRUSTED_PROPOSAL_HASH next-plan.json
node research/micro-skill-db/msdb-managed-campaign.mjs --recover ./campaign ./local-extensions TRUSTED_POLICY_HASH TRUSTED_PROPOSAL_HASH next-plan.json
```

Managed storage contains immutable policy, deterministic numbered round directories and one immutable approval record per authorized successor. Policy pins the initial plan and runtime, campaign limits and exploration floor. Retain its hash independently. The wrapper discovers the round chain instead of relying on a caller-supplied directory list. It checks the exploration floor and rejects the reserved island ID `parent`. Before issuing a successor it independently regenerates the candidate proposal, verifies the trusted proposal hash and stores its approval. A durable pending approval reserves its entire allocation. Recovery finishes issuing or opening the approved round, and retrying the most recent approval returns its existing successor. A successor issued through a lower-level command without a recorded approval is rejected by the managed interface; an existing successor must match the approved settings, reconciliation and regenerated plan. Separate immutable approval slots prevent competing proposals from silently overwriting one another.

Scope: trusted local storage with hard-link support; this does not prevent an operator or other process with write access from executing lower-level research tools or modifying files. Policy and proposal hashes must be retained independently. Historical approval records are hash-checked, and existing successors regenerated, but no separately anchored campaign tail or signed authorization exists. Truncating both a round and its corresponding approval may evade detection without an external history anchor. Managed status replays previous work; no performance benchmark or cross-process contention proof for this wrapper yet. Candidate budgets do not count verification replays or impose OS-level limits. Existing runtime fingerprints unchanged.

Source at b0e91327f40dfba4fe645349da7e957d01a0e89a; function-body syntax checked, native qualification pending. The test covers durable approval before successor publication, reservation, reopening and recovery, repeated authorization, fixed policy, two rounds, budget exhaustion, removed approval and bypassed successor rejection.

Native v0.43 campaign accounting passed 25 assertions on both platforms in [run 48552628851](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48552628851). With a 180-candidate ceiling, two rounds used 166 candidates and retained 14 available; adaptive allocation divided 48 into 27 and 21, with survivor credits 2 and 1. Estimated candidate parameter-case work: 24,756. Concurrent v0.42 graph transport passed nine additional native integration checks in the same run. Concurrent v0.44 six-source retrieval and strict invocation passed [run 48552980949](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48552980949); no additional native assertions assumed here.

## v0.46 reference-qualified runtime implementation selection

The [runtime selector](msdb-select-runtime.mjs) evaluates explicitly supplied alternative implementations through the unified six-source invocation adapter. It pins live descriptors, accepts a declared finite comparison input domain contained in the reference and candidate contracts, and compares every projected output against the reference. Scalar outputs are normalized to one-element arrays; vector and graph outputs can be explicitly projected and reordered by named coordinates. If coordinates are omitted, all outputs are compared in declared order; matching output types and observed values do not prove matching intended semantics or output contracts outside the comparison domain.

```json
{"reference":{"selection":"extension:macro.ext.example@1","backend":"program"},"candidates":[{"selection":"extension:macro.ext.example@1","backend":"neural"}],"objective":"dependencies","maxCalls":256}
```

```sh
node research/micro-skill-db/msdb-select-runtime.mjs --select ./graphs catalogs.json unified-index.json selection.json
node research/micro-skill-db/msdb-select-runtime.mjs --selftest
```

The reference is included as a qualified baseline. Fully matched candidates alone are ranked, and counterexamples, blocked candidates and incomplete budgets are retained. The default objective is count of distinct reported dependencies, not estimated computational or memory cost; ties use source-qualified identity, backend and coordinates. Optional `"measureLatency":true,"objective":"latency"` ranks median monotonic-clock time for planning, live qualification and execution on the current host. These are end-to-end observations, not isolated inference benchmarks; sample order, caches, repeated qualification and system load can affect rankings. No speedup or memory reduction is established by fixture timings. Experimental capabilities require explicit opt-in for each request. Optional exact contentHash fields check requested identities; every invocation compares its descriptor to the one pinned at selection start. The report is advisory: no automatic publication, persistent optimization policy, or execution after ranking.

Limits: 12 alternative requests, 64 complete comparison input combinations, at most 512 unified invocation attempts (default 256), existing engine budgets. An optional inputs array narrows the reference input domain. Candidate comparisons that cannot fit their complete domain in the remaining call budget are marked incomplete without sampling. The call cap is not a total time or lower-level requalification budget. No automatic catalog-wide candidate discovery, parameter-based cross-representation ranking, measured memory accounting or production LCI integration.

At 3d195ca533c256454475ceb067a89deef75281e3, 15 assertions passed with injected execution fixtures, a synthetic digest and synthetic clock. Four Boolean inputs were compared; two equivalent alternatives (one explicitly projected vector) and one non-equivalent candidate were tested in 13 calls including the baseline. Budget-limited selection, content-pin rejection, incompatible output projections and opt-in latency measurement were exercised. Native selftest registers an actual XOR extension, compares its programmatic and neural implementations with a built-in AND negative control, and verifies the reference pin (five additional assertions pending native verification). CI added at 0ceae9d7a6fa83a6f21c8636337422cbc9d78491.

Native verification update: [run 48552980949](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48552980949) passed the unified six-source adapter and adaptive island allocation on both Windows and Ubuntu.

## v0.47 persistent guarded runtime selection policies

The [selection policy library](msdb-selection-policy.mjs) persists deterministic implementation rankings as immutable `policy.*@N` records. Preview requires complete bounded comparison against the reference; only matched implementations become routes. The record retains exact live descriptors, the comparison report, the original specification, the complete finite-domain reference output table, fallback mode, index hash and policy adapter fingerprint. Explicit publication independently repeats qualification and rejects changed evidence or immutable ID conflicts. Normal invocation verifies the stored policy, current index and reference descriptor, invokes a pinned route and compares its projected result with the stored expected result. A successful route does not repeat the entire alternative comparison. Results are arrays in reference projection order, even for scalar capabilities.

```sh
node research/micro-skill-db/msdb-selection-policy.mjs --preview ./policies ./graphs catalogs.json unified-index.json policy.example@1 selection.json reference > policy.json
node research/micro-skill-db/msdb-selection-policy.mjs --publish ./policies ./graphs catalogs.json unified-index.json policy.json
node research/micro-skill-db/msdb-selection-policy.mjs --inspect ./policies ./graphs catalogs.json unified-index.json policy.example@1
node research/micro-skill-db/msdb-selection-policy.mjs --run ./policies ./graphs catalogs.json unified-index.json policy.example@1 args.json
node research/micro-skill-db/msdb-selection-policy.mjs --audit ./policies ./graphs catalogs.json unified-index.json
node research/micro-skill-db/msdb-selection-policy.mjs --selftest
```

Fallback options: `none` (default, winner only), `reference` (winner then pinned reference), or `ranked` (remaining qualified routes in ranked order). Each attempt checks live identity and projected output; failures are recorded. The reference descriptor must still match even when an alternative is chosen. Inputs outside the qualified domain, stale index or adapter, reference identity drift and corrupted receipts fail closed. Alternative drift or wrong output can trigger explicitly allowed fallback in a still-compatible index session. CLI reconstruction of the base catalog may itself reject a stale snapshot before any fallback. Changed index hashes require a newly qualified policy version, even for unrelated catalog changes. No signature, authenticated admission, side-effect authorization, or cross-process transaction is claimed; records and directories are trusted local inputs.

Limits: existing selector limits (12 alternative requests, 64 input combinations, up to 512 comparison calls), plus at most 64 additional reference invocations to capture the table, 13 qualified routes, 8 MiB per record and 1,024 directory entries. Publication repeats selection and table capture; reads verify hashes and table structure rather than re-running every comparison. Existing engine qualification costs still apply on live inspection. Persistent policy ranking intentionally accepts only the deterministic dependency-count objective; latency ranking, hardware-specific benchmarking, memory accounting and automatic adaptation remain research tasks. No existing execution or graph adapter fingerprints were changed.

At 9f4569a629efcab779ec9d986d6d94311824e88e, 20 assertions passed using the retrieved actual runtime selection function, injected execution/storage fixtures and synthetic digest. Tested complete qualification, exclusion of a wrong implementation, idempotent publication, single-invocation normal path, wrong-result rejection, explicit fallback, no-fallback failure, alternative identity drift, reference drift rejection, immutable conflict, stale index and rejection of incomplete or timed selection policies. Native selftest registers a real NOT extension, compares it against the built-in typed neural operation, persists and reopens the policy, checks both Boolean inputs and audits the routes (five additional assertions pending). CI added at de85df3829548dc681b1237bae46a9c82b80ee49.

Native verification update: [run 48620904535](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48620904535) passed runtime selection and managed campaign policy on both Windows and Ubuntu.

## v0.48 external managed campaign history anchoring

```sh
node research/micro-skill-db/msdb-campaign-anchor.mjs --selftest
node research/micro-skill-db/msdb-campaign-anchor.mjs --capture ./campaign ./local-extensions TRUSTED_POLICY_HASH anchor.json
node research/micro-skill-db/msdb-campaign-anchor.mjs --verify ./campaign ./local-extensions TRUSTED_POLICY_HASH anchor.json TRUSTED_ANCHOR_HASH
node research/micro-skill-db/msdb-campaign-anchor.mjs --extend ./campaign ./local-extensions TRUSTED_POLICY_HASH anchor.json TRUSTED_ANCHOR_HASH next-anchor.json
```

Capture seals the fully replay-verified managed status, including the policy hash, round identities, island result hashes and usage, reconciliation and successor hashes, and approval identities. Verification requires an independently retained expected anchor hash. Every anchored record must remain present and unchanged; additional verified results, approvals and rounds are permitted. Reservations may legitimately decrease as allocations are completed. Extension first verifies the older anchor against the same current snapshot, then records its hash as predecessor. CLI capture and extension require a destination outside the campaign directory (realpath of output parent checked). Immutable output uses the established checkpoint writer.

This is explicit snapshot anchoring, not mandatory guarding of every campaign operation, a signature scheme, or proof against privileged concurrent filesystem changes. Keep anchor hashes and files in independent protected storage. Retaining only the policy hash is insufficient to detect a valid-looking truncated campaign. Older anchors protect only their observed history. An extension links to its predecessor but verification of a standalone latest anchor does not require the entire anchor chain. Existing execution fingerprints unchanged.

Source at a37731618f6bdd484165e208a55fb69395ab4765; function-body syntax checked, native qualification pending. The native fixture is designed to detect a removed result in an incomplete round, a removed pending approval, and coordinated removal of a complete successor round and its authorization; it also checks legitimate forward progress, predecessor links, changed hashes and external output placement.

Native v0.45 managed campaign passed 24 assertions and recovered the approved second round, with 166 candidates used and 14 remaining, on both platforms in [run 48620803126](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48620803126). The same run passed six additional native integration checks for v0.44 unified retrieval. Concurrent v0.47 guarded runtime selection passed [run 48622568699](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48622568699). No uncounted additional checks assumed.

## v0.49 host-specific capability benchmarking and observation records

The [benchmark module](msdb-benchmark.mjs) measures the qualified routes in an existing immutable selection policy. Each route is checked against the exact pinned live descriptor and stored reference result on every call. Every route receives the same input cases and requested warmup and measurement rounds; route and input order rotate deterministically to reduce fixed-order bias. A route that fails validation is blocked and removed from subsequent samples. A failed reference prevents comparative ranking.

```json
{"warmup":1,"repeats":3,"maxCalls":512}
```

```sh
node research/micro-skill-db/msdb-benchmark.mjs --benchmark ./policies ./graphs catalogs.json unified-index.json policy.example@1 benchmark-options.json observation.json
node research/micro-skill-db/msdb-benchmark.mjs --inspect observation.json
node research/micro-skill-db/msdb-benchmark.mjs --selftest
```

Observation files bind the policy hash, index hash, benchmark source fingerprint, runtime/host profile (OS, architecture, CPU model/count, available parallelism, total RAM, Node and V8 versions), protocol, raw samples, completeness and timing summaries. Timing uses monotonic milliseconds for descriptor inspection, invocation planning, verified execution and result checking, with min/median/nearest-rank p95/max. Execution includes existing live requalification and is not isolated neural inference time. RSS and heap-used observations are process-wide snapshots immediately before and after calls, not peak memory measurements or allocations attributable to an individual capability. Comparisons remain host- and workload-specific; rotational ordering does not eliminate cache, scheduling, garbage-collection or thermal effects. No GPU telemetry, parameter footprint measurement, CPU affinity, confidence interval or power measurement is implemented.

The benchmark is advisory and never changes the source policy. Optional observation output uses exclusive file creation; SHA-256 readback verifies content integrity, not authenticity or hardware attestation. No existing engine or adapter fingerprints were changed. Limits: 0–5 warmup rounds, 1–20 measurement rounds, 2,048 invocation attempts maximum (512 default), 13 routes and 64 input cases inherited from policy qualification. The entire requested balanced schedule must fit the budget before calls begin. Underlying qualification time is not bounded by this invocation count. Observation files are limited to 8 MiB.

At af53b0f904c4438dab58e62d300138e312da12d6, 19 assertions passed using an injected clock, memory sampler and execution fixture. Twelve calls (four warmup, eight measured) were exercised; timing phase separation, rotating order, budget refusal, result mismatch, descriptor drift, reference failure and observation integrity were checked. Synthetic timing values are not measured performance evidence. Native selftest creates an actual extension and built-in NOT selection policy, measures both with a real monotonic clock and process memory observations, saves and rereads the observation, and confirms the policy was not modified (five additional assertions pending). CI added at 180818b8b82f64f45f3aa41ba45423af41078f42.

Native verification update: [run 48622568699](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48622568699) passed persistent selection policies on both Windows and Ubuntu.

## v0.50 paired adaptive versus uniform allocation benchmark

```sh
node research/micro-skill-db/msdb-allocation-benchmark.mjs --selftest
node research/micro-skill-db/msdb-allocation-benchmark.mjs --run ./local-extensions parent.json TRUSTED_STATE_HASH settings.json benchmark.json
node research/micro-skill-db/msdb-allocation-benchmark.mjs --verify ./local-extensions parent.json TRUSTED_STATE_HASH benchmark.json TRUSTED_BENCHMARK_HASH
```

Each paired trial performs one common uniformly allocated first round. Both treatment arms begin from its identical reconciled population, use the same per-island seeds, generation and population limits, and receive the same total second-round candidate allowance. The adaptive arm uses v0.43 exclusive survivor credits and an exploration floor; the uniform arm divides its allowance evenly, with deterministic remainder distribution. Both use the existing island qualification/reconciliation machinery. The report includes each allocation, plan/result/reconciliation hashes, actual evaluations, estimated parameter-case work, novel retained configurations, distinct shape counts, and the best qualified survivor ranked by parameters, cosine operations and layers. Ties are explicitly recorded; topology hash is not used as a performance tie-breaker. Independently replayable receipts pin the parent and engine/search fingerprints. Limits: 1–4 distinct trial seeds, 2–4 islands, 2048 allocated candidates across shared baseline and both arms, and existing island bounds.

This matches allocated candidate budgets, not necessarily actual evaluations, estimated work or hardware time. The deterministic fixture is a small XOR/XNOR compression problem; ties and already-compressed baseline saturation are valid outcomes. No statistical superiority, wall-clock speedup or generalization to larger networks is assumed. All execution is sequential on one host using isolated scratch reference stores, not networked scheduling. Verification reruns the experiment; candidate counts exclude qualification/replay overhead. No live deployment or runtime fingerprint changes.

Source at adeaefea4b55a458060d7a82eae10495e3050dd4; function-body syntax checked, native qualification pending. Fixture uses two paired trials, 128 first-round and 48 candidates per treatment arm, identical seeds and parent, six survivor slots, and verifies receipt replay, matched allocation, exploration floor and rejected invalid settings.

Native v0.48 campaign anchoring passed 22 checks on both platforms in [run 48623780022](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48623780022). The same run passed five additional native integration checks each for v0.46 runtime selection and v0.47 persistent selection. Concurrent v0.49 host-specific capability benchmarking passed [run 48623907347](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48623907347); additional native counts not assumed here.

## v0.51 persistent performance observation aggregation

The [observation catalog](msdb-observations.mjs) imports benchmark reports as immutable SHA-256-addressed files. It checks envelope/host integrity, sample counts, duplicate coordinates, repeated workload consistency, phase totals, recomputed latency summaries and process memory summaries. Identical observations are reused. Partial and blocked records remain visible in audit but do not contribute to comparative rankings.

```sh
node research/micro-skill-db/msdb-observations.mjs --import ./observations observation.json
node research/micro-skill-db/msdb-observations.mjs --audit ./observations
node research/micro-skill-db/msdb-observations.mjs --inspect ./observations OBSERVATION_HASH
node research/micro-skill-db/msdb-observations.mjs --aggregate ./observations filters.json
node research/micro-skill-db/msdb-observations.mjs --selftest
```

Aggregation groups only complete records sharing the exact host profile hash, policy and index hashes, protocol, observed input workload, ordered implementation identities and coordinate projections. It reports both median-of-run-medians and pooled sample statistics, process-wide observed memory maxima, observation IDs and reference latency ratios. Filters support hostHash, policyHash and source-qualified selection; maxRuns, offset and limit bound the returned analysis. Distinct host profiles are never pooled. No policy is changed automatically. The host fingerprint identifies reported profile characteristics, not a unique or authenticated physical machine; identical configurations can share a group. Raw reports are trusted local observations, not authenticated hardware evidence; catalog validation cannot establish that timing measurements actually occurred. Limits: 256 directory entries, 8 MiB per observation, up to 64 included runs, existing benchmark caps. Audit reads all entries before selecting runs, so the aggregation limit is not a scan-time bound. No individual capability memory attribution or parameter footprint accounting yet.

At d4be2406a3ee0ffa3137d37d3594aa91f4a3d289, 16 fixture assertions passed using actual retrieved benchmark functions with synthetic time/memory and injected storage. Four complete observations formed three groups; one partial observation was excluded, duplicate import was idempotent, summary tampering and duplicate samples were rejected. Observed workload identity added to grouping at d4b7946ada5cf1b79ea0636f5b212594044126d5. Native selftest uses real filesystem publication, SHA-256 and synthetic observations (four additional assertions pending). CI added at 1075daf24d6c8aeeeae8a796d7de620234177125.

Native benchmark verification: [run 48623907347](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48623907347) passed on both Windows and Ubuntu. For the NOT demonstration (four measured samples per route), Windows AMD EPYC 7763 reported median total verified invocation latency 1.2704 ms for built-in typed neural and 2.97005 ms for extension program; Ubuntu Intel Xeon 6975P-C reported 0.5501495 ms and 0.599405 ms respectively. These are actual small CI observations, not isolated inference timings or generalizable speedups. External campaign anchors passed in the same run.

## v0.52 larger shared-cosine allocation benchmark suite

```sh
node research/micro-skill-db/msdb-allocation-suite.mjs --selftest
node research/micro-skill-db/msdb-allocation-suite.mjs --run suite.json
node research/micro-skill-db/msdb-allocation-suite.mjs --verify suite.json TRUSTED_SUITE_HASH
```

The suite expands the synthetic XOR/XNOR benchmark into two independently qualified three-input parity workloads: pair/triple (four outputs, 12 cosine units, 100 initial parameters) and all-pairs/triple (six outputs, 16 cosine units, 166 initial parameters). Each scalar reference has all eight independent truth-table examples. The intentionally redundant seeds include repeated, sign-inverted and unused cosine units. Every vector seed is exhaustively qualified on all eight joint input cases. Each workload runs two paired trials (seeds 123 and 9876), three islands, six survivor slots, two generations, 24 shared baseline candidates and 36 candidates per treatment arm, with a four-candidate exploration floor. Total assigned candidate allowance is 384, excluding replay and reference qualification.

The report preserves full v0.50 benchmark receipts and summarizes actual evaluated counts, estimated parameter-case work, novel survivors, shape diversity, parameter reductions, and whether the adaptive allocation actually differs from the uniform treatment. Explicit wins/losses/ties are descriptive, not statistical evidence of superiority. Larger workloads and short baseline allocations are designed to reduce premature saturation; no guarantee of a differentiated allocation or unsaturated outcome. The suite is still a synthetic discrete compression experiment, not a general-purpose training benchmark. All fixtures are built in disposable local stores; no live capability publication or existing runtime fingerprint changes. Full suite verification independently rebuilds the fixtures and reruns the experiment; the CI selftest checks receipt persistence and wrong-hash rejection but does not perform a second full suite replay.

Source at d3c18a82a227f2fb9c64b12f333e7cd7983b5967; function-body syntax checked, native qualification pending.

Native v0.50 paired benchmark passed 23 checks on both platforms in [run 48633638576](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48633638576). Both trial seeds reached seven parameters in the common first round; adaptive and uniform each allocated/evaluated 96 second-round candidates, incurred 13,132 estimated parameter-case operations and retained zero novel second-round survivors. Both adaptive splits were identical to uniform (24/24), and both trials tied. This validates the protocol but does not establish an adaptive advantage. The same run passed five additional native v0.49 host benchmark checks. Concurrent v0.51 observation catalog aggregation passed [run 48633777936](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48633777936); no additional integration counts assumed.

## v0.53 structural resource accounting across capability representations

The [resource inspector](msdb-resources.mjs) resolves a live unified descriptor and expands its actual selected backend. Typed built-ins and neural extensions count dense weights, biases, nonzero weights, affine multiplications/additions and separate square, threshold and cosine activations. Scalar and vector cosine layers are counted as stored (shared vector layers are not duplicated per coordinate). Program extensions count DSL node visits and recursively expand pinned program calls. Legacy graphs expand their typed primitive nodes; heterogeneous graphs expand their stored leaf bindings after strict unified descriptor verification.

```sh
node research/micro-skill-db/msdb-resources.mjs --inspect ./graphs catalogs.json unified-index.json request.json
node research/micro-skill-db/msdb-resources.mjs --selftest
```

The report includes per-invocation counts (repeated calls counted repeatedly), logical parameter bytes at eight bytes per Number, per-node breakdown, distinct inspected serialized JSON payload sizes, payload hashes, reported dependency identities, unknown costs and a profile hash. Unique inspected payload bytes count each source/ID/content identity once, even if repeatedly invoked; they are not on-disk size, resident memory, a full transitive storage closure, or incremental installation cost. Extension payloads are definitions rather than complete stored envelopes. Historical graph children, experimental reference programs and other nonexecuted qualification dependencies are not included in inspected payload totals. No arithmetic equivalence between cosine, threshold, square or DSL operations is assumed, and dense zero-weight arithmetic is counted because the existing evaluators still multiply it. Counts omit live qualification, oracle execution, output decoding, dispatch and validation overhead. Untyped or unsupported representations are flagged incomplete, never silently treated as zero-cost complete implementations.

Limits: 256 expanded visits, depth 12, existing catalog and execution qualification limits. The inspector may require requalification for every visited dependency; its count budget is not a wall-time bound. It does not execute a benchmark or mutate any capability, selection policy or existing engine fingerprint.

At 40e10d84bec4b1dac884c4eb7290d36b0fb66657, 14 assertions passed with injected descriptors and backend fixtures across all six source types. A heterogeneous graph accounted for 18 logical parameters, 144 logical parameter bytes, eight expanded leaf invocations and seven distinct inspected payloads. Repeated child calls, shared vector layers, unknown backend cost and cycle rejection were checked. Native selftest compares a real built-in NOT against a persisted double-NOT graph and verifies doubled invocation counts and deduplicated payloads (four assertions pending native verification). CI added at 535988c9580ada1c1cf5f984e2d871c779ab5aeb.

Native verification update: [run 48633777936](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48633777936) passed persistent observation aggregation and paired adaptive/uniform allocation benchmarking on both Windows and Ubuntu.

## v0.54 qualified topology regrowth and recovery experiments

```sh
node research/micro-skill-db/msdb-regrowth.mjs --selftest
node research/micro-skill-db/msdb-regrowth.mjs --run ./local-extensions parent.json TRUSTED_STATE_HASH settings.json experiment.json
node research/micro-skill-db/msdb-regrowth.mjs --verify ./local-extensions parent.json TRUSTED_STATE_HASH experiment.json TRUSTED_EXPERIMENT_HASH
```

Regrowth generates behavior-preserving expansion hypotheses from the verified parent champion: split an existing hidden unit into two duplicate activations with divided successor weights, append a dormant hidden unit with zero outgoing weights, or insert an identity transform between layers. Every candidate is independently qualified against all pinned reference outputs and joint cases. Mathematical equivalence is not presumed to guarantee binary64 equivalence. Bounds: 1–64 expansion proposals, 1–4 extra seeds, maximum parameter growth factor 1–4, existing 32-unit/16-layer and candidate qualification budgets, 20 million estimated parameter-case operations for preparation. Selection favors different methods and architectural shapes before filling available seed slots. The parent champion is retained in both arms.

The control uses existing survivors; the regrowth arm introduces qualified expanded configurations, replacing nonelite seeds if necessary. Both start fresh bounded searches with identical RNG seed, population capacity, generation and candidate settings. The receipt retains preparation attempts, extra qualification work, selected seeds, both complete search states, and lexicographic architecture comparison (parameters, cosines, layers). Equal architecture scores tie. Regrowth may not improve results: the existing search does not train arbitrary intermediate networks, and only qualified candidates survive. This matches subsequent search allowances, not total computation or necessarily initial population sizes. Preparation work is additional. No automatic insertion into existing search histories, no live publication, and no existing runtime fingerprint changes.

Source at bdb4ae8bd9787e9799fd629f3fa4690bfe62026e; function-body syntax checked, native qualification pending. The fixture tests all three expansion methods, exhaustive eight-case qualification, parent preservation, bounded recovery, full receipt replay and growth-limit rejection using the 100-parameter parity workload after an initial search.

Native v0.52 larger allocation suite passed 35 checks in [run 48636345863](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48636345863) on both platforms. Four out of four adaptive allocations differed from uniform, but all four architecture outcomes tied: 100→92→76, 100→84→68, 166→146→126 and 166→146→136 parameters. Each treatment evaluated 144 candidates. Adaptive estimated parameter-case work was 490,016 versus uniform 491,168 (0.23% lower); no evidence of general superiority. Concurrent v0.53 structural resource accounting passed [run 48636627514](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48636627514); additional integration counts not assumed.

## v0.55 resource-constrained multi-objective capability selection

The [multi-objective selector](msdb-multiobjective.mjs) ranks the already qualified routes in an immutable selection policy. It checks the current reference and candidate descriptors, generates live structural resource profiles, and optionally joins a specific comparable observation group by exact host, policy, index, route identities and coordinate projections. Unknown requested costs block eligibility rather than being converted to zero. Explicit upper bounds exclude over-budget implementations. All objectives are minimized: the report includes a Pareto frontier and a lexicographic ranking in the user's stated objective order. The default objectives are logicalParameterBytes then uniqueInspectedPayloadBytes. No implicit weighting of incomparable operations or automatic policy changes.

```json
{"objectives":["logicalParameterBytes","leafInvocations"],"constraints":{"uniqueInspectedPayloadBytes":65536}}
```

```sh
node research/micro-skill-db/msdb-multiobjective.mjs --select ./policies ./graphs catalogs.json unified-index.json policy.example@1 objectives.json
node research/micro-skill-db/msdb-multiobjective.mjs --selftest
```

Supported objectives and constraints: parameters, logicalParameterBytes, uniqueInspectedPayloadBytes, affineMultiplications, affineAdditions, squareActivations, thresholdActivations, cosineActivations, programNodes, programCalls, leafInvocations, dependencyCount, medianLatencyMs and p95LatencyMs. Latency requires the optional observation catalog directory after objectives.json, exact hostHash and groupHash in the specification, and a minimum number of complete comparable runs (minRuns, default 2). The latency metrics are median of per-run total invocation medians and pooled total-invocation p95, not isolated inference or guaranteed upper bounds. An incomplete observation scan due to the 64-run aggregation limit is rejected. Selection reports retain the observation IDs and structural profile hashes for review. The output winner is null when no route meets all constraints. The report is advisory and does not override the existing selection policy ranking, grant permissions, launch a route or automatically publish a replacement policy.

Limits: at most 13 previously qualified routes, the existing resource expansion/observation budgets and finite-domain policy scope. Logical parameter bytes and unique inspected JSON bytes are not actual allocated memory or complete installation size; constraints cannot be expressed as measured per-capability RAM limits. Host profiles and benchmark records are trusted observations, not authenticated machine attestation. No automatic candidate discovery, runtime budget enforcement or production LCI integration. Existing engine fingerprints unchanged.

At c0c843f66ee8a8b53c106143fa845c8f94cbf33f, 14 fixture assertions passed with injected resource profiles and comparable observation groups. The controlled comparison produced two nondominated alternatives: a smaller implementation and a faster implementation; reversing objective priority reversed the recommendation. Unknown costs, unavailable measurements, insufficient runs, invalid constraints, mismatched identities and impossible budgets were exercised. Native selftest builds a real triple-NOT registered macro-skill, qualifies it against built-in NOT, checks structural ranking and Pareto frontier, and confirms the policy was unchanged (four additional assertions pending native verification). CI added at 030bd665c3550ef60e2ac833c7b0f5077aefc1a8.

Native verification update: [run 48636627514](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48636627514) passed structural resource accounting on Windows and Ubuntu.

## v0.56 bounded automatic alternative route discovery

The [route discovery module](msdb-discover-routes.mjs) starts from a live pinned reference and searches unified snapshot metadata for typed input-domain containment and compatible output shapes/types. It considers the reference's other backends first, then source-qualified keys in deterministic order. Named tuple coordinates are matched explicitly; single-coordinate search and positional tuple matching require opt-in. Experimental candidate execution requires separate explicit opt-in. The shortlist is evaluated through the existing runtime selector across the entire declared finite comparison domain; matching routes can be used to preview an immutable selection policy. Policy preview repeats qualification and checks the reference behavior fingerprint and exact route identities against discovery. It does not publish automatically.

```json
{"reference":{"selection":"builtin:logic.not@1"},"allowCoordinateProjection":true,"maxRows":128,"maxCandidates":12,"maxCalls":256}
```

```sh
node research/micro-skill-db/msdb-discover-routes.mjs --discover ./graphs catalogs.json unified-index.json discovery.json
node research/micro-skill-db/msdb-discover-routes.mjs --prepare ./graphs catalogs.json unified-index.json discovery.json ./policies policy.discovered@1 reference
node research/micro-skill-db/msdb-discover-routes.mjs --selftest
```

The discovery report retains the shortlist, compared results, counterexamples, skipped categories, omitted rows and alternatives, comparison completeness and a matched-only policy specification. A prepared report contains a nested policy record; save that record separately and publish using the existing selection-policy command after review. Incomplete discovery can still produce a policy for the fully matched subset; absence of a match is not a global proof of nonexistence. Limits: at most 512 scanned rows (128 default), 12 candidates, 512 invocation attempts per comparison (256 default), 64 complete input cases, plus a separate policy preview comparison and reference-table capture. Metadata filtering is not semantic qualification; equivalent outputs are observed only on the declared finite domain. No automatic neural synthesis, global optimum claim, resource-aware policy mutation or fingerprint changes.

At 302aab58da87842526c62da3f18430f817a4c0a0, 15 fixture assertions passed using the retrieved actual runtime selector with injected execution/storage fixtures and a synthetic digest. Six rows were scanned; two alternative routes matched (an alternative backend and an explicitly projected tuple coordinate), two nonmatching alternatives were rejected, and experimental opt-in, omissions, call budget, pin mismatch and policy preview were exercised. Native selftest builds a registered NOT graph, retrieves it automatically, previews a policy without publication, then explicitly publishes and invokes it (four additional assertions pending). CI added at 198c30a6374990e43b87723bd6689aeafcc84770.

Native verification blocker: [run 48639112925](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48639112925) failed on both platforms in the preceding topology-regrowth selftest with "expected 3 got 2"; the v0.55 multi-objective step was skipped. The v0.55 and v0.56 downstream steps now run when the job has not been cancelled, even after an earlier test failure; failures still fail the job. The concurrent regrowth implementation and its assertions were not altered.

## v0.57 immutable resource-aware policy successors

The [policy successor module](msdb-policy-successor.mjs) prepares sequential versioned execution policies from an existing base qualification policy and a separately published candidate-pool policy. Both must bind the same index, reference descriptor/projection, comparison domain and complete expected-result table. The previous selected route must remain in the candidate pool. Structural multi-objective ranking must establish a strict lexicographic improvement or demonstrate that the previous route exceeds the newly requested resource constraints. A tie, unknown previous-route costs or an empty eligible set cannot produce a successor. A successor may change objective priorities explicitly; improvement is relative to the newly supplied objectives, not necessarily the predecessor's original objectives.

```sh
node research/micro-skill-db/msdb-policy-successor.mjs --preview ./successors ./policies ./graphs catalogs.json unified-index.json policy.base@1 policy.pool@1 objectives.json reference > successor.json
node research/micro-skill-db/msdb-policy-successor.mjs --publish ./successors ./policies ./graphs catalogs.json unified-index.json successor.json
node research/micro-skill-db/msdb-policy-successor.mjs --run ./successors ./policies ./graphs catalogs.json unified-index.json policy.base@2 args.json
node research/micro-skill-db/msdb-policy-successor.mjs --audit ./successors ./policies ./graphs catalogs.json unified-index.json
node research/micro-skill-db/msdb-policy-successor.mjs --selftest
```

Append the previous successor ID after the fallback argument to preview another sequential version. Successors use a separate directory and record schema from qualification policies; IDs are scoped to their respective libraries. Publication recomputes the selection and verifies exact record equality. Execution checks the immutable predecessor chain, source policy identities, current reference descriptor, selected route descriptor and structural resource profile hash, then guards the projected result against the retained reference table. Fallback modes are none, reference and ranked; only eligible routes may execute. Reference fallback is refused at preparation if the reference exceeds constraints. Previous policies remain unchanged and callable through their original interface. Missing predecessor, stale index or changed resource evidence blocks the affected execution path. Resource-profile checking adds invocation overhead.

Limits: same catalog snapshot, finite comparison domain, 13 eligible routes and at most eight predecessor edges; existing resource accounting and policy limits apply. Latency-driven persistent successors, cross-index policy migration, runtime RAM or time limits, authenticated admission and automatic activation are not implemented. Structural byte estimates are not actual memory limits. Trusted local files only. Existing qualification and graph adapter fingerprints unchanged.

At 652843c3c46ff2d34bf5cee90e9ce11777deb13a, 16 fixture assertions passed using the actual retrieved multi-objective selector with injected policy/resource/execution/storage fixtures. Two sequential successors were prepared and published; wrong results and profile drift triggered explicit eligible fallback; no-improvement, over-budget reference fallback, invalid input, altered receipt and missing predecessor were rejected. Depth preflight corrected at 3583045bcdc88c8a73cc908914f12fb8b6b01eab to prevent publishing beyond the lineage budget. Native test creates an actual triple-NOT graph and compares its qualified built-in alternative, persists a resource-aware successor and verifies execution/readback/base preservation (four additional assertions pending). CI added at 7aad65cc42486fef8419c8973cd58532747f9f8b.

Verification update: [run 48648342068](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48648342068) passed v0.55 resource selection and v0.56 discovery on Ubuntu despite the earlier regrowth failure; Windows had not completed those steps at the time of recording. Regrowth failure remains visible and has not been changed by this work.

## v0.58 strict cross-index policy migration and early deployment EA2

The [policy migration module](msdb-policy-migrate.mjs) prepares a new version of an existing qualification policy when the catalog snapshot changes but all qualified route descriptors and reference behavior remain identical. The old index and original policy remain retained. Every previously qualified route must still be available with its original content, backend, runtime fingerprint and projection. Migration independently requalifies the complete declared input domain, compares the original reference table and behavioral fingerprint, and requires identical qualified route ordering. Missing or changed implementations fail closed; migration cannot silently discard routes or introduce new alternatives.

```sh
node research/micro-skill-db/msdb-policy-migrate.mjs --preview ./migrations ./policies ./graphs catalogs.json old-index.json new-index.json policy.example@1 > migration.json
node research/micro-skill-db/msdb-policy-migrate.mjs --publish ./migrations ./policies ./graphs catalogs.json old-index.json new-index.json migration.json
node research/micro-skill-db/msdb-policy-migrate.mjs --inspect ./migrations ./policies ./graphs catalogs.json old-index.json new-index.json policy.example@2
node research/micro-skill-db/msdb-policy-migrate.mjs --selftest
```

Explicit publication repeats migration qualification, publishes the immutable successor policy, then writes the linked migration receipt. This is not a cross-directory transaction: a failure after policy publication but before receipt publication can be retried with the same immutable record. The destination index must equal a current live snapshot. Keep historical index files for lineage inspection; source policy reads are historical verification, not authorization to invoke against the new catalog. Limits: same adapter fingerprints, 13 routes, 64 cases, at most 512 comparison attempts, existing policy/storage budgets. This is migration of qualification policies, not resource-policy successor chains, engine versions or latency observations. No automatic activation or policy mutation.

At db7a100eaf03527063a57d348c337bf27d7d454f, 11 fixture assertions passed with injected historical and new policy libraries, descriptors, storage and synthetic digest. Native test adds an unrelated real extension to a catalog, migrates the original NOT policy, checks invocation and confirms the old policy is preserved (four additional assertions pending). CI added at 0916657639b64d73281426b3868883baaf3e4042.

### Early deployment archive
EA1 frozen commit [b9e399d4756e17860c65de7092dc5b1f52a69694](https://github.com/mrcalzon02/HB-TTRPG-tools/tree/b9e399d4756e17860c65de7092dc5b1f52a69694) passed both platform acceptance jobs in [run 48652603898](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48652603898). EA2 is frozen separately at [00eb1f6f83ab6246b9c59c12a3e8b8a7e7610146](https://github.com/mrcalzon02/HB-TTRPG-tools/tree/00eb1f6f83ab6246b9c59c12a3e8b8a7e7610146), with local subprocess shadow evaluation, allowlisted deterministic arithmetic/logic, activation and identity checks, independent expected-value oracle, baseline comparison, bounded batches, explicit error statuses and hashed reports. [EA2 run 48656348761](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48656348761) passed on Windows and Ubuntu (8 activation, 11 shadow fixture and 5 native shadow assertions per platform; all five MSDB results matched the independent oracle and one wrong supplied baseline was detected). Both source/evidence packages were uploaded. These are isolated evaluation packages, not production LCI integration. [Operator instructions](https://github.com/mrcalzon02/HB-TTRPG-tools/blob/00eb1f6f83ab6246b9c59c12a3e8b8a7e7610146/research/micro-skill-db/SHADOW-EVALUATION.md). EA2 assertions are tracked separately from the native research ledger.

Native verification update: [run 48649765218](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48649765218) passed v0.55, v0.56 and v0.57 on both platforms, although regrowth failed. Concurrent regrowth fixture repair is present in the research branch; [run 48655916547](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48655916547) passed the full Ubuntu job, Windows still pending at time of recording. No regrowth implementation change was made in this migration work.

## v0.59 first-generation resource successor migration and EA3

The [resource successor migration bridge](msdb-successor-migrate.mjs) consumes two independently published strict qualification-policy migration receipts (base and candidate pool), verifies the historical first-generation resource successor, and prepares a new successor against the expanded catalog. It requires identical structural ranking, constraints, eligible-route ordering, fallback, Pareto frontier and resource evidence values. Resource profiles are regenerated under the new snapshot, not copied. A changed ranking or unavailable source policy fails closed. Only first-generation resource successors (no previous successor field) are supported; deeper chains and cross-engine migration are deliberately rejected.

```sh
node research/micro-skill-db/msdb-successor-migrate.mjs --preview ./bridges ./migrations ./successors ./policies ./graphs catalogs.json old-index.json new-index.json policy.example@2 policy.example@2 policy.pool@2 > bridge.json
node research/micro-skill-db/msdb-successor-migrate.mjs --publish ./bridges ./migrations ./successors ./policies ./graphs catalogs.json old-index.json new-index.json bridge.json
node research/micro-skill-db/msdb-successor-migrate.mjs --selftest
```

The last two preview arguments identify qualification migration receipts, not resource successor records. All directories are separate. The destination index must be current. Publication repeats preparation, publishes the new immutable successor, then stores the bridge receipt. This is not a cross-directory transaction; retry the same receipt after interrupted publication. Historical records are retained. No automatic activation, latency-based migration or runtime memory guarantees. Existing engine fingerprints unchanged.

At 651392d474b31240fd6d90b8814d29a05ed0b25b, nine injected fixture assertions passed. Native test adds a real extension to an existing graph catalog, migrates both qualification policies, requalifies and executes the new resource successor, and verifies historical preservation (four additional assertions pending). CI added at 9db80a8fb29a469e962c04626d523655cd38f288.

### Early deployment EA3
EA3 frozen commit [618634a3ea00e0f514dfd2937dc87dd56ec2dcaf](https://github.com/mrcalzon02/HB-TTRPG-tools/tree/618634a3ea00e0f514dfd2937dc87dd56ec2dcaf) adds immutable shadow report retention, independent consistency checks, duplicate detection, review-required evidence retention and grouped diagnostic aggregation. [Run 48671693697](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48671693697) passed both Windows and Ubuntu; both source/evidence artifacts uploaded. Ledger adds 15 fixture and four native assertions per platform; early deployment assertions tracked separately. [Operator instructions](https://github.com/mrcalzon02/HB-TTRPG-tools/blob/618634a3ea00e0f514dfd2937dc87dd56ec2dcaf/research/micro-skill-db/SHADOW-LEDGER.md). EA1/EA2 preserved. No physical LCI installation or production changes.

Native verification update: [run 48656688824](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48656688824) passed the entire v0.58 research suite on both platforms, including regrowth repair and strict qualification policy migration.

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
| v0.11 dynamic registration fixture assertions | 23 |
| v0.12 native extension bundle assertions | 20 |
| v0.13 native migration assertions | 18 |
| v0.14 candidate pipeline fixture assertions | 68 |
| v0.15 cosine adapter fixture assertions | 29 |
| v0.16 quadratic synthesis fixture assertions | 116 |
| v0.17 selector fixture assertions | 24 |
| v0.17 cosine library native assertions | 18 |
| v0.18 vector adapter fixture assertions | 20 |
| v0.20 vector compression fixture assertions | 21 |
| v0.19 structural evolution fixture assertions | 77 |
| v0.21 vector library native assertions | 23 |
| v0.22 population evolution fixture assertions | 41 |
| v0.23 vector population fixture assertions | 21 |
| v0.24 capability characterization fixture assertions | 55 |
| v0.25 checkpoint native assertions | 17 |
| v0.26 portable checkpoint native assertions | 21 |
| v0.27 isolation fixture assertions | 51 |
| v0.28 exact recovery fixture assertions | 21 |
| v0.29 persistent catalog recognition fixture assertions | 28 |
| v0.30 exact-state transport native assertions | 27 |
| v0.30 unified index fixture assertions | 15 |
| v0.30 unified index native integration assertions | 5 |
| v0.33 dispatch fixture assertions | 19 |
| v0.34 worker assignment native assertions | 21 |
| v0.35 cross-backend graph fixture assertions | 31 |
| v0.35 cross-backend graph native integration assertions | 12 |
| v0.36 coordinator native assertions | 22 |
| v0.38 immutable graph registration fixture assertions | 21 |
| v0.38 graph registration native integration assertions | 8 |
| v0.39 island exploration native assertions | 25 |
| v0.40 recursive composition fixture assertions | 16 |
| v0.41 persistent round native assertions | 29 |
| v0.42 graph transport fixture assertions | 12 |
| v0.42 graph transport native integration assertions | 9 |
| v0.43 campaign accounting native assertions | 25 |
| v0.44 unified graph retrieval and dispatch fixture assertions | 16 |
| v0.44 unified graph retrieval native integration assertions | 6 |
| v0.45 managed campaign native assertions | 24 |
| v0.46 reference-qualified runtime selection fixture assertions | 15 |
| v0.47 persistent selection policy fixture assertions | 20 |
| v0.46 runtime selection native integration assertions | 5 |
| v0.47 persistent selection native integration assertions | 5 |
| v0.48 campaign anchoring native assertions | 22 |
| v0.49 host-specific benchmark fixture assertions | 19 |
| v0.49 host-specific benchmark native integration assertions | 5 |
| v0.50 paired allocation native assertions | 23 |
| v0.51 observation catalog and aggregation fixture assertions | 16 |
| v0.52 larger allocation suite native assertions | 35 |
| v0.53 structural resource accounting fixture assertions | 14 |
| v0.55 constrained multi-objective selection fixture assertions | 14 |
| v0.56 automatic route discovery fixture assertions | 15 |
| v0.57 resource-aware successor fixture assertions | 16 |
| v0.58 strict cross-index policy migration fixture assertions | 11 |
| v0.59 resource successor migration fixture assertions | 9 |
| Cumulative recorded research assertions (excluding v0.6 filesystem fixture and native harness) | 44,948 |
| Native cross-process harness checks | 57 |
| v0.32 independent-process state handoff harness checks | 99 |
| v0.37 concurrent coordinator and anchor harness checks | 66 |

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
4. [Dynamic expansion foundation implemented v0.11] Unify extension/legacy discovery and composition, v0.12 extension bundle transport native passed; v0.13 explicit engine migration passed native tests with distinct test pins; v0.14 candidate qualification and affine synthesis passed native CI; v0.16 quadratic synthesis passed native CI; v0.17 architecture selection and bounded Boolean synthesis native passed. v0.19 bounded structural evolution native passed (77 assertions; run 48468347968). v0.22 seeded population search native passed. v0.24 finite-domain characterization native passed; v0.27 original-input ancestor isolation native passed; v0.29 persistent extension catalog recognition and pinned reuse native passed; v0.30 unified catalog indexing native passed; v0.33 live-checked dispatch native passed; v0.35 typed heterogeneous graph execution native passed; v0.38 persistence repaired after native filename-regex failure; v0.40 bounded recursive graph expansion native passed; v0.42 graph closure transport native passed; v0.44 unified six-source retrieval and strict graph invocation native passed; v0.46 reference-qualified runtime selection native passed; v0.47 persistent guarded selection policies native passed; v0.49 host-specific benchmarking native passed; v0.51 persistent comparable observation aggregation native passed; v0.53 structural resource accounting native passed; v0.55 resource-constrained ranking, v0.56 automatic route discovery and v0.57 resource-aware policy successors native steps passed both platforms; v0.58 strict cross-index qualification policy migration native passed; v0.59 first-generation resource successor migration implemented. EA3 deployment acceptance passed both platforms. Next add deeper successor chain migration, all-backend transport regression fixtures, independent specification/holdout protocols, internal boundary characterization and deeper polynomial synthesis; preserve domain contracts.
5. [Cosine adapter v0.15 and persistent library v0.17 native passed] v0.18 adds initial shared-layer discrete vector qualification. Native vector verification and v0.20 compression passed; v0.21 persistent vector publication native passed; v0.23 vector population search native passed. v0.25 vector checkpoint replay native passed; v0.26 portable checkpoints native passed; v0.28 exact recovery native passed; v0.30 exact-state transport native passed; v0.32 independent-process handoff native passed; v0.34 bounded work assignments native passed; v0.36 persistent coordinator native passed; v0.37 concurrent acceptance and anchors native passed; v0.39 independent island exploration and reconciliation native passed; v0.41 persistent island rounds native passed; v0.43 cumulative budget accounting and adaptive allocation native passed; v0.45 managed policy and successor authorization native passed; v0.48 external campaign anchors native passed; v0.50 paired allocation benchmark native passed (two tied, identical-allocation trials); v0.52 larger multi-output benchmark suite native passed (four differentiated allocation trials, four architecture ties); v0.54 qualified topology regrowth fixture repair native passed both platforms. Next alternative selection pressure, adaptive mutation and stagnation criteria, guarded campaign operations and independent process scheduling.
6. Evaluate learned subnetworks, DNWLE/InterLat adapters, and LCI distribution only after independent execution tests.

Keep this queue updated rather than creating parallel roadmaps. Do not promote experimental configurations solely on successful sample tests.

## Optional DNWLE continuous FP64 backend

[msdb-dnwle-fp64.mjs](msdb-dnwle-fp64.mjs) is an opt-in external catalog/execution wrapper, not a change to the integer/Boolean graph or native catalog contracts. It accepts an existing verified MSDB index and dispatcher plus a caller-supplied qualified DNWLE FP64 adapter and explicitly trusted model receipt digests. Continuous requests require source-qualified `dnwle-fp64:<id>:<modelDigest>`, backend `dnwle-fp64`, explicit experimental opt-in and exact eight-coordinate little-endian FP64 hex input; output is one FP64 hex scalar. Native requests remain routed to the existing dispatcher. Manifest/index/plan hashes and model snapshot are bound and rechecked; no implicit coercion, catalog mutation, registration into the six-source native index or execution authorization. The external adapter cannot be used as a native graph node.

Cross-project V8 qualification executed actual pinned MSDB discovery/dispatcher and DNWLE model/adapter bodies: 768 exact continuous outputs, four native typed invocations, six admitted and two blocked models, 37 refusal controls, 1580 assertions per replay, two identical replays. [DNWLE evidence](https://github.com/mrcalzon02/Dens-Mortis/commit/bf3c698e60bbe9767570245653d11c0c93386ebb). Native cross-repository import/CLI and physical runtime resource qualification remain separate; this does not install a live LCI backend or alter engine pins. Independent trusted task identity, authorization and continuous reference semantics remain required. Existing version and roadmap are preserved.

## Optional mixed native/FP64 graph

[msdb-mixed-fp64-graph.mjs](msdb-mixed-fp64-graph.mjs) adds a separate ordered, bounded experimental graph facade over the existing typed dispatcher and DNWLE external FP64 catalog. Explicit ports: Boolean, bounded integer, FP64 scalar hex and eight-coordinate FP64 vector hex. Native typed builtin operations and content-bound external specialist nodes remain distinct; explicit Boolean-to-sign, coordinate selection and eight-scalar packing nodes bridge contracts. No implicit float coercion, no forward references/cycles, no change to the existing native graph grammar or engine pin. Caller-pinned graph/index/catalog hashes and invocation plans are rechecked, preview cannot execute until graph hash is independently accepted. Per-leaf plan/result digest trace; no execution authority. Source commit 32a4bf63cc066dda7fbfbe22188132154075e921, blob 0de6294dd0a4dc60db2e4c5889388988e8c6acc7. [DNWLE 060 qualification](https://github.com/mrcalzon02/Dens-Mortis/commit/a1418809823aeb49215829aedfae145cbbe28911): 128 requests, 384 exact output comparisons and actual leaf calls (native Boolean NOT followed by two independently trained continuous specialists), 271 assertions and 13 refusal controls per V8 replay, two exact replays. Uses actual retrieved MSDB/DNWLE function bodies and explicit dependencies; full native ESM/CLI import, native graph registration, parallel execution, signed authority and live LCI integration are not qualified. Existing production defaults unchanged.
