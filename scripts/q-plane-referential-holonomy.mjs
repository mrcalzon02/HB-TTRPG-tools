function exercise(){
 const pi=Math.PI,deg=x=>x*180/pi,rad=x=>x*pi/180;
 const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],norm=a=>Math.hypot(...a),mul=(a,k)=>a.map(x=>x*k),add=(a,b)=>a.map((x,i)=>x+b[i]),sub=(a,b)=>a.map((x,i)=>x-b[i]),unit=a=>mul(a,1/norm(a)),clamp=x=>Math.max(-1,Math.min(1,x)),wrap=x=>Math.atan2(Math.sin(x),Math.cos(x));
 const counts={},errors={};
 function check(k,e,t=1e-10){if(!Number.isFinite(e)||e>t)throw Error(k+": "+e);counts[k]=(counts[k]||0)+1;errors[k]=Math.max(errors[k]||0,e)}
 function rng(seed){let a=seed>>>0;return()=>{a=(a+0x6D2B79F5)>>>0;let t=a;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}}
 const r=rng(0x51484f4c);
 function sphere(){const z=2*r()-1,p=2*pi*r(),h=Math.sqrt(1-z*z);return [h*Math.cos(p),h*Math.sin(p),z]}
 function rotate(v,n,t){return add(add(mul(v,Math.cos(t)),mul(cross(n,v),Math.sin(t))),mul(n,dot(n,v)*(1-Math.cos(t))))}
 function transport(a,b,v){const c=clamp(dot(a,b)),k=cross(a,b),s=norm(k);if(s<1e-13){if(c>0)return v.slice();return null}return rotate(v,mul(k,1/s),Math.atan2(s,c))}
 function tangent(a){return unit(cross(a,Math.abs(a[2])<.9?[0,0,1]:[0,1,0]))}
 function angle(a,v,w){return Math.atan2(dot(a,cross(v,w)),dot(v,w))}
 function excess(a,b,c){return 2*Math.atan2(dot(a,cross(b,c)),1+dot(a,b)+dot(b,c)+dot(c,a))}
 function loop(a,b,c,t=tangent(a)){const v=transport(a,b,t),w=transport(b,c,v),z=transport(c,a,w);return {h:angle(a,t,z),z,v,w,t}}
 const generic=3000;
 for(let i=0;i<generic;i++){
  const a=sphere(),b=sphere(),c=sphere(),t=tangent(a);
  if(Math.min(1+dot(a,b),1+dot(b,c),1+dot(c,a))<1e-8){i--;continue}
  const h=loop(a,b,c,t),area=excess(a,b,c),direct=transport(a,c,t),reverse=loop(a,c,b,t);
  check("spherical area versus transported loop",Math.abs(wrap(h.h-area)));
  check("direct versus indirect arrival",Math.abs(wrap(angle(c,direct,h.w)-area)));
  check("reverse loop negates orientation",Math.abs(wrap(reverse.h+h.h)));
  check("transport tangency and norm",Math.max(Math.abs(dot(h.z,a)),Math.abs(dot(h.v,b)),Math.abs(dot(h.w,c)),Math.abs(norm(h.z)-1)));
  check("edge inverse",norm(sub(transport(b,a,h.v),t)));
  const m=unit(add(a,b));
  check("geodesic edge subdivision",norm(sub(transport(m,b,transport(a,m,t)),h.v)));
  const axis=sphere(),ang=2*pi*r(),R=v=>rotate(v,axis,ang),rotated=loop(R(a),R(b),R(c),R(t));
  check("proper rotation covariance",Math.abs(wrap(rotated.h-h.h)));
  const reflect=v=>[v[0],v[1],-v[2]],mir=loop(reflect(a),reflect(b),reflect(c),reflect(t));
  check("mirror reverses orientation with same side lengths",Math.max(Math.abs(wrap(mir.h+h.h)),Math.abs(dot(a,b)-dot(reflect(a),reflect(b))),Math.abs(dot(b,c)-dot(reflect(b),reflect(c))),Math.abs(dot(c,a)-dot(reflect(c),reflect(a)))));
 }
 const a=[1,0,0],t=[0,1,0],oct=loop(a,[0,1,0],[0,0,1],t);
 check("octant loop ninety degrees",Math.abs(oct.h-pi/2));
 check("antipodal edge requires extra path",transport(a,[-1,0,0],t)===null?0:1,0);
 check("coincident edge is identity",norm(sub(transport(a,a,t),t)),0);
 const sphereChart=(r,phi)=>[(1-r*r)/(1+r*r),2*r*Math.cos(phi)/(1+r*r),2*r*Math.sin(phi)/(1+r*r)];
 const H=(q,phi)=>2*Math.atan2(q*Math.sin(phi),1+q*Math.cos(phi));
 const primes=[2,3,5,7,11,13,17,19],scales=[3,7,19],degrees=[.5,1,2];
 let primeFixtures=0,smallProduct=0;
 for(const p0 of scales)for(const d of degrees)for(const p1 of primes)for(const p2 of primes){
  const r1=(p1/p0)**d,r2=(p2/p0)**d,q=r1*r2;
  for(const ph of [-170,-90,-30,30,90,170]){
   const phi=rad(ph),b=sphereChart(r1,0),c=sphereChart(r2,phi),h=loop(a,b,c,t).h,expected=H(q,phi);
   primeFixtures++;
   check("prime radial product holonomy",Math.abs(wrap(h-expected)));
   const reciprocal=loop(a,sphereChart(1/r1,0),sphereChart(1/r2,phi),t).h;
   check("reciprocal complementary holonomy",Math.abs(wrap(h+reciprocal-2*phi)));
   const inferred=Math.sin(h/2)/Math.sin(phi-h/2);
   check("inverse radial product on defined branch",Math.abs(inferred-q)/Math.max(1,q),2e-8);
   if(q<1-1e-12){smallProduct++;check("small-product principal-angle bound",Math.max(0,Math.abs(h)-2*Math.asin(q)))}
   if(Math.abs(q-1)<1e-12)check("unit-product azimuth identity",Math.abs(wrap(h-phi)));
  }
 }
 const rows=[[2,3],[3,5],[5,7],[7,7],[11,13]].map(([p1,p2])=>{const q=p1*p2/49;return {p1,p2,q,holonomyAt90Deg:deg(wrap(H(q,pi/2))),maxPrincipalAbsDeg:q<1?deg(2*Math.asin(q)):180}});
 return {seed:"0x51484f4c",genericTriangles:generic,primeFixtures,smallProduct,counts,errors,total:Object.values(counts).reduce((s,v)=>s+v,0),octant:{initialTangent:t,finalTangent:oct.z,rotationDeg:deg(oct.h)},examples:rows};
}
console.log(JSON.stringify(exercise(),null,2));
