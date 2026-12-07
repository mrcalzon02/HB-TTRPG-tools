// RAAN-0009A prespecified independent graph campaign
function campaign(){
 const N=81,D=4,R=4,I=8,S=13,epochs=450,size=9,seeds=[601,727,839,947,1061],families=["local","shear","random"],modes=["add11","product11","add24","affine","duplicate","bilinear"],policies=["direct","snap","replay4","cross4","replay81","cross81"],depths=[1,4,8,16],pathCount=112,lambda=1e-5;
 const assert=(v,m)=>{if(!v)throw Error(m)},rng=seed=>{let s=seed>>>0;return()=>{s=(Math.imul(1664525,s)+1013904223)>>>0;return s/4294967296}},mean=a=>a.reduce((s,x)=>s+x,0)/a.length,stats=a=>({mean:mean(a),sd:Math.sqrt(mean(a.map(x=>(x-mean(a))**2))),min:Math.min(...a),max:Math.max(...a)}),mod=x=>((x%size)+size)%size;
 const ids=Array.from({length:N},(_,i)=>i),rels=[0,1,2,3],V=ids.map(i=>{const x=2*Math.PI*(i%size)/size,y=2*Math.PI*Math.floor(i/size)/size;return[Math.cos(x),Math.sin(x),Math.cos(y),Math.sin(y)]}),oh=rels.map(r=>rels.map(i=>Number(i===r)));
 const dist=(a,b)=>{let s=0;for(let i=0;i<D;i++)s+=(a[i]-b[i])**2;return s},decode=x=>{let b=0,d=Infinity;for(let i=0;i<N;i++){const z=dist(x,V[i]);if(z<d){d=z;b=i}}return b};
 const shuffle=(a,r)=>{a=a.slice();for(let j=a.length-1;j>0;j--){const k=Math.floor(r()*(j+1));[a[j],a[k]]=[a[k],a[j]]}return a};
 function fixture(seed,family){
  const fi=families.indexOf(family),gr=rng(seed+100011+fi*100003),splitR=rng(seed+800011),pathsR=rng(seed+1700011+fi*100003),group=shuffle(ids,splitR),trainNodes=group.slice(0,60),valNodes=group.slice(60,70),testNodes=group.slice(70),trainSet=new Set(trainNodes),testSet=new Set(testNodes);
  const axes=shuffle([0,0,1,1],gr),params=rels.map((r)=>({axis:axes[r],sign:gr()<.5?-1:1,offset:1+Math.floor(gr()*4)}));
  const forward=rels.map(r=>family==="random"?shuffle(ids,gr):ids.map(n=>{let x=n%size,y=Math.floor(n/size);const {axis,sign,offset}=params[r],delta=family==="local"?sign*offset:sign*(axis===0?y:x)+offset;if(axis===0)x+=delta;else y+=delta;return mod(y)*size+mod(x)}));
  const backward=forward.map(a=>{assert(new Set(a).size===N,"bijection");const b=Array(N);a.forEach((v,i)=>b[v]=i);return b});
  const train=[],val=[],test=[];for(const r of rels)for(const n of ids){const y=forward[r][n],e={n,r,y};if(testSet.has(n)||testSet.has(y))test.push(e);else if(trainSet.has(n)&&trainSet.has(y))train.push(e);else val.push(e)}
  assert(train.length+val.length+test.length===N*R&&train.every(e=>!testSet.has(e.n)&&!testSet.has(e.y))&&val.every(e=>!testSet.has(e.n)&&!testSet.has(e.y))&&test.every(e=>testSet.has(e.n)||testSet.has(e.y)),"split");
  const paths=Array.from({length:pathCount},(_,i)=>{const e=test[Math.floor(pathsR()*test.length)];return{...e,rels:[e.r,...Array.from({length:15},()=>Math.floor(pathsR()*R))]}});
  return{seed,family,params:family==="random"?null:params,forward,backward,trainNodes,valNodes,testNodes,train,val,test,paths};
 }
 function neural(rows,seed,H,product){
  const P=H*S+D,p=new Float64Array(P),m=new Float64Array(P),v=new Float64Array(P),g=new Float64Array(P),a=new Float64Array(H),u=new Float64Array(H),w=new Float64Array(H),out=new Float64Array(D),err=new Float64Array(D),rnd=rng(seed);
  for(let j=0;j<H;j++){const b=j*S;for(let i=0;i<I;i++)p[b+i]=(2*rnd()-1)*Math.sqrt(6/(I+H));for(let k=0;k<D;k++)p[b+I+1+k]=(2*rnd()-1)*Math.sqrt(6/(H+D))}
  function calc(x,r){for(let k=0;k<D;k++)out[k]=p[H*S+k];for(let j=0;j<H;j++){const b=j*S;let xx=0,rr=0;for(let i=0;i<D;i++)xx+=p[b+i]*x[i];for(let i=0;i<R;i++)rr+=p[b+D+i]*oh[r][i];u[j]=xx;w[j]=rr;a[j]=Math.tanh((product?xx*rr:xx+rr)+p[b+I]);for(let k=0;k<D;k++)out[k]+=p[b+I+1+k]*a[j]}return out}
  const predict=(x,r)=>Array.from(calc(x,r)),loss=data=>mean(data.map(q=>dist(calc(q.x,q.r),q.y)/D));
  function grad(data){g.fill(0);const scale=2/(data.length*D);for(const q of data){calc(q.x,q.r);for(let k=0;k<D;k++){err[k]=(out[k]-q.y[k])*scale;g[H*S+k]+=err[k]}for(let j=0;j<H;j++){const b=j*S;let z=0;for(let k=0;k<D;k++){g[b+I+1+k]+=err[k]*a[j];z+=err[k]*p[b+I+1+k]}z*=1-a[j]*a[j];g[b+I]+=z;for(let i=0;i<D;i++)g[b+i]+=z*q.x[i]*(product?w[j]:1);g[b+D+q.r]+=z*(product?u[j]:1)}}}
  const small=rows.slice(0,5);grad(small);const gg=Array.from(g);let ge=0;for(let i=0;i<P;i++){const z=p[i],eps=1e-5;p[i]=z+eps;const a=loss(small);p[i]=z-eps;const b=loss(small);p[i]=z;ge=Math.max(ge,Math.abs((a-b)/(2*eps)-gg[i]))}assert(ge<1e-7,"neural gradient");
  for(let t=1;t<=epochs;t++){grad(rows);const c1=1-Math.pow(.9,t),c2=1-Math.pow(.999,t);for(let i=0;i<P;i++){m[i]=.9*m[i]+.1*g[i];v[i]=.999*v[i]+.001*g[i]*g[i];p[i]-=.015*(m[i]/c1)/(Math.sqrt(v[i]/c2)+1e-8)}}
  assert(Array.from(p).every(Number.isFinite),"finite weights");return{predict,weights:Array.from(p),parameters:P,weight_products:H*(I+D),feature_products:product?H:0,gradient_error:ge,optimizer_steps:epochs,training_mse:loss(rows),solver:"Adam"};
 }
 function feat(x,mode){return mode==="affine"?[...x,1]:mode==="duplicate"?[...x,...x,1]:[...x,x[0]*x[2],x[0]*x[3],x[1]*x[2],x[1]*x[3],1]}
 function ridge(rows,mode){
  const M=mode==="affine"?5:9,weights=[],checks=[];
  for(const r of rels){
   const a=Array.from({length:M},()=>Array(M+D).fill(0)),rs=rows.filter(q=>q.r===r);assert(rs.length>M,"ridge rows");
   for(const q of rs){const f=feat(q.x,mode);for(let i=0;i<M;i++){for(let j=0;j<M;j++)a[i][j]+=f[i]*f[j];for(let k=0;k<D;k++)a[i][M+k]+=f[i]*q.y[k]}}
   for(let i=0;i<M;i++)a[i][i]+=lambda;
   const orig=a.map(row=>row.slice());
   for(let i=0;i<M;i++){let best=i;for(let j=i+1;j<M;j++)if(Math.abs(a[j][i])>Math.abs(a[best][i]))best=j;[a[i],a[best]]=[a[best],a[i]];const z=a[i][i];assert(Math.abs(z)>1e-12,"ridge pivot");for(let j=i;j<M+D;j++)a[i][j]/=z;for(let k=0;k<M;k++)if(k!==i){const q=a[k][i];for(let j=i;j<M+D;j++)a[k][j]-=q*a[i][j]}}
   const w=a.map(row=>row.slice(M));let err=0;for(let i=0;i<M;i++)for(let k=0;k<D;k++)err=Math.max(err,Math.abs(orig[i].slice(0,M).reduce((s,x,j)=>s+x*w[j][k],0)-orig[i][M+k]));assert(err<1e-8,"normal equation residual");checks.push(err);weights.push(w);
  }
  const predict=(x,r)=>{const f=feat(x,mode);return Array.from({length:D},(_,k)=>f.reduce((s,z,i)=>s+z*weights[r][i][k],0))};
  return{predict,weights:weights.flat(2),parameters:R*M*D,weight_products:(M-1)*D,feature_products:mode==="bilinear"?4:0,normal_equation_error:Math.max(...checks),optimizer_steps:0,training_mse:mean(rows.map(q=>dist(predict(q.x,q.r),q.y)/D)),solver:"ridge"};
 }
 function buildHeads(f,mode){return [0,1].map(dir=>{const rows=f.train.map(e=>({x:V[dir?e.y:e.n],r:e.r,y:V[dir?e.n:e.y]}));return mode.startsWith("add")||mode==="product11"?neural(rows,f.seed+91003+dir*100003,mode==="add24"?24:11,mode==="product11"):ridge(rows,mode)})}
 function cacheHeads(heads){return heads.map(h=>rels.map(r=>V.map(x=>h.predict(x,r))))}
 function tables(cache,dir){
  const out=Object.fromEntries(policies.filter(p=>p!=="direct").map(p=>[p,rels.map(()=>Array(N))])),top4=rels.map(()=>Array(N));
  for(const r of rels)for(const n of ids){
   const p=cache[dir][r][n],near=ids.map(j=>({j,d:dist(p,V[j])})).sort((a,b)=>a.d-b.d||a.j-b.j),short=near.slice(0,4),replay=j=>dist(cache[1-dir][r][j],V[n]);let b4=-1,c4=-1,ba=-1,ca=-1,bd4=Infinity,cd4=Infinity,bda=Infinity,cda=Infinity;
   for(let i=0;i<near.length;i++){const {j,d}=near[i],e=replay(j),c=.5*d+.5*e;if(e<bda||(e===bda&&j<ba)){bda=e;ba=j}if(c<cda||(c===cda&&j<ca)){cda=c;ca=j}if(i<4){if(e<bd4||(e===bd4&&j<b4)){bd4=e;b4=j}if(c<cd4||(c===cd4&&j<c4)){cd4=c;c4=j}}}
   out.snap[r][n]=near[0].j;out.replay4[r][n]=b4;out.cross4[r][n]=c4;out.replay81[r][n]=ba;out.cross81[r][n]=ca;top4[r][n]=short.map(x=>x.j);
  }return{out,top4}
 }
 function evalMode(f,head,cache,table,dir,policy){
  const truth=dir?f.backward:f.forward,testSet=new Set(f.testNodes),valSet=new Set(f.valNodes),test=f.test.map(e=>({n:dir?e.y:e.n,r:e.r,y:dir?e.n:e.y})),val=f.val.map(e=>({n:dir?e.y:e.n,r:e.r,y:dir?e.n:e.y}));
  function one(rows){let mse=0,ok=0,coverage=0;const strata={input_test:[],input_not_test:[],target_test:[],target_not_test:[],both_test:[]};
   for(const q of rows){const p=policy==="direct"?cache[dir][q.r][q.n]:V[table.out[policy][q.r][q.n]],c=Number(decode(p)===q.y);mse+=dist(p,V[q.y]);ok+=c;coverage+=Number(table.top4[q.r][q.n].includes(q.y));strata[testSet.has(q.n)?"input_test":"input_not_test"].push(c);strata[testSet.has(q.y)?"target_test":"target_not_test"].push(c);if(testSet.has(q.n)&&testSet.has(q.y))strata.both_test.push(c)}
   return{mse:mse/(rows.length*D),accuracy:ok/rows.length,shortlist4_coverage:coverage/rows.length,n:rows.length,strata:Object.fromEntries(Object.entries(strata).map(([k,a])=>[k,{n:a.length,accuracy:a.length?mean(a):null}]))}}
  const paths=depths.filter(d=>d!==1).map(depth=>{let ok=0,e=0,all=0;
   for(const path of f.paths){let n=dir?path.y:path.n,x=V[n],pred=n,covered=true;for(let i=0;i<depth;i++){const r=path.rels[i];n=truth[r][n];if(policy==="direct"){const p=head.predict(x,r);covered&&=ids.map(j=>({j,d:dist(p,V[j])})).sort((a,b)=>a.d-b.d||a.j-b.j).slice(0,4).some(z=>z.j===n);x=p}else{covered&&=table.top4[r][pred].includes(n);pred=table.out[policy][r][pred];x=V[pred]}}ok+=Number(decode(x)===n);e+=dist(x,V[n]);all+=Number(covered)}
   return{depth,accuracy:ok/pathCount,mse:e/(pathCount*D),all_steps_top4_coverage:all/pathCount,n:pathCount}});
  return{test:one(test),validation:one(val),paths};
 }
 function retrieval(f,dir,kind){const train=rels.map(()=>[]);for(const e of f.train)train[e.r].push({n:dir?e.y:e.n,y:dir?e.n:e.y});const truth=dir?f.backward:f.forward,table=rels.map(r=>ids.map(n=>{const a=train[r];if(kind==="lookup")return a.find(q=>q.n===n)?.y??-1;return a.slice().sort((a,b)=>dist(V[n],V[a.n])-dist(V[n],V[b.n])||a.n-b.n)[0].y}));
  const one=f.test.map(e=>{const n=dir?e.y:e.n,y=dir?e.n:e.y,p=table[e.r][n];return{answered:Number(p>=0),correct:Number(p===y)}});const paths=depths.filter(d=>d>1).map(depth=>{let ok=0,ans=0;for(const path of f.paths){let n=dir?path.y:path.n,p=n;for(let i=0;i<depth;i++){const r=path.rels[i];n=truth[r][n];if(p>=0)p=table[r][p]}ans+=Number(p>=0);ok+=Number(p===n)}return{depth,coverage:ans/pathCount,accuracy:ok/pathCount}});return{test:{coverage:mean(one.map(q=>q.answered)),accuracy:mean(one.map(q=>q.correct))},paths}
 }
 const runs=[],fixtures=[],controls=[];
 for(const family of families)for(const seed of seeds){
  const f=fixture(seed,family);fixtures.push({...f,train_count:f.train.length,val_count:f.val.length,test_count:f.test.length});
  for(const dir of [0,1])for(const kind of ["lookup","nearest_train"])controls.push({family,seed,direction:dir?"reverse":"forward",kind,...retrieval(f,dir,kind)});
  for(const mode of modes){
   const heads=buildHeads(f,mode),cache=cacheHeads(heads),metrics={};
   for(const dir of [0,1]){const table=tables(cache,dir),direction=dir?"reverse":"forward";metrics[direction]={};for(const policy of policies)metrics[direction][policy]=evalMode(f,heads[dir],cache,table,dir,policy)}
   assert(Object.values(metrics).every(d=>Object.values(d).every(q=>Number.isFinite(q.test.mse)&&q.paths.every(p=>Number.isFinite(p.mse)))),"finite metrics");
   runs.push({family,seed,mode,heads:heads.map(({predict,...h})=>h),metrics});
  }
 }
 const summary=[],controlSummary=[],paired=[];
 for(const family of families)for(const mode of modes)for(const direction of ["forward","reverse"])for(const policy of policies){
  const a=runs.filter(q=>q.family===family&&q.mode===mode),xs=a.map(q=>q.metrics[direction][policy]),h=a[0].heads[0];summary.push({family,mode,direction,policy,parameters_per_head:h.parameters,two_head_bytes:2*h.parameters*8,weight_products_per_call:h.weight_products,feature_products_per_call:h.feature_products,one:stats(xs.map(x=>x.test.accuracy)),mse:stats(xs.map(x=>x.test.mse)),shortlist4_coverage:stats(xs.map(x=>x.test.shortlist4_coverage)),validation_accuracy:stats(xs.map(x=>x.validation.accuracy)),input_test_accuracy:stats(xs.map(x=>x.test.strata.input_test.accuracy)),target_test_accuracy:stats(xs.map(x=>x.test.strata.target_test.accuracy)),path4:stats(xs.map(x=>x.paths[0].accuracy)),path8:stats(xs.map(x=>x.paths[1].accuracy)),path16:stats(xs.map(x=>x.paths[2].accuracy))});
 }
 for(const family of families)for(const direction of ["forward","reverse"])for(const kind of ["lookup","nearest_train"]){const a=controls.filter(q=>q.family===family&&q.direction===direction&&q.kind===kind);controlSummary.push({family,direction,kind,one:stats(a.map(q=>q.test.accuracy)),coverage:stats(a.map(q=>q.test.coverage)),path8:stats(a.map(q=>q.paths[1].accuracy)),path16:stats(a.map(q=>q.paths[2].accuracy))})}
 for(const family of families)for(const direction of ["forward","reverse"])for(const [a,b,ap,bp] of [["bilinear","duplicate","direct","direct"],["bilinear","affine","direct","direct"],["bilinear","add11","direct","direct"],["bilinear","product11","direct","direct"],["bilinear","add24","direct","direct"],...modes.flatMap(m=>[["cross4","snap"],["cross4","replay4"],["cross4","cross81"]].map(([p,q])=>[m,m,p,q]))]){
  const vals=seeds.map(seed=>{const get=(m,p)=>runs.find(q=>q.seed===seed&&q.family===family&&q.mode===m).metrics[direction][p],x=get(a,ap),y=get(b,bp);return{mse:x.test.mse-y.test.mse,one:x.test.accuracy-y.test.accuracy,path8:x.paths[1].accuracy-y.paths[1].accuracy,path16:x.paths[2].accuracy-y.paths[2].accuracy}});
  paired.push({family,direction,variant:a,control:b,variant_policy:ap,control_policy:bp,...Object.fromEntries(Object.keys(vals[0]).map(k=>[k,{...stats(vals.map(v=>v[k])),wins:vals.filter(v=>k==="mse"?v[k]<-1e-12:v[k]>1e-12).length,ties:vals.filter(v=>Math.abs(v[k])<1e-12).length}]))})
 }
 const allHeads=runs.flatMap(q=>q.heads),neuralHeads=allHeads.filter(q=>q.solver==="Adam"),ridgeHeads=allHeads.filter(q=>q.solver==="ridge");
 assert(runs.length===90&&allHeads.length===180&&neuralHeads.length===90&&ridgeHeads.length===90&&summary.length===216,"coverage");
 return{experiment:"RAAN-0009A",date:"2026-12-07",protocol_commit:"c14c5b1f0507be66840e8f1be929096e243995be",parent_commit:"5b2be96a50f235e3d34f677607b68d14f2976a7f",design:{size,N,D,R,seeds,families,modes,policies,epochs,lambda,pathCount,train_nodes:60,val_nodes:10,test_nodes:11,depths,score:"0.5*proposal squared distance + 0.5*opposite-head replay squared residual",K:4,codebook_bytes:N*D*8,both_head_prediction_cache_bytes:2*R*N*D*8,discrete_table_payload_bytes_uint16_per_policy:2*R*N*2},checks:{model_pairs:runs.length,trained_heads:allHeads.length,neural_heads:neuralHeads.length,ridge_heads:ridgeHeads.length,optimizer_steps:neuralHeads.reduce((s,q)=>s+q.optimizer_steps,0),ridge_relation_fits:ridgeHeads.length*R,heldout_concept_disjoint:true,bijective:true,finite:true,max_gradient_error:Math.max(...neuralHeads.map(q=>q.gradient_error)),max_normal_equation_error:Math.max(...ridgeHeads.map(q=>q.normal_equation_error)),policy_family_direction_cells:summary.length},summary,controlSummary,paired,fixtures,controls,runs,limits:["New seeds and graph instances, all synthetic, known full coordinate codebook; learned predictors fit each new graph from training edges rather than transfer weights zero-shot. Entire test node IDs excluded from both endpoints of training and validation edges. Test paths start withheld but later edges can be training or heldout. Test path origins sampled with replacement.","Bilinear features match the algebraic structure of translation and shear, favorable inductive bias; random permutations deliberately lack coordinate structure. Ridge vs neural optimization, width and operation budgets differ; duplicate matches feature/parameter count but no extra rank. No general semantic claim.","All discrete modes use precomputed prediction-derived tables on known codebook, not true test adjacency; direct uses continuous predictions. Top4 coverage is proposal diagnostic even for exhaustive modes. Opposite head scores count logical candidate evaluations; cache and discrete table storage extra. No wall-clock, RSS, standalone Node or target hardware measurements. Raw archive stores trained weights and split/graph definitions, not optimizer moments or per-path predictions.","Nearest neighbor uses observed training edges and supplied embeddings; lookup abstains for every heldout-first-edge path. Exact graph oracle would be 100% by construction but not learned. Five seeds descriptive. No selection using test."]}
}
console.log(JSON.stringify(campaign(),null,2));
