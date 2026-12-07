# I04 — hybrid Delta reconstruction with independently specified bounds

Research continuation, December 2026 Alaska. Base revision dd2497494814284db6c4877de6cdab13d7775d21. [I03 uncertainty networks](integrated-i03-compound-uncertainty-networks.md) · [Q02 reconstruction](comparative-q02-delta-reconstruction.md) · [Origin plane](origin-traversal-plane-correction.md) · [Spatial curvature constraints](curvature-constrained-delta-interpolation.md) · [Research register](comparative-mathematics-research-register.md).

Status: conventional deterministic interpolation bounds, optional parametric-plus-residual estimates, executed abstract synthetic comparisons. No physical trajectory, particle interaction, material or radiological model, force law or physical validation. Preserve original signed Delta, actual originating traversal plane, Strange Entry, B and attachments. This restricted graph model is not general spatial Q geometry or proof of all original branch closure.

## 1. Geometry and constraints

Choose an abstract orthonormal inherited plane basis and unit normal; the graph r(q)=(q,y(q),z(q)), q in [0,1], has endpoints (0,0,0),(1,0,0). Here q is normalized progression, not physical time or arc length. z>=0 in the tested orientation; opposite signed branch can be represented by reflecting z. Positive interiors in all generators; hidden deformation may cause multiple peaks, so not all generated shapes obey the original single-arc family. At an interior maximum z'(q*)=0, and the in-plane tangent heading is B=atan(y'(q*)) because x'=1. This is the previously defined peak tangent heading in the chord-aligned basis, not a free coefficient. If multiple peaks are possible retain all candidates. Entry/return normal slopes alone do not determine full Strange Entry; the graph also needs lateral tangent. No general full spherical inverse is tested.

Assume independently justified derivative bounds |z''(q)|<=M and |y''(q)|<=My. These are with respect to progression, not arc-length curvature; do not use spatial curvature K as M without additional speed/parameterization information. Here the synthetic generator supplies analytic conservative bounds as oracle side information to all certified methods; the bounds are not learned or estimated from the incomplete samples. Bounded measurement error is deterministic, not a Gaussian confidence interval.

## 2. A continuous outer envelope

For two observations z(a),z(b) at a<=q<=b with interval errors eps_a,eps_b, let t=(q-a)/(b-a), observed interpolant L=(1-t)zobs(a)+t zobs(b). Standard linear interpolation error gives

    |z(q)-L| <= (1-t)eps_a+t eps_b + M(q-a)(b-q)/2.

Proof: subtract the true linear interpolant; the remainder vanishes at a,b, and comparing its second derivative with the two quadratic barriers +/- M(q-a)(b-q)/2 yields the bounds by convexity/concavity. Intersect all bracketing observation-pair intervals with z>=0 and endpoint Taylor intervals z(q) in s0*q +/- (eps_s*q+M*q²/2), and z(q) in -s1*(1-q) +/- (eps_s*(1-q)+M*(1-q)²/2). Here endpoints are exact zero and s0,s1 are observed derivatives. This is a necessary outer envelope, not an exact jointly attainable set of curves. Empty envelope disproves the specified model but nonempty does not prove global feasibility.

On grid q_i=i/N, let lower/upper envelopes L_i,U_i. Then max L_i <= max continuous z <= max_i [max(U_i,U_(i+1))+M/(8N²)]. The upper follows from the same interpolation inequality on every grid cell. Retain every cell whose upper is at least max L_i; every true maximizer lies in at least one such cell. This construction is continuous-domain valid under assumptions, not a sampled maximum claimed exact. Floating arithmetic is tested with tolerance, not certified interval rounding.

For any lateral sample pair a<b, the mean slope equals average of y' on that interval, so |y'(q)-secant|<=My/(b-a) integral_a^b |q-s| ds plus (eps_a+eps_b)/(b-a). For q in a candidate peak cell [u,v], the integral average is convex in q; its maximum on the cell occurs at an endpoint. Intersect intervals from all lateral sample pairs, then take atan and union outer range across candidate peak cells. This bounds B jointly with peak localization, though not necessarily sharply. Additional nested observations can only narrow these constructed bounds when M,My and slope observations remain fixed. It is conventional interval geometry, not an exclusive Q law.

## 3. Point estimate versus certificate

Fit Q baseline A=(s0-s1)/(2pi), e=(s0+s1)/(2pi A), with A floor .001 and e clipped to [-.99,.99]. This is a restricted approximate signed-positive prior from noisy slopes. Add a piecewise-linear interpolation of observed residuals, including exact endpoint values. Conventional cubic Hermite baseline H=q(1-q)[s0(1-q)-s1 q] uses the same residual interpolation. Compare piecewise-linear raw sample interpolation and Q residual clipped independently at each grid point to certified envelope. Clipping cannot increase pointwise squared error to any truth inside that interval (ordinary projection on interval); it does NOT certify a smooth or jointly feasible reconstructed curve, and residual interpolation need not preserve boundary derivatives. The preferred model and the outer envelope are separate. No promise of sharpness or universal reconstruction.

## 4. Executed protocol

Seed 0x51493434 Mulberry32, 160 independently generated profiles per family, 640 total. A uniform [.5,1.5), e uniform [-.75,.75), true slopes m0=pi A(1+e), m1=-pi A(1-e). z families:
- eccentric: Q=A sin(pi[q+e q(1-q)]); M0=A[pi²(1+|e|)²+2pi|e|].
- cubic: H=q(1-q)[m0(1-q)-m1 q]; MH=max(|-4m0-2m1|,|2m0+4m1|).
- quarticBump: H+16 A c q²(1-q)²; c uniform [.1,.6); M=MH+32 A c.
- hiddenOscillation: Q(1+c sin²(4pi q)); M=M0(1+c)+8pi c M1+32pi² A c, M1=A pi(1+|e|). Product rule and elementary trig derivative bounds justify these constants.

Lateral profile y=q(1-q)[b+d(2q-1)], b uniform [-.2,.2), d uniform [-.4,.4); My=2|b|+6|d|. Endpoints exact; interior z and y measurements each have independent bounded uniform errors +/- 0.02; endpoint z slope errors +/- 0.04. Same observations nested at 0,3,7 interior equally spaced positions and shared across methods. All bounds use supplied M,My and identical observations. Grid N=128; truth sampled at 1025 points for peak and heading diagnostics, and 129 points for profile error. The analytic proof covers continuous quantities under assumptions; the sampled truth peak and its heading are not independently certified exact continuous extrema. Normalized RMSE = square root of average per-profile SSE divided by true sampled signal energy. Peak width normalized by fine sampled maximum, candidate-cell fraction of progression, heading width in degrees. No statistical significance, actual compute/memory or empirical validation.

## 5. Results

| Interior observations | Mean peak interval width / sampled peak | Mean candidate progression fraction | Mean B interval width | Linear NRMSE | Q residual NRMSE | Hermite residual NRMSE | Clipped Q NRMSE |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 535.622% | 80.471% | 59.135° | 100.000% | 16.313% | 22.300% | 15.954% |
| 3 | 34.671% | 44.391% | 31.282° | 13.272% | 9.472% | 9.838% | 9.452% |
| 7 | 9.080% | 23.325% | 25.585° | 2.797% | 2.204% | 2.294% | 2.171% |

| Family | Interior observations | Peak width / sampled peak | Candidate progression fraction | B width | Q residual NRMSE | Hermite residual NRMSE | Clipped Q NRMSE |
|---|---:|---:|---:|---:|---:|---:|---:|
| eccentric | 0 | 219.334% | 79.106% | 56.907° | 0.762% | 16.391% | 0.762% |
| eccentric | 3 | 15.623% | 34.541% | 29.419° | 1.348% | 2.401% | 1.348% |
| eccentric | 7 | 6.461% | 21.636% | 24.643° | 1.467% | 1.610% | 1.467% |
| cubic | 0 | 112.578% | 62.559% | 53.218° | 19.721% | 0.641% | 18.507% |
| cubic | 3 | 13.360% | 34.189% | 30.251° | 2.851% | 1.698% | 2.592% |
| cubic | 7 | 6.665% | 23.926% | 25.792° | 1.903% | 1.771% | 1.763% |
| quarticBump | 0 | 225.545% | 82.515% | 58.144° | 18.270% | 28.872% | 18.270% |
| quarticBump | 3 | 11.542% | 31.982% | 28.836° | 2.545% | 3.361% | 2.513% |
| quarticBump | 7 | 6.437% | 22.290% | 24.630° | 1.463% | 1.578% | 1.450% |
| hiddenOscillation | 0 | 1585.029% | 97.705% | 68.271° | 18.471% | 29.775% | 18.471% |
| hiddenOscillation | 3 | 98.158% | 76.851% | 36.622° | 18.506% | 19.164% | 18.506% |
| hiddenOscillation | 7 | 16.758% | 25.449% | 27.277° | 3.392% | 3.582% | 3.390% |

All sampled profiles fell inside the envelopes; all fine-sampled maxima and their headings were retained. All nested bound and candidate-set checks passed. Large conservative derivative bounds in the hidden-oscillation family allow considerable remaining ambiguity. The Q model is advantageous on its own family; other priors and data density affect errors. The baseline estimates receive same measurements, but clipping additionally uses the provided M; this is an information-enabled improvement rather than unique algorithm superiority. A conventional model with same bound can be clipped in exactly the same way. All measured errors are descriptive synthetic results. Pointwise projection does not certify a globally compatible path, continuous maximum or full B estimate.

## 6. Integration and next step

Represent a proposed Q geometry as original observations + actual inherited plane + separately declared derivative/length/curvature constraints + model-family assumptions + outer bounds + optional point estimate. Keep every admissible peak cell and its linked heading interval; do not equate a preferred fit with a proven reconstruction. Do not change signed branch or original Q attachment constraints. These conventional tools supply meaningful integrated geometry while preserving ambiguity, not a new physical theory or general Q superiority.

I05 next: temporal referential succession, accumulating observations versus genuine regime changes, validation and retaining source history. I06 integrated comparison remains staged. Full joint smooth-curve optimization, uncertain M, real-data validation, computational efficiency, independent standalone execution and live site verification remain untested.

## Reproduction

1,985,280 repeated checks passed in-session (most are sampled envelope checks). Counts: {"envelope nonempty at all grid points":1920,"true sampled profile lies in envelope":1920,"peak lower bound below reference sample peak":1920,"peak upper bound above reference sample peak":1920,"reference fine-grid peak cell retained":1920,"heading at fine-grid peak retained":1920,"fine sampled profile covered":1968000,"pointwise clipping never increases squared error":1920,"nested data narrows peak bounds":1280,"nested data narrows peak candidate cells":1280,"nested data narrows heading":1280}. Max residuals: {"envelope nonempty at all grid points":0,"true sampled profile lies in envelope":1.8290279479066557e-16,"peak lower bound below reference sample peak":0,"peak upper bound above reference sample peak":0,"reference fine-grid peak cell retained":0,"heading at fine-grid peak retained":0,"fine sampled profile covered":1.8290279479066557e-16,"pointwise clipping never increases squared error":0,"nested data narrows peak bounds":0,"nested data narrows peak candidate cells":0,"nested data narrows heading":0}. Families, error budgets, derivative bounds, sample positions and metrics were provisional choices.

```js
function exercise(){
 const N=128,rep=160,eps=.02,es=.04,pi=Math.PI,range=n=>Array.from({length:n},(_,i)=>i),sum=a=>a.reduce((s,v)=>s+v,0),clamp=(x,a,b)=>Math.max(a,Math.min(b,x)),counts={},errors={};
 function check(k,e,t=1e-9){if(!Number.isFinite(e)||e>t)throw Error(k+": "+e);counts[k]=(counts[k]||0)+1;errors[k]=Math.max(errors[k]||0,e)}
 let seed=0x51493434;function rand(){seed=(seed+0x6D2B79F5)>>>0;let t=seed;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}
 const families=["eccentric","cubic","quarticBump","hiddenOscillation"],levels=[0,3,7],methods=["linear","QResidual","HermiteResidual","QClipped"],grid=range(N+1).map(i=>i/N);
 function generate(kind){
  const A=.5+rand(),e=1.5*(rand()-.5),m0=pi*A*(1+e),m1=-pi*A*(1-e),Q=q=>A*Math.sin(pi*(q+e*q*(1-q))),H=q=>q*(1-q)*(m0*(1-q)-m1*q),M0=A*(pi*pi*(1+Math.abs(e))**2+2*pi*Math.abs(e)),M1=A*pi*(1+Math.abs(e)),MH=Math.max(Math.abs(-4*m0-2*m1),Math.abs(2*m0+4*m1)),c=.1+.5*rand();
  let z,M;
  if(kind==="eccentric"){z=Q;M=M0}
  else if(kind==="cubic"){z=H;M=MH}
  else if(kind==="quarticBump"){z=q=>H(q)+16*A*c*q*q*(1-q)**2;M=MH+32*A*c}
  else{z=q=>Q(q)*(1+c*Math.sin(4*pi*q)**2);M=M0*(1+c)+8*pi*c*M1+32*pi*pi*A*c}
  const b=.4*(rand()-.5),d=.8*(rand()-.5),y=q=>q*(1-q)*(b+d*(2*q-1)),yp=q=>b*(1-2*q)+d*(-6*q*q+6*q-1),My=2*Math.abs(b)+6*Math.abs(d);
  return {z,M,y,yp,My,m0,m1}
 }
 function obs(g){
  const p=range(9).map(i=>i/8),zs=p.map((x,i)=>i===0||i===8?0:g.z(x)+eps*(2*rand()-1)),ys=p.map((x,i)=>i===0||i===8?0:g.y(x)+eps*(2*rand()-1));
  return {p,zs,ys,s0:g.m0+es*(2*rand()-1),s1:g.m1+es*(2*rand()-1)}
 }
 function subset(o,l){const ix=l===0?[0,8]:l===3?[0,2,4,6,8]:range(9);return {p:ix.map(i=>o.p[i]),z:ix.map(i=>o.zs[i]),y:ix.map(i=>o.ys[i]),err:ix.map(i=>i===0||i===8?0:eps),s0:o.s0,s1:o.s1}}
 function envelope(g,o,x){
  let lo=Math.max(0,o.s0*x-es*x-g.M*x*x/2,-o.s1*(1-x)-es*(1-x)-g.M*(1-x)**2/2),hi=Math.min(o.s0*x+es*x+g.M*x*x/2,-o.s1*(1-x)+es*(1-x)+g.M*(1-x)**2/2);
  for(let i=0;i<o.p.length-1;i++)for(let j=i+1;j<o.p.length;j++){
   const a=o.p[i],b=o.p[j];if(x<a||x>b)continue;
   const t=(x-a)/(b-a),mid=(1-t)*o.z[i]+t*o.z[j],rad=(1-t)*o.err[i]+t*o.err[j]+g.M*(x-a)*(b-x)/2;
   lo=Math.max(lo,mid-rad);hi=Math.min(hi,mid+rad)
  }
  return [lo,hi]
 }
 const avgDistance=(q,a,b)=>q<=a?(a+b)/2-q:q>=b?q-(a+b)/2:((q-a)**2+(b-q)**2)/(2*(b-a));
 function heading(g,o,a,b){
  let lo=-Infinity,hi=Infinity;
  for(let i=0;i<o.p.length-1;i++)for(let j=i+1;j<o.p.length;j++){
   const u=o.p[i],v=o.p[j],s=(o.y[j]-o.y[i])/(v-u),r=(o.err[i]+o.err[j])/(v-u)+g.My*Math.max(avgDistance(a,u,v),avgDistance(b,u,v));
   lo=Math.max(lo,s-r);hi=Math.min(hi,s+r)
  }return [Math.atan(lo),Math.atan(hi)]
 }
 function certificate(g,o){
  const E=grid.map(q=>envelope(g,o,q)),lower=Math.max(...E.map(v=>v[0])),cellUpper=range(N).map(i=>Math.max(E[i][1],E[i+1][1])+g.M/(8*N*N)),upper=Math.max(...cellUpper),cand=range(N).filter(i=>cellUpper[i]>=lower-1e-12),B=cand.map(i=>heading(g,o,i/N,(i+1)/N));
  return {E,lower,upper,cand,heading:[Math.min(...B.map(x=>x[0])),Math.max(...B.map(x=>x[1]))]}
 }
 function lerp(p,y,q){let j=1;while(j<p.length-1&&p[j]<q)j++;const t=(q-p[j-1])/(p[j]-p[j-1]);return (1-t)*y[j-1]+t*y[j]}
 function model(o,q,kind){
  if(kind==="linear")return lerp(o.p,o.z,q);
  const a=Math.max(.001,(o.s0-o.s1)/(2*pi)),e=clamp((o.s0+o.s1)/(2*pi*a),-.99,.99);
  const f=kind==="HermiteResidual"?x=>x*(1-x)*(o.s0*(1-x)-o.s1*x):x=>a*Math.sin(pi*(x+e*x*(1-x)));
  return f(q)+lerp(o.p,o.p.map((x,i)=>o.z[i]-f(x)),q)
 }
 const result={};
 for(const kind of families){
  const stat=Object.fromEntries(levels.map(l=>[l,{peakWidth:0,peakCellFraction:0,headingWidth:0,meanEnvelopeWidth:0,rmse:Object.fromEntries(methods.map(m=>[m,0])),maxError:Object.fromEntries(methods.map(m=>[m,0]))}]));
  for(let j=0;j<rep;j++){
   const g=generate(kind),raw=obs(g),truth=grid.map(g.z),fine=range(1025).map(i=>g.z(i/1024)),samplePeak=Math.max(...fine),refUpper=samplePeak+g.M/(8*1024**2),peakQ=fine.indexOf(samplePeak)/1024,refB=Math.atan(g.yp(peakQ));let prev=null;
   for(const l of levels){
    const o=subset(raw,l),C=certificate(g,o),s=stat[l];
    check("envelope nonempty at all grid points",Math.max(...C.E.map(v=>Math.max(0,v[0]-v[1]))));
    check("true sampled profile lies in envelope",Math.max(...truth.map((v,i)=>Math.max(0,C.E[i][0]-v,v-C.E[i][1]))));
    check("peak lower bound below reference sample peak",Math.max(0,C.lower-samplePeak));check("peak upper bound above reference sample peak",Math.max(0,samplePeak-C.upper));
    check("reference fine-grid peak cell retained",C.cand.includes(Math.min(N-1,Math.floor(peakQ*N)))?0:1,0);
    check("heading at fine-grid peak retained",Math.max(0,C.heading[0]-refB,refB-C.heading[1]));
    // Check all fine-sampled values against a continuous cell upper and direct envelope; analytic proof covers between points.
    for(let k=0;k<fine.length;k++){const q=k/1024,v=envelope(g,o,q);check("fine sampled profile covered",Math.max(0,v[0]-fine[k],fine[k]-v[1]));}
    if(prev){check("nested data narrows peak bounds",Math.max(0,prev.lower-C.lower,C.upper-prev.upper));check("nested data narrows peak candidate cells",C.cand.every(i=>prev.cand.includes(i))?0:1,0);check("nested data narrows heading",Math.max(0,prev.heading[0]-C.heading[0],C.heading[1]-prev.heading[1]))}prev=C;
    s.peakWidth+=(C.upper-C.lower)/samplePeak/rep;s.peakCellFraction+=C.cand.length/N/rep;s.headingWidth+=(C.heading[1]-C.heading[0])*180/pi/rep;s.meanEnvelopeWidth+=sum(C.E.map(v=>v[1]-v[0]))/(N+1)/samplePeak/rep;
    const E=sum(truth.map(x=>x*x));
    const q=grid.map(x=>model(o,x,"QResidual")),p=q.map((x,i)=>clamp(x,...C.E[i]));
    const models={linear:grid.map(x=>model(o,x,"linear")),QResidual:q,HermiteResidual:grid.map(x=>model(o,x,"HermiteResidual")),QClipped:p};
    const mse=z=>sum(z.map((x,i)=>(x-truth[i])**2))/E;
    check("pointwise clipping never increases squared error",Math.max(0,mse(p)-mse(q)));
    for(const m of methods){s.rmse[m]+=mse(models[m])/rep;s.maxError[m]+=Math.abs(Math.max(...models[m])-Math.max(...truth))/samplePeak/rep}
   }
  }
  for(const s of Object.values(stat))for(const m of methods)s.rmse[m]=Math.sqrt(s.rmse[m]);result[kind]=stat
 }
 const pooled=Object.fromEntries(levels.map(l=>[l,{peakWidth:sum(families.map(k=>result[k][l].peakWidth))/families.length,peakCellFraction:sum(families.map(k=>result[k][l].peakCellFraction))/families.length,headingWidth:sum(families.map(k=>result[k][l].headingWidth))/families.length,rmse:Object.fromEntries(methods.map(m=>[m,Math.sqrt(sum(families.map(k=>result[k][l].rmse[m]**2))/families.length)]))}]));
 return {seed:"0x51493434",N,rep,eps,es,families,levels,methods,fixtures:rep*families.length,result,pooled,counts,errors,assertions:sum(Object.values(counts))};
}
console.log(JSON.stringify(exercise(),null,2));
```
