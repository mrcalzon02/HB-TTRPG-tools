# N06b — Hamiltonian and force transport

Base baa99bc554a755854a3b2fee838a01e8b6fae673. First pass of fixed-center, autonomous, conservative, nonrelativistic point mechanics. Conventional canonical point transformation, not evidence of a physical inverse universe. Reference: Sussman and Wisdom, Structure and Interpretation of Classical Mechanics, chapter 5, https://mitp-content-server.mit.edu/books/content/sectbyfn/books_pres_0/9579/sicm_edition_2.zip/chapter005.html .

## A25 — Hamiltonian transport

A=a², r=y·y>0, D_y=(A/r)(2yyᵀ/r−I), x=J_a(y), p=D_y^(-T)P. H̃=r²(P·P)/(2mA²)+U(x). m>0; potential U(x)=k(x·x)/2−f·x, constant k (including negative unstable control) and constant f. Force F=f−kx. The physical units of mass, momentum, time, stiffness and force must be coherent; scope's coordinate unit alone does not enforce dimensional consistency. This is a time-independent chart.

## A26 — canonical rate decomposition

Hamilton's equations give V=r²P/(mA²) and Pdot=−2ry(P·P)/(mA²)+D_yᵀ F. The first term is geometric, the second transformed physical force. At fixed y, P, their sum is the canonical derivative, not an ordinary force vector. The physical force transforms as a covector. Differentiating V gives yddot=[4r(y·V)P+r²Pdot]/(mA²). Its geometric part uses Pdot_geo only, its physical part is r²Pdot_phys/(mA²). The latter equals DJ_a(x) times source acceleration. The split is at the same instantaneous state, not a decomposition into independently evolving trajectories. Autonomous Hamiltonian conservation follows from grad_y H̃=−Pdot, grad_P H̃=V; source conservation follows from kinetic work cancelling potential work. Those algebraic cancellations are identities, not independent energy measurements.

## A27 — zero-force counterexample and trajectory control

At a=1, m=2, x(t)=2+3t, p=6, t in [0,4], y=−1/x, P=6x², V=3/x², Pdot=36x, yddot=−18/x³. At t=0 yddot=−9/4 and Pdot=72 with exactly zero physical force; H=9 throughout. Fitting inverse-coordinate acceleration as an uncorrected physical force would yield a false interaction. The continuous path has no pole on this interval. Tested 41 rational samples, not a numerical integration or convergence test. For Q Delta and coherence retain metric, plane, progression and chart provenance; physical scattering needs calibrated force or measurement residuals. No inference of gravity or neutron interactions.

## Execution contract and verification

Experimental tools/q-plane/inverse-hamiltonian.mjs evaluate(scope,{mass,stiffness,force},{position,momentum}); position and momentum in inverse chart. Exact rational strings <=96 characters, dimensions 1–32, fixed source center and scale, explicit invalid/undefined outcomes, outputs immutable. N06 and N04 used as cross-module comparators. 3948 in-session exact assertions; 280 seeded fixtures (seed 0x514e3642) and 41 analytic free-path samples. {"N06 lift available":280,"valid evaluation":280,"source state recovered":280,"kinetic invariant":280,"potential invariant":280,"Hamiltonian velocity agrees with phase lift":280,"Hamiltonian momentum rate agrees with phase lift":280,"Hamiltonian acceleration agrees with N04 jet":280,"geometric acceleration equals zero-force jet":280,"physical acceleration residual":280,"acceleration decomposition":280,"momentum rate decomposition":280,"source power balance":280,"free physical acceleration zero":70,"free physical momentum rate zero":70,"free analytic trajectory energy":41,"free analytic trajectory velocity":41,"free analytic trajectory acceleration":41,"free analytic trajectory momentum rate":41,"known false force counterexample":1,"pole rejected":1,"nonpositive mass rejected":1,"mismatched force rejected":1}. Note source power and autonomous Hamiltonian rate checks are algebraic cancellation controls; no independent numerical energy-integration benchmark. No new physical law, moving chart, relativistic or dissipative dynamics, gravitational force model, pole-crossing solver, general potential API or runtime guarantee. Stable index unchanged; recurring runner extended. Independent hosted run pending. Next N06c exact spline jet / phase / force residual integration, N07 compact directional continuity, S04 and E08 open.


### N06b independent verification receipt

[Run 48226927761](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48226927761), job 148040854425, code commit f95caa1a6ebe5faee53e88ea405750140214766d: success. Node v22.23.5, 111,349 assertions across 16 suites; 6449 ms summed elapsed, peak individual RSS 98480 KiB. N06b: 3948 assertions, 462 ms, 71072 KiB. No physical validation.
