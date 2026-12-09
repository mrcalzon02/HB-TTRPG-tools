import * as K from '../tools/q-plane/kernel.mjs';
import * as A from '../tools/q-plane/inverse-spline-audit.mjs';
function verify(K,A){
 const {rat,add,sub,mul,div,neg,fmt,parseRational}=K,Z=rat(0n),O=rat(1n),T=rat(2n),q=x=>parseRational(x),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),dot=(a,b)=>a.reduce((s,x,i)=>add(s,mul(q(x),q(b[i]))),Z),scale=(v,c)=>v.map(x=>fmt(mul(q(x),c))),evalP=(p,t)=>p.reduceRight((s,x)=>add(mul(s,t),q(x)),Z),counts={};
 function check(k,b){if(!b)throw Error(k);counts[k]=(counts[k]??0)+1}
 let seed=0x514e3643;function next(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed}const val=()=>fmt(rat(BigInt(next()%9)-4n,BigInt(next()%3+1))),pos=()=>fmt(rat(BigInt(next()%5+1),BigInt(next()%3+1))),vec=n=>Array.from({length:n},val);
 for(const n of [1,2,3,4,8,16,32])for(let j=0;j<20;j++){
  const scope={id:"N06c",frame:"test",unit:"declared",dimension:n,scale:pos()},center=vec(n),duration=pos(),coefficients=Array.from({length:n},()=>vec(4));coefficients[0]=[fmt(add(q(center[0]),rat(2n))),"1","0","0"];
  const seg={center,duration,coefficients},model={mass:pos(),stiffness:val(),force:vec(n)},a=A.audit(scope,seg,model);
  check("valid global audit",a.status==="ok");check("pole-free certificate",a.poleClassification==="pole-free");
  const e=a.energyCoefficients,w=a.residualPowerCoefficients,L=Math.max(e.length-1,w.length);
  for(let i=0;i<L;i++)check("polynomial work-energy coefficient",fmt(div(mul(q(e[i+1]??"0"),rat(BigInt(i+1))),q(duration)))===fmt(q(w[i]??"0")));
  for(const t of ["0","1/3","1"]){
   const s=A.sample(scope,seg,model,t);check("valid sample",s.status==="ok"&&s.inverseStatus==="ok");const u=s.source,b=s.inverse,r=dot(u.position,u.position),c=div(mul(q(scope.scale),q(scope.scale)),r),reflect=v=>v.map((x,i)=>fmt(sub(div(mul(mul(T,q(u.position[i])),dot(u.position,v)),r),q(x))));
   check("point energy matches global polynomial",u.energy===fmt(evalP(e,q(t))));check("Hamiltonian energy agreement",u.energy===b.modelEnergy);
   check("point residual matches global polynomial",eq(u.forceResidual,a.forceResidualCoefficients.map(p=>fmt(evalP(p,q(t))))));
   check("source residual power",u.residualPower===fmt(dot(u.velocity,u.forceResidual)));
   check("acceleration residual transforms as tangent",eq(b.accelerationResidual,scale(reflect(u.forceResidual),div(c,q(model.mass)))));
   check("momentum derivative residual transforms as covector",eq(b.momentumRateResidual,scale(reflect(u.forceResidual),div(O,c))));
   check("residual power chart invariant",fmt(dot(b.velocity,b.momentumRateResidual))===u.residualPower);
  }
 }
 const s={id:"control",frame:"test",unit:"m",dimension:2,scale:"1"},seg={center:["0","0"],duration:"2",coefficients:[["2","6","4"],["1"]]},m={mass:"2",stiffness:"0",force:["4","0"]};
 const a=A.audit(s,seg,m);check("constant-force exact full segment",a.forceAgreementEverywhere&&a.energyConstant);
 const b=A.audit(s,{...seg,duration:"1"},m);check("wrong duration invalidates model",!b.forceAgreementEverywhere&&!b.energyConstant);
 const free={center:["0","0"],duration:"1",coefficients:[["2","1"],["1"]]},perp={mass:"1",stiffness:"0",force:["0","1"]};
 const blind=A.audit(s,free,perp);check("constant energy does not establish dynamics",blind.energyConstant&&!blind.forceAgreementEverywhere);
 const crossing={center:["0","0"],duration:"1",coefficients:[["-1","2"],["0"]]},zero={mass:"1",stiffness:"0",force:["0","0"]};
 check("pole classification independent of force consistency",A.audit(s,crossing,zero).poleClassification==="pole-intersecting"&&A.audit(s,crossing,zero).forceAgreementEverywhere);
 const p=A.sample(s,crossing,zero,"1/2");check("source survives pole",p.status==="ok"&&p.inverseStatus==="undefined-at-pole"&&eq(p.source.velocity,["2","0"]));
 check("off-pole sample of crossing remains local",A.sample(s,crossing,zero,"1/4").inverseStatus==="ok");
 check("invalid duration",A.audit(s,{...seg,duration:"0"},m).status==="invalid");
 check("out-of-domain progression",A.sample(s,seg,m,"2").status==="undefined");
 const shifted={...seg,center:["10","-3"],coefficients:[["12","6","4"],["-2"]]};
 check("fixed center translation covariance",eq(A.sample(s,seg,m,"1/3").source,A.sample(s,shifted,m,"1/3").source));
 // A degree-2 residual can vanish at both endpoints while remaining nonzero inside.
 const hidden={center:["0","0"],duration:"1",coefficients:[["2","-1","1"],["1"]]},hm={mass:"1",stiffness:"1",force:["4","1"]};
 check("endpoint-only false acceptance",A.sample(s,hidden,hm,"0").source.forceResidual.every(v=>v==="0")&&A.sample(s,hidden,hm,"1").source.forceResidual.every(v=>v==="0")&&!A.audit(s,hidden,hm).forceAgreementEverywhere);
 return {fixtures:140,samples:420,counts,assertions:Object.values(counts).reduce((a,b)=>a+b,0)};
}
console.log(JSON.stringify(verify(K,A)));
