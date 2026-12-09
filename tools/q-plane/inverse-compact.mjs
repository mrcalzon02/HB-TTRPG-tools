// N07 compact inverse spline jets and directional pole diagnostics.
import * as K from './kernel.mjs';
import * as S from './inverse-spline.mjs';
function createCompact(K,S){
 const {rat,add,sub,mul,div,neg,cmp,fmt,parseRational,arr,exact,R,bad}=K,Z=rat(0n),O=rat(1n),T=rat(2n),zero=x=>cmp(x,Z)===0,parse=x=>parseRational(x,96),str=v=>v.map(fmt),dot=(a,b)=>a.reduce((s,x,i)=>add(s,mul(x,b[i])),Z);
 const factorial=[O,O,T,rat(6n)],binom=[[1],[1,1],[1,2,1],[1,3,3,1]],pow=(x,n)=>Array.from({length:n},()=>x).reduce(mul,O);
 const series=(f)=>Array.from({length:4},(_,i)=>f(i)),constant=x=>[x,Z,Z,Z],plus=(a,b)=>a.map((x,i)=>add(x,b[i])),minus=(a,b)=>a.map((x,i)=>sub(x,b[i])),scale=(a,c)=>a.map(x=>mul(x,c)),product=(a,b)=>series(i=>Array.from({length:i+1},(_,j)=>mul(a[j],b[i-j])).reduce(add,Z));
 function quotient(a,b){const out=[];for(let i=0;i<4;i++){let s=a[i];for(let j=1;j<=i;j++)s=sub(s,mul(b[j],out[i-j]));out.push(div(s,b[0]))}return out}
 const inner=(a,b)=>a.reduce((s,x,i)=>plus(s,product(x,b[i])),constant(Z)),derivatives=j=>series(i=>str(j.map(x=>mul(x[i],factorial[i]))));
 function inspect(input,q,duration){
  const classification=S.classify(input);if(classification.status!=="ok")return classification;
  const t=parse(q),T0=parse(duration);if(!t||cmp(t,Z)<0||cmp(t,O)>0)return bad("progression","undefined");if(!T0||cmp(T0,Z)<=0)return bad("duration");
  const a=parse(input.scale),A=mul(a,a),center=input.center.map(parse),p=input.coefficients.map(v=>v.map(parse));
  // Coefficients of x(q+h/T0), not derivatives in normalized progression.
  const x=p.map((v,j)=>series(i=>{let s=Z;for(let k=i;k<v.length;k++)s=add(s,mul(v[k],mul(rat(BigInt(binom[k][i])),pow(t,k-i))));if(i===0)s=sub(s,center[j]);return div(s,pow(T0,i))}));
  const r=inner(x,x),den=plus(constant(A),r),U=[...x.map(v=>quotient(scale(v,neg(mul(T,a))),den)),quotient(minus(constant(A),r),den)];
  const backDen=plus(constant(O),U.at(-1)),back=U.slice(0,-1).map(v=>quotient(scale(v,neg(a)),backDen)),pole=zero(r[0]),source=derivatives(x),compact=derivatives(U),recovered=derivatives(back);
  const ordinary=pole?null:str(x.map(v=>div(neg(mul(A,v[0])),r[0])));
  const speed2=dot(U.map(v=>v[1]),U.map(v=>v[1]));
  const roundExpected=div(mul(mul(rat(4n),A),dot(x.map(v=>v[1]),x.map(v=>v[1]))),mul(den[0],den[0]));
  let germ=null;
  if(pole){
   const order=[1,2,3].find(i=>x.some(v=>!zero(v[i])))??null;
   if(order===null)germ={kind:"identically-pole",order:null,leadingCoefficient:null,sourceRadialBefore:null,sourceRadialAfter:null,inverseRadialBefore:null,inverseRadialAfter:null,compactLeadingCoefficient:null};
   else{
    const leading=x.map(v=>v[order]),before=scale(leading,order%2?neg(O):O),hasBefore=cmp(t,Z)>0,hasAfter=cmp(t,O)<0;
    germ={kind:!hasBefore||!hasAfter?"endpoint-contact":order%2?"opposite-radial-sides":"same-radial-side",order,leadingCoefficient:str(leading),sourceRadialBefore:hasBefore?str(before):null,sourceRadialAfter:hasAfter?str(leading):null,inverseRadialBefore:hasBefore?str(scale(before,neg(O))):null,inverseRadialAfter:hasAfter?str(scale(leading,neg(O))):null,compactLeadingCoefficient:str(U.map(v=>v[order]))};
   }
  }
  return R("ok",{sourceRecord:classification.source,q:fmt(t),duration:fmt(T0),elapsedTime:fmt(mul(t,T0)),poleClassification:classification.classification,poleRoots:classification.roots,ordinaryInverse:{status:pole?"undefined-at-pole":"ok",position:ordinary},sourceJet:source,compactInverseJet:compact,recoveredSourceJet:recovered,compactSpeedSquared:fmt(speed2),sourceRoundSpeedSquared:fmt(roundExpected),headingStatus:zero(speed2)?"stationary":"regular",poleGerm:germ});
 }
 return Object.freeze({inspect});
}
export const {inspect}=createCompact(K,S);
