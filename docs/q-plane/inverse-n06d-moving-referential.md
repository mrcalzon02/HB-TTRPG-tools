# N06d — moving reciprocal referentials

Base 218ef4e48abc8ea633bd9b894d9a4fcfb3abc6c6. Fixed axes, time-dependent center C(t) and positive scale a(t), local second-order jets. Absolute position X, x=X−C, A=a², r=x·x>0, y=−Ax/r, D=DJ_a(x), λ=A'/A. This is conventional time-dependent coordinate calculus, not a new physical law.

## A31 — time-dependent jet

y'=D(X'−C')+λy. Define drift b=λy−DC', so y'=DX'+b. For frozen scale at the instantaneous relative jet, let W0=D(X''−C'')+Hess(J_a)[X'−C',X'−C']. Then y''=W0+2λD(X'−C')+(A''/A)y. A'=2aa', A''=2(a'^2+aa''). The full inverse jet with the same a(t) is involutive on relative coordinates; adding C and its derivatives recovers absolute state. Exact Taylor-series arithmetic through order two implements these identities without finite differences.

## A32 — time-dependent canonical mechanics

For absolute physical momentum p=mX', P=D^(-T)p. At fixed t the cotangent transform remains canonical. The transformed Hamiltonian is H̃=H(X,p,t)+P·b(y,t), with X=C+J_a(y), p=DᵀP, b=λy−[2y(y·C')−|y|²C']/A. Hence y'=DX'+b and Pdot=−2|y|²y|P|²/(mA²)+D^(-T)F−∇_y(P·b), where F is the supplied instantaneous physical force. The drift gradient is λP−2[P(y·C')+C'(y·P)−y(P·C')]/A. The evaluator reports the kinetic-plus-drift part only, not a complete potential or energy-conservation claim. Time-dependent H̃ need not be constant even for an autonomous source Hamiltonian. Physical kinetic energy remains |p|²/(2m)=c²|P|²/(2m), c=A/r. Do not use m y' as canonical momentum.

## A33 — residuals and work

R=mX''−F. At the same state, Pdot residual = D^(-T)R; acceleration residual = DR/m. Pairing the momentum residual with transported physical velocity DX' preserves physical residual power X'·R. Pairing with total chart velocity y' adds b·D^(-T)R, which is not physical residual work. Stationary X=2, a=1, C=t at t=0 gives y=−1/2, y'=−1/4, y''=−1/4 and p=P=0. With C=0, a=1+t instead, y'=−1 and y''=−1. With X=2+3t,C=t,a=1+t, y'=−1/2 and y''=0 at t=0. Local jet only, no global positivity or pole clearance certificate.

## Execution and tests

Experimental tools/q-plane/inverse-moving.mjs transform(scope,frame,source,model); scope N04, frame {center,velocity,acceleration,scaleVelocity,scaleAcceleration}, source {position,velocity,acceleration} absolute, model {mass,force} instantaneous. Exact rational strings <=96 input chars; dimensions 1–32; positive mass and scale, source physical time and consistent units assumed. Pole undefined. No rotation, moving-axis dynamics, general potential, global time evolution, relativistic effects, uncertainty, or physical validation. Stable index unchanged. 2108 exact in-session assertions on 210 seeded fixtures (0x514e3644), fixed-center N04 agreement, direct source acceleration substitution, residual covariance, exact analytic controls. Counts {"valid moving jet":210,"absolute jet roundtrip":210,"velocity decomposes":210,"kinetic invariance":210,"canonical rate residual covector":210,"acceleration residual tangent":210,"physical residual power":210,"model acceleration agrees with independent state substitution":210,"model momentum rate agrees with state substitution":210,"fixed center N04 compatibility":210,"stationary object moving center":1,"stationary object changing scale":1,"stationary physical momentum remains zero":1,"mixed analytic trajectory":1,"coordinate work not physical work":1,"zero scale rejected":1,"pole rejected":1,"bad mass rejected":1}. Model acceleration is constructed by subtracting the transported residual and checked against separate trajectory evaluation; no independent numerical integrator. Recurring runner extended; hosted CI pending. Next N06e multi-segment joins and impulses, N07 compact pole direction, S04/E08 open.


### N06d independent verification receipt

[Run 48231102295](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48231102295), job 148054841290: success, Node v22.23.5, 117836 assertions across 18 suites, 9023 ms summed elapsed, peak individual RSS 99616 KiB. N06d 2108 assertions, 517 ms, 75512 KiB.
