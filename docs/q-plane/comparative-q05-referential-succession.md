# Q05 — referential succession, bounded uncertainty and change detection

Research continuation, December 2026 Alaska. Base revision 39f64d24f65134fe7aa48a229f70f161545007bd. [Comparative register](comparative-mathematics-research-register.md) · [Referential consistency and joint probability transport](referential-consistency-and-joint-transport.md) · [Originating traversal plane](origin-traversal-plane-correction.md).

Status: exact scalar interval-distance mathematics and a synthetic statistical change-detection benchmark. No physical model, particle or material calculation, empirical calibration, new physical Critical Delta threshold or demonstrated novel change-point algorithm. The original inherited traversal plane and geometric Delta are not replaced by this statistical descriptor.

## 1. Observable inadequacy versus actual state change

Let y_t be a scalar observation in a declared coordinate system, f_t a known reported reference offset and e_t an unknown residual reference offset with independently supplied bound |e_t|<=b_t. Let x_t denote the underlying signal, and n_t stochastic measurement noise. The assumed observation model is y_t=x_t+f_t+e_t+n_t. These are abstract dimensionless measurements, not a physical particle or apparatus simulation.

For an observed scalar difference d and additive uncertainty in [-b,b], the sharp minimum absolute unexplained difference is D=max(0,|d|-b). Equivalently this is the standard distance from d to the interval [-b,b]. For a linear contrast d=sum c_i*y_i (after known-offset correction), independently unrestricted bounded nuisance errors give the exact interval radius B=sum |c_i|b_i. Its sharp minimum unexplained contrast is max(0,|d|-B). The extremal errors choose their signs according to coefficients. The resulting interval is continuous, so if it contains zero the minimum discrepancy is zero. With shared or correlated uncertainty constraints, this independent-box interval may be conservative; preserve joint uncertainty when available. In particular an identical constant offset cancels from a difference of two averages; allowing the same unknown offset to vary independently can overstate uncertainty. The stochastic noise is handled separately; the interval bound alone is not a statistical significance guarantee.

A sustained incompatibility can motivate declaring a successor model, but cannot prove a physical change. An unreported reference shift and a genuine state shift can yield exactly identical observation records. No deterministic or stochastic algorithm using only such identical records can distinguish their latent explanations. State identity, reference transform, observation provenance and reason for transition must remain separate. Critical Delta is an open geometric research concept; the threshold here is an illustrative statistical decision rule.

## 2. Matched comparison

Six streaming scores, all based on the same time series. Known reported offsets and uncertainty are supplied where used; the raw score deliberately ignores frame information and is a diagnostic rather than an equal-information superiority claim.

- rawWindow: standardized absolute difference between the latest 16 observations and first 32 observations, ignoring f and b.
- alignedWindow: same statistic after subtracting known f.
- alignedCUSUM: two-sided standard tabular cumulative sum, using baseline mean from first 32 corrected observations, k=0.5; ignores b. See [NIST Engineering Statistics Handbook, CUSUM control charts](https://www.itl.nist.gov/div898/handbook/pmc/section3/pmc323.htm) and [NIST Dataplot CUSUM](https://itl.nist.gov/div898/software/dataplot/refman1/auxillar/cusum.htm).
- alignedScan: maximum standardized absolute mean difference over windows of lengths 4,8,16,32 after known-offset correction; ignores b.
- QBoundedScan: same multiscale scan, but subtract the uncertainty radius of the contrast and floor at zero, using max(0,|d|-B)/sqrt(1/w+1/32). It is mathematically identical to conventional interval-distance scanning with the same information. No additional Q-specific mechanism is claimed.
- boundedCUSUM: same CUSUM recursion, subtract per-observation plus baseline uncertainty from either signed increment before accumulation. An uncertainty-aware comparator, not claimed optimal.

All scores use only past and current data; windows are restricted to post-baseline samples. The noise model is iid standard Gaussian, variance assumed known. Shared constant baseline estimation error is reflected empirically by full-run calibration. The baseline reference is not updated after an alarm; this experiment concerns first detection only, not post-succession state estimation or repeated alarms. Unknown dynamics, covariance shifts and non-Gaussian models are not tested.

## 3. Synthetic protocol and independent calibration

Seed 0x51533035, Mulberry32, Box-Muller Gaussian samples. T=160 observations per run, first 32 establish reference, change or frame step starts at index 80. A random constant baseline uniform [-3,3] and iid unit normal noise are shared by all methods. Random sign of shifts. Null families:
- stable: no state or frame change.
- knownFrame: reported frame shift of magnitude 2.2, exactly known.
- boundedFrame: reported frame shift of magnitude 1.6, with additional unknown constant signed offset uniform [-1.2,1.2] starting at the change point, declared bound 1.2.

Alternative or stress-test families:
- step: genuine level shift magnitude 1.2.
- slowDrift: gradual signed shift increasing to 1.8 over 48 samples.
- transient: shift magnitude 1.6 for 12 samples.
- stepBoundedFrame: genuine step of magnitude 1.2 plus the boundedFrame nuisance.
- unreportedFrame: hidden frame shift of magnitude 1.2 with declared bound zero, violating the stated reference model. Observationally identical in distribution to step, but not an actual state change.

Calibrate each method's threshold from the 95th-percentile conformal-style order statistic (ceil((n+1)*.95)) of the maximum score over an entire run, using 900 runs per null family, total 2700. This calibrates the chosen equal-weight null mixture, not every family separately; fixed-count stratification and threshold estimation mean empirical error should be reported rather than asserting a precise finite-sample conformal guarantee. Evaluate independently on 800 runs per family (6400 test runs), with identical observations across methods within each run. No tuning on test results. An alarm is first threshold exceedance. Detection in changed runs is counted only if the first alarm occurs at or after the true change; premature alarms are not credited. Median delays are conditional on a post-change detection, and cannot be interpreted without detection rates. Transient late alarms may reflect lingering window scores; additionally report detection within the 12-sample active period.

| Method | Threshold | Mean held-out null alarm rate |
|---|---:|---:|
| rawWindow | 9.906462 | 5.04% |
| alignedWindow | 4.956269 | 4.92% |
| alignedCUSUM | 48.674835 | 4.46% |
| alignedScan | 5.299268 | 4.83% |
| QBoundedScan | 3.526902 | 5.46% |
| boundedCUSUM | 8.810847 | 4.92% |

## 4. Results

Null families: fraction of runs with any alarm over the full horizon.

| Null family | rawWindow | alignedWindow | alignedCUSUM | alignedScan | QBoundedScan | boundedCUSUM |
|---|---:|---:|---:|---:|---:|---:| 
| stable | 0.00% | 0.00% | 0.00% | 0.00% | 6.38% | 6.38% |
| knownFrame | 4.13% | 0.00% | 0.00% | 0.00% | 6.38% | 6.38% |
| boundedFrame | 11.00% | 14.75% | 13.38% | 14.50% | 3.62% | 2.00% |
| Equal-family mean | 5.04% | 4.92% | 4.46% | 4.83% | 5.46% | 4.92% |

Changed families and unreported-frame stress: fraction of runs with a first alarm at or after index 80.

| Scenario | rawWindow | alignedWindow | alignedCUSUM | alignedScan | QBoundedScan | boundedCUSUM |
|---|---:|---:|---:|---:|---:|---:| 
| step | 0.00% | 67.00% | 70.13% | 70.00% | 98.00% | 97.75% |
| slowDrift | 0.00% | 98.88% | 93.50% | 98.75% | 98.25% | 98.00% |
| transient | 0.00% | 21.25% | 0.00% | 23.13% | 88.88% | 90.00% |
| stepBoundedFrame | 58.13% | 53.87% | 54.25% | 53.50% | 25.50% | 29.25% |
| unreportedFrame | 0.00% | 68.75% | 70.38% | 67.50% | 97.88% | 97.75% |

Median delay in samples, conditional on post-change first alarm:

| Scenario | rawWindow | alignedWindow | alignedCUSUM | alignedScan | QBoundedScan | boundedCUSUM |
|---|---:|---:|---:|---:|---:|---:| 
| step | none | 27 | 60 | 31 | 10 | 11 |
| slowDrift | none | 46 | 64 | 47.5 | 32 | 31 |
| transient | none | 11 | none | 8 | 5 | 7 |
| stepBoundedFrame | 14 | 14 | 39 | 14 | 20 | 22 |
| unreportedFrame | none | 27 | 59 | 30 | 10 | 11 |

Transient detection during the actual 12-sample shift:

| Method | Detection within active period | Premature alarms |
|---|---:|---:|
| rawWindow | 0.00% | 0.00% |
| alignedWindow | 13.75% | 0.00% |
| alignedCUSUM | 0.00% | 0.00% |
| alignedScan | 20.88% | 0.00% |
| QBoundedScan | 86.88% | 1.75% |
| boundedCUSUM | 88.38% | 1.00% |

The uncertainty-aware scan and CUSUM use the reported bound. Ordinary methods using the same uncertainty model can implement these scores exactly. Comparison with methods that ignore uncertainty tests the effect of incorporating that information, not an exclusive Q algorithm. A broad uncertainty region may conceal a real state change; a hidden frame change violates calibration assumptions and cannot be identified as such from the observations alone. The calibration mixture and alternatives are deliberately chosen synthetic cases. No real-world predictive performance or universal advantage follows. Actual compute/storage and confidence intervals on the reported proportions were not measured.

## 5. Proposed Q succession policy

Keep the originating reference, distinguish known transform from uncertainty from observed change, use a declared admissible model class, quantify persistent residuals against independently calibrated thresholds, and preserve ambiguity and evidence. A first alarm is a request to reassess the current reference; it is not automatic confirmation of a successor state. To validate succession as a full process, further experiments must test post-change estimation, recurrent changes, correlated noise, changing variance, outliers, multivariate relationships and appropriate adaptive comparators. In particular compare a fitted state-space model under matched information; this initial test does not implement one.

Q06 next: Strange Entry and directional arithmetic versus ordinary spherical geometry and SLERP, using generic directional fixtures, covariance, degeneracy and numerical conditioning.

## 6. Executed verification

8,484,200 repeated numerical assertions passed (many are repeated pointwise equivalence checks, not independent scientific trials). Counts: {"bounded score equals conventional interval distance":4240800,"bound cannot increase raw aligned discrepancy":4240800,"observational equivalence of latent change and hidden frame offset":600,"interval endpoints exact":1000,"sharp minimum absolute interval discrepancy":1000}. Largest residuals: {"bounded score equals conventional interval distance":0,"bound cannot increase raw aligned discrepancy":0,"observational equivalence of latent change and hidden frame offset":0,"interval endpoints exact":0,"sharp minimum absolute interval discrepancy":0}. In addition to the comparative test, the interval extrema were compared with all 16 corners for 1,000 four-component contrasts, and identical observation records were passed through each detector to illustrate observational equivalence. Full mathematical proof of the latent ambiguity follows from equality of the observation model, not these duplicate computations. Independent standalone execution, actual memory/runtime measurements, empirical and physical validation and live website deployment unverified.

```js
function exercise(){
 const methods=["rawWindow","alignedWindow","alignedCUSUM","alignedScan","QBoundedScan","boundedCUSUM"],Ncal=900,Ntest=800,T=160,B=32,tau=80,W=[4,8,16,32],counts={},errors={};
 function check(k,e,t=1e-10){if(!Number.isFinite(e)||e>t)throw Error(k+": "+e);counts[k]=(counts[k]||0)+1;errors[k]=Math.max(errors[k]||0,e)}
 let seed=0x51533035;function rand(){seed=(seed+0x6D2B79F5)>>>0;let t=seed;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}
 const normal=()=>Math.sqrt(-2*Math.log(Math.max(rand(),1e-15)))*Math.cos(2*Math.PI*rand()),sum=a=>a.reduce((s,x)=>s+x,0),mean=a=>sum(a)/a.length,prefix=a=>{const p=[0];for(const x of a)p.push(p[p.length-1]+x);return p};
 const nulls=["stable","knownFrame","boundedFrame"],alts=["step","slowDrift","transient","stepBoundedFrame","unreportedFrame"],changed=new Set(["step","slowDrift","transient","stepBoundedFrame"]);
 function fixture(kind,noise=null){
  const direction=rand()<.5?-1:1,offset=1.2*(2*rand()-1),level=3*(2*rand()-1),x=noise||Array.from({length:T},normal),y=[],f=[],b=[];
  for(let i=0;i<T;i++){
   let shift=0,frame=0,err=0,bound=0;
   if(i>=tau){
    if(kind==="knownFrame"){frame=2.2*direction}
    if(kind==="boundedFrame"||kind==="stepBoundedFrame"){frame=1.6*direction;bound=1.2;err=offset}
    if(kind==="step"||kind==="stepBoundedFrame")shift=1.2*direction;
    if(kind==="slowDrift")shift=direction*Math.min(1.8,1.8*(i-tau+1)/48);
    if(kind==="transient"&&i<tau+12)shift=1.6*direction;
    if(kind==="unreportedFrame")err=1.2*direction;
   }
   y.push(level+shift+frame+err+x[i]);f.push(frame);b.push(bound);
  }
  return {y,f,b};
 }
 function evaluate({y,f,b}){
  const a=y.map((x,i)=>x-f[i]),p=prefix(a),raw=prefix(y),u=prefix(b),ref=p[B]/B,rr=raw[B]/B,br=u[B]/B,out=Object.fromEntries(methods.map(k=>[k,Array(T).fill(0)]));let up=0,dn=0,bu=0,bd=0;
  for(let t=B;t<T;t++){
   const z=a[t]-ref,h=b[t]+br;up=Math.max(0,up+z-.5);dn=Math.max(0,dn-z-.5);bu=Math.max(0,bu+z-h-.5);bd=Math.max(0,bd-z-h-.5);
   out.alignedCUSUM[t]=Math.max(up,dn);out.boundedCUSUM[t]=Math.max(bu,bd);
   for(const w of W){if(t-B+1<w)continue;
    const k=t+1,mu=(p[k]-p[k-w])/w-ref,unc=(u[k]-u[k-w])/w+br,scale=Math.sqrt(1/w+1/B),q=Math.max(0,Math.abs(mu)-unc)/scale;
    const conventional=Math.max(0,mu-unc,-mu-unc)/scale;
    check("bounded score equals conventional interval distance",Math.abs(q-conventional));
    check("bound cannot increase raw aligned discrepancy",Math.max(0,q-Math.abs(mu)/scale));
    if(w===16){out.rawWindow[t]=Math.abs((raw[k]-raw[k-w])/w-rr)/scale;out.alignedWindow[t]=Math.abs(mu)/scale}
    out.alignedScan[t]=Math.max(out.alignedScan[t],Math.abs(mu)/scale);out.QBoundedScan[t]=Math.max(out.QBoundedScan[t],q)
   }
  }
  return out
 }
 const cal=Object.fromEntries(methods.map(k=>[k,[]]));
 for(const kind of nulls)for(let i=0;i<Ncal;i++){const s=evaluate(fixture(kind));for(const k of methods)cal[k].push(Math.max(...s[k]))}
 const thresholds=Object.fromEntries(methods.map(k=>{const a=cal[k].sort((x,y)=>x-y);return [k,a[Math.ceil((a.length+1)*.95)-1]]}));
 const results={};for(const kind of [...nulls,...alts]){
  const m=Object.fromEntries(methods.map(k=>[k,{alarms:0,pre:0,post:0,within12:0,within24:0,delays:[]}]));
  for(let i=0;i<Ntest;i++){const s=evaluate(fixture(kind));for(const k of methods){const t=s[k].findIndex((v,i)=>i>=B&&v>thresholds[k]),a=m[k];if(t>=0){a.alarms++;if(t<tau)a.pre++;else{a.post++;a.delays.push(t-tau);a.within12+=+(t<tau+12);a.within24+=+(t<tau+24)}}}}
  results[kind]=Object.fromEntries(methods.map(k=>{const a=m[k],d=a.delays.sort((x,y)=>x-y);return [k,{alarmRate:a.alarms/Ntest,preRate:a.pre/Ntest,postRate:a.post/Ntest,within12:a.within12/Ntest,within24:a.within24/Ntest,medianDelay:d.length?(d[Math.floor((d.length-1)/2)]+d[Math.floor(d.length/2)])/2:null}]}))
 }
 // Same observable record, two incompatible latent explanations.
 for(let i=0;i<100;i++){
  const F=fixture("step"),A={y:F.y.slice(),f:F.f.slice(),b:F.b.slice()},C={y:F.y.slice(),f:F.f.slice(),b:F.b.slice()},s=evaluate(A),v=evaluate(C);
  for(const k of methods)check("observational equivalence of latent change and hidden frame offset",Math.max(...s[k].map((x,j)=>Math.abs(x-v[k][j]))))
 }
 // Independently verify interval extrema for bounded additive errors and weighted means.
 for(let i=0;i<1000;i++){const n=4,coef=Array.from({length:n},()=>2*rand()-1),r=Array.from({length:n},()=>2*rand()),d=4*rand()-2,bound=sum(coef.map((c,j)=>Math.abs(c)*r[j])),endpoints=[];for(let mask=0;mask<1<<n;mask++)endpoints.push(d+sum(coef.map((c,j)=>c*r[j]*(mask&(1<<j)?1:-1))));const lo=Math.min(...endpoints),hi=Math.max(...endpoints);check("interval endpoints exact",Math.max(Math.abs(lo-(d-bound)),Math.abs(hi-(d+bound))));check("sharp minimum absolute interval discrepancy",Math.abs(Math.max(0,Math.abs(d)-bound)-Math.max(0,lo,-hi)))}
 const nullMean=Object.fromEntries(methods.map(k=>[k,mean(nulls.map(s=>results[s][k].alarmRate))]));
 return {seed:"0x51533035",Ncal,Ntest,T,B,tau,W,methods,nulls,alts,changed:[...changed],thresholds,results,nullMean,counts,errors,assertions:sum(Object.values(counts))};
}
console.log(JSON.stringify(exercise(),null,2));
```
