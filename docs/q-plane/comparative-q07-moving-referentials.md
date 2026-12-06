# Q07 — moving referentials, numerical conditioning and shared uncertainty

Research continuation, 2026-12-06 Alaska. Base revision 6c04280ea8bf3392f1ccfdc9a95dfe25f9ff6b6a. [Comparative register](comparative-mathematics-research-register.md) · [Prior moving reference-frame research](moving-reference-frames-and-quantum-observation.md) · [Q06 oriented directional arithmetic](comparative-q06-directional-arithmetic.md) · [Originating traversal plane](origin-traversal-plane-correction.md).

Status: exact conventional rigid-coordinate identities, synthetic floating-point conditioning comparisons, and abstract uncertainty propagation. No physical particle motion, radiation-lattice interaction, material calculation, force law, or physical validation. All coordinates and scales in these fixtures are dimensionless. Preserve original attachment identity, traversal plane, Delta, Strange Entry, prime progression, and observation provenance.

## 1. Common rigid coordinate transformations

For a proper orthogonal matrix R and origin O, T(x)=O+Rx. Composition (R_A,O_A) o (R_B,O_B)=(R_A R_B,O_A+R_A O_B); inverse=(R^T,-R^T O). These are the ordinary rigid transformation group SE(3). The Q representation may retain an originating frame, its time/epoch convention, transform lineage and relation identity. It does not replace SE(3) or establish a new law of motion. The prior moving-frame record distinguishes dynamic frame acceleration and gravity from common coordinate re-expression. This exercise is on corresponding abstract coordinate events, not dynamical or quantum trajectories.

For two coordinates a,b in a common frame,

    T(b)-T(a) = R(b-a).

For an oriented reference plane through a point a with normal n, the signed plane-relative offset (b-a) dot n equals [T(b)-T(a)] dot (Rn). A different physical plane is not a common re-expression. A point and a direction do not determine an entire plane. For references measured at different times, transformations must be defined at corresponding events; cancellation cannot be assumed between unequal origins or incompatible states.

Executed 1500 randomized proper rotations, translations of moderate magnitude and abstract vectors. Verified composition, inverse, associativity, separation and signed-plane invariance.

## 2. Floating-point loss under large common translations

In binary64, the spacing of representable numbers grows with magnitude. Forming rounded global coordinates before subtraction can discard a small relative difference. Subtracting local values first, then rotating the difference, avoids common-origin cancellation. Ordinary local-coordinate methods implement the same calculation. There is no Q-specific numerical superiority over them.

Benchmark: 2000 independent fixtures per origin scale, seed 0x51463037 (Mulberry32). Local positions and nonzero displacements are exact dyadic fractions, local position components in [-10,10], displacement components integer multiples of 1/1024 from -8/1024 to 8/1024. Random proper rotation via Rodrigues; each global origin component has random sign and magnitude in [s,2s). The ideal relative result is defined algebraically as R*d using the same represented rotation; this is not an independently arbitrary-precision rotation benchmark. Compare (i) rounded global positions then subtraction; (ii) rotate local positions separately then subtract, without global translation; (iii) retain local source coordinates and rotate their difference. Relative vector error is ||computed-reference||/||reference||. Plane error normalized by ||d||. Complete collapse means computed global relative vector exactly zero despite nonzero input separation.

| Origin scale s | Global-first relative RMSE | Rotate local separately RMSE | Local difference first RMSE | Global signed-plane normalized RMSE | Collapsed vectors /2000 |
|---:|---:|---:|---:|---:|---:|
| 1.00000e+0 | 0.000% | 1.73021e-13 | 0.00000e+0 | 1.01439e-13 | 0 |
| 1.00000e+6 | 0.000% | 1.68768e-13 | 0.00000e+0 | 1.51629e-8 | 0 |
| 1.00000e+9 | 0.003% | 1.65866e-13 | 0.00000e+0 | 1.58071e-5 | 0 |
| 1.00000e+12 | 2.786% | 1.82277e-13 | 0.00000e+0 | 1.59571e-2 | 0 |
| 1.00000e+15 | 773.643% | 1.71400e-13 | 0.00000e+0 | 4.02539e+0 | 1891 |
| 1.00000e+18 | 100.000% | 1.71070e-13 | 0.00000e+0 | 5.83759e-1 | 2000 |

Local-first matches the declared reference by construction on exactly representable local differences. A local-first algorithm cannot recover a difference already lost in rounded global coordinates. If the local values themselves are large relative to their difference, appropriate rescaling, split-origin representations or increased precision may still be required. This is a controlled numerical cancellation test, not a claim that the corresponding scales are astronomical or atomic distances. No runtime or RAM measurement.

## 3. Shared reference uncertainty

For compatible paired random vectors X,Y in a common basis,

    Cov(Y-X) = Cov(Y)+Cov(X)-Cov(Y,X)-Cov(X,Y).

If X=A+C+e_X, Y=B+C+e_Y, with common additive reference error C and independent zero-mean local errors e_X,e_Y, the common error cancels exactly in their difference. This depends on the same shared perturbation acting on both observations. Independent marginals alone cannot supply the cross-covariance. The identity is standard uncertainty propagation; it is not an interaction law.

Synthetic scalar observation errors: e_X,e_Y independent Gaussian SD 0.2; common independent Gaussian C with SD 0,0.5,2,10. Each regime has 40000 paired draws. True relative error SD sqrt(2)*0.2; incorrectly treating marginal errors as independent gives SD sqrt(2*(0.2²+sigma_C²)). Compare nominal 95% two-sided Gaussian intervals (half-width 1.95996398454 SD) and observed empirical coverage of zero-centered difference errors. These are known-generator covariance values, not fitted from data. Independent assumption is deliberately misspecified, not a strong alternative using the same covariance information. A conventional covariance-aware method is identical to the proposed Q descriptor.

| Common SD | Observed relative RMS | Covariance-aware half-width | Independent-marginal half-width | Covariance-aware coverage | Independent-marginal coverage |
|---:|---:|---:|---:|---:|---:|
| 0 | 0.28377 | 0.55436 | 0.55436 | 95.010% | 95.010% |
| 0.5 | 0.28242 | 0.55436 | 1.49266 | 94.975% | 100.000% |
| 2 | 0.28391 | 0.55436 | 5.57126 | 94.837% | 100.000% |
| 10 | 0.28366 | 0.55436 | 27.72362 | 94.918% | 100.000% |

The larger interval can be overconservative. Ignoring shared covariance may alternatively underestimate uncertainty when errors are negatively correlated. Same-reference provenance is useful because it preserves which uncertainty is shared, rather than assigning independent uncertainty after each conversion.

## 4. Uncertain orientation is nonlinear

Common translation cancels in a relative vector, but uncertainty in rotation can remain when expressing that vector in a fixed external frame. A common rotation of both an inherited plane and its relative vector preserves their signed offset exactly. Do not treat this as removal of orientation uncertainty relative to an independently fixed external axis.

Abstract planar example: unit vector d=(1,0) rotated by theta~Normal(0,s²) radians, so Z=(cos theta,sin theta). The Gaussian characteristic function E[exp(i k theta)]=exp(-k²s²/2) gives

    E[Z]=(exp(-s²/2),0)
    Var(Z_x)=(1-exp(-s²))²/2
    Var(Z_y)=(1-exp(-2s²))/2
    Cov(Z_x,Z_y)=0.

The mean vector may have norm less than one even though each realization is unit length. First-order linear uncertainty propagation predicts mean (1,0), radial variance zero, tangent variance s². This is a small-noise approximation; the exact moments do not require it. Covariance does not specify the full directional distribution.

Executed 100000 Gaussian orientation draws per regime. Compare exact moments, observed sample moments and conventional first-order approximation. All quantities are abstract direction coordinates, not a physical angle-error model.

| Angle SD rad | Exact mean x | Sample mean x | Exact radial variance | Sample radial variance | Exact tangent variance | Sample tangent variance | Linear tangent variance |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.01 | 0.9999500 | 0.9999501 | 4.99950e-9 | 4.93235e-9 | 0.0001000 | 0.0000998 | 0.0001000 |
| 0.1 | 0.9950125 | 0.9950074 | 4.95029e-5 | 4.96400e-5 | 0.0099007 | 0.0099104 | 0.0100000 |
| 0.5 | 0.8824969 | 0.8823417 | 2.44645e-2 | 2.45952e-2 | 0.1967347 | 0.1968698 | 0.2500000 |
| 1 | 0.6065307 | 0.6045353 | 1.99788e-1 | 2.00353e-1 | 0.4323324 | 0.4341833 | 1.0000000 |

At angle SD 1 rad, linear tangent variance overestimation is 131.304%; it also omits the nonzero radial variance and mean contraction. The exact formulas are conventional statistical geometry, not a universal Q coherence law. Other angle distributions, correlated pose variables and three-dimensional nonlinear transformations require appropriate uncertainty models.

## 5. Q07 findings and proposed record

Keep the original local observations and frame identity, transform chain, units and epoch, shared-error provenance, uncertainty/covariance model and actual inherited traversal plane. Distinguish passive coordinate change from a change of state and retain unresolved frame information. Use conventional rigid transformation methods; choose local-first subtraction, stable precision and joint uncertainty propagation where justified. Do not assume all shared errors cancel: direction, time, rotation, unequal transformations and non-common errors matter. The original physical Critical Delta, prime probability law and full branch arithmetic are unchanged and unvalidated.

Comparative verdict: Q provenance gives a useful design requirement, but local-coordinate arithmetic, SE(3), covariance propagation and nonlinear moments already provide these capabilities. No unique Q or prime advantage established. No external or physical application validated, no actual RAM/runtime comparison. Q08 next: prime probability and exclusion with matched irregular nonprime controls and equal representation budgets, on generic abstract distributions.

## 6. Verification and reproduction

603,500 repeated numerical assertions passed. Many are per-sample identities rather than independent experiments. Numerical results are descriptive; coverage estimates are not confidence intervals for every possible generator. The scales, distributions, precision and test budgets are provisional choices. Standalone execution and live website deployment not independently verified.

| Check | Count | Maximum numerical residual |
|---|---:|---:|
| rigid composition agrees with nested application | 1500 | 5.0242958677880805e-15 |
| rigid associativity | 1500 | 7.993605777301127e-15 |
| rigid inverse | 1500 | 3.9968028886505635e-15 |
| shared rigid transform preserves separation | 1500 | 2.220446049250313e-15 |
| inherited plane signed offset invariant | 1500 | 2.4424906541753444e-15 |
| dyadic difference exact | 12000 | 0 |
| source preserved local transform exact against declared reference | 12000 | 0 |
| local inherited plane offset | 12000 | 1.5612511283791264e-17 |
| shared translation noise cancels | 160000 | 6.5503158452884236e-15 |
| rotated direction remains unit | 400000 | 2.220446049250313e-16 |

```js
function exercise(){
 const pi=Math.PI,sum=a=>a.reduce((s,x)=>s+x,0),dot=(a,b)=>sum(a.map((x,i)=>x*b[i])),add=(a,b)=>a.map((x,i)=>x+b[i]),sub=(a,b)=>a.map((x,i)=>x-b[i]),mul=(a,k)=>a.map(x=>x*k),norm=a=>Math.hypot(...a),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],T=A=>A[0].map((_,i)=>A.map(r=>r[i])),mv=(A,x)=>A.map(r=>dot(r,x)),mm=(A,B)=>A.map(r=>T(B).map(c=>dot(r,c))),I=[[1,0,0],[0,1,0],[0,0,1]];
 const counts={},errors={};function check(k,e,t=1e-10){if(!Number.isFinite(e)||e>t)throw Error(k+": "+e);counts[k]=(counts[k]||0)+1;errors[k]=Math.max(errors[k]||0,e)}
 let seed=0x51463037;function rand(){seed=(seed+0x6D2B79F5)>>>0;let t=seed;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}
 const normal=()=>Math.sqrt(-2*Math.log(Math.max(rand(),1e-15)))*Math.cos(2*pi*rand()),vec=()=>Array.from({length:3},()=>2*rand()-1),unit=a=>mul(a,1/norm(a));
 function rotate(v,n,t){return add(add(mul(v,Math.cos(t)),mul(cross(n,v),Math.sin(t))),mul(n,dot(n,v)*(1-Math.cos(t))))}
 const rotation=()=>{const n=unit(vec()),t=2*pi*rand();return T(I.map(v=>rotate(v,n,t)))};
 // Standard proper rigid transforms with moderate offsets.
 const compose=(a,b)=>({R:mm(a.R,b.R),o:add(a.o,mv(a.R,b.o))}),apply=(a,v)=>add(a.o,mv(a.R,v)),inverse=a=>({R:T(a.R),o:mul(mv(T(a.R),a.o),-1)}),rigid=()=>({R:rotation(),o:mul(vec(),10)});
 for(let i=0;i<1500;i++){
  const A=rigid(),B=rigid(),C=rigid(),x=vec(),y=vec(),n=unit(vec()),l=compose(compose(A,B),C),r=compose(A,compose(B,C));
  check("rigid composition agrees with nested application",norm(sub(apply(compose(A,B),x),apply(A,apply(B,x)))));
  check("rigid associativity",norm(sub(apply(l,x),apply(r,x))));
  check("rigid inverse",norm(sub(apply(inverse(A),apply(A,x)),x)));
  check("shared rigid transform preserves separation",Math.abs(norm(sub(apply(A,x),apply(A,y)))-norm(sub(x,y))));
  check("inherited plane signed offset invariant",Math.abs(dot(sub(apply(A,x),apply(A,y)),mv(A.R,n))-dot(sub(x,y),n)));
 }
 // Exact local dyadic inputs, generic proper rotation, large common origin. Algebraic reference result R*d.
 const scaleRows=[],scales=[1,1e6,1e9,1e12,1e15,1e18],N=2000;
 for(const s of scales){
  let sq=0,localSq=0,separateSq=0,planeSq=0,collapse=0,max=0;
  for(let i=0;i<N;i++){
   const a=Array.from({length:3},()=>Math.floor(20481*rand())/1024-10),d=Array.from({length:3},()=>Math.floor(17*rand()-8)/1024);
   if(norm(d)===0){i--;continue}
   const b=add(a,d),R=rotation(),o=Array.from({length:3},()=>s*(rand()<.5?-1:1)*(1+rand())),ref=mv(R,d),normRef=norm(ref),A=add(o,mv(R,a)),B=add(o,mv(R,b)),global=sub(B,A),local=mv(R,sub(b,a)),separate=sub(mv(R,b),mv(R,a)),e=norm(sub(global,ref))/normRef,l=norm(sub(local,ref))/normRef,c=norm(sub(separate,ref))/normRef,n=unit(vec()),delta=dot(d,n),globalDelta=dot(global,mv(R,n));
   sq+=e*e;localSq+=l*l;separateSq+=c*c;planeSq+=((globalDelta-delta)/norm(d))**2;collapse+=+(norm(global)===0);max=Math.max(max,e);
   check("dyadic difference exact",norm(sub(sub(b,a),d)),0);
   check("source preserved local transform exact against declared reference",l,1e-12);
   check("local inherited plane offset",Math.abs(dot(local,mv(R,n))-delta),1e-12);
  }
  scaleRows.push({originMagnitude:s,fixtures:N,globalRelativeRMSE:Math.sqrt(sq/N),anchoredRelativeRMSE:Math.sqrt(localSq/N),localRotateThenSubtractRMSE:Math.sqrt(separateSq/N),globalPlaneErrorNormalizedRMSE:Math.sqrt(planeSq/N),collapse,maxRelativeError:max});
 }
 // Covariance comparison: same shared additive reference perturbation for both measurements.
 const noiseRows=[],M=40000,sigma=.2,relativeSigma=Math.sqrt(2)*sigma;
 for(const sharedSigma of [0,.5,2,10]){
  let sq=0,coverCorrect=0,coverIndependent=0,coverSharedOmitted=0,sxy=0,sx=0,sy=0,sxx=0,syy=0;
  const independentSigma=Math.sqrt(2*(sigma*sigma+sharedSigma*sharedSigma));
  for(let i=0;i<M;i++){
   const common=sharedSigma*normal(),ex=sigma*normal(),ey=sigma*normal(),x=common+ex,y=common+ey,e=y-x;
   check("shared translation noise cancels",Math.abs(e-(ey-ex)),1e-12);
   sq+=e*e;sx+=x;sy+=y;sxx+=x*x;syy+=y*y;sxy+=x*y;
   coverCorrect+=+(Math.abs(e)<=1.95996398454*relativeSigma);coverIndependent+=+(Math.abs(e)<=1.95996398454*independentSigma);
  }
  const varX=sxx/M-(sx/M)**2,varY=syy/M-(sy/M)**2,cov=sxy/M-(sx/M)*(sy/M);
  noiseRows.push({sharedSigma,relativeRMS:Math.sqrt(sq/M),correctSigma:relativeSigma,independentSigma,correctCoverage:coverCorrect/M,independentCoverage:coverIndependent/M,correctHalfWidth:1.95996398454*relativeSigma,independentHalfWidth:1.95996398454*independentSigma,sampleCov:cov,sampleRelativeVariance:varX+varY-2*cov});
 }
 // Exact nonlinear rotation uncertainty moments for fixed unit x vector and Gaussian planar angle.
 const orientationRows=[],Mrot=100000;
 for(const s of [.01,.1,.5,1]){
  let sx=0,sy=0,sxx=0,syy=0,sxy=0;
  for(let i=0;i<Mrot;i++){const t=s*normal(),x=Math.cos(t),y=Math.sin(t);sx+=x;sy+=y;sxx+=x*x;syy+=y*y;sxy+=x*y;check("rotated direction remains unit",Math.abs(x*x+y*y-1))}
  const meanX=sx/Mrot,meanY=sy/Mrot,radialVar=sxx/Mrot-meanX*meanX,tangentVar=syy/Mrot-meanY*meanY;
  // Stable closed forms from E[cos(k theta)]=exp(-k²s²/2).
  const exactMean=Math.exp(-s*s/2),exactRadial=.5*(-Math.expm1(-s*s))**2,exactTangent=-.5*Math.expm1(-2*s*s);
  orientationRows.push({sigmaRad:s,meanX,meanY,radialVar,tangentVar,crossCov:sxy/Mrot-meanX*meanY,exactMean,exactRadial,exactTangent,linearMean:1,linearRadial:0,linearTangent:s*s,linearTangentRelativeOverestimate:(s*s-exactTangent)/exactTangent});
 }
 return {seed:"0x51463037",rigidFixtures:1500,scaleRows,noiseRows,noiseFixturesPerRegime:M,orientationRows,orientationFixturesPerRegime:Mrot,counts,errors,assertions:sum(Object.values(counts))};
}
console.log(JSON.stringify(exercise(),null,2));
```
