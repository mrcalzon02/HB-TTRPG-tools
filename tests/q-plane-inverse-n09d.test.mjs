import * as K from '../tools/q-plane/kernel.mjs';
import * as M from '../tools/q-plane/gravity-uncertainty.mjs';
function verify(K,M){
 const {rat,add,sub,mul,div,neg,cmp,fmt,parseRational}=K,Z=rat(0n),O=rat(1n),q=x=>parseRational(x),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),mat=(n,m,f)=>Array.from({length:n},(_,i)=>Array.from({length:m},(_,j)=>f(i,j))),tr=A=>mat(A[0].length,A.length,(i,j)=>A[j][i]),dot=(a,b)=>a.reduce((s,x,i)=>x==="0"||b[i]==="0"?s:add(s,mul(q(x),q(b[i]))),Z),mm=(A,B)=>{const Bt=tr(B);return A.map(row=>Bt.map(col=>fmt(dot(row,col))))},gram=B=>mm(B,tr(B)),zeros=n=>Array(n).fill("0"),eye=n=>mat(n,n,(i,j)=>i===j?"1":"0"),counts={};
 function check(k,b){if(!b)throw Error(k);counts[k]=(counts[k]??0)+1}
 const scope=n=>({id:"N09d",frame:"absolute",unit:"declared",dimension:n}),base=n=>({position:["1",...zeros(n-1)],gravityCenter:zeros(n),mu:"1",mass:"2",covariance:eye(2*n+1),direction:null}),run=(i)=>M.inspect(scope(i.position.length),i),factor=(i,v)=>({...i,covariance:gram(v.map(x=>[x]))});
 const s=base(3),r=run(s);
 check("radial transverse gradient",eq(r.jacobian.relativeAccelerationCoefficient,[["2","0","0"],["0","-1","0"],["0","0","-1"]]));
 check("three-dimensional trace zero",r.jacobian.relativeAccelerationTraceCoefficient==="0");
 check("analytic acceleration covariance",eq(r.linearized.accelerationCovariance,[["9","0","0"],["0","2","0"],["0","0","2"]]));
 check("analytic potential covariance",r.linearized.specificPotentialVariance==="3"&&eq(r.linearized.accelerationPotentialCovariance,["5","0","0"]));
 const common=run(factor(s,["1","2","3","1","2","3","0"]));check("common mode cancellation",common.source.rank===1&&common.linearized.rank===0);
 const opposing=run(factor(s,["1","0","0","-1","0","0","0"]));check("opposing center uncertainty",opposing.linearized.accelerationCovariance[0][0]==="16");
 const strength=run(factor(s,["0","0","0","0","0","0","1"]));check("strength uncertainty correlation",strength.linearized.accelerationCovariance[0][0]==="1"&&strength.linearized.specificPotentialVariance==="1"&&strength.linearized.accelerationPotentialCovariance[0]==="1");
 const cancel=run(factor(s,["1","0","0","0","0","0","2"]));check("strength position cancellation",cancel.linearized.accelerationRank===0&&cancel.linearized.specificPotentialVariance==="1");
 const irr=run({...base(2),position:["1","1"],covariance:eye(5)});check("irrational nominal exact rational covariance",irr.nominal.inverseRadiusRadicand==="1/2"&&eq(irr.linearized.accelerationCovariance,[["3/4","1/2"],["1/2","3/4"]]));
 const d=run({...factor(base(2),["0","0","0","0","1/10"]),direction:{reference:{id:"inward",frame:"absolute",vector:["-1","0"]},radiusSquared:"1",bits:40}});
 check("direction adapter certified",d.direction.status==="ok"&&d.direction.result.directionStatus==="certified-enclosure"&&d.direction.nonlinearForceBound===false);
 const u=run({...base(2),direction:{reference:{id:"inward",frame:"absolute",vector:["-1","0"]},radiusSquared:"1",bits:40}});check("ambiguous linearized direction",u.direction.result.origin.status==="contained");
 check("collision rejected",run({...s,position:zeros(3)}).code==="physical-gravity-collision");check("invalid mu",run({...s,mu:"0"}).code==="domain");check("invalid covariance shape",run({...s,covariance:eye(6)}).code==="covariance-shape-or-rational");const badC=eye(7);badC[0][0]="-1";check("indefinite covariance",run({...s,covariance:badC}).code==="covariance-not-psd");const asym=eye(7);asym[0][1]="1";check("asymmetric covariance",run({...s,covariance:asym}).code==="covariance-not-symmetric");
 let seed=0x514e3964;function next(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed}const val=()=>fmt(rat(BigInt((next()>>>8)%7)-3n,BigInt((next()>>>16)%3+1))),vec=n=>Array.from({length:n},val);
 let fixtures=0;
 for(const n of [2,3,4,8,16,32])for(let j=0;j<6;j++){
  fixtures++;const G=vec(n),r=vec(n);if(r.every(x=>x==="0"))r[0]="1";const X=G.map((x,i)=>fmt(add(q(x),q(r[i])))),k=2*n+1,rank=1+j%3,B=mat(k,rank,(i,l)=>i<rank?(i===l?"1":"0"):val()),h=run({...base(n),position:X,gravityCenter:G,mu:String(j%3+1),covariance:gram(B)}),J=h.jacobian.jointOutputCoefficient,rad=q(h.nominal.inverseRadiusRadicand),JB=mm(J,B),expected=gram(JB).map(row=>row.map(x=>fmt(mul(q(x),rad))));
  check("valid generated covariance",h.status==="ok"&&h.source.rank===rank);check("independent Gram propagation",eq(h.linearized.jointCovariance,expected));check("rank bound",h.linearized.rank<=rank&&h.linearized.accelerationRank<=h.linearized.rank);
  check("force covariance scaling",eq(h.linearized.forceCovariance,h.linearized.accelerationCovariance.map(row=>row.map(x=>fmt(mul(q(x),rat(4n)))))));
  check("translation cancellation Jacobian",J.every(row=>row.slice(0,n).every((x,i)=>cmp(add(q(x),q(row[n+i])),Z)===0)));
  const Brel=h.jacobian.relativeAccelerationCoefficient,rMu=q(h.source.mu),s2=q(h.nominal.radiusSquared),Br=mm(Brel,r.map(x=>[x])).map(row=>row[0]),target=r.map(x=>fmt(div(mul(mul(rat(2n),rMu),q(x)),s2)));
  check("radial eigenvector exact",eq(Br,target));check("trace dimension identity",h.jacobian.relativeAccelerationTraceCoefficient===fmt(div(mul(rat(BigInt(3-n)),rMu),s2)));
  check("explicit limitations",!h.limitations.nonlinearForceBound&&!h.limitations.collisionClearanceCertified);
 }
 return {fixtures,counts,assertions:Object.values(counts).reduce((a,b)=>a+b,0)};
}
console.log(JSON.stringify(verify(K,M)));
