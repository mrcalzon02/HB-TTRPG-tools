# Q08 — prime probability and exclusion: matched spacing, task design, robustness

Research continuation, 2026-12-06 Alaska. Base revision 59234694c504a43c1b7e5cfc57ed294c065de9d4. [Comparative register](comparative-mathematics-research-register.md) · [Prime-regulated measurements](prime-directional-measurement-ranges.md) · [Joint-range observability](quantum-measurement-and-joint-range-observability.md) · [Q03 reconciliation](comparative-q03-fractional-reconciliation.md).

Status: exact abstract finite-support probability bounds, a standard partition-optimization dynamic program, and a controlled synthetic comparative exercise. No physical falloff law, quantum probability replacement, particle interaction calculation, radiological apparatus or empirical physical validation. Preserve the original Q geometry, attachment identity, branch, signed Delta, and source provenance. The prior candidate prime mapping and this benchmark's finite representation are research conventions, not an adopted universal law.

## 1. Mathematical objective

For a known finite ordered support and a partition B_i with exact masses m_i but otherwise unrestricted unknown within-cell allocation, the sharp lower probability of event H is sum of m_i for B_i wholly contained in H; the sharp upper is sum of m_i for B_i intersecting H. Their difference W(H) is the mass of cells containing both allowed and disallowed outcomes. These are ordinary lower/upper probabilities and reproduce the prior Q exclusion identities. Distinguish this ambiguity width from the physical magnitude of a response, a confidence interval, a distribution's entropy, and the nested tail mass itself. No probability measure follows from primes alone.

For support locations indexed 0..L-1 with cut k between k-1 and k, event H_k=[0,k) is a cumulative event, equivalent in width to its complementary tail. If k is an existing partition boundary, W=0. Otherwise W is exactly the mass of the unique cell containing the cut strictly inside. For cells [a,b), a<k<b contributes M(a,b)=sum_(i=a)^(b-1) P_i. Given a random fine probability measure P and query cut K, expected width is

    E W = sum_cells E[M(a,b) * 1{a<K<b}].

When the random measure and query are independently drawn, each term equals E[M(a,b)] * Pr(a<K<b). If they are dependent, use the joint expectation instead; multiplying marginals can give the wrong cost. A weighted mixture of regime-specific independent models gives the average of their individual costs, not necessarily a product of pooled marginals.

Uniform mass P_i=1/L and uniformly sampled interior cuts 1..L-1 yield

    E W = sum_i w_i(w_i-1)/(L(L-1)),

where w_i is the integer cell width. This follows because there are w_i-1 cuts strictly inside a cell. For fixed count and total width the expression is minimized by equal widths when divisible, otherwise widths differing by at most one (moving a tick from a width at least two greater to the smaller decreases the squared-width sum). Any permutation of the widths has the same expected width under this uniform model. Thus primes cannot give an advantage on this specific uniform query objective merely by reordering the same widths.

## 2. Design an optimal partition for a declared query objective

For additive cell cost c(a,b) as above, let D(k,b) be the smallest training-estimated cost of covering indices [0,b) with k positive-width cells. Then

    D(0,0)=0; other D(0,b)=infinity
    D(k,b)=min_(k-1<=a<b)[D(k-1,a)+c(a,b)].

Backtracking recovers boundaries. This is conventional dynamic programming, with O(K L²) time for precomputed or constant-cost cell evaluation. In the supplied implementation a fixed small number of regimes is averaged in each evaluation; the search is exact for the chosen tick grid and training objective, not for arbitrary real partitions or unknown test distributions. Fit on design data only. The learned grid changes what would be measured/retained; this is a simulated representation-design comparison with independently available fine data, not a method to recover fine data from already coarsened measurements. No global optimality claim for interval queries or future distribution shift.

## 3. Controlled benchmark

Fixed support L=256, one midpoint per tick on normalized scalar domain [0,1]. Coordinate may represent equal-solid-angle cap coordinate U=(1-cos(theta))/2 on the unit direction sphere, but the benchmark is an abstract scalar marginal; it neither resolves azimuth nor models an actual particle. Weights are integer counts summing to 4096, giving exact normalized masses. Zero-width events explicitly handled; cells half-open on integer indices. Eight positive-width source cells for every method.

Candidate stereographic prime grid U=p²/(p²+7²) for seven primes 2,3,5,7,11,13,17, rounded to tick boundaries: [0,19,40,86,128,182,198,219,256]. Equal solid-angle grid (uniform ticks): [0,32,64,96,128,160,192,224,256]. Equal polar-angle grid: [0,10,37,79,128,177,219,246,256]. A doubled composite label grid (labels 2p, reference 14) is exactly identical after normalization and rounding, proving that primality of labels is not required to produce this geometry.

Matched irregular controls: 32 fixed independently shuffled permutations of the prime cell-width multiset [19,21,46,42,54,16,21,37], seed 0x51474150; do not choose a best shuffle using test data. Report means, ranges and number outperforming the original prime order. Fixed adaptive alternatives: independent design data of 256 fine distributions and 4096 query cuts per regime; dynamic program minimizes estimated expected cumulative ambiguity. Task-designed uses matched training except the high/shifted test uses the low-trained design; robust-designed uses equal-weight average costs of all five training regimes (including high, so not a blind shift comparison).

| Design training | Chosen tick boundaries | Training expected tail width |
|---|---|---:|
| uniform | 0, 32, 63, 94, 124, 158, 193, 226, 256 | 12.077% |
| low | 0, 26, 36, 43, 49, 55, 63, 78, 256 | 9.514% |
| central | 0, 100, 112, 120, 127, 134, 142, 155, 256 | 9.751% |
| bimodal | 0, 45, 60, 75, 171, 189, 201, 214, 256 | 11.263% |
| high | 0, 178, 192, 200, 208, 215, 222, 232, 256 | 9.499% |
| robust five-regime mixture | 0, 40, 60, 118, 138, 192, 208, 222, 256 | 20.755% |

Uniform case exact expected tail widths (all 255 cuts, not sampled estimates): prime 14.412%, equal solid angle 12.157%, equal polar angle 14.908%. All shuffled width orders have exactly the same uniform objective as prime.

Five test regimes, 1000 independent fixtures each, seed 0x51503038. Uniform has equal mass at each tick and uniform cuts. Low, central, high use positive-background Gaussian-shaped weights with randomly perturbed center around 0.18, 0.5, 0.82, respectively, random width 0.045–0.12 and amplitude 0.8–2.8. Bimodal centers are around 0.22 and 0.78 with separate amplitudes. Fine probabilities quantized to TOTAL integer counts by largest-remainder allocation. Independently draw cut queries from a clipped rounded Gaussian with SD 0.065 in normalized coordinate around corresponding centers; bimodal query center chosen with equal probability. Each fixture uses one cumulative cut and an interval with endpoints at that cut and a second independent cut. Fine truth is used only to score the retained representation. The same distributions and cuts are used across all compared methods per test fixture. The design and test RNG sequences are separate. Report nominal exact-event fraction, interval width and midpoint absolute error; midpoint is an illustrative point estimate, not a calibrated posterior. No confidence intervals or significance tests; these are deliberately selected abstract regimes.

Representation budget: seven interior boundaries each representable in 8 bits, seven retained count values each in 13 bits, eighth derived from TOTAL. A fixed-format theoretical payload of 147 bits (56 boundary + 91 count) per representation, excluding common support definition, frame metadata, schema, coding overhead and learning cost. If dictionaries are shared, boundary cost can be amortized equally. No actual RAM, disk or runtime benchmarking. All grids have identical nominal payload and observation access; fixed versus trained design costs differ.

## 4. Held-out results

Mean remaining probability width, lower is more informative. Cumulative (tail) and general interval queries are separate objectives; only cumulative width is optimized in training.

| Test distribution | Method | Cumulative width | Interval width | Cumulative midpoint MAE | Interval midpoint MAE | Cumulative exact | Interval exact |
|---|---|---:|---:|---:|---:|---:|---:|
| uniform | prime | 14.038% | 25.971% | 3.333% | 4.423% | 3.400% | 1.100% |
| uniform | uniformSolidAngle | 12.138% | 22.850% | 2.939% | 3.824% | 2.900% | 0.700% |
| uniform | uniformPolarAngle | 14.905% | 27.124% | 3.540% | 4.580% | 2.700% | 0.900% |
| uniform | taskDesigned | 12.195% | 22.922% | 2.967% | 3.840% | 2.700% | 0.700% |
| uniform | robustDesigned | 15.325% | 27.603% | 3.752% | 4.880% | 3.400% | 0.700% |
| uniform | shuffledGapMean | 14.438% | 26.519% | 3.524% | 4.692% | 2.806% | 0.788% |
| low | prime | 34.951% | 50.908% | 8.432% | 11.062% | 2.600% | 1.400% |
| low | uniformSolidAngle | 32.620% | 47.098% | 7.806% | 9.629% | 3.400% | 1.500% |
| low | uniformPolarAngle | 36.796% | 52.184% | 8.906% | 11.337% | 3.400% | 1.400% |
| low | taskDesigned | 9.843% | 18.342% | 2.233% | 3.387% | 10.700% | 2.500% |
| low | robustDesigned | 27.649% | 45.239% | 6.831% | 9.015% | 3.200% | 1.500% |
| low | shuffledGapMean | 32.921% | 47.885% | 7.939% | 10.017% | 3.488% | 1.459% |
| central | prime | 38.089% | 57.072% | 9.396% | 11.960% | 1.800% | 1.300% |
| central | uniformSolidAngle | 30.803% | 46.967% | 7.776% | 9.501% | 2.700% | 1.400% |
| central | uniformPolarAngle | 38.661% | 57.797% | 9.515% | 12.189% | 1.900% | 1.300% |
| central | taskDesigned | 9.889% | 18.537% | 2.434% | 3.418% | 11.300% | 2.500% |
| central | robustDesigned | 26.907% | 45.199% | 6.236% | 8.831% | 3.300% | 1.300% |
| central | shuffledGapMean | 38.680% | 52.253% | 9.530% | 11.627% | 2.528% | 1.325% |
| bimodal | prime | 19.995% | 33.590% | 4.754% | 6.445% | 4.200% | 0.700% |
| bimodal | uniformSolidAngle | 19.250% | 33.517% | 4.635% | 6.449% | 2.900% | 0.600% |
| bimodal | uniformPolarAngle | 25.600% | 41.573% | 6.053% | 8.005% | 2.400% | 0.700% |
| bimodal | taskDesigned | 11.491% | 21.662% | 2.955% | 4.093% | 7.000% | 0.800% |
| bimodal | robustDesigned | 15.356% | 27.577% | 3.604% | 5.071% | 4.100% | 0.700% |
| bimodal | shuffledGapMean | 20.154% | 34.737% | 4.810% | 6.595% | 3.647% | 0.675% |
| high / shifted | prime | 24.395% | 39.215% | 5.747% | 7.605% | 3.700% | 2.200% |
| high / shifted | uniformSolidAngle | 33.371% | 46.537% | 8.242% | 9.689% | 3.300% | 2.100% |
| high / shifted | uniformPolarAngle | 38.055% | 51.797% | 9.132% | 11.002% | 2.200% | 2.100% |
| high / shifted | taskDesigned | 91.740% | 89.822% | 19.023% | 25.441% | 0.000% | 2.100% |
| high / shifted | robustDesigned | 19.838% | 33.877% | 4.852% | 6.314% | 6.200% | 2.400% |
| high / shifted | shuffledGapMean | 37.212% | 50.859% | 9.006% | 10.995% | 3.019% | 2.172% |

| Test distribution | Shuffles better than prime (tail) | Shuffles better than prime (interval) | Shuffled mean tail width range |
|---|---:|---:|---:|
| uniform | 0/32 | 1/32 | 14.150% to 14.682% |
| low | 20/32 | 21/32 | 22.837% to 54.263% |
| central | 10/32 | 27/32 | 20.598% to 53.585% |
| bimodal | 15/32 | 11/32 | 13.185% to 24.189% |
| high | 1/32 | 1/32 | 21.914% to 56.556% |

All interval bounds contained the exact finite-support event masses by integer arithmetic. The sharpness result was independently verified for 540 small-support integer allocation/event combinations by enumerating all within-cell allocations. Bounds are sharp for individual events under unrestricted allocation, not necessarily jointly attainable across multiple events. For a continuous measure or unknown support, certified intersection/inclusion and boundary handling are needed; a grid sample is not a proof of continuous support coverage.

The comparisons distinguish primality from spacing. The composite grid has exactly the same outputs as prime by construction, and shuffled controls isolate width-order effects. The designed partitions may do better where training matches the query objective, but the low-trained design tested on high-centered queries measures a deliberate mismatch. Robust design is trained on broader conditions and thus has additional design information. These experiments establish no exclusive prime advantage. They are not evidence that all possible prime representations are ineffective.

## 5. Q08 recommendation

Retain the prime progression as a declared range option and structural label convention, with actual geometry, measurement basis, joint distributions and uncertainty stored independently. Add an explicit measurement-objective score (mean admissibility width under a declared query distribution) and record the cost of representing additional boundaries. Where data collection allows design, compare uniform, prime, matched irregular and objective-designed grids. Do not interpret learned boundary optimization as a law of nature. For incomplete observations, preserve lower/upper bounds and joint transfer constraints instead of inventing within-range distributions. The original prime-range requirement is preserved; changing defaults requires owner review.

Next Q09: distributed referentials, comparison with standard joint statistics and random fields, emphasizing higher-order ambiguity, conditional calibration and independent test data. No physical model is part of this comparison.

## 6. Verification and reproduction

745,918 repeated numerical/exact assertions passed. Counts: {"scaled composite boundaries identical":1,"partition exhaustive positive cells":35,"shuffled width multiset identical":32,"uniform tail objective invariant under width permutations":32,"balanced grid no worse for uniform objective":32,"fine count normalization":5024,"optimized partition valid":6,"dynamic programming objective reproduced":6,"trained optimum no worse than fixed grid in training objective":210,"enumerated sharp bounds attain extrema":540,"integer mass retained exactly":370000,"sharp finite-support bounds contain actual event":370000}. Most checks are repeated integer coverage or mass conservation checks, not independent scientific experiments. Tests executed in-session. Independent standalone execution, actual runtime/storage and live website deployment not yet verified. The support, distributions, grid, training objectives, budgets and comparison rules were provisional research choices.

```js
function exercise(){
 const L=256,TOTAL=4096,K=8,Ntrain=256,Qtrain=4096,Ntest=1000,SHUFFLES=32,counts={};
 function check(k,v){if(!v)throw Error(k);counts[k]=(counts[k]||0)+1}
 function rng(seed){let a=seed>>>0;return()=>{a=(a+0x6D2B79F5)>>>0;let t=a;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>14),t|61);return((t^(t>>>14))>>>0)/4294967296}}
 const random=rng(0x51503038),shuffleRandom=rng(0x51474150),sum=a=>a.reduce((s,x)=>s+x,0),normal=r=>Math.sqrt(-2*Math.log(Math.max(r(),1e-15)))*Math.cos(2*Math.PI*r()),clamp=(x,a,b)=>Math.max(a,Math.min(b,x)),prefix=a=>{const p=[0];for(const x of a)p.push(p[p.length-1]+x);return p},cells=E=>E.slice(0,-1).map((v,i)=>[v,E[i+1]]),valid=E=>E.length===K+1&&E[0]===0&&E[K]===L&&E.every((v,i)=>Number.isInteger(v)&&(i===0||v>E[i-1]));
 const primes=[2,3,5,7,11,13,17],p0=7,prime=[0,...primes.map(p=>Math.round(L*p*p/(p*p+p0*p0))),L],uniform=Array.from({length:K+1},(_,i)=>L*i/K),angle=Array.from({length:K+1},(_,i)=>Math.round(L*Math.sin(Math.PI*i/(2*K))**2)),widths=cells(prime).map(([a,b])=>b-a);
 const shuffled=Array.from({length:SHUFFLES},()=>{const w=widths.slice();for(let j=w.length-1;j>0;j--){const k=Math.floor(shuffleRandom()*(j+1));[w[j],w[k]]=[w[k],w[j]]}return prefix(w)});
 const composite=[0,...primes.map(p=>Math.round(L*(2*p)**2/((2*p)**2+(2*p0)**2))),L];
 check("scaled composite boundaries identical",composite.every((x,i)=>x===prime[i]));
 for(const E of [prime,uniform,angle,...shuffled])check("partition exhaustive positive cells",valid(E));
 for(const E of shuffled)check("shuffled width multiset identical",cells(E).map(([a,b])=>b-a).sort((a,b)=>a-b).join()===widths.slice().sort((a,b)=>a-b).join());
 const exactUniformWidth=E=>sum(cells(E).map(([a,b])=>(b-a)*(b-a-1)))/(L*(L-1));
 for(const E of shuffled){check("uniform tail objective invariant under width permutations",Math.abs(exactUniformWidth(E)-exactUniformWidth(prime))<1e-14);check("balanced grid no worse for uniform objective",exactUniformWidth(uniform)<=exactUniformWidth(E)+1e-14)}
 const regimes=["uniform","low","central","bimodal","high"];
 function mass(kind,r){
  if(kind==="uniform")return Array(L).fill(TOTAL/L);
  const centers=kind==="bimodal"?[.22+.035*normal(r),.78+.035*normal(r)]:[(kind==="low"?.18:kind==="high"?.82:.5)+.045*normal(r)];
  const s=.045+.075*r(),strengths=centers.map(()=>.8+2*r()),w=Array.from({length:L},(_,i)=>.12+sum(centers.map((c,j)=>strengths[j]*Math.exp(-.5*(((i+.5)/L-c)/s)**2))));
  const total=sum(w),raw=w.map(x=>x*TOTAL/total),a=raw.map(Math.floor),order=raw.map((x,i)=>({i,f:x-a[i]})).sort((a,b)=>b.f-a.f||a.i-b.i);
  for(let j=0;j<TOTAL-sum(a);){ // Compute remaining once below; loop replaced by explicit deterministic allocation.
   break;
  }
  const remainder=TOTAL-sum(a);for(let j=0;j<remainder;j++)a[order[j].i]++;
  check("fine count normalization",sum(a)===TOTAL&&a.every(x=>x>=0));return a;
 }
 function cut(kind,r){
  if(kind==="uniform")return 1+Math.floor((L-1)*r());
  const c=kind==="low"?.18:kind==="high"?.82:kind==="central"?.5:r()<.5?.22:.78;
  return clamp(Math.round(L*(c+.065*normal(r))),1,L-1);
 }
 const training={};
 for(const kind of regimes){
  const r=rng((0x51414400+regimes.indexOf(kind))>>>0),m=Array(L).fill(0),f=Array(L).fill(0);
  for(let t=0;t<Ntrain;t++){const a=mass(kind,r);for(let i=0;i<L;i++)m[i]+=a[i]/(TOTAL*Ntrain)}
  for(let t=0;t<Qtrain;t++)f[cut(kind,r)]++;
  training[kind]={mass:prefix(m),cuts:prefix(f.map(x=>x/Qtrain))};
 }
 function cost(a,b,groups){return sum(groups.map(g=>{const {mass:m,cuts:c}=training[g];return (m[b]-m[a])*(c[b]-c[a+1])}))/groups.length}
 function optimize(groups){
  const D=Array.from({length:K+1},()=>Array(L+1).fill(Infinity)),P=Array.from({length:K+1},()=>Array(L+1).fill(-1));D[0][0]=0;
  for(let k=1;k<=K;k++)for(let b=k;b<=L;b++)for(let a=k-1;a<b;a++){const v=D[k-1][a]+cost(a,b,groups);if(v<D[k][b]){D[k][b]=v;P[k][b]=a}}
  let b=L;const E=[L];for(let k=K;k>0;k--){b=P[k][b];E.push(b)}E.reverse();check("optimized partition valid",valid(E));
  const score=sum(cells(E).map(([a,b])=>cost(a,b,groups)));check("dynamic programming objective reproduced",Math.abs(score-D[K][L])<1e-12);
  for(const A of [prime,uniform,angle,...shuffled])check("trained optimum no worse than fixed grid in training objective",score<=sum(cells(A).map(([a,b])=>cost(a,b,groups)))+1e-12);
  return {edges:E,trainingObjective:score};
 }
 const designs=Object.fromEntries(regimes.map(k=>[k,optimize([k])])),robust=optimize(regimes);
 function bounds(E,m,a,b){let lo=0,hi=0;for(let i=0;i<K;i++){if(E[i]>=a&&E[i+1]<=b)lo+=m[i];if(Math.min(E[i+1],b)>Math.max(E[i],a))hi+=m[i]}return [lo,hi]}
 function metric(E,pr,a,b){const m=cells(E).map(([x,y])=>pr[y]-pr[x]),[lo,hi]=bounds(E,m,a,b),truth=pr[b]-pr[a];check("integer mass retained exactly",sum(m)===TOTAL);check("sharp finite-support bounds contain actual event",lo<=truth&&truth<=hi&&lo>=0&&hi<=TOTAL);return [(hi-lo)/TOTAL,Math.abs((lo+hi)/2-truth)/TOTAL,+(lo===hi)]}
 // Explicit small-support exhaustive allocation check, with known allowed bins and all integer masses.
 let sharpFixtures=0;
 for(let m0=0;m0<=5;m0++)for(let m1=0;m1<=5;m1++)for(let a=0;a<=4;a++)for(let b=a;b<=4;b++){
  let actualLo=Infinity,actualHi=-Infinity;
  for(let x=0;x<=m0;x++)for(let y=0;y<=m1;y++){const p=[x,m0-x,y,m1-y],t=sum(p.slice(a,b));actualLo=Math.min(actualLo,t);actualHi=Math.max(actualHi,t)}
  let lo=0,hi=0;for(const [i,m] of [[0,m0],[1,m1]]){const x=2*i,y=x+2;if(a<=x&&y<=b)lo+=m;if(Math.min(y,b)>Math.max(x,a))hi+=m}
  check("enumerated sharp bounds attain extrema",lo===actualLo&&hi===actualHi);sharpFixtures++;
 }
 const summary={};
 for(const kind of regimes){
  const active=kind==="high"?designs.low.edges:designs[kind].edges,books={prime,uniformSolidAngle:uniform,uniformPolarAngle:angle,taskDesigned:active,robustDesigned:robust.edges},all={...books,...Object.fromEntries(shuffled.map((E,i)=>["shuffle"+i,E]))},acc=Object.fromEntries(Object.keys(all).map(k=>[k,{tailWidth:0,intervalWidth:0,tailMidpointMAE:0,intervalMidpointMAE:0,tailExact:0,intervalExact:0}]));
  for(let t=0;t<Ntest;t++){
   const p=prefix(mass(kind,random)),k=cut(kind,random),j=cut(kind,random),a=Math.min(k,j),b=Math.max(k,j);
   for(const [name,E] of Object.entries(all)){
    const tail=metric(E,p,0,k),interval=metric(E,p,a,b),s=acc[name];
    s.tailWidth+=tail[0]/Ntest;s.tailMidpointMAE+=tail[1]/Ntest;s.tailExact+=tail[2]/Ntest;
    s.intervalWidth+=interval[0]/Ntest;s.intervalMidpointMAE+=interval[1]/Ntest;s.intervalExact+=interval[2]/Ntest;
   }
  }
  const variants=Object.entries(acc).filter(([k])=>k.startsWith("shuffle")).map(([,v])=>v),avg=Object.fromEntries(Object.keys(variants[0]).map(k=>[k,sum(variants.map(v=>v[k]))/variants.length])),out=Object.fromEntries(Object.keys(books).map(k=>[k,acc[k]]));out.shuffledGapMean=avg;
  summary[kind]={methods:out,shufflesBetterTail:variants.filter(v=>v.tailWidth<acc.prime.tailWidth-1e-12).length,shufflesBetterInterval:variants.filter(v=>v.intervalWidth<acc.prime.intervalWidth-1e-12).length,shuffledTailRange:[Math.min(...variants.map(v=>v.tailWidth)),Math.max(...variants.map(v=>v.tailWidth))],shuffledIntervalRange:[Math.min(...variants.map(v=>v.intervalWidth)),Math.max(...variants.map(v=>v.intervalWidth))]};
 }
 return {seed:"0x51503038",shuffleSeed:"0x51474150",L,TOTAL,K,Ntrain,Qtrain,Ntest,SHUFFLES,prime,uniform,angle,widths,designs,robust,sharpFixtures,exactUniform:{prime:exactUniformWidth(prime),uniform:exactUniformWidth(uniform),angle:exactUniformWidth(angle)},summary,counts,assertions:sum(Object.values(counts)),payload:{massBits:7*13,boundaryBits:7*8,totalBits:7*21}};
}
console.log(JSON.stringify(exercise(),null,2));
```
