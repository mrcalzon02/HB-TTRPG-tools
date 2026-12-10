import * as K from '../tools/q-plane/kernel.mjs';
import * as M from '../tools/q-plane/direction-uncertainty.mjs';
function verify(K,M){
 const {rat,add,sub,mul,div,cmp,fmt,parseRational}=K,Z=rat(0n),O=rat(1n),q=x=>parseRational(x),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),dot=(a,b)=>a.reduce((s,x,i)=>add(s,mul(x,b[i])),Z),contains=(b,x)=>cmp(q(b[0]),x)<=0&&cmp(x,q(b[1]))<=0,counts={};
 function check(k,b){if(!b)throw Error(k);counts[k]=(counts[k]??0)+1}
 const scope=n=>({id:"N08b",frame:"relative",unit:"declared",dimension:n}),ref=v=>({id:"heading",frame:"relative",vector:v}),run=(mu,C,k,H,bits=40)=>M.inspect(scope(mu.length),{mean:mu,covariance:C,radiusSquared:k},ref(H),bits);
 let seed=0x514e3862;function next(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed}
 const val=()=>rat(BigInt((next()>>>8)%9)-4n,BigInt((next()>>>16)%3+1)),vec=n=>Array.from({length:n},val),str=v=>v.map(fmt);
 for(const n of [1,2,3,4,8,16,32])for(let j=0;j<12;j++){
  const B=vec(n);if(B.every(x=>cmp(x,Z)===0))B[0]=O;
  const mu=B.map(x=>mul(x,rat(3n))),H=vec(n);if(H.every(x=>cmp(x,Z)===0))H[0]=O;
  const C=B.map(x=>str(B.map(y=>mul(x,y)))),h=run(str(mu),C,"1",str(H));
  check("valid singular ellipsoid",h.status==="ok"&&h.region.rank===1);check("exact origin exclusion",h.origin.status==="excluded"&&h.origin.mahalanobisSquared==="9");check("direction available",h.directionStatus==="certified-enclosure");
  check("conditional probability bound",h.conditionalProbability.outsideRegionUpper==="1");
  const coherence=h.nominalCoherenceBound;check("nominal coherence cone",coherence.lower.squared==="8/9");
  for(const t of [rat(-1n),rat(-1n,2n),Z,rat(1n,2n),O]){
   const x=mu.map((v,i)=>add(v,mul(B[i],t))),nn=dot(x,x),d=dot(x,H),cs=div(mul(d,d),mul(nn,dot(H,H)));
   check("sample norm enclosure",contains(h.normSquaredBoundsClosed,nn));check("sample dot enclosure",contains(h.referenceDot.boundsClosed,d));check("sample angular enclosure",contains(h.projection.squaredBoundsClosed,cs));
  }
  const inside=run(str(B),C,"1",str(H));check("boundary origin included",inside.origin.status==="contained"&&inside.projection===null);
 }
 const a=run(["1","0"],[["0","0"],["0","100"]],"1",["1","0"]);check("nullspace separator",a.origin.status==="excluded"&&a.origin.meanInCovarianceRange===false&&a.directionStatus==="certified-enclosure"&&a.normSquaredBoundsClosed[0]==="1");
 const b=run(["2","0"],[["1","0"],["0","100"]],"1",["1","0"]);check("anisotropic separator",b.origin.status==="excluded"&&b.origin.mahalanobisSquared==="4"&&b.normSquaredBoundsClosed[0]==="1"&&b.nominalCoherenceBound===null);
 const c=run(["0","0"],[["1","0"],["0","1"]],"9",["1","0"]);check("rank Markov bound",c.conditionalProbability.outsideRegionUpper==="2/9"&&c.directionStatus==="zero-direction-possible");
 const d=run(["3","4"],[["0","0"],["0","0"]],"0",["1","0"]);check("exact point projection",eq(d.projection.squaredBoundsClosed,["9/25","9/25"])&&d.nominalCoherenceBound.lower.squared==="1");
 check("zero singleton no heading",run(["0"],[["0"]],"0",["1"]).directionStatus==="zero-direction-possible");
 check("negative variance invalid",run(["1"],[["-1"]],"1",["1"]).code==="covariance-not-psd");
 check("zero pivot nonzero row invalid",run(["1","0"],[["0","1"],["1","1"]],"1",["1","0"]).code==="covariance-not-psd");
 check("nonsymmetric invalid",run(["1","0"],[["1","0"],["1","1"]],"1",["1","0"]).code==="covariance-not-symmetric");
 check("negative radius invalid",run(["1"],[["1"]],"-1",["1"]).status==="invalid");check("zero reference invalid",run(["1"],[["1"]],"1",["0"]).code==="reference-zero");
 const mixed=run(["3","0"],[["1","0"],["0","1"]],"1",["0","1"]);check("unknown sign symmetric bounds",mixed.projection.sign==="undetermined"&&mixed.projection.signedBoundsClosed[0].sign===-1&&mixed.projection.signedBoundsClosed[1].sign===1);
 return {fixtures:84,counts,assertions:Object.values(counts).reduce((a,b)=>a+b,0)};
}
console.log(JSON.stringify(verify(K,M)));
