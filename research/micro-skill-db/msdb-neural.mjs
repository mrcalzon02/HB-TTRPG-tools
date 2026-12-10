/** MSDB v0.3: typed scalar neural configuration registry and composition evaluator.
 * Every result is differentially checked against a trusted reference implementation.
 * Hand-authored circuits, not learned weights. Exact on admitted bounded inputs in binary64.
 * Scalar integer and boolean ports only. Interval analysis is conservative, ignores correlation,
 * and proves range compatibility, not semantics for arbitrary edited configurations.
 * Runtime checks required for all results, even when ranges are proved.
 * No network access, arbitrary code evaluation, or untrusted model loading.
 * CLI: node research/micro-skill-db/msdb-neural.mjs --selftest
 *      node research/micro-skill-db/msdb-neural.mjs --list [query]
 */
import {pathToFileURL} from 'node:url';
const int={"type":"integer","shape":[],"encoding":"scalar","min":-1000000,"max":1000000};
const bool={"type":"boolean","shape":[],"encoding":"bit"};
const registry={
  "math.add@1": {
    "inputs": [
      {
        "type": "integer",
        "shape": [],
        "encoding": "scalar",
        "min": -1000000,
        "max": 1000000
      },
      {
        "type": "integer",
        "shape": [],
        "encoding": "scalar",
        "min": -1000000,
        "max": 1000000
      }
    ],
    "output": {
      "type": "integer",
      "shape": [],
      "encoding": "scalar",
      "min": -1000000,
      "max": 1000000
    },
    "formula": "a+b",
    "topology": [
      {
        "weights": [
          [
            1,
            1
          ]
        ],
        "bias": [
          0
        ],
        "activation": "identity"
      }
    ],
    "proof": "Affine sum."
  },
  "math.sub@1": {
    "inputs": [
      {
        "type": "integer",
        "shape": [],
        "encoding": "scalar",
        "min": -1000000,
        "max": 1000000
      },
      {
        "type": "integer",
        "shape": [],
        "encoding": "scalar",
        "min": -1000000,
        "max": 1000000
      }
    ],
    "output": {
      "type": "integer",
      "shape": [],
      "encoding": "scalar",
      "min": -1000000,
      "max": 1000000
    },
    "formula": "a-b",
    "topology": [
      {
        "weights": [
          [
            1,
            -1
          ]
        ],
        "bias": [
          0
        ],
        "activation": "identity"
      }
    ],
    "proof": "Affine difference."
  },
  "math.neg@1": {
    "inputs": [
      {
        "type": "integer",
        "shape": [],
        "encoding": "scalar",
        "min": -1000000,
        "max": 1000000
      }
    ],
    "output": {
      "type": "integer",
      "shape": [],
      "encoding": "scalar",
      "min": -1000000,
      "max": 1000000
    },
    "formula": "-a",
    "topology": [
      {
        "weights": [
          [
            -1
          ]
        ],
        "bias": [
          0
        ],
        "activation": "identity"
      }
    ],
    "proof": "Additive inverse."
  },
  "math.mul@1": {
    "inputs": [
      {
        "type": "integer",
        "shape": [],
        "encoding": "scalar",
        "min": -1000000,
        "max": 1000000
      },
      {
        "type": "integer",
        "shape": [],
        "encoding": "scalar",
        "min": -1000000,
        "max": 1000000
      }
    ],
    "output": {
      "type": "integer",
      "shape": [],
      "encoding": "scalar",
      "min": -1000000,
      "max": 1000000
    },
    "formula": "a*b",
    "topology": [
      {
        "weights": [
          [
            1,
            1
          ],
          [
            1,
            -1
          ]
        ],
        "bias": [
          0,
          0
        ],
        "activation": "square"
      },
      {
        "weights": [
          [
            0.25,
            -0.25
          ]
        ],
        "bias": [
          0
        ],
        "activation": "identity"
      }
    ],
    "proof": "((a+b)^2-(a-b)^2)/4; integer inputs bounded by 1e6 keep every intermediate exactly representable in binary64."
  },
  "logic.ge@1": {
    "inputs": [
      {
        "type": "integer",
        "shape": [],
        "encoding": "scalar",
        "min": -1000000,
        "max": 1000000
      },
      {
        "type": "integer",
        "shape": [],
        "encoding": "scalar",
        "min": -1000000,
        "max": 1000000
      }
    ],
    "output": {
      "type": "boolean",
      "shape": [],
      "encoding": "bit"
    },
    "formula": "a>=b",
    "topology": [
      {
        "weights": [
          [
            1,
            -1
          ]
        ],
        "bias": [
          0
        ],
        "activation": "step_ge_zero"
      }
    ],
    "proof": "Difference nonnegative iff a>=b."
  },
  "logic.not@1": {
    "inputs": [
      {
        "type": "boolean",
        "shape": [],
        "encoding": "bit"
      }
    ],
    "output": {
      "type": "boolean",
      "shape": [],
      "encoding": "bit"
    },
    "formula": "not a",
    "topology": [
      {
        "weights": [
          [
            -1
          ]
        ],
        "bias": [
          1
        ],
        "activation": "identity"
      }
    ],
    "proof": "1 minus a bit."
  },
  "logic.and@1": {
    "inputs": [
      {
        "type": "boolean",
        "shape": [],
        "encoding": "bit"
      },
      {
        "type": "boolean",
        "shape": [],
        "encoding": "bit"
      }
    ],
    "output": {
      "type": "boolean",
      "shape": [],
      "encoding": "bit"
    },
    "formula": "a and b",
    "topology": [
      {
        "weights": [
          [
            1,
            1
          ]
        ],
        "bias": [
          -2
        ],
        "activation": "step_ge_zero"
      }
    ],
    "proof": "Sum of two bits is at least two iff both true."
  }
};
function assert(ok,msg){if(!ok)throw Error(msg)}

function validPort(p){assert(p&&Array.isArray(p.shape)&&p.shape.length===0,"only scalar ports supported");if(p.type==="integer"){assert(p.encoding==="scalar"&&Number.isSafeInteger(p.min)&&Number.isSafeInteger(p.max)&&p.min<=p.max&&p.min>=-1000000&&p.max<=1000000,"invalid integer port")}else assert(p.type==="boolean"&&p.encoding==="bit","invalid boolean port");return p}

function valueIn(p,v){validPort(p);return p.type==="boolean"?typeof v==="boolean":Number.isSafeInteger(v)&&v>=p.min&&v<=p.max}

function normalize(v){return v===0?0:v}

function getSkill(id,reg=registry){assert(typeof id==="string"&&Object.hasOwn(reg,id),"unknown skill "+id);return reg[id]}

function validateConfig(s){assert(s&&Array.isArray(s.inputs)&&s.inputs.length>=1&&s.inputs.length<=16,"bad inputs");s.inputs.forEach(validPort);validPort(s.output);assert(Array.isArray(s.topology)&&s.topology.length>=1&&s.topology.length<=16,"bad topology");let width=s.inputs.length;for(const l of s.topology){assert(["identity","square","step_ge_zero"].includes(l.activation),"unsupported activation");assert(Array.isArray(l.weights)&&l.weights.length>=1&&l.weights.length<=64&&Array.isArray(l.bias)&&l.bias.length===l.weights.length,"bad layer dimensions");for(const row of l.weights)assert(Array.isArray(row)&&row.length===width&&row.every(Number.isFinite),"bad weight dimensions or value");assert(l.bias.every(Number.isFinite),"bad bias");width=l.weights.length}assert(width===1,"scalar output requires one final unit");return s}

function oracle(id,args){const [a,b]=args;switch(id){case "math.add@1":return normalize(a+b);case "math.sub@1":return normalize(a-b);case "math.neg@1":return normalize(-a);case "math.mul@1":return normalize(a*b);case "logic.ge@1":return a>=b;case "logic.not@1":return !a;case "logic.and@1":return a&&b;default:throw Error("no reference oracle")}}

function evaluate(id,args,reg=registry){const s=validateConfig(getSkill(id,reg));assert(Array.isArray(args)&&args.length===s.inputs.length&&args.every((v,i)=>valueIn(s.inputs[i],v)),"input contract violation");const expected=oracle(id,args);assert(valueIn(s.output,expected),"reference output outside contract");let x=args.map(Number);const layers=[];for(const l of s.topology){x=l.weights.map((row,j)=>{const z=row.reduce((sum,w,i)=>sum+w*x[i],l.bias[j]);assert(Number.isFinite(z),"nonfinite intermediate");const y=l.activation==="square"?z*z:l.activation==="step_ge_zero"?Number(z>=0):z;assert(Number.isFinite(y),"nonfinite activation");return normalize(y)});layers.push([...x])}const raw=x[0];if(s.output.type==="boolean")assert(raw===0||raw===1,"non-bit neural output");const result=s.output.type==="boolean"?Boolean(raw):normalize(raw);assert(valueIn(s.output,result)&&result===expected,"differential mismatch");return {skill:id,result,oracle:expected,layers,implementation:"hand-authored-verified",parameterCount:s.topology.reduce((n,l)=>n+l.bias.length+l.weights.reduce((a,r)=>a+r.length,0),0)}}

function compatible(from,to){validPort(from);validPort(to);if(from.type!==to.type||from.encoding!==to.encoding)return "incompatible";if(from.type==="boolean")return "proved";if(from.max<to.min||from.min>to.max)return "incompatible";return from.min>=to.min&&from.max<=to.max?"proved":"guarded"}

function infer(id,a){if(id.startsWith("logic."))return {...bool};const [x,y]=a;let lo,hi;switch(id){case "math.add@1":lo=x.min+y.min;hi=x.max+y.max;break;case "math.sub@1":lo=x.min-y.max;hi=x.max-y.min;break;case "math.neg@1":lo=-x.max;hi=-x.min;break;case "math.mul@1":{const t=[x.min*y.min,x.min*y.max,x.max*y.min,x.max*y.max];lo=Math.min(...t);hi=Math.max(...t);break}default:throw Error("missing range rule")}return {...int,min:normalize(lo),max:normalize(hi)}}

function inspectGraph(graph,{allowGuards=false,reg=registry}={}){assert(graph&&Array.isArray(graph.inputs)&&graph.inputs.length<=64&&Array.isArray(graph.nodes)&&graph.nodes.length<=128,"graph budget");const ports=new Map(),names=new Set(),diagnostics=[];graph.inputs.forEach((p,i)=>ports.set("in:"+i,validPort(p)));for(const n of graph.nodes){assert(n&&typeof n.id==="string"&&/^[a-zA-Z0-9_-]{1,64}$/.test(n.id)&&!names.has(n.id),"invalid or duplicate node");names.add(n.id);const s=validateConfig(getSkill(n.skill,reg));assert(Array.isArray(n.args)&&n.args.length===s.inputs.length,"node arity");const inputPorts=n.args.map((r,i)=>{assert(ports.has(r),"missing or forward reference "+r);const p=ports.get(r);const c=compatible(p,s.inputs[i]);assert(c!=="incompatible","incompatible port "+r+" -> "+n.id);if(c==="guarded"){assert(allowGuards,"input needs guard");diagnostics.push({node:n.id,kind:"input-range-guard",port:i});return {...p,min:Math.max(p.min,s.inputs[i].min),max:Math.min(p.max,s.inputs[i].max)}}return p});let out=infer(n.skill,inputPorts);if(out.type==="integer"){assert(out.max>=s.output.min&&out.min<=s.output.max,"output range disjoint");if(out.min<s.output.min||out.max>s.output.max){assert(allowGuards,"output needs guard at "+n.id);diagnostics.push({node:n.id,kind:"output-range-guard",inferred:[out.min,out.max]});out={...out,min:Math.max(out.min,s.output.min),max:Math.min(out.max,s.output.max)}}}assert(out.type===s.output.type,"output type mismatch");ports.set("node:"+n.id,out)}assert(typeof graph.output==="string"&&ports.has(graph.output),"missing graph output");return {status:diagnostics.length?"guarded":"proved-range",diagnostics,output:ports.get(graph.output),nodeCount:graph.nodes.length}}

function runGraph(graph,args,options={}){const preview=inspectGraph(graph,options);assert(Array.isArray(args)&&args.length===graph.inputs.length&&args.every((a,i)=>valueIn(graph.inputs[i],a)),"graph input contract");const values=new Map(args.map((v,i)=>["in:"+i,v]));const trace=[];for(const n of graph.nodes){const receipt=evaluate(n.skill,n.args.map(r=>values.get(r)),options.reg||registry);values.set("node:"+n.id,receipt.result);trace.push({node:n.id,...receipt})}return {result:values.get(graph.output),preview,trace}}

function discover(query=""){const q=String(query).toLowerCase();return Object.entries(registry).map(([id,s])=>({id,formula:s.formula,inputs:s.inputs,output:s.output,construction:"hand-authored",activations:s.topology.map(l=>l.activation),parameters:s.topology.reduce((n,l)=>n+l.bias.length+l.weights.reduce((a,r)=>a+r.length,0),0),proof:s.proof,verification:"runtime-differential-oracle"})).filter(s=>JSON.stringify(s).toLowerCase().includes(q))}

function selftest(){let checks=0;function eq(a,b){assert(a===b,"expected "+b+" got "+a);checks++}function rejects(fn){let failed=false;try{fn()}catch{failed=true}eq(failed,true)}for(let a=-25;a<=25;a++)for(let b=-25;b<=25;b++){for(const id of ["math.add@1","math.sub@1","math.mul@1","logic.ge@1"])eq(evaluate(id,[a,b]).result,oracle(id,[a,b]));eq(evaluate("math.neg@1",[a]).result,oracle("math.neg@1",[a]))}for(const a of [true,false]){eq(evaluate("logic.not@1",[a]).result,!a);for(const b of [true,false])eq(evaluate("logic.and@1",[a,b]).result,a&&b)}for(const [a,b] of [[1000000,1],[-1000000,1],[1000,1000],[-1000,1000],[1000000,0],[999999,-1]])eq(evaluate("math.mul@1",[a,b]).result,a*b);const p={...int,min:-10,max:10};const graph={inputs:[p,p,p],nodes:[{id:"product",skill:"math.mul@1",args:["in:0","in:1"]},{id:"sum",skill:"math.add@1",args:["node:product","in:2"]},{id:"check",skill:"logic.ge@1",args:["node:sum","in:0"]},{id:"invert",skill:"logic.not@1",args:["node:check"]}],output:"node:invert"};eq(inspectGraph(graph).status,"proved-range");for(let a=-10;a<=10;a++)for(let b=-10;b<=10;b++)for(let c=-10;c<=10;c++)eq(runGraph(graph,[a,b,c]).result,!(a*b+c>=a));const wide={inputs:[int,int],nodes:[{id:"p",skill:"math.mul@1",args:["in:0","in:1"]}],output:"node:p"};rejects(()=>inspectGraph(wide));eq(inspectGraph(wide,{allowGuards:true}).status,"guarded");eq(runGraph(wide,[1000,1000],{allowGuards:true}).result,1000000);rejects(()=>runGraph(wide,[1000,1001],{allowGuards:true}));rejects(()=>runGraph(graph,[11,1,1]));rejects(()=>inspectGraph({...graph,nodes:[{id:"bad",skill:"math.add@1",args:["in:0","node:future"]}]}));rejects(()=>inspectGraph({inputs:[bool,int],nodes:[{id:"bad",skill:"math.add@1",args:["in:0","in:1"]}],output:"node:bad"}));const corrupt={...registry,"math.mul@1":{...registry["math.mul@1"],topology:[registry["math.mul@1"].topology[0],{weights:[[0.5,-0.25]],bias:[0],activation:"identity"}]}};rejects(()=>evaluate("math.mul@1",[2,3],corrupt));rejects(()=>evaluate("math.add@1",[1000000,1]));rejects(()=>evaluate("logic.not@1",[1]));eq(discover().length,7);eq(discover("square").length,1);return {checks,example:runGraph(graph,[3,4,2]),guardedExample:inspectGraph(wide,{allowGuards:true})}}
export {registry,validateConfig,evaluate,compatible,inspectGraph,runGraph,discover,selftest};
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){try{const [cmd,q]=process.argv.slice(2);if(cmd!=='--selftest'&&cmd!=='--list')throw Error('use --selftest or --list');console.log(JSON.stringify(cmd==='--selftest'?selftest():discover(q||''),null,2))}catch(e){console.error(e.message);process.exitCode=1}}
