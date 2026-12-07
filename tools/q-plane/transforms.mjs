// Exact rational progression and restricted rigid-frame bridges, E02.
function createTransforms(){
 const R=(status,body={})=>freeze({status,...body}),bad=(code,status="invalid")=>R(status,{code});
 function freeze(x){if(x&&typeof x==="object"){Object.values(x).forEach(freeze);Object.freeze(x)}return x}
 const plain=x=>x!==null&&typeof x==="object"&&(Object.getPrototypeOf(x)===Object.prototype||Object.getPrototypeOf(x)===null),fields=(x,k)=>plain(x)&&Object.keys(x).length===k.length&&k.every(s=>Object.prototype.hasOwnProperty.call(x,s)),arr=x=>Array.isArray(x)&&Object.keys(x).length===x.length&&Array.from({length:x.length},(_,i)=>Object.prototype.hasOwnProperty.call(x,i)).every(Boolean),label=x=>typeof x==="string"&&x.length>0&&x.length<=256&&x.trim()===x,labels=x=>arr(x)&&x.length>0&&x.every(label)&&new Set(x).size===x.length;
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),abs=n=>n<0n?-n:n;
 function gcd(a,b){a=abs(a);b=abs(b);while(b){[a,b]=[b,a%b]}return a}
 function make(n,d=1n){if(d===0n)throw Error("zero denominator");if(d<0n){n=-n;d=-d}const g=gcd(n,d);return [n/g,d/g]}
 function parse(s){if(typeof s!=="string"||! /^-?\d+(?:\/-?\d+)?$/.test(s))return null;const [a,b="1"]=s.split("/");if(BigInt(b)===0n)return null;return make(BigInt(a),BigInt(b))}
 const fmt=([n,d])=>d===1n?String(n):`${n}/${d}`,add=(a,b)=>make(a[0]*b[1]+b[0]*a[1],a[1]*b[1]),neg=a=>[-a[0],a[1]],sub=(a,b)=>add(a,neg(b)),mul=(a,b)=>make(a[0]*b[0],a[1]*b[1]),div=(a,b)=>make(a[0]*b[1],a[1]*b[0]),cmp=(a,b)=>{const z=a[0]*b[1]-b[0]*a[1];return z<0n?-1:z>0n?1:0};
 function rational(s){const a=parse(s);return a?R("ok",{value:fmt(a)}):bad("rational")}
 function arithmetic(op,x,y){const a=parse(x),b=parse(y);if(!a||!b)return bad("rational");if(op==="div"&&b[0]===0n)return bad("zero-divisor","undefined");const f={add,sub,mul,div};if(!Object.prototype.hasOwnProperty.call(f,op))return bad("operator","unsupported");return R("ok",{value:fmt(f[op](a,b))})}
 const modes=["prime-radius","cumulative","power","reciprocal","declared"];
 function progression(p){
  if(!fields(p,["id","mode","coordinate","unit","frame","epoch","branch","nodes"])||!["id","coordinate","unit","frame"].every(k=>label(p[k]))||!modes.includes(p.mode)||!["VT+","VT-","VR+","VR-"].includes(p.branch)||!Number.isSafeInteger(p.epoch)||!arr(p.nodes)||p.nodes.length<2)return bad("progression");
  const a=p.nodes.map(parse);if(a.some(x=>!x)||a.some((x,i)=>i>0&&cmp(a[i-1],x)>=0))return bad("ordered-nodes");
  return R("ok",{value:{id:p.id,mode:p.mode,coordinate:p.coordinate,unit:p.unit,frame:p.frame,epoch:p.epoch,branch:p.branch,nodes:a.map(fmt)}})
 }
 function locate(p,x){
  const a=progression(p),v=parse(x);if(a.status!=="ok")return a;if(!v)return bad("rational");const n=a.value.nodes.map(parse);
  if(cmp(v,n[0])<0||cmp(v,n[n.length-1])>0)return bad("outside-domain","undefined");
  let i=0;while(i<n.length-2&&cmp(v,n[i+1])>0)i++;
  return R("ok",{value:fmt(add(make(BigInt(i+1)),div(sub(v,n[i]),sub(n[i+1],n[i]))))})
 }
 function evaluate(p,x){
  const a=progression(p),v=parse(x);if(a.status!=="ok")return a;if(!v)return bad("rational");const n=a.value.nodes.map(parse);
  if(cmp(v,make(1n))<0||cmp(v,make(BigInt(n.length)))>0)return bad("outside-domain","undefined");
  const i=Math.min(n.length-2,Number(v[0]/v[1])-1),f=sub(v,make(BigInt(i+1)));
  return R("ok",{value:fmt(add(n[i],mul(f,sub(n[i+1],n[i]))))})
 }
 function convert(from,to,index){
  const a=progression(from),b=progression(to);if(a.status!=="ok")return a;if(b.status!=="ok")return b;
  if(["coordinate","unit","frame","epoch","branch"].some(k=>a.value[k]!==b.value[k]))return bad("bridge-required","undefined");
  if(a.value.id===b.value.id&&!eq(a.value,b.value))return bad("progression-id-conflict");
  const x=evaluate(a.value,index);if(x.status!=="ok")return x;const y=locate(b.value,x.value);if(y.status!=="ok")return y;
  return R("ok",{value:{source:a.value,sourceIndex:fmt(parse(index)),coordinate:x.value,target:b.value,targetIndex:y.value}})
 }
 const frameKeys=["id","epoch","unit","context"];
 function frame(f){return fields(f,frameKeys)&&label(f.id)&&label(f.unit)&&label(f.context)&&Number.isSafeInteger(f.epoch)?{id:f.id,epoch:f.epoch,unit:f.unit,context:f.context}:null}
 function vec(v){if(!arr(v)||v.length!==3)return null;const x=v.map(parse);return x.some(a=>!a)?null:x.map(fmt)}
 const dot=(a,b)=>a.map((x,i)=>mul(parse(x),parse(b[i]))).reduce(add,make(0n)),vadd=(a,b)=>a.map((x,i)=>fmt(add(parse(x),parse(b[i])))),vsub=(a,b)=>a.map((x,i)=>fmt(sub(parse(x),parse(b[i]))));
 function rot(p){if(!arr(p)||p.length!==3||!p.every(x=>Number.isInteger(x)&&Math.abs(x)>=1&&Math.abs(x)<=3)||new Set(p.map(Math.abs)).size!==3)return false;let inv=0;for(let i=0;i<3;i++)for(let j=i+1;j<3;j++)inv+=+(Math.abs(p[i])>Math.abs(p[j]));return (inv%2?-1:1)*p.reduce((s,x)=>s*Math.sign(x),1)===1}
 const rotate=(p,v)=>p.map(k=>k>0?v[k-1]:fmt(neg(parse(v[-k-1])))),transform=(m,v)=>vadd(rotate(m.rotation,v),m.translation);
 function bridge(b){
  if(!fields(b,["id","from","to","contexts","maps"])||!label(b.id)||!labels(b.contexts)||!arr(b.maps)||b.maps.length!==b.contexts.length)return bad("bridge-fields");
  const a=frame(b.from),z=frame(b.to);if(!a||!z)return bad("frame");
  if(a.epoch!==z.epoch||a.unit!==z.unit||a.context!==z.context)return bad("frame-bridge-scope","undefined");
  const maps=[];for(const m of b.maps){if(!fields(m,["rotation","translation"])||!rot(m.rotation))return bad("proper-signed-permutation");const t=vec(m.translation);if(!t)return bad("translation");maps.push({rotation:m.rotation.slice(),translation:t})}
  if(a.id===z.id&&maps.some(m=>!eq(m.rotation,[1,2,3])||!eq(m.translation,["0","0","0"])))return bad("same-frame-nonidentity");
  return R("ok",{value:{id:b.id,from:a,to:z,contexts:b.contexts.slice(),maps}})
 }
 function inverse(b,id){const q=bridge(b);if(q.status!=="ok")return q;const B=q.value;
  const maps=B.maps.map(m=>{const p=[0,0,0];m.rotation.forEach((x,i)=>p[Math.abs(x)-1]=Math.sign(x)*(i+1));return {rotation:p,translation:rotate(p,m.translation).map(x=>fmt(neg(parse(x))))}});
  return bridge({id,from:B.to,to:B.from,contexts:B.contexts,maps})
 }
 function source(s){
  if(!fields(s,["id","frame","contexts","point","planeOrigin","normal"])||!label(s.id)||!labels(s.contexts))return bad("source");
  const f=frame(s.frame),p=vec(s.point),o=vec(s.planeOrigin),n=vec(s.normal);if(!f||!p||!o||!n)return bad("source-geometry");
  if(cmp(dot(n,n),make(1n))!==0)return bad("unit-normal");
  return R("ok",{value:{id:s.id,frame:f,contexts:s.contexts.slice(),point:p,planeOrigin:o,normal:n}})
 }
 function view(s,bridges){
  const a=source(s);if(a.status!=="ok")return a;if(!arr(bridges))return bad("lineage");
  const A=a.value,bs=[];let f=A.frame;
  for(const b of bridges){const x=bridge(b);if(x.status!=="ok")return x;const B=x.value;if(!eq(B.from,f)||!eq(B.contexts,A.contexts))return bad("bridge-chain","undefined");bs.push(B);f=B.to}
  const states=A.contexts.map((h,i)=>{let p=A.point,o=A.planeOrigin,n=A.normal;for(const B of bs){const m=B.maps[i];p=transform(m,p);o=transform(m,o);n=rotate(m.rotation,n)}return {context:h,point:p,planeOrigin:o,normal:n,delta:fmt(dot(vsub(p,o),n))}});
  return R("ok",{value:{source:A,bridges:bs,frame:f,states}})
 }
 function append(v,b){if(!fields(v,["source","bridges","frame","states"]))return bad("view");const a=view(v.source,v.bridges);if(a.status!=="ok")return a;if(!eq(a.value,v))return bad("view-integrity");return view(a.value.source,[...a.value.bridges,b])}
 return Object.freeze({rational,arithmetic,progression,locate,evaluate,convert,bridge,inverse,source,view,append});
}
export const {rational,arithmetic,progression,locate,evaluate,convert,bridge,inverse,source,view,append}=createTransforms();
