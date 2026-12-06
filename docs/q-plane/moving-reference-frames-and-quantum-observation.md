# Q-Plane — moving frames, gravitational context and quantum directional observation

Research continuation, 2026-12-06 Alaska. Owner requires accounting for gravity, Coriolis effect, galactic traversal and shared inertial velocity when interpreting single-particle angular observations. Related: [origin plane correction](origin-traversal-plane-correction.md), [directional convergence](directional-probability-convergence.md), [prime directional measurements](prime-directional-measurement-ranges.md).

Status: established classical and nonrelativistic quantum reference-frame principles, proposed Q metadata, and executed abstract mathematical checks. No physical particle trajectory, neutron transport, reaction model, empirical calibration, new force law or prime-specific quantum probability law is supplied. Classical transformations are a control, not a replacement for quantum mechanics.

## 1. Observer motion and the originating traversal plane

In a nonrotating classical frame, a carrier with velocity +20 and an object with relative velocity -20 have zero external axial velocity instantaneously. This is not absolute rest, elimination of all transverse motion, or destruction of momentum. A zero velocity has no unit heading; near cancellation headings can be ill-conditioned. Distinguish actual momentum transfer from a passive coordinate transformation.

Represent the instrument, Earth-fixed, geocentric nonrotating, Solar System and chosen Galactic frames by their origin, orientation, epoch/time convention, motion and uncertainty. Galactic-plane observation is an external referential, not a replacement for the originating Q traversal plane. Shared constant translational velocity cancels in simultaneous relative observations; there is no absolute stationary frame in standard mechanics. Acceleration, rotation and gravitational gradients are distinct effects. A supported Earth laboratory is not freely falling.

Let X_F be the frame origin, R a proper rotation from local Q components to inertial components, V_F and A_F its velocity and acceleration. With local position q, velocity v_Q, acceleration a_Q and local angular velocity omega (R^T Rdot v = omega cross v),

    x_I = X_F + R q
    v_I = V_F + R(v_Q + omega cross q)
    a_I = A_F + R(a_Q + 2 omega cross v_Q
                    + omega_dot cross q
                    + omega cross (omega cross q)).

Invert the last expression to identify Coriolis, Euler and centrifugal coordinate terms. Do not count these as additional independent physical forces in the inertial frame. Gravity belongs in the actual acceleration; common gravitational acceleration cancels for two freely falling objects in a spatially uniform field, while gradients remain. These are classical identities; do not use them to assert a continuously observed quantum trajectory.

For the inherited actual origin plane through S(t) with oriented normal n(t), retain signed Delta=n dot (x-S). Its time derivative is n dot (v_x-v_S)+n_dot dot (x-S). A plane carried with a rotating frame and one whose orientation is frozen in an inertial frame are different physical reference choices. The transport convention must be declared; arbitrary world XY/YZ planes do not define intrinsic Delta. A common coordinate re-expression of the point and actual plane preserves signed distance at the corresponding event. Path lengths and velocity headings relative to different physical observers need not be equal.

For a nonzero differentiable classical velocity v, the minimal angular rate of its unit heading is v cross a / ||v||²; this is not spin, angular momentum or necessarily the angular rate of a line of sight. Under nonrotating velocity addition substitute the full transformed velocity and acceleration; a shared boost cancels for observer-relative velocities, but changes an absolute coordinate velocity heading. At zero speed this heading rate is undefined.

## 2. Single-particle quantum measurement boundary

Quantum mechanics is not a breakdown of mathematics; classical definite trajectories cease to be generally appropriate. A quantum state predicts probability distributions of specified measurements, not necessarily an uninterrupted classical particle path. An individual detector event does not by itself establish an exact intervening Delta curve or its angular velocity. Maintain the distinction between momentum direction, line-of-sight angular rate, orbital angular momentum, intrinsic spin, phase, and an estimated direction of probability flow.

In the standard nonrelativistic free-particle scalar spatial model, for inertial frames related by x'=x-Vt, the same state has representation

    psi'(x',t) = exp[-i m(V dot x' + ||V||² t/2)/hbar] psi(x'+Vt,t).
    p' = p - m V.

The phase transformation preserves the corresponding position density and shifts the momentum distribution. This is standard Galilean quantum covariance, not evidence of a novel Galactic inertial effect. A full spinful neutron state or interactions require the appropriate Hamiltonian and measurement model; do not substitute this simple spatial illustration for them. Relativistic or gravitational spacetime models need their own consistent transformation rules. Common translational motion alone is not an observable local force or a preferred universal rest frame.

A constant boost can cancel the mean momentum without removing its variance. A direction-only probability field does not in general determine its transformed directional field. Preserve a joint magnitude-direction distribution, frame state and its uncertainty. For a declared ideal momentum-direction measurement, prime angular bands can be treated as coarse-grained outcome regions of an underlying quantum momentum distribution in a specified frame. In the free scalar momentum representation their probability is the integral of |psi_tilde(p)|² over the corresponding momentum region, using the Born rule. A physical instrument may instead require a calibrated measurement operator. Prime bands are a proposed representation of probabilities, not a replacement for the Born rule, quantum amplitudes or quantum evolution. Rebinning a distribution for a different observer is not a physical interaction or intrinsic referential succession.

For a generic scalar state with the standard kinetic term and real local scalar potential, probability current is j=(hbar/m) Im(psi* grad psi). The ratio j/|psi|² where defined describes probability flow; it is not evidence of an actual measured continuous individual path. Nodes and zero-current cases need explicit domain status. A wavefunction phase and geometric Q-heading remain separate.

Existing experiments show gravitational and rotational effects on neutron interference phase (NIST overview; Werner et al. 1979). The existence of these effects motivates retaining gravitational context, frame orientation and rotation, but does not demonstrate a hidden Galactic absolute-velocity correction to local angular measurements.

References:
- MIT Quantum Physics I, lecture topics 4–7: https://ocw.mit.edu/courses/8-04-quantum-physics-i-spring-2016/pages/lecture-notes/
- TU Delft introduction to quantum mechanics: https://interactivetextbooks.tudelft.nl/introduction-to-quantum-mechanics/content/introduction.html
- NIST neutron interferometry: https://www.nist.gov/laboratories/tools-instruments/neutron-interferometry-and-optics-facilities
- Werner et al., Earth's rotation and neutron quantum phase (1979): https://doi.org/10.1103/PhysRevLett.42.1103
- Sasso et al., gravitational and Coriolis effects in neutron interferometry (2024): https://doi.org/10.1103/PhysRevA.110.062818

## 3. Abstract directional-information counterexample

Equal-weight dimensionless discrete momentum-coordinate fixtures A=[1,5], B=[2.5,3.5] have the same positive direction and same mean of 3. Shift the coordinate by 2: A becomes [-1,3] with 50% positive; B becomes [0.5,1.5] with 100% positive. Shift A by 3: [-2,2], mean zero, variance 4. These are abstract probability arrays, not a simulation of actual quantum particle states. They establish that a direction-only representation, even with its mean magnitude, can lose necessary information under a change of observer. At cancellation preserve undefined-heading mass rather than assigning it an angle.

## 4. Executed verification

1200 generic randomized frame fixtures and algebraic phase checks; 12,002 assertions passed. Seed 0x5146524d; central finite difference step 0.0001. The phase check is an algebraic identity in dimensionless units, not a physical quantum simulation or test of the Schrödinger dynamics. Counts and largest discrepancies:

| Check | Assertions | Max discrepancy |
|---|---:|---:|
| moving frame velocity | 1200 | 1.1945100009150043e-8 |
| moving frame acceleration | 1200 | 1.663955695080086e-7 |
| inverse acceleration | 1200 | 1.1957467920563633e-15 |
| origin plane distance | 1200 | 1.3322676295501878e-15 |
| origin plane derivative | 1200 | 6.661338147750939e-16 |
| shared boost | 1200 | 4.531899924639277e-15 |
| shared acceleration | 1200 | 0 |
| Coriolis orthogonality | 1200 | 2.220446049250313e-16 |
| boost phase algebra | 1200 | 8.881784197001252e-16 |
| phase preserves amplitude norm | 1200 | 4.440892098500626e-16 |
| same mean different directional outcomes | 1 | 0 |
| zero mean nonzero spread | 1 | 0 |

Next: define Q observables and measurement/provenance metadata for joint magnitude and directional ranges; distinguish passive frame changes from actual interactions; use established quantum predictions as controls for any future physical hypothesis. Preserve the originating plane and covariance of any declared measurement. No prime-specific law, empirical single-particle reconstruction, Critical Delta or intrinsic coherence law established. The frame conventions and fixtures are provisional choices. Standalone runtime and live Pages deployment not independently checked.

## Reproduction

```js
function exercise(){
 const add=(a,b)=>a.map((v,i)=>v+b[i]),sub=(a,b)=>a.map((v,i)=>v-b[i]),mul=(a,k)=>a.map(v=>v*k),dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0),norm=a=>Math.hypot(...a),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],unit=a=>mul(a,1/norm(a));
 let seed=0x5146524d;function rand(){seed=(seed+0x6D2B79F5)>>>0;let t=seed;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}
 const vec=()=>Array.from({length:3},()=>2*rand()-1),rot=(v,n,t)=>add(add(mul(v,Math.cos(t)),mul(cross(n,v),Math.sin(t))),mul(n,dot(n,v)*(1-Math.cos(t))));
 const counts={},errors={};function check(k,e,tol){if(!(e<=tol))throw Error(k+" "+e);counts[k]=(counts[k]||0)+1;errors[k]=Math.max(errors[k]||0,e)}
 const poly=(x,v,a,t)=>add(add(x,mul(v,t)),mul(a,t*t/2)),h=1e-4,N=1200;
 for(let i=0;i<N;i++){
  const X0=vec(),V0=vec(),AF=vec(),q0=vec(),v0=vec(),aq=vec(),axis=unit(vec()),normal=unit(vec()),w0=rand()-.5,wd=rand()-.5,theta0=rand(),t=2*rand()-1;
  const q=t=>poly(q0,v0,aq,t),X=t=>poly(X0,V0,AF,t),theta=t=>theta0+w0*t+.5*wd*t*t;
  const Q=q(t),V=add(v0,mul(aq,t)),W=mul(axis,w0+wd*t),Wd=mul(axis,wd),R=v=>rot(v,axis,theta(t)),RT=v=>rot(v,axis,-theta(t)),pos=t=>add(X(t),rot(q(t),axis,theta(t)));
  const xp=pos(t+h),xm=pos(t-h),x=pos(t),numV=mul(sub(xp,xm),1/(2*h)),numA=mul(add(sub(xp,mul(x,2)),xm),1/(h*h)),vf=add(V0,mul(AF,t));
  const vI=add(vf,R(add(V,cross(W,Q)))),aI=add(AF,R(add(add(aq,mul(cross(W,V),2)),add(cross(Wd,Q),cross(W,cross(W,Q))))));
  const recover=sub(sub(sub(RT(sub(aI,AF)),mul(cross(W,V),2)),cross(Wd,Q)),cross(W,cross(W,Q)));
  check("moving frame velocity",norm(sub(numV,vI)),1e-6);check("moving frame acceleration",norm(sub(numA,aI)),1e-5);check("inverse acceleration",norm(sub(recover,aq)),1e-12);
  const n=R(normal),nRate=R(cross(W,normal)),delta=dot(sub(x,X(t)),n);
  check("origin plane distance",Math.abs(delta-dot(Q,normal)),1e-12);
  check("origin plane derivative",Math.abs(dot(sub(vI,vf),n)+dot(sub(x,X(t)),nRate)-dot(V,normal)),1e-12);
  const boost=mul(vec(),20),g=vec(),a=vec(),b=vec();
  check("shared boost",norm(sub(sub(add(vI,boost),add(vf,boost)),sub(vI,vf))),1e-12);
  check("shared acceleration",norm(sub(sub(add(a,g),add(b,g)),sub(a,b))),1e-12);
  check("Coriolis orthogonality",Math.abs(dot(V,cross(W,V))),1e-12);
  const p=vec(),mass=.5+rand(),u=vec(),position=vec(),time=rand();
  // Dimensionless phase algebra only, hbar=1. Compare equivalent expressions.
  const E=dot(p,p)/(2*mass),pp=sub(p,mul(u,mass)),Ep=dot(pp,pp)/(2*mass);
  const phase1=dot(p,add(position,mul(u,time)))-E*time-mass*(dot(u,position)+dot(u,u)*time/2);
  const phase2=dot(pp,position)-Ep*time;
  check("boost phase algebra",Math.abs(phase1-phase2),1e-12);
  const re=rand(),im=rand(),rotRe=re*Math.cos(phase1)-im*Math.sin(phase1),rotIm=re*Math.sin(phase1)+im*Math.cos(phase1);
  check("phase preserves amplitude norm",Math.abs(rotRe*rotRe+rotIm*rotIm-re*re-im*im),1e-12);
 }
 function distribution(values,V){
 const p=values.map(x=>x-V),mean=p.reduce((a,b)=>a+b,0)/p.length;
 return {original:values,shifted:p,mean,variance:p.reduce((s,x)=>s+(x-mean)**2,0)/p.length,positive:p.filter(x=>x>0).length/p.length,negative:p.filter(x=>x<0).length/p.length,zero:p.filter(x=>x===0).length/p.length};
 }
 const examples={A:distribution([1,5],2),B:distribution([2.5,3.5],2),cancelMean:distribution([1,5],3)};
 check("same mean different directional outcomes",Math.abs(examples.A.mean-examples.B.mean)+Math.abs(examples.A.positive-.5)+Math.abs(examples.B.positive-1),0);
 check("zero mean nonzero spread",Math.abs(examples.cancelMean.mean)+Math.abs(examples.cancelMean.variance-4),0);
 return {seed:"0x5146524d",N,h,counts,errors,total:Object.values(counts).reduce((s,x)=>s+x,0),examples};
}
console.log(JSON.stringify(exercise(),null,2));
```
