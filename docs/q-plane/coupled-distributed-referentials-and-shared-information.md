# Q-Plane — coupled distributed referentials and shared information

Research continuation, 2026-12-06 Alaska. Base revision c23609ec698d9188cc6966a45dc3d825db2ea2e5. [Bound distributed referentials](bound-referentials-and-force-information.md) · [Target-centred observations](target-centered-relative-influence.md) · [Population covariance](population-coherence-and-information-exclusion.md) · [Quantum observability](quantum-measurement-and-joint-range-observability.md).

Status: proposed Q observation-layer descriptors using established covariance, canonical correlation, conditional probability and information theory. Executed abstract dimensionless mathematical and statistical fixtures. No physical interaction model, radiation–lattice calculation, atomic potential, source selection, apparatus, collection optimization or empirical physical validation. Retain the original traversal plane and original Delta, B and Strange Entry definitions; this work is not a replacement.

## 1. Joint uncertainty rather than independent clouds

For two jointly observed compatible classical random vectors X,Y with finite second moments and specified provenance, define marginal covariance blocks Cxx,Cyy and cross covariance Cxy=E[(X-mux)(Y-muy)^T], Cyx=Cxy^T. The full covariance is symmetric positive semidefinite. The same marginal covariance blocks permit different cross blocks, subject to joint positive semidefiniteness. If X,Y are vectors in different spaces, do not subtract them or interpret their coordinates as spatial directions unless an independently defined mapping makes that operation meaningful.

For coordinates representing the same type of quantity in a common basis, Cov(Y-X)=Cyy+Cxx-Cyx-Cxy. This can be small for strongly shared motion even when individual clouds are broad. The original spatial Delta and an equilibrium displacement are separate quantities. These covariance identities apply to specified observed probability distributions, not a declaration of exact simultaneous quantum trajectories. Incompatible quantum measurements do not generally admit an unrestricted joint classical distribution.

## 2. Canonical correlation modes

If marginal covariance matrices are positive definite, whiten and compute W=Cxx^(-1/2) Cxy Cyy^(-1/2). Its singular values r_i are canonical correlations in [0,1]. The left/right singular vectors identify matched linear combinations of standardized observations. They need not be directions in physical space, and their signs are not independently determined. Repeated singular values make individual axes nonunique; rank-deficient marginal covariance requires restriction to supported subspaces or an explicitly justified regularization. Canonical correlations are invariant under invertible linear changes of coordinates of X and Y separately (the canonical axes must be mapped back correctly). Cholesky whitening is an equivalent implementation for the singular values.

Proposed Q mutual-coherence record: retain the cross-covariance, canonical correlation spectrum, basis/units, marginal uncertainty, sample provenance, and estimation uncertainty. No single universal coherence score; do not conflate this with phase, intrinsic C_Delta, peak B, force, or causal interaction strength.

For centered jointly Gaussian X,Y with Cxx nonsingular,

    E[Y|X]=muy+Cyx Cxx^(-1)(X-mux)
    Cov(Y|X)=Cyy-Cyx Cxx^(-1) Cxy.

For general finite-second-moment variables the same linear coefficient is the optimal linear least-squares predictor; the Schur complement describes the unconditional residual covariance of that linear predictor, not necessarily the conditional covariance at a specific X. For Gaussian states with positive definite joint covariance, the mutual information in bits is

    I(X;Y)= (1/2) log2(det(Cyy)/det(Cov(Y|X)))
           = -(1/2) sum_i log2(1-r_i^2).

This quantifies statistical information shared, not energy, force, causal direction or quantum mutual information. Perfect canonical correlation is a singular continuous limit (the nonsingular formula does not apply at r_i=1). Non-Gaussian dependencies can be missed by all linear cross-covariance measures.

References: [On the Distribution of the Information Density of Gaussian Random Vectors, section 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC9323744/); [Individual Resting-State Brain Networks enabled by Massive Multivariate Conditional Mutual Information, equations 2.7–2.9](https://pmc.ncbi.nlm.nih.gov/articles/PMC7593831/). These are established mathematical methods; no domain-specific physical results are transferred.

## 3. Executed mathematical and statistical fixtures

Random seed 0x51434f56, Mulberry32, Box–Muller normal samples. 1000 positive-definite two-dimensional paired Gaussian covariance constructions. Start with identity marginal covariance and diagonal cross-covariance r1,r2 (r1 in [0.1,0.95), r2 in [0.05,r1)), apply independently invertible random rotations and positive coordinate scales. Test recovered canonical correlations, Schur complement, information determinant identity, positive definiteness and least-squares residual orthogonality. 5001 repeated assertions passed including the explicit nonlinear counterexample; numerical maxima below.

A separate held-out benchmark uses 250 independent transformed Gaussian configurations with true canonical spectrum [0.9,0.4]; 256 paired observations to fit sample means and covariance per configuration, then 512 independent paired observations to evaluate the fitted conventional least-squares predictor. Compare a mean-only predictor trained on the same samples and an oracle using known generating parameters (not an equal-information competitor). The predictor uses X observed at inference; the baseline does not use its information. Per-coordinate MSE is pooled across random coordinate scales, so values are particular to this generator.

| Metric | Result |
|---|---:|
| Mean recovered canonical correlation 1 | 0.900304 |
| Mean recovered canonical correlation 2 | 0.394402 |
| Mean absolute errors (1,2) | 0.009411, 0.046213 |
| True Gaussian information (bits) | 1.323734 |
| Mean plug-in information (bits) | 1.330893 |
| Mean-only held-out MSE | 2.612307 |
| Fitted linear held-out MSE | 1.398074 |
| Oracle held-out MSE | 1.378249 |
| Fitted reduction relative to mean-only | 46.48% |

This is an intentionally well-specified Gaussian exercise. The Q record uses conventional CCA/regression, so no algorithmic superiority over those methods is claimed. True population identities do not eliminate sampling uncertainty or bias. No confidence interval or distribution-shift test is supplied.

## 4. Mutual dependence is not reciprocal causation

For standardized scalar Gaussian variables and 0<rho<1, three different causal constructions have exactly the same joint observational distribution:

    A: X=e1; Y=rho*X+sqrt(1-rho^2)*e2.
    B: Y=e1; X=rho*Y+sqrt(1-rho^2)*e2.
    C: X=sqrt(rho)*Z+sqrt(1-rho)*e1;
       Y=sqrt(rho)*Z+sqrt(1-rho)*e2.

Each model has independent standard-normal disturbances e1,e2 (and Z for C). In C neither X nor Y causes the other in the declared construction; they share a common cause. Each has unit marginal variance and correlation rho. Thus no function of their joint observational distribution can distinguish these constructions. With observed Z in C, the remaining conditional correlation is zero. This is not a general recipe for discovering causality: conditioning on an inappropriate variable can introduce bias, and unobserved drivers may remain.

Executed 60000 independently generated pairs for each model with rho=0.8:

| Model | Sample correlation |
|---|---:|
| forward | 0.800476 |
| reverse | 0.799656 |
| commonDriver | 0.800264 |
| Common-driver model after conditioning on its known Z | 0.004900 |

A separate exact discrete example: X uniformly {-1,0,+1}, Y=X². Cov(X,Y)=0 but Y is determined by X, with mutual information H(Y)=0.918296 bits. This illustrates the limits of linear coherence descriptors outside the Gaussian family.

## 5. Q integration and next research

The owner insight that distributed references may both change motivates preserving a joint observation record rather than attributing every deviation to one moving system. Retain inherited frame, source/target identity, pairing/time convention, shared environmental covariates when justified, joint probability, and independent state/response definitions. Do not infer causality, actual microscopic interactions, physical force, or reciprocal feedback from cross-correlation alone.

Potential next abstract investigations: time-lagged statistical relationships, stability of joint covariance under changes of reference and noise, nonlinear dependence, multiple correlated observations, and cross-domain contextual/graph data. Compare standard methods at equal information and compute budgets. Prime ranges may encode uncertainty if the partition and measure are declared; no prime-specific advantage or force falloff follows from these identities. No actual radiation response is calculated. The covariance and regression examples are not simulations of a material, detector or particle interaction.

## 6. Verification and reproduction

| Assertion | Count | Maximum numerical residual |
|---|---:|---:|
| canonical correlation invariance | 1000 | 5.551115123125783e-16 |
| conditional covariance Schur complement | 1000 | 2.4424906541753444e-15 |
| Gaussian information determinant identity | 1000 | 3.9968028886505635e-15 |
| least-squares residual orthogonality | 1000 | 1.3322676295501878e-15 |
| conditional covariance positive definite | 1000 | 0 |
| nonlinear dependence can have zero covariance | 1 | 0 |

Executed in-session. Repeated assertions are not independent empirical experiments. Standalone execution and live website deployment not independently verified.

```js
function exercise(){
 const sum=a=>a.reduce((s,v)=>s+v,0),dot=(a,b)=>sum(a.map((x,i)=>x*b[i])),T=A=>A[0].map((_,j)=>A.map(r=>r[j])),mm=(A,B)=>A.map(a=>T(B).map(b=>dot(a,b))),mv=(A,x)=>A.map(a=>dot(a,x)),sub=(A,B)=>A.map((r,i)=>r.map((v,j)=>v-B[i][j])),det=A=>A[0][0]*A[1][1]-A[0][1]*A[1][0],inv=A=>{const d=det(A);return [[A[1][1]/d,-A[0][1]/d],[-A[1][0]/d,A[0][0]/d]]},I=[[1,0],[0,1]],diag=(a,b)=>[[a,0],[0,b]],rot=t=>[[Math.cos(t),-Math.sin(t)],[Math.sin(t),Math.cos(t)]],maxdiff=(A,B)=>Math.max(...sub(A,B).flat().map(Math.abs)),trace=A=>A[0][0]+A[1][1];
 const counts={},errors={};function check(k,e,t=1e-10){if(!Number.isFinite(e)||e>t)throw Error(k+": "+e);counts[k]=(counts[k]||0)+1;errors[k]=Math.max(errors[k]||0,e)}
 function rng(seed){let a=seed>>>0;return()=>{a=(a+0x6D2B79F5)>>>0;let t=a;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}}
 const r=rng(0x51434f56),normal=()=>Math.sqrt(-2*Math.log(Math.max(r(),1e-15)))*Math.cos(2*Math.PI*r());
 function chol(A){const a=Math.sqrt(A[0][0]),b=A[1][0]/a,c=Math.sqrt(A[1][1]-b*b);return [[a,0],[b,c]]}
 function cca(X,Y,C){const W=mm(mm(inv(chol(X)),C),T(inv(chol(Y)))),M=mm(W,T(W)),disc=Math.hypot(M[0][0]-M[1][1],2*M[0][1]);return [Math.sqrt(Math.max(0,(trace(M)+disc)/2)),Math.sqrt(Math.max(0,(trace(M)-disc)/2))]}
 const info=rs=>-.5*sum(rs.map(v=>Math.log2(1-v*v)));
 function randomMap(){return mm(mm(rot(2*Math.PI*r()),diag(.5+2*r(),.5+2*r())),rot(2*Math.PI*r()))}
 const analyticN=1000;for(let i=0;i<analyticN;i++){
  const r1=.1+.85*r(),r2=.05+r()*(r1-.05),A=randomMap(),B=randomMap(),D=diag(r1,r2),X=mm(A,T(A)),Y=mm(B,T(B)),C=mm(mm(A,D),T(B)),got=cca(X,Y,C),S=sub(Y,mm(mm(T(C),inv(X)),C)),expected=mm(mm(B,diag(1-r1*r1,1-r2*r2)),T(B)),pred=mm(T(C),inv(X));
  check("canonical correlation invariance",Math.max(Math.abs(got[0]-r1),Math.abs(got[1]-r2)));
  check("conditional covariance Schur complement",maxdiff(S,expected));
  check("Gaussian information determinant identity",Math.abs(info(got)-.5*Math.log2(det(Y)/det(S))));
  check("least-squares residual orthogonality",maxdiff(mm(pred,X),T(C)));
  check("conditional covariance positive definite",Math.max(0,-S[0][0],-det(S)));
 }
 function fit(samples){let mx=[0,0],my=[0,0];const n=samples.length;for(const {x,y} of samples)for(let j=0;j<2;j++){mx[j]+=x[j]/n;my[j]+=y[j]/n}
  const X=[[0,0],[0,0]],Y=[[0,0],[0,0]],C=[[0,0],[0,0]];
  for(const {x,y} of samples)for(let i=0;i<2;i++)for(let j=0;j<2;j++){X[i][j]+=(x[i]-mx[i])*(x[j]-mx[j])/n;Y[i][j]+=(y[i]-my[i])*(y[j]-my[j])/n;C[i][j]+=(x[i]-mx[i])*(y[j]-my[j])/n}
  return {mx,my,X,Y,C,J:mm(T(C),inv(X))}
 }
 const cases=250,trainN=256,testN=512,rhos=[.9,.4],benchmark={cases,trainN,testN,trueCanonical:rhos,meanEstimatedCanonical:[0,0],meanAbsCanonicalError:[0,0],meanEstimatedInfo:0,baselineSSE:0,fittedSSE:0,oracleSSE:0,testPoints:cases*testN};
 for(let i=0;i<cases;i++){
  const A=randomMap(),B=randomMap(),D=diag(...rhos),oracle=mm(mm(B,D),inv(A));
  function draw(){const a=[normal(),normal()],b=a.map((v,j)=>rhos[j]*v+Math.sqrt(1-rhos[j]**2)*normal());return {x:mv(A,a),y:mv(B,b)}}
  const f=fit(Array.from({length:trainN},draw)),est=cca(f.X,f.Y,f.C);for(let j=0;j<2;j++){benchmark.meanEstimatedCanonical[j]+=est[j]/cases;benchmark.meanAbsCanonicalError[j]+=Math.abs(est[j]-rhos[j])/cases}
  benchmark.meanEstimatedInfo+=info(est)/cases;
  for(let j=0;j<testN;j++){const {x,y}=draw(),p=mv(f.J,x.map((v,k)=>v-f.mx[k])).map((v,k)=>v+f.my[k]),o=mv(oracle,x);benchmark.baselineSSE+=sum(y.map((v,k)=>(v-f.my[k])**2));benchmark.fittedSSE+=sum(y.map((v,k)=>(v-p[k])**2));benchmark.oracleSSE+=sum(y.map((v,k)=>(v-o[k])**2))}
 }
 benchmark.heldOutMSE={independentMean:benchmark.baselineSSE/(2*benchmark.testPoints),fittedLinear:benchmark.fittedSSE/(2*benchmark.testPoints),oracle:benchmark.oracleSSE/(2*benchmark.testPoints)};benchmark.relativeMseReduction=1-benchmark.fittedSSE/benchmark.baselineSSE;delete benchmark.baselineSSE;delete benchmark.fittedSSE;delete benchmark.oracleSSE;
 const scalarCases=60000,rho=.8,models={forward:[],reverse:[],commonDriver:[]};
 for(let i=0;i<scalarCases;i++){const a=normal(),b=normal(),c=normal(),d=normal(),z=normal(),e=normal(),f=normal();models.forward.push([a,rho*a+Math.sqrt(1-rho*rho)*b]);models.reverse.push([rho*c+Math.sqrt(1-rho*rho)*d,c]);models.commonDriver.push([Math.sqrt(rho)*z+Math.sqrt(1-rho)*e,Math.sqrt(rho)*z+Math.sqrt(1-rho)*f,z])}
 function cov(data){const n=data.length,k=data[0].length,m=Array(k).fill(0);for(const row of data)for(let i=0;i<k;i++)m[i]+=row[i]/n;const C=Array.from({length:k},()=>Array(k).fill(0));for(const row of data)for(let i=0;i<k;i++)for(let j=0;j<k;j++)C[i][j]+=(row[i]-m[i])*(row[j]-m[j])/n;return C}
 const corr=C=>C[0][1]/Math.sqrt(C[0][0]*C[1][1]),observed=Object.fromEntries(Object.entries(models).map(([k,v])=>[k,corr(cov(v))])),S=cov(models.commonDriver),partial=(S[0][1]-S[0][2]*S[1][2]/S[2][2])/Math.sqrt((S[0][0]-S[0][2]**2/S[2][2])*(S[1][1]-S[1][2]**2/S[2][2]));
 const discrete=[[-1,1],[0,0],[1,1]],meanY=2/3,nonlinear={covariance:sum(discrete.map(([x,y])=>x*(y-meanY)))/3,mutualInfoBits:-((2/3)*Math.log2(2/3)+(1/3)*Math.log2(1/3))};check("nonlinear dependence can have zero covariance",Math.abs(nonlinear.covariance));
 return {seed:"0x51434f56",analyticN,counts,errors,total:sum(Object.values(counts)),benchmark,causalAmbiguity:{samplesPerModel:scalarCases,theoreticalCorrelation:rho,observed,conditionalCommonDriver:partial},nonlinear};
}
console.log(JSON.stringify(exercise(),null,2));
```
