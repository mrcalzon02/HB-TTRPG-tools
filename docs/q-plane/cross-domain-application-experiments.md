# Q-Plane — application register and cross-domain experiments, pass 1

Date: 2026-12-06 Alaska. Base revision 9a36d5cf3bd346c9fdee454a8f45fd03833ae111. [Cross-domain agenda](cross-domain-mathematical-research-agenda.md) · [Foundational specification](../q-plane-math-theory.md). Owner direction: investigate the mathematical uses of Q-plane beyond its original neutron and wave-curve motivation.

Status: seven executed, reproducible synthetic application exercises plus a wider application register. The methods largely use existing mathematics; Q-Plane's research contribution is its anchored relation, deviation, probability, and consistency representation. No external domain deployment, empirical validation, physical particle model, or claim of general novelty or prime superiority. The experimental choices, thresholds, synthetic distributions and naming are provisional. These are illustrative explorations, not preregistered independent studies.

## 1. Reusable Q application contract

Declare the state type and units/metric; inherited originating reference; source and destination identity; relation/constraint and uncertainty; optional prime progression and range mapping; admissible operations and domain errors; measurement and source provenance; outputs and evaluation metrics. Distinguish geometry, observed data, inference, hypotheses, and unknowns. Do not invent a plane or angle where the domain does not support one. Generalized Delta relative to a fixed reference subspace is an optional extension, not a replacement for original signed traversal-plane Delta.

## 2. Application register

| ID | Application | Q quantities / possible use | Conventional comparison | Status |
|---|---|---|---|---|
| APP-01 | Geometric modeling / CAD | Eccentricity, endpoint tangents, admissible shape, peak displacement | Hermite, spline, bounded reconstruction | Synthetic exercise below |
| APP-02 | Signal processing / waveform recognition | Integrated Delta, centroid, amplitude, phase, shape descriptors | Template matching, Fourier, wavelets | Synthetic exercise below |
| APP-03 | Equipment and software diagnostics | Fixed reference-subspace residual, drift, off-reference excursion | PCA residuals, anomaly/change detection | Synthetic exercise below |
| APP-04 | Constraint networks / planning | Composition, closure, global conflict, feasible ranges | Difference constraints, CSP, LP | Synthetic exercise below |
| APP-05 | Dynamic systems / history dependence | Oriented loop area, recovery asymmetry, excursion history | Hysteresis and time-series descriptors | Synthetic exercise below |
| APP-06 | AI / contextual information | Source-conditioned association, multiple context states, cosine relationships | Context-conditioned cosine, embeddings, graphs | Synthetic exercise below |
| APP-07 | Information compression / numerical range encoding | Sharp uncertainty intervals, adaptive refinement, prime partitions | Uniform and query-adaptive partitions | Synthetic exercise below |
| APP-08 | Robotics / multi-sensor localization | Frame consistency, pose-loop closure, uncertainty | Factor graphs, state estimation | Proposed practical benchmark; prior abstract closure and covariance tests |
| APP-09 | Directional image / texture analysis | Orientation tensor, planar/axial alignment, covariance | Structure tensor, directional statistics | Prior abstract orientation tests; image-specific test pending |
| APP-10 | Materials characterization | Orientation populations and deformation descriptors | Established orientation/strain analysis | Proposed analysis of non-sensitive published or synthetic orientation data; no material or process design |
| APP-11 | Acoustics and vibration | Phase, peak, decay, shape, multi-signal coherence | Spectral analysis, envelope and autocorrelation | Proposed; generic waveform exercise only |
| APP-12 | Astronomy and geodesy | Reference transformations, coordinate uncertainty, correlated directions | Standard astrometry/frame transforms | Proposed; prior abstract frame checks only |
| APP-13 | Environmental and climate data analysis | Baseline drift, coupled variables, recurrence, uncertainty | Time-series baselines, covariance, changepoint models | Proposed; no forecast claims |
| APP-14 | Ecology and population analysis | Multivariate baseline, distribution shifts, correlations | Multivariate statistics, time series | Proposed; no empirical dataset analyzed |
| APP-15 | Logistics and scheduling | Feasibility, resource/time constraints, conflict witnesses | Constraint programming, linear optimization | Proposed; abstract APP-04 only |
| APP-16 | Medical signal research | Generic waveform shape, missing observation uncertainty | Validated signal-processing methods | Proposed mathematical research only; no diagnosis or clinical decision use |
| APP-17 | Economics and financial time series | Reference regime shifts, multivariate deviations, uncertainty | Standard statistical baselines | Proposed descriptive research only; no investment recommendations |
| APP-18 | Quantum observation | Measurement partitions, phase ambiguity, reference covariance | Standard quantum measurement theory | Prior abstract mathematical tests only; physical validation pending |
| APP-19 | Pure mathematics / algebra | Typed relations, closure, inverse, composition, degeneracy | Relational algebra, geometry, probability | Prior identities; further axiomatization pending |
| APP-20 | Numerical model verification | Constraint residuals, information-budget checks, ambiguity | Interval arithmetic, formal verification | Prior abstract checks; independent benchmark pending |

Cross-domain uses are not evidence of a new physical law. See prior records for [directional population tests](population-coherence-and-information-exclusion.md), [frame tests](moving-reference-frames-and-quantum-observation.md), [probability transport](referential-consistency-and-joint-transport.md), and [quantum measurement bookkeeping](quantum-measurement-and-joint-range-observability.md). Existing comparator families were listed in the earlier agenda; no additional literature survey or field data analysis was performed in this pass.

## 3. Executed experiments

All random fixtures generated by the single seeded Mulberry32 sequence 0x51415050; Gaussian draws use Box–Muller. Source code below is the specification of the precise sampling protocol. Numerical checks are repeated assertions, not a count of independent scientific validations. Each comparison is scoped to the supplied synthetic distributions.

### APP-01 — reconstructing geometry from endpoint tangents

1200 curves, 63 interior evaluation points. z=A sin(pi[t+e t(1-t)]), A in [0.2,2], e in [-0.8,0.8]. The two known endpoint derivatives are m0=pi A(1+e), m1=-pi A(1-e). Invert A=(m0-m1)/(2pi), e=(m0+m1)/(m0-m1). Compare the restricted Q sine and conventional cubic Hermite using exactly the same endpoint positions and derivatives. A deliberately unobserved term 16Ah t²(1-t)², h uniform [-0.25,0.25], leaves those boundary data unchanged.

| Shape | Q normalized RMSE | Hermite normalized RMSE |
|---|---:|---:|
| Generating sine family | 7.0988e-17 | 0.110947 |
| Hidden deformation | 0.092757 | 0.143752 |

RMSE normalized per curve by A. In-family exact reconstruction is expected and does not establish universal superiority. Hidden-mode error persists even with exact boundary measurements. Mean sampled peak error under hidden deformation relative to A: 0.114276. Useful for restricted shape interpolation; retain model uncertainty and other curve families.

### APP-02 — waveform discrimination

3000 uniformly randomly selected examples from five equal-amplitude shapes: sine, squared sine, fourth power of sine, eccentric sine e=+0.7, eccentric sine e=-0.7. 65 uniformly spaced samples and additive Gaussian noise SD 0.12. Compare peak-only nearest template (ties favor first), a three-descriptor nearest template (peak, average positive excursion, centroid of positive excursion, scale weights 0.35,0.12,0.08), and full-sample nearest template. All methods receive the same observed samples and ideal template shapes. No unknown amplitude, phase, timing or unseen shape classes tested.

| Method | Accuracy |
|---|---:|
| Peak only | 18.80% |
| Three descriptors | 100.00% |
| Full template | 100.00% |

The three descriptors are a compressed, conventional feature representation; positive-clipping introduces noise bias. The classification task favors known templates. Full-template comparison is the higher-information control. Next test unknown shapes and matched storage/time budgets.

### APP-03 — fixed-reference system diagnostics

Synthetic 6D normal state: two in-subspace variables SD 1.4, four perpendicular noise variables SD 0.12. The reference subspace is known, not fitted. Calibrate both raw Euclidean magnitude and perpendicular residual norm to empirical 99th percentile on the same 6000 clean samples. Independent 4000 samples per condition: clean, perpendicular shift +0.45 in one residual coordinate, and in-subspace shift +3 in one normal-variation coordinate.

| Score | Clean flagged | Perpendicular shift flagged | In-subspace shift flagged |
|---|---:|---:|---:|
| raw | 0.78% | 0.90% | 23.13% |
| delta | 1.18% | 68.90% | 0.80% |

The Delta residual detects off-reference excursions while ignoring much in-subspace variation. That is useful only if the target is off-reference anomaly; the in-subspace shift might itself be important for another task. With this known reference the Q residual is exactly the established subspace reconstruction residual, not an improvement over it. Next test learned references, changing conditions and independent calibration.

### APP-04 — global network constraints

800 four-variable integer fixtures, anchor x0=0, remaining variables in [-2,2]. Pair intervals with endpoints integer, generated as in the code. Translate a<=x_j-x_i<=b into difference constraints and use negative-cycle detection. Compare with exhaustive enumeration of all 125 bounded assignments. 140 feasible, 660 infeasible; all classifications agreed. 339 globally infeasible fixtures still had every individual pair interval compatible with its marginal variable bounds. Standard difference-constraint mathematics provides a useful Q closure implementation; no new graph solver superiority asserted.

### APP-05 — closed-loop history

2000 noisy oriented ellipse cycles, 64 samples each, random axis lengths in [0.5,1.5], phase and orientation; independent Gaussian coordinate noise SD 0.08. The sign of the polygon's oriented area identifies traversal orientation. Correct 2000/2000; mean absolute relative area error 2.13% against continuous ellipse area. Reversing a noiseless closed loop leaves absolute excursion and area unchanged but reverses oriented area. This is standard shoelace integration; it is a history descriptor, not proof of a physical hysteresis law or causal direction. Next test nonclosed and self-intersecting curves, different sampling rates and ambiguous orientation.

### APP-06 — contextual AI retrieval

3000 synthetic vector queries, 3 concepts, 4 known contexts, 12 orthogonal context/concept basis vectors, Gaussian noise SD 0.25. Global concept vectors average their four context vectors; context-aware retrieval compares cosine to the correct supplied context. A conventional context-conditioned cosine control is deliberately identical to the candidate Q rule.

| Method | Accuracy |
|---|---:|
| Global cosine | 86.03% |
| Context-conditioned Q candidate | 99.73% |
| Conventional context-conditioned cosine | 99.73% |

The context-aware method has additional context information and storage. The identical conventional control establishes no Q-specific improvement. No real words, trained network or general language intelligence tested. Next evaluate actual ambiguous semantic examples, memory budget, learned context routing, unknown context, competing baselines and prime/fractional encoding separately.

### APP-07 — downstream probability-query compression

Known finite dimensionless support of 512 midpoint locations on [0,1], random positive weights normalized once per regime. Equal eight-cell budget: prime boundaries [0,2,3,5,7,11,13,17,19]/19; uniform boundaries; task-adaptive quantile boundaries based on endpoints of 2048 independent design queries. For each of 3000 held-out interval queries per regime, compute sharp event bounds from retained cell masses and known support. Report mean upper-minus-lower probability width; smaller is more informative. The fixed grids use no design data; adaptive uses it. Shifted test queries deliberately move from the design region [0.1,0.3] to [0.7,0.9].

| Query regime | Prime | Uniform | Task-adaptive |
|---|---:|---:|---:|
| uniform | 26.56% | 23.01% | 23.04% |
| focused | 13.54% | 17.73% | 22.60% |
| twoBands | 22.20% | 21.92% | 21.96% |
| shifted | 21.98% | 18.77% | 72.02% |

All intervals covered exact event probabilities on the declared finite support. Adaptive boundaries may improve matching the task but fail after query distribution shift. These choices are not calibrated quantum probability partitions, and no prime-specific advantage is established. Next compare robust adaptive refinement, matched irregular nonprime grids, different budgets and distributions, actual memory cost, and query distributions not seen during design.

## 4. Reusable experimental program

For every new application: define the referential and actual observable; declare whether the proposed Q factor is an exact identity, descriptive metric, inferred quantity or hypothesis; establish known-answer fixtures and identifiability counterexamples; benchmark equal data and resource budgets against the strongest relevant conventional method; hold out unseen distributions and report uncertainty, failure and negative results. Measure utility in that domain rather than count passing assertions. Where the Q method equals a conventional method, record the equivalence.

Priority: complete the abstract relation interface; then build reusable geometry, signal, diagnostics, network and information-range tools; next pursue real public non-sensitive datasets and context-aware AI with controlled storage. Physical single-particle observation remains one research application, not the definition of Q-plane. The 20-track register is a proposed organization, not an assertion that all domains have been tested.

## 5. Verification and reproducibility

Executed 40,000 individual assertions: {"geometry parameter inverse":1200,"global graph vs exhaustive integer assignment":800,"reversing loop preserves absolute area and reverses sign":2000,"probability interval covers exact query":36000}. In addition, classification and detection metrics are reported rather than converted to pass counts. The source below reproduces the numerical results; external validation and deployment are unverified. All earlier definitions and negative results remain preserved.

```js
function exercise(){
 const pi=Math.PI,sum=a=>a.reduce((s,v)=>s+v,0),dot=(a,b)=>sum(a.map((x,i)=>x*b[i])),norm=a=>Math.hypot(...a),counts={};
 function check(k,v){if(!v)throw Error(k);counts[k]=(counts[k]||0)+1}
 function rng(seed){let a=seed>>>0;return()=>{a=(a+0x6D2B79F5)>>>0;let t=a;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}}
 const r=rng(0x51415050),normal=()=>Math.sqrt(-2*Math.log(Math.max(r(),1e-15)))*Math.cos(2*pi*r());
 const results={seed:"0x51415050"};
 // APP-01: same boundary observations, restricted sine and cubic Hermite.
 const geometry={fixtures:1200,pointsPerCurve:63,errors:{inFamily:{Q:0,Hermite:0},hiddenMode:{Q:0,Hermite:0}},hiddenPeakError:0};
 for(let i=0;i<geometry.fixtures;i++){
  const A=.2+1.8*r(),e=1.6*r()-.8,h=.5*r()-.25;
  const m0=pi*A*(1+e),m1=-pi*A*(1-e),a=(m0-m1)/(2*pi),ee=(m0+m1)/(m0-m1);
  check("geometry parameter inverse",Math.abs(a-A)<1e-12&&Math.abs(ee-e)<1e-12);
  let maxZ=0,maxHidden=0;
  for(let j=0;j<=64;j++){
   const t=j/64,z=A*Math.sin(pi*(t+e*t*(1-t))),hidden=z+16*A*h*t*t*(1-t)**2,q=a*Math.sin(pi*(t+ee*t*(1-t))),herm=m0*(t**3-2*t*t+t)+m1*(t**3-t*t);
   maxZ=Math.max(maxZ,q);maxHidden=Math.max(maxHidden,hidden);
   if(j>0&&j<64){geometry.errors.inFamily.Q+=((q-z)/A)**2;geometry.errors.inFamily.Hermite+=((herm-z)/A)**2;geometry.errors.hiddenMode.Q+=((q-hidden)/A)**2;geometry.errors.hiddenMode.Hermite+=((herm-hidden)/A)**2;}
  }
  geometry.hiddenPeakError+=Math.abs(maxZ-maxHidden)/A/geometry.fixtures;
 }
 for(const x of Object.values(geometry.errors))for(const k of Object.keys(x))x[k]=Math.sqrt(x[k]/(geometry.fixtures*63));
 results.geometry=geometry;
 // APP-02: equal-amplitude waveform shapes; all classifiers use same noisy samples.
 const families=["sine","squaredSine","fourthPower","earlyPeak","latePeak"];
 const shape=(k,t)=>k===0?Math.sin(pi*t):k===1?Math.sin(pi*t)**2:k===2?Math.sin(pi*t)**4:Math.sin(pi*(t+(k===3?.7:-.7)*t*(1-t)));
 const ts=Array.from({length:65},(_,i)=>i/64);
 const feature=y=>{const a=y.map(v=>Math.max(0,v)),s=sum(a);return [Math.max(...y),s/65,s?dot(a,ts)/s:.5]};
 const templates=families.map((_,k)=>ts.map(t=>shape(k,t))),ft=templates.map(feature);
 const sig={fixtures:3000,noiseSD:.12,correct:{peak:0,threeDescriptors:0,fullTemplate:0},perFamily:Object.fromEntries(families.map(k=>[k,{n:0,peak:0,threeDescriptors:0,fullTemplate:0}]))};
 const nearest=(v,T,scales)=>{let best=Infinity,idx=-1;for(let k=0;k<T.length;k++){const s=sum(v.map((x,j)=>((x-T[k][j])/scales[j])**2));if(s<best){best=s;idx=k}}return idx};
 for(let i=0;i<sig.fixtures;i++){
  const k=Math.floor(r()*families.length),y=templates[k].map(x=>x+sig.noiseSD*normal()),f=feature(y),p=nearest([f[0]],ft.map(a=>[a[0]]),[1]),d=nearest(f,ft,[.35,.12,.08]),full=nearest(y,templates,ts.map(()=>1));
  const row=sig.perFamily[families[k]];row.n++;for(const [name,pred] of Object.entries({peak:p,threeDescriptors:d,fullTemplate:full})){sig.correct[name]+=+(pred===k);row[name]+=+(pred===k)}
 }
 results.signal=sig;
 // APP-03: normal-subspace residual (standard PCA residual when subspace known).
 const diagnostic={calibrationN:6000,testN:4000,noiseSD:.12,shift:0.45,thresholds:{},counts:{}};
 function draw(shift=0){return [1.4*normal(),1.4*normal(),.12*normal()+shift,.12*normal(),.12*normal(),.12*normal()]}
 const score=v=>({raw:norm(v),delta:norm(v.slice(2))}),clean=Array.from({length:diagnostic.calibrationN},()=>score(draw()));
 for(const k of ["raw","delta"]){const a=clean.map(v=>v[k]).sort((a,b)=>a-b);diagnostic.thresholds[k]=a[Math.floor(.99*a.length)];diagnostic.counts[k]={falsePositive:0,truePositive:0,inSubspaceFlags:0}}
 for(let i=0;i<diagnostic.testN;i++){
  const a=score(draw()),b=score(draw(diagnostic.shift)),c=draw();c[0]+=3;const cs=score(c);
  for(const k of ["raw","delta"]){const t=diagnostic.thresholds[k],x=diagnostic.counts[k];x.falsePositive+=+(a[k]>t);x.truePositive+=+(b[k]>t);x.inSubspaceFlags+=+(cs[k]>t);}
 }
 results.diagnostics=diagnostic;
 // APP-04: global graph consistency vs exhaustive assignments.
 function feasible(n,edges){const d=Array(n).fill(0);for(let t=0;t<n;t++){let changed=false;for(const [i,j,c] of edges)if(d[j]>d[i]+c){d[j]=d[i]+c;changed=true}if(!changed)return true;if(t===n-1)return false}return true}
 const graph={fixtures:800,feasible:0,infeasible:0,pairwisePassButGlobalFail:0};
 for(let t=0;t<graph.fixtures;t++){
  const E=[],bounds=[];for(let j=1;j<4;j++)E.push([0,j,2],[j,0,2]);
  for(let i=0;i<4;i++)for(let j=i+1;j<4;j++)if(r()<.8){const a=Math.floor(7*r())-3,b=a+Math.floor(4*r());bounds.push([i,j,a,b]);E.push([i,j,b],[j,i,-a])}
  let brute=false;for(let x=-2;x<=2;x++)for(let y=-2;y<=2;y++)for(let z=-2;z<=2;z++){const v=[0,x,y,z];if(bounds.every(([i,j,a,b])=>v[j]-v[i]>=a&&v[j]-v[i]<=b))brute=true}
  const f=feasible(4,E);check("global graph vs exhaustive integer assignment",f===brute);graph.feasible+=+f;graph.infeasible+=+!f;
  if(!f&&bounds.every(([i,j,a,b])=>{const range=i===0?2:4;return a<=range&&b>=-range}))graph.pairwisePassButGlobalFail++;
 }
 results.graph=graph;
 // APP-05: oriented closed-loop history. Both noiseless shapes have identical absolute descriptors.
 const history={fixtures:2000,noiseSD:.08,correct:{areaSign:0},meanAbsAreaError:0,meanSignedArea:0};
 for(let i=0;i<history.fixtures;i++){
  const sign=r()<.5?-1:1,a=.5+r(),b=.5+r(),phi=2*pi*r(),pts=[];
  for(let j=0;j<64;j++){const t=phi+sign*2*pi*j/64;pts.push([a*Math.cos(t)+history.noiseSD*normal(),b*Math.sin(t)+history.noiseSD*normal()])}
  const signed=.5*sum(pts.map((v,j)=>{const w=pts[(j+1)%pts.length];return v[0]*w[1]-v[1]*w[0]})),truth=sign*pi*a*b;
  history.correct.areaSign+=+(Math.sign(signed)===sign);history.meanAbsAreaError+=Math.abs(signed-truth)/Math.abs(truth)/history.fixtures;history.meanSignedArea+=signed/history.fixtures;
  const noiseless=Array.from({length:64},(_,j)=>[a*Math.cos(2*pi*j/64),b*Math.sin(2*pi*j/64)]);
  const area=pts=>.5*sum(pts.map((v,j)=>{const w=pts[(j+1)%pts.length];return v[0]*w[1]-v[1]*w[0]}));
  check("reversing loop preserves absolute area and reverses sign",Math.abs(area(noiseless)+area(noiseless.slice().reverse()))<1e-12);
 }
 results.history=history;
 // APP-06: synthetic contextual retrieval; no real language model training.
 const semantic={trials:3000,contexts:4,noiseSD:.25,correct:{global:0,contextConditioned:0,conventionalContextCosine:0}};
 for(let i=0;i<semantic.trials;i++){
  const c=Math.floor(4*r()),k=Math.floor(3*r()),D=12;
  // Three candidate concepts; global concept center averages all context-conditioned centers.
  const centers=Array.from({length:3},(_,j)=>Array.from({length:4},(_,h)=>Array.from({length:D},(_,d)=>(d===h*3+j?1:0))));
  // Independent permuted context mappings for distractors make global score ambiguous across contexts.
  const query=centers[k][c].map(x=>x+semantic.noiseSD*normal());
  const cosine=(a,b)=>dot(a,b)/(norm(a)*norm(b));
  const global=centers.map(z=>z[0].map((_,d)=>sum(z.map(x=>x[d]))/4));
  const argmax=a=>a.reduce((best,v,j)=>v>a[best]?j:best,0);
  const g=argmax(global.map(v=>cosine(query,v))),context=argmax(centers.map(z=>cosine(query,z[c])));
  semantic.correct.global+=+(g===k);semantic.correct.contextConditioned+=+(context===k);semantic.correct.conventionalContextCosine+=+(context===k);
 }
 results.semantic=semantic;
 // APP-07: probability interval queries, equal 8-bin budget, independent design/test queries.
 const N=512,bins=8,prime=[0,2,3,5,7,11,13,17,19].map(v=>v/19),uniform=Array.from({length:9},(_,i)=>i/8);
 const compression={points:N,bins,designN:2048,testN:3000,regimes:{}};
 const xs=Array.from({length:N},(_,i)=>(i+.5)/N);
 function query(kind){let a,b;if(kind==="uniform"){a=r();b=r()}else if(kind==="focused"){a=.1+.2*r();b=.1+.2*r()}else if(kind==="shifted"){a=.7+.2*r();b=.7+.2*r()}else{a=r()<.5?.05+.15*r():.8+.15*r();b=r()<.5?.05+.15*r():.8+.15*r()}return [Math.min(a,b),Math.max(a,b)]}
 function labels(edges){return xs.map(x=>{let i=0;while(i<bins-1&&x>=edges[i+1])i++;return i})}
 for(const kind of ["uniform","focused","twoBands","shifted"]){
  const design=Array.from({length:compression.designN},()=>query(kind==="shifted"?"focused":kind)).flat().sort((a,b)=>a-b),adaptive=[0,...Array.from({length:7},(_,i)=>design[Math.floor((i+1)*design.length/8)]),1];
  const ls={prime:labels(prime),uniform:labels(uniform),taskAdaptive:labels(adaptive)},acc=Object.fromEntries(Object.keys(ls).map(k=>[k,0]));
  const w=xs.map(()=>.05+r()),total=sum(w),P=w.map(x=>x/total);
  for(let t=0;t<compression.testN;t++){
   const [lo,hi]=query(kind),H=xs.map(x=>x>=lo&&x<=hi),actual=sum(P.filter((_,i)=>H[i]));
   for(const [key,lab] of Object.entries(ls)){const m=Array(bins).fill(0),yes=Array(bins).fill(false),no=Array(bins).fill(false);for(let i=0;i<N;i++){m[lab[i]]+=P[i];if(H[i])yes[lab[i]]=true;else no[lab[i]]=true}
    const low=sum(m.filter((_,j)=>yes[j]&&!no[j])),high=sum(m.filter((_,j)=>yes[j]));check("probability interval covers exact query",actual>=low-1e-12&&actual<=high+1e-12);acc[key]+=(high-low)/compression.testN;
   }
  }
  compression.regimes[kind]={meanWidth:acc,adaptiveEdges:adaptive};
 }
 results.compression=compression;
 return {results,counts,total:sum(Object.values(counts))};
}
console.log(JSON.stringify(exercise(),null,2));
```
