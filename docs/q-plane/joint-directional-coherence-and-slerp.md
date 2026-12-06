# Q-Plane — directional coherence, signed spherical ranges and SLERP

December 2026 research continuation. [Prime-angle projection](prime-angle-stereographic-projection.md) · [Originating traversal plane](origin-traversal-plane-correction.md) · [Typed coherence](research-continuation-v0.3.md).

Status: exact identities and generic synthetic numerical checks under declared assumptions. No physical particle model, new force law, prime-specific empirical probability law or calibrated intrinsic coherence. These extensions use standard spherical geometry. The coordinate mapping, numerical fixtures and interpolation convention are provisional research choices.

## 1. Directional coherence and isotropic exclusion tail

For unit directions u0,u with separation theta in [0,pi], the historical candidate directional score C_dir=(1+u0 dot u)/2=(1+cos(theta))/2. Under the proposed stereographic radial mapping r=tan(theta/2)=(p/p0)^d, p0>0,d>0,

    C_dir = 1/(1+r^2) = 1/[1+(p/p0)^(2d)].

This is exactly the isotropic solid-angle probability tail outside the corresponding spherical cap. It is a numerical identity between two defined quantities, conditional on the uniform measure for the probability interpretation. For arbitrary evidence or anisotropic measures the tail is generally different. Do not identify C_dir with C_Delta (Maximum-Delta-based coherence), C_len (path directness), C_prime (historical gap score), phase coherence or correlations between separate referentials. Neither identity proves prime-specific physics. If using actual attachment geometry, compute its direction and angle rather than assuming the chart mapping.

## 2. Joint angular separation and signed departure

Use the actual inherited oriented normal n of the originating Q traversal plane. Let reference u0 have elevation beta=asin(n dot u0) in [-pi/2,pi/2]. For |beta|<pi/2, define e1=(n-(n dot u0)u0)/cos(beta), e2=u0 cross e1. Then a direction at separation theta and azimuth phi measured toward e1 is

    u = cos(theta)u0 + sin(theta)(cos(phi)e1+sin(phi)e2)
    n dot u = sin(beta)cos(theta)+cos(beta)sin(theta)cos(phi).

For a smooth curve departing an attachment on the origin plane, a strictly positive or negative initial normal tangent component determines the initial half-space; it does not prove the whole curve remains there. A zero normal component is indeterminate without higher-order shape information. A direction is not a displacement, so this is a directional compatibility test, not a measurement of Maximum Delta or full curve polarity.

Let a=sin(beta)cos(theta), b=cos(beta)sin(theta)>=0. If azimuth is uniform conditional on theta and b>0, the positive-normal fraction is

    F_plus(theta,beta)=acos(clamp(-a/b,-1,1))/pi.

F_minus=1-F_plus, ignoring measure-zero in-plane directions. When b=0 the sign is that of a, with a=0 giving an entirely tangent ring. Pole azimuth is undefined; numerical near-degeneracy needs a declared tolerance. Do not choose an arbitrary reference plane. For a nonuniform azimuthal measure, integrate that measure over the allowed sector rather than using the uniform fraction. For a prime shell [theta_lo,theta_hi], under an isotropic sphere the joint positive-normal mass is integral F_plus(theta,beta) sin(theta)/2 dtheta over that shell. Divide by shell mass only when it is positive. Treat this as probability of a directional component under a chosen measure, not a probability of a complete Delta curve.

For p0=7,d=1,beta=30 degrees, point-ring examples (not shell probabilities):

| Prime boundary | Separation deg | Directional coherence | Positive-normal fraction |
|---:|---:|---:|---:|
| 2 | 31.8908 | 92.4528% | 87.8374% |
| 3 | 46.3972 | 84.4828% | 68.5318% |
| 5 | 71.0754 | 66.2162% | 56.3428% |
| 7 | 90.0000 | 50.0000% | 50.0000% |
| 11 | 115.0576 | 28.8235% | 41.2999% |
| 13 | 123.3985 | 22.4771% | 37.5693% |
| 17 | 135.2397 | 14.4970% | 30.2191% |
| 19 | 139.5503 | 11.9512% | 26.3196% |
| 23 | 146.1450 | 8.4775% | 17.0060% |
| 29 | 152.8591 | 5.5056% | 0.0000% |

The normalized positive-half-space mass summed over all shells including the outer tail was 0.5000000206; exact isotropic result 1/2 by reflection symmetry. The midpoint quadrature uses 4096 samples per shell in cos(theta). The 99 nondegenerate ring tests compare the analytic fraction with 4096 uniformly spaced azimuth midpoints, error at most one sample fraction. Maximum observed discrepancy 0.00023630388355422305.

### Identifiability counterexample

With beta=20 degrees and theta=70 degrees, all candidate directions have identical separation and directional coherence. Conditional uniform azimuth gives positive-normal probability 54.2292%. Restrict azimuth to +/-20 degrees around e1: all tested directions have positive normal component. Restrict to +/-20 degrees around -e1: all tested directions have negative normal component. The two sectors have identical radial separation but opposite directional compatibility. This is a deliberately constructed generic example, not a physical probability model. It shows that prime radial ranges alone do not encode full directional uncertainty.

## 3. Spherical linear interpolation

For distinct non-antipodal unit directions a,b in a common known frame, Omega=atan2(||a cross b||,a dot b) in (0,pi):

    SLERP(a,b,t) = [sin((1-t)Omega)a + sin(t Omega)b]/sin(Omega), 0<=t<=1.

This is the shortest spherical geodesic at constant angular rate in the dimensionless interpolation parameter. It interpolates direction states only, not a spatial path, time evolution, quantum amplitude or physical transit. Coincident endpoints give a constant direction. Exactly antipodal endpoints have infinitely many shortest geodesics; require an independently justified intermediate direction or plane, or preserve the family. Near-antipodal interpolation is poorly conditioned. A common rigid frame transformation is equivariant because the weights depend on invariant dot/cross magnitudes.

If a=u0 and b at separation Omega, theta(t)=t Omega; the candidate effective radial coordinate r(t)=tan(t Omega/2). Under the declared prime chart, effective p(t)=p0 tan(t Omega/2)^(1/d). This is a continuous coordinate, not necessarily prime; fractional reconciliation and attachment identity remain separate. Do not interpolate prime indices as if they represented equal angular distances.

For endpoints with the same strictly positive or negative normal component, the positive sine weights preserve that sign along the shortest non-antipodal arc. For opposite strict signs there is exactly one crossing of the normal-zero great circle. This is a crossing in *direction space*, not a spatial crossing of the originating traversal plane. Write v=(b-(a dot b)a)/sin(Omega), then u(t)=a cos(t Omega)+v sin(t Omega). Solve (n dot a)cos(t Omega)+(n dot v)sin(t Omega)=0; select the unique root in (0,1) when endpoint signs oppose. A tangent's zero normal component alone does not prove a maximum or referential succession.

### Executed comparison

2,000 independent synthetic endpoint pairs uniformly sampled on the sphere using seed 0x51534c50 (Mulberry32), five interior parameters 0.1,0.25,0.5,0.75,0.9. Compare normalized Cartesian LERP and seam-wrapped azimuth/elevation LERP to shortest-geodesic SLERP as the defined target (not measured ground truth).

| Metric | Result |
|---|---:|
| Intermediate directional samples | 10000 |
| Maximum SLERP angular progression error (rad) | 1.9984014443252818e-15 |
| Wrapped azimuth/elevation LERP RMS departure from SLERP | 16.1572 degrees |
| Normalized Cartesian LERP RMS departure from SLERP | 8.0431 degrees |
| Same-half-space interpolation checks | 4745 |
| Opposite-half-space unique crossing checks | 1051 |
| Max crossing normal residual | 1.9722752802703602e-15 |

The 350-to-10-degree seam example has SLERP midpoint 0 degrees, whereas naive arithmetic azimuth average yields 180. Wrapped azimuth LERP handles that simple seam but is not generally a spherical geodesic. The numerical comparison demonstrates different interpolation conventions, not empirical superiority. Shortest-geodesic interpolation is not a universal Q transmission law.

## 4. Verification and next work

Executed 26,117 individual assertions: {"azimuth fraction versus uniform lattice":99,"signed mass accounting":99,"polarity reversal under normal reversal":99,"degenerate ring classification":9,"direction coherence equals isotropic tail":10,"isotropic sphere positive hemisphere mass":1,"same separation different polarity":1,"slerp constant angular progression":10000,"slerp unit norm":10000,"same inherited half-space preserved by slerp":4745,"unique hemisphere crossing parameter":1051,"antipodal interpolation requires extra reference":1,"coincident interpolation":1,"azimuth seam midpoint":1}. Repeated mathematical checks, not independent experiments. No physical calibration. The exact angular formulas assume full reference geometry; unknown originating plane means sign and azimuth may remain ambiguous.

Next: extend the prime measurement representation to joint azimuth and radial regions with explicit conditional measures; test information loss from radial-only summaries, compare conventional spherical representations with equal budget, and preserve separate probability/compatibility descriptors. Use SLERP only where a shortest-geodesic direction convention is appropriate. Relate in-plane candidate B to admissible tangent ranges without asserting an unobserved curve; test frame covariance and ambiguous antipodal cases. No prime-specific advantage or Critical Delta rule is established.

## 5. Reproduction

Executed in-session. Standalone runtime and live Pages deployment not independently verified.

```js
function exercise(){
 const pi=Math.PI,rad=x=>x*pi/180,deg=x=>x*180/pi,clamp=x=>Math.max(-1,Math.min(1,x)),dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),norm=a=>Math.hypot(...a),scale=(a,k)=>a.map(x=>x*k),add=(a,b)=>a.map((x,i)=>x+b[i]),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],unit=a=>scale(a,1/norm(a)),angle=(a,b)=>Math.atan2(norm(cross(a,b)),dot(a,b));
 const counts={};function check(k,v){if(!v)throw Error(k);counts[k]=(counts[k]||0)+1}
 function rng(seed){let a=seed>>>0;return()=>{a=(a+0x6D2B79F5)>>>0;let t=a;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}}
 const r=rng(0x51534c50);
 // Smooth departure sign for an elevated reference, in coordinates of inherited plane.
 function coeff(beta,theta){return [Math.sin(beta)*Math.cos(theta),Math.cos(beta)*Math.sin(theta)]}
 function fraction(beta,theta){const [a,b]=coeff(beta,theta);if(Math.abs(b)<1e-14)return Math.abs(a)<1e-14?{plus:0,minus:0,zero:1}:a>0?{plus:1,minus:0,zero:0}:{plus:0,minus:1,zero:0};const plus=Math.acos(clamp(-a/b))/pi;return {plus,minus:1-plus,zero:0}}
 let maxFractionError=0;
 const M=4096;
 for(const b of [-89,-75,-45,-20,0,20,45,75,89])for(const th of [1,5,20,40,60,90,120,140,160,175,179]){
  const beta=rad(b),theta=rad(th),a=coeff(beta,theta),f=fraction(beta,theta);let positive=0;
  for(let j=0;j<M;j++){const phi=2*pi*(j+.5)/M;positive+=+(a[0]+a[1]*Math.cos(phi)>0)}
  const err=Math.abs(positive/M-f.plus);maxFractionError=Math.max(maxFractionError,err);check("azimuth fraction versus uniform lattice",err<=1/M+1e-12);
  check("signed mass accounting",Math.abs(f.plus+f.minus+f.zero-1)<1e-14);
  check("polarity reversal under normal reversal",Math.abs(f.plus-fraction(-beta,theta).minus)<1e-14);
 }
 for(const beta of [0,pi/2,-pi/2])for(const theta of [0,pi/2,pi]){
  const f=fraction(beta,theta);check("degenerate ring classification",Math.abs(f.plus+f.minus+f.zero-1)<1e-14)
 }
 const primeRows=[2,3,5,7,11,13,17,19,23,29].map(p=>{const theta=2*Math.atan(p/7),coherence=(1+Math.cos(theta))/2,tail=1/(1+(p/7)**2);check("direction coherence equals isotropic tail",Math.abs(coherence-tail)<1e-14);return {p,theta:deg(theta),coherence,positiveFraction:fraction(rad(30),theta).plus}});
 // Shell mass integration and independent uniform-area lattice check.
 function shell(beta,lo,hi,N=4096){const c0=Math.cos(lo),c1=Math.cos(hi);let f=0;for(let j=0;j<N;j++){const u=c0+(c1-c0)*(j+.5)/N;f+=fraction(beta,Math.acos(clamp(u))).plus/N}return f}
 const edges=[0,2,3,5,7,11,13,17,19,23,29,Infinity].map(p=>2*Math.atan(p/7));let positiveMass=0;const shellRows=[];
 for(let i=0;i<edges.length-1;i++){const lo=edges[i],hi=edges[i+1],weight=(Math.cos(lo)-Math.cos(hi))/2,plus=shell(rad(30),lo,hi);positiveMass+=weight*plus;shellRows.push({lo:deg(lo),hi:deg(hi),mass:weight,plus});}
 check("isotropic sphere positive hemisphere mass",Math.abs(positiveMass-.5)<2e-6);
 // Same radial separation and distinct azimuth sectors. Generic angular field example.
 const beta=rad(20),theta=rad(70),[a,b]=coeff(beta,theta);
 let plusSector=0,minusSector=0;
 for(let i=0;i<1024;i++){const offset=rad(-20+40*(i+.5)/1024);plusSector+=+(a+b*Math.cos(offset)>0);minusSector+=+(a+b*Math.cos(pi+offset)>0)}
 const sectors={referenceElevationDeg:20,separationDeg:70,sectorHalfWidthDeg:20,uniformAzimuthPositive:fraction(beta,theta).plus,positiveCenteredSector:plusSector/1024,negativeCenteredSector:minusSector/1024};
 check("same separation different polarity",sectors.positiveCenteredSector===1&&sectors.negativeCenteredSector===0);
 function slerp(a,b,t){const w=angle(a,b);if(w<1e-12)return unit(add(scale(a,1-t),scale(b,t)));if(pi-w<1e-10)return null;return unit(add(scale(a,Math.sin((1-t)*w)),scale(b,Math.sin(t*w))))}
 function randomUnit(){const z=2*r()-1,p=2*pi*r(),h=Math.sqrt(1-z*z);return [h*Math.cos(p),h*Math.sin(p),z]}
 function azel(a){return [Math.atan2(a[1],a[0]),Math.asin(clamp(a[2]))]}
 function direction(a,e){return [Math.cos(e)*Math.cos(a),Math.cos(e)*Math.sin(a),Math.sin(e)]}
 let linearSq=0,nlerpSq=0,steps=0,maxSlerpError=0,sameSide=0,crossSide=0,maxCrossError=0;
 for(let i=0;i<2000;i++){
  const a=randomUnit(),b=randomUnit(),w=angle(a,b),aa=azel(a),bb=azel(b),diff=Math.atan2(Math.sin(bb[0]-aa[0]),Math.cos(bb[0]-aa[0]));
  for(const t of [.1,.25,.5,.75,.9]){
   const u=slerp(a,b,t),err=Math.abs(angle(a,u)-t*w);
   maxSlerpError=Math.max(maxSlerpError,err);check("slerp constant angular progression",err<1e-10);check("slerp unit norm",Math.abs(norm(u)-1)<1e-12);
   const n=unit(add(scale(a,1-t),scale(b,t))),e=direction(aa[0]+t*diff,aa[1]+t*(bb[1]-aa[1]));
   linearSq+=angle(e,u)**2;nlerpSq+=angle(n,u)**2;steps++;
   if(a[2]*b[2]>0){check("same inherited half-space preserved by slerp",u[2]*a[2]>0);sameSide++}
  }
  if(a[2]*b[2]<0){
   // Solve a_z cos(t w)+v_z sin(t w)=0 for unique interior crossing.
   const v=unit(add(b,scale(a,-dot(a,b))));let gamma=Math.atan2(-a[2],v[2]);if(gamma<0)gamma+=pi;
   const t=gamma/w,u=slerp(a,b,t),err=Math.abs(u[2]);maxCrossError=Math.max(maxCrossError,err);
   check("unique hemisphere crossing parameter",t>0&&t<1&&err<1e-10);crossSide++;
  }
 }
 check("antipodal interpolation requires extra reference",slerp([1,0,0],[-1,0,0],.5)===null);
 check("coincident interpolation",angle(slerp([1,0,0],[1,0,0],.3),[1,0,0])<1e-14);
 const seamA=direction(rad(350),0),seamB=direction(rad(10),0),seam=slerp(seamA,seamB,.5);
 check("azimuth seam midpoint",angle(seam,[1,0,0])<1e-12);
 return {seed:"0x51534c50",assertions:Object.values(counts).reduce((s,x)=>s+x,0),counts,polarity:{latticePoints:M,maxFractionError,positiveMass,primeRows,shellRows,sectors},interpolation:{pairs:2000,intermediateSamples:steps,maxAngularErrorRadians:maxSlerpError,wrappedAzElLerpRmsDeviationDegrees:deg(Math.sqrt(linearSq/steps)),nlerpRmsDeviationDegrees:deg(Math.sqrt(nlerpSq/steps)),sameSideChecks:sameSide,crossSide,maxCrossError,azimuthSeamExample:{start:350,end:10,arithmeticMidpoint:180,slerpMidpoint:0}}};
}
console.log(JSON.stringify(exercise(),null,2));
```
