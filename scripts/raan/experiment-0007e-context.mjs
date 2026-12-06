// RAAN-0007E-1: learned context recognition, hidden gain and rare retention.
// node scripts/raan/experiment-0007e-context.mjs > raan-0007e-context-rerun.json
function campaign(){
 const seeds=[7,19,41,83,131],I=5,H=8,C=3,epochs=500,gainSteps=160,routerSteps=250;
 const assert=(ok,m)=>{if(!ok)throw Error(m)};
 const rng=seed=>{let s=seed>>>0;return()=>{s=(Math.imul(s,1664525)+1013904223)>>>0;return s/4294967296;};};
 const mean=a=>a.reduce((s,x)=>s+x,0)/a.length;
 const stats=a=>({mean:mean(a),sd:Math.sqrt(mean(a.map(x=>(x-mean(a))**2))),min:Math.min(...a),max:Math.max(...a)});
 const clip=(v,a,b)=>Math.max(a,Math.min(b,v));
 const argmax=a=>a.reduce((best,x,i)=>x>a[best]?i:best,0);
 const shift=[[1.5,.7],[.65,1.65],[1.15,.55]];
 function fixture(seed){
  const r=rng(seed+79001),uniform=()=>2*r()-1;
  function row(c,rareRate){
   const rare=r()<rareRate,x=[uniform(),uniform(),uniform(),0,uniform()];
   x[3]=rare?.08*(r()<.5?-1:1):0;
   const marker=Array.from({length:C},(_,i)=>(i===c?1:0)+1.35*uniform());
   const common=.7*Math.tanh(1.3*x[0]-.8*x[1])+.45*Math.tanh(x[2]+.4*x[4]);
   const rareContribution=10*x[3]*(.8+.2*Math.tanh(x[0]));
   return {c,x,marker,rare,y:common+rareContribution,shift:shift[c][0]*common+shift[c][1]*rareContribution};
  }
  const balanced=n=>Array.from({length:C*n},(_,i)=>row(i%C,.125));
  const stream=(n,length)=>Array.from({length:n},(_,i)=>row(Math.floor(i/length)%C,.125));
  const f={train:balanced(160),cal:balanced(96),test:balanced(256),stable:stream(768,32),rapid:stream(768,3)};
  assert(Object.values(f).every(a=>a.some(q=>q.rare)&&a.some(q=>!q.rare)),"rare split");
  return f;
 }
 function trainModel(data,seed,h){
  const stride=I+2,P=h*stride+1,p=new Float64Array(P),m=new Float64Array(P),v=new Float64Array(P),g=new Float64Array(P),a=new Float64Array(h);
  const r=rng(seed+91003);
  for(let j=0;j<h;j++){for(let i=0;i<I;i++)p[j*stride+i]=(2*r()-1)*Math.sqrt(6/(I+H));p[j*stride+I+1]=(2*r()-1)*Math.sqrt(6/(H+1));}
  function features(x){let y=p[P-1];for(let j=0;j<h;j++){let z=p[j*stride+I];for(let i=0;i<I;i++)z+=p[j*stride+i]*x[i];a[j]=Math.tanh(z);y+=p[j*stride+I+1]*a[j];}return y;}
  function gradient(rows){g.fill(0);for(const q of rows){const d=2*(features(q.x)-q.y)/rows.length;g[P-1]+=d;for(let j=0;j<h;j++){const b=j*stride;g[b+I+1]+=d*a[j];const e=d*p[b+I+1]*(1-a[j]*a[j]);g[b+I]+=e;for(let i=0;i<I;i++)g[b+i]+=e*q.x[i];}}}
  const loss=rows=>mean(rows.map(q=>(features(q.x)-q.y)**2));
  const small=data.slice(0,4);gradient(small);const gg=Array.from(g);let max=0;for(let i=0;i<P;i++){const z=p[i],e=1e-5;p[i]=z+e;const u=loss(small);p[i]=z-e;const l=loss(small);p[i]=z;max=Math.max(max,Math.abs((u-l)/(2*e)-gg[i]));}assert(max<1e-7,"gradient check");
  for(let t=1;t<=epochs;t++){gradient(data);const c1=1-Math.pow(.9,t),c2=1-Math.pow(.999,t);for(let i=0;i<P;i++){m[i]=.9*m[i]+.1*g[i];v[i]=.999*v[i]+.001*g[i]*g[i];p[i]-=.012*(m[i]/c1)/(Math.sqrt(v[i]/c2)+1e-8);}}
  assert(Array.from(p).every(Number.isFinite),"finite model");
  return {h,P,bias:p[P-1],weights:Array.from(p),gradient_error:max,feature:x=>{features(x);return {activation:Array.from(a),contribution:Array.from(a,(z,j)=>z*p[j*stride+I+1])};}};
 }
 function router(train){
  const p=new Float64Array(C*(C+1));function pred(x){const z=Array.from({length:C},(_,c)=>x.reduce((s,v,j)=>s+v*p[c*(C+1)+j],p[c*(C+1)+C]));const max=Math.max(...z),e=z.map(v=>Math.exp(v-max)),den=e.reduce((s,v)=>s+v,0);return e.map(v=>v/den);}
  for(let t=0;t<routerSteps;t++){const g=new Float64Array(p.length);for(const q of train){const y=pred(q.marker);for(let c=0;c<C;c++){const d=(y[c]-Number(q.c===c))/train.length;for(let i=0;i<C;i++)g[c*(C+1)+i]+=d*q.marker[i];g[c*(C+1)+C]+=d;}}for(let i=0;i<p.length;i++)p[i]-=.45*g[i];}
  return {predict:pred,weights:Array.from(p)};
 }
 function trial(seed){
  const f=fixture(seed),base=trainModel(f.train,seed,H),narrow=trainModel(f.train,seed,6),recognizer=router(f.train);
  const cache=(rows,net)=>rows.map(q=>({...q,...net.feature(q.x),probs:recognizer.predict(q.marker)}));
  const cal=cache(f.cal,base),test=cache(f.test,base),stable=cache(f.stable,base),rapid=cache(f.rapid,base),narrowTest=cache(f.test,narrow);
  const ids=Array.from({length:H},(_,i)=>i);
  function predict(q,gains,mask=ids,bias=base.bias){return bias+mask.reduce((s,j)=>s+gains[j]*q.contribution[j],0);}
  const ones=ids.map(()=>1);
  function metrics(rows,pred,target="shift"){
   const e=rows.map(q=>(pred(q)-q[target])**2),rare=e.filter((_,i)=>rows[i].rare),common=e.filter((_,i)=>!rows[i].rare);
   return{mse:mean(e),rare_mse:mean(rare),common_mse:mean(common),rare_n:rare.length,n:rows.length};
  }
  function fitGain(rows){
   const g=ones.slice(),energy=ids.map(j=>mean(rows.map(q=>q.contribution[j]**2)));
   for(let t=0;t<gainSteps;t++){const err=rows.map(q=>predict(q,g)-q.shift),grad=ids.map(j=>mean(rows.map((q,i)=>err[i]*q.contribution[j])));for(let j=0;j<H;j++){const target=clip(g[j]-.12*grad[j]/(energy[j]+.01),.5,2);g[j]=.8*g[j]+.2*target;}}
   assert(g.every(v=>v>=.5-1e-12&&v<=2+1e-12),"gain bound");return g;
  }
  const global=fitGain(cal),context=Array.from({length:C},(_,c)=>fitGain(cal.filter(q=>q.c===c)));
  const gainMethods=[{name:"fixed",pred:q=>predict(q,ones)},{name:"global",pred:q=>predict(q,global)},{name:"oracle_context",pred:q=>predict(q,context[q.c])},{name:"learned_context",pred:q=>predict(q,context[argmax(q.probs)])}].map(m=>({mode:m.name,...metrics(test,m.pred)}));
  function routeSequence(rows,mode){
   let current=argmax(rows[0].probs),pending=-1,streak=0,switches=0,correct=0,trueSwitches=0;const picks=[];
   for(let i=0;i<rows.length;i++){const q=rows[i],candidate=argmax(q.probs);if(i>0){if(rows[i-1].c!==q.c)trueSwitches++;const prev=current;
     if(mode==="immediate")current=candidate;
     else if(candidate===current){pending=-1;streak=0;}
     else if(q.probs[candidate]-q.probs[current]>=.18){if(pending===candidate)streak++;else{pending=candidate;streak=1;}if(streak>=2){current=candidate;pending=-1;streak=0;}}
     else{pending=-1;streak=0;}
     switches+=Number(prev!==current);
    }picks.push(current);correct+=Number(current===q.c);
   }
   let cursor=0;return{mode,recognition_accuracy:correct/rows.length,route_switches:switches,true_switches:trueSwitches,...metrics(rows,q=>predict(q,context[picks[cursor++]]))};
  }
  const hysteresis={stable:["immediate","hysteresis"].map(m=>routeSequence(stable,m)),rapid:["immediate","hysteresis"].map(m=>routeSequence(rapid,m))};
  function cull(mode){
   let mask=ids.slice();const events=[];
   for(let t=0;t<2;t++){
    const scores=mask.map(j=>{
     if(mode==="amplitude")return {j,score:mean(cal.map(q=>q.activation[j]**2))};
     const differences=cal.map(q=>{const e=predict(q,ones,mask)-q.y;return(e-q.contribution[j])**2-e*e;});
     const score=mode==="global_utility"?mean(differences):.5*mean(differences.filter((_,i)=>cal[i].rare))+.5*mean(differences.filter((_,i)=>!cal[i].rare));
     return{j,score};
    }).sort((a,b)=>a.score-b.score||a.j-b.j);
    events.push(scores[0]);mask=mask.filter(j=>j!==scores[0].j);
   }
   assert(mask.length===6&&new Set(mask).size===6,"cull budget");
   return{mode,active:mask,removed:events,...metrics(test,q=>predict(q,ones,mask),"y")};
  }
  const pruning=[{mode:"dense8",active:ids,...metrics(test,q=>predict(q,ones),"y")},{mode:"trained6",active:[0,1,2,3,4,5],...metrics(narrowTest,q=>narrow.bias+q.contribution.reduce((s,v)=>s+v,0),"y")},...["amplitude","global_utility","rare_balanced_utility"].map(cull)];
  return{seed,base:{parameters:base.P,weights:base.weights,gradient_error:base.gradient_error},narrow:{parameters:narrow.P,weights:narrow.weights,gradient_error:narrow.gradient_error},router_weights:recognizer.weights,context_accuracy:mean(test.map(q=>Number(argmax(q.probs)===q.c))),gain_methods:gainMethods,gains:{global,context},hysteresis,pruning,rare_counts:Object.fromEntries(Object.entries(f).map(([k,a])=>[k,a.filter(q=>q.rare).length]))};
 }
 const runs=seeds.map(trial);
 const aggregate=(a,fields)=>Object.fromEntries(fields.map(k=>[k,stats(a.map(x=>x[k]))]));
 const gainSummary=runs[0].gain_methods.map(q=>({mode:q.mode,...aggregate(runs.map(r=>r.gain_methods.find(x=>x.mode===q.mode)),["mse","rare_mse","common_mse"])}));
 const pruningSummary=runs[0].pruning.map(q=>({mode:q.mode,...aggregate(runs.map(r=>r.pruning.find(x=>x.mode===q.mode)),["mse","rare_mse","common_mse"])}));
 const hystSummary=Object.fromEntries(["stable","rapid"].map(k=>[k,["immediate","hysteresis"].map(mode=>({mode,...aggregate(runs.map(r=>r.hysteresis[k].find(x=>x.mode===mode)),["recognition_accuracy","route_switches","true_switches","mse","rare_mse"])}))]));
 assert(runs.length===5&&runs.every(r=>r.gain_methods.every(q=>Number.isFinite(q.mse))&&r.pruning.every(q=>Number.isFinite(q.mse))),"finite complete");
 return {experiment:"RAAN-0007E-1",date:"2026-12-06",fixture:{seeds,inputs:I,contexts:C,hidden:H,training_per_seed:480,calibration_per_seed:288,iid_test_per_seed:768,stream_examples_per_schedule:768,rare_probability:.125,rare_input_amplitude:.08,teacher_shift:shift,epochs,gainSteps,routerSteps,hysteresis_margin:.18,hysteresis_confirmations:2,context_cues:"one-hot plus independent uniform noise [-1.35,1.35]"},context_recognition:stats(runs.map(r=>r.context_accuracy)),gain_summary:gainSummary,pruning_summary:pruningSummary,hysteresis_summary:hystSummary,runs,checks:["independent seeded train/cal/test generation","rare and common strata present","finite differences on all predictor weights","finite trained weights","bounded calibrated gains","fixed six-node pruning budget","finite complete five-seed results"],limits:["New deliberately constructed synthetic scalar regression fixture; not the torus and not natural language. Context labels and rare event labels supplied during training/calibration; context inferred from noisy observable cue at test. No unsupervised context discovery.","Base hidden weights are fully trained; gain adaptation fits only hidden-output multipliers on labeled shifted calibration data. Oracle uses true context at test only as diagnostic. Global gains store 8; contextual 24; learned context additionally stores 12 router weights. No equal-total-parameter comparison.","Hysteresis is a fixed test policy, not a learned controller. Stable and rapid streams have deterministic context segment lengths, noisy cues; context switches and errors measured on test without tuning. Gain tables identical for immediate and hysteretic routes.","Rare culling removes two hidden contributions without further training; compare dense and independently trained six-node controls. Selection uses calibration RMS or ablation utility; balanced utility weights rare/common equally. All base weights are still in harness; no actual deletion, memory or speed claim.","Five seeds, no statistical significance. Actual runtime memory, target hardware and standalone Node not verified. No cross-family combined experiment."]};
}
console.log(JSON.stringify(campaign(),null,2));
