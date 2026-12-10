import * as K from '../tools/q-plane/kernel.mjs';
import * as M from '../tools/q-plane/inverse-frame-uncertainty.mjs';
import * as P from '../tools/q-plane/inverse-compact-phase.mjs';
import * as N from '../tools/q-plane/inverse-phase-uncertainty.mjs';
function verify(K,M,P,N){
 const {rat,add,sub,mul,neg,cmp,fmt,parseRational}=K,Z=rat(0n),O=rat(1n),q=x=>parseRational(x),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),mat=(n,m,f)=>Array.from({length:n},(_,i)=>Array.from({length:m},(_,j)=>f(i,j))),tr=A=>mat(A[0].length,A.length,(i,j)=>A[j][i]),dot=(a,b)=>a.reduce((s,x,i)=>x==="0"||b[i]==="0"?s:add(s,mul(q(x),q(b[i]))),Z),mm=(A,B)=>{const Bt=tr(B);return A.map(row=>Bt.map(col=>fmt(dot(row,col))))},zeros=n=>Array(n).fill("0"),eye=n=>mat(n,n,(i,j)=>i===j?"1":"0"),counts={};
 function check(k,b){if(!b)throw Error(k);counts[k]=(counts[k]??0)+1}
 const scope=n=>({id:"N08d",frame:"absolute",unit:"declared",dimension:n,scale:"2"}),frame=n=>({center:zeros(n),orientation:eye(n),rotationModes:n>1?[{id:"yaw",generator:mat(n,n,(i,j)=>i===0&&j===1?"-1":i===1&&j===0?"1":"0")}]:[]});
 const gram=B=>mm(B,tr(B));
 let seed=0x514e3864;function next(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed}const val=()=>fmt(rat(BigInt((next()>>>8)%7)-3n)),vec=n=>Array.from({length:n},val);
 let fixtures=0;
 for(const n of [1,2,3,4,8,16,32])for(let j=0;j<(n>=16?2:6);j++){
  fixtures++;const s=scope(n),f=frame(n);f.center=vec(n);if(n>1){f.orientation[0][0]="3/5";f.orientation[0][1]="-4/5";f.orientation[1][0]="4/5";f.orientation[1][1]="3/5"}if(j%3===0)f.orientation[0]=f.orientation[0].map(x=>fmt(neg(q(x))));
  const state={position:j%2===0?f.center:vec(n),momentum:vec(n)},k=3*n+1+f.rotationModes.length,r=j%2+1,B=mat(k,r,(i,l)=>i<r?(i===l?"1":"0"):val()),C=gram(B),h=M.propagate(s,f,state,C);
  check("valid joint covariance",h.status==="ok"&&h.input.rank===r);check("rank bound",h.compact.rank===h.normalizedBody.rank&&h.compact.rank<=Math.min(r,2*n));check("input order dimension",h.input.order.length===k);
  check("independent factor propagation",eq(h.compact.covariance,gram(mm(h.jacobians.compactFromInput,B))));check("constraint covariance",eq(h.linearizedConstraintCovariance,[["0","0"],["0","0"]]));
  const body=h.normalizedBody,old=N.propagate({...s,scale:"1"},{position:body.position,momentum:body.momentum},body.covariance);
  check("N08 compact covariance equivalence",old.status==="ok"&&eq(old.compact.covariance,h.compact.covariance));check("N08 nominal equivalence",eq(old.compact.position,h.compact.position)&&eq(old.compact.momentum,h.compact.momentum));
  const variation=P.variation({...s,scale:"1"},{position:body.position,momentum:body.momentum},{position:body.position,momentum:body.momentum}),col=mm(h.jacobians.compactFromBody,[...body.position,...body.momentum].map(x=>[x])).map(row=>row[0]);
  check("N07f variation equivalence",eq(col,[...variation.variation.position,...variation.variation.momentum]));
 }
 const s=scope(1),f=frame(1),state={position:["0"],momentum:["6"]},run=B=>M.propagate(s,f,state,gram(B.map(x=>[x])));
 const common=run(["1","0","1","0"]);check("common position and center cancellation",common.input.rank===1&&common.normalizedBody.rank===0&&common.compact.rank===0);
 const opposite=run(["1","0","-1","0"]);check("opposed center error amplifies position",opposite.normalizedBody.covariance[0][0]==="1"&&opposite.compact.covariance[0][0]==="4");
 const scale=run(["0","0","0","1"]);check("scale uncertainty at pole",scale.normalizedBody.covariance[1][1]==="36"&&scale.compact.covariance[2][2]==="9");
 const two=M.propagate(scope(2),frame(2),{position:["0","0"],momentum:["6","0"]},gram(["0","0","0","0","0","0","0","1"].map(x=>[x])));
 check("rotation uncertainty at pole",two.compact.covariance[4][4]==="36"&&two.compact.covariance[0][0]==="0");
 const deterministic=run(["0","0","0","0"]);check("deterministic rank zero",deterministic.input.rank===0&&deterministic.compact.rank===0);
 check("nonorthogonal rejected",M.propagate(s,{...f,orientation:[["2"]]},state,eye(4)).code==="orientation-not-orthogonal");
 check("nonskew rejected",M.propagate(scope(2),{...frame(2),rotationModes:[{id:"bad",generator:eye(2)}]},{position:zeros(2),momentum:zeros(2)},eye(8)).code==="rotation-mode-not-skew");
 const invalid=eye(4);invalid[0][0]="-1";check("indefinite rejected",M.propagate(s,f,state,invalid).code==="covariance-not-psd");
 const asym=eye(4);asym[0][1]="1";check("asymmetry rejected",M.propagate(s,f,state,asym).code==="covariance-not-symmetric");
 check("wrong shape rejected",M.propagate(s,f,state,eye(3)).code==="covariance-shape-or-rational");
 return {fixtures,counts,assertions:Object.values(counts).reduce((a,b)=>a+b,0)};
}
console.log(JSON.stringify(verify(K,M,P,N)));
