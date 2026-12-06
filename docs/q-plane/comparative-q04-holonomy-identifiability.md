# Q04 — prime-product holonomy: geometric identifiability and conditioning

Research continuation, 2026-12-06 Alaska. Base revision 13ebf6ab0bbe4a867ddd70166381b55f048a47a7. [Comparative register](comparative-mathematics-research-register.md) · [Original holonomy and reciprocity](referential-holonomy-and-prime-reciprocity.md) · [Prime structural identity](comparative-mathematics-research-register.md#2-q01-prime-structural-identity) · [Fractional reconciliation](comparative-q03-fractional-reconciliation.md).

Status: abstract mathematical investigation, exact identities conditional on a previously proposed stereographic chart, and executed synthetic bounded-error label-recovery exercises. No new physical interaction law, particle trajectory model, empirical quantum prediction, radiation application, or mathematical novelty claim. The original traversal plane, signed Delta, Strange Entry, peak B and attachment identities remain independent of this directional-sphere transport. No material or apparatus calculation.

## 1. Identifiability, not merely exact arithmetic

For the prior chart radii r_i=(p_i/p0)^d, define q=r1*r2 and relative azimuth phi. Short-geodesic spherical triangle holonomy is H(q,phi)=2 atan2(q sin(phi),1+q cos(phi)) modulo 2pi. The equivalent ordinary solid-angle formula is H=2 atan2(a dot (b cross c),1+a dot b+b dot c+c dot a). This is established geometry; see the sources in the original holonomy record. The chart formula is valid for positive nonprime radii too. The comparison below is entirely on this abstract sphere.

For 0<phi<pi, use the continuous representative 0<H<2phi. For finite q>0,

    dH/d ln(q) = 2q sin(phi)/(1+2q cos(phi)+q²)
    dH/d phi = 2q(q+cos(phi))/(1+2q cos(phi)+q²).

They follow from differentiating twice the complex argument of 1+q exp(i phi). The first derivative is positive on the stated open domain, so known phi gives a unique exact q (not necessarily an attachment pair). Inverse q=sin(H/2)/sin(phi-H/2), provided the denominator and domain checks permit it. A small signed error dH with exact phi produces first-order d ln(q) = dH/(dH/d ln(q)). With uncertain phi, d ln(q) = [dH-(dH/d phi)d phi]/(dH/d ln(q)) to first order. These are local sensitivities, not rigorous global uncertainty bounds. Saturation, collinear azimuth, near-degenerate antipodal triangles and branch ambiguity need explicit handling. At phi=0, all q give zero H; at phi=pi and q!=1 the wrapped holonomy also gives zero; q=1,phi=pi is singular. No full global invertibility without the domain.

At exact known q and chart scale/degree, valid integer p1*p2 determines an unordered prime pair by unique factorization. It cannot determine traversal ordering, branch, history or a full spatial curve. In logarithmic coordinates x_i=ln r_i, product identification is pair-sum identification x_i+x_j. Distinct pair sums (including repeats i=j) suffice for exact unordered identity. This is the Sidon-type distinct-sums property, not restricted to prime labels. A simple exact counterexample to a primality requirement is replacing every prime p_i by the composite 2p_i and doubling p0: all normalized radii and hence all geometric observations are identical. A geometric grid with equally spaced x_i has only 2N-1 pair sums for N(N+1)/2 possible unordered pairs.

## 2. Controlled candidate dictionaries

16 labels, 136 unordered pairs including repeated labels. d=1; prime labels [2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,53], common normalized radial endpoints 2/sqrt(106) and 53/sqrt(106). Controls:
- doubledComposite: exact same normalized radii, with composite labels 2p and reference scale 2sqrt(106);
- linearRadius: 16 equally spaced positive radial values including same endpoints (real nonprime control, not required integer);
- uniformLog: 16 equally spaced logarithmic radii including same endpoints;
- separatedLog: heuristic alternative maximizing the smallest pair-sum spacing in log radius, keeping endpoints and ordered labels fixed. Initialized with the prime grid and seven random restarts, 3500 coordinate proposals each, seeded 0x51444c47. Accept only nondecreasing local score. Total 28000 proposals. This is an illustrative geometry-designed dictionary, not a globally optimal codebook; design cost and stored dictionary must be accounted for in practical use.

Distinct products counted with 1e-11 log-gap tolerance (numerical distinguishability diagnostic, not exact proof for arbitrary real labels). Prime uniqueness and doubled-composite equality follow analytically. Minimum gap is the smallest adjacent log-product spacing including ties. Equal label count and normalized radial span; not necessarily identical bit/storage budget or design effort.

| Dictionary | Distinct product codes | Minimum log-product gap |
|---|---:|---:|
| prime | 136 | 2.222223e-3 |
| doubledComposite | 136 | 2.222223e-3 |
| linearRadius | 136 | 2.373143e-3 |
| uniformLog | 31 | 0.000000e+0 |
| separatedLog | 136 | 7.747010e-3 |

Full radii/label definitions and numeric results are reproducible from code. The separated-log optimizer uses only geometry, not measurement-noise trial outcomes. It tests whether nonprime placement can enlarge worst-case spacing; a larger minimum log gap need not optimize average angular decoding because sensitivity varies with q and phi.

## 3. Exact bounded-error candidate sets

Assume observed holonomy has an independently declared deterministic angular error <=epsilon on the circle. If azimuth has error <=eta, assume the possible azimuth interval lies strictly within (0,pi), as in these fixtures. For each candidate q, calculate min and max of H(q,phi) over that interval. The endpoints and, when 0<q<1 and it lies in the interval, the stationary point phi=acos(-q) exhaust extrema. For q>=1 the function is monotone on that domain. H is continuous there, so its range is the full closed interval. Retain q if the circular distance of the observed H to this range is <=epsilon. This is a sharp existence test for each candidate under these independent rectangular error bounds, known chart and finite dictionary. It is not a posterior probability, confidence level or physical inverse model. Joint constraints on errors would require their own model.

For known phi, the range degenerates to a single predicted angle. A singleton compatible set identifies the unordered pair within the assumed dictionary and errors, not a complete Q relation. A non-singleton retains ambiguity; an empty set indicates incompatibility under the assumptions, not proof of any particular cause. Compare nearest predicted angle as an optional point estimate, distributing credit equally over numerical ties. Nearest decoding is not a guarantee.

## 4. Executed benchmark

Seed 0x51483034, Mulberry32. 2400 random nondegenerate chart triangles over the common log-radius span: independent ordinary vector solid angle, inverse round trip, finite difference derivatives, and sampled analytic azimuth-interval checks. The analytic interval proof above, rather than sampled points alone, establishes the bound in the stated domain.

Each of four noise conditions has 3000 paired trials (600 per true azimuth in 5, 30, 90, 150, 175 degrees); uniformly sample one of the 136 unordered pairs. Apply the same selected pair indices, bounded uniform H error and azimuth error to every dictionary. Observed H is wrapped; circular distance handled explicitly. The true phi values are fixed design choices; they are not a probability law for azimuth. Error bounds chosen illustratively, not calibrated to any instrument. Each candidate set is enumerated. Distinct dictionary designs give different true geometry for the same pair index. All true pairs were retained by the bounded-error test in every trial. No independence significance or population confidence intervals calculated.

| H error bound | Azimuth error bound | Dictionary | Unique identification | Mean admissible pairs | Nearest tie-averaged accuracy |
|---:|---:|---|---:|---:|---:|
| 0.01° | 0° | prime | 95.10% | 1.054 | 97.43% |
| 0.01° | 0° | doubledComposite | 95.10% | 1.054 | 97.43% |
| 0.01° | 0° | linearRadius | 87.63% | 1.147 | 93.57% |
| 0.01° | 0° | uniformLog | 3.57% | 5.493 | 23.33% |
| 0.01° | 0° | separatedLog | 97.67% | 1.023 | 98.87% |
| 0.1° | 0° | prime | 57.87% | 2.337 | 72.30% |
| 0.1° | 0° | doubledComposite | 57.87% | 2.337 | 72.30% |
| 0.1° | 0° | linearRadius | 46.13% | 3.328 | 63.23% |
| 0.1° | 0° | uniformLog | 1.77% | 5.603 | 21.69% |
| 0.1° | 0° | separatedLog | 65.10% | 1.897 | 77.20% |
| 0.5° | 0° | prime | 26.73% | 8.128 | 42.30% |
| 0.5° | 0° | doubledComposite | 26.73% | 8.128 | 42.30% |
| 0.5° | 0° | linearRadius | 20.30% | 12.665 | 34.33% |
| 0.5° | 0° | uniformLog | 1.43% | 7.724 | 17.76% |
| 0.5° | 0° | separatedLog | 30.23% | 5.953 | 46.23% |
| 0.1° | 1° | prime | 13.60% | 21.065 | 26.70% |
| 0.1° | 1° | doubledComposite | 13.60% | 21.065 | 26.70% |
| 0.1° | 1° | linearRadius | 12.07% | 32.372 | 21.27% |
| 0.1° | 1° | uniformLog | 0.93% | 12.019 | 15.51% |
| 0.1° | 1° | separatedLog | 18.60% | 11.642 | 36.57% |

Prime dictionary sensitivity to azimuth:

| True azimuth | Unique with H error 0.1°, exact azimuth | Mean pairs | Unique with H error 0.1°, azimuth error 1° | Mean pairs |
|---:|---:|---:|---:|---:|
| 5° | 7.17% | 4.845 | 1.00% | 46.813 |
| 30° | 61.17% | 1.485 | 6.67% | 13.182 |
| 90° | 91.00% | 1.103 | 28.17% | 6.042 |
| 150° | 81.50% | 1.220 | 29.17% | 9.990 |
| 175° | 48.50% | 3.033 | 3.00% | 29.297 |

Interpret as finite-dictionary performance under known bounded synthetic errors. Equal probability of a pair index is a test design, not a physical prior. Exact prime identity survives only if observations resolve candidate signatures. The doubled-composite control is identical to primes under the chosen normalization. The alternative gap-designed codebook is a proof-of-concept geometry-based control; no universal superiority follows from these results. Bit-cost, wall-clock and empirical testing remain outstanding.

## 5. Q integration and next investigation

Preserve a set of candidate attachments and error model rather than force a factorization of a noisy inferred real product. Distinguish exact arithmetic identity, observable distinguishability, and chronological path identity. Treat the choice of prime or nonprime progression as a representation design question; a prime pair product has an elegant exact uniqueness property but its normalized geometric performance is not unique to primes. Use a chart with appropriate conditioning and retain azimuth and original referential metadata. No inference of physical force, interaction, spin, phase or trajectory from this exercise.

Q05 next: referential succession versus conventional change-point and state-space methods, using generic abstract observations and held-out tests for false alarms, detection delay and drift/measurement ambiguity. The original geometric Critical Delta remains an uncalibrated proposed criterion, not the statistical residual used here.

## Verification and reproduction

96,012 repeated numerical assertions passed; these are not independent empirical experiments. Counts and maximum numerical discrepancies:

| Check | Count | Max error |
|---|---:|---:|
| prime unordered products unique | 1 | 0 |
| scaled composite normalized equivalence | 1 | 0 |
| log uniform pair-sum collisions | 1 | 0 |
| designed codebook gap at least initial prime | 1 | 0 |
| ordinary solid-angle identity | 2400 | 3.2862601528904634e-14 |
| nondegenerate inverse round trip | 2400 | 2.609024107869152e-14 |
| radial derivative finite difference | 2400 | 6.936776023171195e-9 |
| azimuth derivative finite difference | 2400 | 1.4903924012299882e-8 |
| azimuth interval envelope | 26400 | 0 |
| bounded angular observation retains true pair | 60000 | 0 |
| scaled composite same unique rate | 4 | 0 |
| scaled composite same candidate counts | 4 | 0 |

Executed in-session. Standalone runtime, actual storage and live website deployment not independently checked. The codebook design, error bounds and trial distribution are provisional research conventions.

```js
function exercise(){
 const pi=Math.PI,rad=x=>x*pi/180,deg=x=>x*180/pi,sum=a=>a.reduce((s,x)=>s+x,0),wrap=x=>Math.atan2(Math.sin(x),Math.cos(x)),counts={},errors={};
 function check(k,e,t=1e-10){if(!Number.isFinite(e)||e>t)throw Error(k+": "+e);counts[k]=(counts[k]||0)+1;errors[k]=Math.max(errors[k]||0,e)}
 function rng(seed){let a=seed>>>0;return()=>{a=(a+0x6D2B79F5)>>>0;let t=a;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}}
 const random=rng(0x51483034);
 const P=[2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,53],N=P.length,scale=Math.sqrt(P[0]*P[N-1]),lo=Math.log(P[0]/scale),hi=-lo;
 const H=(q,p)=>2*Math.atan2(q*Math.sin(p),1+q*Math.cos(p));
 const sensitivity=(q,p)=>2*q*Math.sin(p)/(1+2*q*Math.cos(p)+q*q);
 const azSensitivity=(q,p)=>2*q*(q+Math.cos(p))/(1+2*q*Math.cos(p)+q*q);
 const inverse=(h,p)=>Math.sin(h/2)/Math.sin(p-h/2);
 const dot=(a,b)=>sum(a.map((x,i)=>x*b[i])),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
 const chart=(r,p)=>[(1-r*r)/(1+r*r),2*r*Math.cos(p)/(1+r*r),2*r*Math.sin(p)/(1+r*r)];
 const logs=P.map(p=>Math.log(p/scale));
 const indices=[];for(let i=0;i<N;i++)for(let j=i;j<N;j++)indices.push([i,j]);
 const products=L=>indices.map(([i,j])=>L[i]+L[j]);
 function gaps(L){const s=products(L).sort((a,b)=>a-b),diff=s.slice(1).map((x,i)=>x-s[i]),distinct=1+diff.filter(v=>v>1e-11).length;return {distinct,minGap:Math.min(...diff),meanGap:(s[s.length-1]-s[0])/(s.length-1)}}
 // A deterministic, geometry-only alternative codebook, constructed before the measurement trials.
 // Maximize the worst separation of log products. This is a heuristic, not a global optimum.
 const design=rng(0x51444c47);let best=logs.slice(),bestScore=gaps(best).minGap,proposals=0;
 for(let restart=0;restart<8;restart++){
  let x=restart===0?logs.slice():[lo,...Array.from({length:N-2},()=>lo+(hi-lo)*design()).sort((a,b)=>a-b),hi],score=gaps(x).minGap;
  for(let k=0;k<3500;k++){
   const j=1+Math.floor(design()*(N-2)),step=(hi-lo)*(.06*Math.pow(.035,k/3499)),candidate=x.slice();
   candidate[j]=Math.max(candidate[j-1]+1e-7,Math.min(candidate[j+1]-1e-7,candidate[j]+(2*design()-1)*step));
   const next=gaps(candidate).minGap;proposals++;
   if(next>=score){x=candidate;score=next}
   if(score>bestScore){best=x.slice();bestScore=score}
  }
 }
 const books={
  prime:logs,
  doubledComposite:P.map(p=>Math.log((2*p)/(2*scale))),
  linearRadius:Array.from({length:N},(_,i)=>Math.log((P[0]+(P[N-1]-P[0])*i/(N-1))/scale)),
  uniformLog:Array.from({length:N},(_,i)=>lo+(hi-lo)*i/(N-1)),
  separatedLog:best
 };
 const metrics=Object.fromEntries(Object.entries(books).map(([k,v])=>[k,{...gaps(v),radii:v.map(Math.exp),labels:v.map(x=>Math.exp(x)*scale)}]));
 const qbooks=Object.fromEntries(Object.entries(books).map(([k,v])=>[k,products(v).map(Math.exp)]));
 check("prime unordered products unique",Math.abs(metrics.prime.distinct-indices.length),0);
 check("scaled composite normalized equivalence",Math.max(...qbooks.prime.map((q,i)=>Math.abs(q-qbooks.doubledComposite[i]))));
 check("log uniform pair-sum collisions",Math.abs(metrics.uniformLog.distinct-(2*N-1)),0);
 check("designed codebook gap at least initial prime",Math.max(0,metrics.prime.minGap-metrics.separatedLog.minGap));
 // Independent spherical geometry, inversion, derivative and uncertainty envelope checks.
 function interval(q,p0,p1){const v=[H(q,p0),H(q,p1)];if(q<1){const p=Math.acos(-q);if(p>=p0&&p<=p1)v.push(H(q,p))}return [Math.min(...v),Math.max(...v)]}
 function circleGap(h,[a,b]){let g=Infinity;for(const k of [-2,-1,0,1,2]){const t=h+2*pi*k;g=Math.min(g,Math.max(0,a-t,t-b))}return g}
 let maxInverse=0;
 for(let i=0;i<2400;i++){
  const a=lo+(hi-lo)*random(),b=lo+(hi-lo)*random(),q=Math.exp(a+b),p=rad(2+176*random()),h=H(q,p),A=[1,0,0],B=chart(Math.exp(a),0),C=chart(Math.exp(b),p);
  const area=2*Math.atan2(dot(A,cross(B,C)),1+dot(A,B)+dot(B,C)+dot(C,A));
  check("ordinary solid-angle identity",Math.abs(wrap(h-area)));
  const recovered=inverse(h,p),err=Math.abs(Math.log(recovered/q));maxInverse=Math.max(maxInverse,err);check("nondegenerate inverse round trip",err,1e-9);
  const e=1e-5,dh=(H(q*Math.exp(e),p)-H(q*Math.exp(-e),p))/(2*e),dp=(H(q,p+e)-H(q,p-e))/(2*e);
  check("radial derivative finite difference",Math.abs(dh-sensitivity(q,p))/Math.max(1,Math.abs(dh)),2e-6);
  check("azimuth derivative finite difference",Math.abs(dp-azSensitivity(q,p))/Math.max(1,Math.abs(dp)),2e-6);
  const low=Math.max(rad(.1),p-rad(2)),high=Math.min(rad(179.9),p+rad(2)),lim=interval(q,low,high);
  for(let j=0;j<=10;j++){const z=H(q,low+(high-low)*j/10);check("azimuth interval envelope",Math.max(0,lim[0]-z,z-lim[1]))}
 }
 const scenarios=[{key:"fine",noise:.01,azErr:0},{key:"moderate",noise:.1,azErr:0},{key:"coarse",noise:.5,azErr:0},{key:"uncertainAzimuth",noise:.1,azErr:1}];
 const azimuths=[5,30,90,150,175],trialsPerAz=600;
 const rows={};for(const sc of scenarios){
  rows[sc.key]={};for(const name of Object.keys(books))rows[sc.key][name]={n:0,unique:0,nearestCredit:0,candidates:0,maxCandidates:0,byAz:Object.fromEntries(azimuths.map(a=>[a,{n:0,unique:0,candidates:0}]))};
  for(const a of azimuths)for(let i=0;i<trialsPerAz;i++){
   const id=Math.floor(random()*indices.length),p=rad(a),ep=rad(sc.azErr)*(2*random()-1),eh=rad(sc.noise)*(2*random()-1),obsPhi=p+ep,p0=obsPhi-rad(sc.azErr),p1=obsPhi+rad(sc.azErr),tol=rad(sc.noise);
   for(const [name,Q] of Object.entries(qbooks)){
    const obs=wrap(H(Q[id],p)+eh),possible=[];let min=Infinity,tied=[];
    for(let j=0;j<Q.length;j++){
     const pred=H(Q[j],obsPhi),err=Math.abs(wrap(pred-obs));
     if(err<min-1e-11){min=err;tied=[j]}else if(Math.abs(err-min)<=1e-11)tied.push(j);
     const band=interval(Q[j],p0,p1);if(circleGap(obs,band)<=tol+1e-11)possible.push(j);
    }
    check("bounded angular observation retains true pair",possible.includes(id)?0:1,0);
    const m=rows[sc.key][name],z=m.byAz[a];m.n++;z.n++;m.unique+=+(possible.length===1);z.unique+=+(possible.length===1);m.candidates+=possible.length;z.candidates+=possible.length;m.maxCandidates=Math.max(m.maxCandidates,possible.length);m.nearestCredit+=tied.includes(id)?1/tied.length:0;
   }
  }
  for(const m of Object.values(rows[sc.key])){m.uniqueRate=m.unique/m.n;m.meanCandidates=m.candidates/m.n;m.nearestTieAveraged=m.nearestCredit/m.n;for(const z of Object.values(m.byAz)){z.uniqueRate=z.unique/z.n;z.meanCandidates=z.candidates/z.n}}
  check("scaled composite same unique rate",Math.abs(rows[sc.key].prime.uniqueRate-rows[sc.key].doubledComposite.uniqueRate),0);
  check("scaled composite same candidate counts",Math.abs(rows[sc.key].prime.candidates-rows[sc.key].doubledComposite.candidates),0);
 }
 const conditioning=[.05,.25,1,4,20].map(q=>({q,angles:azimuths.map(a=>({phi:a,inverseLogSensitivity:1/sensitivity(q,rad(a)),localLogUncertaintyAtPointOneDegree:rad(.1)/sensitivity(q,rad(a))}))}));
 return {seed:"0x51483034",N,pairCount:indices.length,scale,azimuths,trialsPerAz,scenarios,metrics,design:{seed:"0x51444c47",proposals,initialGap:metrics.prime.minGap,finalGap:bestScore},rows,conditioning,maxInverse,counts,errors,assertions:sum(Object.values(counts))};
}
console.log(JSON.stringify(exercise(),null,2));
```
