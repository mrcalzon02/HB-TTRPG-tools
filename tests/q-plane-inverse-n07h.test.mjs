import * as K from '../tools/q-plane/kernel.mjs';
import * as M from '../tools/q-plane/inverse-compact-dynamic-phase.mjs';
import * as D from '../tools/q-plane/inverse-compact-dynamic.mjs';
import * as F from '../tools/q-plane/inverse-compact-phase.mjs';
function verify(K,M,D,F){
 const {rat,add,sub,mul,div,neg,fmt,parseRational}=K,Z=rat(0n),O=rat(1n),T=rat(2n),q=x=>parseRational(x),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),dot=(a,b)=>a.reduce((s,x,i)=>add(s,mul(q(x),q(b[i]))),Z),scale=(v,c)=>v.map(x=>fmt(mul(q(x),c))),plus=(a,b)=>a.map((x,i)=>fmt(add(q(x),q(b[i])))),minus=(a,b)=>a.map((x,i)=>fmt(sub(q(x),q(b[i])))),mv=(A,v)=>A.map(row=>fmt(dot(row,v))),tr=A=>A.map((_,i)=>A.map(row=>row[i])),zeros=n=>Array(n).fill("0"),ident=n=>Array.from({length:n},(_,i)=>Array.from({length:n},(_,j)=>i===j?"1":"0")),zeroMat=n=>Array.from({length:n},()=>zeros(n)),counts={};
 function check(k,b){if(!b)throw Error(k);counts[k]=(counts[k]??0)+1}
 let seed=0x514e3768;function next(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed}const val=()=>fmt(rat(BigInt(next()%9)-4n,BigInt(next()%3+1))),pos=()=>fmt(rat(BigInt(next()%5+1),BigInt(next()%3+1))),vec=n=>Array.from({length:n},val),skew=n=>{const A=zeroMat(n);for(let i=0;i+1<n;i++){A[i][i+1]=val();A[i+1][i]=fmt(neg(q(A[i][i+1])))}return A};
 for(const n of [1,2,3,4,8,16,32])for(let j=0;j<20;j++){
  const s={id:"N07h",frame:"absolute",unit:"declared",dimension:n,scale:pos()},C=vec(n),x=j%4===0?zeros(n):vec(n);if(j%4!==0&&x.every(x=>x==="0"))x[0]="1";
  const Q=ident(n);for(let i=0;i+1<n;i+=2){Q[i][i]="3/5";Q[i][i+1]="-4/5";Q[i+1][i]="4/5";Q[i+1][i+1]="3/5"}if(j%7===0)Q[0]=scale(Q[0],neg(O));
  const f={center:C,velocity:vec(n),acceleration:vec(n),scaleVelocity:val(),scaleAcceleration:val(),orientation:Q,angularVelocity:skew(n),angularAcceleration:skew(n)},src={position:plus(C,x),velocity:vec(n),acceleration:vec(n)},model={mass:pos(),force:vec(n)},h=M.transform(s,f,src,model),u=h.compact,z=h.normalizedBody;
  check("valid dynamic phase",h.status==="ok");check("source momentum recovered",eq(h.recoveredSource.momentum,h.source.momentum));check("source momentum rate recovered",eq(h.recoveredSource.momentumRate,h.source.momentumRate));
  check("compact momentum tangent",fmt(dot(u.position,u.momentum))==="0");check("differentiated tangency",fmt(add(dot(u.position,u.momentumRate),dot(u.velocity,u.momentum)))==="0");check("kinetic invariant",h.energy.sourceKinetic===h.energy.compactPhysicalKinetic);
  check("physical residual power",h.power.sourceResidual===h.power.transportedResidual);check("canonical pairing physical velocity",fmt(dot(u.momentum,u.transportedPhysicalVelocity))===fmt(dot(h.source.momentum,src.velocity)));
  const fixed={...s,scale:"1"},g=F.variation(fixed,{position:z.position,momentum:z.momentum},{position:z.velocity,momentum:z.momentumRate});
  check("normalized fixed phase position",eq(g.compact.position,u.position));check("normalized fixed phase momentum",eq(g.compact.momentum,u.momentum));check("normalized fixed phase momentum rate",eq(g.variation.momentum,u.momentumRate));check("normalized fixed phase velocity",eq(g.variation.position,u.velocity));
  const predicted=M.transform(s,f,{...src,acceleration:scale(model.force,div(O,q(model.mass)))},model);
  check("model momentum rate state substitution",eq(u.modelMomentumRate,predicted.compact.momentumRate));
  const resBody=scale(mv(tr(Q),h.source.forceResidual),q(s.scale)),res=F.phase(fixed,{position:z.position,velocity:zeros(n),momentum:resBody,mass:model.mass});
  check("residual cotangent lift",eq(u.momentumRateResidual,res.compact.momentum));
  const body=h.bodyJet[0],lambda=div(q(f.scaleVelocity),q(s.scale)),frameV=plus(f.velocity,mv(Q,plus(mv(f.angularVelocity,body),scale(body,lambda))));
  check("Hamiltonian drift source expression",h.energy.hamiltonianDrift===fmt(neg(dot(h.source.momentum,frameV))));
  const old=D.transform(s,f,src,model);check("N07c preserved",eq([u.position,u.velocity,u.acceleration],[old.compact.position,old.compact.velocity,old.compact.acceleration]));
  if(j%4===0){check("pole momentum finite analytic",h.ordinaryInverse.status==="undefined-at-pole"&&eq(u.momentum,[...scale(z.momentum,neg(div(O,T))),"0"]));}
 }
 const s={id:"control",frame:"absolute",unit:"m",dimension:2,scale:"1"},f={center:["2","0"],velocity:["1","0"],acceleration:zeros(2),scaleVelocity:"1",scaleAcceleration:"0",orientation:ident(2),angularVelocity:[["0","-1"],["1","0"]],angularAcceleration:zeroMat(2)},src={position:["2","0"],velocity:["3","0"],acceleration:zeros(2)},model={mass:"2",force:zeros(2)};
 const h=M.transform(s,f,src,model);
 check("analytic mixed pole momentum",eq(h.compact.momentum,["-3","0","0"]));check("analytic mixed pole momentum rate",eq(h.compact.momentumRate,["-3","3","-12"]));check("analytic drift energy",h.energy.sourceKinetic==="9"&&h.energy.hamiltonianDrift==="-6"&&h.energy.hamiltonianKineticPlusDrift==="3");
 const still=M.transform(s,f,{...src,velocity:zeros(2)},model);check("stationary physical momentum",eq(still.compact.momentum,zeros(3))&&eq(still.compact.momentumRate,zeros(3))&&still.energy.hamiltonianDrift==="0");
 check("invalid mass",M.transform(s,f,src,{...model,mass:"0"}).status==="invalid");check("invalid scale",M.transform({...s,scale:"0"},f,src,model).status==="invalid");
 return {fixtures:140,poleFixtures:35,counts,assertions:Object.values(counts).reduce((a,b)=>a+b,0)};
}
console.log(JSON.stringify(verify(K,M,D,F)));
