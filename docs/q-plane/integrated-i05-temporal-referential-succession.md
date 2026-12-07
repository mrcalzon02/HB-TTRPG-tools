# I05 — temporal referential succession: competing histories and model adequacy

Research continuation, December 7, 2026 Alaska. Base revision 7264cbd26c0c9bd495e367f0b4509aadd26354b4. [I01 typed relations](integrated-i01-typed-relational-composition.md) · [I03 compound constraints](integrated-i03-compound-uncertainty-networks.md) · [I04 hybrid Delta](integrated-i04-hybrid-delta-reconstruction.md) · [Q05 succession](comparative-q05-referential-succession.md) · [Q10 prediction](comparative-q10-temporal-influence-and-coherence.md).

Status: conventional finite-state dynamic programming and bounded observation models, executed abstract synthetic experiments. No physical trajectory, force or material law, radiological model, physical Critical Delta calibration or exclusive Q advantage. All coordinates are dimensionless finite labels. Preserve original attachments, inherited plane, signed Delta, Strange Entry, B, branch and progression. A statistical succession decision is not a geometric Delta threshold.

## 1. Refinement, contradiction, succession

For fixed model and shared state, compatible observations refine the admissible set by intersection. Empty intersection establishes model/evidence incompatibility, not that a particular state or frame changed. Different observation epochs can require a transition model rather than intersection on one state. Preserve original observations, frame IDs and shared context, model assumptions, change hypotheses and predecessor history.

Let state x_t belong to a finite grid X, shared context h belong to H and be fixed over the record. Observation o_t=(y_t,f_t,a_t) has known frame offset f_t, known context sensitivity a_t, and assumed residual bound 1:

    |y_t - f_t - x_t - a_t h| <= 1.

Consider a penalized objective over paths:

    J = 3 * number of state changes + number of violated observation bounds.

The latter penalty is a provisional robust alternative allowing an observation to be incompatible at unit cost. This is not a probability model, calibrated decision threshold, or proof of outlier identity. A hard variant forbids any observation violation. For fixed h, dynamic programming is

    V_t(x,h) = emission_t(x,h) + min_z [V_(t-1)(z,h) + 3 * 1{x!=z}].

Initial cost zero for every state/context, no initial transition charge. The emission is 0 if within bound, else 1 for robust and infinity for hard. This is ordinary min-sum/Viterbi-style finite-state optimization. Retaining the same context h across epochs avoids silently changing a shared reference. The optimized recurrence uses min(Vprev(x,h), 3+min_z Vprev(z,h)); including z=x in the second term cannot improve the first because the transition penalty is positive. Thus O(|X||H|) per step instead of direct O(|X|²|H|) transition enumeration, ignoring provenance and output costs. Store predecessors for one best history; ties need a full predecessor DAG if all histories are required. Endpoint candidate sets include every state/context attaining the current minimum cost. Their min/max x and arithmetic mean across tied state/context pairs are descriptive summaries, NOT guaranteed truth bounds or posterior probabilities. Near-optimal alternatives could matter.

An unreported frame offset and an actual state shift can produce identical records: x_t=x0+d_t with f=0 versus x_t=x0 with hidden additive d_t. With equal h and noise, y_t is identical. No method based only on these observations can distinguish them. The explicit hidden-frame generator tests this limitation; it does not establish causal attribution.

## 2. Protocol

Seed 0x51493535, Mulberry32. 120 independent tasks per eight regimes, 960 sequences, 120 points each (115200 total). States integers -8..8, context -2,0,2, shared across whole sequence. Base x uniform integer -3..3, sign equally +/-; h uniformly chosen. a_t=0 every fifth point, else 1; independent integer noise uniform -1,0,1. t zero-based.
- stable: constant x, known offset zero.
- knownFrame: known f changes by +/-4 at t50, x constant.
- step: x changes by +/-4 at t50.
- reciprocalSteps: x changes by +/-4 for t40..79 then returns.
- drift: x changes by +/-1 every 12 points from t40, capped at 4 total.
- outliers: additive +/-5 disturbances at t25,53,94, x constant.
- stepWithOutliers: step plus disturbances.
- hiddenFrame: x constant, unreported frame shift +/-4 from t50; observationally equivalent in law to step.

Compare methods using the same observed y,f,a and same finite state/context candidates. Fixed = minimum total violations for one state/context pair throughout history; rolling = minimum violation count over last 12 points, no continuity constraint; greedy = intersect current exact feasible pairs, reset on empty intersection (may reset shared h too), if no candidate fits current observation reset to all; hardDP = exact minimum change path with no violations; robustDP = exact penalized path permitting violations. Fixed and rolling score counts only; hard and robust DP explicitly retain same context. No separate tuned model selection. All estimates are **filtered current-state** estimates using observations through t, not one-step forecasts; backtracked path is a separate retrospective audit. Same point estimate (arithmetic average of tied pairs) for all. Hard DP failure remains explicit, not imputed; errors computed only for valid outputs, so compare invalid counts too. True x,h used for scoring only. Regimes, bounds, penalties and sample sizes chosen provisionally, not tuned on held-out results. No confidence intervals or representative real-data prevalence.

## 3. Results

Mean absolute filtered state error (dimensionless), averaged over valid points. Invalid outputs reported separately.

| Regime | fixed | rolling | greedy | hardDP | robustDP |
|---|---:|---:|---:|---:|---:|
| stable | 0.038 | 0.149 | 0.038 | 0.038 | 0.038 |
| knownFrame | 0.037 | 0.145 | 0.037 | 0.037 | 0.037 |
| step | 1.659 | 0.305 | 0.069 | 0.050 | 0.117 |
| reciprocalSteps | 1.332 | 0.468 | 0.112 | 0.073 | 0.208 |
| drift | 1.730 | 0.301 | 0.301 | 0.171 | 0.301 |
| outliers | 0.039 | 0.173 | 0.355 | 0.209 | 0.039 |
| stepWithOutliers | 1.609 | 0.342 | 0.359 | 0.383 | 0.142 |
| hiddenFrame | 0.739 | 2.236 | 2.370 | 2.368 | 2.288 |

Mean post-t50 absolute error:

| Regime | fixed | rolling | greedy | hardDP | robustDP |
|---|---:|---:|---:|---:|---:|
| stable | 0.000 | 0.119 | 0.000 | 0.000 | 0.000 |
| knownFrame | 0.000 | 0.118 | 0.000 | 0.000 | 0.000 |
| step | 2.792 | 0.398 | 0.066 | 0.033 | 0.149 |
| reciprocalSteps | 1.650 | 0.389 | 0.078 | 0.034 | 0.148 |
| drift | 2.771 | 0.349 | 0.346 | 0.179 | 0.354 |
| outliers | 0.000 | 0.108 | 0.301 | 0.194 | 0.000 |
| stepWithOutliers | 2.700 | 0.406 | 0.319 | 0.508 | 0.187 |
| hiddenFrame | 1.208 | 3.725 | 4.004 | 4.001 | 3.864 |

Empirical coverage of truth by the hull of optimal endpoint states, not a calibrated confidence interval:

| Regime | fixed | rolling | greedy | hardDP | robustDP |
|---|---:|---:|---:|---:|---:|
| stable | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% |
| knownFrame | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% |
| step | 59.99% | 96.38% | 100.00% | 100.00% | 98.33% |
| reciprocalSteps | 67.91% | 92.88% | 100.00% | 100.00% | 96.67% |
| drift | 35.78% | 84.91% | 93.05% | 92.92% | 78.60% |
| outliers | 100.00% | 100.00% | 96.69% | 97.50% | 100.00% |
| stepWithOutliers | 61.31% | 96.06% | 96.87% | 89.88% | 98.08% |
| hiddenFrame | 83.32% | 46.14% | 41.67% | 41.67% | 44.17% |

| Regime | Mean greedy resets | Retrospective robust state changes | Retrospective robust rejected bounds | Hard DP invalid points |
|---|---:|---:|---:|---:|
| stable | 0.000 | 0.000 | 0.000 | 0 |
| knownFrame | 0.000 | 0.000 | 0.000 | 0 |
| step | 1.000 | 1.000 | 0.000 | 0 |
| reciprocalSteps | 2.000 | 2.000 | 0.000 | 0 |
| drift | 3.800 | 2.183 | 3.283 | 0 |
| outliers | 6.000 | 0.000 | 3.000 | 0 |
| stepWithOutliers | 6.817 | 1.000 | 3.000 | 785 |
| hiddenFrame | 1.000 | 1.000 | 0.000 | 0 |

Settling diagnostic for step families only: first t>=50 with five consecutive valid filtered estimates within one state unit of new x. Mean delay conditional on settling before end; no time-to-event inference.

| Regime | Method | Settled / 120 | Conditional mean delay |
|---|---|---:|---:|
| step | fixed | 120 | 50.133 |
| step | rolling | 120 | 5.675 |
| step | greedy | 120 | 0.300 |
| step | hardDP | 120 | 0.000 |
| step | robustDP | 120 | 2.683 |
| stepWithOutliers | fixed | 120 | 48.725 |
| stepWithOutliers | rolling | 120 | 5.917 |
| stepWithOutliers | greedy | 120 | 4.583 |
| stepWithOutliers | hardDP | 104 | 5.433 |
| stepWithOutliers | robustDP | 120 | 3.867 |

Complete output includes mean candidate interval widths, context coverage, valid counts. Backtracked robust paths verify the exact optimum cost, but individual change or rejected observation labels are model-dependent, not factual events. Minimum cost is nondecreasing as observations accrue; a cost increase alone is not evidence of a true change. The robust model trades delay against rejecting isolated mismatches. Hidden-frame errors demonstrate the fundamental attribution limitation. Hard DP can force changes or fail when observations are incompatible; the greedy method can forget shared context. No unique Q algorithm: conventional finite-state dynamic programming with identical information and penalties is exactly equivalent.

## 4. Verification and integration

1,035,175 repeated checks passed, including optimized recurrence versus exhaustive transition enumeration at every time point for both hard and robust variants, backtracked history cost checks and 120 independently enumerated short-path optima. Counts: {"optimized hard DP equals exhaustive transition DP":115200,"optimized robust DP equals exhaustive transition DP":115200,"finite ordered candidate interval":575215,"minimum cumulative robust objective nondecreasing":114240,"backtracked context unchanged":114240,"backtracked history certifies optimal objective":960,"short history optimum matches exhaustive path enumeration":120}. No actual wall-clock/RAM comparison, independent standalone execution, full geometric model, probabilistic calibration or physical validation. No measured false-alarm control; changes in retrospective best paths are not online alarm rates.

Suggested Q succession record: immutable parent referential ID; observation epochs and reference transformations; candidate state/context hypotheses; declared transition and outlier costs; filtered endpoint set; optional best-path certificate and unresolved alternate histories. Distinguish refinement under an unchanged state, newly incompatible evidence, and a preferred successor hypothesis. Do not silently rewrite the original record. A new observation can change the preferred path without proving any specific causal mechanism. Future research: uncertainty-aware transitions, model selection, adaptive costs, explicit probabilistic state-space controls and validation.

I06 next: integrated comparative benchmark across the preceding five components, matching information and including actual representation costs. I05 is a restricted synthetic first pass, not a deployed integrated engine.

## Reproduction

```js
function exercise(){
 const X=17,H=3,T=120,rep=120,states=Array.from({length:X},(_,i)=>i-8),contexts=[-2,0,2],families=["stable","knownFrame","step","reciprocalSteps","drift","outliers","stepWithOutliers","hiddenFrame"],methods=["fixed","rolling","greedy","hardDP","robustDP"],counts={},sum=a=>a.reduce((s,x)=>s+x,0);
 function check(k,v){if(!v)throw Error(k);counts[k]=(counts[k]||0)+1}
 let seed=0x51493535;function rand(){seed=(seed+0x6D2B79F5)>>>0;let t=seed;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}
 const draw=a=>a[Math.floor(rand()*a.length)],clip=(x,a,b)=>Math.max(a,Math.min(b,x)),idx=(h,x)=>h*X+x,ids=Array.from({length:H*X},(_,i)=>i),val=i=>states[i%X],ctx=i=>contexts[Math.floor(i/X)],min=a=>Math.min(...a),pred=(c)=>{const m=min(c),s=ids.filter(i=>c[i]===m);return {lo:Math.min(...s.map(val)),hi:Math.max(...s.map(val)),point:sum(s.map(val))/s.length,context:s.map(ctx),cost:m,ids:s}};
 function generate(kind){
  const h=draw(contexts),base=draw([-3,-2,-1,0,1,2,3]),sign=draw([-1,1]),out=[];
  for(let t=0;t<T;t++){
   let x=base,f=0,hidden=0,spike=0;
   if(kind==="knownFrame"&&t>=50)f=4*sign;
   if(["step","stepWithOutliers"].includes(kind)&&t>=50)x+=4*sign;
   if(kind==="reciprocalSteps"&&t>=40&&t<80)x+=4*sign;
   if(kind==="drift"&&t>=40)x+=sign*Math.min(4,Math.floor((t-40)/12)+1);
   if(kind==="hiddenFrame"&&t>=50)hidden=4*sign;
   if(["outliers","stepWithOutliers"].includes(kind)&&[25,53,94].includes(t))spike=draw([-5,5]);
   const a=t%5===0?0:1,noise=draw([-1,0,1]),y=x+a*h+f+hidden+noise+spike;
   out.push({x,h,a,f,y,noise,spike,hidden});
  }return out;
 }
 const emission=(o,i)=>+(Math.abs(o.y-o.f-val(i)-o.a*ctx(i))>1);
 function update(c,o,penalty,skip,slow=false){
  const result=Array(H*X).fill(Infinity),parent=Array(H*X).fill(-1);
  for(let h=0;h<H;h++){
   let best=Infinity,bestId=-1;
   for(let x=0;x<X;x++){const j=idx(h,x);if(c[j]<best){best=c[j];bestId=j}}
   for(let x=0;x<X;x++){
    const j=idx(h,x),e=emission(o,j)?skip:0;if(!Number.isFinite(e))continue;
    if(slow){for(let z=0;z<X;z++){const k=idx(h,z),v=c[k]+(z===x?0:penalty)+e;if(v<result[j]){result[j]=v;parent[j]=k}}}
    else{const same=c[j],jump=best+penalty;result[j]=Math.min(same,jump)+e;parent[j]=same<=jump?j:bestId}
   }
  }return {c:result,parent};
 }
 function evaluate(D){
  let fixed=ids.map(()=>0),greedy=ids.slice(),hard=ids.map(()=>0),robust=ids.map(()=>0),hardRef=hard.slice(),robustRef=robust.slice(),reset=0,roll=[],fixedBroken=false;
  const trace={},hist=[],parents=[];
  for(const m of methods)trace[m]=[];
  for(let t=0;t<D.length;t++){
   const o=D[t],em=ids.map(i=>emission(o,i));
   fixed=fixed.map((v,i)=>v+em[i]); // best static fit under mismatch count, no reset.
   roll.push(em);if(roll.length>12)roll.shift();
   const rolling=ids.map(i=>sum(roll.map(e=>e[i])));
   let next=greedy.filter(i=>!em[i]);
   if(!next.length){reset++;next=ids.filter(i=>!em[i]);if(!next.length)next=ids.slice()}
   greedy=next;
   const g=ids.map(i=>greedy.includes(i)?0:Infinity);
   const hp=update(hard,o,3,Infinity),rp=update(robust,o,3,1);
   hard=hp.c;robust=rp.c;
   // The hard model can become globally impossible due to an observation outside the state/context support.
   // Keep the failure explicit; robust model always admits an outlier.
   hardRef=update(hardRef,o,3,Infinity,true).c;robustRef=update(robustRef,o,3,1,true).c;
   check("optimized hard DP equals exhaustive transition DP",hard.every((v,i)=>v===hardRef[i]));
   check("optimized robust DP equals exhaustive transition DP",robust.every((v,i)=>v===robustRef[i]));
   if(t>0)check("minimum cumulative robust objective nondecreasing",min(robust)>=hist[hist.length-1]);
   hist.push(min(robust));parents.push(rp.parent);
   for(const [m,c] of [["fixed",fixed],["rolling",rolling],["greedy",g],["hardDP",hard],["robustDP",robust]]){
    if(!Number.isFinite(min(c))){trace[m].push(null);continue}
    const z=pred(c);check("finite ordered candidate interval",z.lo<=z.point&&z.point<=z.hi);trace[m].push(z);
   }
  }
  // Backtrack a globally optimal robust path using the stored predecessor IDs.
  let j=pred(robust).ids[0],path=Array(T);
  for(let t=T-1;t>=0;t--){path[t]=j;j=parents[t][j]}
  let changes=0,skips=0;
  for(let t=0;t<T;t++){skips+=emission(D[t],path[t]);if(t){check("backtracked context unchanged",ctx(path[t])===ctx(path[t-1]));changes+=+(val(path[t])!==val(path[t-1]))}}
  check("backtracked history certifies optimal objective",3*changes+skips===min(robust));
  return {trace,changes,skips,reset};
 }
 const summary={};
 for(const f of families){
  const v={fixtures:rep,greedyResets:0,robustChanges:0,robustSkips:0,methods:Object.fromEntries(methods.map(m=>[m,{mae:0,postMAE:0,width:0,cover:0,contextCover:0,valid:0,postValid:0,invalid:0,settled:0,delaySum:0}]))};
  for(let k=0;k<rep;k++){
   const D=generate(f),R=evaluate(D);v.greedyResets+=R.reset/rep;v.robustChanges+=R.changes/rep;v.robustSkips+=R.skips/rep;
   for(const m of methods){const s=v.methods[m],tr=R.trace[m];for(let t=0;t<T;t++){const z=tr[t];if(!z){s.invalid++;continue}const o=D[t];s.valid++;s.mae+=Math.abs(z.point-o.x);s.width+=z.hi-z.lo;s.cover+=+(z.lo<=o.x&&o.x<=z.hi);s.contextCover+=+z.context.includes(o.h);if(t>=50){s.postValid++;s.postMAE+=Math.abs(z.point-o.x)}}
    if(f==="step"||f==="stepWithOutliers"){let first=-1;for(let t=50;t<=T-5;t++){if(tr.slice(t,t+5).every(z=>z&&Math.abs(z.point-D[t].x)<=1)){first=t;break}}if(first>=0){s.settled++;s.delaySum+=first-50}}
   }
  }
  for(const s of Object.values(v.methods)){for(const k of ["mae","width","cover","contextCover"])s[k]/=s.valid||1;s.postMAE/=s.postValid||1;s.meanSettlingDelay=s.settled?s.delaySum/s.settled:null}
  summary[f]=v;
 }
 // Exhaustively enumerate short histories independently, with context fixed, to validate objective.
 const shortStates=[-1,0,1],shortH=[-1,1];for(let k=0;k<120;k++){
  const obs=Array.from({length:4},(_,t)=>({a:t%2,y:draw([-2,-1,0,1,2])})),cost=(o,x,h)=>+(Math.abs(o.y-x-o.a*h)>0);
  let exhaustive=Infinity;for(const h of shortH){function visit(t,last,c){if(t===obs.length){exhaustive=Math.min(exhaustive,c);return}for(const x of shortStates)visit(t+1,x,c+cost(obs[t],x,h)+(t&&x!==last?3:0))}visit(0,0,0)}
  const ds=shortH.map(h=>{let v=shortStates.map(()=>0);for(const o of obs){const old=v;v=shortStates.map((x,i)=>cost(o,x,h)+Math.min(old[i],Math.min(...old)+3))}return Math.min(...v)});
  check("short history optimum matches exhaustive path enumeration",Math.min(...ds)===exhaustive);
 }
 return {seed:"0x51493535",T,rep,X,H,families,methods,summary,fixtures:rep*families.length,points:rep*families.length*T,counts,assertions:sum(Object.values(counts))};
}
console.log(JSON.stringify(exercise(),null,2));
```
