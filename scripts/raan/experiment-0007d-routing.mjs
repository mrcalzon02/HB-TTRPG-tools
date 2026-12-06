// RAAN-0007D-1: regional gradient and inference routing isolation.
// node scripts/raan/experiment-0007d-routing.mjs > raan-0007d-routing-rerun.json
import { readFileSync } from 'node:fs';
const prior=JSON.parse(readFileSync(new URL('../../docs/raan/experiment-0006-results.json',import.meta.url),'utf8'));
function campaign(prior){
"use strict";
const N=36,D=4,R=4,I=8,H=8,O=4,S=13,P=108,seeds=[7,19,41,83,131],phaseNames=["A","B","A"],epochs=300,routerEpochs=200;
const assert=(v,m)=>{if(!v)throw Error(m)};
const rng=seed=>{let s=seed>>>0;return()=>{s=(Math.imul(s,1664525)+1013904223)>>>0;return s/4294967296;};};
const shuffle=(a,r)=>{a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.floor(r()*(i+1));[a[i],a[j]]=[a[j],a[i]];}return a;};
const mean=a=>a.reduce((s,x)=>s+x,0)/a.length;
const stats=a=>({mean:mean(a),sd:Math.sqrt(mean(a.map(x=>(x-mean(a))**2))),min:Math.min(...a),max:Math.max(...a)});
const V=Array.from({length:N},(_,i)=>{let x=2*Math.PI*(i%6)/6,y=2*Math.PI*Math.floor(i/6)/6;return[Math.cos(x),Math.sin(x),Math.cos(y),Math.sin(y)];});
const edge=(n,r,t)=>{const rel=t==="A"?r:[2,3,0,1][r];let x=n%6,y=Math.floor(n/6);if(rel===0)x++;if(rel===1)x--;if(rel===2)y++;if(rel===3)y--;return ((y+6)%6)*6+(x+6)%6;};
const encode=(v,r)=>[...v,...Array.from({length:R},(_,i)=>Number(i===r))];
const sqdist=(a,b)=>a.reduce((s,x,i)=>s+(x-b[i])**2,0);
function decode(x){let best=0,bd=Infinity;for(let n=0;n<N;n++){let z=0;for(let k=0;k<D;k++)z+=(x[k]-V[n][k])**2;if(z<bd){bd=z;best=n;}}return best;}
function fixture(seed){const r=rng(seed),train=[],val=[],test=[];for(let rel=0;rel<R;rel++){const ids=shuffle(Array.from({length:N},(_,i)=>i),r);for(let j=0;j<N;j++)(j<4?test:j<8?val:train).push([ids[j],rel]);}assert(new Set([...train,...val,...test].map(x=>x.join(":"))).size===144&&train.length===112&&val.length===16&&test.length===16,"split");const paths=Array.from({length:64},(_,i)=>{const [n,rel]=test[i%test.length];return {n,rels:[rel,...Array.from({length:7},()=>Math.floor(r()*R))]};});const rr=rng(seed+991),init=new Float64Array(P);for(let j=0;j<H;j++){for(let i=0;i<I;i++)init[j*S+i]=(2*rr()-1)*Math.sqrt(6/(I+8));for(let k=0;k<O;k++)init[j*S+I+1+k]=(2*rr()-1)*Math.sqrt(6/(8+O));}
const mk=(pairs,t)=>pairs.map(([n,r])=>({n,r,x:encode(V[n],r),y:V[edge(n,r,t)],target:edge(n,r,t)}));return{init,paths,data:Object.fromEntries(["A","B"].map(t=>[t,{train:mk(train,t),val:mk(val,t),test:mk(test,t)}]))};}
const groups=[[0,1,2,3],[4,5,6,7]],all=groups.flat();
const modes=["standard8","standard4","random4","global_top4","uniform_regional","nonuniform_regional"];
function model(f,seed,mode){
const p=Float64Array.from(f.init),g=new Float64Array(P),m=new Float64Array(P),v=new Float64Array(P),age=new Int32Array(P),a=new Float64Array(H),out=new Float64Array(O),err=new Float64Array(O),r=rng(seed+2048),active=mode==="standard4"?groups[0]:all;
let stepCount=0,hiddenUpdates=0;
const counts=[0,0],quotaHist={"0:4":0,"1:3":0,"2:2":0,"3:1":0,"4:0":0,"4:4":0};
function forward(x,ids=active){for(let k=0;k<O;k++)out[k]=p[H*S+k];for(const j of ids){const b=j*S;let z=p[b+I];for(let i=0;i<I;i++)z+=p[b+i]*x[i];a[j]=Math.tanh(z);for(let k=0;k<O;k++)out[k]+=p[b+I+1+k]*a[j];}return out;}
function gradient(data){g.fill(0);for(const q of data){forward(q.x);for(let k=0;k<O;k++){err[k]=2*(out[k]-q.y[k])/(data.length*O);g[H*S+k]+=err[k];}for(const j of active){const b=j*S;let d=0;for(let k=0;k<O;k++){g[b+I+1+k]+=err[k]*a[j];d+=err[k]*p[b+I+1+k];}d*=1-a[j]*a[j];g[b+I]+=d;for(let i=0;i<I;i++)g[b+i]+=d*q.x[i];}}}
function loss(data){let z=0;for(const q of data){forward(q.x);for(let k=0;k<O;k++)z+=(out[k]-q.y[k])**2;}return z/(data.length*O);}
function gradcheck(data){gradient(data);const gg=Array.from(g);let max=0;for(const i of [...active.flatMap(j=>Array.from({length:S},(_,k)=>j*S+k)),...Array.from({length:O},(_,k)=>H*S+k)]){const old=p[i],e=1e-5;p[i]=old+e;const a=loss(data);p[i]=old-e;const b=loss(data);p[i]=old;max=Math.max(max,Math.abs((a-b)/(2*e)-gg[i]));}assert(max<1e-7,"gradient "+mode+" "+max);return max;}
function select(){if(mode==="standard8"||mode==="standard4")return active.slice();if(mode==="random4")return shuffle(active,r).slice(0,4);const score=all.map(j=>{let z=0;for(let i=0;i<S;i++)z+=g[j*S+i]**2;return z;});const rank=ids=>ids.slice().sort((x,y)=>score[y]-score[x]||x-y);
if(mode==="global_top4")return rank(all).slice(0,4);
let q=2;if(mode==="nonuniform_regional"){const e=groups.map(ids=>ids.reduce((s,j)=>s+score[j],0));q=1+Math.max(0,Math.min(2,Math.round(2*e[0]/(e[0]+e[1]+1e-30))));}
return [...rank(groups[0]).slice(0,q),...rank(groups[1]).slice(0,4-q)];}
function update(i){age[i]++;m[i]=.9*m[i]+.1*g[i];v[i]=.999*v[i]+.001*g[i]*g[i];p[i]-=.015*(m[i]/(1-Math.pow(.9,age[i])))/(Math.sqrt(v[i]/(1-Math.pow(.999,age[i])))+1e-8);}
function step(data){gradient(data);const sel=select(),q=sel.filter(j=>j<4).length;const key=q+":"+(sel.length-q);quotaHist[key]=(quotaHist[key]||0)+1;counts[0]+=q;counts[1]+=sel.length-q;for(const j of sel){for(let k=0;k<S;k++)update(j*S+k);hiddenUpdates++;}for(let k=0;k<O;k++)update(H*S+k);stepCount++;if(mode==="nonuniform_regional")assert(q>=1&&q<=3,"regional floor");}
function evalPairs(data,predict){let z=0,correct=0,groupCounts=[0,0];for(const q of data){const result=predict(q.x,q.y);z+=sqdist(result.y,q.y);correct+=Number(decode(result.y)===q.target);if(result.group!==undefined)groupCounts[result.group]++;}return{mse:z/(data.length*D),accuracy:correct/data.length,group_counts:groupCounts};}
function evalPaths(task,predict){return[2,4,8].map(depth=>{let z=0,correct=0,groupCounts=[0,0];for(const q of f.paths){let n=q.n,x=V[n].slice();for(let i=0;i<depth;i++){const rel=q.rels[i];n=edge(n,rel,task);const result=predict(encode(x,rel));x=result.y;if(result.group!==undefined)groupCounts[result.group]++;}z+=sqdist(x,V[n]);correct+=Number(decode(x)===n);}return{depth,mse:z/(f.paths.length*D),accuracy:correct/f.paths.length,group_counts:groupCounts};});}
const predict=x=>({y:Array.from(forward(x))});
function route(data,t,phase){const labels=data.train.map(q=>{const e0=sqdist(forward(q.x,groups[0]),q.y),e1=sqdist(forward(q.x,groups[1]),q.y);return{x:q.x,label:Number(e1<e0),e0,e1};});
const fixed=Number(mean(labels.map(q=>q.e1))<mean(labels.map(q=>q.e0))),w=new Float64Array(I+1);
const sigmoid=x=>1/(1+Math.exp(-Math.max(-40,Math.min(40,x))));
const score=x=>sigmoid(w[I]+x.reduce((s,z,i)=>s+z*w[i],0));
for(let step=0;step<routerEpochs;step++){const gg=new Float64Array(I+1);for(const q of labels){const d=(score(q.x)-q.label)/labels.length;for(let i=0;i<I;i++)gg[i]+=d*q.x[i];gg[I]+=d;}for(let i=0;i<=I;i++)w[i]-=.5*gg[i];}
const predictGroup=(x,j)=>({y:Array.from(forward(x,groups[j])),group:j});
const policies=["dense8","fixed_region","random_region","learned_region","oracle_region"];
const methods=policies.map(policy=>{const random=rng(seed+12001+phase*100);
const pred=(x,y)=>{if(policy==="dense8")return predict(x);if(policy==="oracle_region"){assert(y!==undefined,"oracle forbidden on paths");const a=predictGroup(x,0),b=predictGroup(x,1);return sqdist(b.y,y)<sqdist(a.y,y)?b:a;}const j=policy==="fixed_region"?fixed:policy==="random_region"?Number(random()<.5):Number(score(x)>=.5);return predictGroup(x,j);};
return{policy,test:evalPairs(data.test,pred),validation:evalPairs(data.val,pred),paths:policy==="oracle_region"?null:evalPaths(t,pred)};});
assert(methods.find(x=>x.policy==="oracle_region").test.mse<=Math.min(...methods.filter(x=>x.policy!=="dense8"&&x.policy!=="oracle_region").map(x=>x.test.mse))+1e-12,"oracle lower bound among regions");
return{fixed_region:fixed,router_weights:Array.from(w),router_training_accuracy:mean(labels.map(q=>Number(Number(score(q.x)>=.5)===q.label))),router_label_region1_fraction:mean(labels.map(q=>q.label)),router_steps:routerEpochs,methods};}
const ge=gradcheck(f.data.A.train.slice(0,4)),results=[];
for(let phase=0;phase<3;phase++){const t=phaseNames[phase],data=f.data[t];for(let ep=0;ep<epochs;ep++)step(data.train);const test=evalPairs(data.test,predict),paths=evalPaths(t,predict);assert(Array.from(p).every(Number.isFinite),"finite");results.push({phase:phase+1,task:t,test,validation:evalPairs(data.val,predict),paths,routing:mode==="standard8"?route(data,t,phase):null});}
assert(stepCount===900&&hiddenUpdates===(mode==="standard8"?7200:3600),"update budget");
return{seed,mode,steps:stepCount,hidden_updates:hiddenUpdates,region_updates:counts,quota_histogram:quotaHist,gradient_error:ge,phases:results,final_weights:mode==="standard4"?[...Array.from(p.slice(0,4*S)),...Array.from(p.slice(H*S))]:Array.from(p)};
}
const runs=modes.flatMap(mode=>seeds.map(seed=>model(fixture(seed),seed,mode)));
const summary=modes.map(mode=>{const a=runs.filter(q=>q.mode===mode);return{mode,parameters:mode==="standard4"?56:108,hidden_updates:a[0].hidden_updates,mean_region_updates:[0,1].map(i=>mean(a.map(q=>q.region_updates[i]))),quota_histogram:Object.fromEntries(Object.keys(a[0].quota_histogram).map(k=>[k,a.reduce((s,q)=>s+(q.quota_histogram[k]||0),0)])),phase_mse:phaseNames.map((_,i)=>stats(a.map(q=>q.phases[i].test.mse))),phase_accuracy:phaseNames.map((_,i)=>stats(a.map(q=>q.phases[i].test.accuracy))),phase_path8:phaseNames.map((_,i)=>stats(a.map(q=>q.phases[i].paths[2].accuracy))),max_gradient_error:Math.max(...a.map(q=>q.gradient_error))};});
const routeSummary=["dense8","fixed_region","random_region","learned_region","oracle_region"].map(policy=>{const a=runs.filter(q=>q.mode==="standard8").map(q=>q.phases[2].routing.methods.find(m=>m.policy===policy));return{policy,stored_predictor_parameters:108+(policy==="learned_region"?9:0),active_hidden:policy==="dense8"?8:policy==="oracle_region"?8:4,weight_products_per_query:policy==="dense8"||policy==="oracle_region"?96:48+(policy==="learned_region"?8:0),test_mse:stats(a.map(q=>q.test.mse)),test_accuracy:stats(a.map(q=>q.test.accuracy)),path8_accuracy:policy==="oracle_region"?null:stats(a.map(q=>q.paths[2].accuracy)),test_region_counts:[0,1].map(i=>a.reduce((s,q)=>s+q.test.group_counts[i],0))};});
const parentMap={standard8:"standard8",random4:"random_gradient_mask",global_top4:"preferential_gradient_mask"};
const baselineReplay=Object.entries(parentMap).map(([a,b])=>{const cur=summary.find(q=>q.mode===a),old=prior.summary.find(q=>q.mode===b);const e=Math.max(...cur.phase_mse.map((x,i)=>Math.abs(x.mean-old.phase_mse[i])),...cur.phase_accuracy.map((x,i)=>Math.abs(x.mean-old.phase_accuracy[i])),...cur.phase_path8.map((x,i)=>Math.abs(x.mean-old.phase_path8_accuracy[i])));assert(e<1e-9,"parent replay "+a+" "+e);return{mode:a,max_metric_difference:e};});
assert(runs.length===30&&runs.every(q=>q.phases.every(p=>Number.isFinite(p.test.mse))),"complete");
return{experiment:"RAAN-0007D-1",date:"2026-12-06",fixture:{concepts:N,coordinates:D,relations:R,train_edges:112,validation_edges:16,test_edges:16,path_probes:64,seeds,phase_schedule:phaseNames,epochs_per_phase:epochs,router_epochs_per_phase:routerEpochs,regions:groups,precision:"Float64"},summary,route_summary:routeSummary,baseline_replay:baselineReplay,runs,checks:["disjoint splits","finite difference gradients","matched hidden update count","nonuniform quota minimum","oracle one-hop bound","parent baseline replay","finite 30-run campaign"],limits:["Reused synthetic torus and test set; no fresh confirmation or semantic evidence.","Regions are fixed groups of four hidden units, not learned communities. Nonuniform regional quotas allocate by aggregate squared gradient energy and reserve one update per region; all gradients computed, so update count is not training FLOP savings.","Standard4 uses 56 active trainable values but harness retains a 108-value initialization and buffer; no actual RAM reduction.","Inference routes select one of two fixed regions in a frozen standard8 MLP. It was trained dense, not to specialize its regions. Router logistic head uses labels from train-pair reconstruction error; no test-target routing except diagnostic oracle, which is excluded from paths. No combination with preferential gradient training.","All eight predictor nodes remain stored. Learned routing adds 9 weights, 8 products plus one sigmoid/threshold; weight products are partial cost counts. Oracle scores both regions, knows targets, and is not deployable.","Five seeds; no significance or actual RSS/target hardware timings. Same JS function executed; standalone Node execution not verified."]};
}
console.log(JSON.stringify(campaign(prior),null,2));
