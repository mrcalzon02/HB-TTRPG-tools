# Ars Minima 0.57-EA2 — isolated LCI shadow evaluation
EA1 stays frozen at b9e399d4756e17860c65de7092dc5b1f52a69694. Its research implementation base is 5625e0361202304fea8b271802852321eb634156. EA2 adds only a local comparison adapter and independent acceptance packaging; the active research branch is not replaced.

## Activate
Use Node.js 22, extract the accepted source archive, and run these commands from the archive root:
```sh
node research/micro-skill-db/msdb-early.mjs --selftest
node research/micro-skill-db/msdb-shadow.mjs --selftest
node research/micro-skill-db/msdb-early.mjs --init ./msdb-eval
node research/micro-skill-db/msdb-early.mjs --verify ./msdb-eval
```
Use the actual activationHash from msdb-eval/activation.json in the batch. The LCI caller supplies its independently computed baseline result, not an MSDB-derived value. A hand-authored baseline is suitable for offline evaluation but is not proof of actual LCI integration.

Example batch.json:
```json
{
  "schema":"msdb.shadow-batch@1",
  "activationHash":"REPLACE_WITH_ACTUAL_ACTIVATION_HASH",
  "timeoutMs":5000,
  "totalTimeoutMs":60000,
  "cases":[
    {"id":"add-1","selection":"builtin:math.add@1","args":[2,3],"baseline":5},
    {"id":"not-1","selection":"builtin:logic.not@1","args":[true],"baseline":false},
    {"id":"graph-1","selection":"graph:graph.early_not@1","args":[true],"baseline":[false]}
  ]
}
```
```sh
node research/micro-skill-db/msdb-shadow.mjs --compare ./msdb-eval batch.json shadow-report.json
```
Exit 0 means every case matched the independent deterministic oracle and supplied baseline. Exit 2 means review required (a mismatch, blocked route or exhausted budget); exit 1 means invalid input or activation/setup error. Output is immutable by filename (exclusive creation); preserve reports and use a new filename for another batch. The report binds activation and index hashes, route content identities, plan hashes, independent expected values, baseline, actual results, elapsed time and status.

## Pilot limits and operating rules
Allowed: typed built-in add, subtract, negate, multiply, greater-or-equal, AND and NOT; seeded NOT program and graph. Integer input magnitude <=100; Boolean inputs strict. Graph result is a one-element array; other outputs are scalar. Up to 32 cases, 1 MiB input/output JSON, per-child 100–10000 ms timeout (default 5000), cooperative batch budget 100–120000 ms (default 60000). Parent activation validation, live inspection and process termination/cleanup are not subject to a hard wall-time guarantee. Child launched without shell, with bounded output, through pinned EA1 launcher. No new arbitrary code or experimental routes. Local user account and checkout must be trusted. This is not a security sandbox or authenticated network protocol.

Operator shortlist: (1) verify EA1/EA2 native acceptance, (2) provision fresh user-owned evaluation workspace, (3) run the offline examples, (4) submit deterministic results from an existing LCI route, (5) review mismatch and timing reports before expanding scope. Never replace the primary route based only on shadow performance. No live LCI installation, automatic promotion, credential connection or production service change is included.

## Acceptance
Fixture: 11 assertions covering matched and incorrect baseline results, incorrect MSDB results, content identity drift, invalid activation, allowlist, input bounds, duplicate IDs and budget exhaustion. Native test: five independent child executions, four correct baselines and one deliberately wrong baseline; all five MSDB results must match the independent oracle. Five native assertions include retained report readback. CI separately packages source, EA1 smoke evidence, EA2 shadow evidence and SHA-256 manifest on each platform. The negative control is intentional; the selftest passes only if detected.
