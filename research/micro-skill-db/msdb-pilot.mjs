/** MSDB pilot v0.1 — Ars Minima
 * Skills expose versioned behavioral contracts and independent implementations.
 * Macro skills are ordered DAGs with explicit dependencies; a macro can invoke another macro.
 * Domain: integers with magnitude <= 1,000,000 at every boundary. Not general arithmetic.
 * Affine circuits are hand-authored identity-activation neural equivalents, not trained models.
 * The exact oracle is deliberately run on every affine call; no speed claim.
 * The registry is trusted, static experimental data, not an untrusted plugin sandbox.
 * Run: node research/micro-skill-db/msdb-pilot.mjs
 * Next: typed ports, grammar/precedence and associativity parsing (not implemented here),
 * rational/real domains, skill provenance, signed policy enforcement, learned alternatives,
 * latent adapters, resource budgets, and cross-model equivalence testing.
 */
import {pathToFileURL} from 'node:url';
const skills = {
  "math.add@1": {
    "arity": 2,
    "kind": "operation",
    "symbolic": "a+b",
    "affine": {
      "weights": [
        1,
        1
      ],
      "bias": 0
    },
    "domain": "bounded-integer",
    "description": "Exact addition; identity activation."
  },
  "math.sub@1": {
    "arity": 2,
    "kind": "operation",
    "symbolic": "a-b",
    "affine": {
      "weights": [
        1,
        -1
      ],
      "bias": 0
    },
    "domain": "bounded-integer",
    "description": "Exact subtraction; identity activation."
  },
  "math.mul@1": {
    "arity": 2,
    "kind": "operation",
    "symbolic": "a*b",
    "domain": "bounded-integer",
    "description": "Exact multiplication; no affine implementation for arbitrary operands."
  },
  "math.neg@1": {
    "arity": 1,
    "kind": "operation",
    "symbolic": "-a",
    "affine": {
      "weights": [
        -1
      ],
      "bias": 0
    },
    "domain": "bounded-integer",
    "description": "Exact additive inverse."
  }
};
const macros = {
  "math.multiply_add@1": {
    "arity": 3,
    "kind": "macro",
    "domain": "bounded-integer",
    "nodes": [
      {
        "id": "product",
        "skill": "math.mul@1",
        "args": [
          {
            "input": 0
          },
          {
            "input": 1
          }
        ]
      },
      {
        "id": "sum",
        "skill": "math.add@1",
        "args": [
          {
            "node": "product"
          },
          {
            "input": 2
          }
        ]
      }
    ],
    "output": "sum"
  },
  "math.layered_example@1": {
    "arity": 4,
    "kind": "macro",
    "domain": "bounded-integer",
    "nodes": [
      {
        "id": "inner",
        "skill": "math.multiply_add@1",
        "args": [
          {
            "input": 0
          },
          {
            "input": 1
          },
          {
            "input": 2
          }
        ]
      },
      {
        "id": "outer",
        "skill": "math.sub@1",
        "args": [
          {
            "node": "inner"
          },
          {
            "input": 3
          }
        ]
      }
    ],
    "output": "outer"
  }
};
function bounded(x){if(typeof x!=="number"||!Number.isSafeInteger(x)||Math.abs(x)>1000000)throw Error("outside bounded integer contract");return x}

function exact(id,a){switch(id){case "math.add@1":return a[0]+a[1];case "math.sub@1":return a[0]-a[1];case "math.mul@1":return a[0]*a[1];case "math.neg@1":return -a[0];default:throw Error("no exact implementation")}}

function validate(id,registry,stack=[]){if(stack.includes(id))throw Error("recursive cycle");const s=registry[id];if(!s||!Number.isInteger(s.arity)||s.arity<0||s.domain!=="bounded-integer")throw Error("invalid skill "+id);if(s.kind==="operation")return;if(s.kind!=="macro"||!Array.isArray(s.nodes))throw Error("invalid macro");const seen=new Set();for(const n of s.nodes){if(typeof n.id!=="string"||seen.has(n.id))throw Error("duplicate node");validate(n.skill,registry,[...stack,id]);if(!Array.isArray(n.args)||n.args.length!==registry[n.skill].arity)throw Error("arity mismatch");for(const r of n.args){if(Object.keys(r).length!==1)throw Error("ambiguous reference");if(Object.hasOwn(r,"input")){if(!Number.isInteger(r.input)||r.input<0||r.input>=s.arity)throw Error("invalid input")}else if(Object.hasOwn(r,"node")){if(!seen.has(r.node))throw Error("forward or missing dependency")}else throw Error("invalid reference")}seen.add(n.id)}if(!seen.has(s.output))throw Error("missing output")}

function execute(id,args,mode="exact",registry={...skills,...macros}){if(!["exact","prefer-affine","affine-only"].includes(mode))throw Error("unknown mode");validate(id,registry);const trace=[];function run(key,a,location){const s=registry[key];if(a.length!==s.arity)throw Error("arity mismatch");a.forEach(bounded);if(s.kind==="macro"){const outputs=new Map();for(const n of s.nodes){const values=n.args.map(r=>Object.hasOwn(r,"input")?a[r.input]:outputs.get(r.node));outputs.set(n.id,run(n.skill,values,location+"/"+n.id))}const result=outputs.get(s.output);trace.push({location,skill:key,implementation:"macro",inputs:a,output:result});return result}const useAffine=mode!=="exact"&&!!s.affine;if(mode==="affine-only"&&!useAffine)throw Error("affine implementation unavailable: "+key);let y;if(useAffine){y=s.affine.weights.reduce((sum,w,i)=>sum+w*a[i],s.affine.bias);if(y!==exact(key,a))throw Error("affine differential mismatch")}else y=exact(key,a);y=bounded(y);trace.push({location,skill:key,implementation:useAffine?"affine-verified":"exact",fallback:mode==="prefer-affine"&&!useAffine,inputs:a,output:y});return y}return {result:run(id,args,id),trace}}

function selftest(){let checks=0;function eq(a,b){if(a!==b)throw Error("expected "+b+" got "+a);checks++}function rejects(f){let caught=false;try{f()}catch(e){caught=true}eq(caught,true)}for(let a=-20;a<=20;a++)for(let b=-20;b<=20;b++){eq(execute("math.add@1",[a,b],"affine-only").result,a+b);eq(execute("math.sub@1",[a,b],"affine-only").result,a-b)}for(let a=-20;a<=20;a++)eq(execute("math.neg@1",[a],"affine-only").result,-a);for(let a=-4;a<=4;a++)for(let b=-4;b<=4;b++)for(let c=-4;c<=4;c++){eq(execute("math.multiply_add@1",[a,b,c],"prefer-affine").result,a*b+c);eq(execute("math.layered_example@1",[a,b,c,3],"prefer-affine").result,a*b+c-3)}const sample=execute("math.layered_example@1",[3,4,2,5],"prefer-affine");eq(sample.result,9);eq(sample.trace.filter(n=>n.fallback).length,1);eq(sample.trace.filter(n=>n.implementation==="affine-verified").length,2);rejects(()=>execute("math.mul@1",[2,3],"affine-only"));rejects(()=>execute("math.add@1",[1000000,1]));rejects(()=>execute("math.add@1",[0.5,1]));rejects(()=>execute("math.add@1",[1]));rejects(()=>execute("math.add@1",[1,2],"unknown"));const cyc={...skills,...macros,"bad@1":{arity:1,kind:"macro",domain:"bounded-integer",nodes:[{id:"a",skill:"bad@1",args:[{input:0}]}],output:"a"}};rejects(()=>execute("bad@1",[1],"exact",cyc));const forward={...skills,...macros,"bad@1":{arity:1,kind:"macro",domain:"bounded-integer",nodes:[{id:"a",skill:"math.neg@1",args:[{node:"b"}]}],output:"a"}};rejects(()=>execute("bad@1",[1],"exact",forward));const corrupt={...skills,"math.add@1":{...skills["math.add@1"],affine:{weights:[1,2],bias:0}}};rejects(()=>execute("math.add@1",[1,2],"affine-only",corrupt));return {checks,sample}}

export { skills, macros, validate, execute, selftest };
if(process.argv[1] && import.meta.url===pathToFileURL(process.argv[1]).href) console.log(JSON.stringify(selftest(),null,2));
