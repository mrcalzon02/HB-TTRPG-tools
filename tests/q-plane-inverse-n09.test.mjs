import * as K from '../tools/q-plane/kernel.mjs';
import * as M from '../tools/q-plane/inverse-gravity.mjs';
import * as D from '../tools/q-plane/inverse-compact-dynamic-phase.mjs';
function verify(K,M,D){
 const {rat,add,sub,mul,div,neg,cmp,fmt,parseRational}=K,Z=rat(0n),O=rat(1n),T=rat(2n),q=x=>parseRational(x),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),dot=(a,b)=>a.reduce((s,x,i)=>add(s,mul(q(x),q(b[i]))),Z),scale=(v,c)=>v.map(x=>fmt(mul(q(x),c))),plus=(a,b)=>a.map((x,i)=>fmt(add(q(x),q(b[i])))),zeros=n=>Array(n).fill("0"),eye=n=>Array.from({length:n},(_,i)=>Array.from({length:n},(_,j)=>i===j?"1":"0")),zmat=n=>Array.from({length:n},()=>zeros(n)),counts={};
 function check(k,b){if(!b)throw Error(k);counts[k]=(counts[k]??0)+1}
 const scope=n=>({id:"N09",frame:"absolute",unit:"declared",dimension:n,scale:"2"}),frame=n=>({center:zeros(n),velocity:zeros(n),acceleration:zeros(n),scaleVelocity:"0",scaleAcceleration:"0",orientation:eye(n),angularVelocity:zmat(n),angularAcceleration:zmat(n)}),gravity=n=>({id:"central",frame:"absolute",center:zeros(n),mu:"1",mass:"2"});
 const s=scope(2),f=frame(2),g=gravity(2),source={position:["1","0"],velocity:["0","1"],acceleration:["-1","0"]},h=M.inspect(s,f,source,g);
 check("circular force",eq(h.physical.force,["-2","0"])&&h.physical.modelConsistent);check("circular energy",h.physical.kinetic==="1"&&h.physical.potential==="-2"&&h.physical.totalEnergy==="-1");check("circular angular momentum",h.physical.angularMomentumSquared==="4");check("circular eccentricity",h.physical.eccentricitySquared==="0");check("circular invariants stationary",h.physical.energyRate==="0"&&eq(h.physical.eccentricityRate,zeros(2)));
 const pole=M.inspect(s,{...f,center:source.position,velocity:["1","0"],scaleVelocity:"1"},source,g);
 check("coordinate pole physically regular",pole.status==="ok"&&pole.diagnostics.coordinatePole&&!pole.diagnostics.gravitationalCollision&&pole.physical.modelConsistent);check("compact pole force finite",pole.compact.compact.modelMomentumRate.every(x=>q(x)!==null));check("moving referential does not change physical invariants",eq(pole.physical,h.physical));
 check("physical collision even away from coordinate pole",M.inspect(s,{...f,center:["1","0"]},{...source,position:["0","0"]},g).code==="physical-gravity-collision");
 check("irrational radius explicit",M.inspect(s,f,{...source,position:["1","1"]},g).code==="irrational-gravity-radius");
 const radial=M.inspect(s,f,{position:["1","0"],velocity:["2","0"],acceleration:["-1","0"]},g);check("radial positive energy",radial.physical.radialMotion&&radial.physical.energyClass==="positive-energy"&&radial.physical.eccentricitySquared==="1");
 const para=M.inspect(s,f,{position:["2","0"],velocity:["0","1"],acceleration:["-1/4","0"]},g);check("parabolic control",para.physical.energyClass==="zero-energy"&&para.physical.eccentricitySquared==="1");
 const off=M.inspect(s,f,{...source,acceleration:["-1","2"]},g);check("non-gravity residual detected",eq(off.physical.forceResidual,["0","4"])&&off.physical.energyRate==="4"&&!off.physical.modelConsistent);check("angular momentum residual",off.physical.angularMomentumRate[0][1]==="4"&&eq(off.physical.angularMomentumRate,off.physical.angularMomentumResidualRate));check("eccentricity drift analytic",eq(off.physical.eccentricityRate,["4","0"]));
 check("negative mu rejected",M.inspect(s,f,source,{...g,mu:"-1"}).code==="gravity-domain");check("frame mismatch rejected",M.inspect(s,f,source,{...g,frame:"other"}).code==="gravity-or-source");
 let seed=0x514e3039;function next(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed}const val=()=>fmt(rat(BigInt((next()>>>8)%9)-4n,BigInt((next()>>>16)%3+1))),vec=n=>Array.from({length:n},val);
 let fixtures=0;
 for(const n of [2,3,4,8,16,32])for(let j=0;j<12;j++){
  fixtures++;const s=scope(n),f=frame(n),g={...gravity(n),center:vec(n),mu:String(j%5+1),mass:String(j%3+1)},r=zeros(n);r[0]="3";r[1]="4";const X=plus(g.center,r),vel=vec(n),acc=scale(r,neg(div(q(g.mu),rat(125n)))),src={position:X,velocity:vel,acceleration:j%2===0?acc:plus(acc,vec(n))};
  f.center=j%3===0?X:vec(n);f.velocity=vec(n);f.acceleration=vec(n);f.scaleVelocity=val();f.scaleAcceleration=val();f.orientation[0][0]="3/5";f.orientation[0][1]="-4/5";f.orientation[1][0]="4/5";f.orientation[1][1]="3/5";f.angularVelocity[0][1]="-1";f.angularVelocity[1][0]="1";
  const h=M.inspect(s,f,src,g),a=h.physical;
  check("valid gravity control",h.status==="ok"&&a.radius==="5");check("force closed form",eq(a.acceleration,acc));check("model eccentricity stationary",eq(a.modelEccentricityRate,zeros(n)));check("torque residual equivalence",eq(a.angularMomentumRate,a.angularMomentumResidualRate));
  check("energy rate residual power",a.energyRate===h.compact.power.sourceResidual&&a.energyRate===h.compact.power.transportedResidual);check("coordinate pole status",h.diagnostics.coordinatePole===(j%3===0));check("gravity backend equivalence",eq(h.compact,D.transform(s,f,src,{mass:g.mass,force:a.force})));
  const expected=add(O,div(mul(mul(T,q(a.totalEnergy)),q(a.angularMomentumSquared)),mul(mul(mul(q(g.mass),q(g.mass)),q(g.mass)),mul(q(g.mu),q(g.mu)))));
  check("eccentricity energy identity",a.eccentricitySquared===fmt(expected));
  if(j%2===0){check("model force agreement",a.modelConsistent);check("invariant rates zero",a.energyRate==="0"&&eq(a.eccentricityRate,zeros(n))&&a.angularMomentumRate.every(row=>eq(row,zeros(n))))}
 }
 return {fixtures,counts,assertions:Object.values(counts).reduce((a,b)=>a+b,0)};
}
console.log(JSON.stringify(verify(K,M,D)));
