# N07b — automatic pole-event isolation

Base 8a9572c96a868a10033532bce14f1fe3226df2c2. Fixed center/scale, rational cubic source, exact arithmetic. No physical interaction inferred.

## A43 — root discovery and multiplicity

N03 gives monic gcd g of all center-relative coordinate polynomials. Its roots in [0,1] are precisely simultaneous zeros; the identically zero case is an interval of poles rather than a finite event list. Squarefree s=g/gcd(g,g') supplies a Sturm chain. For open interval (l,h), use variation at l+ minus variation at h−; signs at endpoint zeros are determined by the first nonzero derivative and side parity. This avoids double-counting midpoint and endpoint roots. For a single isolated root, multiplicity equals the number of repeated gcd ladder polynomials containing it: g, gcd(g,g'), etc. Each reduces multiplicity by one. N07 parity applies; exact point diagnostics use N07 inspect.

## A44 — bounded isolation and honest event classification

Depth in [1,64], default 24. Dyadic bisection of [0,1] uses exact open-interval Sturm counts. A midpoint root becomes an exact event; endpoints checked separately. A linear squarefree polynomial is solved exactly, including non-dyadic rational roots. At depth limit return an open rational interval with certified distinct-root count: one yields isolated with exact multiplicity and radial parity; multiple yield unresolved-cluster with null multiplicity. Isolated does NOT mean irrational: rational roots may not be hit by dyadic subdivision. Intervals have width ≤2^-depth, do not promise a minimum gap between close roots. Exact root detection may be incomplete even for rational roots. No floating approximation or fabricated direction. Exact diagnostics may exceed N07 adapter input size, reported separately. Report completeness of isolation, not exact symbolic evaluation of all roots. All counts reconciled with N03 classification. Work bounded by depth and degree, rational bit complexity still input dependent.

## A45 — interface and diagnostics

Experimental tools/q-plane/inverse-pole-events.mjs locate(input,duration,depth=24). Input N03 record and physical duration positive rational ≤96 chars; dimensions 1–32. Results immutable, ordered events, elapsed time points/open brackets, counts, parity, exact N07 jets when available. At endpoints parity is algebraic contact parity, only N07 diagnostic reports available domain sides. Identically-pole reports null finite counts. No automatic uncertainty inference, dynamic centers/scales, algebraic field evaluation of directional vectors, or cross-segment event deduplication. Stable index unchanged.

## Validation

1287 exact in-session assertions across 126 seeded planted-root fixtures (0x514e3762), dimensions 1–32, known rational multiplicities, irrational sign bracket, close-root cluster and refinement, dyadic/endpoints, degenerate inputs. Counts {"valid discovery":126,"distinct count":126,"ordered root enclosure":193,"multiplicity":193,"parity":193,"exact diagnostic":135,"exact event time":135,"interval time bounds":58,"interval resolution":58,"no invented direction":58,"irrational isolated":1,"irrational bracket signs":1,"close roots unresolved honestly":1,"refinement separates cluster":1,"non-dyadic repeated root":1,"dyadic split exact":1,"linear squarefree rational exact":1,"endpoints and midpoint exact without double count":1,"identically pole":1,"no pole":1,"invalid depth":1,"invalid duration":1}. Independent hosted run pending; recurring runner extended. Next N07c dynamic compact jets, N07d chain event orchestration, N08 joint uncertainty and S04/E08 open. No physical validation.


### N07b independent verification receipt

[Run 48401231254](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48401231254), job 148651194438, commit 1efb801e8f169a2ccf8f5a5ca2f077bd53f98fd1: success. Node v22.23.5, 127436 assertions across 22 suites, 11919 ms summed subprocess elapsed, 116744 KiB maximum individual RSS. N07b 1287 assertions, 149 ms, 65984 KiB. No controlled performance comparison or physical validation.
