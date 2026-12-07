// E04: exact rational graph envelopes and separate approximate eccentric model.
function createGeometry(){
 const SCHEMA="q-plane/graph-envelope@0.1", MAX_GRID=256, MAX_SAMPLES=32;
 const own=(x,k)=>Object.prototype.hasOwnProperty.call(x,k),plain=x=>x!==null&&typeof x==="object"&&(Object.getPrototypeOf(x)===Object.prototype||Object.getPrototypeOf(x)===null),exact=(x,k)=>plain(x)&&Object.keys(x).length===k.length&&k.every(y=>own(x,y)),arr=x=>Array.isArray(x)&&Object.keys(x).length===x.length&&Array.from({length:x.length},(_,i)=>own(x,i)).every(Boolean),label=x=>typeof x==="string"&&x.length>0&&x.length<=256&&x.trim()===x;
 function freeze(x){if(x&&typeof x==="object"){Object.values(x).forEach(freeze);Object.freeze(x)}return x}
 const R=(status,body={})=>freeze({status,...body}),bad=(code,status="invalid")=>R(status,{code});
 const abs=a=>a<0n?-a:a;
 function gcd(a,b){a=abs(a);b=abs(b);while(b)[a,b]=[b,a%b];return a}
 function rat(n,d=1n){if(!d)throw Error("zero denominator");if(d<0n){n=-n;d=-d}const g=gcd(n,d);return [n/g,d/g]}
 const Z=rat(0n),O=rat(1n),T=rat(2n);
 function parse(s){if(typeof s!=="string"||s.length>96||! /^-?\d+(?:\/-?\d+)?$/.test(s))return null;const [a,b="1"]=s.split("/");return BigInt(b)===0n?null:rat(BigInt(a),BigInt(b))}
 const fmt=([n,d])=>d===1n?String(n):`${n}/${d}`,add=(a,b)=>rat(a[0]*b[1]+b[0]*a[1],a[1]*b[1]),neg=a=>[-a[0],a[1]],sub=(a,b)=>add(a,neg(b)),mul=(a,b)=>rat(a[0]*b[0],a[1]*b[1]),div=(a,b)=>rat(a[0]*b[1],a[1]*b[0]),cmp=(a,b)=>{const x=a[0]*b[1]-b[0]*a[1];return x<0n?-1:x>0n?1:0},min=(a,b)=>cmp(a,b)<=0?a:b,max=(a,b)=>cmp(a,b)>=0?a:b,sq=a=>mul(a,a),scale=(a,s)=>s===1?a:neg(a),minAll=a=>a.reduce(min),maxAll=a=>a.reduce(max);
 const interval=x=>{if(!arr(x)||x.length!==2)return null;const a=x.map(parse);return a.every(Boolean)&&cmp(a[0],a[1])<=0?a:null};
 const print=x=>x.map(fmt),orient=(x,s)=>s===1?x:[neg(x[1]),neg(x[0])],intersect=(a,b)=>[max(a[0],b[0]),min(a[1],b[1])],zero=x=>cmp(x[0],Z)===0&&cmp(x[1],Z)===0;
 function normalized(x){
  if(!exact(x,["schema","id","scope","chord","sign","normalM","lateralM","samples","startSlope","endSlope"])||x.schema!==SCHEMA||!label(x.id))return bad("schema");
  if(!exact(x.scope,["frame","plane","epoch","unit","source","terminal","progression"])||!["frame","plane","unit","source","terminal","progression"].every(k=>label(x.scope[k]))||!Number.isSafeInteger(x.scope.epoch)||x.scope.source===x.scope.terminal)return bad("scope");
  const L=parse(x.chord),M=parse(x.normalM),Y=parse(x.lateralM);
  if(!L||!M||!Y||cmp(L,Z)<=0||cmp(M,Z)<0||cmp(Y,Z)<0||![1,-1].includes(x.sign))return bad("geometry");
  if(!arr(x.samples)||x.samples.length<2||x.samples.length>MAX_SAMPLES)return bad("samples");
  const ss=[],ids=new Set;
  for(const s of x.samples){
   if(!exact(s,["id","q","delta","lateral"])||!label(s.id)||ids.has(s.id))return bad("sample");
   const q=parse(s.q),z=interval(s.delta),y=s.lateral===null?null:interval(s.lateral);
   if(!q||cmp(q,Z)<0||cmp(q,O)>0||!z||(s.lateral!==null&&!y))return bad("sample-value");
   if(ss.length&&cmp(ss[ss.length-1].q,q)>=0)return bad("sample-order");
   ids.add(s.id);ss.push({id:s.id,q,z,y});
  }
  const a=ss[0],b=ss[ss.length-1];
  if(cmp(a.q,Z)!==0||cmp(b.q,O)!==0||!zero(a.z)||!zero(b.z)||!a.y||!b.y||!zero(a.y)||!zero(b.y))return bad("endpoint-constraints");
  const m0=x.startSlope===null?null:interval(x.startSlope),m1=x.endSlope===null?null:interval(x.endSlope);
  if((x.startSlope!==null&&!m0)||(x.endSlope!==null&&!m1))return bad("slope-interval");
  const value={schema:SCHEMA,id:x.id,scope:Object.fromEntries(["frame","plane","epoch","unit","source","terminal","progression"].map(k=>[k,x.scope[k]])),chord:fmt(L),sign:x.sign,normalM:fmt(M),lateralM:fmt(Y),samples:ss.map(s=>({id:s.id,q:fmt(s.q),delta:print(s.z),lateral:s.y?print(s.y):null})),startSlope:m0?print(m0):null,endSlope:m1?print(m1):null};
  return {status:"ok",value,L,M,Y,ss:ss.map(s=>({...s,z:orient(s.z,x.sign)})),m0:m0?orient(m0,x.sign):null,m1:m1?orient(m1,x.sign):null};
 }
 function record(x){const a=normalized(x);return a.status==="ok"?R("ok",{value:a.value}):a}
 function append(x,s){
  const a=normalized(x);if(a.status!=="ok")return a;
  if(!exact(s,["id","q","delta","lateral"]))return bad("sample");const q=parse(s.q);if(!q)return bad("sample-value");
  const list=a.value.samples.slice();let i=list.findIndex(v=>cmp(parse(v.q),q)>=0);if(i<0)i=list.length;list.splice(i,0,s);
  return record({...a.value,samples:list})
 }
 function pairs(ss,k){const out=[];for(let i=0;i<ss.length-1;i++)for(let j=i+1;j<ss.length;j++)if(ss[i][k]&&ss[j][k])out.push([ss[i].q,ss[j].q,ss[i][k],ss[j][k]]);return out}
 function interp(q,ps,M,initial=null){
  let v=initial;
  for(const [a,b,z,w] of ps){
   if(cmp(q,a)<0||cmp(q,b)>0)continue;
   const t=div(sub(q,a),sub(b,a)),r=div(mul(M,mul(sub(q,a),sub(b,q))),T),u=sub(O,t);
   const bounds=[sub(add(mul(u,z[0]),mul(t,w[0])),r),add(add(mul(u,z[1]),mul(t,w[1])),r)];
   v=v?intersect(v,bounds):bounds
  }
  return v;
 }
 function normalAt(a,q,ps){
  let v=interp(q,ps,a.M);v=[max(Z,v[0]),v[1]];
  if(a.m0){const r=div(mul(a.M,sq(q)),T);v=intersect(v,[sub(mul(a.m0[0],q),r),add(mul(a.m0[1],q),r)])}
  if(a.m1){const t=sub(O,q),r=div(mul(a.M,sq(t)),T);v=intersect(v,[sub(mul(neg(a.m1[1]),t),r),add(mul(neg(a.m1[0]),t),r)])}
  return v
 }
 function at(x,q){
  const a=normalized(x),p=parse(q);if(a.status!=="ok")return a;if(!p||cmp(p,Z)<0||cmp(p,O)>0)return bad("q-domain","undefined");
  const z=normalAt(a,p,pairs(a.ss,"z")),y=interp(p,pairs(a.ss,"y"),a.Y);
  if(cmp(z[0],z[1])>0||cmp(y[0],y[1])>0)return R("contradictory",{code:"empty-point-envelope",q:fmt(p)});
  return R("ok",{q:fmt(p),orientedDelta:print(z),signedDelta:print(orient(z,a.value.sign)),lateral:print(y),globallyFeasible:null})
 }
 function avgDist(q,a,b){
  const mid=div(add(a,b),T);
  if(cmp(q,a)<=0)return sub(mid,q);if(cmp(q,b)>=0)return sub(q,mid);
  return div(add(sq(sub(q,a)),sq(sub(b,q))),mul(T,sub(b,a)))
 }
 function slope(a,b,ps,M){
  let v=null;
  for(const [u,w,y,z] of ps){
   const d=sub(w,u),r=mul(M,max(avgDist(a,u,w),avgDist(b,u,w))),x=[sub(div(sub(z[0],y[1]),d),r),add(div(sub(z[1],y[0]),d),r)];
   v=v?intersect(v,x):x;
  }
  return v
 }
 function envelope(x,N=32){
  const a=normalized(x);if(a.status!=="ok")return a;if(!Number.isSafeInteger(N)||N<1||N>MAX_GRID)return bad("grid");
  const zp=pairs(a.ss,"z"),yp=pairs(a.ss,"y"),grid=Array.from({length:N+1},(_,i)=>rat(BigInt(i),BigInt(N))),zs=[],ys=[];
  for(const q of grid){const z=normalAt(a,q,zp),y=interp(q,yp,a.Y);if(cmp(z[0],z[1])>0||cmp(y[0],y[1])>0)return R("contradictory",{code:"empty-point-envelope",q:fmt(q),source:a.value});zs.push(z);ys.push(y)}
  const lower=maxAll(zs.map(z=>z[0])),correction=div(a.M,rat(8n*BigInt(N)*BigInt(N))),cells=[],all=[];
  for(let i=0;i<N;i++){
   const l=grid[i],r=grid[i+1],u=add(max(zs[i][1],zs[i+1][1]),correction),s=slope(l,r,yp,a.Y);
   if(cmp(s[0],s[1])>0)return R("contradictory",{code:"empty-lateral-slope-envelope",cell:[fmt(l),fmt(r)],source:a.value});
   all.push(u);
   if(cmp(u,lower)>=0)cells.push({q:[fmt(l),fmt(r)],upper:fmt(u),tangentRatio:print(s.map(v=>div(v,a.L)))})
  }
  const upper=maxAll(all);
  // Ratio is exact; heading is atan(ratio) in the actual chord-aligned inherited plane.
  // Use internal rational values for extrema (output fractions may exceed input string limits).
  const parseOutput=s=>{const [n,d="1"]=s.split("/");return rat(BigInt(n),BigInt(d))};
  const ratio=[minAll(cells.map(c=>parseOutput(c.tangentRatio[0]))),maxAll(cells.map(c=>parseOutput(c.tangentRatio[1])))];
  return R("ok",{source:a.value,grid:N,points:grid.map((q,i)=>({q:fmt(q),orientedDelta:print(zs[i]),signedDelta:print(orient(zs[i],a.value.sign)),lateral:print(ys[i])})),maximumMagnitude:print([lower,upper]),signedExcursion:print(orient([lower,upper],a.value.sign)),peakCells:cells,tangentRatio:print(ratio),headingRule:"B=atan(tangentRatio), at interior stationary maximum",cellCorrection:fmt(correction),globallyFeasible:null})
 }
 function preferred(model,q){
  if(!exact(model,["model","amplitude","sign","eccentricity"])||model.model!=="eccentric-half-wave")return bad("model","unsupported");
  const {amplitude:A,sign:s,eccentricity:e}=model;
  if(typeof A!=="number"||!Number.isFinite(A)||A<=0||A>1e100||![1,-1].includes(s)||typeof e!=="number"||!Number.isFinite(e)||Math.abs(e)>=1||typeof q!=="number"||!Number.isFinite(q)||q<0||q>1)return bad("model-domain");
  const phase=Math.PI*(q+e*q*(1-q)),z=q===0||q===1?0:s*A*Math.sin(phase),slope=s*A*Math.PI*(1+e*(1-2*q))*Math.cos(phase),peakQ=1/(1+e+Math.sqrt(1+e*e));
  return R("ok",{q,delta:z,derivative:slope,peakQ,maximumMagnitude:A,certified:false,model:{...model}})
 }
 return Object.freeze({SCHEMA,record,append,at,envelope,preferred});
}
export const {SCHEMA,record,append,at,envelope,preferred}=createGeometry();
