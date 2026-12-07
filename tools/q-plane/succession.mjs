// E05: finite temporal alternatives with all optimal predecessor ties.
function createSuccession(){
 const SCHEMA="q-plane/succession@0.1",own=(x,k)=>Object.prototype.hasOwnProperty.call(x,k),plain=x=>x!==null&&typeof x==="object"&&(Object.getPrototypeOf(x)===Object.prototype||Object.getPrototypeOf(x)===null),exact=(x,k)=>plain(x)&&Object.keys(x).length===k.length&&k.every(y=>own(x,y)),arr=x=>Array.isArray(x)&&Object.keys(x).length===x.length&&Array.from({length:x.length},(_,i)=>own(x,i)).every(Boolean),label=x=>typeof x==="string"&&x.length>0&&x.length<=256&&x.trim()===x,integer=(x,a,b)=>Number.isSafeInteger(x)&&x>=a&&x<=b,eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 function freeze(x){if(x&&typeof x==="object"){Object.values(x).forEach(freeze);Object.freeze(x)}return x}
 const R=(status,body={})=>freeze({status,...body}),bad=(code,status="invalid")=>R(status,{code});
 const domain=(x,n)=>arr(x)&&x.length>0&&x.length<=n&&x.every(v=>integer(v,-1000000,1000000))&&new Set(x).size===x.length;
 function scope(x){return exact(x,["series","frame","unit","context"])&&Object.values(x).every(label)?{series:x.series,frame:x.frame,unit:x.unit,context:x.context}:null}
 function record(x){
  if(!exact(x,["schema","scope","states","offsets","contexts","costs","epochs"])||x.schema!==SCHEMA)return bad("schema");
  const s=scope(x.scope);if(!s)return bad("scope");
  if(!domain(x.states,16)||!domain(x.offsets,8)||!domain(x.contexts,8)||x.states.length*x.offsets.length*x.contexts.length>256)return bad("domain");
  const c=x.costs;if(!exact(c,["state","frame","violation"])||!integer(c.state,0,1000000)||!integer(c.frame,0,1000000)||(c.violation!==null&&!integer(c.violation,1,1000000)))return bad("costs");
  if(!arr(x.epochs)||x.epochs.length<1||x.epochs.length>256)return bad("epochs");
  const ids=new Set,epochs=[];
  for(const e of x.epochs){
   if(!exact(e,["epoch","scope","observations"])||!Number.isSafeInteger(e.epoch)||epochs.length&&e.epoch<=epochs[epochs.length-1].epoch||!arr(e.observations)||e.observations.length<1||e.observations.length>16)return bad("epoch");
   const es=scope(e.scope);if(!es)return bad("epoch-scope");if(!eq(es,s))return bad("scope-mismatch","undefined");
   const observations=[];
   for(const o of e.observations){
    if(!exact(o,["id","lower","upper","knownOffset","sensitivity"])||!label(o.id)||ids.has(o.id)||!integer(o.lower,-10000000,10000000)||!integer(o.upper,o.lower,10000000)||!integer(o.knownOffset,-1000000,1000000)||!integer(o.sensitivity,-8,8))return bad("observation");
    ids.add(o.id);observations.push({id:o.id,lower:o.lower,upper:o.upper,knownOffset:o.knownOffset,sensitivity:o.sensitivity})
   }epochs.push({epoch:e.epoch,scope:es,observations})
  }
  return R("ok",{value:{schema:SCHEMA,scope:s,states:x.states.slice(),offsets:x.offsets.slice(),contexts:x.contexts.slice(),costs:{state:c.state,frame:c.frame,violation:c.violation},epochs}})
 }
 function append(x,e){const a=record(x);if(a.status!=="ok")return a;return record({...a.value,epochs:[...a.value.epochs,e]})}
 const candidates=n=>n.contexts.flatMap(h=>n.states.flatMap(x=>n.offsets.map(f=>({x,f,h}))));
 function violations(e,s){return e.observations.filter(o=>{const y=s.x+s.f+o.knownOffset+o.sensitivity*s.h;return y<o.lower||y>o.upper}).map(o=>o.id)}
 const transition=(a,b,c)=>a.h!==b.h?Infinity:(a.x!==b.x?c.state:0)+(a.f!==b.f?c.frame:0);
 function solve(input,budget=2000000){
  const a=record(input);if(a.status!=="ok")return a;const n=a.value;if(!integer(budget,1,10000000))return bad("budget");
  const S=candidates(n),K=S.length,L=n.epochs.length,work=K*L+(L-1)*K*K;
  if(work>budget)return R("incomplete",{code:"transition-budget",required:work,budget,source:n});
  const layers=[],counts=[];let prev=null,prevCounts=null;
  for(let t=0;t<L;t++){
   const nodes=[],current=[],cCounts=[];
   for(let j=0;j<K;j++){
    const vs=violations(n.epochs[t],S[j]),em=vs.length&&n.costs.violation===null?Infinity:vs.length*(n.costs.violation??0);
    let best=Infinity,p=[];
    if(Number.isFinite(em)){
     if(t===0)best=em;
     else for(let i=0;i<K;i++){const cost=prev[i]+transition(S[i],S[j],n.costs)+em;if(!Number.isFinite(cost))continue;if(cost<best){best=cost;p=[i]}else if(cost===best)p.push(i)}
    }
    const ways=Number.isFinite(best)?t===0?1n:p.reduce((s,i)=>s+prevCounts[i],0n):0n;
    current.push(best);cCounts.push(ways);nodes.push({cost:Number.isFinite(best)?best:null,parents:p,paths:String(ways),violations:vs});
   }
   const optimum=Math.min(...current),ends=Number.isFinite(optimum)?current.flatMap((v,j)=>v===optimum?[j]:[]):[];
   const paths=ends.reduce((s,j)=>s+cCounts[j],0n);
   layers.push({epoch:n.epochs[t].epoch,nodes,optimum:Number.isFinite(optimum)?optimum:null,ends,paths:String(paths)});
   counts.push(cCounts);prev=current;prevCounts=cCounts;
   if(!ends.length)return R("contradictory",{code:"no-hard-history",source:n,firstImpossibleEpoch:n.epochs[t].epoch,candidates:S,layers,workBound:work});
  }
  // Mark nodes on globally optimal final paths, separate from prefix-filtered optima.
  const active=Array(L);active[L-1]=layers[L-1].ends.slice();
  for(let t=L-1;t>0;t--)active[t-1]=[...new Set(active[t].flatMap(j=>layers[t].nodes[j].parents))].sort((a,b)=>a-b);
  const alternatives=active.map((js,t)=>{
   const kinds=new Set;
   if(t)for(const j of js)for(const i of layers[t].nodes[j].parents){const a=S[i],b=S[j];kinds.add(a.x!==b.x?(a.f!==b.f?"state-and-frame":"state"):(a.f!==b.f?"frame":"unchanged"))}
   return {epoch:layers[t].epoch,candidates:js,transitionKinds:[...kinds].sort(),possibleViolationIds:[...new Set(js.flatMap(j=>layers[t].nodes[j].violations))].sort()}
  });
  const final=layers[L-1];
  return R("ok",{source:n,candidates:S,layers,optimalCost:final.optimum,optimalPathCount:final.paths,alternatives,modelAdequacy:final.optimum===0?"zero-cost-history":"positive-model-cost",calibrated:false,workBound:work});
 }
 // Direct certificate check for a proposed path. Certifies cost, not optimality by itself.
 function audit(input,path){
  const a=record(input);if(a.status!=="ok")return a;const n=a.value,S=candidates(n);
  if(!arr(path)||path.length!==n.epochs.length||!path.every(j=>integer(j,0,S.length-1)))return bad("path");
  let cost=0,stateChanges=0,frameChanges=0;const rejected=[];
  for(let t=0;t<path.length;t++){const s=S[path[t]],v=violations(n.epochs[t],s);if(v.length&&n.costs.violation===null)return R("ok",{valid:false,code:"hard-violation"});cost+=v.length*(n.costs.violation??0);rejected.push(...v);
   if(t){const p=S[path[t-1]];if(p.h!==s.h)return R("ok",{valid:false,code:"shared-context-change"});stateChanges+=+(p.x!==s.x);frameChanges+=+(p.f!==s.f);cost+=transition(p,s,n.costs)}
  }return R("ok",{valid:true,cost,stateChanges,frameChanges,violations:rejected})
 }
 function pathAt(input,index="0",budget=2000000){
  if(typeof index!=="string"||! /^(0|[1-9][0-9]*)$/.test(index)||index.length>1024)return bad("path-index");
  const a=solve(input,budget);if(a.status!=="ok")return a;let k=BigInt(index);if(k>=BigInt(a.optimalPathCount))return bad("path-index-domain","undefined");
  const p=Array(a.layers.length);
  function choose(layer,ids){for(const j of ids){const c=BigInt(layer.nodes[j].paths);if(k<c)return j;k-=c}throw Error("path count invariant")}
  let t=p.length-1;p[t]=choose(a.layers[t],a.layers[t].ends);
  for(;t>0;t--)p[t-1]=choose(a.layers[t-1],a.layers[t].nodes[p[t]].parents);
  return R("ok",{path:p,audit:audit(a.source,p),optimalCost:a.optimalCost})
 }
 return Object.freeze({SCHEMA,record,append,solve,audit,pathAt});
}
export const {SCHEMA,record,append,solve,audit,pathAt}=createSuccession();
