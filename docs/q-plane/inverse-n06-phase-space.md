# N06 — inverse phase-space integration, first pass

Base ccc1c39033e7ff970772384d8e46d79085f96f96. Experimental, no physical negative dimensions or novel law. Fixed center-relative Euclidean chart, rational scale, 1–32 coordinates. Moving frames or centers need additional terms. Velocity uses the same parameter in both charts; canonical momentum is a covector.

## A22 — tangent and cotangent transformations

Let A=a²>0, r=x·x>0, c=A/r, R=2xxᵀ/r−I, so R²=I and Rᵀ=R. J(x)=−Ax/r; D=DJ=cR. For source (x,v,p), y=J(x), V=Dv, P=D⁻ᵀp=(r/A)Rp=(2x(x·p)−rp)/A. P·V=p·v and the map is involutive. Source speed squared is |V|²/c²; source momentum norm squared is c²|P|². Applying the tangent transform to momentum generally violates pairing. With p=mv in original Euclidean coordinates, P=mV/c², not mV. Free kinetic energy is |p|²/(2m)=c²|P|²/(2m) for m>0; no mass dynamics inferred.

## A23 — phase-space measure and symplectic form

The derivative of (y,P) with respect to (x,p) is block triangular: top-left D, top-right zero, bottom-right D⁻ᵀ. Its determinant is +1, including orientation reversal of either block. The canonical one-form P·dy=p·dx is preserved, and so is its exterior derivative. Established cotangent-lift geometry, not a novel Q law. Reference: https://link.springer.com/article/10.1007/s10208-022-09571-x . Spatial and momentum Jacobian magnitudes c^n and c^(-n) cancel without reducing the 2n ordinary phase-space dimensions. Joint phase-space density transports by composition with the inverse; a spatial marginal alone still needs its spatial Jacobian. No physical force or particle density inferred.

## A24 — local phase-space tangent

For variation (h,k)=(dx,dp), dy=Dh and dP=[2h(x·p)+2x(h·p)+2x(x·k)−2p(x·h)−rk]/A. For a=1, x=2, v=3, p=6, y=−1/2, V=3/4, P=24. For h=k=1, dy=1/4 and dP=28, not merely D⁻ᵀk=4. The symplectic pairing of two variations (h,k),(g,l) is h·l−g·k and is preserved. Canonical Euclidean state is undefined at the pole; compact continuation requires a separate regularity contract (N07). No automatic pole crossing, time-dependent transformation, Hamiltonian solver, neutron prediction or probability inference from phase-space volume.

## Implementation and tests

Experimental tools/q-plane/inverse-phase.mjs: phase(scope,{position,velocity,momentum}), phaseVariation(scope,position,momentum,dx,dp). N04 scope shape, rational inputs up to 96 characters; exact outputs may exceed input bound. Source/recovered state immutable, invalid and pole outcomes separate; origin relative, common coordinate units, momentum unit inherited, no global provenance registry. Stable index unchanged. 3897 exact in-session checks on 350 seeded fixtures, seed 0x514e3036, dimensions 1,2,3,4,8,16,32. Includes full exact 2n×2n determinant on 40 cases with n≤4, symplectic pairing, phase/variation involution, metric norms and analytic counterexample. Counts: {"valid phase":350,"phase involution":350,"canonical pairing":350,"source metric speed":350,"dual metric momentum":350,"reciprocal local scale":350,"volume cancellation":350,"phase determinant analytic":350,"variation valid":350,"symplectic pairing":350,"variation involution":350,"full exact Jacobian determinant":40,"one-dimensional known answer":1,"coordinate velocity not canonical momentum":1,"position-dependent momentum derivative":1,"pole rejected":1,"invalid scale":1,"invalid vector":1,"variation pole rejected":1}. First harness execution failed because Array.map passed its index to parseRational's optional length argument; explicit unary callback corrected this. Standalone test added to recurring runner; independent hosted execution pending. N06 partial: future N03 spline jets, N05 uncertain joint measures, S04 normal spaces and explicit Hamiltonian controls; N07 compact directional continuity; E08 provenance open.


### N06 independent verification receipt

[Run 48226173240](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48226173240), job 148038302528, code commit baa99bc554a755854a3b2fee838a01e8b6fae673: success. Node v22.23.5, 107,401 assertions across 15 suites, 9641 ms summed elapsed, maximum individual RSS 105332 KiB. N06: 3897 assertions, 451 ms, 60172 KiB. No physical validation.
