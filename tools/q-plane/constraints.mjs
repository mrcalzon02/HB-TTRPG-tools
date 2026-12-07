// E03: exact finite-population constraints, bounded search and conflict replay.
function createConstraints(){
 const SCHEMA="q-plane/count-network@0.1",MAX_STATES=16,MAX_TOTAL=128,MAX_OBS=128,MAX_QUERIES=32,MAX_BUDGET=2000000;
 const plain=x=>x!==null&&typeof x==="object"&&(Object.getPrototypeOf(x)===Object.prototype||Object.getPrototypeOf(x)===null),exact=(x,k)=>plain(x)&&Object.keys(x).length===k.length&&k.every(y=>Object.prototype.hasOwnProperty.call(x,y)),arr=x=>Array.isArray(x)&&Object.keys(x).length===x.length&&Array.from({length:x.length},(_,i)=>Object.prototype.hasOwnProperty.call(x,i)).every(Boolean),label=x=>typeof x==="string"&&x.length>0&&x.length<=256&&x.trim()===x,integer=(x,a,b)=>Number.isSafeInteger(x)&&x>=a&&x<=b,eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),sum=x=>x.reduce((a,b)=>a+b,0);
 function freeze(x){if(x&&typeof x==="object"){Object.values(x).forEach(freeze);Object.freeze(x)}return x}
 const R=(status,body={})=>freeze({status,...body}),bad=(code,status="invalid")=>R(status,{code});
 function scope(s){return exact(s,["population","frame","epoch","context","unit"])&&["population","frame","context","unit"].every(k=>label(s[k]))&&Number.isSafeInteger(s.epoch)?{population:s.population,frame:s.frame,epoch:s.epoch,context:s.context,unit:s.unit}:null}
 function event(e,states){if(!arr(e)||e.length>states.length||new Set(e).size!==e.length||e.some(x=>!states.includes(x)))return null;return states.filter(x=>e.includes(x))}
 function network(n){
  if(!exact(n,["schema","scope","states","total","observations"])||n.schema!==SCHEMA)return bad("schema");
  const s=scope(n.scope);if(!s)return bad("scope");
  if(!arr(n.states)||n.states.length===0||n.states.length>MAX_STATES||!n.states.every(label)||new Set(n.states).size!==n.states.length||!integer(n.total,1,MAX_TOTAL)||!arr(n.observations)||n.observations.length>MAX_OBS)return bad("network-domain");
  const ids=new Set,obs=[];
  for(const o of n.observations){
   if(!exact(o,["id","scope","event","lower","upper"])||!label(o.id)||ids.has(o.id)||!integer(o.lower,0,n.total)||!integer(o.upper,o.lower,n.total))return bad("observation");
   const os=scope(o.scope);if(!os)return bad("observation-scope");if(!eq(os,s))return bad("scope-mismatch","undefined");
   const e=event(o.event,n.states);if(e===null)return bad("event-support");
   ids.add(o.id);obs.push({id:o.id,scope:os,event:e,lower:o.lower,upper:o.upper});
  }
  return R("ok",{value:{schema:SCHEMA,scope:s,states:n.states.slice(),total:n.total,observations:obs}})
 }
 function append(n,o){const a=network(n);if(a.status!=="ok")return a;return network({...a.value,observations:[...a.value.observations,o]})}
 function queries(q,n){if(!arr(q)||q.length>MAX_QUERIES)return null;const ids=new Set,out=[];for(const x of q){if(!exact(x,["id","event"])||!label(x.id)||ids.has(x.id))return null;const e=event(x.event,n.states);if(e===null)return null;ids.add(x.id);out.push({id:x.id,event:e})}return out}
 const amount=(w,e,states)=>sum(w.map((x,i)=>e.includes(states[i])?x:0));
 function witness(n,w){return arr(w)&&w.length===n.states.length&&w.every(x=>integer(x,0,n.total))&&sum(w)===n.total&&n.observations.every(o=>{const x=amount(w,o.event,n.states);return x>=o.lower&&x<=o.upper})}
 function checkWitness(n,w){const a=network(n);if(a.status!=="ok")return a;return R("ok",{valid:witness(a.value,w)})}
 const budget=b=>integer(b,1,MAX_BUDGET)?{limit:b,used:0,exhausted:false}:null;
 function tick(b){if(b.used>=b.limit){b.exhausted=true;return false}b.used++;return true}
 // Search all compositions, pruning only when an observation cannot intersect remaining capacity.
 function search(n,q,b,stop=false,prune=true){
  const d=n.states.length,N=n.total,obs=n.observations,mem=obs.map(o=>n.states.map(s=>o.event.includes(s))),qm=q.map(o=>n.states.map(s=>o.event.includes(s))),partial=obs.map(()=>0),w=Array(d).fill(0);
  const suffix=mem.map(m=>Array.from({length:d+1},(_,i)=>{const a=m.slice(i);return [a.length>0&&a.every(Boolean),a.some(Boolean)]}));
  let count=0n,first=null;const bounds=q.map(x=>({id:x.id,lo:Infinity,hi:-Infinity,lowWitness:null,highWitness:null}));
  function visit(i,left){
   if(!tick(b))return;
   if(prune)for(let j=0;j<obs.length;j++){const [all,any]=suffix[j][i],lo=partial[j]+(all?left:0),hi=partial[j]+(any?left:0);if(lo>obs[j].upper||hi<obs[j].lower)return}
   if(i===d){
    if(left!==0||(!prune&&!witness(n,w)))return;
    count++;if(first===null)first=w.slice();
    for(let j=0;j<q.length;j++){const x=sum(w.map((v,k)=>qm[j][k]?v:0)),z=bounds[j];if(x<z.lo){z.lo=x;z.lowWitness=w.slice()}if(x>z.hi){z.hi=x;z.highWitness=w.slice()}}
    return;
   }
   const min=i===d-1?left:0;
   for(let k=min;k<=left;k++){
    w[i]=k;for(let j=0;j<obs.length;j++)if(mem[j][i])partial[j]+=k;
    visit(i+1,left-k);
    for(let j=0;j<obs.length;j++)if(mem[j][i])partial[j]-=k;
    if(b.exhausted||(stop&&first!==null))return;
   }
  }
  visit(0,N);return {count,first,bounds};
 }
 function fraction(n,d){let a=n,b=d;while(b){[a,b]=[b,a%b]}return d/a===1?String(n/a):`${n/a}/${d/a}`}
 function solve(input,q=[],maxNodes=200000){
  const a=network(input);if(a.status!=="ok")return a;const n=a.value,Q=queries(q,n),b=budget(maxNodes);if(!Q)return bad("queries");if(!b)return bad("budget");
  const s=search(n,Q,b);if(b.exhausted)return R("incomplete",{code:"search-limit",visited:b.used,source:n});
  if(!s.count)return R("contradictory",{visited:b.used,source:n,feasibleCount:"0"});
  return R("ok",{source:n,visited:b.used,feasibleCount:String(s.count),witness:s.first,bounds:s.bounds.map(z=>({id:z.id,status:z.lo===z.hi?"determined":"ambiguous",lower:z.lo,upper:z.hi,probability:[fraction(z.lo,n.total),fraction(z.hi,n.total)],lowWitness:z.lowWitness,highWitness:z.highWitness}))})
 }
 function conflict(input,maxNodes=200000){
  const a=network(input);if(a.status!=="ok")return a;const n=a.value,b=budget(maxNodes);if(!b)return bad("budget");
  const s=search(n,[],b,true);if(b.exhausted)return R("incomplete",{code:"search-limit",visited:b.used});if(s.first)return R("ok",{witness:s.first,visited:b.used});
  let core=n.observations.slice();
  for(let i=0;i<core.length;){const rest=core.filter((_,j)=>i!==j),z=search({...n,observations:rest},[],b,true);if(b.exhausted)return R("incomplete",{code:"core-limit",contradictionProven:true,visited:b.used});if(!z.first)core=rest;else i++}
  const deletions=[];
  for(const o of core){const z=search({...n,observations:core.filter(x=>x.id!==o.id)},[],b,true);if(b.exhausted)return R("incomplete",{code:"core-limit",contradictionProven:true,visited:b.used});if(!z.first)throw Error("core invariant");deletions.push({removed:o.id,witness:z.first})}
  return R("contradictory",{visited:b.used,certificate:{schema:"q-plane/count-conflict@0.1",source:n,core:core.map(x=>x.id),deletions}})
 }
 // Independent unpruned verification of the conflict, plus direct checks of deletion witnesses.
 function verifyConflict(input,c,maxNodes=200000){
  const a=network(input);if(a.status!=="ok")return a;const n=a.value,b=budget(maxNodes);if(!b)return bad("budget");
  if(!exact(c,["schema","source","core","deletions"])||c.schema!=="q-plane/count-conflict@0.1"||!eq(c.source,n)||!arr(c.core)||!c.core.length||new Set(c.core).size!==c.core.length||!arr(c.deletions)||c.deletions.length!==c.core.length)return R("ok",{valid:false,code:"certificate-shape"});
  const obs=c.core.map(id=>n.observations.find(o=>o.id===id));if(obs.some(o=>!o))return R("ok",{valid:false,code:"unknown-observation"});
  for(let i=0;i<obs.length;i++){const d=c.deletions[i];if(!exact(d,["removed","witness"])||d.removed!==obs[i].id||!witness({...n,observations:obs.filter((_,j)=>i!==j)},d.witness))return R("ok",{valid:false,code:"deletion-witness"})}
  const s=search({...n,observations:obs},[],b,true,false);
  if(b.exhausted)return R("incomplete",{code:"verification-limit",visited:b.used});
  return R("ok",{valid:s.first===null,visited:b.used})
 }
 return Object.freeze({SCHEMA,network,append,checkWitness,solve,conflict,verifyConflict});
}
export const {SCHEMA,network,append,checkWitness,solve,conflict,verifyConflict}=createConstraints();
