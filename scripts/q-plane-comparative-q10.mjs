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
