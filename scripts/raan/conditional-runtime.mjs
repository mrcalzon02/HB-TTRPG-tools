// RAAN-0009D portable typed runtime, research-only
export function runtime(bundle){
 const abc="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/",ids81=Array.from({length:81},(_,i)=>i),ids64=Array.from({length:64},(_,i)=>i),book=ids81.map(i=>[Math.cos(2*Math.PI*(i%9)/9),Math.sin(2*Math.PI*(i%9)/9),Math.cos(2*Math.PI*Math.floor(i/9)/9),Math.sin(2*Math.PI*Math.floor(i/9)/9)]),attrs=ids64.map(i=>[Math.floor(i/16),Math.floor(i/4)%4,i%4]);
 const check=(v,m)=>{if(!v)throw Error(m)},dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),dist=(a,b)=>a.reduce((s,x,i)=>s+(x-b[i])**2,0),sig=z=>z>=0?1/(1+Math.exp(-z)):Math.exp(z)/(1+Math.exp(z)),lse=a=>{const m=Math.max(...a);return m+Math.log(a.reduce((s,x)=>s+Math.exp(x-m),0))};
 function unpack(t){if(Array.isArray(t))return Float64Array.from(t);const bytes=[];let bits=0,v=0;for(const c of t.q){if(c==="=")break;const k=abc.indexOf(c);check(k>=0,"bad base64");v=(v<<6)|k;bits+=6;if(bits>=8){bits-=8;bytes.push((v>>>bits)&255)}}check(bytes.length===t.n*2,"bad tensor length");const a=new Float64Array(t.n);for(let i=0;i<a.length;i++){let z=bytes[2*i]+256*bytes[2*i+1];if(z>=32768)z-=65536;a[i]=z*t.s}return a}
 const geo={},cat={};
 for(const [key,g] of Object.entries(bundle.geo||{})){geo[key]={route:g.route,models:Object.fromEntries(Object.entries(g.models).map(([m,h])=>[m,h.map(unpack)]))}}
 for(const [key,g] of Object.entries(bundle.cat||{})){cat[key]={route:g.route,models:Object.fromEntries(Object.entries(g.models).map(([m,h])=>[m,{p:unpack(h.p),threshold:h.threshold}]))}}
 const ctx=bundle.ctx?{base:unpack(bundle.ctx.base),gains:bundle.ctx.gains.map(unpack),means:bundle.ctx.means.map(unpack),vs:bundle.ctx.vs,ws:bundle.ctx.ws}:null;
 function geoPredict(p,m,x,r){if(m==="affine"||m==="bilinear"){const f=m==="affine"?[...x,1]:[...x,x[0]*x[2],x[0]*x[3],x[1]*x[2],x[1]*x[3],1],s=r*f.length*4;return [0,1,2,3].map(k=>f.reduce((z,v,i)=>z+v*p[s+i*4+k],0))}const H=(p.length-4)/13,y=Array.from(p.slice(H*13));for(let j=0;j<H;j++){const b=j*13;let xx=0;for(let i=0;i<4;i++)xx+=p[b+i]*x[i];const rr=p[b+4+r],a=Math.tanh((m==="product11"?xx*rr:xx+rr)+p[b+8]);for(let k=0;k<4;k++)y[k]+=p[b+9+k]*a}return y}
 function ranked(x){return ids81.map(j=>({j,d:dist(x,book[j])})).sort((a,b)=>a.d-b.d||a.j-b.j)}
 function decode(x){let j=0,d=Infinity;for(let i=0;i<81;i++){const z=dist(x,book[i]);if(z<d){j=i;d=z}}return j}
 function geometry(key,n,seq,dir=0,policy="selected"){
  check(geo[key]&&Number.isInteger(n)&&n>=0&&n<81&&Array.isArray(seq)&&seq.length>0&&seq.every(r=>Number.isInteger(r)&&r>=0&&r<4)&&(dir===0||dir===1),"invalid geometry request");
  const g=geo[key],m=policy==="selected"?g.route:policy==="dense24"||policy==="cross4"||policy==="snap"?"add24":policy;
  if(m==="abstain")return{status:"unknown",reason:"insufficient validation evidence"};
  check(g.models[m],"unsupported geometry policy");let x=book[n],current=n;
  for(const r of seq){const p=geoPredict(g.models[m][dir],m,x,r);if(policy==="cross4"){const near=ranked(p).slice(0,4);let best=-1,score=Infinity;for(const a of near){const s=.5*a.d+.5*dist(geoPredict(g.models[m][1-dir],m,book[a.j],r),book[current]);if(s<score||(s===score&&a.j<best)){best=a.j;score=s}}current=best;x=book[current]}else if(policy==="snap"){current=decode(p);x=book[current]}else{x=p;current=decode(x)}}
  return{status:"prediction",id:current,vector:x,model:m}
 }
 function catScore(model,m,n,y,r){const s=attrs[n],t=attrs[y],p=model.p;if(m==="dense56"){let z=p[p.length-1];for(let j=0;j<56;j++){const b=30*j;let h=p[b+28];for(let i=0;i<3;i++){h+=p[b+4*i+s[i]];h+=p[b+12+4*i+t[i]]}h+=p[b+24+r];z+=p[b+29]*Math.tanh(h)}return sig(z)}const L=m==="pair"?73:457,b=r*L;let z=p[b+24];for(let i=0;i<3;i++){z+=p[b+4*i+s[i]];z+=p[b+12+4*i+t[i]];z+=p[b+25+16*i+4*s[i]+t[i]]}if(m==="conditional"){let k=0;for(let i=0;i<3;i++)for(let j=0;j<3;j++)if(i!==j){z+=p[b+73+64*k+16*s[i]+4*s[j]+t[j]];k++}}return sig(z)}
 function categorical(key,n,seq,dir=0,policy="selected",pool=ids64){
  check(cat[key]&&Number.isInteger(n)&&n>=0&&n<64&&Array.isArray(seq)&&seq.length>0&&seq.every(r=>Number.isInteger(r)&&r>=0&&r<4)&&(dir===0||dir===1),"invalid categorical request");const g=cat[key],m=policy==="selected"?g.route:policy;if(m==="abstain")return{status:"unknown",reason:"insufficient validation evidence"};check(g.models[m],"unsupported categorical policy");const model=g.models[m],th=model.threshold[dir];let nodes=[n];for(const r of seq){const next=new Set();for(const x of nodes)for(const y of pool){if(catScore(model,m,dir?y:x,dir?x:y,r)>=th)next.add(y)}nodes=Array.from(next).sort((a,b)=>a-b);if(!nodes.length)break}return{status:nodes.length?"prediction":"unknown",reason:nodes.length?undefined:"no candidate exceeds threshold",ids:nodes,model:m}
 }
 function contextState(policy="adaptive"){
  check(ctx&&["adaptive","immediate"].includes(policy),"invalid context policy");const hs=policy==="adaptive"?[.015,.12,.4,2/3]:[2/3],J=hs.length;let prev=Array.from({length:J},()=>[1/(3*J),1/(3*J),1/(3*J)]);
  return (x,cues)=>{check(Array.isArray(x)&&x.length===5&&x.every(Number.isFinite)&&Array.isArray(cues)&&cues.length===2&&cues.every(a=>Array.isArray(a)&&a.length===3&&a.every(Number.isFinite)),"invalid context observation");const sq=ctx.means.map(m=>cues.reduce((s,a)=>s+dist(a,m),0)),logs=sq.map(s=>lse(ctx.vs.map((v,k)=>Math.log(ctx.ws[k])-3*Math.log(2*Math.PI*v)-s/(2*v)))),mx=Math.max(...logs),post=[0,0,0],next=Array.from({length:J},()=>[0,0,0]);let den=0;
   for(let j=0;j<J;j++){const prior=[0,0,0];for(let a=0;a<J;a++){const w=J===1?1:.98*Number(a===j)+.02/J;for(let c=0;c<3;c++)prior[c]+=w*prev[a][c]}const sum=prior.reduce((s,v)=>s+v,0);for(let c=0;c<3;c++){const v=((1-hs[j])*prior[c]+hs[j]*(sum-prior[c])/2)*Math.exp(logs[c]-mx);next[j][c]=v;den+=v}}
   check(den>0&&Number.isFinite(den),"context normalization");for(let j=0;j<J;j++)for(let c=0;c<3;c++){next[j][c]/=den;post[c]+=next[j][c]}prev=next;const p=ctx.base,con=Array.from({length:8},(_,j)=>Math.tanh(x.reduce((s,v,i)=>s+p[j*7+i]*v,p[j*7+5]))*p[j*7+6]),outputs=ctx.gains.map(g=>p[56]+dot(g,con));return{status:"prediction",posterior:post,value:dot(post,outputs),model:policy}
  }
 }
 function dispatch(q){check(q&&typeof q==="object","invalid request");if(q.kind==="geometric")return geometry(q.key,q.n,q.seq,q.dir,q.policy);if(q.kind==="categorical")return categorical(q.key,q.n,q.seq,q.dir,q.policy);throw Error("unsupported request kind; context requires explicit session")}
 return{geometry,categorical,contextState,dispatch,geoPredict,catScore,book,attrs,geo,cat,ctx};
}
