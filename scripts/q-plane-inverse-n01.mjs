import * as K from "../tools/q-plane/kernel.mjs";
function exercise(K){
 const {rat,add,sub,mul,div,neg,cmp}=K,Z=rat(0n),O=rat(1n),range=n=>Array.from({length:n},(_,i)=>i);
 const dot=(x,y)=>x.map((a,i)=>mul(a,y[i])).reduce(add,Z),norm2=x=>dot(x,x),scale=(x,a)=>x.map(v=>mul(v,a)),minus=(x,y)=>x.map((a,i)=>sub(a,y[i])),same=(a,b)=>cmp(a,b)===0,sameV=(x,y)=>x.length===y.length&&x.every((v,i)=>same(v,y[i]));
 const inv=(x,a2)=>same(norm2(x),Z)?null:scale(x,neg(div(a2,norm2(x))));
 const power=(x,n)=>range(n).reduce(a=>mul(a,x),O);
 const jac=(x,v,a2)=>{const r=norm2(x),c=div(a2,r);return scale(minus(v,scale(x,div(mul(rat(2n),dot(x,v)),r))),neg(c))};
 let seed=0x514e3031,assertions=0;const groups={};
 const random=n=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return (seed>>>8)%n};
 const vec=n=>range(n).map(()=>rat(BigInt(random(31)-15),BigInt(1+random(9))));
 function check(k,b){if(!b)throw Error(k);assertions++;groups[k]=(groups[k]||0)+1}
 const dims=[1,2,3,4,8,16,32];
 for(const n of dims)for(let i=0;i<60;i++){
  const x=vec(n),y=vec(n),v=vec(n);if(same(norm2(x),Z))x[0]=O;if(same(norm2(y),Z))y[0]=O;
  const a=rat(BigInt(1+random(8)),BigInt(1+random(5))),a2=mul(a,a),lambda=rat(BigInt(1+random(8)),BigInt(1+random(5))),X=inv(x,a2),Y=inv(y,a2);
  check("involution",sameV(inv(X,a2),x));
  check("reversed radial pairing",same(dot(x,X),neg(a2)));
  check("reciprocal squared radius",same(mul(norm2(x),norm2(X)),mul(a2,a2)));
  check("inverse dilation",sameV(inv(scale(x,lambda),a2),scale(X,div(O,lambda))));
  check("inverted squared distance",same(norm2(minus(X,Y)),div(mul(mul(a2,a2),norm2(minus(x,y))),mul(norm2(x),norm2(y)))));
  const c=div(a2,norm2(x)),j=jac(x,v,a2);
  check("Jacobian conformal norm",same(norm2(j),mul(mul(c,c),norm2(v))));
  check("Jacobian radial sign",sameV(jac(x,x,a2),scale(x,c)));
  const tangent=minus(v,scale(x,div(dot(x,v),norm2(x))));
  check("Jacobian tangential sign",sameV(jac(x,tangent,a2),scale(tangent,neg(c))));
  // Differentiated dilation identity J(lambda*x) lambda*v = lambda^-1 J(x)v.
  check("inverse differential dilation",sameV(jac(scale(x,lambda),scale(v,lambda),a2),scale(j,div(O,lambda))));
  // n-volume factor for the image of an infinitesimal material region scaled by lambda:
  // conformal factor changes by lambda^-2 and original volume by lambda^n.
  const c2=div(a2,norm2(scale(x,lambda)));
  check("negative n scaling of volume",same(mul(power(c2,n),power(lambda,n)),div(power(c,n),power(lambda,n))));
  check("origin excluded",inv(range(n).map(()=>Z),a2)===null);
  if(n>=3){
   // Inherited plane span of first two axes, centered at inversion origin.
   const normal=x.slice(2),inverseNormal=X.slice(2);
   check("origin-plane signed normal reciprocity",sameV(inverseNormal,scale(normal,neg(c))));
  }
 }
 return {assertions,groups,fixtures:dims.length*60,dims,seed:"0x514e3031"}
}
console.log(JSON.stringify(exercise(K),null,2));
