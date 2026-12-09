import * as K from '../tools/q-plane/kernel.mjs';
import * as M from '../tools/q-plane/inverse-phase.mjs';
function verify(K,M){
 const {rat,add,sub,mul,div,fmt,parseRational,cmp}=K,Z=rat(0n),O=rat(1n),counts={};
 function check(name,ok){if(!ok)throw Error(name);counts[name]=(counts[name]??0)+1}
 const eq=(x,y)=>JSON.stringify(x)===JSON.stringify(y),dot=(a,b)=>a.reduce((s,x,i)=>add(s,mul(parseRational(x),parseRational(b[i]))),Z),omega=(a,b)=>fmt(sub(dot(a.dx,b.dp),dot(b.dx,a.dp)));
 let seed=0x514e3036;function next(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed}
 const val=()=>fmt(rat(BigInt(next()%15)-7n,BigInt(next()%5+1))),vector=n=>Array.from({length:n},val),nonzero=n=>{let x=vector(n);if(x.every(v=>v==="0"))x[0]="1";return x};
 function determinant(a){a=a.map(row=>row.map(x=>parseRational(x)));let d=O;for(let i=0;i<a.length;i++){let j=i;while(j<a.length&&cmp(a[j][i],Z)===0)j++;if(j===a.length)return Z;if(j!==i){[a[j],a[i]]=[a[i],a[j]];d=K.neg(d)}const pivot=a[i][i];d=mul(d,pivot);for(let k=i+1;k<a.length;k++){const f=div(a[k][i],pivot);for(let l=i+1;l<a.length;l++)a[k][l]=sub(a[k][l],mul(f,a[i][l]));a[k][i]=Z}}return d}
 for(const n of [1,2,3,4,8,16,32]){
  const s={id:"N06",frame:"center-relative",unit:"declared",dimension:n,scale:"1"};
  for(let j=0;j<50;j++){
   s.scale=fmt(rat(BigInt(next()%7+1),BigInt(next()%5+1)));
   const x=nonzero(n),p=vector(n),v=vector(n),src={position:x,velocity:v,momentum:p},t=M.phase(s,src);
   check("valid phase",t.status==="ok");check("phase involution",eq(t.recovered,src));check("canonical pairing",t.sourcePairing===t.inversePairing);check("source metric speed",t.sourceSpeedSquared===t.inversePullbackSpeedSquared);check("dual metric momentum",t.sourceMomentumSquared===t.inverseDualMetricMomentumSquared);
   check("reciprocal local scale",fmt(mul(parseRational(t.tangentScale),parseRational(t.covectorScale)))==="1");check("volume cancellation",fmt(mul(parseRational(t.spatialJacobianAbs),parseRational(t.momentumJacobianAbs)))==="1");check("phase determinant analytic",t.phaseJacobian==="1");
   const a={dx:vector(n),dp:vector(n)},b={dx:vector(n),dp:vector(n)},A=M.phaseVariation(s,x,p,a.dx,a.dp),B=M.phaseVariation(s,x,p,b.dx,b.dp);
   check("variation valid",A.status==="ok"&&B.status==="ok");check("symplectic pairing",omega(a,b)===omega(A,B));
   const back=M.phaseVariation(s,A.position,A.momentum,A.dx,A.dp);check("variation involution",eq(back.dx,a.dx)&&eq(back.dp,a.dp));
   if(n<=4&&j<10){const cols=Array.from({length:2*n},(_,i)=>{const h=Array.from({length:n},(_,k)=>i===k?"1":"0"),k=Array.from({length:n},(_,k)=>i===n+k?"1":"0"),o=M.phaseVariation(s,x,p,h,k);return [...o.dx,...o.dp]});const rows=cols.map((_,i)=>cols.map(c=>c[i]));check("full exact Jacobian determinant",fmt(determinant(rows))==="1")}
  }
 }
 const s={id:"analytic",frame:"center-relative",unit:"m",dimension:1,scale:"1"},a=M.phase(s,{position:["2"],velocity:["3"],momentum:["6"]});
 check("one-dimensional known answer",eq(a.inverse,{position:["-1/2"],velocity:["3/4"],momentum:["24"]}));
 check("coordinate velocity not canonical momentum",a.inverse.velocity[0]!==a.inverse.momentum[0]);
 const d=M.phaseVariation(s,["2"],["6"],["1"],["1"]);check("position-dependent momentum derivative",d.dp[0]==="28"&&d.dx[0]==="1/4");
 check("pole rejected",M.phase(s,{position:["0"],velocity:["1"],momentum:["1"]}).status==="undefined");
 check("invalid scale",M.phase({...s,scale:"0"},{position:["1"],velocity:["1"],momentum:["1"]}).status==="invalid");
 check("invalid vector",M.phase(s,{position:["1"],velocity:["1"],momentum:["1","2"]}).status==="invalid");
 check("variation pole rejected",M.phaseVariation(s,["0"],["1"],["1"],["1"]).status==="undefined");
 return {fixtures:350,counts,assertions:Object.values(counts).reduce((a,b)=>a+b,0)};
}
console.log(JSON.stringify(verify(K,M)));
