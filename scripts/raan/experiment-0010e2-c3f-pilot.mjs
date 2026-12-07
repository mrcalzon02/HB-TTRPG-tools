// RAAN C3f direct relational graph edit experiment, standalone Node.js
function run(){
const seeds=[17,103,251,409,701],families=["add","subtract","mixed"],modes=["add_only","subtract_only","reweight_only","mixed_evolution","mixed_random"],budget=64,vals=[-1,-.5,0,.5,1];
function rng(seed){let s=seed>>>0;return ()=>{s=(Math.imul(s,1664525)+1013904223)>>>0;return s/4294967296}}
const pick=(a,r)=>a[Math.floor(r()*a.length)], key=w=>w.join(","), mean=a=>a.reduce((s,x)=>s+x,0)/a.length;
function out(w,x){let h=[];for(let j=0;j<4;j++){let z=0;for(let i=0;i<4;i++)z+=w[4*j+i]*x[i];h.push(Math.tanh(z));}return [h[0]-.7*h[1]+.6*h[2]+.3*h[3],h[2]-.8*h[3]];}
const rows=[];
for(const seed of seeds){
 const r=rng(seed),base=Array(16).fill(0);
 for(let j=0;j<4;j++){const a=Math.floor(r()*4),b=(a+1+Math.floor(r()*3))%4;for(const i of [a,b])base[4*j+i]=pick(vals.filter(v=>v!==0),r);}
 const zeros=base.map((v,i)=>v===0&&i<8?i:-1).filter(i=>i>=0),non=base.map((v,i)=>v!==0&&i<8?i:-1).filter(i=>i>=0);
 const xgen=(s,n)=>{let q=rng(s);return Array.from({length:n},()=>Array.from({length:4},()=>4*q()-2));};
 const searchX=xgen(seed+10000,64),testX=xgen(seed+20000,256);
 for(let f=0;f<families.length;f++){
 const family=families[f],t=base.slice(),tr=rng(seed+30000+f*1000), zz=zeros.slice(),nn=non.slice();
 function change(a,op){let i=pick(a,tr);a.splice(a.indexOf(i),1);t[i]=op==="delete"?0:pick(vals.filter(v=>v!==0&&v!==t[i]),tr);}
 if(family==="add"){change(zz,"add");change(zz,"add");}else if(family==="subtract"){change(nn,"delete");change(nn,"delete");}else{change(zz,"add");change(nn,"delete");change(nn,"reweight");}
 const fixture=x=>x.map(v=>({x:v,target:out(t,v)[0],old:out(base,v)[1]})),search=fixture(searchX),test=fixture(testX);
 function score(w,data){let a=0,b=0;for(const d of data){let p=out(w,d.x);a+=(p[0]-d.target)**2;b+=(p[1]-d.old)**2;}return {target_mse:a/data.length,old_mse:b/data.length};}
 function neighbors(w,mode,seen){const ns=[];for(let i=0;i<16;i++)for(const v of vals){if(v===w[i])continue;const type=w[i]===0?"add":v===0?"subtract":"reweight";if(mode.endsWith("_only")&&mode!==type+"_only")continue;const a=w.slice();a[i]=v;if(!seen.has(key(a)))ns.push({w:a,edge:i,from:w[i],to:v,type});}return ns;}
 for(let m=0;m<modes.length;m++){
 const mode=modes[m],q=rng(seed+40000+f*1000+m*101),seen=new Set([key(base)]),archive=[{w:base.slice(),...score(base,search),parent:null,edit:null}],lineage=[];
 for(let k=0;k<budget;k++){
 const sorted=archive.map((a,i)=>({a,i})).sort((a,b)=>a.a.target_mse-b.a.target_mse||a.i-b.i);
 const pool=mode==="mixed_random"?sorted:sorted.slice(0,8);
 let choices=pool.map(p=>({p,n:neighbors(p.a.w,mode,seen)})).filter(p=>p.n.length);
 if(!choices.length)choices=sorted.map(p=>({p,n:neighbors(p.a.w,mode,seen)})).filter(p=>p.n.length);
 if(!choices.length)break;
 const choice=pick(choices,q),e=pick(choice.n,q);seen.add(key(e.w));let a={w:e.w,...score(e.w,search),parent:choice.p.i,edit:{edge:e.edge,from:e.from,to:e.to,type:e.type}};archive.push(a);
 lineage.push({id:archive.length-1,parent:a.parent,edit:a.edit,target_mse:a.target_mse,old_mse:a.old_mse});
 }
 const best=archive.reduce((a,b)=>b.target_mse<a.target_mse?b:a),counts={added:0,removed:0,reweighted:0};for(let i=0;i<16;i++)if(best.w[i]!==base[i])counts[base[i]===0?"added":best.w[i]===0?"removed":"reweighted"]++;
 rows.push({seed,family,mode,base_weights:base,target_weights:t,winner_weights:best.w,baseline:score(base,test),search:score(best.w,search),test:score(best.w,test),edits:counts,unique_proposals:archive.length-1,lineage});
 }
 }
}
const summary=families.flatMap(family=>modes.map(mode=>{let a=rows.filter(r=>r.family===family&&r.mode===mode);return {family,mode,baseline_rmse:Math.sqrt(mean(a.map(r=>r.baseline.target_mse))),target_rmse:Math.sqrt(mean(a.map(r=>r.test.target_mse))),old_rmse:Math.sqrt(mean(a.map(r=>r.test.old_mse))),exact_recoveries:a.filter(r=>r.test.target_mse<1e-24).length,mean_add:mean(a.map(r=>r.edits.added)),mean_remove:mean(a.map(r=>r.edits.removed)),mean_reweight:mean(a.map(r=>r.edits.reweighted)),proposals:a.reduce((s,r)=>s+r.unique_proposals,0)};}));
if(rows.length!==75||rows.some(r=>r.unique_proposals!==budget||!Number.isFinite(r.test.target_mse)))throw Error("budget or finite check failed");
return {experiment:"RAAN-0010E2-C3f-pilot",seeds,budget,design:{hidden_nodes:4,input_features:4,weight_alphabet:vals,discovery_inputs:64,confirmation_inputs:256,target_families:families,selection:"minimum discovery target MSE, top-eight archive parent pool vs uniform archive parent, one unseen edge mutation per proposal; old task measured but not selected",controls:"fixed graph and readout; no gradient training, no crossover; teacher weights used only to generate target outputs; target edits confined to first two nodes but search may edit all nodes",limitations:"synthetic fixed circuits; known discrete alphabet; no real multimodal, hardware, or LLM claim; random archive search is not uniform global genotype sampling"},checks:{runs:rows.length,unique_proposals:rows.reduce((s,r)=>s+r.unique_proposals,0),fresh_evaluations:rows.length*256,passed:true},summary,rows};
}
console.log(JSON.stringify(run(),null,2));
