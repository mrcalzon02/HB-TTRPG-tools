# Splined Q n-dimensional research — S01–S08 and gravitational investigation G01–G06

Base 5e22928825019e894ef714ed94f72c6709f4effe. December 8, 2026. Proposed extension of the existing Q mathematics, not a replacement for original branch/attachment rules. No new physical laws, particle species, extra spatial dimensions or empirical validation established.

## S01: multidimensional normal deviation

In a Euclidean ambient R^n, retain an inherited affine plane S+span(e1,e2) with orthonormal basis. P=e1 e1^T+e2 e2^T. Normal displacement Delta=(I-P)(r-S); choose an oriented normal basis to express n-2 components. Norm D=||Delta|| is invariant under orthonormal normal-basis changes; components and their signs are basis dependent. n=3 retains the original signed scalar separately. For mixed units (position, momentum, time, abstract features), declare a metric or nondimensionalization before computing norms; no invariant Euclidean norm is implied by a six-dimensional phase-space representation. Distinct physical, state-space and latent dimensions must remain typed.

## S02: splined relationships

On a partition q_0<...<q_m, choose piecewise polynomial vector Delta. A cubic Bezier segment has controls P0..P3 with basis ((1-t)^3,3t(1-t)^2,3t²(1-t),t³), t=(q-q_i)/h_i. Join adjacent regions C0 by sharing endpoints; C1 by equality of 3(P3-P2)/h_i and 3(Q1-Q0)/h_(i+1). C2 would additionally match second derivatives 6(P3-2P2+P1)/h_i² and 6(Q2-2Q1+Q0)/h_(i+1)². Knot is not automatically an original attachment; normal deviation need not vanish there. Preserve original inherited plane and branch metadata. Local polynomial control is conventional spline mathematics; no prime superiority claimed. Original eccentric half-wave can remain a separate baseline with spline residual. No automatic closure or physical dynamics.

## S03: maximum and angular structure

For smooth D>0 interior maximum, Delta dot Delta'=0, not necessarily Delta'=0. Example Delta(q)=4q(1-q)(1,2q-1), u=2q-1: D²=(1-u²)²(1+u²)=1-u²-u⁴+u⁶<=1 for |u|<=1. At q=.5 Delta=(1,0), Delta'=(0,2). Original B is heading of projected tangent in inherited plane, defined if projection nonzero; additional normal orientation and normal velocity are independent descriptors; no scalar B replacement. Strange Entry is full normalized tangent where nonzero. At ties retain all maximizing candidates. For zero D no distinguished nonzero peak. Norm stationary points are not sufficient to identify global maxima.

## S06 preview: exact outer bounds

Convexity gives max squared norm along a cubic <= max_j ||P_j||². Maximum over segment endpoints is an attained lower bound for the continuous global maximum squared. Exact de Casteljau subdivision tightens or retains bounds: child controls are convex combinations of parent controls; endpoint sample set grows. Preserve squared rational bounds without pretending the square root is rational. This is a bound for a *declared spline*, not an envelope of every possible spline from incomplete observations. No globally feasible unknown-control solver implemented.

Executed 200 seeded synthetic fixtures, 40 each for ambient n=3,4,6,12,32; two cubics on [0,2/7] and [2/7,1], zero outer normal endpoints, shared arbitrary rational junction and global derivative. All 4102 repeated exact checks passed. Dense points only a check; analytic convexity gives continuous bound. Mean absolute interval widths in squared normal units, not comparable across dimensions without scaling:
| n | initial | depth 1 | depth 2 | depth 3 | depth 4 |
|---|---:|---:|---:|---:|---:|
| 3 | 10.826583 | 1.478251 | 0.432075 | 0.119689 | 0.036077 |
| 4 | 22.447237 | 2.961618 | 1.070092 | 0.251399 | 0.081847 |
| 6 | 20.461996 | 2.955690 | 1.114356 | 0.361949 | 0.116616 |
| 12 | 29.469628 | 3.730031 | 1.636844 | 0.752539 | 0.260798 |
| 32 | 88.539997 | 6.405499 | 2.736595 | 1.255762 | 0.500832 |
Counts {"outer attachments return to plane":200,"C0 junction":200,"C1 in global progression":200,"local change preserves junction tangent":200,"orthogonal normal basis norm":200,"control hull bounds dense samples":1000,"lower attained at endpoints":1000,"subdivision monotone certificate":800,"interior vector maximum":101,"phase space crossing not full state collision":1,"symplectic rotation determinant":100,"preserved phase space separation":100}. In-session exact fetched shared kernel, not standalone Node verification. Random controls and partition provisional. No runtime/RAM comparison, no prime-knot or multivariate test yet.

## Gravitational research: separate physical hypotheses from representation

Semi-baryonic is a provisional label for a mixed baryonic/nonbaryonic system or uncertain baryonic contribution, not an established new particle category. Ordinary matter can be faint and stars can behave collisionlessly; collisionless does not mean nonbaryonic. Planck 2018 base Lambda-CDM parameters Omega_b h²=.0224, Omega_c h²=.120 give ratio ~5.36. Any baryons-only explanation must address independent baryon and cosmological constraints. Non-dark-matter inference interpreted as testing observed baryons plus alternative mass/dynamics explanations without presupposing dark matter. In Newtonian weak-field modeling, g_res=g_observed-g_baryonic is a residual, not a uniquely identified substance. For spherical circular orbits only, v_c²/r=GM(<r)/r²; mass inference depends on geometry and equilibrium assumptions. Changing mass and changing a force law can be observationally degenerate in a rotation curve alone. Fit against held-out kinematics, independent mass estimates, lensing, clusters and cosmological constraints; compare conventional splines, standard dark matter and explicit modified-gravity models, not arbitrary flexible residuals as evidence.

Segmented non-colliding gravitational implications: distinguish nonintersecting spatial trajectories from collisionless phase-space streams. Position crossings may occur with distinct velocities/momenta. Collisionless Boltzmann/Vlasov-Poisson evolution is established: partial_t f+v dot grad_x f-grad Phi dot grad_v f=0, Laplacian Phi=4 pi G rho, rho=sum species integral f_s dv. This is Newtonian nonexpanding approximation; expanding cosmological coordinates require appropriate equations, gas requires collisional/fluid models, lensing requires relativistic prediction. Local spline patches may approximate phase-space sheet maps, but must preserve connectivity, positive mass, continuity and conservation; Hamiltonian evolution preserves phase-space volume. Splines alone do not enforce symplecticity, solve gravity, or prevent spatial overlap. Compare existing phase-space element/tessellation methods. An exact dimensionless external harmonic flow rotation control in (x,p) maps initial (+1,0),(-1,0) to (0,-1),(0,+1) after quarter rotation; positions coincide while full states remain separate. Rational rotations tested for determinant 1 and conserved separation. This is a prescribed oscillator, not a self-gravitating simulation. No new gravity model or dark matter result.

References (public):
- Planck 2018 results VI, https://arxiv.org/abs/1807.06209
- Famaey & Durakovic, MOND review, https://arxiv.org/abs/2501.17006
- NASA Bullet Cluster lensing and gas, https://science.nasa.gov/svs/chandra-and-the-bullet-cluster/
- Abel, Hahn, Kaehler, Tracing the dark matter sheet in phase space, https://doi.org/10.1111/j.1365-2966.2012.21754.x
- Hahn & Angulo, adaptive phase-space elements, https://academic.oup.com/mnras/article/455/1/1115/984827
- ColDICE Vlasov-Poisson solver, https://www.sciencedirect.com/science/article/pii/S0021999116301930

## Staged register

| Track | Research | Status |
|---|---|---|
| S01 | Normal-space vector and metric contracts | First pass |
| S02 | Piecewise spline joins and local support | First pass C1 |
| S03 | Maximum Delta and angular decomposition | First pass |
| S04 | Prime vs uniform vs adaptive knots at matched complexity | Next |
| S05 | Nested referentials and transform lineage | Staged |
| S06 | Exact spline bounds and unknown-control admissibility | Declared-spline bound pilot |
| S07 | Multivariate surfaces and fields | Staged |
| S08 | Matched accuracy/storage/performance | Staged |
| G01 | Baryonic and mixed-component bookkeeping, unit-aware state | Literature and scope first pass |
| G02 | Alternative mass/force inference and identifiability | Literature and scope first pass |
| G03 | Collisionless segmented phase-space maps | Literature and oscillator control first pass |
| G04 | Mass/conservation and symplecticity diagnostics | Staged |
| G05 | Established gravitational model benchmarks | Staged |
| G06 | Independent observations and falsifiability | Staged |

E08 provenance engineering remains open and should preserve the new distinctions. Do not promote this preliminary research to a physical theory or general implementation.
