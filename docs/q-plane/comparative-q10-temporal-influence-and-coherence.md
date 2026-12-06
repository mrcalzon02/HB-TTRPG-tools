# Q10 — mutual influence, temporal coherence and predictive identifiability

Research continuation, December 2026 Alaska. Base revision b9c5fe30e04b0319e51cf88798907648bed17979. [Comparative register](comparative-mathematics-research-register.md) · [Coupled distributed referentials](coupled-distributed-referentials-and-shared-information.md) · [Q09 higher-order dependence](comparative-q09-distributed-referentials.md) · [Q05 succession](comparative-q05-referential-succession.md).

Status: conventional temporal probability, regression and information mathematics with executed abstract synthetic comparisons. No physical interaction law, radiological or material model, source or collection design, empirical causal conclusion or physical validation. All variables are dimensionless compatible classical time series, not particle trajectories. Preserve the original Q attachment identities, inherited traversal plane, signed Delta, B, Strange Entry and typed coherence. The proposed temporal record is separate from intrinsic geometry.

## 1. Lag, prediction and attribution

For jointly weakly stationary scalar series X,Y with finite second moments, define C_XY(k)=Cov(X_t,Y_(t+k)). Then C_YX(-k)=C_XY(k) by symmetry and stationarity. The relation extends to vector series with transpose. Neither a lagged covariance peak nor a positive prediction improvement establishes physical direction of influence.

Let A_t be the chosen history of Y, B_t the history of X, and Z_t other declared past covariates. Define an optional directed predictive score G(X->Y | Z)=0.5 log2(MSE(Y | A,Z)/MSE(Y | A,B,Z)). For population optimal conditional means, the restricted prediction error cannot be smaller than the expanded error: the law of total variance gives the improvement E[(E[Y|A,B,Z]-E[Y|A,Z])²]. In a jointly Gaussian model with nonsingular conditional covariance, both conditional variances are constant and the score equals conditional mutual information in bits. Otherwise the MSE ratio is not generally mutual information. In finite held-out data the score can be negative because extra terms overfit, misspecify or fail under shift. It measures a difference in predictive performance, not a physical transfer coefficient, force, or interventional effect. This is conventional Granger-style prediction comparison with explicit model and lag conventions; the Q contribution is a possible typed record of source/target, timestamp, histories, conditioning set, prediction score, uncertainty, and scope.

A raw lag peak may reflect autocorrelation, shared drivers, feedback, synchronous disturbances or a true delay. The relevant timestamp convention, sampling resolution, missing observations and dependence structure matter. A lag estimate or conditional score is not a universal Q influence or coherence scalar.

## 2. Exact observational ambiguity

Let 0<rho<1. Model A: X_t=U_t, Y_(t+1)=rho U_t+sqrt(1-rho²)V_t. Model B: X_t=sqrt(rho)Z_t+sqrt(1-rho)E_t, Y_(t+1)=sqrt(rho)Z_t+sqrt(1-rho)F_t. All named innovations independent standard Gaussian across variables and time in their respective models.

Both observed processes have the same complete Gaussian joint law: unit variances, independent across distinct paired times, and only cross covariance rho between X_t and Y_(t+1). Thus even all observational time series distributions agree. Model A specifies a direct dependency; Model B specifies a latent common cause. They cannot be distinguished from X,Y observations alone. If Z_t is separately observed in Model B, the conditional covariance is zero. Under the observed Gaussian law, the exact predictive score from X_t is -0.5 log2(1-rho²)=0.73697 bits for rho=.8. In a 50,000-pair simulation per model, observed correlations were 0.80061 and 0.79896; conditional correlation given Z in Model B was 0.00252. The proof follows from equality of Gaussian laws, not from sample correlation closeness.

## 3. Comparative protocol

Seeds 0x51543130 and 0x51543131 (Mulberry32/Box-Muller), 80 independent paired model-evaluation tasks per family. Each has separate training and testing trajectories with 512 and 512 evaluable time points after 160 burn-in and 4 history samples. No cross-boundary lag leakage. Same training and test observations for all methods within a task. Each forecast is one-step-ahead using actual observed past (not recursive multistep prediction). Lag history length 4 fixed before evaluation. Every series has independent Gaussian innovations of variance 1 except the explicitly shared-innovation and standardized nonlinear X cases below. Independent Z always follows .7 Z_(t-1)+innovation. All initial values zero before burn-in. These are arbitrary synthetic statistical choices, not physical quantities.

- independent: X=.65 Xprev+noise, Y=.55 Yprev+noise.
- delayed: X unchanged, Y=.45 Yprev+.75 X_(t-2)+noise.
- reciprocal: X=.45 Xprev+.42 Y_(t-1)+noise, Y=.4 Yprev+.58 X_(t-2)+noise.
- sharedDriver: X=.4 Xprev+.9 Z_(t-1)+noise, Y=.4 Yprev+.9 Z_(t-3)+noise. Z is observable only for the explicitly conditioned methods.
- sharedInnovation: independent-series recurrences, but innovation Y=.8 innovation X+.6 independent noise.
- nonlinear: X=.55 Xprev+sqrt(1-.55²)noise, Y=.45 Yprev+.8 (X_(t-2)²-1)+noise.
- signShift: delayed generator during training, sign of X lag coefficient reversed during independent test generation. This intentionally violates invariant-model assumptions; oracle uses the correct test generator.

Six OLS models use an intercept, last four target lags, and optional last four source lags, Z lags and/or separate squared target/source lag features. No polynomial cross products or model selection; this is a limited nonlinear basis, not a general nonlinear predictor. Compare nested model pairs at identical covariate availability: own vs both, ownZ vs bothZ, ownQuadratic vs bothQuadratic. Comparisons with Z vs without Z use different conditioning information, not equal-information algorithm superiority. Fit only training samples, evaluate on independent held-out trajectories. No tuning on test outcomes. All methods conventional; a Q implementation with the same features and least-squares solution is equivalent. Normal equations with pivoted elimination are adequate for these fixtures; robust QR/SVD preferred for ill-conditioned data. No timing, RAM or statistical-significance benchmark. The known-generator conditional mean is a descriptive oracle using all causal-generator past inputs including Z where applicable, not a fitted competitor. Under sign shift it knows the test regime.

| Model | Fitted coefficients (including intercept) |
|---|---:|
| own | 5 |
| both | 9 |
| ownZ | 9 |
| bothZ | 13 |
| ownQuadratic | 9 |
| bothQuadratic | 17 |

## 4. Temporal correlation diagnostic

Mean absolute sample Pearson correlation for each lag on held-out sequences; peak lag determined from the mean absolute correlation profile over lags -4..4. Positive lag means X leads Y in the pair X_t,Y_(t+k). The use of absolute correlation deliberately hides sign; keep signed lag curves in an application. Lag reciprocity checked on identical paired samples, including nonstationary realizations as a sample identity.

| Family | Peak lag | Mean abs correlation at peak |
|---|---:|---:|
| independent | -3 | 0.05459 |
| delayed | 2 | 0.74356 |
| reciprocal | 2 | 0.77582 |
| sharedDriver | 2 | 0.73293 |
| sharedInnovation | 0 | 0.78910 |
| nonlinear | 2 | 0.08582 |
| signShift | 2 | 0.74537 |

## 5. Held-out results

Mean per-task predictive score 0.5 log2(restricted MSE/expanded MSE); positive is improvement. Source Y->X is target X; source X->Y is target Y. These are descriptive scores, not p-values, conditional mutual information estimates for arbitrary models, or causal inference. The independent held-out trajectories themselves contain temporally dependent samples. No confidence intervals on replicate means were computed.

| Family | X->Y linear | X->Y conditioned on Z | X->Y quadratic | Y->X linear | Y->X conditioned on Z | Y->X quadratic |
|---|---:|---:|---:|---:|---:|---:|
| independent | -0.00538 | -0.00548 | -0.01267 | -0.00562 | -0.00564 | -0.01224 |
| delayed | 0.39061 | 0.38949 | 0.38321 | -0.00487 | -0.00486 | -0.01192 |
| reciprocal | 0.24136 | 0.24209 | 0.23159 | 0.12598 | 0.12641 | 0.12119 |
| sharedDriver | 0.25673 | -0.00637 | 0.25060 | -0.00474 | -0.00494 | -0.01084 |
| sharedInnovation | -0.00594 | -0.00608 | -0.01183 | -0.00407 | -0.00440 | -0.00970 |
| nonlinear | -0.00911 | -0.00910 | 0.56349 | -0.00485 | -0.00508 | -0.01511 |
| signShift | -0.75235 | -0.74945 | -0.74913 | -0.02129 | -0.02151 | -0.02663 |

Mean held-out MSE by direction and model:

| Family | Target | Own | Both | Own+Z | Both+Z | Own quadratic | Both quadratic | Generator oracle |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| independent | Y | 1.00833 | 1.01587 | 1.01669 | 1.02442 | 1.01651 | 1.03449 | 0.99798 |
| independent | X | 1.01651 | 1.02449 | 1.02513 | 1.03321 | 1.02413 | 1.04174 | 1.00746 |
| delayed | Y | 1.74878 | 1.01761 | 1.76416 | 1.02819 | 1.76409 | 1.03689 | 0.99767 |
| delayed | X | 1.00114 | 1.00773 | 1.00857 | 1.01518 | 1.01172 | 1.02832 | 0.99229 |
| reciprocal | Y | 1.40479 | 1.00505 | 1.41853 | 1.01384 | 1.42224 | 1.03233 | 0.98637 |
| reciprocal | X | 1.21957 | 1.02376 | 1.23162 | 1.03315 | 1.23495 | 1.04317 | 1.00420 |
| sharedDriver | Y | 2.08223 | 1.45824 | 1.02075 | 1.02987 | 2.09849 | 1.48205 | 1.00619 |
| sharedDriver | X | 2.06605 | 2.07970 | 1.00773 | 1.01472 | 2.08339 | 2.11472 | 0.99105 |
| sharedInnovation | Y | 0.99967 | 1.00801 | 1.00701 | 1.01558 | 1.00909 | 1.02576 | 0.98936 |
| sharedInnovation | X | 1.00973 | 1.01551 | 1.01773 | 1.02402 | 1.02011 | 1.03406 | 0.99841 |
| nonlinear | Y | 2.27025 | 2.29942 | 2.28641 | 2.31582 | 2.28648 | 1.04218 | 0.99958 |
| nonlinear | X | 0.71257 | 0.71737 | 0.71859 | 0.72369 | 0.71834 | 0.73378 | 0.70618 |
| signShift | Y | 1.76611 | 5.02840 | 1.78148 | 5.05168 | 1.78250 | 5.05149 | 1.00143 |
| signShift | X | 1.02212 | 1.05339 | 1.03110 | 1.06296 | 1.03141 | 1.07123 | 1.01001 |

The script also returns the fraction of replicate gains above zero and all nine lag correlations. They are not false-alarm-controlled tests. The evaluation is conditional on the selected family and prediction target; lagged associations can persist despite common causes, and nonlinear relationships may evade linear prediction. An independently measured common driver can remove apparent extra predictive information under an adequate model, but absence of added prediction does not prove absence of causality. Missed drivers, insufficient histories, observation noise, conditional dependence, model error and distribution shift may alter results.

## 6. Q10 findings

Use a directional, conditioning-aware predictive record rather than inferring interaction from correlation. Preserve both directions of prediction, signed lag structure, observation windows/epochs, conditional variables, model class, baseline, validation score and uncertainty. Keep causal attribution unresolved where observationally equivalent explanations remain. Different coefficients and gains may be valid in different contexts. Use a successor assessment (Q05) when held-out performance degrades, not automatic extrapolation. This is established regression and information mathematics; no exclusive Q or prime advantage, physical interpretation, or general nonlinear inference demonstrated. Future work: unknown lag/feature selection on independent validation, non-Gaussian scoring, changing sampling intervals, repeated regime adaptation, conditional uncertainty calibration, stronger state-space and nonlinear comparisons.

Q11 next: compound relational networks against factor graphs, typed relations and constraint-solving methods. Compare joint feasibility and conflict witnesses with exact conventional controls; evaluate representation/complexity and composition without losing provenance.

## 7. Verification and reproduction

18,481 repeated numerical assertions passed in-session. 560 replicated train/test tasks, 286720 held-out time points (two prediction targets per point). Counts: {"lag reciprocity on matched sample pairs":5040,"OLS normal equation residual":6720,"finite positive held-out error":6720,"equal population direct and common-cause lag covariance":1}. Largest residuals: {"lag reciprocity on matched sample pairs":0,"OLS normal equation residual":1.9985417998481374e-13,"finite positive held-out error":0,"equal population direct and common-cause lag covariance":1.1102230246251565e-16}. Family definitions, lag order, basis and sample budgets were provisional research decisions. Standalone execution, actual runtime/storage, independent replication, empirical physical validation and live website deployment not verified.

```js
function exercise(){
 const counts={},maxErrors={};
 function check(k,e,t=1e-10){if(!Number.isFinite(e)||e>t)throw Error(k+": "+e);counts[k]=(counts[k]||0)+1;maxErrors[k]=Math.max(maxErrors[k]||0,e)}
 function rng(seed){let a=seed>>>0;return()=>{a=(a+0x6D2B79F5)>>>0;let t=a;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}}
 const r=rng(0x51543130),tr=rng(0x51543131),normal=g=>Math.sqrt(-2*Math.log(Math.max(g(),1e-15)))*Math.cos(2*Math.PI*g()),sum=a=>a.reduce((s,v)=>s+v,0),mean=a=>sum(a)/a.length,range=n=>Array.from({length:n},(_,i)=>i),L=4,burn=160,Ntrain=512,Ntest=512,rep=80;
 const families=["independent","delayed","reciprocal","sharedDriver","sharedInnovation","nonlinear","signShift"];
 const methods={own:[0,1,2,3,4],both:range(9),ownZ:[0,1,2,3,4,9,10,11,12],bothZ:range(13),ownQuadratic:[0,1,2,3,4,13,14,15,16],bothQuadratic:[...range(9),13,14,15,16,17,18,19,20]};
 const pairs={linear:["own","both"],conditioned:["ownZ","bothZ"],quadratic:["ownQuadratic","bothQuadratic"]};
 function trajectory(kind,n,g,phase){
  const X=Array(n+burn+L).fill(0),Y=X.slice(),Z=X.slice(),oracleX=X.slice(),oracleY=X.slice();
  for(let t=L;t<X.length;t++){
   const z=.7*Z[t-1]+normal(g),a=normal(g),b=normal(g);Z[t]=z;
   let px=.65*X[t-1],py=.55*Y[t-1],ex=a,ey=b;
   switch(kind){
    case "delayed":py=.45*Y[t-1]+.75*X[t-2];break;
    case "reciprocal":px=.45*X[t-1]+.42*Y[t-1];py=.4*Y[t-1]+.58*X[t-2];break;
    case "sharedDriver":px=.4*X[t-1]+.9*Z[t-1];py=.4*Y[t-1]+.9*Z[t-3];break;
    case "sharedInnovation":ey=.8*a+.6*b;break;
    case "nonlinear":px=.55*X[t-1];ex=Math.sqrt(1-.55**2)*a;py=.45*Y[t-1]+.8*(X[t-2]**2-1);break;
    case "signShift":py=.45*Y[t-1]+(phase==="test"?-.75:.75)*X[t-2];break;
   }
   X[t]=px+ex;Y[t]=py+ey;oracleX[t]=px;oracleY[t]=py;
  }
  return {X:X.slice(burn),Y:Y.slice(burn),Z:Z.slice(burn),oracleX:oracleX.slice(burn),oracleY:oracleY.slice(burn)}
 }
 function data(D,target){
  const y=D[target],x=D[target==="X"?"Y":"X"],z=D.Z,rows=[];
  for(let t=L;t<y.length;t++){
   const yl=range(L).map(i=>y[t-i-1]),xl=range(L).map(i=>x[t-i-1]),zl=range(L).map(i=>z[t-i-1]);
   rows.push({f:[1,...yl,...xl,...zl,...yl.map(v=>v*v),...xl.map(v=>v*v)],y:y[t],oracle:D["oracle"+target][t]})
  }
  return rows
 }
 function gram(rows){
  const p=rows[0].f.length,A=Array.from({length:p},()=>Array(p).fill(0)),b=Array(p).fill(0);
  for(const {f,y} of rows){for(let i=0;i<p;i++){b[i]+=f[i]*y;for(let j=0;j<=i;j++)A[i][j]+=f[i]*f[j]}}
  for(let i=0;i<p;i++)for(let j=0;j<i;j++)A[j][i]=A[i][j];return {A,b}
 }
 function fit(g,ids){
  const n=ids.length,M=ids.map(i=>[...ids.map(j=>g.A[i][j]),g.b[i]]);
  for(let k=0;k<n;k++){
   let j=k;for(let i=k+1;i<n;i++)if(Math.abs(M[i][k])>Math.abs(M[j][k]))j=i;
   [M[k],M[j]]=[M[j],M[k]];if(Math.abs(M[k][k])<1e-11)throw Error("singular fit");
   for(let i=k+1;i<n;i++){const m=M[i][k]/M[k][k];for(let c=k;c<=n;c++)M[i][c]-=m*M[k][c]}
  }
  const beta=Array(n).fill(0);for(let i=n-1;i>=0;i--){let s=M[i][n];for(let j=i+1;j<n;j++)s-=M[i][j]*beta[j];beta[i]=s/M[i][i]}
  const err=Math.max(...ids.map((i,k)=>Math.abs(sum(ids.map((j,h)=>g.A[i][j]*beta[h]))-g.b[i])/(1+Math.abs(g.b[i]))));check("OLS normal equation residual",err,1e-8);
  return beta;
 }
 const predict=(f,ids,b)=>sum(ids.map((j,k)=>f[j]*b[k]));
 function mse(rows,ids,b){return mean(rows.map(v=>(v.y-predict(v.f,ids,b))**2))}
 function corrLag(A,B,k){
  const x=[],y=[];for(let i=Math.max(0,-k);i<Math.min(A.length,B.length-k);i++){x.push(A[i]);y.push(B[i+k])}
  const mx=mean(x),my=mean(y);let xy=0,xx=0,yy=0;for(let i=0;i<x.length;i++){const a=x[i]-mx,b=y[i]-my;xy+=a*b;xx+=a*a;yy+=b*b}return xy/Math.sqrt(xx*yy);
 }
 const summary={};
 for(const family of families){
  const s={lagAbs:Array(9).fill(0),dirs:{}};
  for(const target of ["X","Y"])s.dirs[target]={mse:Object.fromEntries(Object.keys(methods).map(k=>[k,0])),gain:Object.fromEntries(Object.keys(pairs).map(k=>[k,0])),positive:Object.fromEntries(Object.keys(pairs).map(k=>[k,0])),oracle:0};
  for(let i=0;i<rep;i++){
   const train=trajectory(family,Ntrain,r,"train"),test=trajectory(family,Ntest,tr,"test");
   for(let k=-L;k<=L;k++){
    const c=corrLag(test.X,test.Y,k),rev=corrLag(test.Y,test.X,-k);
    check("lag reciprocity on matched sample pairs",Math.abs(c-rev));s.lagAbs[k+L]+=Math.abs(c)/rep;
   }
   for(const target of ["X","Y"]){
    const a=data(train,target),b=data(test,target),g=gram(a),stats=s.dirs[target],ms={};
    for(const [name,ids] of Object.entries(methods)){
     const beta=fit(g,ids),e=mse(b,ids,beta);ms[name]=e;stats.mse[name]+=e/rep;
     check("finite positive held-out error",e>0&&Number.isFinite(e)?0:1,0);
    }
    for(const [k,[base,ext]] of Object.entries(pairs)){
     const gain=.5*Math.log2(ms[base]/ms[ext]);stats.gain[k]+=gain/rep;stats.positive[k]+=(gain>0?1:0)/rep;
    }
    stats.oracle+=mean(b.map(v=>(v.y-v.oracle)**2))/rep;
   }
  }
  const max=Math.max(...s.lagAbs);s.maxAbsLagCorrelation=max;s.maxAbsLag=s.lagAbs.indexOf(max)-L;summary[family]=s;
 }
 // Exact two-variable Gaussian observational equivalence at lag +1.
 const rho=.8,N=50000,A=[],B=[];
 for(let i=0;i<N;i++){const u=normal(r),v=normal(r),z=normal(r),e=normal(r),f=normal(r);A.push([u,rho*u+Math.sqrt(1-rho*rho)*v]);B.push([Math.sqrt(rho)*z+Math.sqrt(1-rho)*e,Math.sqrt(rho)*z+Math.sqrt(1-rho)*f,z])}
 function cov(rows){const p=rows[0].length,mu=range(p).map(j=>mean(rows.map(x=>x[j])));return range(p).map(i=>range(p).map(j=>mean(rows.map(x=>(x[i]-mu[i])*(x[j]-mu[j])))))}
 const C=cov(A),D=cov(B),corr=(V,i,j)=>V[i][j]/Math.sqrt(V[i][i]*V[j][j]),partial=(D[0][1]-D[0][2]*D[1][2]/D[2][2])/Math.sqrt((D[0][0]-D[0][2]**2/D[2][2])*(D[1][1]-D[1][2]**2/D[2][2]));
 check("equal population direct and common-cause lag covariance",Math.abs(rho-Math.sqrt(rho)*Math.sqrt(rho)),1e-15);
 // Exact gain for the lagged Gaussian population; conditional mutual information in this example.
 const eq={rho,N,directCorr:corr(C,0,1),commonDriverCorr:corr(D,0,1),commonDriverPartialCorr:partial,exactPredictiveBits:-.5*Math.log2(1-rho*rho)};
 return {seeds:["0x51543130","0x51543131"],families,L,burn,Ntrain,Ntest,rep,dimensions:Object.fromEntries(Object.entries(methods).map(([k,v])=>[k,v.length])),summary,equivalence:eq,counts,maxErrors,assertions:sum(Object.values(counts))};
}
console.log(JSON.stringify(exercise(),null,2));
```
