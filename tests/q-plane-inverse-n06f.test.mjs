import * as K from '../tools/q-plane/kernel.mjs';
import * as R from '../tools/q-plane/inverse-rotating.mjs';
import * as M from '../tools/q-plane/inverse-moving.mjs';
function verify(K,R,M){
 const {rat,add,sub,mul,neg,fmt,parseRational}=K,Z=rat(0n),T=rat(2n),O=rat(1n),q=x=>parseRational(x),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),dot=(a,b)=>a.reduce((s,x,i)=>add(s,mul(q(x),q(b[i]))),Z),scale=(v,c)=>v.map(x=>fmt(mul(q(x),c))),plus=(a,b)=>a.map((x,i)=>fmt(add(q(x),q(b[i])))),minus=(a,b)=>a.map((x,i)=>fmt(sub(q(x),q(b[i])))),mv=(A,v)=>A.map(row=>fmt(dot(row,v))),tr=A=>A.map((_,i)=>A.map(row=>row[i])),zeros=n=>Array(n).fill("0"),ident=n=>Array.from({length:n},(_,i)=>Array.from({length:n},(_,j)=>i===j?"1":"0")),zeroMat=n=>Array.from({length:n},()=>zeros(n)),counts={};
 function check(k,b){if(!b)throw Error(k);counts[k]=(counts[k]??0)+1}
 let seed=0x514e3646;function next(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed}const val=()=>fmt(rat(BigInt(next()%9)-4n,BigInt(next()%3+1))),pos=()=>fmt(rat(BigInt(next()%5+1),BigInt(next()%3+1))),vec=n=>Array.from({length:n},val);
 const skew=n=>{const a=zeroMat(n);for(let i=0;i<n;i++)for(let j=i+1;j<n;j++)if(j===i+1||next()%5===0){a[i][j]=val();a[j][i]=fmt(neg(q(a[i][j])))}return a};
 for(const n of [1,2,3,4,8,16,32])for(let j=0;j<20;j++){
  const scope={id:"N06f",frame:"absolute",unit:"declared",dimension:n,scale:pos()},C=vec(n),x=vec(n);if(x.every(a=>a==="0"))x[0]="1";
  const Q=ident(n);for(let i=0;i+1<n;i+=2){Q[i][i]="3/5";Q[i][i+1]="-4/5";Q[i+1][i]="4/5";Q[i+1][i+1]="3/5"}if(j%4===0)Q[0]=scale(Q[0],neg(O));
  const B=skew(n),Bd=skew(n),fixed={center:C,velocity:vec(n),acceleration:vec(n),scaleVelocity:val(),scaleAcceleration:val()},frame={...fixed,orientation:Q,angularVelocity:B,angularAcceleration:Bd},src={position:plus(C,x),velocity:vec(n),acceleration:vec(n)},model={mass:pos(),force:vec(n)};
  const h=R.transform(scope,frame,src,model),old=M.transform(scope,fixed,src,model);check("valid rotating jet",h.status==="ok");check("source recovery",eq(h.recoveredSource,src));
  check("nonrotating inverse jet recovery",eq(h.recoveredNonrotatingInverse,{position:old.inverse.position,velocity:old.inverse.velocity,acceleration:old.inverse.acceleration,momentum:old.inverse.momentum}));
  check("velocity drift split",eq(h.inverse.velocity,plus(h.inverse.drift,h.inverse.transportedPhysicalVelocity)));check("kinetic invariance",h.energy.sourceKinetic===h.energy.inverseMetricKinetic);check("physical work invariant",h.power.sourceResidual===h.power.transportedResidual);
  check("momentum residual rotates",eq(h.inverse.momentumRateResidual,mv(tr(Q),old.inverse.momentumRateResidual)));check("acceleration residual rotates",eq(h.inverse.accelerationResidual,mv(tr(Q),old.inverse.accelerationResidual)));
  const u=mv(tr(Q),x),v=minus(mv(tr(Q),minus(src.velocity,fixed.velocity)),mv(B,u)),w=minus(minus(minus(mv(tr(Q),minus(src.acceleration,fixed.acceleration)),scale(mv(B,v),T)),mv(Bd,u)),mv(B,mv(B,u)));
  const viaBody=M.transform(scope,{center:zeros(n),velocity:zeros(n),acceleration:zeros(n),scaleVelocity:fixed.scaleVelocity,scaleAcceleration:fixed.scaleAcceleration},{position:u,velocity:v,acceleration:w},{mass:model.mass,force:zeros(n)});
  check("rotation before inversion agrees",eq([h.inverse.position,h.inverse.velocity,h.inverse.acceleration],[viaBody.inverse.position,viaBody.inverse.velocity,viaBody.inverse.acceleration]));
  const stationary=R.transform(scope,{...frame,orientation:ident(n),angularVelocity:zeroMat(n),angularAcceleration:zeroMat(n)},src,model);check("N06d zero angular compatibility",eq([stationary.inverse.position,stationary.inverse.velocity,stationary.inverse.acceleration,stationary.inverse.momentumRate],[old.inverse.position,old.inverse.velocity,old.inverse.acceleration,old.inverse.momentumRate]));
 }
 const s={id:"control",frame:"absolute",unit:"m",dimension:2,scale:"1"},B=[["0","-1"],["1","0"]],f={center:zeros(2),velocity:zeros(2),acceleration:zeros(2),scaleVelocity:"0",scaleAcceleration:"0",orientation:ident(2),angularVelocity:B,angularAcceleration:zeroMat(2)},src={position:["2","0"],velocity:zeros(2),acceleration:zeros(2)},model={mass:"2",force:zeros(2)};
 const h=R.transform(s,f,src,model);check("stationary rotating analytic position",eq(h.inverse.position,["-1/2","0"]));check("stationary rotating analytic velocity",eq(h.inverse.velocity,["0","1/2"]));check("stationary rotating analytic acceleration",eq(h.inverse.acceleration,["1/2","0"]));check("stationary physical momentum",eq(h.inverse.momentum,zeros(2))&&eq(h.inverse.momentumRate,zeros(2)));
 const t=R.transform(s,{...f,angularAcceleration:[["0","-2"],["2","0"]]},src,model);check("angular acceleration analytic control",eq(t.inverse.acceleration,["1/2","1"]));
 check("nonorthogonal rejected",R.transform(s,{...f,orientation:[["2","0"],["0","1"]]},src,model).code==="orientation-not-orthogonal");
 check("nonskew rejected",R.transform(s,{...f,angularVelocity:ident(2)},src,model).code==="angular-not-skew");
 check("pole rejected",R.transform(s,f,{...src,position:zeros(2)},model).status==="undefined");
 return {fixtures:140,counts,assertions:Object.values(counts).reduce((a,b)=>a+b,0)};
}
console.log(JSON.stringify(verify(K,R,M)));
