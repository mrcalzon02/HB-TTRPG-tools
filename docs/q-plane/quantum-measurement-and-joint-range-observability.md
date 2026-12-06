# Q-Plane — quantum measurement interface and joint-range observability

Research continuation, 2026-12-06 (Alaska). [Moving reference frames and quantum observation](moving-reference-frames-and-quantum-observation.md) · [Prime directional probability](prime-directional-measurement-ranges.md) · [Origin-plane correction](origin-traversal-plane-correction.md) · [Population coherence and information exclusion](population-coherence-and-information-exclusion.md).

Status: a proposed Q observation interface, standard finite-dimensional quantum measurement identities, exact bounds for abstract finite-support probability representations, and executed synthetic tests. No physical particle-transport, nuclear-reaction, moderation or material model, no actual detector or single-particle trajectory reconstruction, and no prime-specific physical law. The partition scales, synthetic supports, distributions and test targets are editorial research choices.

## 1. Separate physical state, observation and mathematical admissibility

The owner's objective is uncertain single-particle directional observation without assuming a definite classical trajectory or a universal static frame. Distinguish:
- quantum state rho (a positive trace-one operator), with phase/coherence information when available;
- measurement outcome and instrument model, including provenance, time, actual frame and declared resolution;
- Q-range representation of a specified observable's outcome probabilities;
- hypothetical admissible spatial Delta relationships, referenced to the inherited traversal plane.

For a specified finite-outcome measurement with effects E_i>=0, sum_i E_i=I, the Born probabilities are P_i=Tr(rho E_i). If disjoint observed outcomes are grouped into Q regions B_j, define E_Qj=sum_(i in B_j) E_i and P_Qj=Tr(rho E_Qj)=sum_(i in B_j) P_i. Include residual/no-detection/undefined outcomes if relevant to the declared measurement. The grouped effects still form a POVM if the partition is exhaustive. Grouping already distinguishable outcomes adds probabilities, not complex amplitudes. Coherent alternatives leading to the same measured outcome require the actual measurement model.

A passive unitary re-expression of the same measurement, rho'=U rho U† and E_i'=U E_i U†, preserves Tr(rho E_i) by trace cyclicity. A state operation with the original measurement held fixed, or a change of the observable itself, is not this simultaneous passive transformation and may change the probabilities. The earlier nonrelativistic frame result is not a substitute for the instrument's quantum measurement definition. For incompatible observables do not assume a single classical joint probability law exists; joint magnitude/direction bookkeeping below applies to a specified compatible vector-valued outcome model, not arbitrary simultaneous position, momentum, phase and spin measurements.

One outcome, even with known measurement effects, generally cannot identify a complete quantum state. A density operator must be independently justified, estimated from appropriate evidence, or left uncertain; its unknown entries cannot be recovered by assigning prime labels. Distinguish postselection on classical outcomes from a quantum state-update operation; a POVM alone does not specify every post-measurement state.

Reference: IBM Quantum Learning, [Mathematical formulations of measurements](https://quantum.cloud.ibm.com/learning/en/courses/general-formulation-of-quantum-information/general-measurements/formulations-of-measurements).

## 2. Exact phase-observability counterexample

Consider an abstract two-state Hilbert space with density operator

    rho = [[p, c sqrt(p(1-p)) exp(-i phi)],
           [c sqrt(p(1-p)) exp(+i phi), 1-p]]

where 0<=p<=1, 0<=c<=1. Positivity follows from nonnegative diagonal and determinant p(1-p)(1-c²)>=0. c is a dimensionless coherence parameter of this specific two-state family, not C_Delta, phase angle, directional coherence, or a universal measure of quantum coherence.

Both standard-basis outcome probabilities p and 1-p are independent of phi and c. For a different projective measurement onto b=(cos a, exp(i xi) sin a), the probability is

    P_b = p cos²(a)+(1-p)sin²(a)
          + 2c sqrt(p(1-p)) cos(a) sin(a) cos(phi-xi).

The interference term is an exact consequence of the Born rule. If only p is known, define D=p cos²(a)+(1-p)sin²(a) and W=2 sqrt(p(1-p)) |cos(a)sin(a)|. Then D-W<=P_b<=D+W, sharp over the admissible c,phi. If c is known, use cW. This is a bound on a specified alternative measurement outcome, not a reconstruction of hidden phase. For p=1/2, a=pi/4, xi=0, c=1, P_b=(1+cos(phi))/2. The fully dephased state has P_b=1/2. Identical recorded probabilities can conceal completely different predictions for another observable.

Executed 6000 randomized two-state fixtures: compare trace computation with independent pure-plus-diagonal mixture evaluation, complementary normalization, positivity, simultaneous phase-basis covariance, unknown/known coherence bounds, sharp extrema and dephasing. Random p,c uniform [0,1), phi,xi,lambda uniform [0,2pi), a uniform [0,pi/2). Max observed interval width 0.999761; mean width 0.497982. These widths depend on the selected synthetic parameter distribution.

| Relative phase degrees | Coherent outcome probability | Dephased outcome probability |
|---:|---:|---:|
| 0 | 1.000000 | 0.500000 |
| 30 | 0.933013 | 0.500000 |
| 60 | 0.750000 | 0.500000 |
| 90 | 0.500000 | 0.500000 |
| 120 | 0.250000 | 0.500000 |
| 150 | 0.066987 | 0.500000 |
| 180 | 0.000000 | 0.500000 |
| 270 | 0.500000 | 0.500000 |
| 360 | 1.000000 | 0.500000 |

## 3. Joint magnitude-direction and rebinning

For an abstract vector-valued classical measurement outcome V (not an asserted hidden quantum trajectory), retain magnitude s=||V|| and unit heading u=V/s when s>0, in the inherited Q frame. s=0 carries a distinct undefined-heading outcome. Prime angular bins are a proposed coarse partition of the full sphere. Store the joint mass over magnitude, polar range and azimuth; retaining the separate marginals is not generally enough.

Example: equal weights on abstract scalar values [-1,+2] versus [-2,+1] give identical sign and magnitude marginals. Under the same coordinate translation by 1.5, the positive-result probabilities differ (0.5 versus 0). Thus even perfectly known separate marginals can fail to determine a new observer's directional probabilities. A zero-result atom in a discrete measure must be accounted for explicitly. A distribution over a compatible vector observable can be pushed forward by its declared coordinate map; a different incompatible quantum measurement requires the state and effects, not merely this classical operation.

### Sharp finite-support exclusion bounds

Let B_i be a partition of a known finite allowed outcome set, with known source masses m_i. Suppose only the masses are retained, and the distribution within each source cell is unknown. For an event H in the transformed coordinates, pull H back to the original support. Then

    lower(H) = sum_(B_i subset H) m_i
    upper(H) = sum_(B_i intersect H nonempty) m_i.

Only nonempty cells are considered. Every original probability measure consistent with the retained masses obeys the bounds. The endpoints are sharp for an unrestricted within-cell redistribution on the declared finite support: place each ambiguous cell's mass entirely on a compatible or incompatible support point, respectively. Additional constraints on the within-cell weights can tighten the interval. For a continuum or uncertain support, use certified set-inclusion/intersection tests, not a sampled grid as a proof. Several eventwise sharp intervals need not be jointly attainable; retain row-wise nonnegative transfers with row sums m_i and forbidden transfers fixed to zero. If all original point weights are known, the transfer is exact. This is information bookkeeping, not a trajectory prediction.

A partition refinement cannot widen a sharp event bound because it subdivides previously ambiguous cells. This gives a criterion for the actual usefulness of retaining magnitude and azimuth. The same mathematics applies to other generic observable partitions.

## 4. Executed abstract partition benchmark

600 synthetic trials on a known fixed finite support of 1024 points (256 Fibonacci sphere directions times four positive abstract magnitude levels 0.4,0.9,1.6,2.4). Generate normalized weights from independent uniform [0.05,1.05) variables; coordinate translations sampled independently in [-1.1,1.1]³. All quantities are dimensionless. The local inherited plane has normal z, heading x; these are local axes, not a newly chosen global origin plane. Generic target events: positive normal component after translation and within 50 degrees of the reference heading after translation. Zero vectors excluded from the forward cap. This is a finite-support probability bookkeeping benchmark, not a physical simulation.

Compare 8 radial bands from the first seven primes 2,3,5,7,11,13,17 with scale 7, d=1, including 0/infinity endpoints; equal solid-angle and equal polar-angle radial controls. Three representations for each: radial only (8 possible cells), joint polar/azimuth (64 possible cells with 8 equally spaced azimuths), and joint magnitude/polar/azimuth (256 possible cells). Comparing the three levels changes storage budget; comparing partition types at the same level uses the same nominal cell count, not necessarily the same number of occupied cells. Exact support and source masses available to the bound algorithm. Target widths and midpoint errors are descriptive averages; no statistical significance test or real-data calibration.

| Partition | Representation | Mean positive-normal interval width | Mean forward-cap interval width | Positive midpoint MAE | Cap midpoint MAE |
|---|---|---:|---:|---:|---:|
| prime | radial | 0.994906 | 0.490850 | 0.248304 | 0.103700 |
| prime | angular | 0.414672 | 0.274580 | 0.056506 | 0.023062 |
| prime | joint | 0.150461 | 0.087697 | 0.013506 | 0.004751 |
| equalSolid | radial | 1.000000 | 0.484563 | 0.250851 | 0.096921 |
| equalSolid | angular | 0.419458 | 0.269660 | 0.058455 | 0.027385 |
| equalSolid | joint | 0.152754 | 0.083648 | 0.011305 | 0.003652 |
| equalAngle | radial | 0.973027 | 0.498694 | 0.237365 | 0.105527 |
| equalAngle | angular | 0.403622 | 0.278830 | 0.054146 | 0.026390 |
| equalAngle | joint | 0.142732 | 0.092904 | 0.012901 | 0.004728 |

Paired joint-partition wins (strictly narrower bounds; tolerance 1e-12):

| Target | Prime vs equal solid angle | Ties | Prime vs equal angle | Ties |
|---|---:|---:|---:|---:|
| positiveNormal | 352/600 | 0 | 141/600 | 0 |
| forwardCap | 332/600 | 0 | 406/600 | 0 |

The three levels isolate the information benefit of preserving joint data; the prime-versus-control comparisons test only these selected partitions. No general prime advantage follows. A finite support may make an occupied cell more informative than the corresponding continuous region.

## 5. Information loss can be measured exactly

For positive discrete distributions P,Q and grouping B, the KL chain decomposition in bits is

    D(P||Q) = D(P_B||Q_B) + sum_i P(B_i) D(P(.|B_i)||Q(.|B_i)).

The residual quantifies discrimination lost through coarse-graining; it is nonnegative and distinct from the information gained by a hard support restriction. This follows by factoring P(x)=P(B_i)P(x|B_i), likewise Q, and expanding the log ratio. It does not measure unobservable quantum phase loss. The latter requires a quantum state/measurement model.

In the same 600 fixtures compare P to the uniform measure over the known finite support. Mean full-resolution divergence 0.220988 bits.

| Partition | Radial-only retained KL bits | Angular retained KL bits | Joint retained KL bits |
|---|---:|---:|---:|
| prime | 0.001398 | 0.012451 | 0.051719 |
| equalSolid | 0.001371 | 0.012309 | 0.051229 |
| equalAngle | 0.001369 | 0.012038 | 0.049956 |

These averages depend heavily on the synthetic weight generator; they are not universal compression performance. Reference: John Duchi, [Statistics and Information Theory lecture notes](https://web.stanford.edu/class/stats311/lecture-notes.pdf), section on divergence chain rules.

## 6. Q-observation record and next objective

Proposed minimum record fields: observation ID and source/provenance; measurement definition and resolution; classical outcome or probability measure with unknowns explicit; state/phase information and its basis when independently known; frame/epoch/transform convention and uncertainty; inherited traversal-plane identity and oriented normal; joint direction/magnitude regions with units, boundary and residual conventions; prime progression and mapping; state/effect transformation provenance; support constraints and dependence between observations; any inferred B, eccentricity, Delta and coherence with model/status. Distinguish measured, derived conditional, hypothesized and undefined values. Do not require all fields to have numerical values.

Proposed next tests:
- measurement normalization and positivity, joint compatible outcome domains, distinction between passive re-expression and changed measurement;
- support-bound sharpness and uncertainty under uncertain coordinates, with independently justified support; preserve residual and zero-heading mass;
- compare joint range partitions with matched nonprime/adaptive controls on independent abstract distributions, including varying within-cell weights, phase ambiguity and held-out calibration;
- quantify dependence and information loss; do not multiply repeated likelihoods or use the same derived quantity as independent evidence;
- relate Q-admissibility constraints only to observables that justify them; do not claim an exact unobserved spatial curve, a physical angular velocity of a single quantum state, or a universal Critical Delta boundary.

## 7. Verification

85,805 individual assertions passed (repeated mathematical checks, not independent empirical experiments). Seed 0x51514d31, Mulberry32. All check tolerances 1e-11 unless specified. Counts and max numerical residuals:

| Check | Count | Max residual |
|---|---:|---:|
| Born trace versus independent mixture | 6000 | 4.440892098500626e-16 |
| complementary effects normalize | 6000 | 4.440892098500626e-16 |
| nonnegative measurement outcomes | 6000 | 0 |
| passive simultaneous phase covariance | 6000 | 6.106226635438361e-16 |
| unknown phase and coherence bounds | 6000 | 0 |
| known coherence phase bounds | 6000 | 0 |
| sharp phase extrema | 6000 | 1.6653345369377348e-16 |
| dephased result | 6000 | 0 |
| same marginals different outcome | 1 | 0 |
| target event covered by sharp finite-support bounds | 10800 | 0 |
| partition refinement cannot widen bound | 10800 | 5.551115123125783e-16 |
| KL chain decomposition | 5400 | 1.0547118733938987e-15 |
| nonnegative information components | 5400 | 0 |
| refinement preserves more discrimination | 5400 | 0 |
| same sign and magnitude marginals | 2 | 0 |
| different target probability despite same marginals | 1 | 0 |
| zero magnitude mass retained | 1 | 0 |

No new empirical measurements or physical correspondence established. The two-state examples are elementary quantum information, and the vector support exercise is generic probability mathematics. The Q-Plane contribution is integration with its measurement-range and admissibility conventions. Standalone runtime and live GitHub Pages deployment have not yet been independently checked.

## 8. Reproduction

The following JavaScript was executed in the research session.

```js
function exercise(){
 const pi=Math.PI,dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0),norm=a=>Math.hypot(...a),clamp=x=>Math.max(-1,Math.min(1,x)),sum=a=>a.reduce((s,x)=>s+x,0);
 const counts={},errors={};function check(k,e,tol=1e-11){if(!Number.isFinite(e)||e>tol)throw Error(k+": "+e);counts[k]=(counts[k]||0)+1;errors[k]=Math.max(errors[k]||0,e)}
 function rng(seed){let a=seed>>>0;return()=>{a=(a+0x6D2B79F5)>>>0;let t=a;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}}
 const random=rng(0x51514d31);
 // Abstract two-dimensional quantum measurement, not a particle simulation.
 const quantumN=6000;let maxPhaseEnvelopeWidth=0,meanPhaseEnvelopeWidth=0,meanDephaseDifference=0;
 function traceEffect(p,coh,phi,a,xi){const c=Math.cos(a),s=Math.sin(a),r=coh*Math.sqrt(p*(1-p)),rho=[r*Math.cos(phi),-r*Math.sin(phi)],eff=[c*s*Math.cos(xi),-c*s*Math.sin(xi)];return p*c*c+(1-p)*s*s+2*dot(rho,eff)}
 for(let i=0;i<quantumN;i++){
  const p=random(),coh=random(),phi=2*pi*random(),a=pi*random()/2,xi=2*pi*random(),lambda=2*pi*random(),c=Math.cos(a),s=Math.sin(a);
  const base=p*c*c+(1-p)*s*s,amp=2*c*s*Math.sqrt(p*(1-p)),q=traceEffect(p,coh,phi,a,xi),q1=traceEffect(p,coh,phi,pi/2-a,xi+pi);
  const re=c*Math.sqrt(p)+s*Math.sqrt(1-p)*Math.cos(phi-xi),im=s*Math.sqrt(1-p)*Math.sin(phi-xi),direct=coh*(re*re+im*im)+(1-coh)*base;
  check("Born trace versus independent mixture",Math.abs(q-direct));
  check("complementary effects normalize",Math.abs(q+q1-1));
  check("nonnegative measurement outcomes",Math.max(0,-q,-q1,q-1,q1-1));
  check("passive simultaneous phase covariance",Math.abs(traceEffect(p,coh,phi+lambda,a,xi+lambda)-q));
  check("unknown phase and coherence bounds",Math.max(0,base-amp-q,q-base-amp));
  check("known coherence phase bounds",Math.max(0,base-coh*amp-q,q-base-coh*amp));
  check("sharp phase extrema",Math.max(Math.abs(traceEffect(p,1,xi,a,xi)-base-amp),Math.abs(traceEffect(p,1,xi+pi,a,xi)-base+amp)));
  check("dephased result",Math.abs(traceEffect(p,0,phi,a,xi)-base));
  maxPhaseEnvelopeWidth=Math.max(maxPhaseEnvelopeWidth,2*amp);meanPhaseEnvelopeWidth+=2*amp/quantumN;meanDephaseDifference+=Math.abs(q-base)/quantumN;
 }
 const phases=[0,30,60,90,120,150,180,270,360].map(degrees=>({degrees,coherent:traceEffect(.5,1,degrees*pi/180,pi/4,0),dephased:.5}));
 check("same marginals different outcome",Math.abs(phases[0].coherent-1)+Math.abs(phases[6].coherent));
 // Generic finite known support for transformed vector-valued outcomes.
 // The origin plane is z=0 in its own inherited local basis; x is the reference heading.
 const primes=[2,3,5,7,11,13,17],ref=7,K=8,azN=8,mag=[.4,.9,1.6,2.4],dirN=256,points=[];
 const edges={prime:[0,...primes.map(p=>p*p/(p*p+ref*ref)),1],equalSolid:Array.from({length:9},(_,i)=>i/8),equalAngle:Array.from({length:9},(_,i)=>Math.sin(pi*i/16)**2)};
 function bin(e,x){let j=0;while(j<e.length-2&&x>=e[j+1])j++;return j}
 for(let i=0;i<dirN;i++){
  const x=1-2*(i+.5)/dirN,phi=(i*pi*(3-Math.sqrt(5)))%(2*pi),h=Math.sqrt(1-x*x),u=[x,h*Math.cos(phi),h*Math.sin(phi)],az=Math.min(azN-1,Math.floor(phi/(2*pi)*azN)),U=(1-x)/2;
  for(let j=0;j<mag.length;j++)points.push({v:u.map(x=>x*mag[j]),j,az,U});
 }
 const types=Object.keys(edges),levels=["radial","angular","joint"],events=["positiveNormal","forwardCap"],N=600;
 const stats=Object.fromEntries(types.map(k=>[k,Object.fromEntries(levels.map(l=>[l,Object.fromEntries(events.map(e=>[e,{width:0,midpointMAE:0}]))]))]));
 const wins=Object.fromEntries(events.map(e=>[e,{primeVsEqualSolid:0,primeVsEqualAngle:0,tiesSolid:0,tiesAngle:0}]));
 function labels(type,level){return points.map(p=>{const b=bin(edges[type],p.U);return level==="radial"?b:level==="angular"?azN*b+p.az:(azN*b+p.az)*mag.length+p.j})}
 const allLabels=Object.fromEntries(types.map(k=>[k,Object.fromEntries(levels.map(l=>[l,labels(k,l)]))]));
 function bounds(P,lab,inside){
  const groups=new Map();let actual=0;
  for(let i=0;i<P.length;i++){const g=groups.get(lab[i])||{m:0,yes:false,no:false};g.m+=P[i];if(inside[i]){g.yes=true;actual+=P[i]}else g.no=true;groups.set(lab[i],g)}
  let lo=0,hi=0;for(const g of groups.values()){if(!g.no)lo+=g.m;if(g.yes)hi+=g.m}
  return {lo,hi,actual,width:hi-lo};
 }
 function kl(P,Q){return sum(P.map((p,i)=>p*Math.log2(p/Q[i])))}
 function coarseKL(P,Q,lab){
  const gp=[],gq=[];for(let i=0;i<P.length;i++){const j=lab[i];gp[j]=(gp[j]||0)+P[i];gq[j]=(gq[j]||0)+Q[i]}
  let coarse=0,residual=0;for(let j=0;j<gp.length;j++)if(gp[j]>0)coarse+=gp[j]*Math.log2(gp[j]/gq[j]);
  for(let i=0;i<P.length;i++){const j=lab[i];residual+=P[i]*Math.log2((P[i]/gp[j])/(Q[i]/gq[j]))}
  return {coarse,residual}
 }
 const info={fine:0,coarse:Object.fromEntries(types.map(k=>[k,Object.fromEntries(levels.map(l=>[l,0]))]))};
 for(let trial=0;trial<N;trial++){
  const w=points.map(()=>.05+random()),P=w.map(x=>x/sum(w)),Q=points.map(()=>1/points.length),shift=[0,1,2].map(()=>2.2*random()-1.1),fine=kl(P,Q),trialJoint={};
  info.fine+=fine/N;
  const transformed=points.map(p=>p.v.map((x,j)=>x-shift[j]));
  const indicators={positiveNormal:transformed.map(v=>v[2]>0),forwardCap:transformed.map(v=>norm(v)>0&&v[0]/norm(v)>=Math.cos(50*pi/180))};
  for(const type of types){trialJoint[type]={};
   for(const event of events){
    let previous=Infinity;
    for(const level of levels){
     const b=bounds(P,allLabels[type][level],indicators[event]),s=stats[type][level][event];
     check("target event covered by sharp finite-support bounds",Math.max(0,b.lo-b.actual,b.actual-b.hi,b.lo-b.hi,b.hi-1,-b.lo));
     check("partition refinement cannot widen bound",Math.max(0,b.width-previous));
     previous=b.width;s.width+=b.width/N;s.midpointMAE+=Math.abs((b.lo+b.hi)/2-b.actual)/N;
     if(level==="joint")trialJoint[type][event]=b.width;
    }
   }
   let previous=0;
   for(const level of levels){
    const b=coarseKL(P,Q,allLabels[type][level]);
    check("KL chain decomposition",Math.abs(fine-b.coarse-b.residual));
    check("nonnegative information components",Math.max(0,-b.coarse,-b.residual));
    check("refinement preserves more discrimination",Math.max(0,previous-b.coarse));previous=b.coarse;
    info.coarse[type][level]+=b.coarse/N;
   }
  }
  for(const e of events){
   const v=trialJoint.prime[e],s=trialJoint.equalSolid[e],a=trialJoint.equalAngle[e];
   wins[e].primeVsEqualSolid+=+(v<s-1e-12);wins[e].primeVsEqualAngle+=+(v<a-1e-12);
   wins[e].tiesSolid+=+(Math.abs(v-s)<=1e-12);wins[e].tiesAngle+=+(Math.abs(v-a)<=1e-12);
  }
 }
 // Identical marginals, distinct joint measures. Abstract sign event after coordinate shift.
 // Values {-2,-1,+1,+2}, magnitude and sign marginals both 1/2.
 const marginalCounterexample={A:{support:[-1,2],weights:[.5,.5]},B:{support:[-2,1],weights:[.5,.5]},shift:1.5,positiveA:.5,positiveB:0};
 for(const k of ["A","B"]){const a=marginalCounterexample[k];check("same sign and magnitude marginals",Math.abs(sum(a.weights.filter((_,i)=>a.support[i]>0))-.5)+Math.abs(sum(a.weights.filter((_,i)=>Math.abs(a.support[i])===1))-.5))}
 check("different target probability despite same marginals",Math.abs(marginalCounterexample.A.weights[1]-.5)+Math.abs(marginalCounterexample.B.support[1]-1));
 // Exact cancellation remains an undefined directional outcome with mass.
 const cancel=[{v:[1,0,0],m:.4},{v:[2,0,0],m:.6}].map(p=>({v:[p.v[0]-1,p.v[1],p.v[2]],m:p.m}));
 check("zero magnitude mass retained",Math.abs(sum(cancel.filter(p=>norm(p.v)===0).map(p=>p.m))-.4));
 return {seed:"0x51514d31",counts,errors,totalAssertions:sum(Object.values(counts)),quantum:{fixtures:quantumN,phases,maxPhaseEnvelopeWidth,meanPhaseEnvelopeWidth,meanDephaseDifference},rebin:{fixtures:N,points:points.length,radialBins:K,azimuthBins:azN,magnitudeLevels:mag,referenceScale:ref,stats,wins,information:info,marginalCounterexample,zeroMagnitudeMass:.4}};
}
console.log(JSON.stringify(exercise(),null,2));
```
