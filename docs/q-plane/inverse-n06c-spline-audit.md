# N06c — fixed-duration spline trajectory and force-residual audit

Base f95caa1a6ebe5faee53e88ea405750140214766d. Conventional fixed-center conservative mechanics and exact polynomial algebra applied to Q trajectory evidence. No physical negative dimension or new law established.

## A28 — progression versus time

For one declared cubic segment absolute position b(q), constant center c0, q=(t−t0)/T in [0,1], T>0, x=b−c0, v=x'/T, w=x''/T²; primes here denote derivatives, not prime labels. Momentum p=mv. Retain center, full coefficients, duration, frame, length unit and model. Units of time, mass and force must be consistent externally. No variable progression rate, uncertain observations or moving center. Polynomial model U(x)=k|x|²/2−f·x, F=f−kx is relative to this fixed center, not a translation of an independently anchored physical potential.

## A29 — global exact residual and work

Define R(q)=m w−F=m x''/T²+kx−f. R is a vector polynomial of degree at most 3. A declared segment solves this force model throughout iff every residual coefficient is zero; finite endpoint tests are insufficient. Energy E=m|v|²/2+U(x) is a polynomial of degree at most 6. The identity E'(q)/T=v·R is checked coefficient by coefficient. Zero power or constant energy does not imply R=0: a linear path in x with a nonzero transverse declared force has constant model energy yet violates its equation of motion. This is a model-consistency audit, not an identification of a physical force from measurements. Exact agreement presupposes an exact declared trajectory; ordinary numerical spline approximations need calibrated tolerances.

## A30 — chart transport and singularity scope

At nonzero x, D=DJ_a(x). Compare the N04 transported observed acceleration with the N06b model acceleration at the same position and velocity: residual equals D R/m. Compare the N06 observed canonical momentum derivative with the N06b model derivative: residual equals D^(-T)R. Their pairing with inverse velocity preserves residual power. These are instantaneous residuals, not the divergence of two independently integrated trajectories. N03 certifies whether the whole source segment intersects the pole; a local finite sample of a crossing does not certify global inverse validity. At x=0 source evidence remains intact, inverse Euclidean state undefined. No automatic pole traversal.

## Implementation and verification

Experimental tools/q-plane/inverse-spline-audit.mjs audit(scope,segment,model) and sample(scope,segment,model,q). Scope N04 shape; segment {center,duration,coefficients}, coefficients ascending absolute position powers, dimensions 1–32, rational strings <=96 chars. Model N06b shape. Source and provenance immutable; large exact intermediate outputs may exceed existing downstream public input limits, returning inverseStatus adapter-domain with source preserved, never rounding. Pole classification retained. Stable API unchanged. 4379 exact in-session checks on 140 seeded fixtures (seed 0x514e3643), 420 regular sample states and explicit analytic controls. {"valid global audit":140,"pole-free certificate":140,"polynomial work-energy coefficient":729,"valid sample":420,"point energy matches global polynomial":420,"Hamiltonian energy agreement":420,"point residual matches global polynomial":420,"source residual power":420,"acceleration residual transforms as tangent":420,"momentum derivative residual transforms as covector":420,"residual power chart invariant":420,"constant-force exact full segment":1,"wrong duration invalidates model":1,"constant energy does not establish dynamics":1,"pole classification independent of force consistency":1,"source survives pole":1,"off-pole sample of crossing remains local":1,"invalid duration":1,"out-of-domain progression":1,"fixed center translation covariance":1,"endpoint-only false acceptance":1}. Includes exact coefficient work balance, duration sensitivity, transverse energy-blind counterexample, endpoint false acceptance, fixed-center translation and pole cases. N04/N03/N06/N06b module bodies used as comparators; not an independent physical experiment. No general force/potential identification, integration, time-dependent center, uncertainty propagation, multi-segment join checking, or physical validation. Independent Node pending. Next N06d moving chart, N07 compact poles, S04/E08 remain open.


### N06c independent verification receipt

[Run 48229509700](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48229509700), job 148049475025, code commit 218ef4e48abc8ea633bd9b894d9a4fcfb3abc6c6: success. Node v22.23.5, 115728 assertions across 17 suites, 6699 ms summed elapsed, 99036 KiB peak individual RSS. N06c: 4379 assertions, 848 ms, 89696 KiB. No physical validation.
