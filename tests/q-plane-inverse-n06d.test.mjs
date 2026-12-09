import * as K from '../tools/q-plane/kernel.mjs';
import * as M from '../tools/q-plane/inverse-moving.mjs';
import * as Fixed from '../tools/q-plane/dual-metrics.mjs';
function verify(K,M,Fixed){
 const {rat,add,sub,mul,div,neg,fmt,parseRational}=K,Z=rat(0n),O=rat(1n),T=rat(2n),q=x=>parseRational(x),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),dot=(a,b)=>a.reduce((s,x,i)=>add(s,mul(q(x),q(b[i]))),Z),scale=(a,c)=>a.map(x=>fmt(mul(q(x),c))),plus=(a,b)=>a.map((x,i)=>fmt(add(q(x),q(b[i])))),minus=(a,b)=>a.map((x,i)=>fmt(sub(q(x),q(b[i])))),counts={};function check(k,b){if(!b)throw Error(k);counts[k]=(counts[k]??0)+1}
 let seed=0x514e3644;function next(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed}const val=()=>fmt(rat(BigInt(next()%9)-4n,BigInt(next()%3+1))),pos=()=>fmt(rat(BigInt(next()%5+1),BigInt(next()%3+1))),vec=n=>Array.from({length:n},val);
 for(const n of [1,2,3,4,8,16,32])for(let j=0;j<30;j++){
  const s={id:"N06d",frame:"fixed-axis",unit:"declared",dimension:n,scale:pos()},C=vec(n),x=vec(n);if(x.every(a=>a==="0"))x[0]="1";
  const f={center:C,velocity:vec(n),acceleration:vec(n),scaleVelocity:val(),scaleAcceleration:val()},src={position:plus(C,x),velocity:vec(n),acceleration:vec(n)},model={mass:pos(),force:vec(n)},h=M.transform(s,f,src,model);
  check("valid moving jet",h.status==="ok");check("absolute jet roundtrip",eq(h.recovered,src));check("velocity decomposes",eq(h.inverse.velocity,plus(h.inverse.drift,h.inverse.transportedPhysicalVelocity)));check("kinetic invariance",h.energy.sourceKinetic===h.energy.inverseMetricKinetic);
  const r=dot(x,x),c=div(mul(q(s.scale),q(s.scale)),r),reflect=v=>v.map((a,i)=>fmt(sub(div(mul(mul(T,q(x[i])),dot(x,v)),r),q(a)))),res=h.source.forceResidual;
  check("canonical rate residual covector",eq(h.inverse.momentumRateResidual,scale(reflect(res),div(O,c))));check("acceleration residual tangent",eq(h.inverse.accelerationResidual,scale(reflect(res),div(c,q(model.mass)))));check("physical residual power",h.power.sourceResidual===h.power.transportedResidual);
  const expected=M.transform(s,f,{...src,acceleration:scale(model.force,div(O,q(model.mass)))},model);
  check("model acceleration agrees with independent state substitution",eq(h.inverse.modelAcceleration,expected.inverse.acceleration));
  check("model momentum rate agrees with state substitution",eq(h.inverse.modelMomentumRate,expected.inverse.momentumRate));
  const fixed={center:C,velocity:Array(n).fill("0"),acceleration:Array(n).fill("0"),scaleVelocity:"0",scaleAcceleration:"0"},g=M.transform(s,fixed,src,model),old=Fixed.curveJet(s,x,src.velocity,src.acceleration);
  check("fixed center N04 compatibility",eq([g.inverse.position,g.inverse.velocity,g.inverse.acceleration],[old.inverse.point,old.inverse.velocity,old.inverse.acceleration]));
 }
 const s={id:"control",frame:"fixed-axis",unit:"m",dimension:1,scale:"1"},f={center:["0"],velocity:["0"],acceleration:["0"],scaleVelocity:"0",scaleAcceleration:"0"},src={position:["2"],velocity:["0"],acceleration:["0"]},model={mass:"2",force:["0"]};
 const moving=M.transform(s,{...f,velocity:["1"]},src,model);check("stationary object moving center",eq([moving.inverse.position,moving.inverse.velocity,moving.inverse.acceleration],[["-1/2"],["-1/4"],["-1/4"]]));
 const growing=M.transform(s,{...f,scaleVelocity:"1"},src,model);check("stationary object changing scale",eq([growing.inverse.velocity,growing.inverse.acceleration],[["-1"],["-1"]]));
 check("stationary physical momentum remains zero",growing.inverse.momentum[0]==="0"&&moving.inverse.momentumRate[0]==="0");
 const mixed=M.transform(s,{...f,velocity:["1"],scaleVelocity:"1"},{...src,velocity:["3"]},model);check("mixed analytic trajectory",eq([mixed.inverse.velocity,mixed.inverse.acceleration],[["-1/2"],["0"]]));
 const wrong=M.transform(s,{...f,velocity:["1"]},src,{...model,force:["2"]});check("coordinate work not physical work",wrong.power.sourceResidual==="0"&&wrong.power.transportedResidual==="0"&&wrong.power.coordinateResidual!=="0");
 check("zero scale rejected",M.transform({...s,scale:"0"},f,src,model).status==="invalid");check("pole rejected",M.transform(s,f,{...src,position:["0"]},model).status==="undefined");check("bad mass rejected",M.transform(s,f,src,{...model,mass:"0"}).status==="invalid");
 return {fixtures:210,counts,assertions:Object.values(counts).reduce((a,b)=>a+b,0)};
}
console.log(JSON.stringify(verify(K,M,Fixed)));
