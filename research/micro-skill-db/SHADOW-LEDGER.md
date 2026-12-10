# Ars Minima 0.57-EA3 — persistent shadow evidence

EA2 remains frozen at 00eb1f6f83ab6246b9c59c12a3e8b8a7e7610146. EA3 adds an immutable local ledger and diagnostic aggregation. Follow SHADOW-EVALUATION.md to initialize a fresh workspace, prepare the activation-pinned batch, and supply independent baseline values. Node.js 22; user-owned directories with hard-link support. No production changes.

## Operator commands
```sh
node research/micro-skill-db/msdb-shadow-ledger.mjs --selftest
node research/micro-skill-db/msdb-shadow-ledger.mjs --run ./shadow-ledger ./msdb-eval batch.json
node research/micro-skill-db/msdb-shadow-ledger.mjs --import ./shadow-ledger shadow-report.json
node research/micro-skill-db/msdb-shadow-ledger.mjs --audit ./shadow-ledger
node research/micro-skill-db/msdb-shadow-ledger.mjs --summary ./shadow-ledger
node research/micro-skill-db/msdb-shadow-ledger.mjs --inspect ./shadow-ledger REPORT_HASH
```

Run and import persist review-required reports as well as passing reports. Exit 2 indicates a retained individual report needs review; exit 1 indicates input/storage/setup failure. Summary and audit return data, not a promotion decision. Store the ledger outside source and capability directories. Repeated imports of identical reports are idempotent; distinct timing observations may produce distinct hashes. A local content hash detects accidental modification, not malicious fabrication or authentic LCI execution.

The ledger recomputes the arithmetic/logic oracle, validates comparison flags, case identities, shapes, receipt hashes, statuses, attempt counts and summaries. Aggregation retains failed cases, blocked routes and budget exhaustion; groups by activation/index hashes and exact timeout configuration; routes are distinguished by backend and content hash (unknown when blocked). Reports include distinct route/input combinations and elapsed-time summaries for successful receipts, even when results mismatch. Elapsed time includes subprocess startup and qualification; no hardware normalization is attempted. Separate independent benchmark records are needed for performance comparisons. No statistical independence or deployment safety is inferred from repeated cases. 

Limits: 256 directory entries, 1 MiB per report, 32 cases per batch, 128 included reports per aggregation (64 default), pagination and optional activationHash/indexHash filters. Audit scans all entries; capacity check is not a concurrent admission lock. Use a single operator writer and preserve the ledger if any validation or write fails. Pending and invalid entries remain visible; no automatic cleanup or promotion. 

## Acceptance criteria
The 15-assertion fixture uses actual shadow comparison logic with injected execution/timing and storage. It covers duplicate import, mismatch and blocked retention, grouping, coverage, pagination and rehashed inconsistent evidence. Native acceptance creates an isolated workspace, runs two real subprocess comparisons (one intentionally wrong baseline), stores and reopens evidence, and checks the review gate (four native assertions). EA3 packaging also requires the unchanged EA1 and EA2 acceptance tests. 
