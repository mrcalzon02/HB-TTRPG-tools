// Q-Plane experimental core v0.1 — pure ES module, JSON-compatible inputs.
function createCore(){
 const SCHEMA="q-plane/relation@0.1",BRANCHES=Object.freeze(["VT+","VT-","VR+","VR-"]);
 const own=(o,k)=>Object.prototype.hasOwnProperty.call(o,k),plain=o=>o!==null&&typeof o==="object"&&(Object.getPrototypeOf(o)===Object.prototype||Object.getPrototypeOf(o)===null);
 const label=x=>typeof x==="string"&&x.length>0&&x.length<=256&&x.trim()===x;
 const exact=(o,fields)=>plain(o)&&Object.keys(o).length===fields.length&&fields.every(k=>own(o,k));
 const arr=a=>Array.isArray(a)&&Object.keys(a).length===a.length&&Array.from({length:a.length},(_,i)=>own(a,i)).every(Boolean);
 const labels=a=>arr(a)&&a.length>0&&a.every(label)&&new Set(a).size===a.length;
 const deepFreeze=x=>{if(x&&typeof x==="object"){Object.values(x).forEach(deepFreeze);Object.freeze(x)}return x};
 const result=(status,body={})=>deepFreeze({status,...body});
 const fail=(status,code,detail)=>result(status,{code,detail});
 const boundaryFields=["attachment","branch","progression","frame","epoch","quantity","unit","context","domain"];
 function boundary(b){
  if(!exact(b,boundaryFields))return fail("invalid","boundary-fields","Boundary requires exactly the documented fields.");
  for(const k of boundaryFields.filter(k=>k!=="domain"&&k!=="epoch"))if(!label(b[k]))return fail("invalid","boundary-label",k);
  if(!BRANCHES.includes(b.branch)||!Number.isSafeInteger(b.epoch)||!labels(b.domain))return fail("invalid","boundary-value","Invalid branch, epoch or domain.");
  return result("ok",{value:{...Object.fromEntries(boundaryFields.filter(k=>k!=="domain").map(k=>[k,b[k]])),domain:b.domain.slice()}});
 }
 const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b),key=a=>JSON.stringify(a),finite=x=>typeof x==="number"&&Number.isFinite(x);
 function normalize(input,lineage){
  if(!exact(input,["id","from","to","contexts","tuples"])||!label(input.id))return fail("invalid","relation-fields","Invalid relation record.");
  const a=boundary(input.from),b=boundary(input.to);
  if(a.status!=="ok")return a;if(b.status!=="ok")return b;
  if(a.value.context!==b.value.context)return fail("undefined","context-scope","A relation must use one explicitly shared context namespace.");
  if(!labels(input.contexts)||!arr(input.tuples))return fail("invalid","relation-support","Invalid contexts or tuple array.");
  if(!arr(lineage)||!lineage.every(x=>exact(x,["id","direction"])&&label(x.id)&&[1,-1].includes(x.direction)))return fail("invalid","lineage","Invalid lineage entries.");
  const hi=new Map(input.contexts.map((v,i)=>[v,i])),ai=new Map(a.value.domain.map((v,i)=>[v,i])),bi=new Map(b.value.domain.map((v,i)=>[v,i])),tuples=new Map;
  for(const t of input.tuples){
   if(!arr(t)||t.length!==3||!hi.has(t[0])||!ai.has(t[1])||!bi.has(t[2]))return fail("invalid","tuple-domain","Tuple lies outside declared support.");
   tuples.set(key(t),t.slice());
  }
  const sorted=[...tuples.values()].sort((x,y)=>hi.get(x[0])-hi.get(y[0])||ai.get(x[1])-ai.get(y[1])||bi.get(x[2])-bi.get(y[2]));
  return result("ok",{value:{schema:SCHEMA,id:input.id,from:a.value,to:b.value,contexts:input.contexts.slice(),tuples:sorted,lineage:lineage.map(x=>({id:x.id,direction:x.direction}))}});
 }
 function createRelation(input){return normalize(input,[{id:input?.id,direction:1}])}
 function restoreRelation(input){
  if(!exact(input,["schema","id","from","to","contexts","tuples","lineage"])||input.schema!==SCHEMA)return fail("invalid","schema","Unknown or malformed relation schema.");
  return normalize({id:input.id,from:input.from,to:input.to,contexts:input.contexts,tuples:input.tuples},input.lineage)
 }
 function compose(left,right,id){
  const a=restoreRelation(left),b=restoreRelation(right);
  if(a.status!=="ok")return a;if(b.status!=="ok")return b;
  const A=a.value,B=b.value;
  if(!label(id))return fail("invalid","id","Supply a derived record ID.");
  if(!equal(A.to,B.from))return fail("undefined","boundary-mismatch","Intermediate attachment type or domain differs; an explicit bridge is required.");
  if(!equal(A.contexts,B.contexts))return fail("undefined","context-domain","Shared context domains differ.");
  const index=new Map;
  for(const [h,b,c] of B.tuples){const k=key([h,b]);if(!index.has(k))index.set(k,[]);index.get(k).push(c)}
  const out=[];for(const [h,a,b] of A.tuples)for(const c of index.get(key([h,b]))||[])out.push([h,a,c]);
  return normalize({id,from:A.from,to:B.to,contexts:A.contexts,tuples:out},[...A.lineage,...B.lineage])
 }
 function identity(type,contexts,id){
  const b=boundary(type);if(b.status!=="ok")return b;
  if(!labels(contexts))return fail("invalid","context-domain","Invalid context domain.");
  return normalize({id,from:b.value,to:b.value,contexts,tuples:contexts.flatMap(h=>b.value.domain.map(x=>[h,x,x]))},[])
 }
 function converse(relation,id){
  const a=restoreRelation(relation);if(a.status!=="ok")return a;const A=a.value;
  return normalize({id,from:A.to,to:A.from,contexts:A.contexts,tuples:A.tuples.map(([h,x,y])=>[h,y,x])},A.lineage.slice().reverse().map(x=>({id:x.id,direction:-x.direction})))
 }
 function query(relation,source,context=null){
  const a=restoreRelation(relation);if(a.status!=="ok")return a;const A=a.value;
  if(!A.from.domain.includes(source)||(context!==null&&!A.contexts.includes(context)))return fail("undefined","query-domain","Query outside declared support.");
  const matches=A.tuples.filter(([h,x])=>x===source&&(context===null||h===context)),targets=A.to.domain.filter(y=>matches.some(t=>t[2]===y));
  return result(targets.length===0?"contradictory":targets.length===1?"determined":"ambiguous",{targets,witnesses:matches,lineage:A.lineage})
 }
 // Structural gate only: internal relation identities do not create geometric links.
 function classifyLink(from,to,delta=null){
  const a=boundary(from),b=boundary(to);if(a.status!=="ok")return a;if(b.status!=="ok")return b;
  const A=a.value,B=b.value;
  if(["frame","epoch","progression","unit","quantity","context"].some(k=>A[k]!==B[k]))return fail("undefined","bridge-required","An explicit compatible bridge is required.");
  if(delta!==null){
   if(!exact(delta,["model","amplitude","sign","eccentricity"]))return fail("invalid","delta-fields","Invalid Delta descriptor.");
   if(delta.model!=="eccentric-half-wave")return fail("unsupported","delta-model","Only the restricted half-wave descriptor is recognized.");
   if(!finite(delta.amplitude)||delta.amplitude<=0||![1,-1].includes(delta.sign)||!finite(delta.eccentricity)||Math.abs(delta.eccentricity)>=1)return fail("invalid","delta-value","Positive amplitude, signed polarity and |e|<1 required.");
  }
  const sameFamily=A.branch.slice(0,2)===B.branch.slice(0,2);
  if(sameFamily&&delta===null)return fail("undefined","nonzero-delta-required","Same-family direct link requires nonzero parasitic Delta.");
  if(!sameFamily&&A.branch[2]===B.branch[2])return fail("unsupported","branch-combination","This branch combination has no adopted arithmetic rule.");
  return result("ok",{gate:"structural-only",family:sameFamily?"same-family-delta":"ordinary-cross-family",geometryVerified:false,delta:delta===null?null:{...delta}})
 }
 return Object.freeze({SCHEMA,BRANCHES,boundary,createRelation,restoreRelation,compose,identity,converse,query,classifyLink});
}
export const { SCHEMA, BRANCHES, boundary, createRelation, restoreRelation, compose, identity, converse, query, classifyLink } = createCore();
