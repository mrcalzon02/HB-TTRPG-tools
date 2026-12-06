# Q-Plane — originating-plane coherence admissibility envelope

Research continuation, 2026-12-05/06 Alaska. [Origin traversal plane correction](origin-traversal-plane-correction.md) · [Inverse coherence bound](inverse-coherence-geometric-bound.md) · [v0.3 research](research-continuation-v0.3.md).

Status: exact Euclidean geometric consequences of the previously proposed path-directness descriptor, followed by synthetic numerical exercises. Not a physical trajectory or particle model. The inherited traversal plane is authoritative; the local coordinate symbols below refer to that plane only.

## 1. Originating Q-frame

Assume distinct source S and return E lie on the actual originating traversal plane Pi0, with inherited oriented unit normal n0. Let L=||E-S||, u=(E-S)/L, v=n0 cross u. Express P-S = x u + y v + z n0. Signed Delta is z; Maximum Delta A is max |z| over the declared curve. A different external coordinate frame must not change these quantities. If the origin plane is unknown or the return is not on that plane, retain uncertainty or use the more general distance-sum formulation, rather than assuming this local frame is valid.

## 2. Exact admissibility envelope

For a continuous rectifiable curve of length ell joining S and E, every point P satisfies ||P-S||+||P-E|| <= ell by the subcurve length inequalities. For ell>L this defines the solid prolate spheroid with foci S,E:

    (x-L/2)^2/a^2 + (y^2+z^2)/b^2 <= 1
    a=ell/2
    b=sqrt((ell-L)(ell+L))/2

This is the standard distance-sum characterization of an ellipsoid; the expression follows by squaring the sum-of-distances boundary equality and simplifying, or from the standard focal relation a^2=b^2+(L/2)^2. For ell=L the solid degenerates to the direct segment; ell<L is inconsistent. If only an independent upper bound on ell is available, use that upper bound to construct a conservative outer envelope. C_len=L/ell is the proposed path-directness descriptor, not general Q-coherence or quantum coherence. The previous bound A<=b is one consequence.

At a known peak magnitude A with 0<=A<=b, its signed normal coordinate is z=+/-A, and the admissible in-plane peak coordinates obey

    (x-L/2)^2/a^2 + y^2/b^2 <= 1-(A/b)^2.
    x in [L/2-a sqrt(1-(A/b)^2), L/2+a sqrt(1-(A/b)^2)]
    |y| <= b sqrt(1-(A/b)^2).

These marginal coordinate bounds are not independently attainable at every combination; the ellipse inequality is the joint restriction. The spatial peak coordinate x is not necessarily normalized curve progression q*; no universal eccentricity formula is inferred. Backtracking is not prohibited by the envelope. Apply the original Delta sign and half-space requirements separately. The envelope is a necessary pointwise constraint; it does not establish that an entire candidate curve is admissible or meets all tangents, length and shape constraints.

Example L=1, C_len=0.8, ell=1.25, a=0.625, b=0.375. If A=0.3, x in [0.125,0.875] and |y|<=0.225. These are coordinates in the inherited chord-aligned frame, not world axes. For this example the chord-normal cross-section (y=0) is the ellipse centered at (0.5,0) with semiaxes 0.625 and 0.375. Its line z=0.3 intersects at x=0.125 and 0.875. The reference plane intersects this section along the chord.

## 3. Adding an independently known intermediate attachment/point

If M is independently known to lie on the same continuous curve, its two partial arc lengths sum to ell. Without knowing their allocation, a point P before M must satisfy

    ||P-S||+||P-M|| <= ell-||M-E||,

and a point after M must satisfy

    ||P-M||+||P-E|| <= ell-||S-M||.

Use the union of the two envelopes if the order is unknown, not their intersection. If order and independent partial lengths are known, use the appropriate tighter envelope. Each is contained in the original envelope by the triangle inequality. These refined ellipsoids need not have their foci in the origin plane; retain the same inherited normal when evaluating their Delta limits. For a nondegenerate ellipsoid with focal direction u_i, semiaxes a_i,b_i, center m_i, and origin-plane normal n0, its largest absolute normal coordinate relative to S is

    |(m_i-S) dot n0| + sqrt(a_i^2 (u_i dot n0)^2 + b_i^2 (1-(u_i dot n0)^2)).

This is the support function of the ellipsoid in the two signed normal directions. If the foci coincide or the budget degenerates, handle the resulting ball or segment separately. An anchor inferred from the same assumed curve is not independent evidence.

Example above with M=(0.4,0,0.22): segment budgets 0.6109381876531818 and 0.793491511579467. The refined union limits maximum absolute normal excursion to 0.36962895589122347, versus 0.375 originally. On a 500x250 equal-area center grid of the positive-normal chord cross-section, 98,182 points were in the original region and 91,349 in the refined union: 6.96% fewer sampled cells. This is an illustrative planar-section area estimate, not a 3D volume, probability, or general improvement guarantee.

## 4. Executed synthetic numerical checks

2,000 dimensionless polylines, with five random positive-height interior vertices and exact endpoints, exact lengths and a known interior vertex selected as M. Seed 0x51454e56 (Mulberry32). These are test fixtures for bounding geometry, not necessarily admissible smooth single-extremum Delta arcs.

- 60,000 global ellipsoid checks.
- 60,000 order-aware split-envelope checks.
- 60,000 normal-height cross-section checks.
- 2,000 anchor-aware normal-bound checks.
- 2,000 checks that the refined normal bound does not exceed the original.
- Total: 184,000 repeated assertions passed. Tolerance 1e-10. The refined normal bound was strictly smaller by more than 1e-9 in all 2,000 generated fixtures. Mean ratio of refined to original upper bound: 0.9543235555693662 (4.57% mean reduction in this chosen fixture distribution). No positive global ellipsoid inequality residual was observed.

This does not imply a universal reduction of this magnitude. The bounds are necessary consequences of known lengths and anchor membership, not statistical inference about a physical particle. No empirical measurements or general Q-coherence calibration were performed.

## 5. Reproduction

The following JavaScript was executed in the research session. Standalone execution and live Pages deployment were not independently verified.

```js
function exercise(){
 const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),sub=(a,b)=>a.map((x,i)=>x-b[i]),add=(a,b)=>a.map((x,i)=>x+b[i]),scale=(a,k)=>a.map(x=>x*k),dist=(a,b)=>Math.hypot(...sub(a,b));
 function rng(seed){let a=seed>>>0;return ()=>{a=(a+0x6D2B79F5)>>>0;let t=a;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return ((t^(t>>>14))>>>0)/4294967296}}
 const r=rng(0x51454e56),counts={},eps=1e-10;
 function check(k,v){if(!v)throw Error(k);counts[k]=(counts[k]||0)+1}
 function quad(P,S,E,ell){const L=dist(S,E),u=scale(sub(E,S),1/L),D=sub(P,scale(add(S,E),.5)),x=dot(D,u),rho2=Math.max(0,dot(D,D)-x*x),a2=ell*ell/4,b2=(ell-L)*(ell+L)/4;return x*x/a2+rho2/b2}
 function member(P,S,E,ell){return dist(S,P)+dist(P,E)<=ell+eps}
 function heightBound(S,E,ell,n){const L=dist(S,E),u=scale(sub(E,S),1/L),uz=dot(u,n),a=ell/2,b2=Math.max(0,(ell-L)*(ell+L)/4),mid=scale(add(S,E),.5),center=dot(mid,n),radius=Math.sqrt(a*a*uz*uz+b2*(1-uz*uz));return Math.abs(center)+radius}
 let ratio=0,tighter=0,maxResidual=0;
 for(let i=0;i<2000;i++){
  const L=.5+1.5*r(),S=[0,0,0],E=[L,0,0],n=[0,0,1],p=[S,...Array.from({length:5},(_,j)=>[L*(j+1)/6,L*(r()-.5),L*(.02+.98*r())]),E];
  const ell=p.slice(1).reduce((s,P,j)=>s+dist(P,p[j]),0),a=ell/2,b=Math.sqrt((ell-L)*(ell+L))/2,idx=1+Math.floor(5*r()),M=p[idx],left=ell-dist(M,E),right=ell-dist(S,M);
  const A=Math.max(...p.map(P=>P[2])),U=Math.max(heightBound(S,M,left,n),heightBound(M,E,right,n));
  check("anchor-aware normal bound",A<=U+eps);check("refined bound no larger",U<=b+eps);
  ratio+=U/b/2000;tighter+=+(U<b-1e-9);
  for(let j=0;j<p.length-1;j++)for(const t of [0,.25,.5,.75,1]){
   const P=add(scale(p[j],1-t),scale(p[j+1],t)),q=quad(P,S,E,ell);
   maxResidual=Math.max(maxResidual,q-1);
   check("global ellipsoid",q<=1+eps);
   check("split envelope",j<idx?member(P,S,M,left):member(P,M,E,right));
   const z=P[2],h=1-(z/b)**2;
   check("origin-plane peak slice",h>=-eps&&((P[0]-L/2)/a)**2+(P[1]/b)**2<=h+eps);
  }
 }
 const L=1,S=[0,0,0],E=[1,0,0],ell=1.25,C=L/ell,a=ell/2,b=Math.sqrt(ell*ell-L*L)/2,A=.3,M=[.4,0,.22],left=ell-dist(M,E),right=ell-dist(S,M),n=[0,0,1];
 const h=Math.sqrt(1-(A/b)**2),U=Math.max(heightBound(S,M,left,n),heightBound(M,E,right,n));
 let global=0,refined=0;
 for(let ix=0;ix<500;ix++)for(let iz=0;iz<250;iz++){
  const P=[.5-a+2*a*(ix+.5)/500,0,b*(iz+.5)/250];
  if(member(P,S,E,ell)){global++;if(member(P,S,M,left)||member(P,M,E,right))refined++}
 }
 return {seed:"0x51454e56",fixtures:2000,counts,total:Object.values(counts).reduce((s,x)=>s+x,0),maxResidual,meanRefinedUpperRatio:ratio,tighter,example:{C,L,ell,a,b,A,peakX:[.5-a*h,.5+a*h],peakAbsY:b*h,M,left,right,anchorUpper:U,sectionGrid:{global,refined,fraction:refined/global}}};
}
console.log(JSON.stringify(exercise(),null,2));
```

## 6. Research continuation

Next: use the inherited plane and independent geometric constraints to restrict B, eccentricity and admissible shapes. Length constraints alone cannot generally identify local tangents; finite direction changes may occupy arbitrarily short intervals unless additional shape regularity/curvature constraints are supplied. Define the prime-distance coordinate and its units before mapping support restrictions to prime ranges. Preserve intersecting/partially excluded ranges and uncertainty. Compare prime-indexed representation against matched nonprime alternatives; geometric exclusion itself is not evidence of prime-specific probability behavior. Critical Delta remains a separate proposed referential adequacy criterion. No previous records are overwritten.
