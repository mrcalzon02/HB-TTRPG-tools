import * as api from "../tools/q-plane/constraints.mjs";
function tests(api){
 let count=0,groups={};const check=(k,x)=>{if(!x)throw Error(k+" "+count);count++;groups[k]=(groups[k]||0)+1},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),sum=a=>a.reduce((s,x)=>s+x,0),range=n=>Array.from({length:n},(_,i)=>i);
 const scope={population:"P",frame:"F",epoch:1,context:"H",unit:"count"},make=(states,total,observations=[])=>({schema:api.SCHEMA,scope,states,total,observations}),o=(id,event,lower,upper)=>({id,scope,event,lower,upper});
 const states=range(8).map(String),dif=(a,b)=>states.filter(x=>((Number(x)>>a)&1)!==((Number(x)>>b)&1)),tri=make(states,8,[o("ab",dif(0,1),6,8),o("bc",dif(1,2),6,8),o("ac",dif(0,2),6,8)]);
 const c=api.conflict(tri);check("triangle contradiction",c.status==="contradictory"&&c.certificate.core.length===3);check("independent triangle replay",api.verifyConflict(tri,c.certificate).valid===true);
 const tam=JSON.parse(JSON.stringify(c.certificate));tam.deletions[0].witness=range(8).map(()=>0);check("tampered witness rejected",api.verifyConflict(tri,tam).valid===false);
 check("verification budget",api.verifyConflict(tri,c.certificate,1).status==="incomplete");
 check("solve budget",api.solve(tri,[],1).status==="incomplete");check("core budget",api.conflict(tri,1).status==="incomplete");
 check("scope mismatch",api.append(tri,{...o("wrong",[],0,0),scope:{...scope,epoch:2}}).status==="undefined");
 check("duplicate ID",api.append(tri,tri.observations[0]).status==="invalid");
 check("unknown event",api.append(tri,o("bad",["bad"],0,1)).status==="invalid");
 check("invalid interval",api.append(tri,o("bad",[],4,3)).status==="invalid");
 check("malformed query",api.solve(tri,[{id:"bad",event:["unknown"]}]).status==="invalid");
 check("malformed network",api.network({...tri,total:0}).status==="invalid");
 const fixed=make(["a","b"],4,[o("a",["a"],2,2)]),z=api.solve(fixed,[{id:"a",event:["a"]},{id:"empty",event:[]},{id:"all",event:["a","b"]}]);
 check("exact probability strings",eq(z.bounds.map(x=>x.probability),[["1/2","1/2"],["0","0"],["1","1"]]));
 check("immutable source",Object.isFrozen(z.source.observations[0].event)&&!Object.isFrozen(fixed.observations[0].event));
 let seed=0x51453033;const rand=n=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed%n};
 function oracle(n,qs){const out=[];function visit(i,left,w){if(i===n.states.length-1){const x=[...w,left];if(n.observations.every(o=>{const c=sum(x.map((v,j)=>o.event.includes(n.states[j])?v:0));return c>=o.lower&&c<=o.upper}))out.push(x);return}for(let a=0;a<=left;a++)visit(i+1,left-a,[...w,a])}visit(0,n.total,[]);return {out,bounds:qs.map(q=>{const v=out.map(x=>sum(x.map((a,j)=>q.event.includes(n.states[j])?a:0)));return [Math.min(...v),Math.max(...v)]})}}
 let feasible=0,contradictory=0,queryN=0;
 for(let i=0;i<360;i++){
  const S=range(4+rand(3)).map(String),N=4+rand(5),w=S.map(()=>0);for(let j=0;j<N;j++)w[rand(S.length)]++;
  const ev=()=>S.filter(()=>rand(11)<5),obs=range(4).map(j=>{const e=ev(),v=sum(w.map((x,k)=>e.includes(S[k])?x:0)),r=rand(3);return o("o"+j,e,Math.max(0,v-r),Math.min(N,v+r))});
  if(i%3===0){obs.push(o("impossible1",[S[0]],0,0),o("impossible2",[S[0]],1,N))}
  const n=make(S,N,obs),q=range(4).map(j=>({id:"q"+j,event:ev()})),E=oracle(n,q),A=api.solve(n,q);
  check("oracle feasibility",(A.status==="ok")===!!E.out.length);
  if(!E.out.length){contradictory++;check("exact contradiction",A.status==="contradictory");const c=api.conflict(n);check("conflict generated",c.status==="contradictory");check("conflict independently verified",api.verifyConflict(n,c.certificate).valid===true);continue}
  feasible++;check("exact feasible count",A.feasibleCount===String(E.out.length));check("feasible witness",api.checkWitness(n,A.witness).valid===true);
  for(let j=0;j<q.length;j++){const b=A.bounds[j];queryN++;check("exact oracle query extrema",eq([b.lower,b.upper],E.bounds[j]));check("extremal witnesses feasible",api.checkWitness(n,b.lowWitness).valid&&api.checkWitness(n,b.highWitness).valid);check("extremal witnesses attain bounds",sum(b.lowWitness.map((v,k)=>q[j].event.includes(S[k])?v:0))===b.lower&&sum(b.highWitness.map((v,k)=>q[j].event.includes(S[k])?v:0))===b.upper)}
  const more=api.append(n,o("new",[S[0]],w[0],w[0]));check("append preserves old evidence",more.status==="ok"&&eq(more.value.observations.slice(0,-1),api.network(n).value.observations));const B=api.solve(more.value,q);check("nested exact bounds",B.status==="ok"&&B.bounds.every((b,j)=>b.lower>=A.bounds[j].lower&&b.upper<=A.bounds[j].upper));
 }
 return {assertions:count,groups,fixtures:360,feasible,contradictory,queryN,seed:"0x51453033"};
}
console.log(JSON.stringify(tests(api),null,2));
