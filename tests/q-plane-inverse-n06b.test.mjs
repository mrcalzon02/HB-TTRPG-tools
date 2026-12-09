import * as K from '../tools/q-plane/kernel.mjs';
import * as M from '../tools/q-plane/inverse-hamiltonian.mjs';
import * as Phase from '../tools/q-plane/inverse-phase.mjs';
import * as Metrics from '../tools/q-plane/dual-metrics.mjs';
function verify(K,M,Phase,Metrics){
 const {rat,add,sub,mul,div,neg,cmp,fmt,parseRational}=K,Z=rat(0n),O=rat(1n),T=rat(2n),counts={};function check(k,b){if(!b)throw Error(k);counts[k]=(counts[k]??0)+1}
 const q=x=>parseRational(x),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),dot=(a,b)=>a.reduce((s,x,i)=>add(s,mul(q(x),q(b[i]))),Z),scale=(a,s)=>a.map(x=>fmt(mul(q(x),s))),plus=(a,b)=>a.map((x,i)=>fmt(add(q(x),q(b[i])))),minus=(a,b)=>a.map((x,i)=>fmt(sub(q(x),q(b[i]))));
 let seed=0x514e3642;function rand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed}const value=()=>fmt(rat(BigInt(rand()%13)-6n,BigInt(rand()%5+1))),vec=n=>Array.from({length:n},value),pos=()=>fmt(rat(BigInt(rand()%5+1),BigInt(rand()%4+1)));
 for(const n of [1,2,3,4,8,16,32]){
  for(let j=0;j<40;j++){
   const s={id:"N06b",frame:"center-relative",unit:"declared",dimension:n,scale:pos()},m=pos(),k=j%4===0?"0":value(),f=j%4===0?Array(n).fill("0"):vec(n),x=vec(n),p=vec(n);if(x.every(a=>a==="0"))x[0]="1";
   const v=scale(p,div(O,q(m))),force=minus(f,scale(x,q(k))),acc=scale(force,div(O,q(m)));
   const l=Phase.phase(s,{position:x,velocity:v,momentum:p});check("N06 lift available",l.status==="ok");
   const h=M.evaluate(s,{mass:m,stiffness:k,force:f},{position:l.inverse.position,momentum:l.inverse.momentum});check("valid evaluation",h.status==="ok");
   check("source state recovered",eq(h.source,{position:x,momentum:p,velocity:v,force,acceleration:acc}));
   check("kinetic invariant",h.energy.kinetic===fmt(div(dot(p,p),mul(T,q(m)))));
   check("potential invariant",h.energy.potential===fmt(sub(div(mul(q(k),dot(x,x)),T),dot(f,x))));
   const diff=Phase.phaseVariation(s,x,p,v,force);check("Hamiltonian velocity agrees with phase lift",eq(h.inverse.velocity,diff.dx));check("Hamiltonian momentum rate agrees with phase lift",eq(h.inverse.momentumRate,diff.dp));
   const jet=Metrics.curveJet(s,x,v,acc);check("Hamiltonian acceleration agrees with N04 jet",eq(h.inverse.acceleration,jet.inverse.acceleration));
   const free=Metrics.curveJet(s,x,v,Array(n).fill("0"));check("geometric acceleration equals zero-force jet",eq(h.inverse.accelerationGeometric,free.inverse.acceleration));check("physical acceleration residual",eq(h.inverse.accelerationPhysical,minus(jet.inverse.acceleration,free.inverse.acceleration)));
   check("acceleration decomposition",eq(plus(h.inverse.accelerationPhysical,h.inverse.accelerationGeometric),h.inverse.acceleration));check("momentum rate decomposition",eq(plus(h.inverse.momentumRatePhysical,h.inverse.momentumRateGeometric),h.inverse.momentumRate));
   check("source power balance",cmp(sub(dot(v,force),dot(force,v)),Z)===0);
   if(j%4===0){check("free physical acceleration zero",h.inverse.accelerationPhysical.every(a=>a==="0"));check("free physical momentum rate zero",h.inverse.momentumRatePhysical.every(a=>a==="0"))}
  }
 }
 const s={id:"free",frame:"center-relative",unit:"m",dimension:1,scale:"1"},model={mass:"2",stiffness:"0",force:["0"]};
 for(let i=0;i<=40;i++){
  const t=rat(BigInt(i),10n),x=add(rat(2n),mul(rat(3n),t)),y=fmt(neg(div(O,x))),P=fmt(mul(rat(6n),mul(x,x))),h=M.evaluate(s,model,{position:[y],momentum:[P]});
  check("free analytic trajectory energy",h.energy.total==="9");check("free analytic trajectory velocity",h.inverse.velocity[0]===fmt(div(rat(3n),mul(x,x))));check("free analytic trajectory acceleration",h.inverse.acceleration[0]===fmt(neg(div(rat(18n),mul(mul(x,x),x)))));check("free analytic trajectory momentum rate",h.inverse.momentumRate[0]===fmt(mul(rat(36n),x)));
 }
 const h=M.evaluate(s,model,{position:["-1/2"],momentum:["24"]});check("known false force counterexample",h.inverse.acceleration[0]==="-9/4"&&h.source.force[0]==="0"&&h.inverse.momentumRate[0]==="72");
 check("pole rejected",M.evaluate(s,model,{position:["0"],momentum:["1"]}).status==="undefined");check("nonpositive mass rejected",M.evaluate(s,{...model,mass:"0"},{position:["1"],momentum:["1"]}).status==="invalid");check("mismatched force rejected",M.evaluate(s,{...model,force:["1","2"]},{position:["1"],momentum:["1"]}).status==="invalid");
 return {fixtures:280,analyticTrajectorySamples:41,counts,assertions:Object.values(counts).reduce((a,b)=>a+b,0)};
}
console.log(JSON.stringify(verify(K,M,Phase,Metrics)));
