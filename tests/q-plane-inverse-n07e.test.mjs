import * as K from '../tools/q-plane/kernel.mjs';
import * as M from '../tools/q-plane/inverse-algebraic-directions.mjs';
function verify(K,M){
 const {rat,add,sub,mul,div,neg,cmp,fmt,parseRational}=K,Z=rat(0n),O=rat(1n),T=rat(2n),q=x=>parseRational(x),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),contains=(b,x)=>cmp(q(b[0]),x)<=0&&cmp(x,q(b[1]))<=0,ev=(p,x)=>p.reduceRight((s,v)=>add(mul(s,x),q(v)),Z),counts={};
 function check(k,b){if(!b)throw Error(k);counts[k]=(counts[k]??0)+1}
 function product(a,b){const c=Array.from({length:a.length+b.length-1},()=>Z);for(let i=0;i<a.length;i++)for(let j=0;j<b.length;j++)c[i+j]=add(c[i+j],mul(a[i],b[j]));return c}
 const factor=x=>[neg(q(x)),O],roots=xs=>xs.reduce((p,x)=>product(p,factor(x)),[O]);
 let seed=0x514e3765;function next(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed}
 const vals=["1/3","2/3","3/7","1/2","0","1"];
 for(const n of [1,2,3,4,8,16,32])for(let j=0;j<18;j++){
  const m=j%3+1,root=vals[next()%vals.length],extra=m<3?(root==="1/2"?"2/3":"1/2"):null,rs=Array(m).fill(root);if(extra)rs.push(extra);const p=roots(rs),d=rat(BigInt(next()%5+1),2n),a=rat(BigInt(next()%4+1),2n),center=Array.from({length:n},(_,i)=>rat(BigInt(i-2))),v=Array.from({length:n},(_,i)=>rat(BigInt(i+1)*(i%2?-1n:1n))),coefficients=v.map((k,i)=>p.map((x,j)=>fmt(add(mul(k,x),j===0?center[i]:Z))));
  const rec={id:"N07e",frame:"absolute",center:center.map(fmt),scale:fmt(a),coefficients},r=M.inspect(rec,fmt(d),16);
  check("valid algebraic diagnostics",r.status==="ok"&&r.unresolvedDistinctEvents===0);check("event count",r.distinctEvents===(extra?2:1));
  const e=r.events.find(e=>e.kind==="exact"?e.q===root:cmp(q(e.qIntervalOpen[0]),q(root))<0&&cmp(q(root),q(e.qIntervalOpen[1]))<0),g=e.direction;
  const den=Array(m).fill(d).reduce(mul,O),expected=v.map(k=>div(mul(k,extra?sub(q(root),q(extra)):O),den)),norm=expected.reduce((s,x)=>add(s,mul(x,x)),Z);
  check("multiplicity preserved",g.contactOrder===m);check("symbolic leading polynomial",expected.every((x,i)=>cmp(ev(g.leadingCoefficientPolynomials[i],q(root)),x)===0));check("leading bounds contain known root value",expected.every((x,i)=>contains(g.componentBoundsClosed[i],x)));check("norm bound contains exact norm",contains(g.normSquaredBoundsClosed,norm));check("nonzero certified",g.nonzeroWitnessComponent!==null&&cmp(q(g.normSquaredBoundsClosed[0]),Z)>0);
  check("signs certified",expected.every((x,i)=>g.componentSigns[i]===(cmp(x,Z)>0?"positive":"negative")));
  check("compact coefficient bounds",expected.every((x,i)=>contains(g.compactLeadingCoefficientBounds[i],div(mul(rat(-2n),x),a)))&&eq(g.compactLeadingCoefficientBounds[n],["0","0"]));
  check("before side policy",root==="0"?g.sourceRadialBeforeBounds===null:expected.every((x,i)=>contains(g.sourceRadialBeforeBounds[i],m%2?neg(x):x)));
  check("after side policy",root==="1"?g.sourceRadialAfterBounds===null:expected.every((x,i)=>contains(g.sourceRadialAfterBounds[i],x)));
  check("inverse side sign",root==="1"?g.inverseRadialAfterBounds===null:expected.every((x,i)=>contains(g.inverseRadialAfterBounds[i],neg(x))));
  if(e.kind==="exact"){check("exact N07 cross-check",eq(g.exactLeadingCoefficient,e.diagnostic.poleGerm.leadingCoefficient));}
 }
 const rec=p=>({id:"control",frame:"absolute",center:["0"],scale:"1",coefficients:[p]});
 const irr=M.inspect(rec(["-1/2","0","1"]),"2",20).events[0],b=irr.direction.componentBoundsClosed[0];check("irrational symbolic descriptor",irr.direction.root.kind==="isolated-real-root"&&eq(irr.direction.leadingCoefficientPolynomials,[["0","1"]]));
 check("irrational directional bound certified by squares",cmp(mul(q(b[0]),q(b[0])),rat(1n,2n))<0&&cmp(mul(q(b[1]),q(b[1])),rat(1n,2n))>0&&irr.direction.componentSigns[0]==="positive");
 const coarse=M.inspect(rec(["2/9","-1","1"]),"1",1),fine=M.inspect(rec(["2/9","-1","1"]),"1",12);
 check("coarse enclosure not overclaimed",coarse.events.every(e=>e.directionStatus==="enclosure-needs-refinement"));check("refinement certifies signs",fine.events.every(e=>e.directionStatus==="certified-nonzero-enclosure")&&fine.events[0].direction.componentSigns[0]==="negative"&&fine.events[1].direction.componentSigns[0]==="positive");
 const cl=M.inspect(rec(["10001/90000","-20001/30000","1"]),"1",8);check("cluster no direction",cl.events[0].directionStatus==="multiple-roots-unresolved"&&cl.events[0].direction===null);
 check("residence no invented ray",M.inspect(rec(["0"]),"1").events.length===0);check("pole free no events",M.inspect(rec(["1"]),"1").events.length===0);check("invalid duration rejected",M.inspect(rec(["0","1"]),"0").status==="invalid");
 const constant=M.inspect(rec(["-1/3","1"]),"1",8).events[0];check("exact rational vector",constant.directionStatus==="exact-vector"&&eq(constant.direction.exactLeadingCoefficient,["1"]));
 return {fixtures:126,counts,assertions:Object.values(counts).reduce((a,b)=>a+b,0)};
}
console.log(JSON.stringify(verify(K,M)));
