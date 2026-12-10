// N09m validated finite-time Newtonian enclosures.
import * as K from './kernel.mjs';
function createValidatedGravity(K){
 const {rat,add,sub,mul,div,neg,cmp,fmt,parseRational,arr,exact,label,integer,R,bad}=K,Z=rat(0n),O=rat(1n),T=rat(2n),q=x=>parseRational(x,96),min=(a,b)=>cmp(a,b)<=0?a:b,max=(a,b)=>cmp(a,b)>=0?a:b,sq=x=>mul(x,x),sum=v=>v.reduce(add,Z),hull=(a,b)=>[min(a[0],b[0]),max(a[1],b[1])],plus=(a,b)=>[add(a[0],b[0]),add(a[1],b[1])],product=(a,b)=>{const x=a.flatMap(t=>b.map(u=>mul(t,u)));return [x.reduce(min),x.reduce(max)]},scale=(a,b)=>product(a,[b,b]),square=b=>[cmp(b[0],Z)<=0&&cmp(b[1],Z)>=0?Z:min(sq(b[0]),sq(b[1])),max(sq(b[0]),sq(b[1]))],str=b=>b.map(fmt),out=A=>A.map(str),inside=(a,b)=>cmp(a[0],b[0])>0&&cmp(a[1],b[1])<0;
 function isqrt(n){if(n<2n)return n;let x=1n<<BigInt(Math.ceil(n.toString(2).length/2));while(true){const y=(x+n/x)>>1n;if(y>=x)return x;x=y}}
 function sqrtBounds(x,bits){const [n,d]=x,N=isqrt(n),D=isqrt(d);if(N*N===n&&D*D===d){const v=rat(N,D);return [v,v]}const shift=Math.max(0,Math.ceil((d.toString(2).length-n.toString(2).length)/2))+bits,s=1n<<BigInt(shift),k=isqrt(n*s*s/d);return [rat(k,s),rat(k+1n,s)]}
 function integrate(scope,input,options){
  if(!exact(scope,["id","frame","unit","dimension"])||!label(scope.id)||!label(scope.frame)||!label(scope.unit)||!integer(scope.dimension,2,32))return bad("scope");
  if(!exact(input,["relativePositionBoundsClosed","velocityBoundsClosed","muBoundsClosed","duration"])||!exact(options,["bits","maxStep","maxSteps","maxHalvings","maxIterations","positionPadding","velocityPadding","minimumRadiusSquared"]))return bad("record");
  const n=scope.dimension,bounds=b=>{if(!arr(b)||b.length!==2)return null;const a=b.map(q);return a.every(Boolean)&&cmp(a[0],a[1])<=0?a:null},vec=v=>{if(!arr(v)||v.length!==n)return null;const a=v.map(bounds);return a.every(Boolean)?a:null};
  const X0=vec(input.relativePositionBoundsClosed),V0=vec(input.velocityBoundsClosed),mu=bounds(input.muBoundsClosed),duration=q(input.duration),maxStep=q(options.maxStep),xp=q(options.positionPadding),vp=q(options.velocityPadding),guard=q(options.minimumRadiusSquared);
  if(!X0||!V0||!mu||cmp(mu[0],Z)<=0||![duration,maxStep,xp,vp].every(x=>x&&cmp(x,Z)>0)||!guard||cmp(guard,Z)<0||!integer(options.bits,16,96)||!integer(options.maxSteps,1,64)||!integer(options.maxHalvings,0,8)||!integer(options.maxIterations,1,8))return bad("domain-or-options");
  const denom=1n<<BigInt(options.bits);
  const floor=(n,d)=>{const v=n/d;return n<0n&&n%d!==0n?v-1n:v},round=b=>[rat(floor(b[0][0]*denom,b[0][1]),denom),rat(-floor(-b[1][0]*denom,b[1][1]),denom)];
  const inflate=(b,p)=>round([sub(b[0],p),add(b[1],p)]);
  function radial(X){const s=X.map(square);return [sum(s.map(x=>x[0])),sum(s.map(x=>x[1]))]}
  function field(X){const s=radial(X);if(cmp(s[0],guard)<=0)return {s,A:null};const alpha=[sqrtBounds(div(O,s[1]),options.bits)[0],sqrtBounds(div(O,s[0]),options.bits)[1]],c=[div(mul(mu[0],alpha[0]),s[1]),div(mul(mu[1],alpha[1]),s[0])];return {s,A:X.map(x=>round(scale(product(x,c),neg(O))))}}
  let fieldEvaluations=0,attempts=0,failedAttempts=0;const failures={},segments=[];
  function attempt(X,V,h){
   const time=[Z,h];let U=X.map((x,i)=>inflate(plus(x,product(time,V[i])),xp)),W=V.map(x=>inflate(x,vp));
   for(let j=1;j<=options.maxIterations;j++){
    fieldEvaluations++;const {s,A}=field(U);if(!A)return {status:"clearance-not-certified",iterations:j,radiusSquaredBoundsClosed:str(s)};
    const Y=X.map((x,i)=>plus(x,product(time,W[i]))),B=V.map((v,i)=>plus(v,product(time,A[i])));
    if(Y.every((x,i)=>inside(x,U[i]))&&B.every((v,i)=>inside(v,W[i]))){
     // Second-order integral endpoint enclosure, not an assumed constant acceleration.
     const X1=X.map((x,i)=>round(plus(plus(x,scale(V[i],h)),scale(A[i],div(sq(h),T))))),V1=V.map((v,i)=>round(plus(v,scale(A[i],h))));
     return {status:"certified",iterations:j,U,W,A,s,Y,B,X1,V1};
    }
    if(j<options.maxIterations){U=U.map((x,i)=>inflate(hull(x,Y[i]),xp));W=W.map((v,i)=>inflate(hull(v,B[i]),vp))}
   }
   return {status:"tube-inclusion-not-certified",iterations:options.maxIterations};
  }
  let elapsed=Z,X=X0,V=V0,stop=null,minClearance=null;
  const initialS=radial(X0);
  if(cmp(initialS[0],guard)<=0)stop={code:"initial-clearance-not-certified",radiusSquaredBoundsClosed:str(initialS)};
  while(!stop&&cmp(elapsed,duration)<0&&segments.length<options.maxSteps){
   let h=min(maxStep,sub(duration,elapsed)),accepted=null,history=[];
   for(let k=0;k<=options.maxHalvings;k++){
    attempts++;const t=attempt(X,V,h);
    if(t.status==="certified"){accepted={...t,h,halvings:k};break}
    failedAttempts++;failures[t.status]=(failures[t.status]??0)+1;history.push({stepSize:fmt(h),...t});h=div(h,T);
   }
   if(!accepted){stop={code:"step-certification-exhausted",elapsed:fmt(elapsed),attempts:history};break}
   const a=accepted,end=add(elapsed,a.h);
   minClearance=minClearance===null?a.s[0]:min(minClearance,a.s[0]);
   segments.push({index:segments.length,elapsedIntervalClosed:[fmt(elapsed),fmt(end)],stepSize:fmt(a.h),halvings:a.halvings,iterations:a.iterations,rejectedAttempts:history,initial:{relativePositionBoundsClosed:out(X),velocityBoundsClosed:out(V)},tube:{relativePositionBoundsClosed:out(a.U),velocityBoundsClosed:out(a.W),accelerationBoundsClosed:out(a.A),radiusSquaredBoundsClosed:str(a.s)},picardImage:{relativePositionBoundsClosed:out(a.Y),velocityBoundsClosed:out(a.B)},endpoint:{relativePositionBoundsClosed:out(a.X1),velocityBoundsClosed:out(a.V1)}});
   X=a.X1;V=a.V1;elapsed=end;
  }
  const complete=cmp(elapsed,duration)===0;
  if(!complete&&!stop)stop={code:"accepted-step-budget-exhausted",elapsed:fmt(elapsed)};
  return R("ok",{scope,method:"rational-picard-tube-with-integral-endpoint-enclosure",statusDetail:complete?"certified-complete":segments.length?"certified-prefix":"not-certified",input,options,certifiedElapsed:fmt(elapsed),requestedDuration:fmt(duration),continuousClearance:{certifiedThroughElapsed:fmt(elapsed),minimumRadiusSquaredLowerBound:minClearance===null?null:fmt(minClearance),requestedIntervalCertified:complete},segments,endpoint:{relativePositionBoundsClosed:out(X),velocityBoundsClosed:out(V)},stop,work:{acceptedSteps:segments.length,attempts,failedAttempts,failures,fieldEvaluations,fieldEvaluationUpperBound:options.maxSteps*(options.maxHalvings+1)*options.maxIterations},limitations:{conditionalOnDeclaredInitialBoxAndConstantMu:true,fixedGravityCenter:true,correlationPreserved:false,endpointBoundsSharp:false,collisionProvenByFailure:false,physicalValidation:false}});
 }
 return Object.freeze({integrate});
}
export const {integrate}=createValidatedGravity(K);
