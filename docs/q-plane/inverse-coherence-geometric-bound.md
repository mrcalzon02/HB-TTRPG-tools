# Q-Plane — inverse coherence: exact geometric exclusion bound

Recorded 2026-12-05/06 Alaska research session. Continuation of the owner's proposal to let coherence constrain Maximum Delta. [Previous numerical exercise](exercise-v0.3.md) · [v0.3 research](research-continuation-v0.3.md).

Status: a mathematical inequality derived from established Euclidean geometry and restricted synthetic numerical exercises. Not a new physical law or a validated particle model. The path-directness descriptor and synthetic fixture choices are proposed research conventions, not owner-adopted definitions of quantum or intrinsic Q-coherence.

## 1. Definition and proof

Let r be a continuous rectifiable spatial curve connecting distinct attachments S and E on a declared plane. Let L=||E−S||>0, ell its arc length, A=max distance from the reference plane. Define a separate path-directness descriptor C_len=L/ell, in (0,1]. If ell is independently known or bounded, C_len can constrain A; it is not the unresolved general C_Delta or phase/proximity/environmental coherence.

For any point P on the curve, choose coordinates S=(0,0,0), E=(L,0,0), P=(x,y,z), and rho=sqrt(y²+z²), the distance to the infinite chord line. The subcurve length is at least the corresponding straight segment length, so

    ell >= sqrt(x²+rho²)+sqrt((L−x)²+rho²)
        >= sqrt(L²+4rho²).

The second inequality is the Euclidean triangle inequality applied to (x,rho) and (L−x,rho). It holds even when x is outside the chord segment. Since |z|<=rho, taking maxima yields

    A <= max rho <= U = (1/2)sqrt((ell−L)(ell+L))
    U/L = (1/2)sqrt(C_len^(-2)−1).

The bound is sharp for a symmetric two-segment tent with midpoint normal excursion A and no lateral excursion. Smooth curves can approach this limiting geometry; the equality tent itself has a corner and is not a regular smooth Delta arc. Thus U is generally a bound, not the actual A. L=0 is outside the definition. C_len=1 implies a straight non-backtracking segment and zero excursion, incompatible with the nonzero same-family Delta requirement. C_len approaching zero yields an unbounded normalized upper limit. This result bounds Euclidean displacement, not phase, statistical variance, time, physical momentum or Critical Delta.

If an independently obtained length interval is [ell_lo,ell_hi] and L is exact, the conservative upper limit is U(L,ell_hi); an interval entirely below L is incompatible. A point estimate can produce invalid or under-covering bounds. If L is also uncertain, propagate the joint admissible intervals rather than fixing L silently. A length estimate produced from the same assumed curve cannot serve as independent evidence.

## 2. Executed numerical exercises

Seed 0x51434c31 (Mulberry32), 1000 cases per family, exact polyline length and vertex maxima, relative measurement error uniform in [-0.02,0.02]. The conservative measurement upper bound uses ell_measured/(1−0.02), valid only under that assumed error bound. The polylines are abstract bounding-test fixtures, not assertions that all are admissible single-extremum smooth Q-arcs. The multi-segment group can have multiple extrema.

| Family | Cases | Exact coverage | Noisy plug-in coverage | Uncertainty-aware coverage | Mean exact U/A |
|---|---:|---:|---:|---:|---:|
| Symmetric tent | 1000 | 100% | 50.1% | 100% | 1.0000 |
| Tilted tent | 1000 | 100% | 93.9% | 100% | 2.3336 |
| Offset tent | 1000 | 100% | 77.3% | 100% | 1.0459 |
| Multi-segment 3D | 1000 | 100% | 100% | 100% | 2.8583 |

Invalid noisy plug-in estimates (length below chord): 5, 6, 4, 0 respectively; counted as noncoverage. All exact and uncertainty-aware bounds covered the known maximum. Mean conservative U/A: 1.06615, 2.47925, 1.09430, 2.92322. Tightness varies substantially, so coverage alone does not demonstrate useful precision. The geometry inequality is proved above; these checks are illustrative numerical verification.

## 3. Smooth same-coherence counterexample

For q in [0,1], L=1, R=0.8, rotation phi in (0,pi/2], use

    r(q) = (L q, R cos(phi) sin²(pi q), R sin(phi) sin²(pi q)).

This is regular, injective, non-crossing and has one normal-height maximum. All rotations have identical endpoints, entry/return tangent vectors (L,0,0), peak heading B=0, peak parameter q*=1/2 and speed sqrt(L²+(R pi sin(2 pi q))²), hence identical length and C_len. This is a generalized smooth family with zero normal endpoint slopes, not the original nonzero-slope eccentric sine family. Although represented in three dimensions, each member individually lies in a plane rotated around the chord; this is not a torsion example.

Numerical Simpson integration (2048 and 4096 subdivisions) gives ell=1.9518987800728127, C_len=0.5123216481352053, U=0.8381391363684394 for all seven tested rotations.

| Rotation degrees | True A |
|---:|---:|
| 5 | 0.0697245942 |
| 15 | 0.2070552361 |
| 30 | 0.4000000000 |
| 45 | 0.5656854249 |
| 60 | 0.6928203230 |
| 75 | 0.7727406610 |
| 90 | 0.8000000000 |

Thus C_len, both endpoint tangents and B do not uniquely identify normal Maximum Delta. The maximum transverse distance to the chord remains R. Keep normal displacement, transverse excursion and spatial orientation distinct. If the reference plane itself rotates with the candidate, the definition changes; this experiment fixes the original plane.

## 4. Prime probability exclusion and next research criteria

A known upper bound on A can restrict prime-indexed ranges only after the prime range coordinate and dimensional mapping have been defined. For example, if a declared dimensionless coordinate is R_A=A/L and boundaries are ordered b_n, any interval with lower boundary strictly above U/L is geometrically incompatible; a bin straddling the bound is only partially excluded, not uniformly zero. Retain boundary points according to the declared interval convention. This is a support restriction, not a probability distribution or a proof that primes improve inference. Conditioning a prior measure on an admissible set requires an explicit probability model and nonzero remaining mass. Do not double-count evidence or normalize away unresolved tail mass.

At illustrative numeric coherence 0.22, the path-directness bound is U/L=2.21704516. The prior rational and exponential trial inverse laws yield 1.88293774 and 1.23049898 respectively, but these are not interchangeable values because they define different descriptors. The geometric bound is exact under the stated length definition; the trial laws remain uncalibrated.

Next: define independent sources or justified constraints for path length and angular/shape observations in abstract inference; compare how combined independent bounds narrow the admissible family; test frame covariance, omitted shapes, degenerate cases, interval uncertainty and tightness. Derive or bound B from entry and full geometry. Do not claim general C_Delta inversion, a physical transition criterion, or prime-specific advantage.

## 5. Reproduction

Executed 14,020 individual assertions: 4000 normal bounds, 4000 transverse bounds, 1000 sharp equality, 1000 tilted transverse equality, 4000 bounded measurement error checks, 7 quadrature convergence, 7 smooth bounds, 6 equal-length rotation checks. This is restricted mathematical testing, not independent empirical experiments. Code below reproduces the exercise; standalone execution has not been independently verified.

```js
function experiment(){
 function rng(seed){let a=seed>>>0;return ()=>{a=(a+0x6D2B79F5)>>>0;let t=a;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return ((t^(t>>>14))>>>0)/4294967296}}
 const random=rng(0x51434c31), n=1000, eps=.02, counts={};
 function check(k,v){if(!v)throw Error(k);counts[k]=(counts[k]||0)+1}
 const bound=(L,len)=>L>0&&len>=L?.5*Math.sqrt((len-L)*(len+L)):null;
 const dist=(a,b)=>Math.hypot(...a.map((x,i)=>x-b[i]));
 const pathLength=p=>p.slice(1).reduce((s,v,i)=>s+dist(v,p[i]),0);
 const cases={};
 for(const type of ["symmetricTent","tiltedTent","offsetTent","multiSegment3D"]){
  let exactCover=0,plugCover=0,robustCover=0,meanRatio=0,meanRobustRatio=0,invalidPlug=0,maxViolation=0;
  for(let i=0;i<n;i++){
   const L=.5+1.5*random(), R=L*(.05+1.95*random()), angle=.05+(Math.PI/2-.05)*random(), x=.05+.9*random();
   let p;
   if(type==="symmetricTent")p=[[0,0,0],[L/2,0,R],[L,0,0]];
   if(type==="tiltedTent")p=[[0,0,0],[L/2,R*Math.cos(angle),R*Math.sin(angle)],[L,0,0]];
   if(type==="offsetTent")p=[[0,0,0],[L*x,0,R],[L,0,0]];
   if(type==="multiSegment3D")p=[[0,0,0],...Array.from({length:5},(_,j)=>[L*(j+1)/6,L*(random()-.5),R*(.1+.9*random())]),[L,0,0]];
   const A=Math.max(...p.map(v=>Math.abs(v[2]))),rho=Math.max(...p.map(v=>Math.hypot(v[1],v[2]))),ell=pathLength(p),U=bound(L,ell);
   const noise=eps*(2*random()-1),measured=ell*(1+noise),plug=bound(L,measured),robust=bound(L,measured/(1-eps)),tol=1e-11*Math.max(1,L,ell);
   const ok=A<=U+tol;
   exactCover+=+ok;check("exact normal bound",ok);check("exact transverse bound",rho<=U+tol);
   if(type==="symmetricTent")check("sharp equality",Math.abs(A-U)<=tol);
   if(type==="tiltedTent")check("tilted equality for transverse excursion",Math.abs(rho-U)<=tol);
   if(plug===null)invalidPlug++;
   else plugCover+=+(A<=plug+tol);
   const rob=robust!==null&&A<=robust+tol;robustCover+=+rob;check("bounded measurement error coverage",rob);
   meanRatio+=U/A/n;meanRobustRatio+=robust/A/n;maxViolation=Math.max(maxViolation,A-U);
  }
  cases[type]={n,exactCoverage:exactCover/n,naiveCoverage:plugCover/n,robustCoverage:robustCover/n,invalidNaive:invalidPlug,meanUpperToTrue:meanRatio,meanRobustUpperToTrue:meanRobustRatio,maxViolation};
 }
 function simpson(fn,N=2048){let s=fn(0)+fn(1);for(let i=1;i<N;i++)s+=(i%2?4:2)*fn(i/N);return s/(3*N)}
 const smooth=[];
 const L=1,R=.8;
 for(const degrees of [5,15,30,45,60,75,90]){
  const p=degrees*Math.PI/180;
  const speed=q=>Math.hypot(L,R*Math.cos(p)*Math.PI*Math.sin(2*Math.PI*q),R*Math.sin(p)*Math.PI*Math.sin(2*Math.PI*q));
  const ell=simpson(speed),A=R*Math.sin(p),U=bound(L,ell);
  const fine=simpson(speed,4096);
  check("smooth quadrature convergence",Math.abs(ell-fine)<1e-10);
  check("smooth family bound",A<=U+1e-10);
  if(smooth.length)check("same length under chord rotation",Math.abs(ell-smooth[0].length)<1e-10);
  smooth.push({rotationDeg:degrees,A,length:ell,coherence:L/ell,upper:U,entryHeading:0,returnHeading:0,B:0});
 }
 const C=.22;
 const comparison={coherenceInput:C,pathCoherenceUpper:.5*Math.sqrt(1/C**2-1),rationalTrial:Math.sqrt((1-C)/C),exponentialTrial:Math.sqrt(-Math.log(C))};
 return {seed:"0x51434c31",boundedRelativeLengthError:eps,cases,smooth,comparison,counts,totalAssertions:Object.values(counts).reduce((a,b)=>a+b,0)};
}
console.log(JSON.stringify(experiment(),null,2));
```
