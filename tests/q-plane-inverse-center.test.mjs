import * as K from "../tools/q-plane/kernel.mjs";
function exercise(K){
 const {rat,add,sub,mul,div,neg,cmp}=K,Z=rat(0n),O=rat(1n),T=rat(2n),range=n=>Array.from({length:n},(_,i)=>i),eq=(x,y)=>cmp(x,y)===0,dot=(x,y)=>x.map((a,i)=>mul(a,y[i])).reduce(add,Z),norm=x=>dot(x,x),scale=(x,c)=>x.map(v=>mul(v,c)),diff=(x,y)=>x.map((v,i)=>sub(v,y[i])),same=(x,y)=>x.length===y.length&&x.every((v,i)=>eq(v,y[i])),dist=(x,y)=>norm(diff(x,y)),pow=(p,k)=>k<0?div(O,pow(p,-k)):range(k).reduce(a=>mul(a,p),O);
 // Coordinates x=null denote the unique compactification pole; never an IEEE Infinity vector.
 function J(x,a){if(x===null)return null;return scale(x,neg(div(mul(a,a),norm(x))))}
 function compact(x,a,n){if(x===null)return [...range(n).map(()=>Z),O];const A=mul(a,a),r=norm(x),d=add(A,r);return [...scale(x,div(mul(T,a),d)),div(sub(r,A),d)]}
 function chart(u,a){const t=u[u.length-1];return eq(t,O)?null:scale(u.slice(0,-1),div(a,sub(O,t)))}
 function swap(x,a,n){if(x===null)return range(n).map(()=>Z);return eq(norm(x),Z)?null:J(x,a)}
 function cross(A,B,C,D){return div(mul(dist(A,C),dist(B,D)),mul(dist(A,D),dist(B,C)))}
 let seed=0x514e3162,assertions=0;const groups={};
 const rand=n=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return (seed>>>8)%n};
 function check(k,v){if(!v)throw Error(k);assertions++;groups[k]=(groups[k]||0)+1}
 const dims=[1,2,3,4,8,16,32];
 for(const n of dims){
  const zero=range(n).map(()=>Z),a=rat(3n,2n),south=compact(zero,a,n),north=compact(null,a,n);
  check("pole swap",swap(zero,a,n)===null&&same(swap(null,a,n),zero));
  check("compact poles antipodal",same(north,scale(south,neg(O))));
  check("pole chart roundtrip",chart(north,a)===null&&same(chart(south,a),zero));
  for(let i=0;i<40;i++){
   const vec=()=>{const x=range(n).map(()=>rat(BigInt(rand(41)-20),BigInt(1+rand(7))));if(eq(norm(x),Z))x[0]=O;return x};
   const x=vec(),u=compact(x,a,n),j=swap(x,a,n),v=compact(j,a,n);
   check("unit sphere",eq(norm(u),O));check("antipodal inversion",same(v,scale(u,neg(O))));
   check("chart roundtrip",same(chart(u,a),x));check("pole exchange twice",same(swap(j,a,n),x));
   const y=vec(),uy=compact(y,a,n),den=mul(add(mul(a,a),norm(x)),add(mul(a,a),norm(y)));
   check("compact chordal distance",eq(dist(u,uy),div(mul(mul(rat(4n),mul(a,a)),dist(x,y)),den)));
   check("compact metric antipodal invariance",eq(dist(u,uy),dist(v,compact(swap(y,a,n),a,n))));
   const xs=[x];while(xs.length<4){const z=vec();if(!xs.some(w=>same(w,z)))xs.push(z)}
   const A=cross(...xs),B=cross(...xs.map(w=>swap(w,a,n))),C=cross(...xs.map(w=>compact(w,a,n)));
   check("absolute squared cross ratio invariant",eq(A,B)&&eq(A,C));
   const p=rat(BigInt([2,3,5,7,11][rand(5)])),e=rand(13)-6,r=mul(a,pow(p,e)),ri=mul(a,pow(p,-e)),w=range(n).map((_,j)=>j===0?r:Z);
   check("prime exponent reversal",eq(swap(w,a,n)[0],neg(ri)));
   check("paired radial volume scale",eq(mul(pow(div(r,a),n),pow(div(ri,a),n)),O));
   if(n>=3){
    // spherical normal coordinate: not original Euclidean signed distance
    check("spherical normal sign reversal",same(v.slice(2,-1),scale(u.slice(2,-1),neg(O))));
   }
  }
 }
 // Counterexample: original peak at q=1/2, transformed peak cannot be there.
 // r(q)=(1+q,0,4q(1-q)); D'(1/2)=0, r dot r' = 3/2.
 const x=[rat(3n,2n),Z,O],dx=[O,Z,Z],a=O,r2=norm(x);
 const dz=neg(div(O,r2)),dzdq=div(mul(T,dot(x,dx)),mul(r2,r2));
 check("original maximum inverse not stationary",eq(dz,rat(-4n,13n))&&eq(dzdq,rat(48n,169n)));
 // Off-center hyperplane x_n=d maps to sphere |y+a²/(2d)e_n|²=(a²/2d)².
 for(let i=1;i<=80;i++){const d=rat(BigInt(i),7n),a=rat(2n),x=[rat(BigInt(i-40),3n),d],y=swap(x,a,2),c=div(mul(a,a),mul(T,d));check("off-center line maps to circle",eq(norm([y[0],add(y[1],c)]),mul(c,c)))}
 return {assertions,groups,fixtures:dims.length*40,dims,seed:"0x514e3162"}
}
console.log(JSON.stringify(exercise(K),null,2));
