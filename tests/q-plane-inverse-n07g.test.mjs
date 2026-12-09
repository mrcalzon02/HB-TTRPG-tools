import * as K from '../tools/q-plane/kernel.mjs';
import * as M from '../tools/q-plane/inverse-pole-angles.mjs';
function verify(K,M){
 const {rat,add,sub,mul,div,neg,cmp,fmt,parseRational}=K,Z=rat(0n),O=rat(1n),q=x=>parseRational(x),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),dot=(a,b)=>a.reduce((s,x,i)=>add(s,mul(x,b[i])),Z),contains=(b,x)=>cmp(q(b[0]),x)<=0&&cmp(x,q(b[1]))<=0,counts={};function check(k,b){if(!b)throw Error(k);counts[k]=(counts[k]??0)+1}
 let seed=0x514e3767;function next(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed}const v=n=>Array.from({length:n},()=>rat(BigInt(next()%11)-5n,BigInt(next()%3+1))),nonzero=a=>{if(a.every(x=>cmp(x,Z)===0))a[0]=O;return a};
 const pow=[null,["-1/3","1"],["1/9","-2/3","1"],["-1/27","1/3","-1","1"]];
 for(const n of [1,2,3,4,8,16,32])for(let j=0;j<18;j++){
  const m=j%3+1,L=nonzero(v(n)),H=nonzero(v(n)),rec={id:"N07g",frame:"absolute",center:Array(n).fill("0"),scale:"2",coefficients:L.map(x=>pow[m].map(c=>fmt(mul(x,q(c)))))},ref={id:"ref",frame:"absolute",kind:j%2?"heading":"plane-normal",vector:H.map(fmt),side:j%4<2?"before":"after",chart:j%5===0?"inverse":"source"};
  const h=M.compare(rec,"1",ref,12),e=h.events[0],a=e.angle,fac=rat(BigInt((ref.side==="before"&&m%2?-1:1)*(ref.chart==="inverse"?-1:1))),d=mul(dot(L,H),fac),cs=div(mul(d,d),mul(dot(L,L),dot(H,H)));
  check("valid reference comparison",h.status==="ok"&&e.angleStatus==="exact-projection");check("projection squared exact",eq(a.projectionSquaredBoundsClosed,[fmt(cs),fmt(cs)]));check("orientation sign",a.normalizedProjectionSign===(cmp(d,Z)>0?"positive":cmp(d,Z)<0?"negative":"zero"));check("signed radical endpoints",eq(a.normalizedProjectionBoundsClosed,[{sign:cmp(d,Z),squared:fmt(cs)},{sign:cmp(d,Z),squared:fmt(cs)}]));
  check("correct angle function",a.angleRule.function===(ref.kind==="heading"?"acos":"asin"));
  const reverse=M.compare(rec,"1",{...ref,vector:H.map(x=>fmt(neg(x)))},12).events[0].angle;
  check("reference reversal preserves squared projection",eq(reverse.projectionSquaredBoundsClosed,a.projectionSquaredBoundsClosed));check("reference reversal flips signed projection",reverse.normalizedProjectionBoundsClosed[0].sign===-a.normalizedProjectionBoundsClosed[0].sign);
  const scaled=M.compare(rec,"1",{...ref,vector:H.map(x=>fmt(mul(x,rat(3n))))},12).events[0].angle;check("positive reference scaling invariant",eq(scaled.normalizedProjectionBoundsClosed,a.normalizedProjectionBoundsClosed));
 }
 const ref={id:"ref",frame:"absolute",kind:"heading",vector:["1","-1"],side:"after",chart:"source"},rec={id:"irr",frame:"absolute",center:["0","0"],scale:"1",coefficients:[["-1/2","0","1"],["-1/2","0","1"]]};
 const ortho=M.compare(rec,"1",ref,12).events[0];check("algebraic cancellation certifies orthogonality",ortho.angleStatus==="exact-projection"&&eq(ortho.angle.projectionSquaredBoundsClosed,["0","0"])&&ortho.angle.relationship==="orthogonal");
 const irr=M.compare(rec,"1",{...ref,vector:["1","0"]},20).events[0];check("irrational enclosure contains half",irr.angleStatus==="certified-enclosure"&&contains(irr.angle.projectionSquaredBoundsClosed,rat(1n,2n))&&irr.angle.dotSign==="positive");
 const end={...rec,coefficients:[["0","1"],["0"]]};
 check("missing before side",M.compare(end,"1",{...ref,side:"before"},8).events[0].angleStatus==="side-unavailable");
 check("frame mismatch rejected",M.compare(rec,"1",{...ref,frame:"other"}).status==="invalid");check("zero reference rejected",M.compare(rec,"1",{...ref,vector:["0","0"]}).status==="invalid");
 const coarse={...rec,coefficients:[["2/9","-1","1"],["0"]]},cr=M.compare(coarse,"1",ref,1);
 check("norm refinement explicit",cr.events.every(e=>e.angleStatus==="direction-norm-needs-refinement"));
 const cl={...rec,coefficients:[["10001/90000","-20001/30000","1"],["0"]]};
 check("cluster no angle",M.compare(cl,"1",ref,8).events[0].angleStatus==="root-unresolved");
 const mixed={...rec,coefficients:[["-1/2","0","1"],["0","-1/2","0","1"]]};
 const e=M.compare(mixed,"1",{...ref,vector:["1","0"]},24).events[0];check("mixed polynomial projection enclosure",contains(e.angle.projectionSquaredBoundsClosed,rat(2n,3n)));
 check("residence no angular events",M.compare({...rec,coefficients:[["0"],["0"]]},"1",ref).events.length===0);
 return {fixtures:126,counts,assertions:Object.values(counts).reduce((a,b)=>a+b,0)};
}
console.log(JSON.stringify(verify(K,M)));
