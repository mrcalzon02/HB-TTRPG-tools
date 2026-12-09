import * as K from '../tools/q-plane/kernel.mjs';
import * as M from '../tools/q-plane/inverse-chain-events.mjs';
function verify(K,M){
 const {rat,add,fmt,parseRational}=K,q=x=>parseRational(x),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),counts={};function check(k,b){if(!b)throw Error(k);counts[k]=(counts[k]??0)+1}
 const s={id:"chain",frame:"absolute",unit:"m",dimension:1},seg=(id,center,scale,duration,coefficients)=>({id,center:[center],scale,duration,coefficients:[coefficients]}),run=(segments,depth=12)=>M.inspect(s,{mass:"1",segments,impulses:Array(Math.max(0,segments.length-1)).fill(null)},depth);
 const a=seg("a","0","1","2",["-1","1"]),b=seg("b","0","2","3",["0","1"]),h=run([a,b]);
 check("shared endpoint dedup",h.summary.segmentRootOccurrences===2&&h.summary.mergedEndpointPairs===1&&h.summary.finiteGlobalEventCount===1&&h.events.length===1);
 check("shared time",h.events[0].kind==="shared-junction-pole"&&h.events[0].time==="2"&&h.events[0].contacts.length===2);
 check("one sided directional evidence retained",h.events[0].contacts[0].diagnostic.poleGerm.sourceRadialAfter===null&&h.events[0].contacts[1].diagnostic.poleGerm.sourceRadialBefore===null);
 check("chart switch provenance",h.events[0].junction.chartChanged&&h.events[0].contacts[1].scale==="2");
 check("local elapsed times retained",h.events[0].contacts[0].elapsedTime==="2"&&h.events[0].contacts[1].elapsedTime==="0");
 const gap=run([a,seg("g","1","1","1",["1","1"])]);check("disconnected coincident time not merged",gap.events.length===2&&gap.summary.mergedEndpointPairs===0&&gap.summary.finiteGlobalEventCount===null&&gap.junctions[0].relationship==="disconnected");
 const one=run([a,seg("r","2","1","1",["0","1"])]);check("one sided chart event",one.events.length===1&&one.junctions[0].relationship==="one-sided-chart-pole");
 const res=run([a,seg("z","0","1","1",["0"]),b]);check("residence not finite count",res.summary.residenceSegments===1&&res.summary.finiteGlobalEventCount===null&&res.events.some(e=>e.kind==="pole-residence"&&eq(e.elapsedTimeIntervalClosed,["2","3"])));
 check("residence boundary provenance",res.junctions[0].rightResidence&&res.junctions[1].leftResidence);
 const ir=run([seg("first","0","1","5",["2"]),seg("irr","0","1","3",["-1/2","0","1"])],12),ie=ir.events[0];
 check("irrational interval global offset",ie.kind==="isolated"&&eq(ie.elapsedTimeIntervalOpen,ie.contacts[0].elapsedTimeIntervalOpen.map(x=>fmt(add(q("5"),q(x))))));
 const cl=run([seg("near","0","1","1",["10001/90000","-20001/30000","1"])],8);check("cluster unresolved",cl.summary.unresolvedDistinctRoots===2&&cl.summary.classification==="partial-isolation");
 check("empty chain rejected",run([]).status==="invalid");check("bad depth rejected",run([a],65).status==="invalid");
 let seed=0x514e3764;function next(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed}
 for(const n of [1,2,3,4,8,16,32])for(let j=0;j<12;j++){
  const count=2+next()%5,scope={...s,dimension:n},segments=[],durations=[],v=Array.from({length:n},(_,i)=>String(i+1));let time=rat(0n);
  for(let i=0;i<count;i++){const d=rat(BigInt(next()%5+1),2n);durations.push(d);segments.push({id:"s"+i,center:Array(n).fill("0"),scale:String(next()%3+1),duration:fmt(d),coefficients:v.map(x=>["0",x,"-"+x])});}
  const r=M.inspect(scope,{mass:"1",segments,impulses:Array(count-1).fill(null)},10);
  check("valid multi-chain",r.status==="ok"&&r.sourcePositionContinuous);check("root occurrence accounting",r.summary.segmentRootOccurrences===2*count&&r.summary.mergedEndpointPairs===count-1&&r.summary.finiteGlobalEventCount===count+1);
  check("event chronology and endpoints",r.events.length===count+1&&r.events[0].time==="0");
  for(let i=0;i<count;i++){time=add(time,durations[i]);check("exact cumulative time",r.events[i+1].time===fmt(time));if(i<count-1)check("paired contact provenance",r.events[i+1].contacts.length===2&&r.events[i+1].contacts[0].segment==="s"+i&&r.events[i+1].contacts[1].segment==="s"+(i+1));}
  check("total duration",r.duration===fmt(time));
 }
 return {fixtures:84,counts,assertions:Object.values(counts).reduce((a,b)=>a+b,0)};
}
console.log(JSON.stringify(verify(K,M)));
