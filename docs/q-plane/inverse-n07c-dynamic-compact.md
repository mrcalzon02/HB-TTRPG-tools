# N07c — dynamic compact reciprocal referentials

Base 1efb801e8f169a2ccf8f5a5ca2f077bd53f98fd1. Local second-order jets for moving center, time-dependent orthogonal orientation and positive scale, consistent physical time. Conventional compact geometry, no new physical law.

## A46 — compact dynamic jet and recovery

x=Qᵀ(X−C), z=x/a, U=(-2z/(1+z·z),(1−z·z)/(1+z·z)). For finite X,C and positive a the denominator is positive, including x=0. Q body to absolute, Ω=QᵀQdot and Ωdot skew; xdot=Qᵀ(Xdot−Cdot)−Ωx; xddot=Qᵀ(Xddot−Cddot)−2Ωxdot−Ωdot x−Ω²x. Taylor arithmetic to degree two implements scale quotient and compact embedding. Inverse x=−a U_spatial/(1+U_last) on finite-source image, then X=C+Qx and differentiated recovery. Sphere identities U·U=1, U·Udot=0, U·Uddot=−|Udot|². Ordinary inverse position remains undefined at x=0. No evaluation of divergent intermediate vector needed.

## A47 — physical versus frame derivatives

At fixed instant and fixed frame, let D_U be spatial derivative with respect to absolute X. With r=x·x, A=a², d=A+r and k=Qᵀh, D_U h=(-2ak/d+4ax(x·k)/d², −4A(x·k)/d²). Total Udot=D_U Xdot + frame drift, including scale, rotation and center motion. Observed minus model acceleration at same state is D_U (mXddot−F)/m. Model evaluated independently with Xddot=F/m. This remains finite and nondegenerate as a tangent map at x=0, where D_U h=(-2Qᵀh/a,0). Compact speed is not physical Euclidean speed, and compact acceleration is not a force. No canonical compact phase-space or energy transport is asserted here.

## A48 — local pole diagnostics and limits

At x=0, first nonzero relative derivative order m=1 or 2 gives leading Taylor coefficient L and compact leading coefficient (-2L/a,0), radial parity odd/even as N07. If both vanish, second-order data cannot distinguish higher-order contact from stationary residence; explicitly unresolved, not identically-pole. Parity is a conditional local statement for differentiable trajectory continuation, not an assertion of available before/after domain or global event timing. Ordinary inverse status separated, source recovered. Example stationary X=(2,0), center C=(2+t,0), a=1, Q=I: at t=0 U=(0,0,1), Udot=(2,0,0), Uddot=(0,0,-4), zero source force. Adding a'=1 and Ω=[[0,-1],[1,0]] gives Uddot=(-4,-4,-4). No physical interaction inferred.

## Execution and test regimen

Experimental tools/q-plane/inverse-compact-dynamic.mjs transform(scope,frame,source,model), N06f record contract: scope {id,frame,unit,dimension,scale}; frame {center,velocity,acceleration,scaleVelocity,scaleAcceleration,orientation,angularVelocity,angularAcceleration}; source absolute {position,velocity,acceleration}; model {mass,force} instantaneous. Exact rational strings ≤96 input chars, dimensions 1–32, positive mass and scale, orthogonal Q (either parity), skew Ω and Ωdot. Immutable outputs. No global trajectory/scale certification, third derivative, algebraic event discovery for moving frames, compact canonical momentum or physical validation. Stable index unchanged. 1653 exact in-session checks across 140 fixtures including 35 moving-pole fixtures (seed 0x514e3763), fixed N07 and N06f comparisons, source recovery, sphere constraints, explicit residual differential and analytic mixed controls. Counts {"dynamic compact valid":140,"absolute jet roundtrip":140,"sphere norm":140,"sphere tangent":140,"sphere acceleration":140,"velocity drift decomposition":140,"residual matches explicit compact differential":140,"model state substitution":140,"fixed N07 jet compatibility":140,"ordinary pole explicit":35,"compact pole finite":35,"N06f ordinary position compatibility":105,"N06f then compact position":105,"N06f then compact velocity":105,"moving center stationary object pole":1,"physical velocity zero despite compact motion":1,"second order moving contact":1,"zero jet not declared identically pole":1,"mixed pole scale rotation analytic":1,"reject nonorthogonal":1,"reject nonskew":1,"reject zero scale":1}. Recurring runner extended, independent hosted result pending. N07d chain events, N07e algebraic directions, N08, S04/E08 open.


### N07c hosted verification interruption

[Run 48404223766](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48404223766), job 148661926957, commit cf9fafb664a87999bcf25dda3ed03cd055b84cad: cancelled at checkout; regression skipped. Retry request accepted. Not a pass or a mathematical failure. Independent baseline remains 127436 assertions across 22 suites until a completed successful run is read back.


### N07c independent verification retry receipt

[Run 48404223766](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48404223766), successful retry job 148696768829, commit cf9fafb664a87999bcf25dda3ed03cd055b84cad: Node v22.23.5, 129089 assertions across 23 suites, 17950 ms summed subprocess elapsed, 120864 KiB maximum individual RSS. N07c 1653 assertions, 1983 ms, 120864 KiB. Earlier cancelled attempt retained.
