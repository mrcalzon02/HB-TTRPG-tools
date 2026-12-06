// RAAN-0001: dependency-free deterministic CPU experiment. Node.js 18+.
// Run: node scripts/raan/experiment-0001.mjs
function runRaan(){
  "use strict";
  const assert=(ok,msg)=>{if(!ok)throw Error(msg)};
  const sum=a=>a.reduce((s,x)=>s+x,0);
  const dot=(a,b)=>sum(a.map((x,i)=>x*b[i]));
  const norm=a=>Math.sqrt(dot(a,a));
  const cos=(a,b)=>{let z=norm(a)*norm(b);if(!z)throw Error("undefined zero-vector cosine");return Math.max(-1,Math.min(1,dot(a,b)/z));};
  const near=(a,b,e=1e-9)=>Math.abs(a-b)<e;
  function rng(seed){let s=seed>>>0;return ()=>{s=(Math.imul(1664525,s)+1013904223)>>>0;return s/4294967296;};}
  const profiles={cat:[.92,.78,.95,.91,.79],dog:[.94,.62,.96,.88,.48],tiger:[.93,.97,.08,.92,.95]};
  const nested={cat_dog:cos(profiles.cat,profiles.dog),cat_tiger:cos(profiles.cat,profiles.tiger),dog_tiger:cos(profiles.dog,profiles.tiger)};
  const a=[1,0,0],b=[.6,.8,0],c=[.6,-.8,0],d=[.6,0,.8];
  const residual=(x,y)=>y.map((v,i)=>v-dot(x,y)*x[i]);
  const tangent={reference_b:cos(a,b),reference_c:cos(a,c),reference_d:cos(a,d),b_c:cos(b,c),b_d:cos(b,d),orthogonality:dot(a,residual(a,b)),residual_norm:norm(residual(a,b))};
  assert(near(tangent.b_c,-.28)&&near(tangent.b_d,.36)&&near(tangent.orthogonality,0)&&near(tangent.residual_norm,.8),"tangent");
  assert(near(cos([3,0],[2,0]),1)&&near(cos([1,0],[0,1]),0),"cosine");
  let zeroRejected=false;try{cos([0,0],[1,0]);}catch{zeroRejected=true;}assert(zeroRejected,"zero policy");
  const graph={iron:["metal","nutrient","appliance"],metal:["electrical conductivity"],nutrient:["oxygen transport"],appliance:["wrinkle removal"]};
  function paths(start,h){let p=[[start]];for(let i=0;i<h;i++)p=p.flatMap(q=>(graph[q[q.length-1]]||[]).filter(x=>!q.includes(x)).map(x=>[...q,x]));return p;}
  const iron=paths("iron",2);assert(iron.length===3&&iron.every(p=>p.length===3),"graph");
  // Eight-dimensional linear rotation: independent train/test vectors; fit by gradient descent.
  const rand=rng(20261206),n=8,trainN=32,testN=64,angle=.37;
  const rotation=x=>{const out=x.slice();for(let i=0;i<n;i+=2){const t=angle*(i/2+1);out[i]=Math.cos(t)*x[i]-Math.sin(t)*x[i+1];out[i+1]=Math.sin(t)*x[i]+Math.cos(t)*x[i+1];}return out;};
  const sample=()=>Array.from({length:n},()=>rand()*2-1);
  const xs=Array.from({length:trainN},sample),ys=xs.map(rotation),test=Array.from({length:testN},sample);
  const w=new Float32Array(n*n);
  function linear(x){return Array.from({length:n},(_,j)=>{let s=0;for(let i=0;i<n;i++)s+=w[j*n+i]*x[i];return s;});}
  for(let ep=0;ep<1000;ep++){const g=new Float64Array(w.length);for(let k=0;k<trainN;k++){const p=linear(xs[k]);for(let j=0;j<n;j++)for(let i=0;i<n;i++)g[j*n+i]+=(p[j]-ys[k][j])*xs[k][i]/trainN;}for(let i=0;i<w.length;i++)w[i]-=.6*g[i];}
  const rotationDepths=[1,2,4,8,16].map(h=>{let error=0,agreement=0;for(const x of test){let p=x.slice(),q=x.slice();for(let t=0;t<h;t++){p=linear(p);q=rotation(q);}error+=norm(p.map((z,i)=>z-q[i]));agreement+=cos(p,q);}return {depth:h,mean_l2_error:error/testN,mean_cosine:agreement/testN};});
  assert(rotationDepths[0].mean_l2_error<.001,"linear fit");
  // Nonlinear network, 5x5 toroidal relation graph. Four-dimensional sinusoidal
  // coordinates, four relation indicators, one tanh hidden layer, linear readout.
  // All one-step edges are observed during training; longer sequences are not.
  const side=5,N=side*side,R=4,D=4,I=D+R,O=D;
  const vectors=Array.from({length:N},(_,i)=>{let x=2*Math.PI*(i%side)/side,y=2*Math.PI*Math.floor(i/side)/side;return [Math.cos(x),Math.sin(x),Math.cos(y),Math.sin(y)];});
  function edge(node,r){let x=node%side,y=Math.floor(node/side);if(r===0)x++;if(r===1)x--;if(r===2)y++;if(r===3)y--;return ((y+side)%side)*side+(x+side)%side;}
  const encode=(v,r)=>[...v,...Array.from({length:R},(_,i)=>Number(i===r))];
  const data=vectors.flatMap((v,i)=>Array.from({length:R},(_,r)=>({x:encode(v,r),y:vectors[edge(i,r)]})));
  const decode=v=>{let best=0,dist=Infinity;for(let i=0;i<N;i++){let z=0;for(let j=0;j<D;j++)z+=(v[j]-vectors[i][j])**2;if(z<dist){dist=z;best=i;}}return best;};
  const depths=[1,2,4,8,16];
  const rr=rng(7654321);
  const probes=Array.from({length:256},()=>({start:Math.floor(rr()*N),rel:Array.from({length:16},()=>Math.floor(rr()*R))}));
  function evaluate(predict,snap=false){return depths.map(h=>{let right=0,l2=0;for(const p of probes){let node=p.start,v=vectors[node].slice();for(let t=0;t<h;t++){node=edge(node,p.rel[t]);v=predict(v,p.rel[t]);if(snap)v=vectors[decode(v)].slice();}right+=Number(decode(v)===node);l2+=norm(v.map((z,i)=>z-vectors[node][i]));}return {depth:h,correct:right,total:probes.length,accuracy:right/probes.length,mean_l2:l2/probes.length};});}
  function train(H,seed){
    const rand=rng(seed),p=new Float32Array(H*I+H+O*H+O),m=new Float64Array(p.length),v=new Float64Array(p.length);
    const B1=H*I,W2=B1+H,B2=W2+O*H;
    for(let j=0;j<H;j++)for(let i=0;i<I;i++)p[j*I+i]=(rand()*2-1)*Math.sqrt(6/(I+H));
    for(let j=0;j<O;j++)for(let i=0;i<H;i++)p[W2+j*H+i]=(rand()*2-1)*Math.sqrt(6/(H+O));
    const h=new Float64Array(H),o=new Float64Array(O),g=new Float64Array(p.length),dh=new Float64Array(H);
    function forward(x){for(let j=0;j<H;j++){let z=p[B1+j];for(let i=0;i<I;i++)z+=p[j*I+i]*x[i];h[j]=Math.tanh(z);}for(let j=0;j<O;j++){let z=p[B2+j];for(let i=0;i<H;i++)z+=p[W2+j*H+i]*h[i];o[j]=z;}}
    function loss(){let s=0;for(const q of data){forward(q.x);for(let j=0;j<O;j++)s+=(o[j]-q.y[j])**2;}return s/(data.length*O);}
    const initial=loss(),before=evaluate((x,r)=>{forward(encode(x,r));return Array.from(o);});
    const epochs=1200,lr=.015;
    for(let ep=1;ep<=epochs;ep++){
      g.fill(0);
      for(const q of data){
        forward(q.x);dh.fill(0);
        for(let j=0;j<O;j++){let delta=2*(o[j]-q.y[j])/(O*data.length);g[B2+j]+=delta;for(let i=0;i<H;i++){g[W2+j*H+i]+=delta*h[i];dh[i]+=delta*p[W2+j*H+i];}}
        for(let j=0;j<H;j++){let delta=dh[j]*(1-h[j]*h[j]);g[B1+j]+=delta;for(let i=0;i<I;i++)g[j*I+i]+=delta*q.x[i];}
      }
      const c1=1-Math.pow(.9,ep),c2=1-Math.pow(.999,ep);
      for(let i=0;i<p.length;i++){m[i]=.9*m[i]+.1*g[i];v[i]=.999*v[i]+.001*g[i]*g[i];p[i]-=lr*(m[i]/c1)/(Math.sqrt(v[i]/c2)+1e-8);}
    }
    const final=loss(),predict=(x,r)=>{forward(encode(x,r));return Array.from(o);};
    assert(Number.isFinite(final)&&final<initial,"finite improved loss "+H);
    const weights=Array.from(p);
    return {hidden_width:H,seed,epochs,parameters:p.length,weight_bytes:p.byteLength,optimizer_and_gradient_bytes:m.byteLength+v.byteLength+g.byteLength,initial_mse:initial,final_mse:final,untrained:before,free_running:evaluate(predict),snapped:evaluate(predict,true),weights};
  }
  const networks=[4,8,16].map(H=>train(H,20261206));
  const exact=evaluate((v,r)=>vectors[edge(decode(v),r)].slice());
  assert(exact.every(x=>x.accuracy===1),"exact graph control");
  assert(networks.every(x=>x.parameters===13*x.hidden_width+4),"parameter formula");
  return {experiment:"RAAN-0001",date:"2026-12-06",seed:20261206,scope:"synthetic mathematics and single-hop-trained nonlinear relation network; no natural-language or held-out edge test",nested:{profiles,cosines:nested},tangent,manual_graph:{paths:iron},linear_rotation:{train_vectors:trainN,test_vectors:testN,dimensions:n,parameters:w.length,weight_bytes:w.byteLength,training_pair_bytes:trainN*n*2*4,depths:rotationDepths,weights:Array.from(w)},nonlinear:{nodes:N,dimensions:D,relations:["east","west","north","south"],training_edges:data.length,training_pair_float32_payload_bytes:data.length*(I+O)*4,test_paths:probes.length,exact_graph:exact,identity:evaluate(v=>v.slice()),networks},checks:["cosine invariance and orthogonality","zero vector rejection","tangential identity","two-hop graph","rotation fit","finite improved neural loss","exact graph control","parameter count"],limits:["One seed per width; all one-hop edges were observed; held-out sequences only.","Snapping uses known concept embeddings as external state; free-running is the neural-only rollout.","No peak RSS, wall-clock hardware benchmark or matched-budget superiority claim.","Results generated by executing the same runRaan function saved in the script."]};
}
console.log(JSON.stringify(runRaan(),null,2));
