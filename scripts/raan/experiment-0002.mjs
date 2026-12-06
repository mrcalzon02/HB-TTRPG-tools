// RAAN-0002: reverse traversal and internal replay, Node.js 18+.
import { readFileSync } from 'node:fs';
const prior=JSON.parse(readFileSync(new URL('../../docs/raan/experiment-0001-results.json',import.meta.url),'utf8'));
function experiment(prior){
"use strict";
const assert=(x,msg)=>{if(!x)throw Error(msg)};
const size=5,N=25,D=4,R=4,I=8,inverse=[1,0,3,2];
const V=Array.from({length:N},(_,i)=>{const x=2*Math.PI*(i%size)/size,y=2*Math.PI*Math.floor(i/size)/size;return [Math.cos(x),Math.sin(x),Math.cos(y),Math.sin(y)];});
function edge(node,r){let x=node%size,y=Math.floor(node/size);if(r===0)x++;if(r===1)x--;if(r===2)y++;if(r===3)y--;return ((y+size)%size)*size+(x+size)%size;}
const distance=(a,b)=>a.reduce((s,v,j)=>s+(v-b[j])**2,0);
const rank=v=>V.map((u,i)=>({i,d:distance(u,v)})).sort((a,b)=>a.d-b.d||a.i-b.i);
const decode=v=>rank(v)[0].i;
function predictor(m){const H=m.hidden_width,p=m.weights,B1=H*I,W2=B1+H,B2=W2+D*H;assert(p.length===13*H+4,"shape");return (v,r)=>{const x=[...v,...Array.from({length:R},(_,i)=>Number(i===r))];const h=Array.from({length:H},(_,j)=>Math.tanh(x.reduce((s,t,i)=>s+p[j*I+i]*t,p[B1+j])));return Array.from({length:D},(_,j)=>h.reduce((s,t,i)=>s+p[W2+j*H+i]*t,p[B2+j]));};}
const seed=813771;let state=seed;const rand=()=>{state=(Math.imul(state,1664525)+1013904223)>>>0;return state/4294967296;};
const probes=Array.from({length:256},()=>({start:Math.floor(rand()*N),relations:Array.from({length:16},()=>Math.floor(rand()*R))}));
const depths=[1,2,4,8,16],ks=[1,2,4,8,25];
const exact=(s,path)=>path.reduce(edge,s);
for(const p of probes)for(const h of depths){const path=p.relations.slice(0,h);assert(exact(exact(p.start,path),path.slice().reverse().map(r=>inverse[r]))===p.start,"exact inverse");}
function evaluate(m){const predict=predictor(m);function roll(v,path,snap=false){for(const r of path){v=predict(v,r);if(snap)v=V[decode(v)];}return v;}
return {width:m.hidden_width,parameters:m.parameters,weights_bytes:m.weight_bytes,depths:depths.map(h=>{
let rev=0,snapped=0,fwd=0;const stats=ks.map(k=>({k,shortlist_recall:0,replay_correct:0,cycle_replay_correct:0}));let verifiedErr=0,rawErr=0;
for(const p of probes){
const path=p.relations.slice(0,h),revPath=path.slice().reverse().map(r=>inverse[r]),goal=exact(p.start,path);
const forward=roll(V[p.start],path);fwd+=Number(decode(forward)===goal);
const back=roll(V[goal],revPath),raw=decode(back);rev+=Number(raw===p.start);
snapped+=Number(decode(roll(V[goal],revPath,true))===p.start);
const ranked=rank(back);
// Cache candidate replay results, compare limited shortlist vs exhaustive forward checking.
// No access to true origin in the ranker. Cycle score weights are fixed, not fitted.
const checked=ranked.map(q=>({i:q.i,backward_cost:q.d,forward_cost:distance(roll(V[q.i],path),V[goal])}));
const sortForward=(a,b)=>a.forward_cost-b.forward_cost||a.backward_cost-b.backward_cost||a.i-b.i;
const sortCycle=(a,b)=>(a.forward_cost+0.25*a.backward_cost)-(b.forward_cost+0.25*b.backward_cost)||a.i-b.i;
rawErr+=distance(roll(V[raw],path),V[goal]);
for(const s of stats){const subset=checked.slice(0,s.k);s.shortlist_recall+=Number(subset.some(x=>x.i===p.start));const best=subset.slice().sort(sortForward)[0];const cycle=subset.slice().sort(sortCycle)[0];s.replay_correct+=Number(best.i===p.start);s.cycle_replay_correct+=Number(cycle.i===p.start);if(s.k===4)verifiedErr+=best.forward_cost;}
}
const n=probes.length;return {depth:h,n,forward_accuracy:fwd/n,reverse_accuracy:rev/n,reverse_snap_accuracy:snapped/n,raw_reverse_mean_forward_squared_error:rawErr/n,top4_replay_mean_forward_squared_error:verifiedErr/n,shortlists:stats.map(s=>({k:s.k,recall:s.shortlist_recall/n,replay_accuracy:s.replay_correct/n,cycle_score_accuracy:s.cycle_replay_correct/n,operator_calls_per_query_if_bounded:(1+s.k)*h}))};
})};}
const neural=prior.nonlinear.networks.map(evaluate);
// Non-injective relation and cross-matching. Explicit evidence, no neural guessing.
const edges=[
["A","produces","signal"],["B","produces","signal"],["C","produces","signal"],
["A","has","blue"],["B","has","blue"],["C","has","red"],
["A","connected_to","north"],["B","connected_to","south"],["C","connected_to","north"],
["D","produces","other"],["D","has","blue"],["D","connected_to","north"]
];
function predecessors(r,y){return new Set(edges.filter(e=>e[1]===r&&e[2]===y).map(e=>e[0]));}
function crossMatch(obs){if(!obs.length)return [];const sets=obs.map(([r,y])=>predecessors(r,y));return [...sets[0]].filter(x=>sets.every(s=>s.has(x))).sort();}
const evidence=[["produces","signal"],["has","blue"],["connected_to","north"]];
const ambiguity=evidence.map((_,i)=>({observations:evidence.slice(0,i+1),candidates:crossMatch(evidence.slice(0,i+1))}));
const contradiction=crossMatch([...evidence,["has","red"]]);
const duplicate=crossMatch([...evidence,evidence[0]]);
assert(JSON.stringify(ambiguity.map(x=>x.candidates))==='[["A","B","C"],["A","B"],["A"]]','set intersection');
assert(contradiction.length===0&&JSON.stringify(duplicate)==='["A"]',"contradiction or duplicated observation");
assert(neural.every(m=>m.depths.every(d=>d.shortlists.every(s=>s.replay_accuracy<=s.recall+1e-12&&s.cycle_score_accuracy<=s.recall+1e-12))),"shortlist bounds");
// Search comparison: complete directed 4-ary tree with a fixed leaf goal; not a general speedup guarantee.
const branch=4,height=6,last=(Math.pow(branch,height+1)-1)/(branch-1)-1;
function children(x){return Array.from({length:branch},(_,i)=>branch*x+i+1).filter(y=>y<=last);}
function bfs(start,goal,neighbors){const queue=[start],seen=new Set(queue);let visits=0;for(let pos=0;pos<queue.length;pos++){const x=queue[pos];visits++;if(x===goal)return {visits,discovered:seen.size};for(const y of neighbors(x))if(!seen.has(y)){seen.add(y);queue.push(y);}}throw Error("unreachable");}
const forward=bfs(0,last,children),backward=bfs(last,0,x=>x===0?[]:[Math.floor((x-1)/branch)]);
assert(forward.visits===5461&&backward.visits===7,"tree fixture");
return {experiment:"RAAN-0002",date:"2026-12-06",parent:"RAAN-0001",parent_commit:"9a36d5cf3bd346c9fdee454a8f45fd03833ae111",seed,neural,exact_graph_inverse_accuracy:1,noninjective:{edges,ambiguity,contradiction,duplicate_observation_candidates:duplicate},tree_search:{nodes:last+1,branch,height,forward,backward,scope:"single-parent complete tree; goal is last breadth-first leaf; reverse uses known incoming links"},checks:["exact inverse all probes","network shapes","ambiguity intersection","contradiction rejection","duplicate evidence invariance","shortlist recall bound","tree search counts"],limitations:["The parent trained on all individual edges in the torus, including opposite relations; reverse uses supplied inverse mapping. No unseen-edge generalization or learned inverse discovery.","Replays use the same learned model, so agreement is internal consistency, not independent evidence.","Top-k results use the known concept codebook; cost counts operator calls, excludes codebook scans and indexing.","Single prior training seed and synthetic probes. No target hardware timing, RSS, or natural language benchmark."]};
}
console.log(JSON.stringify(experiment(prior),null,2));
