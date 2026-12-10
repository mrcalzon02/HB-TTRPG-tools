/** MSDB v0.9 — exact bounded Boolean equivalence and coordinated threshold mutations.
 * A single threshold can be normalized over integer/bit inputs using exact dyadic
 * coefficients, an integer lattice threshold, and a conservative binary64 bound.
 * A matching normal form proves equivalence over the declared domain. A differing
 * form does NOT prove non-equivalence; finite enumeration or inconclusive follows.
 * Exhaustive checks compare actual binary64 network outputs, not learned semantics.
 * No training, registration, or automatic promotion of candidate configurations.
 */
import {pathToFileURL} from 'node:url';
import {registry,validateConfig} from './msdb-neural.mjs';
const MAX_CASES=65536,MAX_WORK=2000000;
function ok(v,m){if(!v)throw Error(m)}

function clone(x){return JSON.parse(JSON.stringify(x))}

function sig(p){return [p.type,p.encoding,p.shape,p.min??null,p.max??null]}

function sameContract(a,b){return JSON.stringify([a.inputs.map(sig),sig(a.output)])===JSON.stringify([b.inputs.map(sig),sig(b.output)])}

function cost(c){return c.topology.reduce((s,l)=>s+l.bias.length+l.weights.reduce((n,r)=>n+r.length,0),0)}

function raw(c,args){let x=args.map(Number);for(const l of c.topology){x=l.weights.map((row,j)=>{const z=row.reduce((s,w,i)=>s+w*x[i],l.bias[j]);ok(Number.isFinite(z),"nonfinite intermediate");const y=l.activation==="square"?z*z:l.activation==="step_ge_zero"?Number(z>=0):z;ok(Number.isFinite(y),"nonfinite activation");return y})}ok(x[0]===0||x[0]===1,"non-bit output");return Boolean(x[0])}

function gcd(a,b){a=a<0n?-a:a;b=b<0n?-b:b;while(b)[a,b]=[b,a%b];return a}

function ceilDiv(a,b){return a/b+(a%b>0n?1n:0n)}

function normal(c){validateConfig(c);ok(c.output.type==="boolean"&&c.topology.length===1&&c.topology[0].activation==="step_ge_zero","single threshold required");const l=c.topology[0],v=[...l.weights[0],l.bias[0]];let scale=1;while(scale<=65536&&!v.every(x=>Number.isSafeInteger(x*scale)))scale*=2;ok(scale<=65536&&v.every(x=>Number.isSafeInteger(x*scale)),"unsupported dyadic coefficients");const w=v.slice(0,-1).map(x=>BigInt(x*scale)),b=BigInt(v.at(-1)*scale);const abs=x=>x<0n?-x:x;const bound=w.reduce((s,x,i)=>s+abs(x)*BigInt(c.inputs[i].type==="boolean"?1:Math.max(Math.abs(c.inputs[i].min),Math.abs(c.inputs[i].max))),abs(b));ok(bound<=BigInt(Number.MAX_SAFE_INTEGER),"binary64 exactness bound exceeded");let g=0n;for(const x of w)g=gcd(g,x);if(!g)return {constant:b>=0n};return {weights:w.map(x=>(x/g).toString()),threshold:ceilDiv(-b,g).toString()}}

function compare(a,b,{maxCases=MAX_CASES}={}){validateConfig(a);validateConfig(b);ok(Number.isInteger(maxCases)&&maxCases>=1&&maxCases<=MAX_CASES,"case budget");if(!sameContract(a,b))return {status:"contract-mismatch"};ok(a.output.type==="boolean","Boolean output required");let proof=null;try{const left=normal(a),right=normal(b);if(JSON.stringify(left)===JSON.stringify(right))proof=left}catch{}if(proof)return {status:"proved-equivalent",method:"integer-lattice-threshold-normal-form",normalForm:proof,cases:0};const sizes=a.inputs.map(p=>p.type==="boolean"?2:p.max-p.min+1);const domain=sizes.reduce((s,n)=>s*BigInt(n),1n);const limit=Math.min(maxCases,Math.floor(MAX_WORK/Math.max(1,cost(a)+cost(b))));if(domain>BigInt(limit))return {status:"inconclusive",method:"budget",domainCases:domain.toString(),caseLimit:limit};let cases=0;const args=[];function visit(i){if(i===sizes.length){cases++;let x,y;try{x=raw(a,args)}catch(e){return {args:[...args],side:"reference",error:e.message}}try{y=raw(b,args)}catch(e){return {args:[...args],side:"candidate",error:e.message}}return x!==y?{args:[...args],reference:x,candidate:y}:null}const p=a.inputs[i];for(let j=0;j<sizes[i];j++){args[i]=p.type==="boolean"?Boolean(j):p.min+j;const found=visit(i+1);if(found)return found}return null}const witness=visit(0);return witness?{status:witness.error?"invalid-configuration":"counterexample",method:"finite-domain-enumeration",cases,witness}:{status:"proved-equivalent",method:"exhaustive-binary64-domain",cases,domainCases:domain.toString()}}

function sweep(id,{scales=[0.5,1,2,4],biasOffsets=[-1,-0.5,0,0.25,0.5,1]}={}){ok(Object.hasOwn(registry,id),"unknown skill");const base=registry[id];normal(base);ok(Array.isArray(scales)&&Array.isArray(biasOffsets)&&scales.length*biasOffsets.length<=128&&scales.length>0&&biasOffsets.length>0,"mutation budget");const results=[];for(const scale of scales)for(const offset of biasOffsets){ok(Number.isFinite(scale)&&scale>0&&scale<=16&&Number.isFinite(offset)&&Math.abs(offset)<=16,"mutation bounds");const candidate=clone(base);const l=candidate.topology[0];l.weights[0]=l.weights[0].map(w=>w*scale);l.bias[0]=l.bias[0]*scale+offset;results.push({scale,offset,analysis:compare(base,candidate)})}return {id,results,proved:results.filter(r=>r.analysis.status==="proved-equivalent").length,inconclusive:results.filter(r=>r.analysis.status==="inconclusive").length,counterexamples:results.filter(r=>r.analysis.status==="counterexample").length}}

function selftest(){let checks=0;function eq(a,b){ok(a===b,"expected "+b+" got "+a);checks++}function rejects(fn){let bad=false;try{fn()}catch{bad=true}eq(bad,true)}const ge=registry["logic.ge@1"],and=registry["logic.and@1"],not=registry["logic.not@1"];const alter=(base,w,b)=>({...clone(base),topology:[{weights:[w],bias:[b],activation:"step_ge_zero"}]});eq(compare(ge,alter(ge,[2,-2],0)).status,"proved-equivalent");eq(compare(ge,alter(ge,[1,-1],0.25)).status,"proved-equivalent");eq(compare(ge,alter(ge,[1,-1],-0.25)).status,"inconclusive");eq(compare(and,alter(and,[2,2],-3)).status,"proved-equivalent");eq(compare(and,alter(and,[1,1],-1)).status,"counterexample");eq(compare(not,alter(not,[-1],0)).status,"proved-equivalent");eq(compare(ge,and).status,"contract-mismatch");const narrow={...clone(ge),inputs:ge.inputs.map(p=>({...p,min:-10,max:10}))};eq(compare(narrow,alter(narrow,[1,-1],-0.25)).status,"counterexample");eq(compare(narrow,alter(narrow,[1,-1],-0.25)).witness.args.join(","),"-10,-10");eq(compare(narrow,alter(narrow,[1.25,-1],0)).status,"counterexample");eq(compare(narrow,alter(narrow,[1,-1],-0.25),{maxCases:1}).status,"inconclusive");const bad={...clone(not),topology:[{weights:[[1]],bias:[2],activation:"identity"}]};eq(compare(not,bad).status,"invalid-configuration");rejects(()=>compare(ge,ge,{maxCases:0}));rejects(()=>normal(alter(ge,[1e16,-1e16],0)));const s=sweep("logic.ge@1");eq(s.results.length,24);eq(s.proved,13);eq(s.inconclusive,11);const t=sweep("logic.and@1");eq(t.results.length,24);eq(t.proved+t.counterexamples,24);for(let k=1;k<=8;k++){for(let j=0;j<k;j++){eq(compare(ge,alter(ge,[k,-k],j)).status,"proved-equivalent")}}return {checks,ge:s,and:t,narrowWitness:compare(narrow,alter(narrow,[1,-1],-0.25)).witness}}
export {normal,compare,sweep,selftest};
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){try{const [cmd,id]=process.argv.slice(2);if(!['--selftest','--sweep'].includes(cmd))throw Error('use --selftest or --sweep SKILL');console.log(JSON.stringify(cmd==='--selftest'?selftest():sweep(id),null,2))}catch(e){console.error(e.message);process.exitCode=1}}
