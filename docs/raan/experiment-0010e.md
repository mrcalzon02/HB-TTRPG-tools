# RAAN-0010E — Tiny-network evolutionary architecture selection

Date: 2026-12-07 Alaska. Owner-directed extension after 0010A. Parent report ef49ba09df29b92d790fbeb46680b05f24481e65. [Prespecified protocol](experiment-0010e-protocol.md), commit dca25622a50cdebad746ee84b1af1a9e705a8007. Research only; no production changes.

## Implementation

A constrained genome encodes eight hidden nodes with flat8, serial4+4 or serial6+2 connectivity; raw/cross-coordinate products; additive/multiplicative relation gate; tanh/cosine first and second activations; optional first-stage readout skip; unit/adaptive detached gain; all-group/top-four group gradient updates. Canonical flat genomes ignore second activation and skip. 288 valid genotypes. Parameter ceiling160, actual maximum140. Every fit trains weights from scratch with full-batch Adam .015. Separate per-parameter age for routed updates, output biases always updated. Gain energy .9/.1, every10 steps RMS normalized/clamped .6–1.5 and smoothed .8/.2; gains frozen for evaluation. Cosine layers are ordinary cos activations, not the previous fixed-anchor metric. No unrestricted generated code, structural deletion or inherited trained weights.

Population six (four specified initial controls plus two random genomes); same initial six for genetic/random. Two elites retained, four children per generation, four generations. Tournament size two, uniform crossover, independent mutation probability .22 per gene, canonical duplicate rejection and bounded random fallback (none required). Random search draws uniform unused canonical genotypes. Both methods 22 candidate evaluations per fixture including shared six, 140 steps each, same data and architecture initialization RNG seed; different topology changes weight assignment. No claim of equal arithmetic or parameter-update budget. Fitness is validation MSE + .15*(1-one-hop accuracy) + .10*(1-snapped path4 accuracy) + .0002*stored weights, minimize. Validation paths stay within non-test entities. Best fitness then parameter count then genome key for ties. Search does not evaluate test edges.

Four graph families: local shifts, single cross-coordinate shears, composed two-axis shears, random permutation negative control. 6×6 known coordinate codebook, four relations, 22 train-eligible/7 validation/7 test entities; training edges only between train entities; validation edges incident to validation but no test endpoint; test edges incident to test. 24 validation paths and 48 test paths; first edge held out, later edges may have appeared in training. Three discovery seeds per family, separate fresh graph seed paired to each discovery seed. Confirmation independently initializes and trains each genetic/random winner plus fixed dense8, product8 and cross8 for 300 steps; no re-selection or transferred weights. This tests architecture transfer to fresh graph instances, not zero-shot reasoning. No test-based optimization.

## Fresh confirmation

Three paired seeds, mean over seed rates, not pooled paths. Path4/8 snap each hop; direct8 continuous until end. Parameter updates count all updated stored values, not arithmetic/FLOPs. 

| Family | Method | Mean weights | One-hop MSE | One-hop accuracy | Snap4 | Snap8 | Direct8 | Mean param updates |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| local | genetic | 118.7 | 0.011472 | 98.72% | 97.22% | 93.75% | 74.31% | 35600 |
| local | random | 108.0 | 0.003116 | 100.00% | 100.00% | 100.00% | 96.53% | 32400 |
| local | dense8 | 108.0 | 0.107582 | 73.72% | 50.69% | 42.36% | 25.69% | 32400 |
| local | product8 | 108.0 | 0.003176 | 100.00% | 100.00% | 100.00% | 96.53% | 32400 |
| local | cross8 | 140.0 | 0.543853 | 22.83% | 9.03% | 4.17% | 4.17% | 42000 |
| shear | genetic | 129.3 | 0.255928 | 57.56% | 41.67% | 36.11% | 8.33% | 33600 |
| shear | random | 112.0 | 0.586669 | 9.24% | 3.47% | 3.47% | 2.78% | 28439 |
| shear | dense8 | 108.0 | 0.487586 | 15.14% | 4.86% | 3.47% | 1.39% | 32400 |
| shear | product8 | 108.0 | 0.604065 | 5.28% | 4.86% | 4.86% | 2.08% | 32400 |
| shear | cross8 | 140.0 | 0.482126 | 19.07% | 5.56% | 4.17% | 4.17% | 42000 |
| composed | genetic | 97.3 | 0.884680 | 3.85% | 4.17% | 1.39% | 2.78% | 25148 |
| composed | random | 102.7 | 0.815577 | 3.80% | 2.78% | 2.78% | 0.69% | 21388 |
| composed | dense8 | 108.0 | 0.854663 | 3.85% | 3.47% | 4.17% | 2.08% | 32400 |
| composed | product8 | 108.0 | 1.164199 | 1.96% | 3.47% | 3.47% | 3.47% | 32400 |
| composed | cross8 | 140.0 | 0.926113 | 8.32% | 3.47% | 2.08% | 0.69% | 42000 |
| random | genetic | 86.7 | 0.917939 | 2.64% | 2.78% | 2.78% | 1.39% | 18408 |
| random | random | 88.0 | 0.847113 | 0.65% | 1.39% | 3.47% | 2.78% | 13903 |
| random | dense8 | 108.0 | 1.107335 | 1.96% | 3.47% | 1.39% | 1.39% | 32400 |
| random | product8 | 108.0 | 1.373577 | 2.62% | 2.78% | 0.69% | 2.78% | 32400 |
| random | cross8 | 140.0 | 1.210648 | 2.60% | 0.69% | 3.47% | 2.08% | 42000 |

Shear genetic winner mean MSE .255928 vs random .586669 (56.38% reduction, 3/3 wins). Snap8 36.11% vs 3.47%, +32.64pp, 2/3 wins; direct8 only 8.33%, so discretization still matters. Two of three genetic shear winners independently select flat tanh with cross features and multiplicative relation gate (140 weights); the remaining selected flat cosine/adaptive gain/top4 routing fails on fresh shear. Earlier 0009A relation-specific bilinear ridge was far stronger on single shears; not included as equal-budget competitor here because this pilot tests a constrained neural genome family, not best overall solver. Do not claim new overall benchmark record.

Local random selection and fixed raw multiplicative product8 reach 100% snapped path8; genetic 93.75%, despite slightly better discovery fitness on average. One genetic local winner adds cross features and gain, hurting transfer. Fixed simple task architecture remains useful. Composed shears remain poorly solved by all controls (snap8 <=4.17%, uniform unrestricted guess 1/36 illustrative); random permutations similarly unresolved. The genome family cannot recover arbitrary unobserved information. Low validation MSE alone is not evidence of reasoning or reliable transfer. No adaptive gain/routing or nested cosine preference inferred from this small search; selected genomes are hypotheses.

## Lineages and convergence

Genome key order: shape (0 flat,1 4+4,2 6+2), cross, product, first cos, second cos, first readout skip, adaptive gain, top4 routing. Each subsequent digit boolean. All lineage, mutation attempts for accepted offspring, elite IDs, shared candidates and metrics archived.

| Family | Discovery → fresh seed | GA genome | Random genome | GA validation fitness | Random fitness | GA fresh snap8 | Random fresh snap8 |
|---|---|---|---|---:|---:|---:|---:|
| local | 3109 → 4103 | 01100010 | 00100000 | 0.034092 | 0.035853 | 81.25% | 100.00% |
| local | 3251 → 4253 | 00100000 | 00100010 | 0.049155 | 0.049011 | 100.00% | 100.00% |
| local | 3391 → 4391 | 00100010 | 00100000 | 0.036109 | 0.039766 | 100.00% | 100.00% |
| shear | 3109 → 4103 | 00010011 | 11101000 | 0.779061 | 0.721152 | 0.00% | 4.17% |
| shear | 3251 → 4253 | 01100000 | 20101111 | 0.547537 | 0.664053 | 83.33% | 2.08% |
| shear | 3391 → 4391 | 01100000 | 01000000 | 0.132260 | 0.452945 | 25.00% | 4.17% |
| composed | 3109 → 4103 | 10010101 | 10010101 | 0.808851 | 0.808851 | 2.08% | 2.08% |
| composed | 3251 → 4253 | 10101100 | 11100100 | 0.677380 | 0.625412 | 0.00% | 0.00% |
| composed | 3391 → 4391 | 00000000 | 11101101 | 0.788273 | 0.759151 | 2.08% | 6.25% |
| random | 3109 → 4103 | 10000100 | 00110001 | 0.859522 | 0.884196 | 4.17% | 2.08% |
| random | 3251 → 4253 | 10010111 | 20000011 | 0.917055 | 0.896589 | 2.08% | 4.17% |
| random | 3391 → 4391 | 10110011 | 10111001 | 0.834076 | 0.858790 | 2.08% | 4.17% |

| Family | Generation | GA best mean fitness | Random best mean fitness |
|---|---:|---:|---:|
| local | 0 | 0.041591 | 0.041591 |
| local | 1 | 0.041591 | 0.041543 |
| local | 2 | 0.041591 | 0.041543 |
| local | 3 | 0.041591 | 0.041543 |
| local | 4 | 0.039785 | 0.041543 |
| shear | 0 | 0.664737 | 0.664737 |
| shear | 1 | 0.664737 | 0.619775 |
| shear | 2 | 0.489167 | 0.617343 |
| shear | 3 | 0.489167 | 0.612717 |
| shear | 4 | 0.486286 | 0.612717 |
| composed | 0 | 0.785793 | 0.785793 |
| composed | 1 | 0.785793 | 0.776085 |
| composed | 2 | 0.775168 | 0.731138 |
| composed | 3 | 0.758168 | 0.731138 |
| composed | 4 | 0.758168 | 0.731138 |
| random | 0 | 0.911208 | 0.911208 |
| random | 1 | 0.898930 | 0.907429 |
| random | 2 | 0.873258 | 0.907429 |
| random | 3 | 0.873258 | 0.898959 |
| random | 4 | 0.870218 | 0.879858 |

Genetic search improves mean discovery fitness faster on shear (initial .664737 to .486286 vs random .612717), but not composed. Local .041591→.039785 vs random .041543; fresh results reverse this ordering. Random family fitness improves without meaningful transfer. Elitism ensures monotonic best-so-far fitness, not generalization.

| Family | Control | GA MSE minus control | Lower MSE wins | Snap8 difference | Wins | Ties |
|---|---|---:|---:|---:|---:|---:|
| local | random | 0.008356 | 1/3 | -6.25 pp | 0/3 | 2/3 |
| local | dense8 | -0.096110 | 3/3 | 51.39 pp | 3/3 | 0/3 |
| local | product8 | 0.008296 | 1/3 | -6.25 pp | 0/3 | 2/3 |
| local | cross8 | -0.532381 | 3/3 | 89.58 pp | 3/3 | 0/3 |
| shear | random | -0.330741 | 3/3 | 32.64 pp | 2/3 | 0/3 |
| shear | dense8 | -0.231658 | 2/3 | 32.64 pp | 2/3 | 0/3 |
| shear | product8 | -0.348137 | 3/3 | 31.25 pp | 2/3 | 0/3 |
| shear | cross8 | -0.226198 | 2/3 | 31.94 pp | 2/3 | 0/3 |
| composed | random | 0.069103 | 1/3 | -1.39 pp | 0/3 | 2/3 |
| composed | dense8 | 0.030017 | 1/3 | -2.78 pp | 0/3 | 1/3 |
| composed | product8 | -0.279520 | 3/3 | -2.08 pp | 0/3 | 2/3 |
| composed | cross8 | -0.041433 | 2/3 | -0.69 pp | 0/3 | 2/3 |
| random | random | 0.070826 | 1/3 | -0.69 pp | 1/3 | 0/3 |
| random | dense8 | -0.189396 | 2/3 | 1.39 pp | 2/3 | 1/3 |
| random | product8 | -0.455638 | 3/3 | 2.08 pp | 2/3 | 1/3 |
| random | cross8 | -0.292709 | 2/3 | -0.69 pp | 1/3 | 1/3 |

## Executed checks and resource accounting

12 discovery fixtures, 12 fresh confirmation fixtures. 264 architecture evaluations per search method including 72 physically shared initial fits. 456 actual search fits and 60 independent confirmation fits, 516 total. 81,840 optimizer steps; 6,952,680 parameter updates. No duplicate genome within each search, no fallback, all split/finite/budget/coverage assertions pass. Maximum finite-difference gradient discrepancy 1.020868e-10. Search weights stored for winners, all confirmation weights and gains stored, all trial genotypes/fitness/lineage/updates archived. Raw source executed in available JS tool; standalone Node and physical runner not verified. No per-step optimizer checkpoint, measured wall time or RSS. Different architectures and routing differ in arithmetic and update counts; all gradients still computed. Eight hidden nodes are a controlled small-unit budget, not identical total compute. Three seeds per family descriptive only. Training budget, fitness coefficients and gene choices were selected before execution by assistant under owner-directed evolutionary task. 

## Continuation

Retain genetic and random controls, fixed heuristics and exact small algebraic solvers. Next evolutionary tranche should increase discovery/confirmation seeds and perform cross-graph fitness, use Pareto rank for accuracy/rare recall/bytes/updates rather than single aggregate masking failures, add uncertainty-sensitive acceptance and independently test method interactions. Extend genotype library only with implemented, typed, compatible operators: symbolic/existence and proposal verification from 0010A; context filters from 0009C; candidate replay, reversible and structural mechanisms with proper resource accounting. Compare conditional rather than universal stacks. Explicit rare-positive evidence constraints and common-mode context reliability remain open (010B). No automatic production promotion or weight inheritance without separate evaluation. 

[Source](../../scripts/raan/experiment-0010e.mjs) · [Summary and paired results](experiment-0010e-results.json)
- [experiment-0010e-runs-local.json](experiment-0010e-runs-local.json)
- [experiment-0010e-runs-shear.json](experiment-0010e-runs-shear.json)
- [experiment-0010e-runs-composed.json](experiment-0010e-runs-composed.json)
- [experiment-0010e-runs-random.json](experiment-0010e-runs-random.json)
Run: `node scripts/raan/experiment-0010e.mjs > raan-0010e-replay.json`.
