# N07f — compact canonical phase transport

Base 2f35454457a28ccf9410aef502b485fe5f971b0a. Fixed center-relative Euclidean source, positive constant reciprocal scale, finite source position. Conventional cotangent lift onto the finite-source patch of the unit sphere, not an extra independent dimension or a new physical law.

## A55 — compact tangent and cotangent transport

A=a², r=x·x, d=A+r, s=2a/d, U=(-2ax/d,(A−r)/d). D=dU/dx has DᵀD=s²I and UᵀD=0. For source tangent v and canonical covector p use V=Dv and Pi=Dp/s², the unique tangent ambient representative of the compact cotangent covector under the round embedding inner product. Pi=(-d p/(2a)+x(x·p)/a,−x·p). At x=0 U=(0,1), V=(-2v/a,0), Pi=(-ap/2,0). Finite source canonical momentum does not diverge here, unlike reciprocal Euclidean coordinate position. Ordinary inverse chart remains undefined. Recover x=−a U_spatial/(1+U_last), v=DᵀV/s², p=DᵀPi. The patch excludes U=(0,−1), original source infinity. Do not infer a finite momentum or continuation there.

## A56 — canonical one-form and symplectic pairing

Pi·dU=p·dx by DᵀD=s²I, so the pullback of the cotangent canonical one-form is identical. Its exterior derivative gives the symplectic form on T*S^n restricted to the patch; ambient coordinates constrained by U·U=1 and U·Pi=0, hence phase dimension 2n, not 2(n+1). For variations h=dx, k=dp, b=x·p, db=h·p+x·k, dPi=((- (x·h)p−d k/2+h b+x db)/a,−db). Test two independent variations A,B with omega(A,B)=A_x·B_p−B_x·A_p in both representations. Variation satisfies U·dPi+dU·Pi=0. At x=0 dPi=(-ak/2,−h·p); a nonzero normal component of the derivative is allowed as the tangent plane moves. The momentum itself must be tangent. Two-stage comparison away from x=0 with N06 reciprocal cotangent lift followed by ordinary stereographic embedding gives the same Pi.

## A57 — physical kinetic quantity and caller contract

K=|p|²/(2m)=s²|Pi|²/(2m). Round cotangent norm alone is not physical kinetic energy. With arbitrary independent tangent and momentum records, p=mv is separately diagnosed, not assumed. API phase(scope,{position,velocity,momentum,mass}); recover(scope,{position,velocity,momentum}) with n+1 ambient vectors; variation(scope,{position,momentum},{position,momentum}) for source variation. scope N06 shape, relative source coordinates, dimensions 1–32, rational strings <=96 chars, positive scale/mass. Recovery rejects nonunit U, nontangent V/Pi, source infinity; large exact outputs can exceed public reentry limits, no silent rounding. Immutable outputs; stable index unchanged. This is a fixed-chart local cotangent representation and derivative, not a dynamic compact Hamiltonian, integrator, force identification, global compactification of unbounded source phase space, or empirical validation. Next N07g certified angle reconstruction, N07h dynamic compact phase drift and rates, N08 uncertainty, S04/E08 open.

## Verification
2652 exact in-session assertions, 168 fixtures (42 pole fixtures), seed 0x514e3766, dimensions 1,2,3,4,8,16,32; canonical one-form and two-variation symplectic tests, sphere/tangent constraints, N06 two-stage comparison, exact pole control and invalid recovery. Counts {"valid compact phase":168,"source recovery":168,"explicit inverse recovery":168,"sphere position":168,"tangent velocity":168,"tangent covector representative":168,"canonical pairing invariant":168,"physical kinetic invariant":168,"mechanical momentum diagnostic":168,"symplectic pairing invariant":168,"variation of tangency constraint":168,"variation position tangent":168,"canonical one form on arbitrary variation":168,"finite pole phase":42,"pole momentum analytic":42,"N06 two stage compact position":126,"N06 two stage compact velocity":126,"N06 two stage compact covector":126,"analytic pole values":1,"analytic pole momentum derivative":1,"source infinity rejected":1,"nonunit rejected":1,"nontangent rejected":1,"nonpositive mass rejected":1}. Recurring runner extended; independent hosted result pending. No physical validation.


### N07f independent verification receipt

[Run 48428907465](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48428907465), job 148749868400, commit cad5363e5ba3ad265501673e556dc3ce8c9d04cc: success. Node v22.23.5, 134260 assertions across 26 suites, 17609 ms summed subprocess elapsed, 118284 KiB maximum individual RSS. N07f 2652 assertions, 232 ms, 60720 KiB. No controlled performance comparison or physical validation.
