/** MSDB v0.4 — Structural equivalence and sensitivity.
 * Exact rational polynomial normal form for identity and square activations.
 * Algebraic equivalence is NOT proof of floating-point equivalence or equal intermediate guards.
 * Threshold networks deliberately excluded from polynomial analysis.
 * Mutations are bounded, deterministic counterexample searches, not proof of redundancy.
 * Affine fusion accepts only range-proven integer DAGs; retains original runtime oracle.
 * Run: node research/micro-skill-db/msdb-structure.mjs --selftest
 *      node research/micro-skill-db/msdb-structure.mjs --sensitivity math.mul@1
 */
import {pathToFileURL} from 'node:url';
import {registry,validateConfig,evaluate,inspectGraph,runGraph} from './msdb-neural.mjs';
function check(ok,msg){if(!ok)throw Error(msg)}

function gcd(a,b){a=a<0n?-a:a;b=b<0n?-b:b;while(b){[a,b]=[b,a%b]}return a||1n}

function rat(n,d=1n){check(d!==0n,"zero denominator");if(d<0n){n=-n;d=-d}const g=gcd(n,d);return [n/g,d/g]}

function plus(a,b){return rat(a[0]*b[1]+b[0]*a[1],a[1]*b[1])}

function times(a,b){return rat(a[0]*b[0],a[1]*b[1])}

function fromNumber(n){check(Number.isFinite(n)&&Math.abs(n)<=1000000,"coefficient budget");for(let k=0;k<=16;k++){const scale=2**k;if(Number.isSafeInteger(n*scale))return rat(BigInt(n*scale),BigInt(scale))}throw Error("coefficient not within supported dyadic grid")}

function put(p,key,r){if(r[0]===0n)return;const v=plus(p.get(key)||[0n,1n],r);if(v[0]===0n)p.delete(key);else p.set(key,v);check(p.size<=1024,"polynomial term budget")}

function constant(n,arity){const p=new Map();put(p,Array(arity).fill(0).join(","),fromNumber(n));return p}

function variable(i,arity){const powers=Array(arity).fill(0);powers[i]=1;return new Map([[powers.join(","),[1n,1n]]])}

function addScaled(dst,src,k){for(const [key,r] of src)put(dst,key,times(r,k));return dst}

function multiply(a,b){check(a.size*b.size<=65536,"polynomial work budget");const p=new Map();for(const [ka,va] of a)for(const [kb,vb] of b){const aa=ka.split(",").map(Number),bb=kb.split(",").map(Number),ex=aa.map((x,i)=>x+bb[i]);check(ex.reduce((s,x)=>s+x,0)<=8,"polynomial degree budget");put(p,ex.join(","),times(va,vb))}return p}

function polynomial(config){validateConfig(config);const arity=config.inputs.length;check(arity<=8,"symbolic arity budget");let x=Array.from({length:arity},(_,i)=>variable(i,arity));for(const l of config.topology){check(l.activation!=="step_ge_zero","threshold requires separate equivalence analysis");x=l.weights.map((row,j)=>{const p=constant(l.bias[j],arity);row.forEach((w,i)=>addScaled(p,x[i],fromNumber(w)));return l.activation==="square"?multiply(p,p):p})}return x[0]}

function canonical(p){return [...p].sort(([a],[b])=>a.localeCompare(b)).map(([powers,[n,d]])=>({powers:powers.split(",").map(Number),coefficient:n.toString()+"/"+d.toString()}))}

function portSignature(p){return [p.type,p.encoding,...p.shape,p.min??null,p.max??null]}

function equivalence(a,b){validateConfig(a);validateConfig(b);const contract=JSON.stringify([a.inputs.map(portSignature),portSignature(a.output)])===JSON.stringify([b.inputs.map(portSignature),portSignature(b.output)]);if(!contract)return {status:"contract-mismatch"};try{const left=canonical(polynomial(a)),right=canonical(polynomial(b));return {status:JSON.stringify(left)===JSON.stringify(right)?"algebraically-equivalent":"different-polynomial",left,right,numericalGuarantee:false}}catch(e){return {status:"unsupported-symbolic",reason:e.message}}}

function parameterLocations(config){const out=[];config.topology.forEach((l,k)=>{l.weights.forEach((row,j)=>row.forEach((v,i)=>out.push({layer:k,row:j,column:i,value:v})));l.bias.forEach((v,j)=>out.push({layer:k,row:j,column:null,value:v}))});return out}

function mutationSweep(id,{radius=4,delta=0.25,maxCases=4096}={}){check(Number.isInteger(radius)&&radius>=1&&radius<=16&&Number.isFinite(delta)&&delta!==0&&Math.abs(delta)<=1&&Number.isInteger(maxCases)&&maxCases>=1&&maxCases<=4096,"mutation budget");check(Object.hasOwn(registry,id),"unknown skill");const s=registry[id],cases=[];function visit(args){if(args.length===s.inputs.length){check(cases.length<maxCases,"case budget");try{const r=evaluate(id,args);cases.push({args,result:r.result})}catch{}return}const p=s.inputs[args.length],vals=p.type==="boolean"?[false,true]:Array.from({length:radius*2+1},(_,i)=>i-radius).filter(v=>v>=p.min&&v<=p.max);for(const v of vals)visit([...args,v])}visit([]);check(cases.length>0,"no admitted cases");const reports=[];for(const loc of parameterLocations(s)){const candidate=JSON.parse(JSON.stringify(s));const l=candidate.topology[loc.layer];if(loc.column===null)l.bias[loc.row]+=delta;else l.weights[loc.row][loc.column]+=delta;let failures=0,first=null;const reg={...registry,[id]:candidate};for(const sample of cases){try{evaluate(id,sample.args,reg)}catch(e){failures++;if(!first)first={args:sample.args,expected:sample.result,reason:e.message}}}reports.push({...loc,delta,cases:cases.length,failures,first,classification:failures?"counterexample-found":"no-counterexample-in-sample"})}return {id,radius,delta,cases:cases.length,reports}}

function fuseAffine(graph){const preview=inspectGraph(graph);check(preview.status==="proved-range","graph requires guards");check(graph.inputs.length>=1&&graph.inputs.length<=8&&graph.inputs.every(p=>p.type==="integer"),"integer affine inputs required");const n=graph.inputs.length,states=new Map();graph.inputs.forEach((_,i)=>states.set("in:"+i,{weights:Array.from({length:n},(_,j)=>Number(i===j)),bias:0}));let originalParameters=0;for(const node of graph.nodes){const s=registry[node.skill];check(s.output.type==="integer"&&s.inputs.every(p=>p.type==="integer")&&s.topology.length===1&&s.topology[0].activation==="identity","non-affine node "+node.id);const l=s.topology[0],row=l.weights[0];check(row.every(Number.isSafeInteger)&&Number.isSafeInteger(l.bias[0]),"noninteger affine coefficients");originalParameters+=row.length+1;const result={weights:Array(n).fill(0),bias:l.bias[0]};node.args.forEach((r,i)=>{const p=states.get(r);check(p,"missing affine dependency");result.bias+=row[i]*p.bias;for(let j=0;j<n;j++)result.weights[j]+=row[i]*p.weights[j]});check([...result.weights,result.bias].every(v=>Number.isSafeInteger(v)&&Math.abs(v)<=1000000),"fused coefficient budget");states.set("node:"+node.id,result)}const f=states.get(graph.output);check(f,"missing output");const magnitude=f.weights.reduce((sum,w,i)=>sum+Math.abs(w)*Math.max(Math.abs(graph.inputs[i].min),Math.abs(graph.inputs[i].max)),Math.abs(f.bias));check(Number.isSafeInteger(magnitude)&&magnitude<=Number.MAX_SAFE_INTEGER,"fused numerical budget");return {schema:"msdb.affine-fusion@1",graph:JSON.parse(JSON.stringify(graph)),weights:f.weights,bias:f.bias,originalParameters,fusedParameters:n+1,nonzeroWeights:f.weights.filter(w=>w!==0).length,rangeStatus:preview.status,proof:"integer affine substitution; original range proof preserved; runtime reference retained"}}

function runFused(receipt,args){const expected=fuseAffine(receipt.graph);check(JSON.stringify(receipt)===JSON.stringify(expected),"fusion receipt mismatch");const original=runGraph(receipt.graph,args);const y=receipt.weights.reduce((sum,w,i)=>sum+w*args[i],receipt.bias);check(Number.isSafeInteger(y)&&y===original.result,"fused differential mismatch");return {result:y===0?0:y,original:original.result}}

function selftest(){let checks=0;function eq(a,b){check(a===b,"expected "+b+" got "+a);checks++}function rejects(fn){let bad=false;try{fn()}catch{bad=true}eq(bad,true)}const mul=registry["math.mul@1"];const swapped=JSON.parse(JSON.stringify(mul));swapped.topology[0].weights.reverse();swapped.topology[1].weights[0].reverse();eq(equivalence(mul,swapped).status,"algebraically-equivalent");const corrupt=JSON.parse(JSON.stringify(mul));corrupt.topology[1].weights[0][0]=0.5;eq(equivalence(mul,corrupt).status,"different-polynomial");eq(equivalence(mul,registry["logic.and@1"]).status,"contract-mismatch");eq(equivalence(registry["logic.ge@1"],registry["logic.ge@1"]).status,"unsupported-symbolic");const p={...mul.inputs[0],min:-10,max:10};const graph={inputs:[p,p,p],nodes:[{id:"sum",skill:"math.add@1",args:["in:0","in:1"]},{id:"difference",skill:"math.sub@1",args:["node:sum","in:2"]},{id:"cancel",skill:"math.sub@1",args:["node:difference","in:1"]}],output:"node:cancel"};const f=fuseAffine(graph);eq(f.weights.join(","),"1,0,-1");eq(f.originalParameters,9);eq(f.fusedParameters,4);for(let a=-10;a<=10;a++)for(let b=-10;b<=10;b++)for(let c=-10;c<=10;c++)eq(runFused(f,[a,b,c]).result,a-c);rejects(()=>runFused({...f,weights:[1,1,-1]},[1,2,3]));rejects(()=>runFused(f,[11,0,0]));rejects(()=>fuseAffine({...graph,nodes:[{id:"mul",skill:"math.mul@1",args:["in:0","in:1"]}],output:"node:mul"}));const sweep=mutationSweep("math.mul@1");eq(sweep.reports.length,9);eq(sweep.cases,81);eq(sweep.reports.every(r=>r.failures>0),true);const logic=mutationSweep("logic.ge@1");eq(logic.reports.some(r=>r.failures===0),true);return {checks,fusion:f,multiplicationSensitivity:sweep.reports.map(r=>({layer:r.layer,row:r.row,column:r.column,failures:r.failures,cases:r.cases,first:r.first})),thresholdSensitivity:logic.reports.map(r=>({column:r.column,failures:r.failures,cases:r.cases}))}}
export {equivalence,mutationSweep,fuseAffine,runFused,selftest};
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){try{const [cmd,id]=process.argv.slice(2);if(cmd!=='--selftest'&&cmd!=='--sensitivity')throw Error('use --selftest or --sensitivity SKILL');console.log(JSON.stringify(cmd==='--selftest'?selftest():mutationSweep(id),null,2))}catch(e){console.error(e.message);process.exitCode=1}}
