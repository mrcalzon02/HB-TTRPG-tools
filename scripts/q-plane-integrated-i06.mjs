function exercise(){
 const range=n=>Array.from({length:n},(_,i)=>i),sum=a=>a.reduce((s,x)=>s+x,0),mean=a=>sum(a)/a.length,pi=Math.PI,counts={},err={};
 function check(k,e,t=0){if(!Number.isFinite(e)||e>t)throw Error(k+": "+e);counts[k]=(counts[k]||0)+1;err[k]=Math.max(err[k]||0,e)}
 function rng(seed){let a=seed>>>0;return()=>{a=(a+0x6D2B79F5)>>>0;let t=a;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}}
 const r=rng(0x51493636),T=48,rep=100,amplitudes=[8,12,16,20,24],ecc=[-.5,0,.5],H=[-4,0,4],P=amplitudes.flatMap(A=>ecc.map(e=>({A,e}))),K=P.length,C=3,grid=range(17).map(i=>i/16),profiles=P.map(({A,e})=>grid.map(q=>A*Math.sin(pi*(q+e*q*(1-q))))),v=P.map((_,k)=>profiles[k].map(Math.round)),keys=["id","epoch","sample","lower","upper","sensitivity","offset"],families=["stable","knownFrame","shapeChange","outlier","changeOutlier","hiddenFrame","offFamily"],draw=a=>a[Math.floor(r()*a.length)],J=range(K*C),state=j=>j%K,context=j=>Math.floor(j/K),idx=(h,k)=>h*K+k;
 function generate(f,id){
  const k0=draw(range(K)),k1=draw(range(K).filter(k=>k!==k0)),h=draw(range(C)),sign=draw([-1,1]),rows=[],truth=[];
  for(let t=0;t<T;t++){
   const k=["shapeChange","changeOutlier"].includes(f)&&t>=24?k1:k0;
   const off=f==="knownFrame"&&t>=24?8*sign:0,hidden=f==="hiddenFrame"&&t>=24?8*sign:0;
   const curve=profiles[k].map((z,i)=>z+(f==="offFamily"?P[k].A*.35*Math.sin(pi*grid[i])*Math.sin(4*pi*grid[i])**2:0));
   truth.push({k,curve,h});
   for(let j=0;j<3;j++){
    const s=[2+(t%3),7+(t%3),12+(t%3)][j],a=j===0&&t%4===0?0:1;
    const spike=["outlier","changeOutlier"].includes(f)&&[10,25,39].includes(t)&&j===1?draw([-9,9]):0;
    const y=Math.round(curve[s])+a*H[h]+off+hidden+draw([-1,0,1])+spike;
    rows.push([t*3+j,t,s,y-1,y+1,a,off]);
   }
  }
  const header={schema:"q-i06-1",record:id,source:"S",terminal:"E",branch:"VT+->VR-",progression:"q/16",frame:"F0",plane:"z=0",unit:"abstract",context:"shared-h",penalty:3,model:"catalog-v1"};
  return {header,rows,truth};
 }
 // Two reversible representations of the same typed observations; ASCII JSON so length is actual UTF-8 bytes.
 function serialize(d,kind){return JSON.stringify({header:d.header,observations:kind==="compact"?d.rows:d.rows.map(row=>Object.fromEntries(keys.map((k,i)=>[k,row[i]])))})}
 function decode(s,kind){const a=JSON.parse(s);return {header:a.header,rows:kind==="compact"?a.observations:a.observations.map(o=>keys.map(k=>o[k]))}}
 function validate(d){
  if(d.header.schema!=="q-i06-1"||d.header.model!=="catalog-v1"||d.header.context!=="shared-h"||d.header.progression!=="q/16"||d.header.frame!=="F0"||d.header.plane!=="z=0"||d.header.unit!=="abstract"||d.header.source!=="S"||d.header.terminal!=="E"||d.header.branch!=="VT+->VR-"||d.header.penalty!==3||!d.header.record)return false;
  return d.rows.length===T*3&&d.rows.every((row,i)=>row.length===7&&row.every(Number.isInteger)&&row[0]===i&&row[1]===Math.floor(i/3)&&row[2]>0&&row[2]<16&&row[3]<=row[4]&&[0,1].includes(row[5]));
 }
 function emission(rows,k,h,relaxed=false){
  let n=0;for(const [id,t,s,L,U,a,f] of rows){
   const z=v[k][s]+a*H[h]+f;
   if(relaxed){const l=4*Math.floor((L-f)/4),u=4*Math.ceil((U-f)/4);if(z-f<l||z-f>u)n++}
   else if(z<L||z>U)n++;
  }return n
 }
 function run(d,mode,recordTrace=true){
  if(!validate(d))throw Error("invalid record");
  const relaxed=mode==="reduced",n=relaxed?K:K*C,ids=range(n),penalty=d.header.penalty;let cost=ids.map(()=>0),trace=[],parent=[],emissions=[];
  for(let t=0;t<T;t++){
   const rows=d.rows.slice(3*t,3*t+3),e=ids.map(j=>relaxed?Math.min(...range(C).map(h=>emission(rows,j,h,true))):emission(rows,state(j),context(j))),next=Array(n).fill(Infinity),pred=Array(n).fill(-1);
   const group=relaxed?1:C;
   for(let h=0;h<group;h++){
    const o=h*K;let b=o;for(let k=1;k<K;k++)if(cost[o+k]<cost[b])b=o+k;
    for(let k=0;k<K;k++){
     const j=o+k;
     if(mode==="dense"){for(let l=0;l<K;l++){const z=o+l,c=cost[z]+(l===k?0:penalty)+e[j];if(c<next[j]){next[j]=c;pred[j]=z}}}
     else{const same=cost[j],jump=cost[b]+penalty;next[j]=Math.min(same,jump)+e[j];pred[j]=same<=jump?j:b}
    }
   }
   cost=next;
   if(recordTrace){const m=Math.min(...cost),best=ids.filter(j=>cost[j]===m);trace.push({cost:m,best,costs:cost.slice()});parent.push(pred);emissions.push(e)}
  }
  if(!recordTrace)return Math.min(...cost);
  let j=trace[T-1].best[0],path=Array(T),changes=0,viol=0;
  for(let t=T-1;t>=0;t--){path[t]=j;viol+=emissions[t][j];j=parent[t][j]}
  for(let t=1;t<T;t++){changes+=+(state(path[t])!==state(path[t-1]));if(!relaxed)check("certificate preserves shared context",+(context(path[t])!==context(path[t-1])))}
  check("path certificate reproduces minimum cost",Math.abs(penalty*changes+viol-Math.min(...cost)));
  return {trace,path,changes,viol}
 }
 function metric(out,truth,relaxed){
  let mse=0,peak=0,width=0,coverage=0,card=0,contextCover=0,exact=0;
  for(let t=0;t<T;t++){
   const ids=out.trace[t].best,ks=ids.map(state),curves=ks.map(k=>profiles[k]),pred=grid.map((_,i)=>mean(curves.map(p=>p[i]))),actual=truth[t].curve;
   mse+=sum(pred.map((z,i)=>(z-actual[i])**2))/sum(actual.map(z=>z*z));
   const max=Math.max(...actual),peaks=curves.map(p=>Math.max(...p)),l=Math.min(...peaks),u=Math.max(...peaks);
   peak+=Math.abs(Math.max(...pred)-max)/max;width+=(u-l)/max;coverage+=+(l-1e-10<=max&&max<=u+1e-10);card+=new Set(ks).size;
   if(!relaxed)contextCover+=+ids.some(j=>context(j)===truth[t].h);
   exact+=+ks.includes(truth[t].k)
  }
  return {nse:mse/T,peakMAE:peak/T,peakHullWidth:width/T,peakHullCoverage:coverage/T,candidateShapes:card/T,contextCoverage:relaxed?null:contextCover/T,baseShapeIncluded:exact/T}
 }
 const results={},records=[],storage={compact:0,rows:0},timing={};
 for(const f of families){
  const acc={exact:{},reduced:{},costGap:0,changes:0,violations:0};
  for(let i=0;i<rep;i++){
   const d=generate(f,f+"-"+i),s=serialize(d,"compact"),z=serialize(d,"rows"),a=decode(s,"compact"),b=decode(z,"rows");
   check("ASCII JSON byte counts valid",/[^\x00-\x7f]/.test(s+z)?1:0);check("serialized representations preserve same source record",JSON.stringify(a)===JSON.stringify(b)&&JSON.stringify(a.rows)===JSON.stringify(d.rows)&&JSON.stringify(a.header)===JSON.stringify(d.header)?0:1);
   storage.compact+=s.length;storage.rows+=z.length;
   const fast=run(a,"compact"),dense=run(b,"dense"),loss=run(a,"reduced");
   for(let t=0;t<T;t++){
    check("equal information exact recurrence matches all state costs",fast.trace[t].costs.every((c,j)=>c===dense.trace[t].costs[j])?0:1);
    check("context/interval relaxation cannot increase optimum",Math.max(0,loss.trace[t].cost-fast.trace[t].cost))
   }
   for(const [key,out] of [["exact",fast],["reduced",loss]]){const m=metric(out,d.truth,key==="reduced");for(const [k,x] of Object.entries(m))if(x!==null)acc[key][k]=(acc[key][k]||0)+x/rep}
   acc.costGap+=(fast.trace[T-1].cost-loss.trace[T-1].cost)/rep;acc.changes+=fast.changes/rep;acc.violations+=fast.viol/rep;
   if(i<20)records.push({a,b});
  }
  for(const k of ["exact","reduced"])acc[k].nrmse=Math.sqrt(acc[k].nse);results[f]=acc
 }
 const d=generate("stable","validation"),invalid=JSON.parse(JSON.stringify(d));invalid.rows[0][1]=1;check("invalid observation epoch rejected",validate(invalid)?1:0);
 const invalidFrame=JSON.parse(JSON.stringify(d));invalidFrame.header.frame="other";check("incompatible reference frame rejected",validate(invalidFrame)?1:0);
 // Timing inference only on decoded records, no trace/audit or validation comparisons outside solver.
 // Same records for every run. Warm up; rotate fixed order to reduce ordering bias.
 const order=["compact","dense","reduced"];for(const m of order)for(const d of records)run(m==="dense"?d.b:d.a,m,false);
 for(const m of order)timing[m]=[];
 for(let trial=0;trial<5;trial++)for(let i=0;i<3;i++){const m=order[(i+trial)%3],start=Date.now();let checksum=0;for(const d of records)checksum+=run(m==="dense"?d.b:d.a,m,false);timing[m].push({ms:Date.now()-start,checksum})}
 for(let i=0;i<5;i++)check("timed equal information optimum checksum",Math.abs(timing.compact[i].checksum-timing.dense[i].checksum));
 const med=a=>a.slice().sort((a,b)=>a-b)[Math.floor(a.length/2)],timingSummary=Object.fromEntries(order.map(m=>[m,{medianMs:med(timing[m].map(x=>x.ms)),runs:timing[m].map(x=>x.ms),checksum:timing[m][0].checksum}]));
 return {seed:"0x51493636",T,rep,families,fixtures:rep*families.length,epochs:rep*families.length*T,observations:rep*families.length*T*3,results,storage:{...storage,compactMean:storage.compact/(rep*families.length),rowsMean:storage.rows/(rep*families.length)},timing:timingSummary,timingRecords:records.length,counts,errors:err,assertions:sum(Object.values(counts))};
}
console.log(JSON.stringify(exercise(),null,2));
