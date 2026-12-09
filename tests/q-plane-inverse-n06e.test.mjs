import * as K from '../tools/q-plane/kernel.mjs';
import * as J from '../tools/q-plane/inverse-joins.mjs';
function verify(K,J){
 const {rat,add,sub,mul,div,neg,fmt,parseRational}=K,Z=rat(0n),O=rat(1n),T=rat(2n),q=x=>parseRational(x),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),dot=(a,b)=>a.reduce((s,x,i)=>add(s,mul(q(x),q(b[i]))),Z),scale=(a,c)=>a.map(x=>fmt(mul(q(x),c))),plus=(a,b)=>a.map((x,i)=>fmt(add(q(x),q(b[i])))),minus=(a,b)=>a.map((x,i)=>fmt(sub(q(x),q(b[i])))),zero=n=>Array(n).fill("0"),counts={};
 function check(k,b){if(!b)throw Error(k);counts[k]=(counts[k]??0)+1}
 let seed=0x514e3645;function next(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed}const val=()=>fmt(rat(BigInt(next()%9)-4n,BigInt(next()%3+1))),pos=()=>fmt(rat(BigInt(next()%5+1),BigInt(next()%3+1))),vec=n=>Array.from({length:n},val);
 // Construct left polynomial about its end, right about its start; explicitly choose physical endpoint derivatives.
 for(const n of [1,2,3,4,8,16,32])for(let j=0;j<30;j++){
  const s={id:"N06e",frame:"absolute",unit:"declared",dimension:n},X=vec(n),v=vec(n),w=vec(n),delta=j%3===0?zero(n):vec(n),dv=plus(v,delta),a2=vec(n),d1=pos(),d2=pos(),mass=pos(),c1=vec(n),c2=vec(n);
  c1[0]=fmt(sub(q(X[0]),O));c2[0]=fmt(sub(q(X[0]),T));
  const left={id:"left",center:c1,scale:pos(),duration:d1,coefficients:X.map((x,i)=>{const l=mul(q(d1),q(v[i])),h=div(mul(mul(q(d1),q(d1)),q(w[i])),T);return [fmt(add(sub(q(x),l),h)),fmt(sub(l,mul(T,h))),fmt(h)]})};
  const right={id:"right",center:c2,scale:pos(),duration:d2,coefficients:X.map((x,i)=>[x,fmt(mul(q(d2),q(dv[i]))),fmt(div(mul(mul(q(d2),q(d2)),q(a2[i])),T))])};
  const impulse=scale(delta,q(mass)),r=J.audit(s,{mass,segments:[left,right],impulses:[impulse]}),g=r.joins[0];
  check("valid chain",r.status==="ok");check("absolute position continuous",r.positionContinuous&&eq(g.positionJump,zero(n)));check("physical derivative at join",eq(r.segments[0].end.velocity,v)&&eq(r.segments[1].start.velocity,dv));check("physical acceleration at join",eq(r.segments[0].end.acceleration,w)&&eq(r.segments[1].start.acceleration,a2));
  check("implied impulse exact",eq(g.impliedImpulse,impulse));check("declared impulse match",g.impulseStatus==="matches");check("midpoint kinetic identity",g.kineticChange===g.midpointImpulseWork);check("chain momentum balance",eq(r.momentumBudget.balance,zero(n)));check("changed chart retained",g.chartChanged&&g.bridgeStatus==="ok");
  const x=minus(X,c2),rr=dot(x,x),c=div(mul(q(right.scale),q(right.scale)),rr),reflect=b=>b.map((u,i)=>fmt(sub(div(mul(mul(T,q(x[i])),dot(x,b)),rr),q(u))));
  check("common chart impulse covariance",eq(g.commonChartMomentumJump,scale(reflect(impulse),div(O,c))));check("common chart velocity covariance",eq(g.commonChartVelocityJump,scale(reflect(delta),c)));
  check("missing declaration not assumed zero",J.audit(s,{mass,segments:[left,right],impulses:[null]}).joins[0].impulseStatus==="undeclared");
 }
 const s={id:"control",frame:"absolute",unit:"m",dimension:1},L={id:"l",center:["0"],scale:"1",duration:"1",coefficients:[["1","1"]]},R={id:"r",center:["1"],scale:"2",duration:"2",coefficients:[["2","2"]]},run=(l,r,i=["0"])=>J.audit(s,{mass:"2",segments:[l,r],impulses:[i]});
 let g=run(L,R).joins[0];check("chart-only jump not physical",g.classification==="C2-match"&&g.chartChanged&&g.leftChart.momentum[0]!==g.rightChart.momentum[0]&&g.commonChartMomentumJump[0]==="0");
 g=run(L,{...R,coefficients:[["2","2","4"]]}).joins[0];check("acceleration jump no impulse",g.classification==="acceleration-jump"&&g.impliedImpulse[0]==="0");
 g=run(L,{...R,coefficients:[["2","4"]]},["2"]).joins[0];check("physical impulse known answer",g.classification==="momentum-jump"&&g.impliedImpulse[0]==="2"&&g.kineticChange==="3");
 g=run(L,{...R,coefficients:[["2","4"]]}).joins[0];check("mismatched declaration",g.impulseStatus==="mismatch"&&g.impulseResidual[0]==="2");
 const gap=run(L,{...R,coefficients:[["3","2"]]});check("position gap no impulse inference",gap.joins[0].impliedImpulse===null&&gap.momentumBudget===null&&gap.joins[0].classification==="position-gap");
 g=run(L,{...R,center:["2"]}).joins[0];check("right pole source preserved",g.bridgeStatus==="right-chart-pole"&&g.impliedImpulse[0]==="0"&&g.rightChart===null);
 g=run({...L,center:["2"]},R).joins[0];check("left pole right bridge available",g.leftChart===null&&g.bridgeStatus==="ok"&&g.commonChartMomentumJump[0]==="0");
 check("duplicate segment rejected",run(L,{...R,id:"l"}).status==="invalid");
 check("zero duration rejected",run(L,{...R,duration:"0"}).status==="invalid");
 check("invalid impulse rejected",run(L,R,["0","0"]).status==="invalid");
 const three=J.audit(s,{mass:"2",segments:[L,{...R,coefficients:[["2","4"]]},{...R,id:"third",center:["0"],duration:"1",coefficients:[["6","1","1"]]}],impulses:[["2"],["-2"]]});
 check("three segment chain momentum budget",three.positionContinuous&&eq(three.momentumBudget.balance,["0"])&&three.duration==="4"&&three.joins[1].time==="3");
 return {fixtures:210,counts,assertions:Object.values(counts).reduce((a,b)=>a+b,0)};
}
console.log(JSON.stringify(verify(K,J)));
