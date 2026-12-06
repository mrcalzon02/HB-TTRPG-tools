# Q-Plane correction — originating traversal plane as the Delta reference

Recorded 2026-12-05 Alaska. Owner correction to the [inverse-coherence geometric bound](inverse-coherence-geometric-bound.md) and the accompanying visualization. This is a clarification of intrinsic Q geometry, not a physical law.

## Authoritative clarification for subsequent Q-Plane research

Delta is measured relative to the traversal plane of origin, not an arbitrarily chosen global XY, XZ, YZ or display plane. The original referential supplies the plane and its orientation. Maintain that reference throughout the evaluated Delta relationship; a genuine referential succession may establish a new origin plane with recorded predecessor and frame transformation. Do not infer an arbitrary plane from a single direction: if the originating plane is unknown, preserve uncertainty over it. A single direction does not uniquely specify a plane.

For a source attachment S on the origin plane Pi0 and inherited oriented unit normal n0, define signed Delta(q) = (r(q)-S) dot n0, and Maximum Delta as max_q |Delta(q)| over the declared progression. The orthogonal foot is r(q)-Delta(q)n0. The positive/negative Delta half-space is defined by n0, independent of world axes. Store the original plane, orientation and reference identity. A local z-coordinate is permissible only when explicitly defined along this inherited normal; it is not a global axis.

Under any common proper rigid transformation r_new=Rr+d, S_new=RS+d and n_new=Rn0, signed Delta is unchanged, because R^T R=I. B is measured in the inherited traversal-plane basis at a regular interior maximum of normal displacement, not relative to an arbitrary screen axis. The usual tangent-in-plane identity applies when the origin plane is fixed and that maximum is differentiable and nonzero. Retain the origin plane even if the current curve changes its orientation.

## Implication for the previous counterexample and coherence bound

The earlier rotating-curve illustration omitted the originating traversal plane's defining role. Rotating the entire Q referential and curve together cannot change intrinsic Maximum Delta. Rotating only a curve relative to the *same* fixed, actual origin plane can change its normal excursion; the preceding non-uniqueness example is valid only under this latter condition. A different camera or coordinate system cannot change intrinsic geometry. Chord-transverse distance remains a separate descriptor and must not replace Maximum Delta relative to the traversal plane.

The earlier path-directness proof remains valid if both source and return attachments lie on the originating traversal plane and L>0. Given length ell>=L, Delta_max<=0.5 sqrt((ell-L)(ell+L)). If a successor attachment is not on the original plane, the previous normal-displacement bound cannot be applied unchanged. Path-directness coherence is a proposed geometric descriptor, not a universal intrinsic or physical coherence definition.

## Executed covariance check

12928 sample assertions passed across 64 proper rotations, two signed curves and 101 samples per curve. Maximum absolute discrepancy 6.661338147750939e-16; declared tolerance 1e-12. This checks common rigid transformations and translations of the reference and curve, not arbitrary frame recovery or physical correspondence. The following synthetic code was executed in-session:

```js
function checkOriginPlane(){
 const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
 const sub=(a,b)=>a.map((x,i)=>x-b[i]);
 const transform=(v,a,b,c)=>{
  const [x,y,z]=v, y1=Math.cos(a)*y-Math.sin(a)*z,z1=Math.sin(a)*y+Math.cos(a)*z;
  const x2=Math.cos(b)*x+Math.sin(b)*z1,z2=-Math.sin(b)*x+Math.cos(b)*z1;
  return [Math.cos(c)*x2-Math.sin(c)*y1,Math.sin(c)*x2+Math.cos(c)*y1,z2];
 };
 let count=0,maxError=0;
 for(const a of [0,.3,1.4,2.5])for(const b of [-1.2,0,.7,1.6])for(const c of [-2.1,.2,1.1,3.1]){
  const n=transform([0,0,1],a,b,c),shift=[2.3,-1.7,4.2],S=shift;
  for(const sign of [-1,1])for(let i=0;i<=100;i++){
   const t=i/100,p=[t,.3*Math.sin(2*Math.PI*t),sign*.8*Math.sin(Math.PI*t)];
   const P=transform(p,a,b,c).map((x,j)=>x+shift[j]),d=dot(sub(P,S),n);
   const error=Math.abs(d-p[2]);maxError=Math.max(maxError,error);
   if(error>1e-12)throw Error("Origin-plane invariance failure");
   count++;
  }
 }
 return {rotations:64,curveSigns:2,samplesPerCurve:101,assertions:count,maxError,tolerance:1e-12};
}
console.log(checkOriginPlane());
```

Next criteria: verify attachment-linked origin-plane construction, propagation across referentials, sign convention, coordinate-invariant B and Maximum Delta, ambiguous/unknown origin planes, and non-coplanar return cases. No empirical tests performed; no historical results overwritten.
