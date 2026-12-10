/** MSDB precedence and inspection pilot v0.2. No eval; integer-only grammar.
 * Conventional precedence and left/right associativity; implicit multiplication
 * intentionally shares explicit multiplication precedence (8/2(2+2) = 16).
 * Negative exponents, nonintegral quotients, 0^0 and out-of-range intermediates rejected.
 * The compiler emits a bounded, serializable plan; execute recompiles to reject mutation.
 * Run: node research/micro-skill-db/msdb-precedence.mjs --selftest
 *      node research/micro-skill-db/msdb-precedence.mjs --list
 *      node research/micro-skill-db/msdb-precedence.mjs --plan '2+3(4^2-1)'
 *      node research/micro-skill-db/msdb-precedence.mjs --run '2+3(4^2-1)'
 * The parser is a sequencing skill; multiplication/division/power are exact fallbacks.
 * This is a static trusted registry, not a secure third-party skill execution sandbox.
 */
import { pathToFileURL } from 'node:url';
const catalog={
  "+": {
    "skill": "math.add@1",
    "arity": 2,
    "precedence": 10,
    "associativity": "left",
    "affine": true
  },
  "-": {
    "skill": "math.sub@1",
    "arity": 2,
    "precedence": 10,
    "associativity": "left",
    "affine": true
  },
  "*": {
    "skill": "math.mul@1",
    "arity": 2,
    "precedence": 20,
    "associativity": "left",
    "affine": false
  },
  "/": {
    "skill": "math.div_exact@1",
    "arity": 2,
    "precedence": 20,
    "associativity": "left",
    "affine": false
  },
  "^": {
    "skill": "math.pow_integer@1",
    "arity": 2,
    "precedence": 40,
    "associativity": "right",
    "affine": false
  },
  "neg": {
    "skill": "math.neg@1",
    "arity": 1,
    "precedence": 30,
    "associativity": "prefix",
    "affine": true
  }
};
const limits={"source":1024,"tokens":256,"depth":48,"nodes":128,"magnitude":1000000,"exponent":20};
function bounded(n){if(!Number.isSafeInteger(n)||Math.abs(n)>limits.magnitude)throw Error("bounded integer range");return n===0?0:n}

function tokenize(source){if(typeof source!=="string"||source.length>limits.source)throw Error("source budget");const out=[];let p=0;while(p<source.length){const c=source[p];if(/\s/.test(c)){p++;continue}if(/[0-9]/.test(c)){const start=p;while(p<source.length&&/[0-9]/.test(source[p]))p++;out.push({type:"number",value:bounded(Number(source.slice(start,p))),pos:start});}else if("+-*/^()".includes(c)){out.push({type:c,pos:p++})}else throw Error("unexpected character at "+p);if(out.length>limits.tokens)throw Error("token budget")}const expanded=[];for(const t of out){const prev=expanded[expanded.length-1];if(prev&&((prev.type==="number"&&t.type==="(")||(prev.type===")"&&["number","("].includes(t.type))))expanded.push({type:"*",pos:t.pos,implicit:true});expanded.push(t);if(expanded.length>limits.tokens)throw Error("expanded token budget")}expanded.push({type:"eof",pos:source.length});return expanded}

function compile(source){const t=tokenize(source);let i=0;const nodes=[];function add(node){if(nodes.length>=limits.nodes)throw Error("node budget");const id="n"+nodes.length;nodes.push({id,...node});return id}function expression(min=0,depth=0){if(depth>limits.depth)throw Error("parse depth budget");const first=t[i++];let left;if(first.type==="number")left=add({kind:"literal",value:first.value});else if(first.type==="("){left=expression(0,depth+1);if(t[i]?.type!==")")throw Error("missing closing parenthesis");i++}else if(first.type==="-"||first.type==="+"){left=expression(30,depth+1);if(first.type==="-")left=add({kind:"operation",skill:catalog.neg.skill,args:[left]})}else throw Error("expected operand at "+first.pos);while(true){const op=t[i];const meta=catalog[op.type];if(!meta||meta.arity!==2||meta.precedence<min)break;i++;const right=expression(meta.precedence+(meta.associativity==="left"?1:0),depth+1);left=add({kind:"operation",skill:meta.skill,args:[left,right],implicit:!!op.implicit})}return left}const output=expression();if(t[i]?.type!=="eof")throw Error("unexpected trailing token at "+t[i]?.pos);return {schema:"msdb.expression-plan@1",source,domain:"bounded-integer",grammar:"explicit-and-implicit-product-equal-precedence@1",nodes,output}}

function exact(skill,args){const [a,b]=args;switch(skill){case "math.add@1":return bounded(a+b);case "math.sub@1":return bounded(a-b);case "math.mul@1":return bounded(a*b);case "math.neg@1":return bounded(-a);case "math.div_exact@1":if(b===0||a%b!==0)throw Error("division requires nonzero divisor and integral quotient");return bounded(a/b);case "math.pow_integer@1":if(b<0||b>limits.exponent||(a===0&&b===0))throw Error("unsupported exponent");return bounded(a**b);default:throw Error("unknown skill")}}

function discover(query=""){const q=String(query).toLowerCase();return Object.entries(catalog).map(([operator,m])=>({operator,...m,domain:"bounded-integer",implementations:m.affine?["exact","affine-verified"]:["exact"]})).filter(x=>JSON.stringify(x).toLowerCase().includes(q))}

function inspect(plan,mode="prefer-affine"){if(!["exact","prefer-affine","affine-only"].includes(mode))throw Error("unknown implementation mode");const canonical=compile(plan.source);if(JSON.stringify(canonical)!==JSON.stringify(plan))throw Error("plan mismatch: recompile source");const operations=plan.nodes.filter(n=>n.kind==="operation").map(n=>{const meta=Object.values(catalog).find(x=>x.skill===n.skill);return {id:n.id,skill:n.skill,dependencies:n.args,implementation:mode!=="exact"&&meta.affine?"affine-verified":mode==="affine-only"?"unavailable":"exact",fallback:mode==="prefer-affine"&&!meta.affine}});return {mode,output:plan.output,operationCount:operations.length,executable:operations.every(x=>x.implementation!=="unavailable"),operations}}

function executePlan(plan,mode="prefer-affine",pilotExecute=null){const preview=inspect(plan,mode);if(!preview.executable)throw Error("no affine implementation for one or more operations");const results=new Map(),trace=[];for(const n of plan.nodes){if(n.kind==="literal"){results.set(n.id,n.value);continue}const p=preview.operations.find(o=>o.id===n.id);const args=n.args.map(id=>results.get(id));const oracle=exact(n.skill,args);let result=oracle;let backend="local-exact";if(p.implementation==="affine-verified"){if(!pilotExecute)throw Error("affine backend required");const receipt=pilotExecute(n.skill,args,"affine-only");if(!receipt.trace?.some(t=>t.skill===n.skill&&t.implementation==="affine-verified"))throw Error("missing affine receipt");result=bounded(receipt.result);if(result!==oracle)throw Error("affine oracle mismatch");backend="pilot-affine"}results.set(n.id,result);trace.push({...p,inputs:args,result,backend})}return {result:results.get(plan.output),trace}}

function selftest(){let checks=0;const eq=(a,b)=>{if(a!==b)throw Error("expected "+b+" got "+a);checks++};function rejects(fn){let failed=false;try{fn()}catch{failed=true}eq(failed,true)}const fakePilot=(skill,args)=>({result:skill==="math.neg@1"?-args[0]:args[0]+(skill==="math.sub@1"?-1:1)*args[1],trace:[{skill,implementation:"affine-verified"}]});const cases=[["2+3(4^2-1)",47],["8/4*2",4],["8-3+1",6],["2^3^2",512],["-2^2",-4],["(-2)^2",4],["2(3)(4)",24],["(2)3",6],["8/2(2+2)",16],["1--2",3],["3*-2",-6],["0",0],["-0",0],[" 4 + 2 ",6],["2^+3",8]];for(const [s,v] of cases){eq(executePlan(compile(s),"exact").result,v);eq(executePlan(compile(s),"prefer-affine",fakePilot).result,v)}for(let a=-5;a<=5;a++)for(let b=-5;b<=5;b++)for(let c=-5;c<=5;c++){const s=`(${a})+(${b})*(${c})`;eq(executePlan(compile(s),"exact").result,a+b*c);eq(executePlan(compile(s),"prefer-affine",fakePilot).result,a+b*c)}for(const s of ["","2 3","(2+3","2+","1.5","2**3","3/2","1/0","0^0","2^-2","2^21","1000000+1","1;2","a+1","(".repeat(60)+"1"+")".repeat(60),"1+".repeat(130)+"1"])rejects(()=>executePlan(compile(s),"exact"));eq(inspect(compile("2+3*4"),"affine-only").executable,false);eq(inspect(compile("2+3*4")).operations.filter(o=>o.fallback).length,1);eq(executePlan(compile("2+3-4"),"affine-only",fakePilot).result,1);rejects(()=>executePlan(compile("2+3")));rejects(()=>executePlan(compile("2+3"),"affine-only",()=>({result:5,trace:[]})));rejects(()=>executePlan(compile("2+3"),"affine-only",()=>({result:6,trace:[{skill:"math.add@1",implementation:"affine-verified"}]})));const mutated=compile("2+3");mutated.nodes[0].value=99;rejects(()=>executePlan(mutated,"exact"));eq(discover("math.add@1").length,1);eq(discover().length,6);return {checks,example:executePlan(compile("2+3(4^2-1)"),"exact"),note:"Affine adapter tests use a test double; CLI integration invokes actual pilot."}}
export { catalog, limits, compile, discover, inspect, executePlan, selftest };
if(process.argv[1] && import.meta.url===pathToFileURL(process.argv[1]).href){try{const [cmd,expr]=process.argv.slice(2);let out;if(cmd==='--selftest'){const base=await import('./msdb-pilot.mjs');const tests=selftest();const actual=executePlan(compile('2+3(4^2-1)'), 'prefer-affine',base.execute);if(actual.result!==47||actual.trace.filter(x=>x.backend==='pilot-affine').length!==2)throw Error('pilot integration mismatch');out={...tests,actualPilotIntegration:actual};}else if(cmd==='--list')out=discover(expr||'');else if(cmd==='--plan'){const plan=compile(expr);out={plan,preview:inspect(plan)};}else if(cmd==='--run'){const base=await import('./msdb-pilot.mjs');out=executePlan(compile(expr),'prefer-affine',base.execute);}else throw Error('use --selftest, --list, --plan or --run');console.log(JSON.stringify(out,null,2));}catch(e){console.error(e.message);process.exitCode=1;}}
