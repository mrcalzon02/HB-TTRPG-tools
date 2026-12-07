// E06: explicit adapters; caller-declared binding semantics, not automatic calibration.
import * as core from "./core.mjs";
import * as transforms from "./transforms.mjs";
import * as constraints from "./constraints.mjs";
import * as geometry from "./geometry.mjs";
import * as succession from "./succession.mjs";
function createIntegration(core,transforms,constraints,geometry,succession){
 const own=(o,k)=>Object.prototype.hasOwnProperty.call(o,k),plain=x=>x!==null&&typeof x==="object"&&(Object.getPrototypeOf(x)===Object.prototype||Object.getPrototypeOf(x)===null),exact=(x,k)=>plain(x)&&Object.keys(x).length===k.length&&k.every(y=>own(x,y)),arr=x=>Array.isArray(x)&&Object.keys(x).length===x.length&&Array.from({length:x.length},(_,i)=>own(x,i)).every(Boolean),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),label=x=>typeof x==="string"&&x.length>0&&x.length<=256&&x.trim()===x;
 function freeze(x){if(x&&typeof x==="object"){Object.values(x).forEach(freeze);Object.freeze(x)}return x}
 const R=(status,body={})=>freeze({status,...body}),bad=(code,status="invalid")=>R(status,{code});
 // A declared same-point and plane binding, not automatic geometric calibration.
 function appendViewSample(graph,view,binding){
  const a=geometry.record(graph);if(a.status!=="ok")return a;
  if(!exact(view,["source","bridges","frame","states"])||!exact(binding,["graphId","sourceId","plane","context","sampleId","q"]))return bad("binding");
  const v=transforms.view(view.source,view.bridges);if(v.status!=="ok")return v;if(!eq(v.value,view))return bad("view-integrity");
  const G=a.value,V=v.value,S=V.source;
  if(binding.graphId!==G.id||binding.sourceId!==S.id||binding.plane!==G.scope.plane||S.frame.id!==G.scope.frame||S.frame.epoch!==G.scope.epoch||S.frame.unit!==G.scope.unit)return bad("geometry-binding-scope","undefined");
  const p=V.states.find(s=>s.context===binding.context);if(!p)return bad("context-binding","undefined");
  const original=transforms.view(S,[]);if(original.status!=="ok")return original;
  const o=original.value.states.find(s=>s.context===binding.context);
  if(!o||o.delta!==p.delta)return bad("delta-invariance","undefined");
  const next=geometry.append(G,{id:binding.sampleId,q:binding.q,delta:[p.delta,p.delta],lateral:null});
  if(next.status!=="ok")return next;
  return R("ok",{value:next.value,provenance:{graph:G,view:V,binding:{...binding},derivedDelta:p.delta,assumption:"caller-declared same point, normalized progression and inherited plane"}})
 }
 // Restrict a finite count population using explicitly mapped joint support, not a probability over paths.
 function constrainCounts(network,relation,binding){
  const n=constraints.network(network),r=core.restoreRelation(relation);if(n.status!=="ok")return n;if(r.status!=="ok")return r;
  const N=n.value,A=r.value;
  if(!exact(binding,["population","source","observationId","mapping"])||!label(binding.observationId)||!arr(binding.mapping)||binding.mapping.length!==N.states.length)return bad("count-binding");
  if(binding.population!==N.scope.population||N.scope.frame!==A.to.frame||N.scope.epoch!==A.to.epoch||N.scope.context!==A.to.context||!A.from.domain.includes(binding.source))return bad("count-binding-scope","undefined");
  const seen=new Set,tuples=new Set,excluded=[];
  for(const row of binding.mapping){
   if(!exact(row,["state","context","target"])||!N.states.includes(row.state)||seen.has(row.state)||!A.contexts.includes(row.context)||!A.to.domain.includes(row.target))return bad("count-binding-map");
   const k=JSON.stringify([row.context,row.target]);if(tuples.has(k))return bad("duplicate-joint-assignment");tuples.add(k);seen.add(row.state);
   if(!A.tuples.some(t=>t[0]===row.context&&t[1]===binding.source&&t[2]===row.target))excluded.push(row.state)
  }
  const obs={id:binding.observationId,scope:N.scope,event:excluded,lower:0,upper:0},q=constraints.append(N,obs);if(q.status!=="ok")return q;
  return R("ok",{value:q.value,provenance:{network:N,relation:A,binding:{...binding,mapping:binding.mapping.map(x=>({...x}))},assumption:"same source label and relation support apply to every member of declared population"}})
 }
 function integerPeakBounds(graph,N=32){
  const e=geometry.envelope(graph,N);if(e.status!=="ok")return e;
  const parse=s=>{const [n,d="1"]=s.split("/");return [BigInt(n),BigInt(d)]},[l,d]=parse(e.maximumMagnitude[0]),[u,f]=parse(e.maximumMagnitude[1]),lo=(l+d-1n)/d,hi=u/f;
  if(lo>hi)return R("contradictory",{code:"no-integer-peak",envelope:e});
  return R("ok",{lower:String(lo),upper:String(hi),envelope:e,assumption:"peak magnitude is an integer in declared units"})
 }
 function peakSuccession(input){
  if(!exact(input,["scope","graphs","states","contexts","stateCost","grid","budget"])||!arr(input.graphs)||input.graphs.length<1||input.graphs.length>256||!arr(input.states)||input.states.length<1||input.states.length>16||input.states.some(x=>!Number.isSafeInteger(x)||x<0||x>1000000)||!plain(input.scope))return bad("peak-succession");
  const graphResults=[],epochs=[];let first=null;
  for(const g of input.graphs){
   const e=integerPeakBounds(g,input.grid);if(e.status!=="ok")return e;
   const s=e.envelope.source.scope;
   const invariant={frame:s.frame,plane:s.plane,unit:s.unit,source:s.source,terminal:s.terminal,progression:s.progression,sign:e.envelope.source.sign,chord:e.envelope.source.chord};
   if(first===null)first=invariant;
   if(!eq(first,invariant)||input.scope.frame!==s.frame||input.scope.unit!==s.unit)return bad("peak-series-scope","undefined");
   const l=BigInt(e.lower),u=BigInt(e.upper);
   const states=input.states.filter(x=>BigInt(x)>=l&&BigInt(x)<=u);
   if(!states.length)return R("contradictory",{code:"no-catalog-peak",envelope:e.envelope,assumption:"declared finite integer peak catalog"});
   epochs.push({epoch:s.epoch,scope:{...input.scope},observations:[{id:`peak-${epochs.length}`,lower:Math.min(...states),upper:Math.max(...states),knownOffset:0,sensitivity:0}]});
   graphResults.push(e)
  }
  const source={schema:succession.SCHEMA,scope:{...input.scope},states:input.states.slice(),offsets:[0],contexts:arr(input.contexts)?input.contexts.slice():input.contexts,costs:{state:input.stateCost,frame:0,violation:null},epochs};
  const result=succession.solve(source,input.budget);
  if(result.status!=="ok")return R(result.status,{code:result.code,temporal:result,geometry:graphResults});
  return R("ok",{temporal:result,geometry:graphResults,assumption:"caller-declared common series; integer peak catalog; hard necessary envelopes; no latent offset or context sensitivity; optimal histories are not all admissible histories",globallyFeasible:null})
 }
 return Object.freeze({appendViewSample,constrainCounts,integerPeakBounds,peakSuccession})
}
export const {appendViewSample,constrainCounts,integerPeakBounds,peakSuccession}=createIntegration(core,transforms,constraints,geometry,succession);
