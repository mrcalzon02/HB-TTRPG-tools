# Q09 — distributed referentials: hidden higher-order dependence and joint prediction

Research continuation, 2026-12-06 Alaska. Base revision 5bab2dfa74e291a5ca5527a5e42319dba3ba45d4. [Comparative register](comparative-mathematics-research-register.md) · [Coupled distributed referentials](coupled-distributed-referentials-and-shared-information.md) · [Population coherence](population-coherence-and-information-exclusion.md) · [Q08 probability exclusion](comparative-q08-prime-probability-exclusion.md).

Status: exact abstract finite-probability identities, conventional binary moment/max-entropy modeling, and executed synthetic comparisons. No physical particle model, radiation interaction, material calculation, force law, quantum joint measurement assumption or empirical physical validation. The four variables are compatible classical binary observables with explicitly declared joint samples, not the four original Q branches or four spatial directions. Preserve original traversal plane, Strange Entry, B, Delta, branch and attachment identity; higher-order statistical moments do not redefine intrinsic coherence.

## 1. Exact higher-order ambiguity

Let X_i in {-1,+1}, i=1..4, and define P_lambda(x)=(1+lambda*x1*x2*x3*x4)/16 for -1<=lambda<=1. Nonnegative and normalized. Summing over any absent variable removes the product term, so every proper subset of variables has exactly the independent uniform joint law, regardless of lambda. In particular all pairwise covariances vanish. The four-way moment E[X1 X2 X3 X4]=lambda. Probability of positive full parity is (1+lambda)/2; with only proper-subset marginals known the sharp range of this event is [0,1], attained at lambda=-1 and +1. Even every triple marginal is insufficient to determine the joint law.

Condition on the first three variables: P(X4=+1|x1,x2,x3)=(1+lambda*x1*x2*x3)/2. Optimal prediction accuracy (when the sign of lambda is known) is (1+|lambda|)/2. For lambda=.8, the conditional probability of the favored sign is .9, giving optimal expected binary log loss h2(.9)=0.4689955936 bits instead of 1 bit from the lower-order uniform marginals. Hidden predictive information = 1-h2(.9)=0.5310044064 bits. This is conventional parity/synergistic statistical dependence, not a causal interaction or physical transfer.

| Lambda | Full joint entropy (bits) | Information invisible to proper-subset marginals (bits) | Optimal conditional prediction accuracy |
|---:|---:|---:|---:|
| -1 | 3.00000 | 1.00000 | 100.00% |
| -0.8 | 3.46900 | 0.53100 | 90.00% |
| -0.3 | 3.93407 | 0.06593 | 65.00% |
| 0 | 4.00000 | 0.00000 | 50.00% |
| 0.3 | 3.93407 | 0.06593 | 65.00% |
| 0.8 | 3.46900 | 0.53100 | 90.00% |
| 1 | 3.00000 | 1.00000 | 100.00% |

## 2. Typed collective moment record

For n binary variables and each subset S, define chi_S(x)=product_(i in S) x_i, m_S=E chi_S(X), with m_empty=1. These characters are orthogonal under the uniform measure: sum_x chi_S(x)chi_T(x)=2^n if S=T and 0 otherwise. Expanding a probability table in this basis gives the exact Walsh-Hadamard inversion

    P(x)=2^(-n) sum_S m_S chi_S(x).

All 2^n-1 nonconstant moments determine the complete joint law. Arbitrarily selected moments need not be jointly feasible: reconstructed masses must all be nonnegative; missing moments may require admissible-set bounds instead of filling zeros. Means and pair moments alone are n(n+1)/2 numbers and do not suffice for generic non-Gaussian joint laws. A sparse selected moment representation is a modeling assumption, not lossless compression of arbitrary distributions. Full moment count grows exponentially just as a full probability table does. The statistics need compatible simultaneous observation or an independently justified joint model.

A possible Q record stores variable/subset identities, observation cohort, signed moment and uncertainty, constraint model and higher-order exclusions. This is an optional use of standard Boolean Fourier moments and log-linear probability models. It does not establish a new kind of physical coherence or causal attribution. For continuous or nonbinary variables, additional bases or distributional representations are needed.

## 3. Conventional maximum-entropy comparison

For strictly positive target table p, let P_k be the maximum-entropy distribution matching all moments of orders 1 through k (equivalently all k-or-lower marginals); P_4=p. A moment-constrained maximum-entropy fit has exponential form proportional to exp(sum_S beta_S chi_S(x)). The implementation iteratively rescales probabilities on the +/-1 partitions of each selected character to match its target probability. This is standard iterative proportional fitting on overlapping binary marginal constraints. Each scaling contributes a constant and a multiple of that character to log p. Starting uniform, an exactly converged positive solution both matches the constraints and has the exponential form; nonnegativity of relative entropy proves maximal entropy among matching distributions. Numerical matching tolerance 2e-10 in binary group probability; maximum observed sweeps 309. No claim of new solver or timing advantage.

Nested feasible sets yield H(P_1)>=H(P_2)>=H(P_3)>=H(P_4). Define order-k information increment as H(P_(k-1))-H(P_k) for k=2,3,4. These nonnegative quantities telescope to H(P_1)-H(p), the multi-information beyond independent marginals. With exact matching and exponential family form, KL(p||P_k)=H(P_k)-H(p). These are entropy differences of max-entropy models (related to established connected information), not causal strengths or generic interaction information. Finite precision checked numerically. See conventional maximum-entropy proof above.

| Population family | Pairwise increment bits | Third-order increment bits | Fourth-order increment bits | Total beyond marginals |
|---|---:|---:|---:|---:|
| independent | -0.00000 | -0.00000 | 0.00000 | 0.00000 |
| pairwise | 0.44169 | 0.00000 | 0.00000 | 0.44169 |
| thirdParity | 0.00000 | 0.53100 | 0.00000 | 0.53100 |
| fourthParity | 0.00000 | 0.00000 | 0.53100 | 0.53100 |
| mixed | 0.09026 | 0.07613 | 0.06543 | 0.23182 |

## 4. Executed protocol

Six models, all given the same complete training samples. Model constraints are chosen before evaluating the test data; each uses the same table smoothed by .5 count per one of 16 states (8 total pseudocounts).

| Model | Free moment constraints | Interpretation |
|---|---:|---|
| independent | 4 | single-variable moments |
| pairwise | 10 | all first and second moments |
| thirdOrder | 14 | all first through third moments |
| parityOnly | 1 | one prescribed four-way character; equivalent to closed-form Q parity model |
| pairPlusFourth | 11 | all first and second plus full parity |
| full | 15 | all nonconstant moments, ordinary smoothed joint table |

Two training sizes 96 and 768; 100 independent replicated training/test tasks per family per size, total 1000 tasks. Each has 512 independently drawn held-out observations, total 512000 held-out observations across tasks. Paired comparison: identical training and held-out observations for all methods within task. Seeds 0x51523039 (generator and training) and 0x51544839 (held-out draws), Mulberry32. Families use random sign flips of variables for each replicate:
- independent: product of binary laws with field magnitudes .4,.3,.5,.35.
- pairwise: positive log-linear law with coefficients for masks (1,.25),(2,-.3),(4,.2),(8,.15),(9,.65),(10,.45),(6,.5),(12,-.4).
- thirdParity: uniform base times 1+.8 signed chi_{1,2,4}.
- fourthParity: uniform base times 1+.8 signed chi_{1,2,3,4}.
- mixed: uniform base times 1+.35 signed chi_{1,4}+.3 signed chi_{1,2,4}+.25 signed chi_{1,2,3,4}.
Here state bits set encode X_i=-1, unset +1. All test generators strictly positive. Each prediction estimates P(X4=+1 given X1,X2,X3). Generator probabilities only score performance, never supplied to fitted models. Population expected binary log loss and joint KL computed exactly by summing over the known 16-state generator; empirical held-out log loss separately computed on independent draws. Brier and true-conditional probability RMSE computed under generator weights. The latter measures conditional probability error, not a bin-based empirical calibration statistic. No significance tests, intervals on means, actual runtime or memory measurements. The families, target variable, model constraints, sample budgets and pseudocount are provisional design choices. Model dimensionality is not a measured storage budget. The one-parity model has a strong correct prior on the fourth-parity generator; it is not a general-purpose detector of unknown subsets. The third-order model cannot match an unrestricted fourth-order feature unless implied by its other constraints.

## 5. Held-out comparison

Mean binary conditional log loss in bits per prediction, lower is better. These are measured on held-out samples, averaged over tasks. Exact population counterparts and oracle losses follow.

### Training size 96

| Family | independent | pairwise | thirdOrder | parityOnly | pairPlusFourth | full |
|---|---:|---:|---:|---:|---:|---:|
| independent | 0.92633 | 0.94626 | 0.97395 | 1.00839 | 0.95520 | 0.97970 |
| pairwise | 0.98989 | 0.68429 | 0.70180 | 0.97438 | 0.68922 | 0.70621 |
| thirdParity | 1.00657 | 1.03082 | 0.51017 | 1.00518 | 1.03772 | 0.51529 |
| fourthParity | 1.00794 | 1.02845 | 1.08151 | 0.47997 | 0.49590 | 0.51297 |
| mixed | 1.00661 | 0.93837 | 0.88371 | 0.96002 | 0.89126 | 0.81980 |

Expected population conditional log loss minus oracle (excess bits, lower is better):

| Family | Oracle loss | independent | pairwise | thirdOrder | parityOnly | pairPlusFourth | full |
|---|---:|---:|---:|---:|---:|---:|---:|
| independent | 0.91677 | 0.00737 | 0.02734 | 0.05254 | 0.09165 | 0.03584 | 0.05772 |
| pairwise | 0.65433 | 0.33262 | 0.02519 | 0.04494 | 0.32252 | 0.03168 | 0.05089 |
| thirdParity | 0.46900 | 0.53789 | 0.56205 | 0.04070 | 0.53657 | 0.56929 | 0.04562 |
| fourthParity | 0.46900 | 0.53817 | 0.56053 | 0.61658 | 0.01179 | 0.03000 | 0.04781 |
| mixed | 0.76818 | 0.23808 | 0.16939 | 0.11546 | 0.19297 | 0.12271 | 0.05252 |

Conditional probability RMSE (root of average squared error, weighted by true contexts):

| Family | independent | pairwise | thirdOrder | parityOnly | pairPlusFourth | full |
|---|---:|---:|---:|---:|---:|---:|
| independent | 0.04776 | 0.09056 | 0.11971 | 0.17650 | 0.10286 | 0.12569 |
| pairwise | 0.31691 | 0.07897 | 0.10042 | 0.31138 | 0.08596 | 0.10579 |
| thirdParity | 0.40293 | 0.41201 | 0.08540 | 0.40238 | 0.41444 | 0.09070 |
| fourthParity | 0.40305 | 0.41138 | 0.41606 | 0.04414 | 0.07343 | 0.09413 |
| mixed | 0.26625 | 0.21380 | 0.16498 | 0.23517 | 0.17823 | 0.11621 |

### Training size 768

| Family | independent | pairwise | thirdOrder | parityOnly | pairPlusFourth | full |
|---|---:|---:|---:|---:|---:|---:|
| independent | 0.91506 | 0.91795 | 0.92041 | 1.00102 | 0.91874 | 0.92148 |
| pairwise | 0.97967 | 0.66068 | 0.66273 | 0.96999 | 0.66127 | 0.66361 |
| thirdParity | 1.00123 | 1.00373 | 0.47936 | 1.00120 | 1.00496 | 0.48062 |
| fourthParity | 1.00102 | 1.00401 | 1.00590 | 0.48070 | 0.48392 | 0.48638 |
| mixed | 1.00111 | 0.91284 | 0.83907 | 0.95683 | 0.86291 | 0.77780 |

Expected population conditional log loss minus oracle (excess bits, lower is better):

| Family | Oracle loss | independent | pairwise | thirdOrder | parityOnly | pairPlusFourth | full |
|---|---:|---:|---:|---:|---:|---:|---:|
| independent | 0.91677 | 0.00065 | 0.00355 | 0.00625 | 0.08396 | 0.00443 | 0.00743 |
| pairwise | 0.65433 | 0.32566 | 0.00376 | 0.00635 | 0.31585 | 0.00461 | 0.00748 |
| thirdParity | 0.46900 | 0.53214 | 0.53458 | 0.00631 | 0.53190 | 0.53546 | 0.00740 |
| fourthParity | 0.46900 | 0.53194 | 0.53520 | 0.53785 | 0.00108 | 0.00433 | 0.00749 |
| mixed | 0.76818 | 0.23260 | 0.14528 | 0.07189 | 0.18727 | 0.09387 | 0.00787 |

Conditional probability RMSE (root of average squared error, weighted by true contexts):

| Family | independent | pairwise | thirdOrder | parityOnly | pairPlusFourth | full |
|---|---:|---:|---:|---:|---:|---:|
| independent | 0.01409 | 0.03305 | 0.04358 | 0.16894 | 0.03689 | 0.04708 |
| pairwise | 0.31321 | 0.02983 | 0.03768 | 0.30779 | 0.03276 | 0.04066 |
| thirdParity | 0.40049 | 0.40153 | 0.02815 | 0.40039 | 0.40190 | 0.03018 |
| fourthParity | 0.40041 | 0.40179 | 0.40287 | 0.01195 | 0.02374 | 0.03027 |
| mixed | 0.26271 | 0.19800 | 0.13143 | 0.23119 | 0.15411 | 0.04353 |


Full Brier and joint KL values are emitted by the reproducible script. In the fourth-parity family, a correctly prescribed single collective moment captures dependence that the first-through-third-order models cannot identify from their population constraints. Pair-plus-fourth allows ordinary pair effects and a specified four-way moment, but does not represent arbitrary third-order dependence. Full tables retain all interactions but estimate more parameters from finite data. The empirical comparison tests statistical efficiency under these chosen generators, not unique mathematical superiority. Sparse structures must be justified, validated, and monitored for misspecification; learning which subsets matter requires separate data or appropriately nested selection/validation.

## 6. Q09 recommendations and next investigation

A distributed Q-referential record should not default to covariance as a complete probability description. Preserve higher-order joint constraints where observations support them, distinguish absence of pairwise correlation from absence of collective structure, and quantify incremental predictive information against a lower-order baseline on held-out data. A single collective moment can be compact when a suitable dependence structure is independently justified; a conventional max-entropy model with the same constraint is exactly equivalent. No prime-specific advantage, new joint probability law, or causal/physical conclusion follows. Future work: unknown-subset selection, multivalued/continuous random fields, conditional independence, higher-dimensional scaling and distribution shift. No actual runtime/storage benchmarking, independent standalone execution, website deployment or physical validation.

Next Q10 — mutual influence and coherence, with matched predictive models, temporal dependencies, uncertainty and observational nonidentifiability. Use generic abstract observations only.

## Reproduction

35,194 repeated exact/numerical assertions passed in-session. Counts: {"all proper nonconstant moments vanish":7,"fourth moment equals lambda":7,"Walsh inverse":7,"proper subset all-plus probability uniform":98,"maximum entropy moment matching":5015,"fit normalized":5015,"fit strictly positive":5015,"nested entropy decreases":15,"entropy gap equals KL to moment projection":15,"smoothed histogram normalized":1000,"sample moment representation exact":1000,"conditional excess loss nonnegative":6000,"joint KL nonnegative":6000,"nested sample entropy decreases":5000,"Q parity descriptor equals conventional maximum entropy":1000}. Max residuals: {"all proper nonconstant moments vanish":1.3877787807814457e-17,"fourth moment equals lambda":1.1102230246251565e-16,"Walsh inverse":1.3877787807814457e-17,"proper subset all-plus probability uniform":0,"maximum entropy moment matching":1.9998702693868609e-10,"fit normalized":3.430589146091734e-14,"fit strictly positive":0,"nested entropy decreases":4.440892098500626e-16,"entropy gap equals KL to moment projection":2.623192698918166e-10,"smoothed histogram normalized":3.3306690738754696e-16,"sample moment representation exact":1.1102230246251565e-16,"conditional excess loss nonnegative":0,"joint KL nonnegative":0,"nested sample entropy decreases":0,"Q parity descriptor equals conventional maximum entropy":2.7755575615628914e-17}. The executable benchmark is the following source.

```js
function exercise(){
 const M=16,maskAll=15,states=Array.from({length:M},(_,i)=>i),pop=m=>{let n=0;while(m){n+=m&1;m>>>=1}return n},sign=(x,m)=>pop(x&m)%2?-1:1,signs=Array.from({length:M},(_,m)=>states.map(x=>sign(x,m))),plus=signs.map(s=>states.filter(i=>s[i]===1)),minus=signs.map(s=>states.filter(i=>s[i]===-1)),sum=a=>a.reduce((a,b)=>a+b,0),entropy=p=>-sum(p.map(x=>x===0?0:x*Math.log2(x))),dot=(a,b)=>sum(a.map((x,i)=>x*b[i])),moment=(p,m)=>dot(p,signs[m]),counts={},errors={};
 function check(k,e,t=1e-9){if(!Number.isFinite(e)||e>t)throw Error(k+": "+e);counts[k]=(counts[k]||0)+1;errors[k]=Math.max(errors[k]||0,e)}
 function rng(seed){let a=seed>>>0;return()=>{a=(a+0x6D2B79F5)>>>0;let t=a;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}}
 const random=rng(0x51523039),testRandom=rng(0x51544839);
 const order=k=>states.filter(m=>m!==0&&pop(m)<=k),features={independent:order(1),pairwise:order(2),thirdOrder:order(3),parityOnly:[15],pairPlusFourth:[...order(2),15],full:order(4)};
 const methods=Object.keys(features),dimensions=Object.fromEntries(methods.map(k=>[k,features[k].length]));
 // IPF on binary parity partitions. All selected moment constraints are imposed on a positive smoothed target.
 let maxSweeps=0;function fit(target,fs){
  if(fs.length===15)return target.slice();
  const goal=fs.map(m=>sum(plus[m].map(i=>target[i]))),p=Array(M).fill(1/M);
  for(let sweep=1;sweep<=2000;sweep++){
   for(let j=0;j<fs.length;j++){
    const m=fs[j],a=sum(plus[m].map(i=>p[i])),g=goal[j],u=g/a,v=(1-g)/(1-a);
    for(const i of plus[m])p[i]*=u;for(const i of minus[m])p[i]*=v;
   }
   const res=Math.max(...fs.map((m,j)=>Math.abs(sum(plus[m].map(i=>p[i]))-goal[j])));
   if(res<2e-10){maxSweeps=Math.max(maxSweeps,sweep);check("maximum entropy moment matching",res,2e-10);check("fit normalized",Math.abs(sum(p)-1));check("fit strictly positive",p.every(x=>x>0)?0:1,0);return p}
  }
  throw Error("IPF failed to converge");
 }
 const walsh=p=>states.map(m=>moment(p,m)),reconstruct=w=>states.map(x=>sum(states.map(m=>w[m]*signs[m][x]))/M);
 const conditional=p=>Array.from({length:8},(_,c)=>p[c]/(p[c]+p[c+8])); // bit 3 absent => X4=+1.
 const exactParity=[];
 for(const lambda of [-1,-.8,-.3,0,.3,.8,1]){
  const p=states.map(x=>(1+lambda*signs[15][x])/M),mom=walsh(p);
  check("all proper nonconstant moments vanish",Math.max(...mom.slice(1,15).map(Math.abs)),1e-14);
  check("fourth moment equals lambda",Math.abs(mom[15]-lambda),1e-14);
  check("Walsh inverse",Math.max(...reconstruct(mom).map((v,i)=>Math.abs(v-p[i]))),1e-14);
  for(let mask=1;mask<15;mask++){const z=states.filter(x=>(x&mask)===0).reduce((s,x)=>s+p[x],0);check("proper subset all-plus probability uniform",Math.abs(z-2**(-pop(mask))),1e-14)}
  exactParity.push({lambda,entropy:entropy(p),hiddenBits:4-entropy(p),optimalAccuracy:(1+Math.abs(lambda))/2});
 }
 const families=["independent","pairwise","thirdParity","fourthParity","mixed"];
 function generator(kind,r){
  const s=Array.from({length:4},()=>r()<.5?-1:1),flip=m=>states.reduce((v,i)=>i<4&&(m&(1<<i))?v*s[i]:v,1);
  let p;
  if(kind==="independent"){const beta=[.4,.3,.5,.35].map((x,i)=>x*s[i]);p=states.map(x=>Math.exp(sum(beta.map((b,j)=>b*signs[1<<j][x]))))}
  if(kind==="pairwise"){const coeff=[[1,.25],[2,-.3],[4,.2],[8,.15],[9,.65],[10,.45],[6,.5],[12,-.4]].map(([m,b])=>[m,b*flip(m)]);p=states.map(x=>Math.exp(sum(coeff.map(([m,b])=>b*signs[m][x]))))}
  if(kind==="thirdParity")p=states.map(x=>1+.8*flip(11)*signs[11][x]);
  if(kind==="fourthParity")p=states.map(x=>1+.8*flip(15)*signs[15][x]);
  if(kind==="mixed")p=states.map(x=>1+.35*flip(9)*signs[9][x]+.3*flip(11)*signs[11][x]+.25*flip(15)*signs[15][x]);
  const z=sum(p);return p.map(x=>x/z);
 }
 function sample(p,r){const c=[];let s=0;for(const v of p){s+=v;c.push(s)}return()=>{const u=r();let i=0;while(i<15&&u>=c[i])i++;return i}}
 function metrics(pred,truth,held){
  const q=conditional(pred),t=conditional(truth);let loss=0,brier=0,cal=0,kl=0,oracleLoss=0;
  for(let c=0;c<8;c++){const w=truth[c]+truth[c+8],a=t[c],b=q[c];oracleLoss+=w*(-a*Math.log2(a)-(1-a)*Math.log2(1-a));loss+=w*(-a*Math.log2(b)-(1-a)*Math.log2(1-b));brier+=w*(a*(1-b)**2+(1-a)*b*b);cal+=w*(a-b)**2}
  for(let i=0;i<M;i++)kl+=truth[i]*Math.log2(truth[i]/pred[i]);
  const heldLoss=-sum(held.map(i=>Math.log2(i<8?q[i]:1-q[i-8])))/held.length;
  check("conditional excess loss nonnegative",Math.max(0,oracleLoss-loss));check("joint KL nonnegative",Math.max(0,-kl));return {logLoss:loss,excess:loss-oracleLoss,brier,conditionalSquaredError:cal,heldLoss,kl,oracleLoss};
 }
 // Exact information-order decomposition on fixed population laws, using conventional max-entropy projections.
 const hierarchy={};for(const kind of families){
  const p=generator(kind,random),fits=[fit(p,order(1)),fit(p,order(2)),fit(p,order(3)),p],h=fits.map(entropy),gains=[h[0]-h[1],h[1]-h[2],h[2]-h[3]];
  for(const v of gains)check("nested entropy decreases",Math.max(0,-v),1e-8);
  for(let k=0;k<3;k++){const kl=sum(p.map((v,i)=>v*Math.log2(v/fits[k][i])));check("entropy gap equals KL to moment projection",Math.abs(kl-(h[k]-h[3])),2e-8)}
  hierarchy[kind]={entropies:h,gains,total:h[0]-h[3]};
 }
 const sizes=[96,768],rep=100,H=512,summary={};
 for(const n of sizes){
  summary[n]={};
  for(const kind of families){
   const accum=Object.fromEntries(methods.map(k=>[k,{logLoss:0,excess:0,brier:0,conditionalSquaredError:0,heldLoss:0,kl:0,oracleLoss:0}]));
   for(let t=0;t<rep;t++){
    const truth=generator(kind,random),draw=sample(truth,random),hist=Array(M).fill(.5);
    for(let i=0;i<n;i++)hist[draw()]++;
    const target=hist.map(x=>x/(n+8)),drawTest=sample(truth,testRandom),held=Array.from({length:H},drawTest);
    check("smoothed histogram normalized",Math.abs(sum(target)-1));
    const inv=reconstruct(walsh(target));check("sample moment representation exact",Math.max(...inv.map((v,i)=>Math.abs(v-target[i]))));
    const fitted={};
    for(const m of methods){
     const p=fit(target,features[m]);fitted[m]=p;
     const s=metrics(p,truth,held);for(const k of Object.keys(s))accum[m][k]+=s[k]/rep;
    }
    for(const [a,b] of [["independent","pairwise"],["pairwise","thirdOrder"],["thirdOrder","full"],["pairwise","pairPlusFourth"],["pairPlusFourth","full"]])check("nested sample entropy decreases",Math.max(0,entropy(fitted[b])-entropy(fitted[a])),2e-8);
    // Pure parity projection is the exact one-parameter algebraic formula.
    const lam=moment(target,15),closed=states.map(x=>(1+lam*signs[15][x])/M);check("Q parity descriptor equals conventional maximum entropy",Math.max(...closed.map((v,i)=>Math.abs(v-fitted.parityOnly[i]))),1e-9);
   }
   for(const v of Object.values(accum))v.conditionalRMSE=Math.sqrt(v.conditionalSquaredError);
   summary[n][kind]=accum;
  }
 }
 return {seed:"0x51523039",heldSeed:"0x51544839",sizes,rep,H,families,methods,dimensions,exactParity,hierarchy,summary,maxSweeps,counts,errors,assertions:sum(Object.values(counts))};
}
console.log(JSON.stringify(exercise(),null,2));
```
