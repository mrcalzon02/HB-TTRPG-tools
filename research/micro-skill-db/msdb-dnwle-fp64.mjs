// Optional external DNWLE FP64 catalog; existing MSDB typed contracts remain unchanged.
function createExternalFP64Catalog({digest,verifyIndex,native,fp64,index,expectedIndexHash,bundles,maxModels=64}){
 const need=(v,m)=>{if(!v)throw Error(m)},hex=s=>typeof s==="string"&&/^[a-f0-9]{64}$/.test(s),json=JSON.stringify,copy=x=>JSON.parse(json(x));
 need(typeof digest==="function"&&typeof verifyIndex==="function"&&native&&fp64,"runtime dependencies");
 verifyIndex(index,digest);need(hex(expectedIndexHash)&&index.indexHash===expectedIndexHash,"trusted MSDB index");
 need(Number.isSafeInteger(maxModels)&&maxModels>=1&&maxModels<=64&&Array.isArray(bundles)&&bundles.length<=maxModels,"model budget");
 const models=new Map(),rows=[];
 for(const item of bundles){need(item&&hex(item.trustedReceiptDigest),"trusted receipt");const adapter=fp64.open(item.bundle,item.trustedReceiptDigest),d=adapter.describe(),i=d.identity;
  need(d.contract?.schema==="dnwle.fp64-invocation.v1"&&d.contract.input?.encoding==="fp64le-hex"&&d.contract.input.coordinates===8&&d.contract.output?.coordinates===1&&hex(i.modelDigest)&&hex(d.snapshot),"external contract");
  const key="dnwle-fp64:"+i.id+":"+i.modelDigest;need(!models.has(key)&&!index.rows.some(r=>r.key===key),"duplicate capability");models.set(key,{adapter,description:copy(d)});
  rows.push({key,source:"dnwle-fp64",id:i.id,capability:i.capability,contentHash:i.modelDigest,receiptDigest:i.receiptDigest,snapshot:d.snapshot,contract:d.contract,experimental:true,executionAuthority:false});
 }
 rows.sort((a,b)=>a.key<b.key?-1:a.key>b.key?1:0);
 const manifestBody={schema:"msdb.external-fp64-catalog@1",indexHash:expectedIndexHash,rows},manifestHash=digest(json(manifestBody));
 function check(liveIndex,expectedManifestHash){verifyIndex(liveIndex,digest);need(liveIndex.indexHash===expectedIndexHash&&expectedManifestHash===manifestHash,"catalog snapshot changed")}
 function describe(){return{...copy(manifestBody),manifestHash}}
 function plan(liveIndex,request,expectedManifestHash){
  check(liveIndex,expectedManifestHash);need(request&&typeof request.selection==="string"&&request.selection.length<=512,"selection");
  let route,leaf;
  if(request.selection.startsWith("dnwle-fp64:")){
   need(Object.keys(request).sort().join(",")==="allowExperimental,backend,inputHex,selection"&&request.allowExperimental===true&&request.backend==="dnwle-fp64","explicit FP64 opt-in and contract");
   const m=models.get(request.selection);need(m,"external capability not indexed");const x=fp64.decode(request.inputHex,8);leaf=m.adapter.plan(x,m.description.snapshot);route="dnwle-fp64";
  }else{need(!Object.hasOwn(request,"inputHex"),"native typed contract");leaf=native.plan(liveIndex,copy(request));route="native-msdb"}
  const body={schema:"msdb.external-fp64-invocation@1",indexHash:expectedIndexHash,manifestHash,route,request:copy(request),leaf};return{body,digest:digest(json(body))};
 }
 function execute(liveIndex,receipt,expectedManifestHash,expectedPlan){
  check(liveIndex,expectedManifestHash);need(receipt&&hex(expectedPlan)&&receipt.digest===expectedPlan&&digest(json(receipt.body))===expectedPlan,"invocation integrity");
  const fresh=plan(liveIndex,receipt.body.request,expectedManifestHash);need(json(fresh)===json(receipt),"invocation drift");
  let result;if(fresh.body.route==="dnwle-fp64"){const m=models.get(fresh.body.request.selection),r=m.adapter.execute(fresh.body.leaf,fresh.body.leaf.digest);need(r.body.planDigest===fresh.body.leaf.digest&&r.body.snapshot===m.description.snapshot&&r.digest===digest(json(r.body))&&Math.abs(fp64.decode(r.body.output,1)[0])<=1,"external result binding");result={encoding:"fp64le-hex",output:r.body.output,detail:r}}
  else result={encoding:"native-msdb",output:native.execute(liveIndex,fresh.body.leaf).result};
  const body={schema:"msdb.external-fp64-execution@1",planDigest:expectedPlan,manifestHash,route:fresh.body.route,result,executionAuthority:false};return{body,digest:digest(json(body))};
 }
 return{describe,plan,execute};
}
export {createExternalFP64Catalog};
