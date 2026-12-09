import * as K from "../tools/q-plane/kernel.mjs";
import * as api from "../tools/q-plane/inverse-spline.mjs";
function exercise(K,api){
 const {rat,add,sub,mul,div,cmp,fmt,parseRational}=K,Z=rat(0n),O=rat(1n),range=n=>Array.from({length:n},(_,i)=>i),eq=(a,b)=>cmp(a,b)===0,p=s=>parseRational(s),norm=v=>v.map(p).reduce((s,x)=>add(s,mul(x,x)),Z),inside=(v,b)=>cmp(v,p(b[0]))>=0&&cmp(v,p(b[1]))<=0;
 let assertions=0,seed=0x514e3033;const groups={};function check(k,v){if(!v)throw Error(k+" at "+assertions);assertions++;groups[k]=(groups[k]||0)+1}
 const rand=n=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return (seed>>>8)%n};
 const rec=(coefficients,center=coefficients.map(()=> "0"))=>({id:"curve",frame:"F",center,scale:"3/2",coefficients}),product=(a,b)=>{const c=range(a.length+b.length-1).map(()=>0);for(let i=0;i<a.length;i++)for(let j=0;j<b.length;j++)c[i+j]+=a[i]*b[j];return c};
 const cases=[
  {c:[["0"],["0"]],kind:"identically-pole",r:[true,true,null]},
  {c:[["0","1"],["0"]],kind:"pole-intersecting",r:[true,false,0]},
  {c:[["-1","1"],["0"]],kind:"pole-intersecting",r:[false,true,0]},
  {c:[["0","-1","1"],["0"]],kind:"pole-intersecting",r:[true,true,0]},
  {c:[["1","-6","9"],["0"]],kind:"pole-intersecting",r:[false,false,1]},
  {c:[["-1","0","2"],["0"]],kind:"pole-intersecting",r:[false,false,1]},
  {c:[["-1","3"],["-2","3"]],kind:"pole-free",r:[false,false,0]},
  {c:[["1","0","1"],["0"]],kind:"pole-free",r:[false,false,0]},
  {c:[["-1","7","-14","8"],["0"]],kind:"pole-intersecting",r:[false,true,2]}
 ];
 for(const x of cases){const s=api.classify(rec(x.c));check("analytic classification",s.status==="ok"&&s.classification===x.kind&&JSON.stringify([s.roots.start,s.roots.end,s.roots.interior])===JSON.stringify(x.r))}
 const tangent=rec([["1","-6","9"],["0"]]),t=api.evaluate(tangent,"1/3");
 check("pole finite compact",t.inverseStatus==="undefined"&&t.inverseRelative===null&&JSON.stringify(t.compact)===JSON.stringify(["0","0","-1"]));
 check("inverse compact at pole",JSON.stringify(t.compactInverse)===JSON.stringify(["0","0","1"]));
 check("dyadic sampling misses tangential pole",range(33).every(i=>api.evaluate(tangent,`${i}/32`).inverseStatus==="ok"));
 check("translated center",api.classify(rec([["4","1"],["5"]],["4","5"])).roots.start);
 check("invalid scale",api.classify({...tangent,scale:"0"}).status==="invalid");
 check("outside progression",api.evaluate(tangent,"2").status==="undefined");
 check("unresolved bound is not pole",api.bounds(rec([["1","-4","4"],["1/10"]]),0).boundStatus==="positive-clearance");
 // A pole-free curve whose two coordinate ranges both straddle zero at coarse resolution.
 const near=rec([["-1","2"],["-101/100","2"]]);
 check("coarse box cannot exclude zero",api.bounds(near,0).boundStatus==="clearance-not-certified"&&api.classify(near).classification==="pole-free");
 check("refined box eventually positive",api.bounds(near,8).boundStatus==="positive-clearance");
 let counts={safe:0,pole:0},clearance={depth0:0,depth4:0};
 for(const n of [1,2,3,8,16,32])for(let i=0;i<30;i++){
  const k=1+rand(7),a=[-k,8],b=[-(k%7+1),8],shared=i%3===0?product(a,a):i%3===1?a:[1,0,1],has=i%3!==2;
  const coeff=[shared.map(String),...range(n-1).map(()=>product(shared,[1+rand(5),rand(4)]).map(String))],input=rec(coeff);
  const c=api.classify(input);check("planted common root oracle",c.classification===(has?"pole-intersecting":"pole-free")&&c.roots.interior===(has?1:0));counts[has?"pole":"safe"]++;
  const z=api.bounds(input,0),w=api.bounds(input,4);check("nested clearance bounds",cmp(p(w.sourceRadiusSquared[0]),p(z.sourceRadiusSquared[0]))>=0&&cmp(p(w.sourceRadiusSquared[1]),p(z.sourceRadiusSquared[1]))<=0);
  if(!has){clearance.depth0+=+(z.boundStatus==="positive-clearance");clearance.depth4+=+(w.boundStatus==="positive-clearance")}
  if(has)check("pole not falsely certified",w.boundStatus==="clearance-not-certified");
  for(let j=0;j<=8;j++){
   const v=api.evaluate(input,`${j}/8`),rr=p(v.radiusSquared);
   check("continuous enclosure sample control",inside(rr,w.sourceRadiusSquared));
   check("compact unit sphere",eq(norm(v.compact),O)&&eq(norm(v.compactInverse),O));
   check("compact antipodal relation",v.compact.every((x,k)=>eq(add(p(x),p(v.compactInverse[k])),Z)));
   if(v.inverseRelative){const ir=norm(v.inverseRelative);check("inverse radius identity",eq(mul(ir,rr),rat(81n,16n)));if(w.inverseRadiusSquared)check("inverse radius bounds",inside(ir,w.inverseRadiusSquared))}
  }
 }
 return {assertions,groups,fixtures:180,counts,clearance,seed:"0x514e3033"}
}
console.log(JSON.stringify(exercise(K,api),null,2));
