import * as K from '../tools/q-plane/kernel.mjs';
import * as E from '../tools/q-plane/inverse-pole-events.mjs';
function verify(K,E){
 const {rat,add,sub,mul,div,neg,cmp,fmt,parseRational}=K,Z=rat(0n),O=rat(1n),q=x=>parseRational(x),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),counts={};
 function check(k,b){if(!b)throw Error(k);counts[k]=(counts[k]??0)+1}
 function product(a,b){const c=Array.from({length:a.length+b.length-1},()=>Z);for(let i=0;i<a.length;i++)for(let j=0;j<b.length;j++)c[i+j]=add(c[i+j],mul(a[i],b[j]));return c}
 const rec=p=>({id:"N07b",frame:"absolute",center:["0"],scale:"1",coefficients:[p.map(fmt)]});
 const roots=p=>p.reduce((s,x)=>product(s,[neg(q(x)),O]),[O]);
 function contains(e,x){return e.kind==="exact"?e.q===fmt(x):cmp(q(e.qIntervalOpen[0]),x)<0&&cmp(x,q(e.qIntervalOpen[1]))<0}
 let seed=0x514e3762;function next(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed}
 for(const n of [1,2,3,4,8,16,32])for(let j=0;j<18;j++){
  const pool=["0","1","1/2","1/3","2/3","3/7","1/4","3/4","-1/2","3/2"],rs=Array.from({length:j%3+1},()=>pool[next()%pool.length]),p=roots(rs),center=Array.from({length:n},()=>rat(BigInt(next()%11)-5n)),d=rat(BigInt(next()%5+1),2n);
  const record={id:"planted",frame:"absolute",center:center.map(fmt),scale:"2",coefficients:center.map((x,i)=>p.map((v,k)=>fmt(add(mul(v,rat(BigInt(i+1))),k===0?x:Z))))},h=E.locate(record,fmt(d),12);
  const expected=[...new Set(rs)].filter(x=>cmp(q(x),Z)>=0&&cmp(q(x),O)<=0).sort((a,b)=>cmp(q(a),q(b)));
  check("valid discovery",h.status==="ok"&&h.unresolvedDistinctEvents===0);check("distinct count",h.distinctEvents===expected.length&&h.events.length===expected.length);
  expected.forEach((x,i)=>{const e=h.events[i],m=rs.filter(z=>z===x).length;check("ordered root enclosure",contains(e,q(x)));check("multiplicity",e.multiplicity===m);check("parity",e.radialParity===(m%2?"opposite-radial-sides":"same-radial-side"));
   if(e.kind==="exact"){check("exact diagnostic",e.diagnosticStatus==="ok"&&e.diagnostic.poleGerm.order===m);check("exact event time",e.elapsedTime===fmt(mul(q(x),d)));}
   else {check("interval time bounds",eq(e.elapsedTimeIntervalOpen,e.qIntervalOpen.map(x=>fmt(mul(q(x),d)))));check("interval resolution",cmp(q(e.width),rat(1n,4096n))<=0);check("no invented direction",e.diagnostic===null);}
  });
 }
 const irr=E.locate(rec([rat(-1n,2n),Z,O]),"3",20),g=irr.events[0];check("irrational isolated",irr.distinctEvents===1&&g.kind==="isolated"&&g.multiplicity===1);
 check("irrational bracket signs",cmp(mul(q(g.qIntervalOpen[0]),q(g.qIntervalOpen[0])),rat(1n,2n))<0&&cmp(mul(q(g.qIntervalOpen[1]),q(g.qIntervalOpen[1])),rat(1n,2n))>0);
 const near=rec(roots(["1/3","10001/30000","3/4"])),lo=E.locate(near,"1",8),hi=E.locate(near,"1",20);
 check("close roots unresolved honestly",lo.statusDetail==="partial-isolation"&&lo.unresolvedDistinctEvents===2&&lo.events.some(e=>e.kind==="unresolved-cluster"&&e.distinctRoots===2&&e.multiplicity===null));
 check("refinement separates cluster",hi.statusDetail==="complete-isolation"&&hi.distinctEvents===3&&hi.events.every(e=>e.distinctRoots===1));
 const double=E.locate(rec(roots(["1/3","1/3","1/2"])),"1",12);check("non-dyadic repeated root",double.events[0].kind==="isolated"&&double.events[0].multiplicity===2);check("dyadic split exact",double.events[1].kind==="exact"&&double.events[1].q==="1/2");
 const linear=E.locate(rec(roots(["1/3","1/3","1/3"])),"1",8);check("linear squarefree rational exact",linear.events[0].kind==="exact"&&linear.events[0].q==="1/3"&&linear.events[0].multiplicity===3);
 const ends=E.locate(rec(roots(["0","1","1/2"])),"1",8);check("endpoints and midpoint exact without double count",eq(ends.events.map(e=>e.q),["0","1/2","1"]));
 check("identically pole",E.locate(rec([Z]),"1").statusDetail==="identically-pole");check("no pole",E.locate(rec([O]),"1").statusDetail==="pole-free");
 check("invalid depth",E.locate(rec([O]),"1",65).status==="invalid");check("invalid duration",E.locate(rec([O]),"0").status==="invalid");
 return {fixtures:126,counts,assertions:Object.values(counts).reduce((a,b)=>a+b,0)};
}
console.log(JSON.stringify(verify(K,E)));
