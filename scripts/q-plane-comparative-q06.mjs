function exercise(){
 const pi=Math.PI,deg=x=>x*180/pi,rad=x=>x*pi/180,dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],norm=a=>Math.hypot(...a),mul=(a,k)=>a.map(x=>x*k),add=(a,b)=>a.map((x,i)=>x+b[i]),sub=(a,b)=>a.map((x,i)=>x-b[i]),unit=a=>mul(a,1/norm(a)),clamp=x=>Math.min(1,Math.max(-1,x)),angle=(a,b)=>Math.atan2(norm(cross(a,b)),dot(a,b)),T=A=>A[0].map((_,i)=>A.map(r=>r[i])),mv=(A,v)=>A.map(r=>dot(r,v)),mm=(A,B)=>A.map(r=>T(B).map(c=>dot(r,c))),I=[[1,0,0],[0,1,0],[0,0,1]],matErr=(A,B)=>Math.max(...A.flatMap((r,i)=>r.map((x,j)=>Math.abs(x-B[i][j]))));
 const counts={},errors={};function check(k,e,t=1e-10){if(!Number.isFinite(e)||e>t)throw Error(k+": "+e);counts[k]=(counts[k]||0)+1;errors[k]=Math.max(errors[k]||0,e)}
 let seed=0x51443036;function rand(){seed=(seed+0x6D2B79F5)>>>0;let t=seed;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}
 function sphere(){const z=2*rand()-1,p=2*pi*rand(),h=Math.sqrt(1-z*z);return [h*Math.cos(p),h*Math.sin(p),z]}
 const tangent=u=>unit(cross(u,Math.abs(u[2])<.9?[0,0,1]:[0,1,0]));
 function rotate(v,n,t){return add(add(mul(v,Math.cos(t)),mul(cross(n,v),Math.sin(t))),mul(n,dot(n,v)*(1-Math.cos(t))))}
 const rotation=(n,t)=>T(I.map(v=>rotate(v,n,t)));
 // Minimal rotation transport; return explicit ambiguity at near-antipodes, identity at coincidence.
 function minimal(a,b){const k=cross(a,b),s=norm(k),c=clamp(dot(a,b));if(s<=1e-14){return c>0?I:null}return rotation(mul(k,1/s),Math.atan2(s,c))}
 function slerp(a,b,t){const k=cross(a,b),s=norm(k),c=clamp(dot(a,b));if(s<=1e-14)return c>0?a.slice():null;return unit(rotate(a,mul(k,1/s),t*Math.atan2(s,c)))}
 // An anchored tangent-frame step: alpha, beta are coordinates in frame columns [e1,e2,u].
 function step(F,alpha,beta){const rho=Math.hypot(alpha,beta);if(rho===0)return F.map(r=>r.slice());if(rho>=pi)return null;const R=rotation([-beta/rho,alpha/rho,0],rho);return mm(F,R)}
 const frame=u=>{const e=tangent(u);return T([e,cross(u,e),u])};
 const heading=F=>T(F)[2];
 const close=(a,b)=>norm(sub(a,b));
 const N=2400;let naiveSq=0,orderSq=0,endpointOnlySq=0,naiveN=0,orderN=0,assocExamples=0;
 const stepSizes=[5,15,30,60,90],sizeRows={};
 for(const degrees of stepSizes){let sq=0,nsq=0,endpointSq=0,max=0;
  for(let k=0;k<600;k++){
   const F=frame(sphere()),r=rad(degrees),a=2*pi*rand(),b=2*pi*rand(),x=[r*Math.cos(a),r*Math.sin(a)],y=[r*Math.cos(b),r*Math.sin(b)],Fx=step(F,...x),Fy=step(F,...y),Fxy=step(Fx,...y),Fyx=step(Fy,...x),u=heading(Fxy);
   const err=angle(u,heading(Fyx));sq+=err*err;max=Math.max(max,err);
   // Compare naive tangent-coordinate addition as approximation to sequential transported steps.
   const v=heading(step(F,x[0]+y[0],x[1]+y[1])||step(F,(x[0]+y[0])*(1-1e-12),(x[1]+y[1])*(1-1e-12)));
   nsq+=angle(u,v)**2;
   // Reset orientation after step 1 to the unique direct minimal transport from the initial heading.
   // Here step 1 already IS minimal transport; this is a control, not a different method.
   const Fdirect=mm(minimal(heading(F),heading(Fx)),F);
   check("single step equals ordinary minimal rotation",matErr(Fx,Fdirect));
   // Dropping roll after two steps changes the next result even though heading is unchanged.
   const P=minimal(heading(F),u);
   if(P){const reset=mm(P,F),z=[rad(20),0],actual=heading(step(Fxy,...z)),other=heading(step(reset,...z));endpointSq+=angle(actual,other)**2;assocExamples++}
   const R1=mm(T(F),Fx),R2=mm(T(Fx),Fxy),R3=rotation([0,0,1],.3);
   check("full frame composition associative",matErr(mm(mm(R1,R2),R3),mm(R1,mm(R2,R3))));
   check("inverse step restores frame",matErr(step(Fx,-x[0],-x[1]),F));
   check("orthonormal frame preserved",matErr(mm(T(Fxy),Fxy),I));
  }
  sizeRows[degrees]={orderHeadingRMS:deg(Math.sqrt(sq/600)),orderHeadingMax:deg(max),naiveTangentSumRMS:deg(Math.sqrt(nsq/600)),discardedRollNextStepRMS:deg(Math.sqrt(endpointSq/600))};
 }
 // Numerical conditioning on known angles, including near endpoints. Ground truth is generator angle.
 const angleRows=[];
 for(const base of [1e-3,1e-6,1e-9,1e-12]){
  for(const kind of ["nearCoincident","nearAntipodal"]){
   const theta=kind==="nearCoincident"?base:pi-base;let eA=0,eB=0,eC=0,collapsed=0,maxA=0,maxB=0;
   for(let i=0;i<500;i++){
    const a=sphere(),v=tangent(a),b=unit(add(mul(a,Math.cos(theta)),mul(v,Math.sin(theta)))),ac=Math.acos(clamp(dot(a,b))),at=angle(a,b),half=2*Math.atan2(norm(sub(a,b)),norm(add(a,b)));
    const ea=Math.abs(ac-theta),eb=Math.abs(at-theta),ec=Math.abs(half-theta);eA+=ea*ea;eB+=eb*eb;eC+=ec*ec;collapsed+=+(kind==="nearCoincident"?ac===0:ac===pi);maxA=Math.max(maxA,ea);maxB=Math.max(maxB,eb);
    check("stable angular distance within rounding scale",eb,1e-14);
   }
   angleRows.push({kind,offset:base,acosRMSE:Math.sqrt(eA/500),atan2RMSE:Math.sqrt(eB/500),halfAngleRMSE:Math.sqrt(eC/500),acosCollapsed:collapsed,maxA,maxB})
  }
 }
 const interp={fixtures:N,samples:[.1,.25,.5,.75,.9],maxGeodesicError:0,nlerpSq:0,coordSq:0,count:0};
 const azel=u=>[Math.atan2(u[1],u[0]),Math.atan2(u[2],Math.hypot(u[0],u[1]))],dir=(az,el)=>[Math.cos(el)*Math.cos(az),Math.cos(el)*Math.sin(az),Math.sin(el)],wrap=a=>Math.atan2(Math.sin(a),Math.cos(a));
 for(let i=0;i<N;i++){
  const a=sphere(),b=sphere(),theta=angle(a,b),axis=sphere(),R=rotation(axis,2*pi*rand()),[az1,el1]=azel(a),[az2,el2]=azel(b);
  for(const t of interp.samples){
   const u=slerp(a,b,t),v=unit(add(mul(a,1-t),mul(b,t))),w=dir(az1+t*wrap(az2-az1),el1+t*(el2-el1)),err=Math.abs(angle(a,u)-t*theta);
   check("slerp constant angular progression",err);check("slerp reversal",close(u,slerp(b,a,1-t)));check("slerp rotation covariance",close(mv(R,u),slerp(mv(R,a),mv(R,b),t)));
   interp.maxGeodesicError=Math.max(interp.maxGeodesicError,err);interp.nlerpSq+=angle(u,v)**2;interp.coordSq+=angle(u,w)**2;interp.count++;
  }
 }
 interp.nlerpRMSdeg=deg(Math.sqrt(interp.nlerpSq/interp.count));interp.azelRMSdeg=deg(Math.sqrt(interp.coordSq/interp.count));delete interp.nlerpSq;delete interp.coordSq;
 // Construct explicit distinct rolls with identical initial direction and equal local command.
 const F0=I,F90=rotation([0,0,1],pi/2),u0=heading(F0),u90=heading(F90),v0=heading(step(F0,pi/3,0)),v90=heading(step(F90,pi/3,0));
 check("same initial heading different frame",close(u0,u90));
 check("roll ambiguity next-heading example",Math.abs(angle(v0,v90)-Math.acos(.25)));
 check("antipodal minimal rotation ambiguous",minimal([1,0,0],[-1,0,0])===null?0:1,0);
 check("antipodal interpolation ambiguous",slerp([1,0,0],[-1,0,0],.5)===null?0:1,0);
 check("coincident interpolation constant",close(slerp([1,0,0],[1,0,0],.3),[1,0,0]),0);
 check("zero angular step identity",matErr(step(I,0,0),I),0);
 return {seed:"0x51443036",sizeRows,angleRows,interp,rollExample:{sameHeading:u0,firstNext:v0,secondNext:v90,separationDeg:deg(angle(v0,v90))},counts,errors,assertions:Object.values(counts).reduce((s,v)=>s+v,0),discardedRollCases:assocExamples};
}
console.log(JSON.stringify(exercise(),null,2));
