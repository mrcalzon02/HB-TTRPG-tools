import * as api from "../tools/q-plane/succession.mjs";
function tests(api){
 let count=0,groups={};const check=(k,v)=>{if(!v)throw Error(k+" "+count);count++;groups[k]=(groups[k]||0)+1},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),range=n=>Array.from({length:n},(_,i)=>i);
 const scope={series:"S",frame:"F",unit:"u",context:"H"},epoch=(t,y,a=0,f=0)=>({epoch:t,scope,observations:[{id:"o"+t,lower:y,upper:y,knownOffset:f,sensitivity:a}]}),make=(epochs,costs={state:2,frame:2,violation:3})=>({schema:api.SCHEMA,scope,states:[0,1],offsets:[0,1],contexts:[0,1],costs,epochs});
 const tie=make([epoch(0,0),epoch(1,1)]),a=api.solve(tie);
 check("state versus frame ambiguity",a.status==="ok"&&a.optimalPathCount==="4"&&eq(a.alternatives[1].transitionKinds,["frame","state"]));
 check("prefix paths distinct from retrospective",a.layers[0].paths==="2"&&a.alternatives[0].candidates.length===2);
 for(let i=0;i<4;i++){const p=api.pathAt(tie,String(i));check("ranked path audit",p.status==="ok"&&p.audit.valid&&p.audit.cost===2)}
 check("out of range path",api.pathAt(tie,"4").status==="undefined");
 check("explicit known frame change",api.solve(make([epoch(0,0),epoch(1,5,0,5)])).optimalCost===0);
 check("hard contradiction",api.solve(make([epoch(0,99)],{state:2,frame:2,violation:null})).status==="contradictory");
 check("robust mismatch not contradiction",api.solve(make([epoch(0,99)])).optimalCost===3);
 check("budget explicit",api.solve(tie,1).status==="incomplete");
 check("bad epoch order",api.append(tie,epoch(1,0)).status==="invalid");
 check("scope mismatch",api.append(tie,{...epoch(2,1),scope:{...scope,unit:"other"}}).status==="undefined");
 check("duplicate observation",api.append(tie,{...epoch(2,1),observations:tie.epochs[0].observations}).status==="invalid");
 check("shared context audit",api.audit(tie,[0,4]).valid===false);
 check("immutable copy",Object.isFrozen(a.source.epochs[0].observations)&&!Object.isFrozen(tie.epochs[0].observations));
 const huge=make(range(80).map(t=>epoch(t,0)),{state:0,frame:0,violation:1});huge.states=[-1,0,1];huge.offsets=[-1,0,1];
 const h=api.solve(huge);check("arbitrary precision path counts",h.optimalPathCount===String(2n*3n**80n));
 check("last large rank valid",api.pathAt(huge,String(BigInt(h.optimalPathCount)-1n)).audit.cost===0);
 let seed=0x51453035;const rand=n=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return (seed>>>8)%n};
 function oracle(n){const S=n.contexts.flatMap(h=>n.states.flatMap(x=>n.offsets.map(f=>({x,f,h}))));let best=Infinity,out=[];
  function visit(path,cost){const t=path.length;if(t===n.epochs.length){if(cost<best){best=cost;out=[path]}else if(cost===best)out.push(path);return}
   for(let j=0;j<S.length;j++){const z=S[j],p=t?S[path[t-1]]:null;if(p&&p.h!==z.h)continue;const v=n.epochs[t].observations.filter(o=>{const y=z.x+z.f+o.knownOffset+o.sensitivity*z.h;return y<o.lower||y>o.upper}).length;if(v&&n.costs.violation===null)continue;visit([...path,j],cost+v*(n.costs.violation??0)+(p&&p.x!==z.x?n.costs.state:0)+(p&&p.f!==z.f?n.costs.frame:0))}
  }visit([],0);return {best,out}}
 let feasible=0,contradictory=0,enumeratedPaths=0;
 for(let i=0;i<240;i++){
  const n=make(range(1+rand(4)).map(t=>epoch(t,rand(6)-1,rand(3)-1,rand(3)-1)),{state:rand(4),frame:rand(4),violation:i%4===0?null:1+rand(4)}),E=oracle(n),r=api.solve(n);
  check("exhaustive feasibility",r.status===(E.out.length?"ok":"contradictory"));
  if(!E.out.length){contradictory++;continue}
  feasible++;enumeratedPaths+=E.out.length;
  check("exhaustive minimum",r.optimalCost===E.best);check("all optimal histories counted",r.optimalPathCount===String(E.out.length));
  for(let t=0;t<n.epochs.length;t++){const expected=[...new Set(E.out.map(p=>p[t]))].sort((a,b)=>a-b);check("global optimal nodes equal exhaustive",eq(r.alternatives[t].candidates,expected))}
  const actual=[];for(let j=0;j<E.out.length;j++){const p=api.pathAt(n,String(j));check("each path optimal and valid",p.audit.valid&&p.audit.cost===E.best);actual.push(JSON.stringify(p.path))}
  check("rank enumeration exact and unique",eq(actual.sort(),E.out.map(JSON.stringify).sort()));
  check("serial replay",eq(r,api.solve(JSON.parse(JSON.stringify(r.source)))));
 }
 return {assertions:count,groups,fixtures:240,feasible,contradictory,enumeratedPaths,seed:"0x51453035"};
}
console.log(JSON.stringify(tests(api),null,2));
