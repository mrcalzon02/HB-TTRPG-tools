# Q02 — comparative self-referential Delta reconstruction

Research continuation, December 2026 (Alaska). Base revision 2d8be01a196a85d5cebcaddfb38176fa611a954f. [Comparative register](comparative-mathematics-research-register.md) · [Original Delta geometry and B](research-continuation-v0.3.md) · [Originating traversal plane](origin-traversal-plane-correction.md) · [Curvature constraints](curvature-constrained-delta-interpolation.md).

Status: exact geometric counterexample, comparative synthetic normal-profile reconstruction, and held-out uncertainty calibration. No physical prediction, particle interaction, transport model, material parameterization, or physical validation. This restricted scalar experiment is not a complete self-referential spatial path model and cannot infer B or lateral geometry. Preserve the original inherited plane, signed Delta, attachment identity, progression, and Strange Entry definitions.

## 1. Research design

Compare the eccentric Q baseline z(q)=A sin(pi[q+e q(1-q)]) with cubic Hermite given identical zero endpoint heights and exact endpoint derivatives m0=pi A(1+e), m1=-pi A(1-e). Q inversion A=(m0-m1)/(2pi), e=(m0+m1)/(m0-m1). Cubic Hermite H(q)=q(1-q)[m0(1-q)-m1 q]. These are two different priors on the unobserved profile; neither is implied by boundary data alone.

A second matched-information comparison uses three interior observations at q=1/4,1/2,3/4 with independent Gaussian noise SD 0.03A, retaining exact endpoint derivatives. Standard clamped cubic spline S interpolates these observations and boundary conditions. QResidual adds a clamped cubic spline interpolating the differences between the same observations and Q, with zero endpoint residual heights and derivatives. Both have the same three measured interior values plus the same boundary data. They have different interpolation priors. Neither is a noise-regularized fit. The two models with interior observations must not be compared as equal-information competitors to the two boundary-only methods.

Synthetic A uniform [0.5,1.5), e uniform [-0.75,0.75), positive normal profiles only. Six families:
- eccentricSine: the Q generator.
- cubicHermite: the conventional cubic generator.
- broadNarrow: H/(1+k 4q(1-q)), k uniform [-0.55,1.5).
- localBump: H[1+b 4q(1-q) exp(-((q-center)/width)^2)], b in [0.8,2.2), center [0.2,0.8), width [0.05,0.13).
- twoLobes: H[1+c 4q(1-q) cos(4pi(q-0.25))], c in [0.6,0.85).
- hiddenOscillation: Q[1+s sin²(4pi q)], s in [0.2,2).

All retain the same endpoint slopes and nonnegative normal profile. Multiple maxima are permitted in adversarial families; the single-half-wave assumption is not imposed on truth. These families, sampling, noise, equal family weighting and comparison metrics are provisional experiment design choices, not a representative physical distribution. Normalization A comes from exact endpoint slopes, not necessarily true peak.

Seed 0x51443032, Mulberry32 and Box–Muller. 300 calibration and 500 separate test fixtures per family (1800 calibration, 3000 test). Each curve evaluated on a 257-point uniform grid. Reconstruction error uses the 252 interior grid locations excluding the three observed interior knots (same evaluation set for all models). Peak is the maximum absolute sampled value (not certified continuous maximum). Sign violations count any negative predicted grid point below -1e-10 A. Standard clamped spline equations implemented independently and checked by knot interpolation, boundary derivatives and cubic reproduction. No real runtime or RAM comparisons.

## 2. Reconstruction results

Normalized RMSE as percent of A (lower is better); report family scores, not just pooled averages.

| Family | Q boundary | Hermite boundary | Q + residual | Clamped spline |
|---|---:|---:|---:|---:|
| eccentricSine | 0.000% | 11.314% | 2.331% | 2.341% |
| cubicHermite | 11.179% | 0.000% | 2.375% | 2.366% |
| broadNarrow | 29.117% | 23.455% | 2.426% | 2.389% |
| localBump | 29.194% | 33.536% | 21.761% | 21.749% |
| twoLobes | 29.090% | 25.960% | 14.733% | 14.635% |
| hiddenOscillation | 50.614% | 58.930% | 50.673% | 50.726% |
| Equal-family pooled | 29.533% | 31.489% | 23.364% | 23.371% |

Sampled peak absolute error / A (mean; lower is better):

| Family | Q boundary | Hermite boundary | Q + residual | Clamped spline |
|---|---:|---:|---:|---:|
| eccentricSine | 0.000% | 18.306% | 2.214% | 2.212% |
| cubicHermite | 18.121% | 0.000% | 2.243% | 2.240% |
| broadNarrow | 41.467% | 31.660% | 2.158% | 2.160% |
| localBump | 67.865% | 84.511% | 39.880% | 39.883% |
| twoLobes | 15.465% | 33.087% | 6.180% | 6.190% |
| hiddenOscillation | 103.434% | 121.489% | 103.091% | 103.116% |
| Equal-family pooled | 41.059% | 48.175% | 25.961% | 25.967% |

Negative-side violations on 3,000 held-out profiles: Q: 0; Hermite: 0; QResidual: 0; Spline: 0. These are sampled violations only, not proof of global non-crossing. Exact in-family reconstruction for a model given its own generating assumptions is expected. Out-of-family results, especially the hidden oscillation, expose ambiguity. The added interior observations are useful only insofar as they observe the distinguishing modes. The residual spline is a conventional additive correction, not a new spline algorithm.

## 3. Exact non-identifiability

For a positive baseline z(q)=A sin(pi[q+e q(1-q)]), let z_c(q)=z(q)[1+c sin²(4pi q)] with c>=0. At 0,1/4,1/2,3/4,1 all factors equal one, and the endpoint derivatives are unchanged. The two curves share all stated exact positional observations and endpoint derivatives while z_c is nonnegative. At q=3/8, the multiplier is 1+c, with z(3/8)>0. Therefore the maximum is unbounded as c grows, absent additional restrictions. This exact counterexample holds for arbitrary finite c and ideal noiseless data. It does not satisfy a fixed curvature or path-length bound as c grows; those independent constraints can be informative. No inference about physical paths or impacts follows.

Illustrative A=1,e=0 sampled peak values (1025 grid points):

| c | Sampled peak |
|---:|---:|
| 0 | 1.000000 |
| 1 | 1.857022 |
| 3 | 3.708077 |
| 10 | 10.191212 |

This also provides an adversarial reconstruction family: interior observations alone do not resolve an unobserved mode if the mode vanishes at their locations. The test is for scalar normal profiles, not full spatial curves or peak heading B.

## 4. Empirical uncertainty coverage and distribution shift

For each method and family, calibrate absolute sampled-peak prediction errors divided by A using the split-conformal order statistic at rank ceil((n+1)*0.9) among n=300 calibration errors (half-width floored at 1e-10 for floating-point degeneracy). Predict an interval centered on the sampled predicted peak with that normalized half-width times A. Under exchangeability with the calibration family, this construction gives marginal coverage of at least 90% for the sampled-peak target, not a deterministic geometric bound or conditional guarantee per fixture. It assumes the family and A are known for choosing calibration; unknown-family deployment is unresolved.

Compare matched-family coverage to reusing only the eccentric-sine calibration on all other families. Family-specific calibration uses the same per-family sample budget for all methods. Results are empirical proportions on independent test fixtures, not exact probabilities; no confidence intervals for estimates computed.

| Family | Q matched | Q sine-only | Hermite matched | Hermite sine-only | QResidual matched | QResidual sine-only | Spline matched | Spline sine-only |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| eccentricSine | 100.000% | 100.000% | 90.200% | 90.200% | 91.600% | 91.600% | 91.600% | 91.600% |
| cubicHermite | 96.200% | 0.000% | 100.000% | 100.000% | 91.200% | 92.800% | 91.800% | 92.600% |
| broadNarrow | 94.200% | 0.000% | 87.200% | 30.400% | 91.200% | 92.400% | 91.200% | 91.800% |
| localBump | 92.600% | 0.000% | 91.000% | 8.800% | 87.400% | 15.600% | 87.400% | 15.400% |
| twoLobes | 87.800% | 0.000% | 89.000% | 7.000% | 91.600% | 34.000% | 91.600% | 33.600% |
| hiddenOscillation | 87.600% | 0.000% | 87.800% | 0.000% | 89.600% | 0.000% | 89.600% | 0.000% |

| Family | Q matched half-width / A | Hermite | QResidual | Spline |
|---|---:|---:|---:|---:|
| eccentricSine | 0.000% | 21.360% | 4.961% | 4.921% |
| cubicHermite | 21.431% | 0.000% | 4.709% | 4.723% |
| broadNarrow | 64.937% | 46.680% | 4.764% | 4.763% |
| localBump | 128.427% | 143.340% | 86.967% | 87.090% |
| twoLobes | 27.352% | 42.873% | 10.094% | 10.118% |
| hiddenOscillation | 175.414% | 192.996% | 176.801% | 176.915% |

The narrow sine-only intervals are not guaranteed on other families. A data-dependent choice of model or calibration family requires its own independent calibration protocol. Report sampled peak uncertainty, not exact continuous maximum. No claim of calibrated physical observations.

## 5. Q02 verdict and next work

Boundary-only Q and Hermite each exactly represent their own family. The equal-family mixture is a chosen synthetic benchmark, not evidence of universal superiority. Q plus residual and a conventional clamped spline are tested at equal observed information. Both may miss hidden modes even when all positional samples agree. For general Q use, preserve a family of admissible shapes, include independent geometric restrictions when available, and report sensitivity to the reconstruction prior. Peak B and lateral shape require additional observations or constraints. A probability interval is distinct from a hard bound.

Next staged investigation Q03: fractional progression reconciliation versus exact rational arithmetic, interval overlaps and conservative remapping. Verify mass conservation, ambiguity and the round-trip information loss at matched precision.

## 6. Reproduction

1,252,804 repeated mathematical/numerical assertions passed; many are pointwise sign checks, not independent experiments. Counts and largest absolute residuals: {"boundary parameter recovery":4800,"clamped endpoint derivatives":4800,"interior knot reproduction":4800,"exact cubic reproduction":4800,"truth nonnegative":1233600,"hidden mode matches all positional samples":4}; {"boundary parameter recovery":2.220446049250313e-16,"clamped endpoint derivatives":1.7763568394002505e-15,"interior knot reproduction":0,"exact cubic reproduction":4.440892098500626e-16,"truth nonnegative":0,"hidden mode matches all positional samples":0}. The first invocation failed on JavaScript unary minus/exponentiation syntax before execution; the corrected invocation produced these results. Standalone execution and website deployment not independently verified. Full executed source:

```js
function exercise(){
 const pi=Math.PI,K=5,h=.25,methods=["Q","Hermite","QResidual","Spline"],families=["eccentricSine","cubicHermite","broadNarrow","localBump","twoLobes","hiddenOscillation"],Ncal=300,Ntest=500,grid=256,counts={},errors={};
 function check(key,e,tol=1e-10){if(!Number.isFinite(e)||e>tol)throw Error(key+": "+e);counts[key]=(counts[key]||0)+1;errors[key]=Math.max(errors[key]||0,e)}
 let seed=0x51443032;
 function rand(){seed=(seed+0x6D2B79F5)>>>0;let t=seed;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}
 const normal=()=>Math.sqrt(-2*Math.log(Math.max(rand(),1e-15)))*Math.cos(2*pi*rand());
 const qshape=(A,e,t)=>A*Math.sin(pi*(t+e*t*(1-t)));
 const herm=(m0,m1,t)=>t*(1-t)*(m0*(1-t)-m1*t);
 function spline(y,m0,m1){
  const a=[0,h,h,h,h],b=[2*h,4*h,4*h,4*h,2*h],c=[h,h,h,h,0],d=Array(K).fill(0);
  d[0]=6*((y[1]-y[0])/h-m0);d[K-1]=6*(m1-(y[K-1]-y[K-2])/h);
  for(let i=1;i<K-1;i++)d[i]=6*(y[i+1]-2*y[i]+y[i-1])/h;
  for(let i=1;i<K;i++){const v=a[i]/b[i-1];b[i]-=v*c[i-1];d[i]-=v*d[i-1]}
  const M=Array(K);M[K-1]=d[K-1]/b[K-1];for(let i=K-2;i>=0;i--)M[i]=(d[i]-c[i]*M[i+1])/b[i];
  function evaluate(t){const i=Math.min(3,Math.max(0,Math.floor(t/h))),v=(t-i*h)/h,u=1-v;return u*y[i]+v*y[i+1]+h*h*((u*u*u-u)*M[i]+(v*v*v-v)*M[i+1])/6}
  return {evaluate,start:(y[1]-y[0])/h-h*(2*M[0]+M[1])/6,end:(y[4]-y[3])/h+h*(M[3]+2*M[4])/6};
 }
 function fixture(family){
  const A=.5+rand(),e=1.5*rand()-.75,m0=pi*A*(1+e),m1=-pi*A*(1-e),Ahat=(m0-m1)/(2*pi),ehat=(m0+m1)/(m0-m1);
  const Q=t=>qshape(Ahat,ehat,t),H=t=>herm(m0,m1,t);
  const k=-.55+2.05*rand(),b=.8+1.4*rand(),center=.2+.6*rand(),width=.05+.08*rand(),c=.6+.25*rand(),osc=.2+1.8*rand();
  const truth=t=>{const z=Q(t),v=H(t),u=4*t*(1-t);switch(family){
    case "eccentricSine":return qshape(A,e,t);
    case "cubicHermite":return v;
    case "broadNarrow":return v/(1+k*u);
    case "localBump":return v*(1+b*u*Math.exp(-(((t-center)/width)**2)));
    case "twoLobes":return v*(1+c*u*Math.cos(4*pi*(t-.25)));
    case "hiddenOscillation":return z*(1+osc*Math.sin(4*pi*t)**2);
  }};
  check("boundary parameter recovery",Math.max(Math.abs(A-Ahat),Math.abs(e-ehat)));
  const y=[0,...[.25,.5,.75].map(t=>truth(t)+.03*A*normal()),0],res=y.map((v,i)=>i===0||i===4?0:v-Q(i*h)),S=spline(y,m0,m1),R=spline(res,0,0);
  const models={Q,Hermite:H,QResidual:t=>Q(t)+R.evaluate(t),Spline:S.evaluate};
  check("clamped endpoint derivatives",Math.max(Math.abs(S.start-m0),Math.abs(S.end-m1),Math.abs(R.start),Math.abs(R.end)));
  check("interior knot reproduction",Math.max(...y.map((v,i)=>Math.abs(S.evaluate(i*h)-v)),...res.map((v,i)=>Math.abs(R.evaluate(i*h)-v))));
  const HC=spline(Array.from({length:5},(_,i)=>H(i*h)),m0,m1);
  check("exact cubic reproduction",Math.max(...[.13,.39,.62,.91].map(t=>Math.abs(HC.evaluate(t)-H(t)))));
  const stats=Object.fromEntries(methods.map(m=>[m,{sq:0,n:0,peak:-Infinity,signViolation:false}]));let actualPeak=0;
  for(let j=0;j<=grid;j++){
   const t=j/grid,z=truth(t);actualPeak=Math.max(actualPeak,z);
   check("truth nonnegative",Math.max(0,-z));
   for(const m of methods){const v=models[m](t),s=stats[m];s.peak=Math.max(s.peak,Math.abs(v));if(v < -1e-10*A)s.signViolation=true;
    if(j!==0&&j!==grid&&j%64!==0){s.sq+=((v-z)/A)**2;s.n++}
   }
  }
  return Object.fromEntries(methods.map(m=>[m,{mse:stats[m].sq/stats[m].n,peakError:Math.abs(stats[m].peak-actualPeak)/A,signedPeakError:(stats[m].peak-actualPeak)/A,signViolation:stats[m].signViolation}]));
 }
 function quantile(values){const x=values.slice().sort((a,b)=>a-b);return Math.max(1e-10,x[Math.ceil((x.length+1)*.9)-1])}
 const cal={},test={};
 for(const f of families){cal[f]=Array.from({length:Ncal},()=>fixture(f));test[f]=Array.from({length:Ntest},()=>fixture(f))}
 const rows={};
 for(const f of families){
  rows[f]={};
  for(const m of methods){
   const tr=test[f].map(v=>v[m]),r=quantile(cal[f].map(v=>v[m].peakError)),shift=quantile(cal.eccentricSine.map(v=>v[m].peakError));
   rows[f][m]={rmse:Math.sqrt(tr.reduce((s,v)=>s+v.mse,0)/Ntest),peakMAE:tr.reduce((s,v)=>s+v.peakError,0)/Ntest,peakBias:tr.reduce((s,v)=>s+v.signedPeakError,0)/Ntest,signViolations:tr.filter(v=>v.signViolation).length,calibratedHalfWidth:r,matchedCoverage:tr.filter(v=>v.peakError<=r).length/Ntest,sineCalibratedHalfWidth:shift,sineCalibratedCoverage:tr.filter(v=>v.peakError<=shift).length/Ntest};
  }
 }
 const pooled=Object.fromEntries(methods.map(m=>[m,{rmse:Math.sqrt(families.reduce((s,f)=>s+rows[f][m].rmse**2,0)/families.length),peakMAE:families.reduce((s,f)=>s+rows[f][m].peakMAE,0)/families.length,signViolations:families.reduce((s,f)=>s+rows[f][m].signViolations,0),matchedCoverage:families.reduce((s,f)=>s+rows[f][m].matchedCoverage,0)/families.length,sineCalibratedCoverage:families.reduce((s,f)=>s+rows[f][m].sineCalibratedCoverage,0)/families.length}]));
 const counterexample=[0,1,3,10].map(c=>({c,observedQuarterValues:[0,.25,.5,.75,1].map(t=>Math.sin(pi*t)*(1+c*Math.sin(4*pi*t)**2)),sampledPeak:Math.max(...Array.from({length:1025},(_,j)=>{const t=j/1024;return Math.sin(pi*t)*(1+c*Math.sin(4*pi*t)**2)}))}));
 for(const x of counterexample)check("hidden mode matches all positional samples",Math.max(...x.observedQuarterValues.map((v,i)=>Math.abs(v-Math.sin(pi*i/4)))));
 return {seed:"0x51443032",families,methods,Ncal,Ntest,grid,rows,pooled,counterexample,counts,errors,assertions:Object.values(counts).reduce((a,b)=>a+b,0)};
}
console.log(JSON.stringify(exercise(),null,2));
```
