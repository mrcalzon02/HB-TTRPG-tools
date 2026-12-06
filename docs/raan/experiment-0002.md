# RAAN-0002 — Reverse traversal, cross-matching and internal refeed

Date: 2026-12-06 (Alaska). Owner hypothesis: cross-matching, internal connections and self-refeed/node feedback may make reverse traversal one of RAAN's principal strengths. Research status: executed synthetic experiment, not a semantic inference validation.

## Architecture extension

Forward inference follows typed outgoing edges or applies learned relation operators. Reverse inference retrieves the admissible predecessor set from typed incoming edges, or proposes predecessors using a learned inverse/approximate inverse. Similarity is symmetric but relations often are not; inverse relation identifiers and direction must be explicit. A relation may be many-to-one, one-to-many, noninvertible, or unknown. Never assert a unique inverse solely from a cosine or from an output.

Cross-match independently supplied constraints by intersecting or ranking predecessor sets. Preserve provenance, contradiction, alternative hypotheses and missing evidence. A candidate can be fed forward through the same operators and checked against the original observation; optionally compare its forward/backward tangent residuals and nested anchor profiles. Candidate refeed is a consistency check, not an independent observation or permission to increment confidence recursively. Cycles require visited state, bounded iterations/beam size, convergence or stagnation criteria, and a reject/abstain state. Bidirectional search can meet in the middle when both endpoints are known; reverse explanation starts with an observed outcome and may not know its origin.

Potential bounded loop: observe → propose predecessors → branch cross-match → forward replay → compare observation residual → retain/reject/re-rank → stop or refine. Consider shared narrow operators, compact typed reverse adjacency indexes or on-demand scans, sparse activation, and separate evidence from learned state. Backward and forward replay here reuse identical weights; distinct learned backward operators, contextual gates, tangent and nested-cosine features remain future ablations.

## Experiment A: reuse RAAN-0001 trained weights

No retraining. Reconstruct the 5×5 torus (25 four-dimensional concept coordinates) and shared MLPs with 56, 108, and 212 parameters from the committed parent JSON. Four typed relations are east/west/north/south with supplied opposite mapping. 256 new deterministic probes (seed 813771), length 16, tested at depths 1,2,4,8,16. Given only endpoint and ordered relation sequence, reverse the order and apply opposite operators to estimate the origin. The true origin is used only for evaluation. Compare free-running reverse, snap-to-known-vector after every reverse hop, nearest top-4 candidates followed by forward replay, and exhaustive replay of all 25 candidates. Forward replay ranks squared endpoint residual; a separate cycle score adds 0.25 times squared backward-vector distance. That coefficient is exploratory and not optimized. Top-k metrics include the cost of additional codebook information. Each bounded query needs (1+k)*depth operator calls, excluding ranking, vector scans and index overhead; the harness caches all 25 replay candidates for comparative evaluation.

| Hidden width | Hops | Forward | Reverse | Reverse snap | Top-4 recall | Top-4 replay | Top-4 cycle score | Full replay |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 | 1 | 51.56% | 56.64% | 56.64% | 88.67% | 61.72% | 63.67% | 61.33% |
| 4 | 2 | 12.89% | 9.77% | 31.64% | 41.02% | 21.48% | 23.44% | 15.63% |
| 4 | 4 | 3.13% | 3.91% | 17.58% | 17.58% | 4.30% | 3.91% | 5.86% |
| 4 | 8 | 3.13% | 2.73% | 7.42% | 17.97% | 5.08% | 4.30% | 3.91% |
| 4 | 16 | 4.30% | 2.73% | 5.47% | 17.19% | 6.25% | 3.13% | 4.30% |
| 8 | 1 | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% |
| 8 | 2 | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% |
| 8 | 4 | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% |
| 8 | 8 | 98.05% | 97.27% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% |
| 8 | 16 | 78.91% | 78.91% | 100.00% | 99.22% | 94.14% | 96.88% | 91.02% |
| 16 | 1 | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% |
| 16 | 2 | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% |
| 16 | 4 | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% |
| 16 | 8 | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% |
| 16 | 16 | 100.00% | 99.61% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% |

The exact graph inverse control achieves 100% for these bijective transitions. All individual relations were available during parent training, including opposite relations; this evaluates new composed paths, not recovery of unknown relationships. Endpoint consistency can still rank a wrong origin above the true one. Preserve declines as well as improvements; the full replay cost can be larger than direct inverse lookup. An actual reverse index is a strong baseline, not a capability that needs neural imitation.

## Experiment B: ambiguous predecessor set and cross-match

A synthetic relation `produces(signal)` returns A, B and C. A separate observation `has(blue)` reduces candidates to A/B. `connected_to(north)` leaves A alone. A contradictory observation `has(red)` produces the empty set (abstain). Repeating the initial observation does not add new evidence or change the set. No unique inverse is assumed. These are hand-authored edges, not learned knowledge.

## Experiment C: structural search asymmetry

Complete directed 4-ary tree, depth 6, 5461 nodes; target is the last leaf in forward BFS order. Forward BFS from root visits 5461 nodes, reverse BFS from the known leaf visits 7 using incoming single-parent links. This is a deliberately favorable reverse case, not a general speedup or runtime measurement. A multi-parent graph or broad reverse fan-in can change the result; count reverse-index storage.

## Reproduction and boundaries

Run `node scripts/raan/experiment-0002.mjs > raan-0002-rerun.json` from the repository root. The same experiment function was executed in the available JavaScript tool runtime; Node execution on owner hardware is not yet verified. [Full numeric data](experiment-0002-results.json). All seven checks passed: exact inverse all probes; network shapes; ambiguity intersection; contradiction rejection; duplicate evidence invariance; shortlist recall bound; tree search counts. No new trainable parameters introduced, but reverse proposals and candidate checks incur compute/codebook costs. The experiment does not validate semantic understanding, inverse discovery, confidence calibration or hardware limits.

Next: held-out typed edges and non-bijective learned transitions; partial/missing observations; multiple independent evidence sources; bidirectional graph search vs forward/reverse-only search on matched graphs; train independent forward/inverse heads and evaluate cycle-consistency without leakage; inject nested angular profiles and tangential differences into candidate rankers; compare matched resource budgets and calibrated abstention.
