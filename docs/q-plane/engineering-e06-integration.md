# E06 — unified library and explicit cross-module adapters

Base inspected 5cee06cc524aa6ffb06e36995069c81c429a6def. Import `tools/q-plane/index.mjs` for namespaces core, transforms, constraints, geometry, succession, integration. Existing five module APIs unchanged. Generic abstract mathematical software, not physical validation, radiation/material model, new mathematical field or complete Q engine.

## Integration contract

- appendViewSample(graph,view,binding): verifies exact transform replay; explicit graphId, sourceId, plane, context, sampleId and q; original source frame/epoch/unit match graph. Signed Delta invariant under transform; inserts exact normal observation, lateral null; retains original graph, view and binding. Caller declares point, q and inherited plane correspond; no verified spatial calibration.
- constrainCounts(network,relation,binding): mapping of every state label to unique (context,target) of relation, declared population and fixed source label; checks target frame/epoch/context against count scope. Adds zero count constraint for disallowed states. Requires relation applies to every population member. No uniform mass or history probability. Original network, relation and mapping retained; cohort semantics caller declared.
- integerPeakBounds(graph,N): exact ceil lower and floor upper from nonnegative rational magnitude envelope, conditional on integer peak magnitude; retains envelope. Empty integer interval contradicts integer hypothesis.
- peakSuccession({scope,graphs,states,contexts,stateCost,grid,budget}): restricted graph series, matching frame, plane, chord, sign, source, terminal, progression, unit, caller-declared common series. Hard constraints on finite integer peak catalog, no latent offsets or context sensitivity; geometry and temporal records retained. Minimum-change histories only, not all feasible histories or calibrated probabilities. Necessary envelopes do not imply globally smooth feasibility. No arbitrary continuous or multi-parameter catalog.

Provisional choices: namespace entry, explicit binding metadata, integer catalog bridge, per-process runner, hosted Node 22 CI. No source ID authentication, global frame graph, automatic uncertainty propagation, continuous probability solver, real-data calibration or exclusive Q advantage.

## Verification

Re-executed exact fetched E01–E05 sources and test bodies in current JavaScript isolate: 32,971 assertions passed (7,264 + 7,021 + 4,574 + 11,696 + 2,416); import/export wrappers adapted, not independent Node ESM execution. New integration suite executed against fetched modules: 24 checks passed. {"frame to graph exact signed Delta":2,"view retains origin":2,"incompatible plane rejected":2,"tampered view rejected":2,"immutable provenance":2,"geometry to integer peak":1,"geometry to temporal optimal cost":1,"temporal peak candidates":1,"temporal retains unresolved context":1,"global feasibility not claimed":1,"no catalog candidate explicit":1,"series plane mismatch":1,"relation to population excludes unsupported labels":1,"joint exact peak query":1,"no invented context probability":1,"relation population scope mismatch":1,"mapping duplication rejected":1,"replay exact":1,"negative signed excursion":1}. Workflow {"peakBounds":["2","2"],"optimalCost":3,"optimalPaths":"2","feasibleHistograms":"2","peakProbability":["1","1"],"contextProbability":["0","1"]}. Synthetic two-epoch graph series, exact large translation, inherited plane, integer peak bounds, hard optimal history, explicit relation support and one-member count model. No broad real-data or physical validation. Local Node 22 available but GitHub DNS blocked; exact checkout cannot be run directly here. Added Node runner and scoped CI workflow; run status must be verified separately. Runner reports subprocess elapsed time including startup and peak RSS in KiB, end heap used bytes. No measured Node performance claimed before completed run.

Run `node scripts/q-plane-verify.mjs`. E06 remains partial pending independent verification and broader benchmarks. Follow-on: consolidate shared arithmetic/validation kernels; strengthen resource limits, identity registry and cross-module adapters; calibrated models and expanded geometry/inference; representative data and release gates.

## Independent Node verification — December 7, 2026

Verified code commit dde806086346a39c671922d1034953a6fb73de05; [GitHub Actions run 47914139395](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/47914139395), job 146959290688, conclusion success. Node v22.23.5 on linux/x64. All 32,995 assertions passed in actual standalone ES-module subprocesses.

| Suite | Assertions | Elapsed ms | Peak RSS KiB | Final heap bytes |
|---|---:|---:|---:|---:|
| core | 7264 | 451 | 58804 | 5323080 |
| transforms | 7021 | 596 | 71176 | 6879136 |
| constraints | 4574 | 222 | 61168 | 7208984 |
| geometry | 11696 | 942 | 103756 | 15197168 |
| succession | 2416 | 105 | 64940 | 8843288 |
| integration | 24 | 42 | 55292 | 5763416 |

Total subprocess elapsed 2358 ms; maximum per-process RSS 103756 KiB. Single hosted-run measurement, includes Node startup and test overhead, not an engine-only timing or comparative full-workflow RAM test. Runner produced a JSON log; no separately uploaded artifact. Local checkout DNS was blocked, but the hosted execution removes the standalone Node verification blocker. Wider real-data comparison, full serialized-metadata benchmarks, robust adapters and physical validation remain pending. The preceding section records the pre-CI state. The initial integration write was interrupted by tool-call limits, and the first guarded ref update encountered a GitHub API error with concurrent changes; prepared blobs were rebased onto current main without force and readback verified.
