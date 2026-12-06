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
