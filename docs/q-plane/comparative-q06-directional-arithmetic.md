# Q06 — Strange Entry, directional arithmetic and oriented referentials

Research continuation, 2026-12-06 Alaska. Base revision dacfbfc9211a3cd37adecac083d48ac1adc03a9f. [Comparative register](comparative-mathematics-research-register.md) · [Foundational specification](../q-plane-math-theory.md) · [Spherical interpolation](joint-directional-coherence-and-slerp.md) · [Holonomy and reciprocity](referential-holonomy-and-prime-reciprocity.md).

Status: established spherical geometry and rotation arithmetic, optional proposed Q operator, executed abstract numerical comparisons. No new physical trajectory, radiation interaction, material model, force law or prime-specific advantage. This work concerns abstract directions, not spatial displacements or physical transit. Preserve the actual originating traversal plane, source/terminal attachment identities, prime progression, signed branch and Delta, B and phase. The proposed oriented tangent frame is a separate coordinate object.

## 1. Direction is not a complete referential

A unit direction u in S² specifies two rotational degrees of freedom; an oriented orthonormal frame F=[e1 e2 u] in SO(3) specifies three. Rotation about u preserves the heading but changes tangent axes. This is an extra orientation datum, not recoverable from u alone. A single unit direction does not determine the original Q traversal plane. A tangent frame to the unit direction sphere must not be identified with the physical traversal plane.

For two non-antipodal unit directions a,b, the shorter great-circle transport is represented by rotation about (a cross b)/||a cross b|| through theta=atan2(||a cross b||,a dot b). Coincident endpoints permit identity transport as a declared shortest-path convention; antipodal endpoints leave the path ambiguous. The implementation declares near-degeneracy when cross norm <=1e-14; this tolerance is an editorial numerical choice, not a universal physical criterion.

An optional Q composition rule for direction changes specified in the current local tangent frame: for tangent coordinates (alpha,beta), rho=hypot(alpha,beta), 0<rho<pi, set

    R(alpha,beta) = Rot((-beta,alpha,0)/rho, rho)
    F_next = F R(alpha,beta).

The initial frame carries the orientation; the right multiplication uses local frame coordinates. The resulting heading is F*(sin(rho)*alpha/rho, sin(rho)*beta/rho, cos(rho)). Zero step is identity. This is standard spherical exponential-map motion with minimal-rotation frame transport. A step >=pi is outside the selected shortest-step convention; other path conventions require additional data. The inverse local step (-alpha,-beta) restores the full frame. General composition is matrix multiplication, associative but not generally commutative. Merely adding the two tangent coordinate pairs is not exact sequential composition: the second pair is expressed in the updated frame. Full oriented rotation arithmetic is equivalent to conventional SO(3) arithmetic; the Q layer retains attachment and path provenance. The four-branch admissibility rules, fractional conversion and same-family self-reference prohibition remain separate constraints; a valid rotation need not correspond to an allowed Q attachment. This is not a proof of closure of all original Q arithmetic.

A counterexample: take F0=identity and F1=rotation about z by 90 degrees. Both have heading (0,0,1). Apply the same local step (60 degrees,0) in each frame. Resulting headings are (sqrt(3)/2,0,1/2) and (0,sqrt(3)/2,1/2), with angular separation acos(1/4) = 75.522488 degrees. This proves that heading alone is insufficient for unique continuation when the command is specified in transported local coordinates. It does not imply any physical hidden motion.

## 2. Composition, order and discarded orientation

Seed 0x51443036, Mulberry32. Five equal-step-size regimes, 600 random pairs each. Initial unit headings uniformly drawn on sphere; arbitrary deterministic tangent basis used for synthetic fixtures only. In each case two local tangent directions have independent uniform azimuth and the stated common magnitude. Compare heading of F R1 R2 with F R2 R1; compare sequential heading with a single exponential step of summed local tangent coordinates. The latter is a deliberately approximate baseline, not a strong exact rotation algorithm. Also reset the orientation after both steps to the direct shortest transport from initial to final heading, then apply the same local 20-degree command to both retained and reset frames. Measure difference of resulting headings. No physical interpretation assigned to the size or angle of the steps. Direct transport is well-defined for all tested cases; if ambiguous, preserve that status rather than selecting arbitrary roll.

| Step size | Reversed-order heading RMS difference | Max order difference | Single tangent sum RMS deviation | RMS difference after discarding roll then continuing |
|---:|---:|---:|---:|---:|
| 5° | 0.018613° | 0.029255° | 0.009823° | 0.051978° |
| 15° | 0.498730° | 0.777953° | 0.264823° | 0.480643° |
| 30° | 3.814999° | 5.911744° | 2.044884° | 1.968601° |
| 60° | 25.143557° | 38.942177° | 14.207453° | 9.229193° |
| 90° | 61.127253° | 100.668822° | 37.013182° | 27.310603° |

All 3,000 cases checked single-step equality with ordinary minimal rotation, inverse, associativity of full rotation composition and orthonormality. The result is not a claim that matrix arithmetic itself is new. Endpoint-only data may discard a path-dependent orientation; even retaining orientation is not a lossless encoding of the entire path. The original attachment identity and chronology must be preserved separately.

## 3. Numerical conditioning of directional differences

Three conventional angle formulas for unit vectors: acos(clamp(a dot b)); atan2(||a cross b||, a dot b); and 2 atan2(||a-b||,||a+b||). They agree in exact arithmetic. Near theta=0 or pi, acos loses precision because the cosine changes quadratically in the angular offset. The latter two retain first-order sensitivity to the offset (still subject to vector component rounding).

500 random oriented pairs for each of eight regimes: nominal angular offset 10^-3,10^-6,10^-9,10^-12 radians either from zero or from pi. Build b=normalize(a cos(theta)+v sin(theta)), v orthogonal unit tangent, compare computed angles to generator theta. Inputs are binary64 approximations, so results include rounding of generated vectors; no arbitrary-precision ground-truth component computation. Count acos results rounded exactly to the corresponding endpoint. This tests angle magnitude, not the ill-conditioning of the rotation axis or inverse chart at the antipode.

| Regime | Offset rad | acos RMS error rad | atan2 cross-dot RMS error rad | half-angle RMS error rad | acos endpoint collapses /500 |
|---|---:|---:|---:|---:|---:|
| nearCoincident | 1e-3 | 1.3359e-13 | 3.2013e-17 | 2.7511e-17 | 0 |
| nearAntipodal | 1e-3 | 1.3269e-13 | 0.0000e+0 | 0.0000e+0 | 0 |
| nearCoincident | 1e-6 | 1.3777e-10 | 3.4887e-17 | 3.0022e-17 | 0 |
| nearAntipodal | 1e-6 | 1.3254e-10 | 0.0000e+0 | 0.0000e+0 | 0 |
| nearCoincident | 1e-9 | 7.5200e-9 | 2.7033e-17 | 2.1500e-17 | 397 |
| nearAntipodal | 1e-9 | 6.6128e-9 | 0.0000e+0 | 0.0000e+0 | 414 |
| nearCoincident | 1e-12 | 6.9250e-9 | 2.7441e-17 | 2.2728e-17 | 420 |
| nearAntipodal | 1e-12 | 7.4502e-9 | 0.0000e+0 | 0.0000e+0 | 406 |

Use a stable conventional formula when directional magnitude is the target. Stable angle calculation does not remove the genuine nonuniqueness at antipodal endpoints; near-antipodal axes can remain highly uncertain. Pole azimuth and zero-magnitude headings remain undefined. No prime-dependent numerical gain follows.

## 4. Spherical interpolation comparison

2400 independent uniformly random pairs on S², five interior parameters 0.1, 0.25, 0.5, 0.75, 0.9 each. The standard shortest-arc SLERP is the defined target. Compare normalized Cartesian linear interpolation (nlerp) and linear azimuth/elevation interpolation with wrapped azimuth difference. Both are legitimate alternatives for other objectives; their differences from constant-angular-rate SLERP are not empirical predictive errors. Use the same endpoints and parameter for every method. Test reversal and common proper rotation covariance. No physical time, actual trajectory or quantum phase is represented.

| Method | RMS angular deviation from SLERP |
|---|---:|
| Q implementation (standard rotation-based SLERP) | zero by definition of target |
| Normalized Cartesian lerp | 8.147189 degrees |
| Wrapped azimuth/elevation lerp | 16.056759 degrees |

Maximum constant angular progression discrepancy 4.440892098500626e-16 rad. Antipodal cases explicitly return unresolved; coincidence returns constant direction.

## 5. Q06 verdict and next step

Complete frame composition has standard associative rotation arithmetic and invertibility. Direction-only composition is underdetermined unless a transport or frame convention supplies missing roll. Scalar or componentwise addition is generally not a valid substitute for sequential local rotations. Stable standard angular formulas outperform direct acos near singular endpoints; this is established numerical mathematics, not a distinctive Q result. Q value is a possible typed, path-aware representation retaining original reference, attachment, progression, uncertainty and operation history. No proof of full signed four-branch arithmetic closure or general computational superiority is supplied. Next Q07: moving referential transformations, comparison with standard rigid/affine transformations, uncertainty and conditioning, with abstract coordinate examples only.

## 6. Verification and reproduction

52,006 repeated numerical assertions passed. Counts and residuals:

| Check | Count | Max residual |
|---|---:|---:|
| single step equals ordinary minimal rotation | 3000 | 8.881784197001252e-16 |
| full frame composition associative | 3000 | 3.3306690738754696e-16 |
| inverse step restores frame | 3000 | 9.992007221626409e-16 |
| orthonormal frame preserved | 3000 | 1.3322676295501878e-15 |
| stable angular distance within rounding scale | 4000 | 1.5373986805844453e-16 |
| slerp constant angular progression | 12000 | 4.440892098500626e-16 |
| slerp reversal | 12000 | 7.364733734858264e-16 |
| slerp rotation covariance | 12000 | 5.948570925374898e-15 |
| same initial heading different frame | 1 | 0 |
| roll ambiguity next-heading example | 1 | 2.220446049250313e-16 |
| antipodal minimal rotation ambiguous | 1 | 0 |
| antipodal interpolation ambiguous | 1 | 0 |
| coincident interpolation constant | 1 | 0 |
| zero angular step identity | 1 | 0 |

All tests executed in-session. Synthetic distribution, basis convention, angles and degeneracy tolerance are provisional choices. No empirical physical validation, independent standalone execution, runtime/storage measurement or live website deployment.

```js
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
```
