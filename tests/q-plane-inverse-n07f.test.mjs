import * as K from '../tools/q-plane/kernel.mjs';
import * as M from '../tools/q-plane/inverse-compact-phase.mjs';
import * as N from '../tools/q-plane/inverse-phase.mjs';
function verify(K,M,N){
 const {rat,add,sub,mul,div,neg,cmp,fmt,parseRational}=K,Z=rat(0n),O=rat(1n),T=rat(2n),q=x=>parseRational(x),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),dot=(a,b)=>a.reduce((s,x,i)=>add(s,mul(q(x),q(b[i]))),Z),scale=(v,c)=>v.map(x=>fmt(mul(q(x),c))),plus=(a,b)=>a.map((x,i)=>fmt(add(q(x),q(b[i])))),minus=(a,b)=>a.map((x,i)=>fmt(sub(q(x),q(b[i])))),zeros=n=>Array(n).fill("0"),counts={};function check(k,b){if(!b)throw Error(k);counts[k]=(counts[k]??0)+1}
 let seed=0x514e3766;function next(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed}const val=()=>fmt(rat(BigInt(next()%9)-4n,BigInt(next()%3+1))),pos=()=>fmt(rat(BigInt(next()%5+1),BigInt(next()%3+1))),vec=n=>Array.from({length:n},val);
 for(const n of [1,2,3,4,8,16,32])for(let j=0;j<24;j++){
  const s={id:"N07f",frame:"relative",unit:"declared",dimension:n,scale:pos()},x=j%4===0?zeros(n):vec(n);if(j%4!==0&&x.every(a=>a==="0"))x[0]="1";
  const v=vec(n),m=pos(),p=j%2===0?scale(v,q(m)):vec(n),state={position:x,velocity:v,momentum:p,mass:m},h=M.phase(s,state),u=h.compact;
  check("valid compact phase",h.status==="ok");check("source recovery",eq(h.recovered,h.source));check("explicit inverse recovery",eq(M.recover(s,u).source,h.source));check("sphere position",fmt(dot(u.position,u.position))==="1");check("tangent velocity",fmt(dot(u.position,u.velocity))==="0");check("tangent covector representative",fmt(dot(u.position,u.momentum))==="0");check("canonical pairing invariant",h.sourcePairing===h.compactPairing);check("physical kinetic invariant",h.sourceKinetic===h.compactPhysicalKinetic);check("mechanical momentum diagnostic",h.mechanicalMomentumConsistent===eq(p,scale(v,q(m))));
  const a={position:vec(n),momentum:vec(n)},b={position:vec(n),momentum:vec(n)},z={position:x,momentum:p},A=M.variation(s,z,a).variation,B=M.variation(s,z,b).variation;
  check("symplectic pairing invariant",fmt(sub(dot(a.position,b.momentum),dot(b.position,a.momentum)))===fmt(sub(dot(A.position,B.momentum),dot(B.position,A.momentum))));
  check("variation of tangency constraint",fmt(add(dot(A.position,u.momentum),dot(u.position,A.momentum)))==="0");
  check("variation position tangent",fmt(dot(u.position,A.position))==="0");
  check("canonical one form on arbitrary variation",fmt(dot(p,a.position))===fmt(dot(u.momentum,A.position)));
  if(j%4===0){check("finite pole phase",h.ordinaryInverseStatus==="undefined-at-pole"&&eq(u.position,[...zeros(n),"1"]));check("pole momentum analytic",eq(u.momentum,[...scale(p,neg(div(q(s.scale),T))),"0"]));}
  else{
   const old=N.phase(s,{position:x,velocity:v,momentum:p}),y=old.inverse.position,Yv=old.inverse.velocity,Py=old.inverse.momentum,aa=q(s.scale),rr=dot(y,y),d=add(mul(aa,aa),rr),fac=div(mul(T,aa),d),d2=mul(d,d),b=dot(y,Yv);
   const U=[...scale(y,fac),fmt(div(sub(rr,mul(aa,aa)),d))],V=[...minus(scale(Yv,fac),scale(y,div(mul(mul(rat(4n),aa),b),d2))),fmt(div(mul(mul(rat(4n),mul(aa,aa)),b),d2))],P=[...minus(scale(Py,div(d,mul(T,aa))),scale(y,div(dot(y,Py),aa))),fmt(dot(y,Py))];
   check("N06 two stage compact position",eq(u.position,U));check("N06 two stage compact velocity",eq(u.velocity,V));check("N06 two stage compact covector",eq(u.momentum,P));
  }
 }
 const s={id:"control",frame:"relative",unit:"m",dimension:1,scale:"1"},h=M.phase(s,{position:["0"],velocity:["3"],momentum:["6"],mass:"2"});
 check("analytic pole values",eq(h.compact,{position:["0","1"],velocity:["-6","0"],momentum:["-3","0"]})&&h.sourceKinetic==="9");
 const v=M.variation(s,{position:["0"],momentum:["6"]},{position:["3"],momentum:["0"]});
 check("analytic pole momentum derivative",eq(v.variation.momentum,["0","-18"]));
 check("source infinity rejected",M.recover(s,{position:["0","-1"],velocity:["0","0"],momentum:["0","0"]}).status==="undefined");
 check("nonunit rejected",M.recover(s,{position:["0","2"],velocity:["0","0"],momentum:["0","0"]}).code==="not-unit-sphere");
 check("nontangent rejected",M.recover(s,{position:["0","1"],velocity:["0","1"],momentum:["0","0"]}).code==="not-tangent");
 check("nonpositive mass rejected",M.phase(s,{position:["0"],velocity:["0"],momentum:["0"],mass:"0"}).status==="invalid");
 return {fixtures:168,poleFixtures:42,counts,assertions:Object.values(counts).reduce((a,b)=>a+b,0)};
}
console.log(JSON.stringify(verify(K,M,N)));
