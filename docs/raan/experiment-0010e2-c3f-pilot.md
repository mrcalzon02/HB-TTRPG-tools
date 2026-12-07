# RAAN-0010E2-C3f — Additive, subtractive and direct relational editing

Date: 2026-12-07 Alaska. Parent C3 pilot f98a34d3bf767b2f0addc7d09e53b1ab5dd49b12. Research only. Owner-directed addition to the C3 sequence; does not replace C3a–e or E2-A/B prerequisites.

## Executed pilot
Four inputs, four tanh nodes, 16 potential directed input-to-hidden connections, eight initially nonzero. Fixed readouts: target output h0-.7h1+.6h2+.3h3; protected old output h2-.8h3. Three target families created by two additions, two deletions, or one addition, one deletion and one reweight, confined to first two nodes. Candidate edits can affect all 16 connections; teacher weights are not supplied to search. Discrete alphabet [-1,-.5,0,.5,1]. Five seeds, 64 discovery inputs and 256 fresh confirmation inputs per seed/family. All modes start from identical base per seed/family and get 64 unique-within-run proposals. Single-edge mutations with top-eight discovery-error archive parent pool (uniform parent then uniform available mutation); random control draws uniformly among all eligible archive parents. If elite neighborhood exhausted, fall back to archive. Final winner selected by discovery target MSE only; old task measured but not selected. No gradient training or crossover. This is mutation-only evolutionary selection, not full genetic algorithm. Random archive search is not uniform global genotype sampling.

| Target | Base RMSE | Add only | Subtract only | Reweight only | Mixed evolution | Mixed random |
|---|---:|---:|---:|---:|---:|---:|
| Add | .5937 | .2502 | .5115 | .4946 | .3621 | .4867 |
| Subtract | .6432 | .4312 | .1404 | .2378 | .3252 | .4341 |
| Mixed | .9931 | .6781 | .5059 | .4185 | .5743 | .4626 |

RMSE is square root of mean seed MSE on fresh inputs. Add-only recovered exact target function in 1/5 additive seeds; subtract-only in 2/5 subtractive seeds. Mixed mutation selection outperformed mixed random on add/subtract target RMSE but lost on mixed target. Protected old output was exact in base and target teacher; all strategy/family aggregate old RMSEs nonzero (range .2551–.9171). Thus even when a noninterfering solution exists, target-only selection can alter unrelated circuits. Results do not establish superiority of one general method. No significance test; small descriptive experiment. 75 runs, 4,800 proposals unique per run (not globally), 19,200 winner-input confirmation evaluations, excluding repeated base evaluations. Source executed in JS environment; standalone Node and target hardware unverified. Zero weights simulate absent edges; no measured sparse storage/runtime gain, no node creation/deletion, no hidden-to-hidden graph edits, no learned donor or actual modality.

## Progression
1. C3f2: matched-budget replication with retention as hard constraint or Pareto objective; add directed regional masks and unrestricted controls, track edit distance, held-out target error, old-task error and structural cost. Use independent seeds, log fallback and assess paired uncertainty.
2. C3f3: implement true sparse typed graph with explicit directed internal hidden-to-hidden edges; separate connection birth/death, sign/magnitude edits, node insertion/deletion, edge bypass, split/merge and restoration. Check topology, dimensions, bounded recurrence, numerical equivalence of bypass where applicable and exact rollback.
3. C3f4: genetic crossover with homologous region alignment, typed mutation operators, additive/subtractive population islands and paired random controls. Test matched edit budgets, search costs, regional interference and fresh tasks.
4. C3f5: integrate C3a–e learned circuit discovery, transplantation and versioned LCI editor receipts, including causal ablations and multi-task regression. No direct live model mutation; immutable parent and candidate artifacts, independent qualification and rollback.

[Executable](../../scripts/raan/experiment-0010e2-c3f-pilot.mjs) · [Raw results and lineage](experiment-0010e2-c3f-pilot-results.json)
