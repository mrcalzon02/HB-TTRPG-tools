import * as K from '../tools/q-plane/kernel.mjs';
import * as M from '../tools/q-plane/inverse-gravity-bounds.mjs';
import * as G from '../tools/q-plane/inverse-gravity.mjs';
function verify(K,M,G){
 const {rat,add,sub,mul,div,neg,cmp,fmt,parseRational}=K,Z=rat(0n),O=rat(1n),q=x=>parseRational(x),sq=x=>mul(x,x),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),contains=(b,x)=>cmp(q(b[0]),x)<=0&&cmp(x,q(b[1]))<=0,subset=(a,b)=>contains(b,q(a[0]))&&contains(b,q(a[1])),counts={};
 function check(k,b){if(!b)throw Error(k);counts[k]=(counts[k]??0)+1}
 const zeros=n=>Array(n).fill("0"),eye=n=>Array.from({length:n},(_,i)=>Array.from({length:n},(_,j)=>i===j?"1":"0")),scope=n=>({id:"N09c",frame:"absolute",unit:"declared",dimension:n,scale:"2"}),frame=n=>({center:zeros(n),velocity:zeros(n),acceleration:zeros(n),scaleVelocity:"0",scaleAcceleration:"0",orientation:eye(n),angularVelocity:Array.from({length:n},()=>zeros(n)),angularAcceleration:Array.from({length:n},()=>zeros(n))}),grav=n=>({id:"gravity",frame:"absolute",center:zeros(n),mass:"2",mu:"1"});
 const s=scope(2),f=frame(2),g=grav(2),source={position:["1","1"],velocity:["0","1"],acceleration:["0","0"]},h=M.inspect(s,f,source,g,48);
 check("irrational accepted",h.status==="ok"&&!h.inverseRadius.exactRational);check("inverse radius squared bracket",cmp(sq(q(h.inverseRadius.boundsClosed[0])),rat(1n,2n))<=0&&cmp(sq(q(h.inverseRadius.boundsClosed[1])),rat(1n,2n))>=0);
 check("analytic force coefficients",eq(h.physical.force.map(x=>x.inverseRadiusCoefficient),["-1","-1"]));check("analytic potential coefficient",h.physical.potential.inverseRadiusCoefficient==="-2");check("shared radical exact mismatch",h.physical.modelConsistency==="exact-mismatch");
 check("physical collision rejected",M.inspect(s,f,{...source,position:["0","0"]},g).code==="physical-gravity-collision");
 check("coordinate pole regular",M.inspect(s,{...f,center:source.position},source,g).diagnostics.coordinatePole);
 check("invalid precision",M.inspect(s,f,source,g,97).code==="scope-or-precision");
 check("negative mu",M.inspect(s,f,source,{...g,mu:"-1"}).code==="gravity-domain");
 const tiny=M.inspect(s,f,{...source,position:["1/"+"1"+"0".repeat(80),"1/"+"1"+"0".repeat(80)]},g,8);
 check("tiny radius positive enclosure",tiny.status==="ok"&&cmp(q(tiny.inverseRadius.boundsClosed[0]),Z)>0);
 const huge=M.inspect(s,f,{...source,position:["1"+"0".repeat(80),"1"+"0".repeat(80)]},g,8);
 check("huge radius positive inverse enclosure",huge.status==="ok"&&cmp(q(huge.inverseRadius.boundsClosed[0]),Z)>0);
 const circ=M.inspect(s,f,{position:["1","0"],velocity:["0","1"],acceleration:["-1","0"]},g);check("rational exact agreement",circ.physical.modelConsistency==="exact-agreement"&&circ.inverseRadius.exactRational);
 let seed=0x514e3963;function next(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed}const val=()=>fmt(rat(BigInt((next()>>>8)%9)-4n,BigInt((next()>>>16)%3+1))),vec=n=>Array.from({length:n},val),plus=(a,b)=>a.map((x,i)=>fmt(add(q(x),q(b[i]))));
 let fixtures=0,rationalFixtures=0,irrationalFixtures=0;
 for(const n of [2,3,4,8,16,32])for(let j=0;j<8;j++){
  fixtures++;const s=scope(n),f=frame(n),g={...grav(n),center:vec(n),mu:String(j%3+1)},r=zeros(n);r[0]=j%2?"1":"3";r[1]=j%2?"1":"4";const source={position:plus(g.center,r),velocity:vec(n),acceleration:vec(n)};
  f.center=j%3===0?source.position:vec(n);f.velocity=vec(n);f.scaleVelocity=val();f.orientation[0][0]="3/5";f.orientation[0][1]="-4/5";f.orientation[1][0]="4/5";f.orientation[1][1]="3/5";f.angularVelocity[0][1]="-1";f.angularVelocity[1][0]="1";
  const a=M.inspect(s,f,source,g,8),b=M.inspect(s,f,source,g,64);
  check("valid fixture",a.status==="ok"&&b.status==="ok");check("nested radical bounds",subset(b.inverseRadius.boundsClosed,a.inverseRadius.boundsClosed));check("radical square enclosure",cmp(sq(q(b.inverseRadius.boundsClosed[0])),q(b.inverseRadius.radicand))<=0&&cmp(sq(q(b.inverseRadius.boundsClosed[1])),q(b.inverseRadius.radicand))>=0);
  check("radius reciprocal enclosure",cmp(mul(sq(q(b.physical.radiusBoundsClosed[0])),q(b.inverseRadius.radicand)),O)<=0&&cmp(mul(sq(q(b.physical.radiusBoundsClosed[1])),q(b.inverseRadius.radicand)),O)>=0);
  check("nested force bounds",b.physical.force.every((x,i)=>subset(x.boundsClosed,a.physical.force[i].boundsClosed)));check("nested transformed rate bounds",b.compact.modelMomentumRate.every((x,i)=>subset(x.boundsClosed,a.compact.modelMomentumRate[i].boundsClosed))&&b.compact.modelAcceleration.every((x,i)=>subset(x.boundsClosed,a.compact.modelAcceleration[i].boundsClosed)));
  check("central torque exact",b.physical.modelAngularMomentumRate.every(row=>row.every(x=>x==="0")));check("pole status",b.diagnostics.coordinatePole===(j%3===0));check("power correlation",eq(b.physical.energyRate,b.compact.physicalResidualPower));
  if(j%2===0){rationalFixtures++;const old=G.inspect(s,f,source,g),point=x=>x.boundsClosed[0];check("rational backend accepted",old.status==="ok"&&b.inverseRadius.exactRational);check("exact gravity parity",eq(b.physical.force.map(point),old.physical.force)&&point(b.physical.totalEnergy)===old.physical.totalEnergy&&point(b.physical.energyRate)===old.physical.energyRate);check("exact dynamic parity",eq(b.compact.modelAcceleration.map(point),old.compact.compact.modelAcceleration)&&eq(b.compact.modelMomentumRate.map(point),old.compact.compact.modelMomentumRate));check("exact residual parity",eq(b.compact.accelerationResidual.map(point),old.compact.compact.accelerationResidual)&&eq(b.compact.momentumRateResidual.map(point),old.compact.compact.momentumRateResidual));check("exact Hamiltonian parity",point(b.compact.hamiltonian)===old.diagnostics.transformedHamiltonian&&eq(b.physical.eccentricityVector.map(point),old.physical.eccentricityVector));}
  else{irrationalFixtures++;check("irrational no exact agreement",!b.inverseRadius.exactRational&&b.physical.modelConsistency==="exact-mismatch");check("irrational width shrinks",cmp(sub(q(b.inverseRadius.boundsClosed[1]),q(b.inverseRadius.boundsClosed[0])),sub(q(a.inverseRadius.boundsClosed[1]),q(a.inverseRadius.boundsClosed[0])))<0)}
 }
 return {fixtures,rationalFixtures,irrationalFixtures,counts,assertions:Object.values(counts).reduce((a,b)=>a+b,0),example:{inverseRadius:h.inverseRadius,force:h.physical.force}};
}
console.log(JSON.stringify(verify(K,M,G)));
