// N06e exact piecewise trajectory join and impulse audit.
import * as K from './kernel.mjs';
import * as S from './inverse-spline.mjs';
function createJoins(K,S){
 const {rat,add,sub,mul,div,neg,cmp,fmt,parseRational,arr,exact,label,integer,R,bad}=K,Z=rat(0n),O=rat(1n),T=rat(2n),zero=x=>cmp(x,Z)===0,parse=x=>parseRational(x,96),str=v=>v.map(fmt),plus=(a,b)=>a.map((x,i)=>add(x,b[i])),minus=(a,b)=>a.map((x,i)=>sub(x,b[i])),scale=(v,c)=>v.map(x=>mul(x,c)),dot=(a,b)=>a.reduce((s,x,i)=>add(s,mul(x,b[i])),Z),eq=(a,b)=>a.every((x,i)=>cmp(x,b[i])===0),ev=(p,q)=>p.reduceRight((s,x)=>add(mul(s,q),x),Z),der=p=>p.slice(1).map((x,i)=>mul(x,rat(BigInt(i+1))));
 function audit(scope,input){
  if(!exact(scope,["id","frame","unit","dimension"])||!label(scope.id)||!label(scope.frame)||!label(scope.unit)||!integer(scope.dimension,1,32))return bad("scope");
  const n=scope.dimension,vec=x=>{if(!arr(x)||x.length!==n)return null;const v=x.map(parse);return v.every(Boolean)?v:null};
  if(!exact(input,["mass","segments","impulses"])||!arr(input.segments)||input.segments.length<1||input.segments.length>64||!arr(input.impulses)||input.impulses.length!==input.segments.length-1)return bad("chain");
  const mass=parse(input.mass);if(!mass||cmp(mass,Z)<=0)return bad("mass");
  const segments=[],ids=new Set(),impulses=[];
  for(const imp of input.impulses){if(imp===null){impulses.push(null);continue}const i=vec(imp);if(!i)return bad("impulse");impulses.push(i)}
  for(const s of input.segments){
   if(!exact(s,["id","center","scale","duration","coefficients"])||!label(s.id)||ids.has(s.id)||!arr(s.coefficients)||s.coefficients.length!==n)return bad("segment");
   ids.add(s.id);const c=vec(s.center),a=parse(s.scale),d=parse(s.duration),p=s.coefficients.map(v=>arr(v)&&v.length>=1&&v.length<=4?v.map(parse):null);
   if(!c||!a||!d||cmp(a,Z)<=0||cmp(d,Z)<=0||p.some(v=>!v||v.some(x=>!x)))return bad("segment-domain");
   const record={id:s.id,frame:scope.frame,center:str(c),scale:fmt(a),coefficients:p.map(str)},pole=S.classify(record);if(pole.status!=="ok")return bad("pole-classification");
   function endpoint(q){const X=p.map(v=>ev(v,q)),v=p.map(v=>div(ev(der(v),q),d)),w=p.map(v=>div(ev(der(der(v)),q),mul(d,d)));return {X,v,w,p:scale(v,mass)}}
   segments.push({id:s.id,c,a,d,p,pole,start:endpoint(Z),end:endpoint(O)});
  }
  function transform(s,X,v,p){const x=minus(X,s.c),r=dot(x,x);if(zero(r))return null;const factor=div(mul(s.a,s.a),r),reflect=b=>minus(scale(x,div(mul(T,dot(x,b)),r)),b);return {position:str(scale(x,neg(factor))),velocity:str(scale(reflect(v),factor)),momentum:str(scale(reflect(p),div(O,factor)))}}
  const ep=e=>({position:str(e.X),velocity:str(e.v),acceleration:str(e.w),momentum:str(e.p)}),kin=e=>div(dot(e.p,e.p),mul(T,mass)),zeros=Array(n).fill(Z),zv=v=>v.every(zero);
  let time=Z,segmentSum=zeros,joinSum=zeros;const summaries=[],joins=[];
  for(let i=0;i<segments.length;i++){
   const s=segments[i],delta=minus(s.end.p,s.start.p);segmentSum=plus(segmentSum,delta);
   summaries.push({id:s.id,center:str(s.c),scale:fmt(s.a),duration:fmt(s.d),coefficients:s.p.map(str),startTime:fmt(time),endTime:fmt(add(time,s.d)),poleClassification:s.pole.classification,start:ep(s.start),end:ep(s.end),momentumChange:str(delta)});
   time=add(time,s.d);if(i===segments.length-1)continue;
   const t=segments[i+1],l=s.end,r=t.start,positionJump=minus(r.X,l.X),connected=zv(positionJump),dv=minus(r.v,l.v),dw=minus(r.w,l.w),dp=minus(r.p,l.p),decl=impulses[i],leftChart=transform(s,l.X,l.v,l.p),rightChart=transform(t,r.X,r.v,r.p);
   const bridge=connected?transform(t,l.X,l.v,l.p):null; // same physical left state reexpressed in right chart
   const chartResidual=bridge&&rightChart?str(minus(rightChart.momentum.map(x=>parseRational(x)),bridge.momentum.map(x=>parseRational(x)))):null;
   const chartVelocityResidual=bridge&&rightChart?str(minus(rightChart.velocity.map(x=>parseRational(x)),bridge.velocity.map(x=>parseRational(x)))):null;
   if(connected)joinSum=plus(joinSum,dp);
   joins.push({left:s.id,right:t.id,time:fmt(time),positionJump:str(positionJump),classification:!connected?"position-gap":!zv(dv)?"momentum-jump":!zv(dw)?"acceleration-jump":"C2-match",chartChanged:!eq(s.c,t.c)||cmp(s.a,t.a)!==0,velocityJump:connected?str(dv):null,accelerationJump:connected?str(dw):null,impliedImpulse:connected?str(dp):null,declaredImpulse:decl===null?null:str(decl),impulseStatus:!connected?"unresolved-position-gap":decl===null?"undeclared":eq(dp,decl)?"matches":"mismatch",impulseResidual:connected&&decl!==null?str(minus(dp,decl)):null,kineticChange:connected?fmt(sub(kin(r),kin(l))):null,midpointImpulseWork:connected?fmt(dot(scale(plus(l.v,r.v),rat(1n,2n)),dp)):null,leftChart,rightChart,leftStateInRightChart:bridge,commonChartMomentumJump:chartResidual,commonChartVelocityJump:chartVelocityResidual,bridgeStatus:!connected?"unresolved-position-gap":bridge&&rightChart?"ok":"right-chart-pole"});
  }
  const connected=joins.every(j=>j.classification!=="position-gap"),net=minus(segments.at(-1).end.p,segments[0].start.p);
  return R("ok",{scope:{...scope},mass:fmt(mass),duration:fmt(time),segments:summaries,joins,positionContinuous:connected,allDeclaredImpulsesMatch:joins.every(j=>j.impulseStatus==="matches"),momentumBudget:connected?{net:str(net),withinSegments:str(segmentSum),junctions:str(joinSum),balance:str(minus(net,plus(segmentSum,joinSum)))}:null});
 }
 return Object.freeze({audit});
}
export const {audit}=createJoins(K,S);
