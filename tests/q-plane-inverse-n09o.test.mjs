import * as K from '../tools/q-plane/kernel.mjs';
import * as M from '../tools/q-plane/phase-chart-transport.mjs';
import * as P from '../tools/q-plane/inverse-compact-phase.mjs';
import * as C from '../tools/q-plane/inverse-phase-uncertainty.mjs';
function verify(K,M,P,C){
 const {rat,add,sub,mul,fmt,parseRational,cmp}=K,Z=rat(0n),q=x=>parseRational(x),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),counts={};
 function check(k,b){if(!b)throw Error(k);counts[k]=(counts[k]??0)+1}
 const zeros=n=>Array(n).fill("0"),scope=n=>({id:"N09o",frame:"absolute",unit:"declared",dimension:n}),chart=(n,id,a,shift)=>({id,frame:"absolute",scale:a,center:Array.from({length:n},(_,i)=>i===0?shift:"0")}),relative=(X,c)=>X.map((x,i)=>fmt(sub(q(x),q(c.center[i])))),sc=(s,c)=>({...s,scale:c.scale}),state=(r)=>({position:r.compact.position,momentum:r.compact.momentum}),matrix=(n,m,f)=>Array.from({length:n},(_,i)=>Array.from({length:m},(_,j)=>f(i,j)));
 let fixtures=0,metrics=[];
 for(const n of [1,2,3,4,8,16,32])for(let j=0;j<2;j++){
  fixtures++;const s=scope(n),from=chart(n,"a","1","0"),to=chart(n,"b",j?"3/2":"2",j?"1":"-1/2"),X=Array.from({length:n},(_,i)=>i===0?j?"1":"2":i===1?"1/3":"0"),p=Array.from({length:n},(_,i)=>i===0?"1/2":i===1?"-2/3":"0"),k=2*n,l=2*(n+1);
  const modes=[Array.from({length:k},(_,i)=>i===0?"1":i===n?"2":"0"),Array.from({length:k},(_,i)=>i===k-1?"1/3":"0")],cov=matrix(k,k,(i,j)=>fmt(modes.reduce((s,v)=>add(s,mul(q(v[i]),q(v[j]))),Z)));
  const f=C.propagate(sc(s,from),{position:relative(X,from),momentum:p},cov),t=C.propagate(sc(s,to),{position:relative(X,to),momentum:p},cov);
  const h=M.local(s,{from,to,state:state(f),covariance:f.compact.covariance});
  check("local exact success",h.status==="ok");check("independent target covariance",eq(h.target.covariance,t.compact.covariance)&&eq(h.target.position,t.compact.position)&&eq(h.target.momentum,t.compact.momentum));
  check("physical covariance and state preserved",eq(h.physical.covariance,cov)&&eq(h.physical.position,X)&&eq(h.physical.momentum,p));check("covariance rank preserved",h.target.rank===f.source.covarianceRank&&h.physical.rank===h.source.rank);
  check("exact local roundtrip",eq(h.roundtripCovariance,f.compact.covariance));
  const rev=M.local(s,{from:to,to:from,state:{position:h.target.position,momentum:h.target.momentum},covariance:h.target.covariance});
  check("reverse independent call",rev.status==="ok"&&eq(rev.target.covariance,f.compact.covariance)&&eq(rev.target.position,f.compact.position)&&eq(rev.target.momentum,f.compact.momentum));
  const same=M.local(s,{from,to:from,state:state(f),covariance:f.compact.covariance});check("same chart identity on tangent support",same.status==="ok"&&eq(same.target.covariance,f.compact.covariance));
  check("local limits explicit",h.limitations.firstOrderOnly&&!h.limitations.finiteDistributionExact&&!h.limitations.timeEvolutionIncluded);
  const sourceAtoms=[],targetAtoms=[];
  for(let i=0;i<3;i++){const x=X.map((v,j)=>j===0?fmt(add(q(v),rat(BigInt(i-1),4n))):v),pp=p.map((v,j)=>j===0?fmt(add(q(v),rat(BigInt(i-1),3n))):v);
   const a=P.phase(sc(s,from),{position:relative(x,from),momentum:pp,velocity:zeros(n),mass:"1"}),b=P.phase(sc(s,to),{position:relative(x,to),momentum:pp,velocity:zeros(n),mass:"1"});
   sourceAtoms.push({id:"s"+i,weight:String(i+1),...state(a)});targetAtoms.push(state(b));
  }
  const e=M.ensemble(s,{from,to,samples:sourceAtoms});
  check("finite atom exact target",e.status==="ok"&&e.samples.every((a,i)=>eq(a.target,targetAtoms[i])));check("weights preserved",e.weightTotal==="6"&&eq(e.samples.map(a=>a.normalizedWeight),["1/6","1/3","1/2"]));
  check("finite constraint balances",e.constraintBalances.source.sphere==="1"&&e.constraintBalances.target.sphere==="1"&&e.constraintBalances.source.tangency==="0"&&e.constraintBalances.target.tangency==="0");
  const er=M.ensemble(s,{from:to,to:from,samples:e.samples.map(a=>({id:a.id,weight:a.weight,...a.target}))});
  check("finite atom roundtrip",er.status==="ok"&&eq(er.target,e.source)&&eq(er.physical,e.physical)&&er.samples.every((a,i)=>eq(a.target,{position:sourceAtoms[i].position,momentum:sourceAtoms[i].momentum})));
  if(n===2)metrics.push({fixture:j,rank:h.target.rank,physicalCovariance:h.physical.covariance,sourceFiniteMean:e.source.meanPosition,targetFiniteMean:e.target.meanPosition,physicalFiniteMean:e.physical.meanPosition});
 }
 const s=scope(2),from=chart(2,"a","1","0"),to=chart(2,"b","2","1"),st={position:["0","0","1"],momentum:["0","0","0"]},zero=matrix(6,6,()=>"0");
 check("zero covariance pole allowed",M.local(s,{from,to,state:st,covariance:zero}).status==="ok");
 const normal=matrix(6,6,(i,j)=>i===2&&j===2?"1":"0");
 check("normal covariance rejected",M.local(s,{from,to,state:st,covariance:normal}).code==="covariance-not-tangent");
 const badPsd=matrix(6,6,(i,j)=>i===0&&j===0?"-1":"0");check("non PSD rejected",M.local(s,{from,to,state:st,covariance:badPsd}).code==="covariance-not-psd");
 check("source infinity rejected",M.local(s,{from,to,state:{...st,position:["0","0","-1"]},covariance:zero}).code==="source-infinity");
 check("chart provenance conflict",M.local(s,{from,to:{...to,id:from.id},state:st,covariance:zero}).code==="chart-id-conflict");
 check("frame mismatch",M.local(s,{from,to:{...to,frame:"other"},state:st,covariance:zero}).code==="chart-domain");
 check("duplicate atoms rejected",M.ensemble(s,{from,to,samples:[{id:"x",weight:"1",...st},{id:"x",weight:"1",...st}]}).code==="sample-record");
 check("deterministic",eq(M.local(s,{from,to,state:st,covariance:zero}),M.local(s,{from,to,state:st,covariance:zero})));
 return {fixtures,assertions:Object.values(counts).reduce((a,b)=>a+b,0),counts,metrics};
}
console.log(JSON.stringify(verify(K,M,P,C)));
