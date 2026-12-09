import * as K from "../tools/q-plane/kernel.mjs";
import * as api from "../tools/q-plane/dual-metrics.mjs";
function exercise(K,api){
 const {rat,add,sub,mul,div,neg,cmp,fmt,parseRational}=K,Z=rat(0n),O=rat(1n),range=n=>Array.from({length:n},(_,i)=>i),p=s=>parseRational(s),eq=(a,b)=>cmp(a,b)===0,sq=x=>mul(x,x),dot=(a,b)=>a.reduce((s,x,i)=>add(s,mul(p(x),p(b[i]))),Z),norm=a=>dot(a,a),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),sum=(a,b)=>a.map((x,i)=>fmt(add(p(x),p(b[i])))),sc=(a,t)=>a.map(x=>fmt(mul(p(x),p(t)))),zero=n=>range(n).map(()=> "0");
 let seed=0x514e3034,assertions=0;const groups={};const rand=n=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return (seed>>>8)%n};function check(k,v){if(!v)throw Error(k+" at "+assertions);assertions++;groups[k]=(groups[k]||0)+1}
 const cfg=n=>({id:"dual",frame:"F",unit:"u",dimension:n,scale:"3/2"}),exchange=(c,x)=>api.exchange(c,x).point,combine=(c,o,x,y)=>api.combine(c,o,x,y).point;
 for(const n of [1,2,3,4,8,16,32]){
  const c=cfg(n),z=zero(n);check("pole pair",exchange(c,z)===null&&same(exchange(c,null),z));
  check("inverse zero is excluded from addition",api.combine(c,"add",z,null).status==="undefined");
  const dp=api.distances(c,z,null,"ordinary");check("pole metric distinction",dp.chartEuclideanSquared===null&&dp.pairedChartEuclideanSquared===null&&dp.compactChordSquared==="4");
  for(let i=0;i<50;i++){
   const vec=()=>range(n).map(()=>fmt(rat(BigInt(rand(17)-8),BigInt(1+rand(5))))),nonzero=()=>{const a=vec();if(eq(norm(a),Z))a[0]="1";return a};
   const x=nonzero(),y=nonzero(),z=vec(),X=exchange(c,x),Y=exchange(c,y),W=exchange(c,z),v=nonzero(),w=vec(),k=String(rand(7)-3);
   const d=api.distances(c,x,y,"ordinary"),e=api.distances(c,X,Y,"inverse");
   check("original metric preserved exactly",d.chartEuclideanSquared===e.originalMetricSquared);
   check("dual Euclidean distances exchanged",d.pairedChartEuclideanSquared===e.chartEuclideanSquared);
   check("compact distance invariant",d.compactChordSquared===e.compactChordSquared);
   const xy=combine(c,"add",X,Y);
   check("transported addition homomorphism",same(xy,exchange(c,sum(x,y))));
   check("transported addition associative",same(combine(c,"add",xy,W),combine(c,"add",X,combine(c,"add",Y,W))));
   check("transported additive identity",same(combine(c,"add",X,null),X));
   check("transported cancellation at infinity",combine(c,"sub",X,X)===null);
   check("transported scaling",same(combine(c,"scale",X,k),exchange(c,sc(x,k))));
   check("transported distributivity",same(combine(c,"scale",xy,k),combine(c,"add",combine(c,"scale",X,k),combine(c,"scale",Y,k))));
   const j=api.curveJet(c,x,v,w),l=api.curveJet(c,x,w,v);
   check("second order chain rule involution",same(j.source,j.recoveredOriginal));
   check("inverse speed conformal factor",eq(p(j.inverseEuclideanSpeedSquared),mul(p(j.originalSpeedSquared),p(j.conformalFactorSquared))));
   check("pullback speed invariant",eq(p(j.originalSpeedSquared),mul(p(j.inverseEuclideanSpeedSquared),p(j.inversePullbackFactorSquared))));
   check("local tangent inner product covariant",eq(dot(j.inverse.velocity,l.inverse.velocity),mul(dot(v,w),p(j.conformalFactorSquared))));
   const ji=api.curveJet(c,j.inverse.point,j.inverse.velocity,j.inverse.acceleration);
   check("round speed invariant",j.roundSpeedSquared===ji.roundSpeedSquared);
   check("curvature recovered",j.originalCurvatureSquared===ji.inverseEuclideanCurvatureSquared);
  }
 }
 // Independent analytic controls: x(t)=(t,1), J=-x/(1+t²), curvature 2 at 0.
 const c={...cfg(2),scale:"1"},j=api.curveJet(c,["0","1"],["1","0"],["0","0"]);
 check("line to circle jet",same(j.inverse,{point:["0","-1"],velocity:["-1","0"],acceleration:["0","2"]}));
 check("curvature not invariant in Euclidean chart",j.originalCurvatureSquared==="0"&&j.inverseEuclideanCurvatureSquared==="4");
 check("pole jet undefined",api.curveJet(c,["0","0"],["1","0"],["0","0"]).status==="undefined");
 check("stationary curvature undefined",api.curveJet(c,["1","0"],["0","0"],["0","1"]).inverseEuclideanCurvatureSquared===null);
 const a=api.curveJet(c,["1","0"],["1","0"],["0","0"]),b=api.curveJet(c,["0","1"],["1","0"],["0","0"]);
 check("remote equal headings can reverse",same(a.inverse.velocity,["1","0"])&&same(b.inverse.velocity,["-1","0"]));
 const scalar={...cfg(1),scale:"1"};
 check("scalar harmonic addition",same(combine(scalar,"add",["2"],["3"]),["6/5"]));
 check("zero scalar maps to identity",combine(scalar,"scale",["2"],"0")===null);
 check("invalid dimension",api.exchange({...c,dimension:0},[]).status==="invalid");
 check("bad scale",api.exchange({...c,scale:"0"},["1","0"]).status==="invalid");
 check("unsupported chart",api.distances(c,["1","0"],["0","1"],"other").status==="invalid");
 // Independent chain rule control along an analytic quadratic source x=(1,t²).
 const z=api.curveJet(c,["1","0"],["0","0"],["0","2"]);
 check("quadratic source acceleration",same(z.inverse.acceleration,["0","-2"]));
 return {assertions,groups,fixtures:350,seed:"0x514e3034"}
}
console.log(JSON.stringify(exercise(K,api),null,2));
