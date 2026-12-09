import * as K from '../tools/q-plane/kernel.mjs';
import * as D from '../tools/q-plane/inverse-compact-dynamic.mjs';
import * as C from '../tools/q-plane/inverse-compact.mjs';
import * as Rt from '../tools/q-plane/inverse-rotating.mjs';
function verify(K,D,C,Rt){
 const {rat,add,sub,mul,div,neg,fmt,parseRational}=K,Z=rat(0n),O=rat(1n),T=rat(2n),F=rat(4n),q=x=>parseRational(x),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),dot=(a,b)=>a.reduce((s,x,i)=>add(s,mul(q(x),q(b[i]))),Z),scale=(a,c)=>a.map(x=>fmt(mul(q(x),c))),plus=(a,b)=>a.map((x,i)=>fmt(add(q(x),q(b[i])))),minus=(a,b)=>a.map((x,i)=>fmt(sub(q(x),q(b[i])))),mv=(A,v)=>A.map(row=>fmt(dot(row,v))),tr=A=>A.map((_,i)=>A.map(row=>row[i])),zeros=n=>Array(n).fill("0"),ident=n=>Array.from({length:n},(_,i)=>Array.from({length:n},(_,j)=>i===j?"1":"0")),zeroMat=n=>Array.from({length:n},()=>zeros(n)),counts={};function check(k,b){if(!b)throw Error(k);counts[k]=(counts[k]??0)+1}
 let seed=0x514e3763;function next(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed}const val=()=>fmt(rat(BigInt(next()%9)-4n,BigInt(next()%3+1))),pos=()=>fmt(rat(BigInt(next()%5+1),BigInt(next()%3+1))),vec=n=>Array.from({length:n},val),skew=n=>{const a=zeroMat(n);for(let i=0;i+1<n;i++){a[i][i+1]=val();a[i+1][i]=fmt(neg(q(a[i][i+1])))}return a};
 for(const n of [1,2,3,4,8,16,32])for(let j=0;j<20;j++){
  const s={id:"N07c",frame:"absolute",unit:"declared",dimension:n,scale:pos()},center=vec(n),x=j%4===0?zeros(n):vec(n);if(j%4!==0&&x.every(a=>a==="0"))x[0]="1";
  const Q=ident(n);for(let i=0;i+1<n;i+=2){Q[i][i]="3/5";Q[i][i+1]="-4/5";Q[i+1][i]="4/5";Q[i+1][i+1]="3/5"}
  const f={center,velocity:vec(n),acceleration:vec(n),scaleVelocity:val(),scaleAcceleration:val(),orientation:Q,angularVelocity:skew(n),angularAcceleration:skew(n)},src={position:plus(center,x),velocity:vec(n),acceleration:vec(n)},model={mass:pos(),force:vec(n)},h=D.transform(s,f,src,model),u=h.compact;
  check("dynamic compact valid",h.status==="ok");check("absolute jet roundtrip",eq(h.recoveredSource,src));check("sphere norm",fmt(dot(u.position,u.position))==="1");check("sphere tangent",fmt(dot(u.position,u.velocity))==="0");check("sphere acceleration",fmt(add(dot(u.position,u.acceleration),dot(u.velocity,u.velocity)))==="0");check("velocity drift decomposition",eq(u.velocity,plus(u.drift,u.transportedPhysicalVelocity)));
  const body=mv(tr(Q),x),A=mul(q(s.scale),q(s.scale)),den=add(A,dot(body,body)),res=mv(tr(Q),scale(h.source.forceResidual,div(O,q(model.mass)))),inner=dot(body,res),d2=mul(den,den),expected=[...plus(scale(res,div(neg(mul(T,q(s.scale))),den)),scale(body,div(mul(mul(F,q(s.scale)),inner),d2))),fmt(div(neg(mul(mul(F,A),inner)),d2))];
  check("residual matches explicit compact differential",eq(u.accelerationResidual,expected));
  const modelEval=D.transform(s,f,{...src,acceleration:scale(model.force,div(O,q(model.mass)))},model);check("model state substitution",eq(u.modelAcceleration,modelEval.compact.acceleration));
  const fixed={...f,velocity:zeros(n),acceleration:zeros(n),scaleVelocity:"0",scaleAcceleration:"0",orientation:ident(n),angularVelocity:zeroMat(n),angularAcceleration:zeroMat(n)},g=D.transform(s,fixed,src,model);
  const record={id:s.id,frame:s.frame,center,scale:s.scale,coefficients:src.position.map((p,i)=>[p,src.velocity[i],fmt(div(q(src.acceleration[i]),T))])},old=C.inspect(record,"0","1");
  check("fixed N07 jet compatibility",eq([g.compact.position,g.compact.velocity,g.compact.acceleration],old.compactInverseJet.slice(0,3)));
  if(j%4===0){check("ordinary pole explicit",h.ordinaryInverse.status==="undefined-at-pole"&&h.ordinaryInverse.position===null);check("compact pole finite",eq(u.position,[...zeros(n),"1"]));}
  else {const rot=Rt.transform(s,f,src,model);check("N06f ordinary position compatibility",rot.status==="ok"&&eq(h.ordinaryInverse.position,rot.inverse.position));
    const y=rot.inverse.position,Yv=rot.inverse.velocity,ry=dot(y,y),denY=add(A,ry),a=q(s.scale),av=q(f.scaleVelocity),Ad=mul(mul(T,a),av),dd=add(Ad,mul(T,dot(y,Yv))),dd2=mul(denY,denY);
    const up=[...scale(y,div(mul(T,a),denY)),fmt(div(sub(ry,A),denY))],uv=[...minus(plus(scale(Yv,div(mul(T,a),denY)),scale(y,div(mul(T,av),denY))),scale(y,div(mul(mul(T,a),dd),dd2))),fmt(div(sub(mul(sub(mul(T,dot(y,Yv)),Ad),denY),mul(sub(ry,A),dd)),dd2))];
    check("N06f then compact position",eq(u.position,up));check("N06f then compact velocity",eq(u.velocity,uv));
  }
 }
 const s={id:"control",frame:"absolute",unit:"m",dimension:2,scale:"1"},f={center:["2","0"],velocity:["1","0"],acceleration:zeros(2),scaleVelocity:"0",scaleAcceleration:"0",orientation:ident(2),angularVelocity:zeroMat(2),angularAcceleration:zeroMat(2)},src={position:["2","0"],velocity:zeros(2),acceleration:zeros(2)},model={mass:"1",force:zeros(2)};
 const h=D.transform(s,f,src,model);check("moving center stationary object pole",eq(h.compact.position,["0","0","1"])&&eq(h.compact.velocity,["2","0","0"])&&eq(h.compact.acceleration,["0","0","-4"])&&h.poleGerm.order===1);
 check("physical velocity zero despite compact motion",eq(h.compact.transportedPhysicalVelocity,zeros(3))&&eq(h.source.forceResidual,zeros(2)));
 const g=D.transform(s,{...f,velocity:zeros(2),acceleration:["2","0"]},src,model);check("second order moving contact",g.poleGerm.order===2&&eq(g.compact.acceleration,["4","0","0"])&&g.headingStatus==="stationary");
 const z=D.transform(s,{...f,velocity:zeros(2)},src,model);check("zero jet not declared identically pole",z.poleGerm.kind==="unresolved-higher-order-or-stationary"&&z.poleGerm.order===null);
 const b=D.transform(s,{...f,scaleVelocity:"1",angularVelocity:[["0","-1"],["1","0"]]},src,model);check("mixed pole scale rotation analytic",eq(b.compact.acceleration,["-4","-4","-4"]));
 check("reject nonorthogonal",D.transform(s,{...f,orientation:[["2","0"],["0","1"]]},src,model).code==="orientation-not-orthogonal");check("reject nonskew",D.transform(s,{...f,angularVelocity:ident(2)},src,model).code==="angular-not-skew");check("reject zero scale",D.transform({...s,scale:"0"},f,src,model).status==="invalid");
 return {fixtures:140,poleFixtures:35,counts,assertions:Object.values(counts).reduce((a,b)=>a+b,0)};
}
console.log(JSON.stringify(verify(K,D,C,Rt)));
