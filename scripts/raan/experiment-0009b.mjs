// RAAN-0009B categorical association and composition
function campaign(){
 const seeds=[1201,1303,1427,1543,1699],N=64,R=4,epochs=1200,batch=32,ids=Array.from({length:64},(_,i)=>i),rels=[0,1,2,3],attr=ids.map(n=>[Math.floor(n/16),Math.floor(n/4)%4,n%4]),families=["structured","permuted"],modes=["additive","pair","conditional","dense16","dense56"],directions=["forward","reverse"],seqs=[[0,1],[1,2],[2,3],[3,0],[0,1,2],[2,1,3]],primitive=rels.map(r=>[r]),thresholds=[.1,.2,.3,.4,.5,.6,.7,.8,.9,.95,.98,.99],subsets=[[],[0],[1],[2],[0,1],[0,2],[1,2]];
 const check=(x,m)=>{if(!x)throw Error(m)},rng=seed=>{let s=seed>>>0;return()=>{s=(Math.imul(1664525,s)+1013904223)>>>0;return s/4294967296}},mean=a=>a.length?a.reduce((s,x)=>s+x,0)/a.length:null,stats=a=>{const b=a.filter(x=>x!==null&&Number.isFinite(x));if(!b.length)return null;const mu=mean(b);return{mean:mu,sd:Math.sqrt(mean(b.map(x=>(x-mu)**2))),min:Math.min(...b),max:Math.max(...b),n:b.length}},shuffle=(a,r)=>{a=a.slice();for(let j=a.length-1;j>0;j--){const k=Math.floor(r()*(j+1));[a[j],a[k]]=[a[k],a[j]]}return a},perm=r=>shuffle(rels,r),enc=(a,b,c)=>16*a+4*b+c,sig=x=>x>=0?1/(1+Math.exp(-x)):Math.exp(x)/(1+Math.exp(x));
 function fixture(seed,family){
  const r=rng(seed+190003),p0=perm(r),p1=rels.map(()=>perm(r)),p2=perm(r),branch=rels.map(()=>perm(r).slice(0,2)),blocked=perm(r)[0],rareGroup=perm(r)[0],rareColors=perm(r).slice(0,2),p3=rels.map(()=>rels.map(()=>perm(r)));
  let truth=rels.map(rel=>attr.map(([a,b,c])=>rel===0?[enc(p0[a],b,c)]:rel===1?[enc(a,p1[a][b],c)]:rel===2?a===blocked?[]:branch[c].map(z=>enc(a,p2[b],z)):a===rareGroup&&rareColors.includes(b)?[enc(a,b,p3[a][b][c])]:[]));
  const rr=rng(seed+890003),destPerm=rels.map(()=>shuffle(ids,rr));
  if(family==="permuted")truth=truth.map((mat,j)=>mat.map(q=>q.map(n=>destPerm[j][n]).sort((a,b)=>a-b)));
  const order=shuffle(ids,rng(seed+290003)),train=order.slice(0,44),val=order.slice(44,52),test=order.slice(52),nonTest=train.concat(val).sort((a,b)=>a-b);
  check(new Set(order).size===N&&[0,1,2].every(k=>new Set(train.map(i=>attr[i][k])).size===4),"split");
  const samples=rels.map(rel=>{const pos=[],neg=[];for(const n of train)for(const y of train){const label=Number(truth[rel][n].includes(y));(label?pos:neg).push({r:rel,n,y,label})}check(pos.length>0&&neg.length>0,"training strata "+seed+" "+family+" "+rel);return{pos,neg}});
  const sr=rng(seed+390003),schedule=Array.from({length:epochs},()=>Array.from({length:batch},(_,j)=>{const rel=j%4,set=j%8<4?samples[rel].pos:samples[rel].neg;return set[Math.floor(sr()*set.length)]}));
  return{seed,family,truth,train,val,test,nonTest,samples,schedule,ruleParameters:{p0,p1,p2,branch,blocked,rareGroup,rareColors,p3,destPerm:family==="permuted"?destPerm:null}};
 }
 function features(n,y,mode){
  const s=attr[n],t=attr[y],f=[24];for(let i=0;i<3;i++)f.push(4*i+s[i],12+4*i+t[i]);
  if(mode!=="additive")for(let i=0;i<3;i++)f.push(25+16*i+4*s[i]+t[i]);
  if(mode==="conditional"){let k=0;for(let i=0;i<3;i++)for(let j=0;j<3;j++)if(i!==j){f.push(73+64*k+16*s[i]+4*s[j]+t[j]);k++}}
  return f;
 }
 const input=(n,y,r)=>[...attr[n].map((v,i)=>4*i+v),...attr[y].map((v,i)=>12+4*i+v),24+r];
 const fc=Object.fromEntries(["additive","pair","conditional"].map(m=>[m,ids.map(n=>ids.map(y=>features(n,y,m)))]));
 function fit(f,mode){
  const dense=mode.startsWith("dense"),H=dense?Number(mode.slice(5)):0,L=dense?0:mode==="additive"?25:mode==="pair"?73:457,P=dense?30*H+1:R*L,p=new Float64Array(P),m=new Float64Array(P),v=new Float64Array(P),g=new Float64Array(P),a=new Float64Array(H),rnd=rng(f.seed+490003+H);
  if(dense)for(let j=0;j<H;j++){for(let i=0;i<28;i++)p[30*j+i]=(2*rnd()-1)*Math.sqrt(6/(28+H));p[30*j+29]=(2*rnd()-1)*Math.sqrt(6/(H+1))}
  function logit(q){if(!dense){let z=0;for(const k of fc[mode][q.n][q.y])z+=p[q.r*L+k];return z}const x=input(q.n,q.y,q.r);let z=p[P-1];for(let j=0;j<H;j++){const b=30*j;let h=p[b+28];for(const i of x)h+=p[b+i];a[j]=Math.tanh(h);z+=p[b+29]*a[j]}return z}
  function loss(data){return mean(data.map(q=>{const z=logit(q);return Math.max(z,0)-q.label*z+Math.log1p(Math.exp(-Math.abs(z)))}))}
  function gradient(data){g.fill(0);for(const q of data){const d=(sig(logit(q))-q.label)/data.length;if(!dense){for(const k of fc[mode][q.n][q.y])g[q.r*L+k]+=d}else{g[P-1]+=d;const x=input(q.n,q.y,q.r);for(let j=0;j<H;j++){const b=30*j;g[b+29]+=d*a[j];const e=d*p[b+29]*(1-a[j]*a[j]);g[b+28]+=e;for(const i of x)g[b+i]+=e}}}}
  const small=f.schedule[0].slice(0,8);gradient(small);const gg=Array.from(g);let ge=0;for(let i=0;i<P;i++){const z=p[i],h=1e-5;p[i]=z+h;const up=loss(small);p[i]=z-h;const dn=loss(small);p[i]=z;ge=Math.max(ge,Math.abs((up-dn)/(2*h)-gg[i]))}check(ge<1e-7,"gradient");
  for(let t=1;t<=epochs;t++){gradient(f.schedule[t-1]);const c1=1-Math.pow(.9,t),c2=1-Math.pow(.999,t);for(let i=0;i<P;i++){m[i]=.9*m[i]+.1*g[i];v[i]=.999*v[i]+.001*g[i]*g[i];p[i]-=.02*(m[i]/c1)/(Math.sqrt(v[i]/c2)+1e-8)}}
  check(Array.from(p).every(Number.isFinite),"finite weights");
  return{mode,parameters:P,weights:Array.from(p),gradient_error:ge,steps:epochs,scores:rels.map(r=>ids.map(n=>ids.map(y=>sig(logit({r,n,y}))))),train_sample_loss:loss(f.schedule[epochs-1]),active_features:dense?7:mode==="additive"?7:mode==="pair"?10:16};
 }
 function symbolic(f){
  const rules=rels.map(r=>[0,1,2].map(k=>{
   const candidates=subsets.map(sub=>{const map={};for(const q of f.samples[r].pos){const key=sub.map(i=>attr[q.n][i]).join(":");map[key]=(map[key]||0)|(1<<attr[q.y][k])}const allows=q=>((map[sub.map(i=>attr[q.n][i]).join(":")]??15)&(1<<attr[q.y][k]))!==0;check(f.samples[r].pos.every(allows),"positive rule");return{sub,map,violations:f.samples[r].neg.filter(allows).length}});
   return candidates.sort((a,b)=>a.violations-b.violations||a.sub.length-b.sub.length||subsets.indexOf(a.sub)-subsets.indexOf(b.sub))[0];
  }));
  const scores=rels.map(r=>ids.map(n=>ids.map(y=>Number(rules[r].every((rule,k)=>((rule.map[rule.sub.map(i=>attr[n][i]).join(":")]??15)&(1<<attr[y][k]))!==0)))));
  return{mode:"symbolic",rules,scores,stored_masks:rules.flat().reduce((s,q)=>s+Object.keys(q.map).length,0)};
 }
 function truthScores(f){return rels.map(r=>ids.map(n=>ids.map(y=>Number(f.truth[r][n].includes(y)))))}
 function adjacency(s,dir,thr,policy,pool=ids){return rels.map(r=>ids.map(n=>{const score=y=>dir==="reverse"?s[r][y][n]:s[r][n][y];const a=pool.filter(y=>score(y)>=thr).sort((i,j)=>score(j)-score(i)||i-j);return policy==="top8"?a.slice(0,8):a}))}
 function compose(adj,n,seq){let out=[n];for(const r of seq){const set=new Set();for(const j of out)for(const y of adj[r][j])set.add(y);out=Array.from(set);if(!out.length)break}return out}
 function metrics(rows){
  let tp=0,fp=0,fn=0,exact=0,sumF=0,empty=0,emptyCorrect=0,multi=0,multiExact=0,multiRecall=0,nonempty=0,nonemptyRecall=0,returned=0,abstain=0,answeredExact=0;
  for(const q of rows){const t=new Set(q.truth),p=new Set(q.pred),hit=[...p].filter(y=>t.has(y)).length,f=(t.size+p.size)?2*hit/(t.size+p.size):1,ex=Number(hit===t.size&&hit===p.size);tp+=hit;fp+=p.size-hit;fn+=t.size-hit;sumF+=f;exact+=ex;returned+=Number(p.size>0);abstain+=Number(q.abstain===true);answeredExact+=q.abstain?0:ex;if(t.size===0){empty++;emptyCorrect+=Number(p.size===0)}else{nonempty++;nonemptyRecall+=hit/t.size}if(t.size>1){multi++;multiExact+=ex;multiRecall+=hit/t.size}}
  const n=rows.length;return{n,macro_f1:sumF/n,exact:exact/n,answered_exact:answeredExact/n,micro_precision:tp+fp?tp/(tp+fp):null,micro_recall:tp+fn?tp/(tp+fn):null,empty_n:empty,empty_specificity:empty?emptyCorrect/empty:null,false_nonempty:empty?1-emptyCorrect/empty:null,multi_n:multi,multi_exact:multi?multiExact/multi:null,multi_recall:multi?multiRecall/multi:null,nonempty_n:nonempty,nonempty_recall:nonempty?nonemptyRecall/nonempty:null,return_rate:returned/n,abstain_rate:abstain/n,tp,fp,fn};
 }
 function query(adj,truth,origins,sequences,dir,lookup=false){const rows=[];for(const n of origins)for(const sequence of sequences){const seq=dir==="reverse"?sequence.slice().reverse():sequence,t=compose(truth,n,seq),p=compose(adj,n,seq);rows.push({n,sequence,depth:seq.length,truth:t,pred:p,abstain:lookup&&p.length===0})}return rows}
 function evaluate(f,model,dir){
  const ts=truthScores(f),valTruth=adjacency(ts,dir,.5,"full",f.nonTest),testTruth=adjacency(ts,dir,.5,"full"),fixed=!modes.includes(model.mode);
  const calibration=fixed?[{threshold:.5}]:thresholds.map(threshold=>{const adj=adjacency(model.scores,dir,threshold,"full",f.nonTest),m=metrics(query(adj,valTruth,f.val,primitive,dir));return{threshold,macro_f1:m.macro_f1,exact:m.exact}}).sort((a,b)=>b.macro_f1-a.macro_f1||b.exact-a.exact||b.threshold-a.threshold);
  const threshold=calibration[0].threshold,results={};
  for(const policy of (fixed?["full"]:["full","top8"])){
   const adj=adjacency(model.scores,dir,threshold,policy),one=query(adj,testTruth,f.test,primitive,dir,model.mode==="lookup"),paths=query(adj,testTruth,f.test,seqs,dir,model.mode==="lookup"),pm=metrics(one),cm=metrics(paths);
   check(Number.isFinite(pm.macro_f1)&&Number.isFinite(cm.macro_f1),"finite metrics");
   results[policy]={primitive:pm,composition:cm,depth2:metrics(paths.filter(q=>q.depth===2)),depth3:metrics(paths.filter(q=>q.depth===3)),per_relation:rels.map(r=>metrics(one.filter(q=>q.sequence[0]===r))),per_sequence:seqs.map(seq=>({seq,...metrics(paths.filter(q=>q.sequence.join(":")===seq.join(":")))}))};
  }
  return{threshold,calibration,results};
 }
 const runs=[],fixtures=[];
 for(const family of families)for(const seed of seeds){
  const f=fixture(seed,family),trainSet=new Set(f.train);
  fixtures.push({family,seed,train:f.train,val:f.val,test:f.test,ruleParameters:f.ruleParameters,truth:f.truth,positive_counts:f.samples.map(q=>q.pos.length),negative_counts:f.samples.map(q=>q.neg.length)});
  const lookupScores=rels.map(r=>ids.map(n=>ids.map(y=>Number(trainSet.has(n)&&trainSet.has(y)&&f.truth[r][n].includes(y)))));
  const models=modes.map(m=>fit(f,m));models.push(symbolic(f),{mode:"lookup",scores:lookupScores},{mode:"oracle",scores:truthScores(f)});
  for(const model of models){const result={};for(const d of directions)result[d]=evaluate(f,model,d);const {scores,...rest}=model;runs.push({family,seed,...rest,result})}
 }
 const fields=["macro_f1","exact","answered_exact","micro_precision","micro_recall","empty_specificity","multi_exact","multi_recall","nonempty_recall","return_rate","abstain_rate"],summary=[],paired=[];
 const find=(f,m,s)=>runs.find(q=>q.family===f&&q.mode===m&&q.seed===s);
 for(const family of families)for(const mode of [...modes,"symbolic","lookup","oracle"])for(const dir of directions)for(const policy of (modes.includes(mode)?["full","top8"]:["full"])){
  const a=seeds.map(s=>find(family,mode,s)),rr=a.map(q=>q.result[dir].results[policy]);const agg=k=>Object.fromEntries(fields.map(field=>[field,stats(rr.map(q=>q[k][field]))]));
  summary.push({family,mode,direction:dir,policy,parameters:a[0].parameters??null,stored_masks:mode==="symbolic"?stats(a.map(q=>q.stored_masks)):null,thresholds:a.map(q=>q.result[dir].threshold),primitive:agg("primitive"),composition:agg("composition"),depth2:agg("depth2"),depth3:agg("depth3"),rare_relation:Object.fromEntries(fields.map(field=>[field,stats(rr.map(q=>q.per_relation[3][field]))]))});
 }
 for(const family of families)for(const dir of directions)for(const [a,b,ap,bp] of [["pair","additive","full","full"],["conditional","pair","full","full"],["conditional","dense56","full","full"],["conditional","symbolic","full","full"],["dense56","dense16","full","full"],...modes.map(m=>[m,m,"top8","full"])]){
  const x=seeds.map(s=>find(family,a,s).result[dir].results[ap]),y=seeds.map(s=>find(family,b,s).result[dir].results[bp]),effects={};
  for(const task of ["primitive","composition"])for(const k of ["macro_f1","exact","multi_recall","empty_specificity"]){const d=x.map((q,i)=>q[task][k]===null||y[i][task][k]===null?null:q[task][k]-y[i][task][k]).filter(z=>z!==null);effects[task+"_"+k]={...stats(d),wins:d.filter(z=>z>1e-12).length,ties:d.filter(z=>Math.abs(z)<1e-12).length}}
  paired.push({family,direction:dir,variant:a,control:b,variant_policy:ap,control_policy:bp,effects});
 }
 check(runs.length===80&&runs.filter(q=>modes.includes(q.mode)).length===50&&runs.filter(q=>q.mode==="oracle").every(q=>directions.every(d=>q.result[d].results.full.primitive.exact===1&&q.result[d].results.full.composition.exact===1)),"coverage/oracle");
 return{experiment:"RAAN-0009B",date:"2026-12-07",parent_commit:"64f1b1cfde29b009368c708352f1c1c7fb05afb8",protocol_commit:"940acb317800096883338d615fad58611b2b24fd",design:{seeds,families,entities:N,attributes:3,values_per_attribute:4,relations:R,epochs,batch,train_entities:44,val_entities:8,test_entities:12,thresholds,seqs,models:modes,policies:["full","top8"],precision:"Float64",training:"4 positives and 4 negatives per relation per step, train x train only"},checks:{trained_models:50,symbolic_models:10,graph_instances:10,optimizer_steps:60000,sampled_training_pairs:1920000,summary_cells:summary.length,max_gradient_error:Math.max(...runs.filter(q=>q.gradient_error!==undefined).map(q=>q.gradient_error)),split_disjoint:true,oracle_exact:true,finite:true},summary,paired,fixtures,runs,limits:["Synthetic categorical attributes and hand-designed rule families; templates favor some teachers; no natural-language semantic grounding or unknown attribute values. Each graph trained separately. Permuted destinations preserve source gates and degrees but destroy attribute structure.","Validation uses only non-test endpoints and 52 candidates vs 64 test candidates; threshold selection differs in pool size. Balanced sampling scores not calibrated probabilities. Macro F1 credits empty/empty; report nonempty recall, multi-answer recall and empty specificity separately.","Reverse is transpose of membership scorer, not independently learned inverse. Compose only predicted adjacency; predicted empty is not proof of absence. Lookup abstains on every test start; raw set F1 credits empty/empty, answered_exact excludes abstention. Symbolic constraints back off unknown antecedents and have no explicit source gate.","Top8 truncates after scoring all candidates, not actual scoring savings. Weight counts exclude feature cache, adjacency, optimizer, metadata. No measured hardware timing or RSS; five seeds descriptive."]};
}
console.log(JSON.stringify(campaign(),null,2));
