# Q-Plane — curvature-constrained interpolation and angular observations

Recorded 2026-12-05/06 Alaska. [Origin plane correction](origin-traversal-plane-correction.md) · [Coherence envelope](origin-coherence-admissibility-envelope.md) · [v0.3 research](research-continuation-v0.3.md).

Status: necessary mathematical bounds for abstract smooth spatial curves, plus executed restricted synthetic checks. Not a physical trajectory model. Owner's additional observation: existing incident/scattered angular measurements may provide independent directional evidence. No neutron transport, moderation, reaction or material-design model is developed here.

## 1. Geometric assumptions

Distinct attachments S,E on the actual inherited origin plane, L=||E-S||>0, signed unit normal n pointing into the selected Delta half-space. A regular C² arc r(sigma) is parameterized by arc length 0<=sigma<=ell, with unit tangent T, curvature ||dT/dsigma||<=K for an independently established K>0, and a smooth positive interior maximum A of signed normal displacement. Entry T0 and return T1 are directions of travel; beta0=asin(T0 dot n), beta1=asin(-T1 dot n) are in [0,pi/2]. The peak tangent T* lies in the inherited plane. B is its heading in the inherited chord-aligned basis, not an arbitrary world coordinate system. Corners or discrete state transitions are outside the smooth curvature assumption.

## 2. Exact two-sided excursion bound

Tangent elevation is 1-Lipschitz in spherical angular distance, and angular distance between tangents is bounded by K times intervening arc length. To reach a horizontal tangent, at least beta0/K arc length is required. During that initial interval elevation is at least beta0-K*sigma>=0. Integrating its sine gives A >= (1-cos(beta0))/K. Apply the same argument in reverse at E. Thus

    max(1-cos(beta0),1-cos(beta1))/K <= A <= sqrt((ell-L)(ell+L))/2.

The upper bound follows from the prior coherence envelope; with C_len=L/ell it is L/2 sqrt(C_len^(-2)-1). The lower bound is a lower limit on maximum excursion, not another local extremum. Zero endpoint elevations can give zero lower bound; K=0 is inconsistent with a nonzero returning arc. A crossed interval signals incompatible constraints. The bound is necessary, not generally sufficient. The lower bound is sharp for a normal circular arc.

## 3. Angular and joint peak constraint

For a candidate in-plane peak tangent T*, let d0=acos(clamp(T0 dot T*)), d1=acos(clamp(T* dot T1)). Then d0+d1<=K*ell. For a peak P, define D0=||P-S||, D1=||P-E||. Each partial length must accommodate both its displacement and its angular turn. Consequently

    max(D0,d0/K)+max(D1,d1/K)<=ell.

The peak arc-length coordinate lies in [max(D0,d0/K), ell-max(D1,d1/K)]. This is a coupled necessary constraint on B and spatial peak position, not a unique reconstruction, a normalized eccentricity parameter, or a complete smooth interpolation law. Use independent, uncertainty-aware inputs. If ell or K are unknown, preserve the corresponding missing constraint.

## 4. Executed abstract numerical checks

Seed 0x514b4150 (Mulberry32), 1500 fixtures per family. Normal and tilted circular arcs use L uniformly in [0.5,2], beta in [5,80] degrees, R=L/(2 sin(beta)), ell=2 beta R, K=1/R. Tilted arcs rotate their transverse excursion relative to the fixed actual origin plane by 5–90 degrees. Smooth spatial family r(q)=(Lq,b sin(2 pi q),A sin(pi q)), A/L in [0.03,0.35], b/L in [-0.03,0.03]. M=hypot(4 pi² b,pi² A) bounds the second derivative; K=M/L² is a conservative curvature bound. A 512-cell midpoint speed integral plus M/(4*512) bounds length from above. Tolerance 1e-10. These are dimensionless synthetic fixtures.

| Family | Cases | Mean lower bound / A | Mean upper bound / A | Mean angular budget use |
|---|---:|---:|---:|---:|
| Normal circular | 1500 | 1.000000 | 1.169173 | 1.000000 |
| Tilted circular | 1500 | 0.617775 | 2.531043 | 1.000000 |
| Spatial smooth | 1500 | 0.344285 | 1.160564 | 0.520603 |

24,001 individual assertions passed: 4500 each for lower bound, upper bound, angular budget, joint budget and peak tangent; 1500 circular equality checks; one known-example check. These are repeated mathematical checks, not independent empirical experiments.

Example: L=1, symmetric entry/return elevations 40 degrees, ell=1.0861001212, true K=1.2855752194, allowed K=1.4141327413, actual A=0.1819851171. Lower A=0.1654410156; upper A=0.2119041489. Allowed |B|<=20.11047309 degrees. Fix actual A and lateral coordinate zero; admissible peak x in [0.22179736,0.77820264]. A 401-by-361 grid of candidate x and headings -180 through +180 degrees (duplicated seam) has 144761 pairs, 16441 passing separate angular budget, and 2679 passing the coupled budget. The true central peak with B=0 is retained. The coupled inequality removes 83.705% of the pairs surviving separate checks. This is a chosen discrete slice, not a probability or general reduction guarantee.

## 5. Angular observation interface

Owner noted that incident-angle/separation information can already be obtained in neutron measurement methods. At the level of established scattering observations, incident and outgoing directions can be compared; a scalar scattering angle is their angular separation, not by itself their full spherical orientation. Position-sensitive detection and known incident geometry can constrain direction, with instrumental uncertainty. See ORNL LIQREF instrument information: https://neutrons-user-facilities.ornl.gov/instruments/liqref/ . These established measurement principles motivate abstract Q directional constraints; they do not directly measure an intervening Delta curve, its peak, arc length, curvature bound, intrinsic coherence, or original Q traversal plane.

The mathematical interface must distinguish a scalar observed angular separation, a full direction in a calibrated frame, and an inferred direction. A scalar separation from a known direction defines a cone of possibilities rather than a unique outgoing vector. Noncollinear measured directions span an event-specific plane; it is not automatically the inherited traversal plane. Collinear or near-collinear directions give ambiguous or poorly conditioned plane orientation. Keep original plane provenance and uncertainty. If the physical event is abrupt, do not treat it as proof of a smooth bounded-curvature transition; retain pre/post referentials and distinguish event evidence from a model re-anchoring. Existing physics is a required comparator, not confirmation of Q-Plane hypotheses.

## 6. Pending criteria

Test uncertainty-aware direction constraints, unknown origin planes, angle-only rotational ambiguity, coupled (P,B) restrictions under independently justified curvature/length constraints, and the distinction between smooth arcs and discrete transitions. Use generic abstract geometry, not a physical particle simulator. Prime exclusion may organize candidate intervals after their dimensionless mapping is specified, but does not itself supply probability weights. No new physical measurements or calibrated coherence law. The fixture selections and notation are provisional research conventions.

## 7. Reproducible core check

This compact code recreates the symmetric worked example and candidate counts; the full 4500-fixture exercise was executed in-session, but its complete script is not included in this abbreviated record.

```js
const b=40*Math.PI/180,L=1,R=L/(2*Math.sin(b)),ell=2*b*R,K=1.1/R;
const A=R*(1-Math.cos(b)),lo=(1-Math.cos(b))/K,hi=.5*Math.sqrt(ell*ell-L*L);
const halfX=ell/2*Math.sqrt(1-(A/hi)**2),clamp=x=>Math.max(-1,Math.min(1,x));
let total=0,angular=0,joint=0;
for(let i=0;i<401;i++){
 const x=.5-halfX+2*halfX*i/400;
 for(let j=0;j<361;j++){
  const B=(j-180)*Math.PI/180,d=Math.acos(clamp(Math.cos(b)*Math.cos(B)));
  total++;
  if(2*d<=K*ell+1e-10){
   angular++;
   if(Math.max(Math.hypot(x,A),d/K)+Math.max(Math.hypot(1-x,A),d/K)<=ell+1e-10)joint++;
  }
 }
}
console.log({A,lo,hi,total,angular,joint});
```
