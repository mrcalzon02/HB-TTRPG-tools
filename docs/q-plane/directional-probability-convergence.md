# Q-Plane — directional probability convergence across referential frames

December 2026 research continuation. [Prime-to-angle projection](prime-angle-stereographic-projection.md) · [Joint directional coherence and SLERP](joint-directional-coherence-and-slerp.md) · [Originating traversal plane](origin-traversal-plane-correction.md).

Status: standard directional statistics integrated with the proposed Q-range measurement representation. Executed abstract synthetic tests; not an empirical particle model, physical transition law or prime-specific probability law. The statistical distribution, weights, fixture choices and terminology are provisional research conventions.

## 1. Convergence is not interpolation

Let observations u_i be unit directions measured in independently calibrated local frames, with known proper rotations R_i to a common Q frame. Transform v_i=R_i u_i. Directions of travel, originating traversal plane, attachment identity and predecessor records are retained; do not replace the origin plane with a fitted plane. This operation is for independent observations of the same latent direction u, not observations of successive different states. Unknown rotations introduce uncertainty and cannot be filled arbitrarily.

Under a uniform prior on S² and conditionally independent rotationally symmetric von Mises–Fisher likelihoods proportional to exp(k_i v_i dot u), with known concentrations k_i>=0, the posterior is proportional to exp(R dot u), where

    R = sum_i k_i v_i
    K = ||R||
    mu = R/K (if K>0).

For K=0, the posterior is uniform and there is no uniquely preferred direction. A vMF prior can be incorporated by adding its natural-parameter vector once. The formula is exact for this statistical model, not a general fusion rule. Correlated or repeated observations need a joint likelihood or deduplication. Unknown calibration, multimodality or changing latent direction requires a different model. Do not treat K as physical coherence or intrinsic Q-coherence C_Delta.

A descriptive agreement ratio J=K/sum_i k_i lies in [0,1] if total weight is positive. It measures alignment of the supplied weighted directions; it is not a calibrated conflict probability or proof the inputs are reliable. Equal and opposite observations cancel under this model, which can also hide model misspecification. Preserve contradictory evidence and provenance rather than assuming cancellation is always the right physical interpretation.

With respect to normalized solid angle, the density is

    f(u) = 2K exp(K(mu dot u-1))/(1-exp(-2K)),

with uniform limit 1 at K=0. The probability inside a cap of angular radius theta centered at mu is

    F_K(theta) = [1-exp(-K(1-cos(theta)))]/[1-exp(-2K)].

This follows from integrating over cos(theta), which is uniform on [-1,1] under the isotropic baseline. For q in (0,1), a stable quantile form is

    theta_q = 2 asin(sqrt(-log(1-q(1-exp(-2K)))/(2K))).

Use the uniform limit theta_q=acos(1-2q) for K=0, and stable log1p/expm1 for numerical evaluation. The quantile is a conditional Bayesian credible cap, not a hard exclusion limit. It is centered at mu, not necessarily at the original Q direction.

For two equally weighted measurements k separated by Omega, K=2k cos(Omega/2). Increasing disagreement reduces concentration relative to the aligned case; a small disagreement need not reduce concentration below that of one observation. The result is specific to the likelihood and prior assumptions.

## 2. Executed directional uncertainty test

6,000 trials per reported method, seed 0x51465553 (Mulberry32). Truth directions drawn uniformly on S². Independent observations drawn from the stated vMF likelihood by inverse CDF of the cosine of separation, with uniform azimuth. Compare one observation k=12, three independent observations k=12 each, three independent observations with k=(3,12,40), three exact repetitions of a single observation incorrectly treated as independent, and proper deduplication. The weighted case has different total observation concentration, so it is not a comparison at equal information. RMS error is the geodesic angular separation of the posterior center and known synthetic truth. Coverage is empirical frequency of true directions in the nominal 90% cap; the cap is credible under the correctly specified model and uniform prior. These are model-generated data, not independent physical observations.

| Method | Angular RMSE (deg) | Mean 90% radius (deg) | Observed coverage |
|---|---:|---:|---:|
| single | 23.971 | 36.088 | 89.43% |
| independentThree | 13.973 | 21.211 | 90.07% |
| weightedThree | 11.129 | 16.951 | 90.40% |
| duplicateNaive | 23.971 | 20.603 | 53.28% |
| duplicateAware | 23.971 | 36.088 | 89.43% |

The duplicate comparison demonstrates false precision: the central estimate is unchanged, but the incorrectly multiplied likelihood narrows the cap and loses coverage. Independent measurements legitimately reduce uncertainty within this model. Deduplication is appropriate only for exact duplicates; general dependence needs a model.

Each trial also applied three independently selected proper rotations, converted the observations to those local frames, then transformed them back into the common frame before fusion. Maximum recovered direction error 8.238311188599652e-16 rad and concentration discrepancy 4.263256414560601e-14. This is a synthetic check with known transforms, not an orientation-calibration solution.

## 3. Preserve prime ranges in the original frame

For the original reference unit vector u0, retain the previous candidate stereographic partition U=(1-u0 dot u)/2, r=(p/p0)^d, U_n=r_n²/(1+r_n²). Prime shell mass under a fused posterior must be integrated using the original axes. It is generally not the isotropic formula and cannot be read directly from a cap around mu. Retain azimuth, signed departure and the original traversal plane.

Example: original direction is x, inherited normal z; p0=19, d=1, first 15 primes with boundaries 0 and infinity. Two directional observations with k=12 each and separation 30 degrees from x. Case A: both supplied directions at positive elevation +30 degrees; Case B: one +30 and one -30. Both inputs have the same radial prime coordinate and individual C_dir, yet the joint directional fields differ. Case A is an illustrative pair of concordant independent likelihood factors, not an actual duplicated sample; the preceding duplicate exercise addresses provenance. Include a third uniform case from cancellation of equal exactly opposite likelihoods.

Numerically integrate density over each fixed shell in U and uniform azimuth using midpoint quadrature, 128 and 256 subdivisions along each axis per shell. Positive normal mass integrates u dot n>0. It denotes compatible departure directions under this model, not probability of a complete spatial Delta curve. Report mass normalization and refinement, not exact integration.

| Scenario | K | Center separation (deg) | 90% radius (deg) | Positive normal probability | Mass in first five prime bands (through p=11) |
|---|---:|---:|---:|---:|---:|
| sameAzimuth | 24.0000 | 30.000 | 25.303 | 99.367% | 99.230% |
| opposedAzimuth | 20.7846 | 0.000 | 27.225 | 50.000% | 99.997% |
| cancelled | 0.0000 | undefined | 143.130 | 50.000% | 25.104% |

Numerical mass residuals: sameAzimuth: -4.820003737249223e-7; opposedAzimuth: -9.652655651448683e-7; cancelled: 7.482903185973555e-14. The opposite-azimuth case has exactly equal hemisphere probabilities by reflection symmetry. The radial-only input would be unable to distinguish these two joint cases. A conditional prime-range measure must therefore preserve azimuth and provenance. This is not a test of a prime advantage over other partitions.

## 4. Verification and next development

24,011 repeated assertions passed: {"frame transform direction":6000,"frame transform concentration":6000,"credible cap inversion":6000,"resultant bounded by sum":6000,"opposed equal evidence cancels under model":1,"quadrature normalization":3,"quadrature hemisphere range":3,"quadrature refinement":3,"radial-only measurements lose joint direction":1}. Tolerances and full executable fixture logic below. These checks are not independent empirical experiments. No physical law, Critical Delta rule or Maximum-Delta-to-coherence calibration has been established.

Next: distinguish hard admissibility intersection from soft probabilistic fusion, test inconsistent or uncertain reference transforms and non-vMF/multimodal distributions, compare joint prime angular partitions against matched nonprime representations, and combine independently justified geometric constraints without double-counting evidence. Preserve low-probability regions rather than treating a 90% cap as a hard exclusion. No physical trajectory, momentum or material prediction is modeled.

## 5. Reproduction

Executed in the research session. Standalone runtime and live website deployment have not been independently verified.

```js
function exercise(){
 const pi=Math.PI,d=x=>x*pi/180,deg=x=>x*180/pi,clamp=x=>Math.max(-1,Math.min(1,x)),dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0),norm=a=>Math.hypot(...a),mul=(a,k)=>a.map(v=>v*k),add=(a,b)=>a.map((v,i)=>v+b[i]),sub=(a,b)=>a.map((v,i)=>v-b[i]),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],unit=a=>mul(a,1/norm(a)),angle=(a,b)=>Math.atan2(norm(cross(a,b)),dot(a,b));
 const counts={};function check(k,v){if(!v)throw Error("failed "+k);counts[k]=(counts[k]||0)+1}
 function rng(seed){let a=seed>>>0;return()=>{a=(a+0x6D2B79F5)>>>0;let t=a;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}}
 const r=rng(0x51465553);
 function sample(mu,k){const z=k===0?2*r()-1:1+Math.log1p(-r()*(-Math.expm1(-2*k)))/k;const f=2*pi*r(),h=Math.sqrt(Math.max(0,1-z*z)),a=unit(cross(mu,Math.abs(mu[2])<.9?[0,0,1]:[0,1,0])),b=cross(mu,a);return unit(add(mul(mu,z),add(mul(a,h*Math.cos(f)),mul(b,h*Math.sin(f)))))}
 function fuse(vs,ks){const v=vs.reduce((s,u,i)=>add(s,mul(u,ks[i])),[0,0,0]);const k=norm(v),w=ks.reduce((a,b)=>a+b,0);return {k,mu:k>1e-12?mul(v,1/k):null,alignment:w>0?k/w:null}}
 function quantile(k,q){return k<1e-10?Math.acos(1-2*q):2*Math.asin(Math.sqrt(Math.max(0,Math.min(1,-Math.log1p(-q*(-Math.expm1(-2*k)))/(2*k)))))}
 function cap(k,theta){return k<1e-10?Math.sin(theta/2)**2:-Math.expm1(-2*k*Math.sin(theta/2)**2)/(-Math.expm1(-2*k))}
 function rot(a,n,t){return add(add(mul(a,Math.cos(t)),mul(cross(n,a),Math.sin(t))),mul(n,dot(a,n)*(1-Math.cos(t))))}
 const N=6000;
 const stats={single:{},independentThree:{},weightedThree:{},duplicateNaive:{},duplicateAware:{}};
 for(const s of Object.values(stats))Object.assign(s,{n:0,errSq:0,radiusSum:0,covered:0});
 function record(s,f,truth){const e=angle(f.mu,truth),q=quantile(f.k,.9);s.n++;s.errSq+=e*e;s.radiusSum+=q;s.covered+=+(e<=q)}
 let maxFrameError=0,maxKError=0;
 for(let i=0;i<N;i++){
  const truth=sample([1,0,0],0),v=[sample(truth,12),sample(truth,12),sample(truth,12)],w=[sample(truth,3),sample(truth,12),sample(truth,40)];
  const f=fuse(v,[12,12,12]);record(stats.single,fuse([v[0]],[12]),truth);record(stats.independentThree,f,truth);record(stats.weightedThree,fuse(w,[3,12,40]),truth);record(stats.duplicateNaive,fuse([v[0],v[0],v[0]],[12,12,12]),truth);record(stats.duplicateAware,fuse([v[0]],[12]),truth);
  const axes=[sample([1,0,0],0),sample([1,0,0],0),sample([1,0,0],0)],rotAngles=[2*pi*r(),2*pi*r(),2*pi*r()];
  const local=v.map((u,j)=>rot(u,axes[j],-rotAngles[j])),recovered=local.map((u,j)=>rot(u,axes[j],rotAngles[j])),g=fuse(recovered,[12,12,12]);
  const e=angle(f.mu,g.mu),ke=Math.abs(f.k-g.k);maxFrameError=Math.max(maxFrameError,e);maxKError=Math.max(maxKError,ke);
  check("frame transform direction",e<1e-10);check("frame transform concentration",ke<1e-10);
  check("credible cap inversion",Math.abs(cap(f.k,quantile(f.k,.9))-.9)<1e-12);
  check("resultant bounded by sum",f.k<=36+1e-12);
 }
 const summary=Object.fromEntries(Object.entries(stats).map(([k,s])=>[k,{n:s.n,rmseDeg:deg(Math.sqrt(s.errSq/s.n)),mean90RadiusDeg:deg(s.radiusSum/s.n),coverage:s.covered/s.n}]));
 const cancelled=fuse([[1,0,0],[-1,0,0]],[12,12]);check("opposed equal evidence cancels under model",cancelled.mu===null&&cancelled.k===0);
 const separationRows=[0,30,60,90,120,150,179,180].map(a=>{const f=fuse([[1,0,0],[Math.cos(d(a)),0,Math.sin(d(a))]],[12,12]);return {separationDeg:a,concentration:f.k,alignment:f.alignment,radius90Deg:deg(quantile(f.k,.9))}});
 // Retain the original reference axis as x and the actual origin-plane normal as z.
 // Integrate spherical density in normalized cap coordinate U=(1-x)/2 and azimuth phi.
 const primes=[2,3,5,7,11,13,17,19,23,29,31,37,41,43,47],p0=19,edges=[0,...primes.map(p=>p*p/(p*p+p0*p0)),1];
 const vplus=[Math.cos(d(30)),0,Math.sin(d(30))],vminus=[Math.cos(d(30)),0,-Math.sin(d(30))];
 function project(f,N){const rows=[];let mass=0,positive=0;
  for(let i=0;i<edges.length-1;i++){const lo=edges[i],hi=edges[i+1];let m=0,plus=0;
   for(let j=0;j<N;j++){const U=lo+(hi-lo)*(j+.5)/N,x=1-2*U,h=Math.sqrt(Math.max(0,1-x*x));
    for(let l=0;l<N;l++){const phi=2*pi*(l+.5)/N,u=[x,h*Math.cos(phi),h*Math.sin(phi)],density=f.k<1e-12?1:2*f.k*Math.exp(f.k*(dot(f.mu,u)-1))/(-Math.expm1(-2*f.k)),w=density*(hi-lo)/(N*N);m+=w;if(u[2]>0)plus+=w;}
   }rows.push({loPrime:i?primes[i-1]:0,hiPrime:i<primes.length?primes[i]:null,mass:m,positiveMass:plus});mass+=m;positive+=plus;
  }return {mass,positive,rows};
 }
 const examples={};
 for(const [key,f] of [["sameAzimuth",fuse([vplus,vplus],[12,12])],["opposedAzimuth",fuse([vplus,vminus],[12,12])],["cancelled",cancelled]]){
  const coarse=project(f,128),fine=project(f,256);
  check("quadrature normalization",Math.abs(fine.mass-1)<.0003);check("quadrature hemisphere range",fine.positive>=0&&fine.positive<=fine.mass+1e-12);
  const maxShellChange=Math.max(...fine.rows.map((v,i)=>Math.abs(v.mass-coarse.rows[i].mass)));
  check("quadrature refinement",maxShellChange<.0003);
  examples[key]={k:f.k,alignment:f.alignment,centerSeparationDeg:f.mu?deg(angle([1,0,0],f.mu)):null,radius90Deg:deg(quantile(f.k,.9)),integratedMass:fine.mass,positiveNormalProbability:fine.positive/fine.mass,firstFivePrimeBands:fine.rows.slice(0,5).reduce((s,v)=>s+v.mass,0)/fine.mass,rows:fine.rows,maxShellChange};
 }
 check("radial-only measurements lose joint direction",examples.sameAzimuth.positiveNormalProbability>.95&&Math.abs(examples.opposedAzimuth.positiveNormalProbability-.5)<1e-8);
 return {seed:"0x51465553",N,counts,totalAssertions:Object.values(counts).reduce((a,b)=>a+b,0),summary,maxFrameError,maxKError,separationRows,examples};
}
console.log(JSON.stringify(exercise(),null,2));
```
