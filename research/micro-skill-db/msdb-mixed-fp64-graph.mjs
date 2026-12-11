// Optional mixed continuous/scalar graph; does not change existing native graph contracts.
function createMixedGraph({catalog,native,index,fp64,digest,expectedManifestHash,graph,expectedGraphHash}){
 const need=(v,m)=>{if(!v)throw Error(m)},hex=s=>typeof s==="string"&&/^[a-f0-9]{64}$/.test(s),json=JSON.stringify,copy=x=>JSON.parse(json(x));
 const d=catalog.describe();need(d.manifestHash===expectedManifestHash&&d.indexHash===index.indexHash&&hex(expectedManifestHash),"catalog pin");
 need(graph&&graph.schema==="msdb.mixed-fp64-graph@1"&&Array.isArray(graph.inputs)&&graph.inputs.length>=1&&graph.inputs.length<=64&&Array.isArray(graph.nodes)&&graph.nodes.length>=1&&graph.nodes.length<=32&&Array.isArray(graph.outputs)&&graph.outputs.length>=1&&graph.outputs.length<=16,"graph bounds");
 const g=copy(graph),known=new Map(),descriptors=[];
 function port(p){need(p&&["boolean","integer","fp64","fp64x8"].includes(p.type),"port type");if(p.type==="integer"){need(Number.isSafeInteger(p.min)&&Number.isSafeInteger(p.max)&&p.min>=-1000000&&p.max<=1000000&&p.min<=p.max,"integer port");return{type:p.type,min:p.min,max:p.max}}return{type:p.type}}
 function accepts(p,v){if(p.type==="boolean")return typeof v==="boolean";if(p.type==="integer")return Number.isSafeInteger(v)&&v>=p.min&&v<=p.max;try{return fp64.decode(v,p.type==="fp64"?1:8).every(x=>Math.abs(x)<=1)}catch{return false}}
 function compatible(from,to){return from.type===to.type&&(from.type!=="integer"||from.min>=to.min&&from.max<=to.max)}
 const inputs=g.inputs.map((p,i)=>{const q=port(p);known.set("in:"+i,q);return q});
 function lookup(ref){need(typeof ref==="string"&&known.has(ref),"missing/forward reference");return known.get(ref)}
 for(const n of g.nodes){
  need(n&&typeof n.id==="string"&&/^[a-z][a-z0-9.-]{0,31}$/.test(n.id)&&!known.has("node:"+n.id)&&Array.isArray(n.args)&&n.args.length<=64,"node identity");
  const args=n.args.map(lookup),kind=n.kind;let output,identity=null;
  if(kind==="native"){need(typeof n.selection==="string"&&n.selection.startsWith("builtin:"),"native builtin only");const r=native.describe(index,{selection:n.selection,backend:n.backend??"typed-neural"});need(r.source==="builtin"&&Array.isArray(r.inputs)&&r.output&&r.backend==="typed-neural"&&hex(r.contentHash),"typed native descriptor");const ports=r.inputs.map(port);output=port(r.output);need(["integer","boolean"].includes(output.type)&&ports.every(p=>["integer","boolean"].includes(p.type))&&ports.length===args.length&&ports.every((p,i)=>compatible(args[i],p)),"native contract");identity={key:r.key,backend:r.backend,contentHash:r.contentHash,runtimePin:r.runtimePin}}
  else if(kind==="fp64"){need(typeof n.selection==="string"&&n.selection.startsWith("dnwle-fp64:")&&args.length===1&&args[0].type==="fp64x8","fp64 contract");const r=d.rows.find(r=>r.key===n.selection);need(r&&r.experimental===true&&r.contract.input.coordinates===8&&r.contract.output.coordinates===1,"fp64 model");output={type:"fp64"};identity={key:r.key,contentHash:r.contentHash,snapshot:r.snapshot}}
  else if(kind==="boolean-sign"){need(args.length===1&&args[0].type==="boolean","explicit boolean cast");output={type:"fp64"}}
  else if(kind==="pack8"){need(args.length===8&&args.every(p=>p.type==="fp64"),"pack contract");output={type:"fp64x8"}}
  else if(kind==="coordinate"){need(args.length===1&&args[0].type==="fp64x8"&&Number.isInteger(n.coordinate)&&n.coordinate>=0&&n.coordinate<8,"coordinate contract");output={type:"fp64"}}
  else throw Error("unsupported node kind");
  known.set("node:"+n.id,output);descriptors.push({id:n.id,kind,args:n.args,output,identity});
 }
 const outputs=g.outputs.map(ref=>({ref,port:lookup(ref)})),graphHash=digest(json({schema:g.schema,graph:g,manifestHash:expectedManifestHash,indexHash:index.indexHash,descriptors}));need(graphHash===expectedGraphHash||expectedGraphHash===null,"trusted graph hash");
 function check(){const a=catalog.describe();need(a.manifestHash===expectedManifestHash&&a.indexHash===index.indexHash,"catalog changed")}
 function plan(values,expected){check();need(expected===graphHash&&Array.isArray(values)&&values.length===inputs.length&&values.every((v,i)=>accepts(inputs[i],v)),"graph input/identity");const body={schema:"msdb.mixed-fp64-plan@1",graphHash,manifestHash:expectedManifestHash,indexHash:index.indexHash,values:copy(values)};return{body,digest:digest(json(body))}}
 function execute(receipt,expectedPlan){check();need(expectedGraphHash===graphHash,"preview cannot execute");need(receipt&&hex(expectedPlan)&&receipt.digest===expectedPlan&&digest(json(receipt.body))===expectedPlan&&json(plan(receipt.body.values,graphHash))===json(receipt),"graph plan integrity");const values=new Map(inputs.map((_,i)=>["in:"+i,receipt.body.values[i]])),trace=[];
  for(const [i,n] of g.nodes.entries()){const a=n.args.map(r=>values.get(r)),desc=descriptors[i];let value,leaf=null;
   if(n.kind==="native"||n.kind==="fp64"){const request=n.kind==="native"?{selection:n.selection,backend:desc.identity.backend,args:a}:{selection:n.selection,backend:"dnwle-fp64",allowExperimental:true,inputHex:a[0]},p=catalog.plan(index,request,expectedManifestHash);if(n.kind==="native")need(p.body.leaf.contentHash===desc.identity.contentHash&&p.body.leaf.runtimePin===desc.identity.runtimePin,"native drift");else need(p.body.leaf.body.snapshot===desc.identity.snapshot,"model drift");const r=catalog.execute(index,p,expectedManifestHash,p.digest);need(r.body.planDigest===p.digest&&r.digest===digest(json(r.body))&&r.body.route===(n.kind==="native"?"native-msdb":"dnwle-fp64"),"leaf receipt");value=r.body.result.output;leaf={planDigest:p.digest,resultDigest:r.digest}}
   else if(n.kind==="boolean-sign")value=fp64.encode([a[0]?1:-1],1);
   else if(n.kind==="pack8")value=a.join("");
   else value=a[0].slice(n.coordinate*16,(n.coordinate+1)*16);
   need(accepts(desc.output,value),"node output contract");values.set("node:"+n.id,value);trace.push({id:n.id,kind:n.kind,value,leaf});
  }
  const body={schema:"msdb.mixed-fp64-result@1",planDigest:expectedPlan,graphHash,outputs:outputs.map(o=>values.get(o.ref)),trace,executionAuthority:false};return{body,digest:digest(json(body))};
 }
 return{describe:()=>({graphHash,manifestHash:expectedManifestHash,inputs:copy(inputs),outputs:copy(outputs),descriptors:copy(descriptors),executionAuthority:false}),plan,execute};
}
export {createMixedGraph};
