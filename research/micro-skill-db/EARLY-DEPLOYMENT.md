# Ars Minima — early deployment evaluation 0.57-ea1
Date: 2026-12-10. This is a frozen research baseline, not a production release or a live LCI installation.

## Archive and evidence
- Research implementation commit: `5625e0361202304fea8b271802852321eb634156`.
- Archive branch: `ars-minima-early-20261210`; development continues on `ars-minima`. Use the exact archive commit for reproducibility, not an advancing branch.
- Research CI [48649765218](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48649765218): Windows and Ubuntu independently passed unified invocation, resource-constrained selection, automatic route discovery and resource-aware policy successors. Full suite remains failed at the topology-regrowth experiment (expected 3 got 2). Regrowth and evolutionary campaigns are excluded from the early activation path, not repaired or waived.
- Cumulative research ledger: 44,928 recorded assertions at the frozen base, including fixture assertions; not 44,928 deployment tests. Native launcher acceptance is separate.
- No dependencies beyond Node.js 22 and its standard library are required by the local launcher. Use a user-owned directory with hard-link support. No credentials, network listeners, services, package installer, admin access, external model weights or live LCI data are required.

## Five-step activation shortlist
1. Check out the frozen archive and check `node --version` (Node 22). Run `node research/micro-skill-db/msdb-early.mjs --selftest`. Require all eight checks. Do not proceed on failure.
2. Create a new, disposable workspace (its parent directory must exist):
   `node research/micro-skill-db/msdb-early.mjs --init ./msdb-eval`
   This creates six-source local catalogs, a programmatic NOT extension, a graph using that extension, an automatically discovered and independently qualified demo policy and a hashed activation receipt. Only the seeded demonstration is published.
3. Reopen and verify: `node research/micro-skill-db/msdb-early.mjs --verify ./msdb-eval`. Test direct typed invocation using the request example below, and guarded policy invocation using the argument example.
4. Assess local latency, process memory snapshots and structural costs: `node research/micro-skill-db/msdb-early.mjs --assess ./msdb-eval ./msdb-observation.json`. Use a new output filename per run. Observations are retained in the evaluation workspace and can be aggregated. Do not interpret process RSS as per-capability memory or latency as a universal speedup.
5. Pilot LCI integration in shadow mode: an operator-owned client can call the launcher as a local subprocess, parse JSON stdout and require exit code zero plus valid response schema, identity and result. Use an explicit request allowlist, input limits, timeout and process isolation in the caller. Compare with the existing LCI route; do not replace live inference, enable automatic policy publication or connect production credentials yet.

Example request.json:
```json
{"selection":"builtin:logic.not@1","backend":"typed-neural","args":[true]}
```
```sh
node research/micro-skill-db/msdb-early.mjs --invoke ./msdb-eval request.json
```
Expected result: false. For a guarded policy use args.json containing `[true]`:
```sh
node research/micro-skill-db/msdb-early.mjs --run-policy ./msdb-eval policy.early_not@1 args.json
```
Expected result: [false]. Failure is nonzero exit or explicit failed status. All evaluation data remains in the chosen workspace. The launcher refuses reinitialization and stale catalog snapshots; preserve failed workspaces for diagnostics, create a fresh one for retry, and never point it at existing LCI storage.

## Initial deployment gates
- Mandatory: launcher smoke tests pass on the target OS; two Boolean truth-table results; immutable seeded identities; reopen verification; direct typed execution; guarded policy execution; overwrite refusal; retained benchmark and observation aggregate.
- Shadow evaluation: begin with deterministic arithmetic/logic only; compare results independently, record route identity, duration, errors and host profile. Escalate only after zero observed incorrect outputs in the bounded workload and successful clean reopen. This is a finite pilot, not a statistical safety guarantee.
- Keep experimental cosine/vector invocation disabled in the early launcher. Existing research APIs remain available separately for sandbox evaluation. General model extraction, evolutionary regrowth, distributed scheduling, network service, cross-index policy migration, authentication, production LCI integration and automatic activation remain out of scope.
- Rollback: stop the evaluation subprocess and retain its workspace/observations. No live service or production files are modified. Recreate from the pinned source in a fresh directory if necessary.

## Packaging
The dedicated early-evaluation workflow runs the launcher smoke test on Windows and Ubuntu and uploads the source folder, evidence JSON and SHA-256 manifest as per-platform CI artifacts after successful smoke execution. This is separate from the full native research suite and does not imply that suite has passed. Verify the run and exact commit before treating a package as accepted. No GitHub release or production installation is asserted by this checkpoint.
