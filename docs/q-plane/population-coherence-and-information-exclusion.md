# Q-Plane — population orientation, covariance and information exclusion

2026-12-06 Alaska research session. Continuation of [directional convergence](directional-probability-convergence.md), [signed spherical ranges and SLERP](joint-directional-coherence-and-slerp.md), [prime directional measurement](prime-directional-measurement-ranges.md), and [originating traversal plane](origin-traversal-plane-correction.md).

Status: exact standard mathematical identities, proposed Q-system descriptors, and executed abstract synthetic checks. No empirical particle model, physical law, prime-specific improvement, or calibration of intrinsic Maximum-Delta coherence is asserted. The names, normalizations, fixture distributions and test tolerances are editorial research conventions.

## 1. Population orientation and pair coherence

Let U be a random unit direction in a common Q frame with a declared probability measure. This may represent uncertainty over one direction, or a population of different directions; keep these interpretations distinct. Retain the inherited originating plane and all attachment/provenance information. Define m=E[U], M=E[UU^T], Sigma=M-mm^T. M is symmetric positive semidefinite, trace(M)=1; Sigma is the Cartesian covariance (not the intrinsic covariance of angular coordinates).

Proposed descriptors:

    R_Q = ||m||
    A_Q = (3 trace(M^2)-1)/2

Both lie in [0,1]. R_Q is net vector directionality, not the historical QCA force/compatibility or vMF likelihood concentration. A_Q is second-order anisotropy, not exclusively axial concentration: a planar band also gives nonzero anisotropy. To distinguish axis-like and plane-like structures, retain M and its eigenvalues/eigenvectors rather than only A_Q. Since eigenvalues are nonnegative and sum to one, trace(M²) lies in [1/3,1]. A_Q=0 implies M=I/3, not necessarily a uniform distribution. A_Q=1 means directions are supported on a common axis up to measure-zero sets; their polarities may differ. A principal eigenvector is an unoriented axis with sign ambiguity and may be nonunique for repeated eigenvalues. Do not replace the inherited traversal plane with a plane fitted from M.

For independent draws U,V from the same measure:

    E[U dot V] = m dot m = R_Q²
    E[(U dot V)²] = trace(M²)
    E[(1+U dot V)/2] = (1+R_Q²)/2
    E[(3(U dot V)²-1)/2] = A_Q.

The first two identities follow by expanding the dot products and factoring expectations under independence. For independent draws from two different fields with means m1,m2 and orientation tensors M1,M2, the corresponding cross-moments are m1 dot m2 and trace(M1 M2). These describe alignment and second-order overlap, not statistical correlation between paired dependent observations; dependence requires a joint distribution.

Ideal examples: one direction gives R=1,A=1; equal masses on an antipodal pair give R=0,A=1; uniform directions in a plane give R=0,A=1/4; isotropic sphere gives R=0,A=0. Equal weights on the six signed Cartesian axes and on four regular tetrahedron vertices both have m=0,M=I/3 despite distinct supports. Preserve joint probability fields, not merely moment summaries.

For n>=2 independent equally weighted samples, plug-in Rhat² and trace(Mhat²) include self-pair terms and are upward biased. Unbiased estimators of population pair moments are (n Rhat²-1)/(n-1) and (n trace(Mhat²)-1)/(n-1), respectively. Applying the affine transformations gives unbiased pair-direction and anisotropy estimates, which can exceed the population bounds on the lower side in finite samples; do not clip when estimating unbiased means. Rhat itself is not bias-corrected here. For weighted or dependent measurements these corrections do not automatically apply.

### Executed population comparison

Seed 0x514d4f4d (Mulberry32). First 1000 random weighted discrete measures, 24 directions uniformly distributed on S², independent positive weights uniform [0.01,1.01), independent unit normal and rotation axis. Compare direct pairwise sums with moments, rotate all directions and the normal together, and check the normal-sign inequality below. Then 1000 ensembles per family, 128 directions each, randomly oriented axis per ensemble. Families: uniform sphere, vMF lobe concentration 12, equal mixture of opposite vMF lobes concentration 12, planar band with axis component uniform in [-0.1,0.1] and azimuth uniform. Report mean per-ensemble descriptors; these are chosen illustrative families, not an empirical classifier or a statistical significance test.

| Family | Mean Rhat | Mean plug-in A | Mean bias-corrected pair-direction score | Mean bias-corrected A |
|---|---:|---:|---:|---:|
| uniform | 0.079593 | 0.008079 | 0.499839 | 0.000269 |
| singleLobe | 0.917315 | 0.597332 | 0.920136 | 0.594161 |
| opposedLobes | 0.076893 | 0.596759 | 0.500048 | 0.593584 |
| planarBand | 0.078381 | 0.250850 | 0.500013 | 0.244951 |

The opposed mixture and uniform sphere have nearly identical mean net directionality, but substantially different second-order anisotropy. This distinction is useful only under declared measurement/probability assumptions. The tensor cannot identify every multimodal distribution.

## 2. Signed directional uncertainty relative to the actual origin plane

Let n0 be the inherited oriented unit normal and X=n0 dot U the signed normal component of a candidate direction, not a spatial displacement. Then

    mu_n = n0 dot m
    E[X²] = n0^T M n0
    sigma_n² = n0^T Sigma n0.

For mu_n>0, the one-sided probability bound is

    P(X>0) >= mu_n²/(mu_n²+sigma_n²).

This follows from Cantelli's inequality or from E[X] <= E[max(X,0)] <= sqrt(E[X²] P(X>0)) by Cauchy-Schwarz. For mu_n<0 use -X to bound negative-normal probability. Zero mean gives no informative sign bound from this expression; a zero normal component is not a positive/negative departure. The sign condition applies to candidate initial directions of smooth arcs at an attachment on the plane, not entire curves. The covariance is dimensionless directional uncertainty, not Maximum Delta or spatial variance. No physical directional dynamics are implied.

Under a common proper rotation R of all data and the inherited normal, m'=Rm, M'=RMR^T and Sigma'=RSigma R^T. Therefore R_Q,A_Q,mu_n and sigma_n² are unchanged. The executed weighted checks had maximum pair-identity discrepancy 8.881784197001252e-16 and rotation discrepancy 9.992007221626409e-16; all 444 positive-mean examples satisfied the sign bound. The minimum slack was 0.32243098102004275, illustrating that the bound may be loose.

## 3. Compound geometric exclusion as an information measure

For an explicitly specified prior measure P and hard admissibility event H with P(H)>0, define an information descriptor I_Q(H)=-log2 P(H) bits. The posterior P(.|H) has density indicator(H)/P(H) relative to P, giving the exact relative entropy D_KL(P(.|H)||P)=I_Q(H) in bits. This is the information of a hard restriction relative to a declared prior, not quantum entropy, a universal coherence measure, or a guarantee of lower entropy in every marginal distribution.

For H1,H2 with positive joint mass:

    I_Q(H1 intersect H2) = -log2 P(H1) -log2 P(H2|H1).

Do not multiply marginal survival probabilities unless the restriction events are independent under the measure. Repeating exactly the same hard restriction adds zero information. A zero-mass event must be represented as no-match/undefined conditioning, not an arbitrarily normalized posterior or a successful infinite-certainty result. A zero-measure exact equality observation may need an explicit likelihood or other conditioning model instead of a hard event.

Example: isotropic sphere, two strict positive-hemisphere restrictions with oriented normal directions separated by theta in [0,pi]. The first has mass 1/2; the intersection is a spherical lune of angle pi-theta, area 2(pi-theta) on the unit sphere. Thus P(H1 intersect H2)=(pi-theta)/(2pi). The surviving probability depends on actual overlap, not merely number of restrictions. Normals describe abstract independent geometric conditions expressed in a common frame; the inherited origin plane is not replaced. At theta=pi, both strict inequalities are incompatible.

| Normal separation degrees | Exact surviving mass | Numerical mass | Information bits (numerical) |
|---:|---:|---:|---:|
| 0 | 0.50000000 | 0.50000000 | 1.000000 |
| 15 | 0.45833333 | 0.45840454 | 1.125307 |
| 30 | 0.41666667 | 0.41674805 | 1.262753 |
| 60 | 0.33333333 | 0.33332825 | 1.584985 |
| 90 | 0.25000000 | 0.25001526 | 1.999912 |
| 120 | 0.16666667 | 0.16673279 | 2.584390 |
| 150 | 0.08333333 | 0.08337402 | 3.584258 |
| 165 | 0.04166667 | 0.04167175 | 4.584786 |
| 180 | 0.00000000 | 0.00000000 | undefined (empty) |

Executed equal-area midpoint Fibonacci lattice of 65536 directions. Max absolute area-fraction discrepancy 0.00008138020833331483, tolerance .001. Max sequential information discrepancy 8.881784197001252e-16 bits, tolerance 1e-12. This deterministic numerical integration is illustrative; the lune formula is exact.

## 4. Prime-range implications

For fixed prime angular regions B_i that partition the full sphere (including any residual tail), let prior masses p_i=P(B_i). After a hard restriction H, retain q_i=P(B_i intersect H)/P(H). Report excluded prior mass 1-P(H), conditional band probabilities and remaining support separately. No reset of the inherited reference frame or silent deletion of azimuth. If only p_i are known, the intersection masses may be unidentifiable: within-band geometry and directional probability still matter.

The prime-band Shannon entropy -sum q_i log2 q_i is not the same as the information gain I_Q. It can increase when support is restricted: a prior with band masses [0.9,0.1] that retains mass 0.1 from each band has posterior [0.5,0.5]. Its band entropy increases from approximately 0.469 to 1 bit although 80% of prior mass was excluded and I_Q=log2(5). This arithmetic counterexample demonstrates that conditioning need not concentrate probabilities into lower primes or reduce marginal entropy. A prime partition may be useful as a representation, but these identities do not depend on primality and do not establish a prime advantage.

## 5. Verification status

5,463 individual assertions passed in the executed research session; repeated mathematical checks rather than independent experiments. Counts: {"pair moment identities":1000,"normalized tensor trace":1000,"moment descriptor ranges":1000,"directional variance nonnegative":1000,"common frame rotation invariance":1000,"Cantelli positive-normal lower bound":444,"hemisphere intersection quadrature":9,"conditional information additivity":8,"empty support explicit":1,"moment ambiguity example":1}. The full code below reproduces the numerical summaries. No empirical validation, intrinsic coherence calibration, physical Critical Delta rule or general prime-specific probability advantage. Next: retain tensor eigenstructure and conditional moments per prime shell, compare multivariate/multimodal spherical probability models on held-out abstract data, and test ambiguity of within-band summaries and correlated constraints. Consider abstract joint descriptors of B, eccentricity, and Delta amplitude only with a declared joint measure and geometry; do not infer them from directional covariance alone.

## 6. Reproduction

JavaScript executed in-session and repeated before archiving. Standalone runtime and live website deployment not independently verified.

```js
function exercise(){
 const pi=Math.PI,dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),norm=a=>Math.hypot(...a),add=(a,b)=>a.map((x,i)=>x+b[i]),scale=(a,k)=>a.map(x=>x*k),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],unit=a=>scale(a,1/norm(a));
 const counts={};function check(k,ok){if(!ok)throw Error(k);counts[k]=(counts[k]||0)+1}
 function rng(seed){let a=seed>>>0;return()=>{a=(a+0x6D2B79F5)>>>0;let t=a;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}}
 const r=rng(0x514d4f4d);
 function sphere(){const z=2*r()-1,p=2*pi*r(),h=Math.sqrt(1-z*z);return [h*Math.cos(p),h*Math.sin(p),z]}
 function rot(v,n,t){return add(add(scale(v,Math.cos(t)),scale(cross(n,v),Math.sin(t))),scale(n,dot(v,n)*(1-Math.cos(t))))}
 function moments(v,w){const total=w.reduce((s,x)=>s+x,0),m=[0,0,0],M=Array(9).fill(0);for(let i=0;i<v.length;i++){const a=v[i],p=w[i]/total;for(let j=0;j<3;j++){m[j]+=p*a[j];for(let k=0;k<3;k++)M[3*j+k]+=p*a[j]*a[k]}}const R2=dot(m,m),trM2=dot(M,M);return {m,M,R:Math.sqrt(R2),pairDirectional:(1+R2)/2,anisotropy:(3*trM2-1)/2,trM2}}
 function normalStats(s,n){const mu=dot(s.m,n);let second=0;for(let j=0;j<3;j++)for(let k=0;k<3;k++)second+=n[j]*s.M[3*j+k]*n[k];const variance=Math.max(0,second-mu*mu);return {mu,second,variance,positiveLower:mu>0?mu*mu/second:0}}
 const xyz=[[1,0,0],[0,1,0],[0,0,1]],neg=a=>scale(a,-1),axes=[...xyz,...xyz.map(neg)],tetra=[[1,1,1],[1,-1,-1],[-1,1,-1],[-1,-1,1]].map(unit);
 const examples={};
 for(const [key,v] of [["aligned",[xyz[0]]],["opposed",[xyz[0],neg(xyz[0])]],["plane",[xyz[0],xyz[1],neg(xyz[0]),neg(xyz[1])]],["sixAxes",axes],["tetrahedron",tetra]]){
  const s=moments(v,v.map(()=>1));examples[key]={R:s.R,pairDirectional:s.pairDirectional,anisotropy:s.anisotropy,M:s.M};
 }
 let maxPairError=0,maxRotationError=0,minSignSlack=1,positiveCases=0;
 for(let t=0;t<1000;t++){
  const v=Array.from({length:24},sphere),w=v.map(()=>.01+r()),s=moments(v,w),ws=w.reduce((a,b)=>a+b,0),n=sphere(),axis=sphere(),ang=2*pi*r(),v2=v.map(a=>rot(a,axis,ang)),n2=rot(n,axis,ang),s2=moments(v2,w),a=normalStats(s,n),b=normalStats(s2,n2);
  let q=0,qq=0,actualPositive=0;
  for(let i=0;i<v.length;i++){if(dot(v[i],n)>0)actualPositive+=w[i]/ws;for(let j=0;j<v.length;j++){const c=dot(v[i],v[j]),p=w[i]*w[j]/(ws*ws);q+=p*c;qq+=p*c*c}}
  const er=Math.max(Math.abs(q-s.R*s.R),Math.abs(qq-s.trM2));maxPairError=Math.max(maxPairError,er);
  check("pair moment identities",er<1e-12);check("normalized tensor trace",Math.abs(s.M[0]+s.M[4]+s.M[8]-1)<1e-12);check("moment descriptor ranges",s.R>=0&&s.R<=1+1e-12&&s.anisotropy>=-1e-12&&s.anisotropy<=1+1e-12);check("directional variance nonnegative",a.second-a.mu*a.mu>=-1e-12);
  const e=Math.max(Math.abs(s.R-s2.R),Math.abs(s.anisotropy-s2.anisotropy),Math.abs(a.mu-b.mu),Math.abs(a.second-b.second));maxRotationError=Math.max(maxRotationError,e);check("common frame rotation invariance",e<1e-12);
  if(a.mu>0){positiveCases++;minSignSlack=Math.min(minSignSlack,actualPositive-a.positiveLower);check("Cantelli positive-normal lower bound",actualPositive>=a.positiveLower-1e-12)}
 }
 function vMF(mu,k){const z=1+Math.log1p(-r()*(-Math.expm1(-2*k)))/k,p=2*pi*r(),h=Math.sqrt(Math.max(0,1-z*z)),a=unit(cross(mu,Math.abs(mu[2])<.9?[0,0,1]:[0,1,0])),b=cross(mu,a);return add(scale(mu,z),add(scale(a,h*Math.cos(p)),scale(b,h*Math.sin(p))))}
 const ensembles={},N=1000,n=128;
 for(const kind of ["uniform","singleLobe","opposedLobes","planarBand"]){
  const sums={R:0,anisotropy:0,unbiasedPair:0,unbiasedAnisotropy:0};
  for(let i=0;i<N;i++){
   const axis=sphere(),a=unit(cross(axis,Math.abs(axis[2])<.9?[0,0,1]:[0,1,0])),b=cross(axis,a);
   const v=Array.from({length:n},()=>{if(kind==="uniform")return sphere();if(kind==="singleLobe")return vMF(axis,12);if(kind==="opposedLobes")return vMF(r()<.5?axis:neg(axis),12);const z=.1*(2*r()-1),phi=2*pi*r(),h=Math.sqrt(1-z*z);return add(scale(axis,z),add(scale(a,h*Math.cos(phi)),scale(b,h*Math.sin(phi))))});
   const s=moments(v,v.map(()=>1));sums.R+=s.R/N;sums.anisotropy+=s.anisotropy/N;sums.unbiasedPair+=(1+(n*s.R*s.R-1)/(n-1))/2/N;sums.unbiasedAnisotropy+=(3*(n*s.trM2-1)/(n-1)-1)/2/N;
  }ensembles[kind]=sums;
 }
 const Ngrid=65536,grid=Array.from({length:Ngrid},(_,i)=>{const z=1-2*(i+.5)/Ngrid,p=i*pi*(3-Math.sqrt(5)),h=Math.sqrt(1-z*z);return [h*Math.cos(p),h*Math.sin(p),z]});
 const angles=[0,15,30,60,90,120,150,165,180],hemispheres=[];
 let maxAreaError=0,maxInformationError=0;
 for(const degrees of angles){
  const theta=degrees*pi/180,n0=[0,0,1],n1=[Math.sin(theta),0,Math.cos(theta)];let first=0,second=0,both=0;for(const p of grid){const h0=dot(p,n0)>0,h1=dot(p,n1)>0;first+=+h0;second+=+h1;both+=+(h0&&h1)}
  const a=first/Ngrid,b=second/Ngrid,c=both/Ngrid,theory=(pi-theta)/(2*pi),err=Math.abs(c-theory);maxAreaError=Math.max(maxAreaError,err);check("hemisphere intersection quadrature",err<.001);
  let bits=null,seq=null,conditional=null;if(both>0){conditional=both/first;bits=-Math.log2(c);seq=-Math.log2(a)-Math.log2(conditional);const er=Math.abs(bits-seq);maxInformationError=Math.max(maxInformationError,er);check("conditional information additivity",er<1e-12)}else check("empty support explicit",degrees===180);
  hemispheres.push({degrees,theory,estimate:c,conditional,bits,independentAssumption:a*b});
 }
 check("moment ambiguity example",Math.abs(examples.sixAxes.R-examples.tetrahedron.R)<1e-12&&Math.abs(examples.sixAxes.anisotropy-examples.tetrahedron.anisotropy)<1e-12);
 return {seed:"0x514d4f4d",counts,total:Object.values(counts).reduce((s,x)=>s+x,0),examples,randomWeightedFixtures:1000,maxPairError,maxRotationError,positiveCases,minSignSlack,ensembles:{replicatesPerFamily:N,observations:n,results:ensembles},hemispheres:{gridSize:Ngrid,maxAreaError,maxInformationError,rows:hemispheres}};
}
console.log(JSON.stringify(exercise(),null,2));
```
