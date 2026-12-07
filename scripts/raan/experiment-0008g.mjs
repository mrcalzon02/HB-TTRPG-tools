// RAAN-0008G utility culling x retroactive repopulation
import {readFileSync} from 'node:fs';
const prior=JSON.parse(readFileSync(new URL('../../docs/raan/experiment-0008f-results.json',import.meta.url),'utf8'));
function campaign(prior){
 const N=49,D=4,R=4,I=8,O=4,S=13,H=15,B=11,epochs=300,seeds=[103,211,307,419,523],phases=["A","B","A"],fixtures=["local","coupled"],editEpochs=[60,120,180,240],tol=1e-12;
 const assert=(v,m)=>{if(!v)throw Error(m)},rng=seed=>{let s=seed>>>0;return()=>{s=(Math.imul(1664525,s)+1013904223)>>>0;return s/4294967296}},mean=a=>a.reduce((s,x)=>s+x,0)/a.length,stats=a=>({mean:mean(a),sd:Math.sqrt(mean(a.map(x=>(x-mean(a))**2))),min:Math.min(...a),max:Math.max(...a)}),mod=x=>((x%7)+7)%7;
 const V=Array.from({length:N},(_,i)=>{const x=2*Math.PI*(i%7)/7,y=2*Math.PI*Math.floor(i/7)/7;return[Math.cos(x),Math.sin(x),Math.cos(y),Math.sin(y)]});
 const edge=(n,r,t,f)=>{const rel=t==="A"?r:[2,3,0,1][r];let x=n%7,y=Math.floor(n/7);const u=f==="local"?1:y+1,v=f==="local"?1:x+1;if(rel===0)x+=u;else if(rel===1)x-=u;else if(rel===2)y+=v;else y-=v;return mod(y)*7+mod(x)};
 const dist=(a,b)=>{let s=0;for(let i=0;i<D;i++)s+=(a[i]-b[i])**2;return s};
 const decode=x=>{let best=0,d=Infinity;for(let i=0;i<N;i++){const z=dist(x,V[i]);if(z<d){d=z;best=i}}return best};
 const oneHot=Array.from({length:R},(_,r)=>Array.from({length:R},(_,i)=>Number(i===r)));
 const modes=[{name:"dense11",width:11},{name:"dense15",width:15},...["random","amplitude","utility"].flatMap(c=>[false,true].map(w=>({name:c+(w?"_warm":"_cold"),width:B,cull:c,warm:w,gate:false}))),...([false,true].map(w=>({name:"utility_gated"+(w?"_warm":"_cold"),width:B,cull:"utility",warm:w,gate:true})))];
 for(const f of fixtures)for(const t of ["A","B"])for(let r=0;r<R;r++)assert(new Set(V.map((_,n)=>edge(n,r,t,f))).size===N,"bijective teachers");
 function dataFor(seed){
  const rnd=rng(seed+48001),train=[],val=[],test=[];
  for(let r=0;r<R;r++){const ids=Array.from({length:N},(_,i)=>i);for(let j=N-1;j>0;j--){const k=Math.floor(rnd()*(j+1));[ids[j],ids[k]]=[ids[k],ids[j]]}for(let j=0;j<N;j++)(j<7?test:j<14?val:train).push([ids[j],r])}
  assert(train.length===140&&val.length===28&&test.length===28&&new Set([...train,...val,...test].map(x=>x.join(":"))).size===N*R,"split");
  const paths=Array.from({length:112},(_,i)=>{const [n,r]=test[i%test.length];return{n,rels:[r,...Array.from({length:15},()=>Math.floor(rnd()*R))]}});
  return{train,val,test,paths};
 }
 function model(fixture,seed,mode){
  const f=dataFor(seed),bank=mode.cull?H:mode.width,P=bank*S+O,ids=Array.from({length:bank},(_,i)=>i),active=ids.slice(0,mode.width);
  const p=new Float64Array(P),g=new Float64Array(P),m=new Float64Array(P),v=new Float64Array(P),ages=new Int32Array(P),a=new Float64Array(bank),out=new Float64Array(O),err=new Float64Array(O),energy=new Float64Array(bank);
  const rnd=rng(seed+81013),editRnd=rng(seed+94003);
  for(let j=0;j<bank;j++){const b=j*S;for(let i=0;i<I;i++)p[b+i]=(2*rnd()-1)*Math.sqrt(6/(I+mode.width));for(let k=0;k<O;k++)p[b+I+1+k]=(2*rnd()-1)*Math.sqrt(6/(mode.width+O))}
  const init=p.slice(),archive=new Map(),events=[],results=[],c1=Array.from({length:901},(_,i)=>1-Math.pow(.9,i)),c2=Array.from({length:901},(_,i)=>1-Math.pow(.999,i));
  let steps=0,trainHidden=0,maintenanceHidden=0,candidateHidden=0,ablationTerms=0,accepted=0,rejected=0,warmOffered=0,warmSelected=0,warmCommitted=0,warmRejected=0,peakArchive=0;
  function forward(x,r,maintenance=false){if(maintenance)maintenanceHidden+=active.length;for(let l=0;l<O;l++)out[l]=p[bank*S+l];for(const j of active){const b=j*S;let z=p[b+I];for(let i=0;i<D;i++)z+=p[b+i]*x[i];for(let i=0;i<R;i++)z+=p[b+D+i]*oneHot[r][i];const h=Math.tanh(z);a[j]=h;for(let l=0;l<O;l++)out[l]+=p[b+I+1+l]*h}return out}
  function build(pairs,t){return pairs.map(([n,r])=>({x:V[n],r,y:V[edge(n,r,t,fixture)]}))}
  function loss(data,maintenance=false){let e=0;for(const q of data)e+=dist(forward(q.x,q.r,maintenance),q.y);return e/(data.length*D)}
  function gradient(data){g.fill(0);const scale=2/(data.length*D);for(const q of data){forward(q.x,q.r);for(let l=0;l<O;l++){err[l]=(out[l]-q.y[l])*scale;g[bank*S+l]+=err[l]}for(const j of active){const b=j*S,h=a[j];let z=0;for(let l=0;l<O;l++){g[b+I+1+l]+=err[l]*h;z+=err[l]*p[b+I+1+l]}z*=1-h*h;g[b+I]+=z;for(let i=0;i<D;i++)g[b+i]+=z*q.x[i];for(let i=0;i<R;i++)g[b+D+i]+=z*oneHot[q.r][i]}}}
  function gradcheck(data){gradient(data);const gg=Array.from(g);let max=0;for(let i=0;i<P;i++){const z=p[i],eps=1e-5;p[i]=z+eps;const up=loss(data);p[i]=z-eps;const dn=loss(data);p[i]=z;max=Math.max(max,Math.abs((up-dn)/(2*eps)-gg[i]))}assert(max<1e-7,"gradient "+mode.name+" "+max);return max}
  function step(data){gradient(data);steps++;trainHidden+=data.length*active.length;const update=i=>{const age=++ages[i];m[i]=.9*m[i]+.1*g[i];v[i]=.999*v[i]+.001*g[i]*g[i];p[i]-=.015*(m[i]/c1[age])/(Math.sqrt(v[i]/c2[age])+1e-8)};for(const j of active)for(let k=0;k<S;k++)update(j*S+k);for(let k=0;k<O;k++)update(bank*S+k)}
  function snapshot(j){const b=j*S;return {weights:Array.from(p.slice(b,b+S)),first:Array.from(m.slice(b,b+S)),second:Array.from(v.slice(b,b+S)),age:Array.from(ages.slice(b,b+S))}}
  function restore(j,s){const b=j*S;p.set(s.weights,b);m.set(s.first,b);v.set(s.second,b);ages.set(s.age,b)}
  function cold(j){const b=j*S;for(let k=0;k<S;k++){p[b+k]=k>I?0:init[b+k];m[b+k]=v[b+k]=0;ages[b+k]=0}}
  function activeCheck(){assert(active.length===mode.width&&new Set(active).size===mode.width&&active.every(j=>j>=0&&j<bank),"active budget");assert(archive.size<=2*bank,"archive cap");assert(Array.from(p).every(Number.isFinite),"finite weights")}
  function edit(data,val,t,phase,epoch){
   // A shared exact loss diagnostic, even for random and amplitude controls, is counted.
   const deltas=new Float64Array(bank);energy.fill(0);
   for(const q of data){forward(q.x,q.r,true);for(const j of active){const b=j*S,h=a[j];energy[j]+=h*h/data.length;let d=0;for(let k=0;k<O;k++){const e=out[k]-q.y[k],c=p[b+I+1+k]*h;d+=(e-c)**2-e*e}deltas[j]+=d/(data.length*O);ablationTerms+=O}}
   const drop=mode.cull==="random"?active[Math.floor(editRnd()*active.length)]:active.slice().sort((i,j)=>(mode.cull==="utility"?deltas[i]-deltas[j]:energy[i]-energy[j])||i-j)[0];
   const oldActive=active.slice(),oldDrop=snapshot(drop),oldVal=loss(val,true),oldKey=t+":"+drop,oldArchive=archive.get(oldKey);
   const index=active.indexOf(drop);active.splice(index,1);
   const choices=ids.filter(j=>j!==drop&&!active.includes(j));assert(choices.length===bank-mode.width,"candidate count");
   const grad=choices.map(()=>new Float64Array(O)),ener=new Float64Array(choices.length);
   for(const q of data){forward(q.x,q.r,true);for(let k=0;k<choices.length;k++){const j=choices[k],b=j*S;let z=init[b+I];for(let i=0;i<D;i++)z+=init[b+i]*q.x[i];for(let i=0;i<R;i++)z+=init[b+D+i]*oneHot[q.r][i];const h=Math.tanh(z);ener[k]+=h*h/data.length;for(let l=0;l<O;l++)grad[k][l]+=(out[l]-q.y[l])*h/data.length;candidateHidden++}}
   const add=choices.map((j,i)=>({j,score:Array.from(grad[i]).reduce((s,x)=>s+x*x,0)/(ener[i]+tol)})).sort((x,y)=>y.score-x.score||x.j-y.j)[0].j;
   const oldAdd=snapshot(add);cold(add);active.push(add);active.sort((x,y)=>x-y);
   const coldVal=loss(val,true);let warmVal=null,selectedVal=coldVal,restoration="none";
   if(mode.warm&&archive.has(t+":"+add)){warmOffered++;const historical=archive.get(t+":"+add);assert(historical.length===S,"archive shape");p.set(historical,add*S);assert(ages.slice(add*S,(add+1)*S).every(x=>x===0)&&m.slice(add*S,(add+1)*S).every(x=>x===0)&&v.slice(add*S,(add+1)*S).every(x=>x===0),"fresh optimizer");
    warmVal=loss(val,true);if(warmVal<coldVal-tol){selectedVal=warmVal;restoration="selected";warmSelected++}else{cold(add);restoration="rejected_vs_cold";warmRejected++}}
   const commit=!mode.gate||selectedVal<oldVal-tol;
   if(commit){accepted++;if(mode.warm){archive.set(oldKey,oldDrop.weights.slice());peakArchive=Math.max(peakArchive,archive.size)}cold(drop);if(restoration==="selected")warmCommitted++}
   else{rejected++;active.splice(0,active.length,...oldActive);restore(drop,oldDrop);restore(add,oldAdd);assert(JSON.stringify(snapshot(drop))===JSON.stringify(oldDrop)&&JSON.stringify(snapshot(add))===JSON.stringify(oldAdd)&&archive.get(oldKey)===oldArchive&&active.every((v,i)=>v===oldActive[i]),"exact rollback");assert(Math.abs(loss(val,true)-oldVal)<1e-14,"rollback loss")}
   activeCheck();events.push({phase,task:t,epoch,drop,add,removal_training_delta:deltas[drop],removal_activation_energy:energy[drop],before_validation:oldVal,cold_validation:coldVal,warm_validation:warmVal,selected_validation:selectedVal,restoration,committed:commit,archive_records:archive.size});
  }
  function evaluate(pairs,t){let e=0,ok=0;for(const [n,r] of pairs){const target=edge(n,r,t,fixture),x=forward(V[n],r);e+=dist(x,V[target]);ok+=Number(decode(x)===target)}return{mse:e/(pairs.length*D),accuracy:ok/pairs.length}}
  function roll(t){return[2,4,8,16].map(depth=>{let e=0,ok=0;for(const path of f.paths){let n=path.n,x=V[n];for(let j=0;j<depth;j++){const r=path.rels[j];n=edge(n,r,t,fixture);x=Array.from(forward(x,r))}e+=dist(x,V[n]);ok+=Number(decode(x)===n)}return{depth,mse:e/(f.paths.length*D),accuracy:ok/f.paths.length}})}
  const train={A:build(f.train,"A"),B:build(f.train,"B")},val={A:build(f.val,"A"),B:build(f.val,"B")};const beforeGradientError=gradcheck(train.A.slice(0,4));
  for(let phase=0;phase<3;phase++){const t=phases[phase],timeline=[];for(let ep=1;ep<=epochs;ep++){step(train[t]);if(mode.cull&&editEpochs.includes(ep))edit(train[t],val[t],t,phase+1,ep);if([1,60,150,300].includes(ep))timeline.push({epoch:ep,validation:evaluate(f.val,t),active:active.slice()})}
   activeCheck();const test=evaluate(f.test,t),paths=roll(t);assert(Number.isFinite(test.mse)&&paths.every(x=>Number.isFinite(x.mse)),"finite metrics");results.push({task:t,phase:phase+1,train:evaluate(f.train,t),validation:evaluate(f.val,t),test,paths,old_A:phase===1?evaluate(f.test,"A"):null,active:active.slice(),timeline})}
  const afterGradientError=gradcheck(train.A.slice(0,4));
  assert(steps===900&&trainHidden===140*mode.width*900&&accepted+rejected===(mode.cull?12:0)&&warmSelected+warmRejected===warmOffered&&warmCommitted<=warmSelected,"cadence");
  assert(!mode.gate||events.filter(e=>e.committed).every(e=>e.selected_validation<e.before_validation-tol),"gate");
  assert(mode.warm||archive.size===0,"no archive cold");
  return{fixture,seed,mode:mode.name,activeWidth:mode.width,bankWidth:bank,activeParameters:mode.width*S+O,bankParameters:P,steps,trainHidden,maintenanceHidden,candidateHidden,ablationTerms,accepted,rejected,warmOffered,warmSelected,warmCommitted,warmRejected,returnAWarm:events.filter(e=>e.phase===3&&e.restoration==="selected"&&e.committed).length,peakArchive,archiveBytes:archive.size*S*8,peakArchiveBytes:peakArchive*S*8,beforeGradientError,afterGradientError,phases:results,events,finalActive:active.slice(),finalWeights:Array.from(p),finalOptimizerAges:Array.from(ages),archive:Array.from(archive.entries()).map(([key,weights])=>({key,weights}))};
 }
 const runs=fixtures.flatMap(f=>seeds.flatMap(seed=>modes.map(mode=>model(f,seed,mode))));
 const metrics={mse:q=>q.phases[2].test.mse,one:q=>q.phases[2].test.accuracy,path8:q=>q.phases[2].paths[2].accuracy,path16:q=>q.phases[2].paths[3].accuracy,earlyA:q=>q.phases[2].timeline[1].validation.mse,forgetA:q=>q.phases[1].old_A.mse};
 const summary=[],factorial=[],paired=[],replay=[];
 const select=(f,m)=>seeds.map(seed=>runs.find(q=>q.fixture===f&&q.seed===seed&&q.mode===m));
 for(const f of fixtures)for(const mode of modes){const a=select(f,mode.name),z=a[0],vals={};for(const [k,fn] of Object.entries(metrics))vals[k]=stats(a.map(fn));const sums={};for(const k of ["accepted","rejected","warmOffered","warmSelected","warmCommitted","warmRejected","returnAWarm"])sums[k]=a.reduce((s,q)=>s+q[k],0);
  summary.push({fixture:f,mode:mode.name,activeParameters:z.activeParameters,bankParameters:z.bankParameters,weightProductsPerHop:z.activeWidth*(I+O),trainHidden:z.trainHidden,maintenanceHidden:stats(a.map(q=>q.maintenanceHidden)),candidateHidden:stats(a.map(q=>q.candidateHidden)),ablationTerms:stats(a.map(q=>q.ablationTerms)),archiveBytes:stats(a.map(q=>q.archiveBytes)),peakArchiveBytes:stats(a.map(q=>q.peakArchiveBytes)),...sums,...vals})}
 for(const f of fixtures){const a=select(f,"dense11"),old=prior.summary.find(q=>q.fixture===f&&q.mode==="full_unit"),delta=Math.max(...["mse","one","path8","path16"].map(k=>Math.abs(mean(a.map(metrics[k]))-old[k].mean)));assert(delta<1e-10,"baseline "+delta);replay.push({fixture:f,maxAggregateDelta:delta});
  for(const control of ["random","amplitude"]){const a=select(f,control+"_cold"),b=select(f,"utility_cold"),c=select(f,control+"_warm"),d=select(f,"utility_warm"),out={};for(const [k,fn] of Object.entries(metrics)){const lower=["mse","earlyA","forgetA"].includes(k),xs=seeds.map((_,i)=>[fn(a[i]),fn(b[i]),fn(c[i]),fn(d[i])]);out[k]={utilityEffect:stats(xs.map(x=>x[1]-x[0])),archiveControlEffect:stats(xs.map(x=>x[2]-x[0])),archiveUtilityEffect:stats(xs.map(x=>x[3]-x[1])),interaction:stats(xs.map(x=>x[3]-x[1]-x[2]+x[0])),combinedBeatsBoth:xs.filter(x=>lower?x[3]<Math.min(x[1],x[2]):x[3]>Math.max(x[1],x[2])).length}}factorial.push({fixture:f,control,effects:out})}
  for(const [a,b] of [["random_warm","random_cold"],["amplitude_warm","amplitude_cold"],["utility_warm","utility_cold"],["utility_gated_warm","utility_gated_cold"],["utility_gated_cold","utility_cold"],["utility_gated_warm","utility_warm"],["utility_cold","random_cold"],["utility_cold","amplitude_cold"],["utility_warm","random_warm"],["utility_warm","amplitude_warm"],["utility_gated_warm","dense11"],["utility_warm","dense11"]]){
   const x=select(f,a),y=select(f,b),out={};for(const [k,fn] of Object.entries(metrics)){const d=x.map((q,i)=>fn(q)-fn(y[i])),lower=["mse","earlyA","forgetA"].includes(k);out[k]={...stats(d),wins:d.filter(z=>lower?z<0:z>0).length,ties:d.filter(z=>Math.abs(z)<1e-12).length}}paired.push({fixture:f,variant:a,control:b,effects:out})}
 }
 assert(runs.length===100,"complete runs");
 return{experiment:"RAAN-0008G",date:"2026-12-06",parent_commit:"b02a4218aeb54c8157c25e14339c34b22b3e958c",fixture:{size:7,concepts:N,coordinates:D,relations:R,seeds,phases,epochs_per_phase:epochs,train_edges:140,val_edges:28,test_edges:28,path_probes:112,split_seed_offset:48001,initialization_seed_offset:81013,random_cull_seed_offset:94003,learning_rate:.015,precision:"Float64",active_budget:B,bank_size:H,edit_epochs:editEpochs,archive_keys:"task ID and dormant slot",gate_tolerance:tol,archive_cap:2*H},summary,factorial,paired,replay,checks:{runs:runs.length,optimizer_steps:runs.length*900,attempted_edits:runs.reduce((s,q)=>s+q.accepted+q.rejected,0),committed_edits:runs.reduce((s,q)=>s+q.accepted,0),rejected_rollback_edits:runs.reduce((s,q)=>s+q.rejected,0),warm_offered:runs.reduce((s,q)=>s+q.warmOffered,0),warm_committed:runs.reduce((s,q)=>s+q.warmCommitted,0),max_initial_gradient_error:Math.max(...runs.map(q=>q.beforeGradientError)),max_final_gradient_error:Math.max(...runs.map(q=>q.afterGradientError)),disjoint:true,active_budget:true,archive_cap:true,rollback_exact:true,finite:true},limits:["Reused synthetic local/coupled fixtures, five seeds, fixed coordinate codebook; not fresh confirmation or natural language.","Fixed 15-slot candidate bank, 11 active; dormant bank memory is not freed. Slot reuse is not creation of new persistent identity. Archive retains 13 weights per key, no moments. Task identity supplied; no automatic context recognition.","All replacement policies use same cold-feature normalized gradient ranking and forced cadence; rank may differ because removal/weights differ. Warm gate compares validation to cold replacement; whole-edit gate compares chosen replacement to original active model. Rejected edits restore exact live weight/moment/age snapshots and active list; archive updated only on commit. Validation is repeatedly used for structural selection; test never selects edits.","Raw numeric storage and operation counters only; extra immutable initial bank, optimizer states, archive metadata and temporary snapshots not included in model weight bytes. No measured timing/RSS, standalone Node/physical hardware verification, equal total compute or bytes. Dense15 width control uses different initialization scale. Final weights/ages and archive not full optimizer checkpoint."],runs};
}
console.log(JSON.stringify(campaign(prior),null,2));
