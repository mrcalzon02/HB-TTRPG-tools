import * as K from '../tools/q-plane/kernel.mjs';
import * as M from '../tools/q-plane/inverse-phase-uncertainty.mjs';
function verify(K,M){
 const {rat,add,mul,fmt,parseRational}=K,Z=rat(0n),q=x=>parseRational(x),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),dot=(a,b)=>a.reduce((s,x,i)=>add(s,mul(q(x),q(b[i]))),Z),tr=A=>A[0].map((_,j)=>A.map(row=>row[j])),mm=(A,B)=>A.map(row=>tr(B).map(col=>fmt(dot(row,col)))),zeros=n=>Array(n).fill("0"),mat=(n,m,f)=>Array.from({length:n},(_,i)=>Array.from({length:m},(_,j)=>f(i,j))),counts={};function check(k,b){if(!b)throw Error(k);counts[k]=(counts[k]??0)+1}
 let seed=0x514e3038;function next(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed}const val=()=>fmt(rat(BigInt((next()>>>8)%9)-4n,BigInt((next()>>>12)%3+1))),vec=n=>Array.from({length:n},val);
 let fixtures=0;
 for(const n of [1,2,3,4,8,16,32])for(let j=0;j<(n===32?2:n===16?4:10);j++){
  fixtures++;const k=2*n,s={id:"N08",frame:"relative",unit:"declared",dimension:n,scale:"2"},state={position:j%3===0?zeros(n):vec(n),momentum:vec(n)},r=j%3===0?1:j%3===1?Math.min(3,k):k;
  const B=mat(k,r,(i,j)=>i<r?(i===j?"1":"0"):val()),C=mm(B,tr(B)),h=M.propagate(s,state,C);
  check("valid covariance",h.status==="ok");check("source rank",h.source.covarianceRank===r&&h.compact.covarianceRank===r);check("linear covariance recovery",eq(h.recoveredLinearizedCovariance,C));
  const JB=mm(h.jacobian,B);check("factor pushforward",eq(h.compact.covariance,mm(JB,tr(JB))));check("output symmetry",eq(h.compact.covariance,tr(h.compact.covariance)));check("tangent constraints",eq(h.linearizedConstraintCovariance,[["0","0"],["0","0"]]));
  check("dimensions",h.compact.ambientDimension===2*n+2&&h.compact.intrinsicPhaseDimension===2*n);check("linearized not finite distribution",h.limitations.finiteDistributionExact===false&&h.limitations.meanCorrectionIncluded===false);
 }
 const s={id:"control",frame:"relative",unit:"m",dimension:1,scale:"2"},state={position:["0"],momentum:["0"]},C=[["4","2"],["2","9"]],h=M.propagate(s,state,C);
 check("analytic pole cross correlation",eq(h.compact.covariance,[["4","0","2","0"],["0","0","0","0"],["2","0","9","0"],["0","0","0","0"]]));
 check("pole status",h.ordinaryInverseStatus==="undefined-at-pole");
 const p=M.propagate({...s,scale:"1"},{position:["0"],momentum:["6"]},[["1","0"],["0","1"]]);
 check("momentum normal variation at pole",p.compact.covariance[3][3]==="36"&&p.compact.covariance[0][3]==="12");
 check("zero covariance rank",M.propagate(s,state,[["0","0"],["0","0"]]).source.covarianceRank===0);
 check("singular covariance valid",M.propagate(s,state,[["1","2"],["2","4"]]).source.covarianceRank===1);
 check("negative variance rejected",M.propagate(s,state,[["-1","0"],["0","1"]]).code==="covariance-not-psd");
 check("indefinite covariance rejected",M.propagate(s,state,[["1","2"],["2","1"]]).code==="covariance-not-psd");
 check("zero diagonal cross covariance rejected",M.propagate(s,state,[["0","1"],["1","2"]]).code==="covariance-not-psd");
 check("nonsymmetric rejected",M.propagate(s,state,[["1","0"],["1","1"]]).code==="covariance-not-symmetric");
 check("wrong shape rejected",M.propagate(s,state,[["1"]]).code==="covariance-shape");
 check("nonrational rejected",M.propagate(s,state,[["1","0"],["0","0.5"]]).code==="covariance-rational");
 return {fixtures,counts,assertions:Object.values(counts).reduce((a,b)=>a+b,0)};
}
console.log(JSON.stringify(verify(K,M)));
