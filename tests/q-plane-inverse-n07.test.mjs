import * as K from '../tools/q-plane/kernel.mjs';
import * as M from '../tools/q-plane/inverse-compact.mjs';
import * as S from '../tools/q-plane/inverse-spline.mjs';
function verify(K,M,S){
 const {rat,add,sub,mul,div,neg,fmt,parseRational}=K,Z=rat(0n),O=rat(1n),T=rat(2n),q=x=>parseRational(x),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),dot=(a,b)=>a.reduce((s,x,i)=>add(s,mul(q(x),q(b[i]))),Z),scale=(v,c)=>v.map(x=>fmt(mul(q(x),c))),counts={};function check(k,b){if(!b)throw Error(k);counts[k]=(counts[k]??0)+1}
 let seed=0x514e3037;function next(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed}const val=()=>fmt(rat(BigInt(next()%9)-4n,BigInt(next()%3+1))),pos=()=>fmt(rat(BigInt(next()%5+1),BigInt(next()%3+1))),vec=n=>Array.from({length:n},val);
 // Plant root at t=1/2 with degree m, multiply by nonzero leading direction.
 const powers=[null,["-1/2","1"],["1/4","-1","1"],["-1/8","3/4","-3/2","1"]];
 for(const n of [1,2,3,4,8,16,32])for(let j=0;j<24;j++){
  const m=j%3+1,c=vec(n),v=vec(n),a=pos(),d=pos();if(v.every(x=>x==="0"))v[0]="1";
  const record={id:"N07",frame:"absolute",center:c,scale:a,coefficients:v.map((x,i)=>{const p=scale(powers[m],q(x));p[0]=fmt(add(q(p[0]),q(c[i])));return p})};
  const h=M.inspect(record,"1/2",d),g=h.poleGerm,u=h.compactInverseJet;
  check("pole inspect valid",h.status==="ok"&&h.ordinaryInverse.status==="undefined-at-pole");check("exact planted pole classification",h.poleClassification==="pole-intersecting");
  check("contact order",g.order===m);check("radial parity",g.kind===(m%2?"opposite-radial-sides":"same-radial-side"));
  check("side rays",eq(g.sourceRadialBefore,scale(g.sourceRadialAfter,m%2?neg(O):O))&&eq(g.inverseRadialAfter,scale(g.sourceRadialAfter,neg(O)))&&eq(g.inverseRadialBefore,scale(g.sourceRadialBefore,neg(O))));
  const expected=scale(v,div(O,Array.from({length:m},()=>q(d)).reduce(mul,O)));
  check("physical time leading coefficient",eq(g.leadingCoefficient,expected));check("compact leading coefficient",eq(g.compactLeadingCoefficient,[...scale(expected,div(rat(-2n),q(a))),"0"]));
  check("compact pole coordinate",eq(u[0],[...Array(n).fill("0"),"1"]));check("compact tangent stationary iff higher order",h.headingStatus===(m===1?"regular":"stationary"));check("pole jet recovered",eq(h.sourceJet,h.recoveredSourceJet));
  for(const t of ["1/4","3/4"]){
   const s=M.inspect(record,t,d),u=s.compactInverseJet,old=S.evaluate(record,t);
   check("regular sample",s.status==="ok"&&s.ordinaryInverse.status==="ok"&&s.poleGerm===null);
   check("N03 compact agreement",eq(u[0],old.compactInverse)&&eq(s.ordinaryInverse.position,old.inverseRelative));
   check("regular jet recovered",eq(s.sourceJet,s.recoveredSourceJet));check("sphere norm",fmt(dot(u[0],u[0]))==="1");check("sphere first derivative constraint",fmt(dot(u[0],u[1]))==="0");
   check("sphere second derivative constraint",fmt(add(dot(u[0],u[2]),dot(u[1],u[1])))==="0");check("sphere third derivative constraint",fmt(add(dot(u[0],u[3]),mul(rat(3n),dot(u[1],u[2]))))==="0");
   check("round speed invariance",s.compactSpeedSquared===s.sourceRoundSpeedSquared);
  }
 }
 const r={id:"analytic",frame:"absolute",center:["0"],scale:"1",coefficients:[["0","1"]]},h=M.inspect(r,"0","1");
 check("one-sided start contact",h.poleGerm.kind==="endpoint-contact"&&h.poleGerm.sourceRadialBefore===null&&eq(h.poleGerm.sourceRadialAfter,["1"]));
 check("analytic compact third jet",eq(h.compactInverseJet,[["0","1"],["-2","0"],["0","-4"],["12","0"]]));
 const e=M.inspect({...r,coefficients:[["-1","1"]]},"1","1");check("one-sided end contact",e.poleGerm.sourceRadialAfter===null&&eq(e.poleGerm.sourceRadialBefore,["-1"]));
 const still=M.inspect({...r,coefficients:[["0"]]},"1/2","1");check("identically pole no invented direction",still.poleGerm.kind==="identically-pole"&&still.poleGerm.order===null&&still.headingStatus==="stationary");
 check("invalid duration",M.inspect(r,"0","0").status==="invalid");check("out of range progression",M.inspect(r,"2","1").status==="undefined");
 return {fixtures:168,regularSamples:336,counts,assertions:Object.values(counts).reduce((a,b)=>a+b,0)};
}
console.log(JSON.stringify(verify(K,M,S)));
