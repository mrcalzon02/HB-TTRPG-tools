# N06f — rotating reciprocal referentials

Base 994aef2dab073c666b505f8d049e76b986367a1f. First pass: local second-order time-dependent orthogonal frame, translation and reciprocal scale. Conventional coordinate calculus, no novel physical law. Q here denotes orientation matrix, distinct from Q-plane terminology.

## A37 — orthogonal chart and rotation

Q maps body axes to absolute axes; QᵀQ=I. Ω=QᵀQdot, Ωdot are skew. A constant parity reversal is allowed (orthogonal matrix, not necessarily proper rotation); time evolution preserves parity locally. x=Qᵀ(X−C), y=−a²x/|x|². Because radial inversion commutes with orthogonal maps, y=QᵀY where Y is N06d nonrotating inverse coordinate. V=QᵀYdot−Ωy. W=QᵀYddot−2ΩV−Ωdot y−Ω²y. Terms are conventionally called Coriolis, Euler and centrifugal coordinate accelerations; these are not new physical forces. Alternatively rotate the original relative jet first: xdot=Qᵀ(Xdot−Cdot)−Ωx; xddot=Qᵀ(Xddot−Cddot)−2Ωxdot−Ωdot x−Ω²x. The two computational paths agree.

## A38 — canonical momentum and drift

Let P0 denote N06d canonical momentum. P=QᵀP0, Pdot=QᵀP0dot−ΩP. At fixed time the orthogonal map is canonical. The rotating chart drift b=Qᵀb0−Ωy, physical transported velocity Qᵀ(D0 Xdot), and kinetic-plus-drift Hamiltonian contribution K+P·b. The rotational contribution is −P·Ωy and contributes −ΩP to canonical rate because Ω is skew. Physical kinetic energy invariant, total coordinate velocity not physical momentum. The full potential must still be transformed separately. No autonomous conservation claim for time-dependent H.

## A39 — residuals and analytic controls

Observed minus model acceleration and momentum-rate residuals rotate as Qᵀ times N06d residuals at the same state, because all three angular acceleration terms use the same y and V. Physical residual power pairs transported physical velocity with canonical residual; total chart velocity includes drift. At a=1, X=(2,0) stationary, C=0, Q=I, Ω=[[0,-1],[1,0]], Ωdot=0: y=(-1/2,0), V=(0,1/2), W=(1/2,0), P=Pdot=0. With Ωdot=2Ω, W=(1/2,1). These are referential effects. No planetary model inferred.

## Implementation and validation

Experimental tools/q-plane/inverse-rotating.mjs transform(scope,frame,source,model) extends N06d frame by orientation, angularVelocity and angularAcceleration (rational n×n matrices). Dimensions 1–32, exact orthogonality and skew checks, input limits inherited, rational outputs immutable. Angular matrices are instantaneous body-frame values, not inferred from sampled orientations; no global orientation integration, continuous pole/scale certificate, rotating spline or physical calibration. N06d provides source recovery and the local moving reciprocal chart. 1408 in-session checks, 140 fixtures (seed 0x514e3646), seven dimensions, rational plane rotations, both parities, mixed translation/scale/angular motion, two composition orders and analytic controls. Counts {"valid rotating jet":140,"source recovery":140,"nonrotating inverse jet recovery":140,"velocity drift split":140,"kinetic invariance":140,"physical work invariant":140,"momentum residual rotates":140,"acceleration residual rotates":140,"rotation before inversion agrees":140,"N06d zero angular compatibility":140,"stationary rotating analytic position":1,"stationary rotating analytic velocity":1,"stationary rotating analytic acceleration":1,"stationary physical momentum":1,"angular acceleration analytic control":1,"nonorthogonal rejected":1,"nonskew rejected":1,"pole rejected":1}. No standalone Node result yet; recurring runner extended. Stable index unchanged. N07 compact pole direction next; S04/E08 open.


### N06f independent verification receipt

[Run 48259685132](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48259685132), job 148150112685, code commit c2d616c67e7e359e96416ad5d9af52f06f11a0dd: success, Node v22.23.5, 121775 assertions across 20 suites, 15128 ms summed subprocess elapsed, 110708 KiB maximum individual RSS. N06f 1408 assertions, 1888 ms, 110708 KiB. No controlled performance comparison or physical validation.
