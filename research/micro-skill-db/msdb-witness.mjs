/** MSDB v0.10 — deterministic bounded witness search, not an equivalence proof.
 * Only runs after the v0.9 analyzer returns inconclusive. No candidate promotion.
 */
import {pathToFileURL} from 'node:url';
import {registry,validateConfig} from './msdb-neural.mjs';
import {compare,sweep} from './msdb-threshold.mjs';
const MAX_WORK=2000000, MAX_PROBES=4096;
function ok(v,m){if(!v)throw Error(m)}
const clone=x=>JSON.parse(JSON.stringify(x));
const cost=c=>c.topology.reduce((s,l)=>s+l.bias.length+l.weights.reduce((n,r)=>n+r.length,0),0);
function raw(c,args){let x=args.map(Number);for(const l of c.topology)x=l.weights.map((row,j)=>{const z=row.reduce((s,w,i)=>s+w*x[i],l.bias[j]);ok(Number.isFinite(z),'nonfinite intermediate');const y=l.activation==='square'?z*z:l.activation==='step_ge_zero'?Number(z>=0):z;ok(Number.isFinite(y),'nonfinite activation');return y});ok(x[0]===0||x[0]===1,'non-bit output');return Boolean(x[0])}
const clamp=(p,n)=>p.type==='boolean'?Boolean(n>0):Math.max(p.min,Math.min(p.max,n));
function analyze(a,b,{maxCases=65536,maxProbes=1024}={}){
  validateConfig(a);validateConfig(b);
  ok(Number.isInteger(maxProbes)&&maxProbes>=1&&maxProbes<=MAX_PROBES,'probe budget');
  const initial=compare(a,b,{maxCases});
  if(initial.status!=='inconclusive')return initial;
  const limit=Math.min(maxProbes,Math.floor(MAX_WORK/Math.max(1,cost(a)+cost(b))));
  const ports=a.inputs, seen=new Set();let probes=0;
  function probe(args){
    if(probes>=limit)return null;
    const key=JSON.stringify(args);if(seen.has(key))return null;seen.add(key);probes++;
    let x,y;try{x=raw(a,args)}catch(e){return {args,side:'reference',error:e.message}}
    try{y=raw(b,args)}catch(e){return {args,side:'candidate',error:e.message}}
    return x!==y?{args,reference:x,candidate:y}:null;
  }
  function* candidates(){
    // Diagonal and neighbors, then endpoints, midpoint, single-axis and pairwise perturbations.
    const seeds=[0,1,-1,...ports.flatMap(p=>p.type==='boolean'?[0,1]:[p.min,p.max,Math.trunc((p.min+p.max)/2)])];
    const unique=[...new Set(seeds)];
    for(const s of unique){const base=ports.map(p=>clamp(p,s));yield base;
      for(let i=0;i<ports.length;i++)for(const delta of [-1,1]){const v=[...base];v[i]=clamp(ports[i],Number(v[i])+delta);yield v;}}
    const base=ports.map(p=>clamp(p,0));
    const values=ports.map(p=>p.type==='boolean'?[false,true]:[...new Set([p.min,p.max,clamp(p,-1),clamp(p,1),clamp(p,0),Math.trunc((p.min+p.max)/2)])]);
    for(let i=0;i<ports.length;i++)for(const x of values[i]){const v=[...base];v[i]=x;yield v;}
    for(let i=0;i<ports.length;i++)for(let j=i+1;j<ports.length;j++)for(const x of values[i])for(const y of values[j]){const v=[...base];v[i]=x;v[j]=y;yield v;}
  }
  for(const args of candidates()){if(probes>=limit)break;const witness=probe(args);if(witness)return {status:witness.error?'invalid-configuration':'counterexample',method:'bounded-deterministic-witness',probes,probeLimit:limit,witness,initial};}
  return {...initial,method:'bounded-deterministic-witness',probes,probeLimit:limit,initial};
}
function inspectSweep(id){ok(Object.hasOwn(registry,id),'unknown skill');const base=registry[id],prior=sweep(id),results=prior.results.map(r=>{const candidate=clone(base),l=candidate.topology[0];l.weights[0]=l.weights[0].map(w=>w*r.scale);l.bias[0]=l.bias[0]*r.scale+r.offset;return {scale:r.scale,offset:r.offset,analysis:analyze(base,candidate)}});return {id,results,proved:results.filter(r=>r.analysis.status==='proved-equivalent').length,counterexamples:results.filter(r=>r.analysis.status==='counterexample').length,inconclusive:results.filter(r=>r.analysis.status==='inconclusive').length}}
function selftest(){let checks=0;function eq(a,b){ok(a===b,'expected '+b+' got '+a);checks++}const ge=registry['logic.ge@1'],and=registry['logic.and@1'],mut=clone(ge);mut.topology[0].bias[0]=-0.25;const witness=analyze(ge,mut);eq(witness.status,'counterexample');eq(witness.witness.args.join(','),'0,0');eq(witness.witness.reference,true);eq(witness.witness.candidate,false);const s=inspectSweep('logic.ge@1');eq(s.proved,13);eq(s.counterexamples,11);eq(s.inconclusive,0);for(const r of s.results.filter(r=>r.analysis.status==='counterexample')){const c=clone(ge);c.topology[0].weights[0]=c.topology[0].weights[0].map(w=>w*r.scale);c.topology[0].bias[0]=r.offset;const args=r.analysis.witness.args;eq(raw(ge,args)!==raw(c,args),true);eq(args.every((v,i)=>Number.isInteger(v)&&v>=ge.inputs[i].min&&v<=ge.inputs[i].max),true)}
const equivalent=clone(ge);equivalent.topology.push({weights:[[1]],bias:[-1],activation:'step_ge_zero'});eq(analyze(ge,equivalent,{maxProbes:1}).status,'inconclusive');eq(analyze(ge,equivalent,{maxProbes:1}).probes,1);eq(analyze(ge,equivalent).status,'inconclusive');eq(analyze(ge,and).status,'contract-mismatch');const b=inspectSweep('logic.and@1');eq(b.proved,13);eq(b.counterexamples,11);eq(b.inconclusive,0);
const narrow=clone(ge);narrow.inputs=narrow.inputs.map(p=>({...p,min:-2,max:2}));const layered=clone(narrow);layered.topology.push({weights:[[1]],bias:[-1],activation:'step_ge_zero'});eq(analyze(narrow,layered).status,'proved-equivalent');eq(analyze(narrow,layered).cases,25);let rejected=false;try{analyze(ge,mut,{maxProbes:0})}catch{rejected=true}eq(rejected,true);
return {checks,comparison:{proved:s.proved,counterexamples:s.counterexamples,inconclusive:s.inconclusive},and:{proved:b.proved,counterexamples:b.counterexamples,inconclusive:b.inconclusive},witness:witness.witness}}
export {analyze,inspectSweep,selftest};
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){try{const [cmd,id]=process.argv.slice(2);ok(['--selftest','--sweep'].includes(cmd),'use --selftest or --sweep SKILL');console.log(JSON.stringify(cmd==='--selftest'?selftest():inspectSweep(id),null,2))}catch(e){console.error(e.message);process.exitCode=1}}
