# N07e — algebraic pole directional descriptors and certified bounds

Base 58da2b38096cf6c18f95d637222b00577bd3a598. Fixed center/scale, rational cubic source; no physical interaction inferred.

## A52 — exact algebraic directional representation

N07b gives a rational point or an open rational interval containing exactly one real root alpha of the common polynomial g, with multiplicity m. For x(q)=sum_j b_j q^j relative to center, physical duration T, the leading Taylor coefficient at the pole is L_i=F_i(alpha), F_i(q)=sum_{j>=m} binomial(j,m) b_ij q^(j-m)/T^m. Center subtraction affects only constant coefficient, irrelevant for m>=1. This defines an exact algebraic vector by g, isolating interval and rational coefficient polynomials, not a numerical approximation or minimal-polynomial field representation. At a rational exact root, evaluate at a singleton interval. For a single root, common multiplicity implies at least one nonzero component of L. No claim that all components are nonzero.

## A53 — certified directional enclosure

Evaluate each F_i over the CLOSED hull of the certified root interval using exact interval Horner arithmetic, with interval addition and min/max of four endpoint products. By induction each bound encloses F_i(alpha). Square each component interval using zero as lower bound if it spans zero, then sum to bound |L|². A strictly positive/negative component certifies nonzero vector, with zero-based witness index. A component enclosure equal to [0,0] certifies zero; an interval spanning zero otherwise does not determine sign. Broad intervals can fail to certify even when L is mathematically nonzero: explicit enclosure-needs-refinement. Closed hull may overestimate because endpoint and dependency correlations are not exploited. A nonzero witness is sufficient, not necessary at current precision. Refining the isolating interval converges for continuous polynomial components; bounded depth can still be insufficient. Exact-vector status only when every component is a singleton and nonzero witness available, including algebraic roots with constant leading polynomials.

## A54 — radial/compact bounds and caller status

Source radial representatives before and after are (-1)^m L and L; inverse representatives negate those. At endpoints omit unavailable side. Compact leading coefficient (-2L/a,0). These are oriented NONUNIT vectors or enclosures of them, not velocity headings or angles. Preserve N07b event records and provenance. Clusters retain counts but no per-root vector; residence has no finite events. Direction status separate from root isolation status. API inspect(input,duration,depth=24) accepts N07b shape, dimensions 1–32, depth 1–64. Immutable evidence, no float arithmetic, guessed vectors, canonical compact phase-space, or normalized direction/angular bound claims. Root selection exact, no general algebraic field simplification or algebraic comparison beyond certified intervals. Stable API unchanged.

## Verification
1602 exact in-session assertions, 126 seeded fixtures (0x514e3765), known rational roots with mixed multiplicity and durations, exact N07 comparisons, component/norm containment, side policy, irrational analytic squared bracket, coarse/fine refinement, cluster and residence controls. Counts {"valid algebraic diagnostics":126,"event count":126,"multiplicity preserved":126,"symbolic leading polynomial":126,"leading bounds contain known root value":126,"norm bound contains exact norm":126,"nonzero certified":126,"signs certified":126,"compact coefficient bounds":126,"before side policy":126,"after side policy":126,"inverse side sign":126,"exact N07 cross-check":81,"irrational symbolic descriptor":1,"irrational directional bound certified by squares":1,"coarse enclosure not overclaimed":1,"refinement certifies signs":1,"cluster no direction":1,"residence no invented ray":1,"pole free no events":1,"invalid duration rejected":1,"exact rational vector":1}. Existing runner extended; independent hosted result pending. No empirical validation. Next N07f compact canonical phase space, N08 joint uncertainty, S04/E08 open.


### N07e independent verification receipt

[Run 48427722919](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48427722919), job 148745734098, commit 2f35454457a28ccf9410aef502b485fe5f971b0a: success. Node v22.23.5, 131608 assertions across 25 suites, 18836 ms summed subprocess elapsed, 124512 KiB maximum individual RSS. N07e 1602 assertions, 370 ms, 69832 KiB. No controlled performance comparison or physical validation.
