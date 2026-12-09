// N07c local dynamic compact reciprocal jets.
import * as K from './kernel.mjs';
function createDynamic(K){
 const {rat,add,sub,mul,div,neg,cmp,fmt,parseRational,arr,exact,label,integer,R,bad}=K,Z=rat(0n),O=rat(1n),T=rat(2n),F=rat(4n),zero=x=>cmp(x,Z)===0,parse=x=>parseRational(x,96),str=v=>v.map(fmt),dot=(a,b)=>a.reduce((s,x,i)=>add(s,mul(x,b[i])),Z),scale=(v,c)=>v.map(x=>mul(x,c)),plus=(a,b)=>a.map((x,i)=>add(x,b[i])),minus=(a,b)=>a.map((x,i)=>sub(x,b[i])),mv=(A,v)=>A.map(row=>dot(row,v)),tr=A=>A.map((_,i)=>A.map(row=>row[i]));
 // Degree-two Taylor arithmetic, coefficient 2 is half the second time derivative.
 const jc=x=>[x,Z,Z],ja=plus,js=minus,jm=(a,b)=>[mul(a[0],b[0]),add(mul(a[0],b[1]),mul(a[1],b[0])),add(add(mul(a[0],b[2]),mul(a[1],b[1])),mul(a[2],b[0]))],jd=(a,b)=>{const c0=div(a[0],b[0]),c1=div(sub(a[1],mul(b[1],c0)),b[0]);return [c0,c1,div(sub(sub(a[2],mul(b[1],c1)),mul(b[2],c0)),b[0])]},pack=(x,v,w)=>x.map((a,i)=>[a,v[i],div(w[i],T)]),unpack=j=>[j.map(x=>x[0]),j.map(x=>x[1]),j.map(x=>mul(T,x[2]))],jdot=(v,w)=>v.reduce((s,x,i)=>ja(s,jm(x,w[i])),jc(Z));
 function transform(scope,frame,source,model){
  if(!exact(scope,["id","frame","unit","dimension","scale"])||!label(scope.id)||!label(scope.frame)||!label(scope.unit)||!integer(scope.dimension,1,32))return bad("scope");
  const n=scope.dimension,a=parse(scope.scale);if(!a||cmp(a,Z)<=0)return bad("scale");
  if(!exact(frame,["center","velocity","acceleration","scaleVelocity","scaleAcceleration","orientation","angularVelocity","angularAcceleration"])||!exact(source,["position","velocity","acceleration"])||!exact(model,["mass","force"]))return bad("record");
  const vec=x=>{if(!arr(x)||x.length!==n)return null;const v=x.map(parse);return v.every(Boolean)?v:null},mat=x=>{if(!arr(x)||x.length!==n)return null;const v=x.map(vec);return v.every(Boolean)?v:null};
  const C=vec(frame.center),Cv=vec(frame.velocity),Cw=vec(frame.acceleration),av=parse(frame.scaleVelocity),aw=parse(frame.scaleAcceleration),Q=mat(frame.orientation),B=mat(frame.angularVelocity),Bd=mat(frame.angularAcceleration),X=vec(source.position),v=vec(source.velocity),w=vec(source.acceleration),m=parse(model.mass),force=vec(model.force);
  if(!C||!Cv||!Cw||!av||!aw||!Q||!B||!Bd||!X||!v||!w||!m||cmp(m,Z)<=0||!force)return bad("domain");
  const QT=tr(Q);for(let i=0;i<n;i++)for(let j=0;j<n;j++){if(cmp(dot(QT[i],QT[j]),i===j?O:Z)!==0)return bad("orientation-not-orthogonal");if(!zero(add(B[i][j],B[j][i]))||!zero(add(Bd[i][j],Bd[j][i])))return bad("angular-not-skew")}
  const aj=[a,av,div(aw,T)],x=mv(QT,minus(X,C)),u=minus(mv(QT,minus(v,Cv)),mv(B,x));
  const bodyAcceleration=W=>minus(minus(minus(mv(QT,minus(W,Cw)),scale(mv(B,u),T)),mv(Bd,x)),mv(B,mv(B,x)));
  const b=bodyAcceleration(w),modelB=bodyAcceleration(scale(force,div(O,m)));
  function embed(body){const z=pack(x,u,body).map(v=>jd(v,aj)),r=jdot(z,z),den=ja(jc(O),r);return [...z.map(v=>jd(scale(v,neg(T)),den)),jd(js(jc(O),r),den)]}
  const Uj=embed(b),[U,V,W]=unpack(Uj),modelW=unpack(embed(modelB))[2],r=dot(x,x),pole=zero(r),A=mul(a,a),den=add(A,r);
  const recovered=unpack(Uj.slice(0,-1).map(v=>jd(jm(aj,scale(v,neg(O))),ja(jc(O),Uj.at(-1)))));
  const [rx,ru,rb]=recovered,absX=plus(C,mv(Q,rx)),absV=plus(Cv,mv(Q,plus(ru,mv(B,rx)))),absW=plus(Cw,mv(Q,plus(plus(plus(rb,scale(mv(B,ru),T)),mv(Bd,rx)),mv(B,mv(B,rx)))));
  // Spatial differential at fixed frame and scale, acting on an absolute physical vector.
  function differential(h){const k=mv(QT,h),inner=dot(x,k),den2=mul(den,den);return [...plus(scale(k,div(neg(mul(T,a)),den)),scale(x,div(mul(mul(F,a),inner),den2))),div(neg(mul(mul(F,A),inner)),den2)]}
  const physicalV=differential(v),res=minus(scale(w,m),force),resW=minus(W,modelW),germ=pole?(!u.every(zero)?{kind:"first-order",order:1,relativeLeadingCoefficient:str(u),compactLeadingCoefficient:str(V),radialParity:"opposite-radial-sides"}:!b.every(zero)?{kind:"second-order",order:2,relativeLeadingCoefficient:str(scale(b,div(O,T))),compactLeadingCoefficient:str(scale(W,div(O,T))),radialParity:"same-radial-side"}:{kind:"unresolved-higher-order-or-stationary",order:null,relativeLeadingCoefficient:null,compactLeadingCoefficient:null,radialParity:null}):null;
  return R("ok",{scope:{...scope,scale:fmt(a)},frame:{center:str(C),velocity:str(Cv),acceleration:str(Cw),scaleVelocity:fmt(av),scaleAcceleration:fmt(aw),orientation:Q.map(str),angularVelocity:B.map(str),angularAcceleration:Bd.map(str)},model:{mass:fmt(m),force:str(force)},source:{position:str(X),velocity:str(v),acceleration:str(w),forceResidual:str(res)},bodyJet:[str(x),str(u),str(b)],compact:{position:str(U),velocity:str(V),acceleration:str(W),modelAcceleration:str(modelW),accelerationResidual:str(resW),transportedPhysicalVelocity:str(physicalV),drift:str(minus(V,physicalV)),speedSquared:fmt(dot(V,V))},ordinaryInverse:{status:pole?"undefined-at-pole":"ok",position:pole?null:str(scale(x,neg(div(A,r))))},recoveredSource:{position:str(absX),velocity:str(absV),acceleration:str(absW)},headingStatus:V.every(zero)?"stationary":"regular",poleGerm:germ});
 }
 return Object.freeze({transform});
}
export const {transform}=createDynamic(K);
