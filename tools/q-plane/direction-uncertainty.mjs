// N08b certified ellipsoidal direction uncertainty.
import * as K from './kernel.mjs';
function createDirectionUncertainty(K){
 const {rat,add,sub,mul,div,neg,cmp,fmt,parseRational,arr,exact,label,integer,R,bad}=K,Z=rat(0n),O=rat(1n),zero=x=>cmp(x,Z)===0,min=(a,b)=>cmp(a,b)<=0?a:b,max=(a,b)=>cmp(a,b)>=0?a:b,str=v=>v.map(fmt),dot=(a,b)=>a.reduce((s,x,i)=>add(s,mul(x,b[i])),Z),scale=(v,c)=>v.map(x=>mul(x,c)),minus=(a,b)=>a.map((x,i)=>sub(x,b[i])),parse=x=>parseRational(x,96),sq=x=>mul(x,x);
 // Outward rational square root bounds with adaptive magnitude, exact integer sqrt.
 function isqrt(n){if(n<2n)return n;let x=1n<<BigInt(Math.ceil(n.toString(2).length/2));while(true){const y=(x+n/x)>>1n;if(y>=x)return x;x=y}}
 function sqrtBounds(x,bits){if(zero(x))return [Z,Z];const [n,d]=x,rootN=isqrt(n),rootD=isqrt(d);if(rootN*rootN===n&&rootD*rootD===d){const v=rat(rootN,rootD);return [v,v]}const shift=Math.max(0,Math.ceil((d.toString(2).length-n.toString(2).length)/2))+bits;const s=1n<<BigInt(shift),k=isqrt(n*s*s/d);return [rat(k,s),rat(k+1n,s)]}
 // PSD Schur elimination with transformed RHS and row witnesses.
 function analyze(C,mu){const n=mu.length,A=C.map(v=>v.slice()),b=mu.slice(),W=Array.from({length:n},(_,i)=>Array.from({length:n},(_,j)=>i===j?O:Z));let rank=0,cost=Z,missing=null;
  for(let i=0;i<n;i++){const p=A[i][i];if(cmp(p,Z)<0)return null;
   if(zero(p)){if(A[i].slice(i+1).some(x=>!zero(x)))return null;if(!zero(b[i])&&!missing)missing=W[i];continue}
   rank++;cost=add(cost,div(sq(b[i]),p));
   for(let j=i+1;j<n;j++){const f=div(A[j][i],p);b[j]=sub(b[j],mul(f,b[i]));W[j]=minus(W[j],scale(W[i],f));}
   for(let j=i+1;j<n;j++)for(let k=j;k<n;k++){const v=sub(A[j][k],div(mul(A[j][i],A[i][k]),p));A[j][k]=v;A[k][j]=v}
  }
  let y=Array(n).fill(Z);
  if(!missing)for(let i=n-1;i>=0;i--)if(!zero(A[i][i]))y[i]=div(sub(b[i],A[i].slice(i+1).reduce((s,x,j)=>add(s,mul(x,y[i+j+1])),Z)),A[i][i]);
  return {rank,cost:missing?null:cost,witness:missing??y};
 }
 function inspect(scope,region,reference,bits=40){
  if(!exact(scope,["id","frame","unit","dimension"])||!label(scope.id)||!label(scope.frame)||!label(scope.unit)||!integer(scope.dimension,1,32)||!integer(bits,8,96))return bad("scope-or-precision");
  const n=scope.dimension,vec=v=>arr(v)&&v.length===n?v.map(parse):null;
  if(!exact(region,["mean","covariance","radiusSquared"])||!exact(reference,["id","frame","vector"])||!label(reference.id)||reference.frame!==scope.frame)return bad("record-or-reference");
  const mu=vec(region.mean),H=vec(reference.vector),k=parse(region.radiusSquared),C=arr(region.covariance)&&region.covariance.length===n?region.covariance.map(vec):null;
  if(!mu||mu.some(x=>!x)||!H||H.some(x=>!x)||!k||cmp(k,Z)<0||!C||C.some(v=>!v||v.some(x=>!x)))return bad("domain");
  const hn=dot(H,H);if(zero(hn))return bad("reference-zero");
  for(let i=0;i<n;i++)for(let j=0;j<i;j++)if(cmp(C[i][j],C[j][i])!==0)return bad("covariance-not-symmetric");
  const a=analyze(C,mu);if(!a)return bad("covariance-not-psd");
  const containsOrigin=a.cost!==null&&cmp(a.cost,k)<=0,quad=v=>dot(v,C.map(row=>dot(row,v))),trace=C.reduce((s,row,i)=>add(s,row[i]),Z),error2=mul(k,trace),mu2=dot(mu,mu),sqrt=x=>sqrtBounds(x,bits),[ml,mh]=sqrt(mu2),eh=sqrt(error2)[1];
  let low=max(Z,sub(ml,eh)),high=add(mh,eh);
  // A separating linear functional gives a second, independent norm lower bound.
  if(!containsOrigin){let w=a.witness;if(cmp(dot(w,mu),Z)<0)w=scale(w,neg(O));const wn=dot(w,w);if(!zero(wn)){const gap=sub(dot(w,mu),sqrt(mul(k,quad(w)))[1]);if(cmp(gap,Z)>0)low=max(low,div(gap,sqrt(wn)[1]));}}
  const nlo=sq(low),nhi=sq(high),center=dot(mu,H),spread2=mul(k,quad(H)),spread=sqrt(spread2)[1],dl=sub(center,spread),dh=add(center,spread);
  const sgn=cmp(dl,Z)>0?"positive":cmp(dh,Z)<0?"negative":zero(dl)&&zero(dh)?"zero":"undetermined";
  let projection=null,coherence=null;
  if(!containsOrigin&&cmp(nlo,Z)>0){
   const dmin=cmp(dl,Z)<=0&&cmp(dh,Z)>=0?Z:min(sq(dl),sq(dh)),dmax=max(sq(dl),sq(dh)),cs=[max(Z,div(dmin,mul(nhi,hn))),min(O,div(dmax,mul(nlo,hn)))];
   const radical=(sign,x)=>({sign:zero(x)?0:sign,squared:fmt(x)});
   projection={squaredBoundsClosed:str(cs),signedBoundsClosed:[radical(cmp(dl,Z)>=0?1:-1,cmp(dl,Z)>=0?cs[0]:cs[1]),radical(cmp(dh,Z)<=0?-1:1,cmp(dh,Z)<=0?cs[0]:cs[1])],sign:sgn,headingAngleRule:"acos-reverse-endpoints"};
  }
  if(!zero(mu2)&&cmp(error2,mu2)<0)coherence={definition:"cosine-to-nominal-direction",lower:{sign:1,squared:fmt(sub(O,div(error2,mu2)))},upper:{sign:1,squared:"1"},angularDeviationRule:"acos-of-lower"};
  return R("ok",{scope,reference:{...reference,vector:str(H)},region:{mean:str(mu),covariance:C.map(str),radiusSquared:fmt(k),rank:a.rank},precisionBits:bits,origin:{status:containsOrigin?"contained":"excluded",mahalanobisSquared:a.cost===null?null:fmt(a.cost),meanInCovarianceRange:a.cost!==null},normSquaredBoundsClosed:str([nlo,nhi]),referenceDot:{center:fmt(center),spreadSquared:fmt(spread2),boundsClosed:str([dl,dh]),sign:sgn},directionStatus:containsOrigin?"zero-direction-possible":projection?"certified-enclosure":"norm-bound-needs-refinement",projection,nominalCoherenceBound:coherence,conditionalProbability:{assumption:"mean-and-covariance-are-exact-population-moments",outsideRegionUpper:zero(k)?null:fmt(min(O,div(rat(BigInt(a.rank)),k))),note:"conditional Markov bound; not measured confidence or empirical calibration"}});
 }
 return Object.freeze({inspect});
}
export const {inspect}=createDirectionUncertainty(K);
