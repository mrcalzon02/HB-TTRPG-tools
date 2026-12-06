# I02 — integrated source-preserving frame and range transformations

Research continuation, December 2026 Alaska. Base revision 5b38e08e188fadd087688b525c006c6a80faedb2. [Integrated I01](integrated-i01-typed-relational-composition.md) · [Q03 reconciliation](comparative-q03-fractional-reconciliation.md) · [Q07 moving frames](comparative-q07-moving-referentials.md) · [Q08 exclusion](comparative-q08-prime-probability-exclusion.md) · [Comparative register](comparative-mathematics-research-register.md).

Status: exact finite-support probability bounds, conventional shared-context transformations and generic synthetic rebinning comparisons. No physical particle/material model, physical force law, radiological calculation, apparatus, empirical physical validation or exclusive Q/prime advantage. Arbitrary circular labels are a planar discrete coordinate example, not full spherical Strange Entry, a physical trajectory or an adopted prime-angle law. Preserve original source/terminal attachments, branch, actual inherited traversal plane, signed Delta, B, frame epoch, progression and uncertainty definitions.

## 1. Shared uncertainty and invertibility

Let h denote shared context, with exact coordinate maps T_h and U_h conditional on context. Composite V_h=U_h o T_h. If U_h=T_h^(-1), V_h=identity for every h even if h is unobserved. Replacing the second h with independently chosen k generally breaks identity. This is ordinary composition of conditional maps. Shared frame identity, not certainty about its value, permits exact cancellation. Time-dependent frames need compatible events and declared transforms; no time evolution modeled here.

On known finite support, retain observed masses m_hi for original source cell A_i and context h. Within-cell allocation is unknown. For target event E define R_hi=V_h(A_i). Then

    L(E)=sum_{h,i: R_hi subset E} m_hi
    U(E)=sum_{h,i: R_hi intersects E} m_hi.

Divide by positive total mass for probability. Bounds are sharp for each event under independently unrestricted nonnegative allocation within each source cell: place all ambiguous mass on an event point or outside it. Individual event extrema need not be jointly attainable. Preserve joint allocation constraints. No within-cell probability density inferred. Ordinary exhaustive support inference yields the same bounds. Enlarging each cell's reachable set cannot narrow its bounds. When the composite is identity, original cell masses are recovered exactly even without resolving their fine allocations. This does not make an intermediate coarse histogram invertible. New independent observations must be combined as constraints, not mistaken for deterministic re-expression.

## 2. Protocol

D=32 circular ticks (addition modulo D), H=4 context labels, K=8 cells. A=[0,2,3,5,7,11,17,23,32] (seven selected prime-valued boundaries, not a universal mapping), intermediate B=[0,4,8,12,16,20,24,28,32], target C=[0,1,6,10,15,19,25,29,32]. Half-open tick intervals cover the domain once. First and second maps add shifts t1[h] and t2[h]. No geometry beyond this discrete planar example.

Seed 0x51493232, Mulberry32. 250 fixtures per regime, 1000 total. Integer fine weights strictly positive, used as evaluation truth only. Joint masses per context and original cell are supplied to methods.
- inverse: t2[h]=-t1[h], first shifts random; broad random weights 1..12 at each support point.
- shared: both shifts independently random per context, same broad generator.
- correlated: random shared-context shifts, h-dependent concentrated weight within two ticks of (5+7h) modulo 32; positive background (1..2) plus 20..49 inside.
- independent: both maps use the same shift for every context; broad generator.

Every fixture queries eight C bins and one randomly chosen circular arc (random starting tick, length 1..31). Exact source-preserving support inference compared with exhaustive source-point oracle, and two deliberately relaxed context ablations: forget source-context association, permitting any composed shift for each original cell; or retain first-leg context while allowing independent second-leg context. The former is equivalent for these individual event bounds to collapsing context mass to source marginals and forgetting even the context totals. Both are outer approximations, not equal-information exact baselines, nor necessarily nested relative to one another. No probabilities assigned to extra alternatives.

Separate point-estimate comparison adopts uniform mass per tick *within* each observed (h,i) source cell. Direct propagation of this declared model from A to C versus successive A→B→C with new uniform allocation inside each B cell. Both retain h. Fine generator is not necessarily uniform within A. TV is half L1 difference between normalized histograms. Count estimated target bins outside exact original admissibility bounds. For round trips use t1 and its inverse regardless of regime, repeatedly rebin A→B→A and compare with original A marginal. Anchored views evaluate from retained original A. No general monotonicity claim. No significance tests; synthetic design only.

## 3. Event inference results

Mean remaining interval width (fraction of total probability in percent).

| Regime | Source-preserving exact | Context association forgotten | Independent second leg | Exact point-valued queries |
|---|---:|---:|---:|---:|
| inverse | 26.111% | 26.111% | 70.067% | 0.578% |
| shared | 24.647% | 70.563% | 69.196% | 0.000% |
| correlated | 25.245% | 71.403% | 71.063% | 0.000% |
| independent | 24.462% | 24.462% | 24.462% | 6.311% |

| Regime | Queries widened after losing association | Queries widened after independent second leg |
|---|---:|---:|
| inverse | 0.000% | 99.556% |
| shared | 99.867% | 100.000% |
| correlated | 99.689% | 100.000% |
| independent | 0.000% | 0.000% |

All 9000 event bounds agreed exactly with conventional enumeration; all three methods covered true event mass, and relaxed bounds contained exact intervals. Context-independent control was identical across methods. Verified sharpness independently by enumerating within-cell allocations for 400 tiny two-cell integer-mass/event cases. Inverse composite cancels uncertainty about h but arbitrary new target bins can still cut across unknown original subcell masses.

## 4. Point models and rebinning

| Regime | Direct TV to truth | Sequential TV to truth | Sequential vs direct TV | Sequential target-bin estimates outside original bounds |
|---|---:|---:|---:|---:|
| inverse | 3.459% | 3.665% | 0.883% | 0/2000 |
| shared | 3.211% | 3.443% | 1.197% | 0/2000 |
| correlated | 10.762% | 13.068% | 5.160% | 77/2000 |
| independent | 3.007% | 3.384% | 0.980% | 118/2000 |

Direct estimates were inside exact bounds in every tested bin. They remain model-based estimates, not known truth. Sequential rebinning can conserve total mass yet violate the constraints imposed by the original observation. Correctly retaining context does not prevent this separate loss of subcell information.

| Regime | 1 round-trip TV | 5 round trips | 20 round trips | Anchored return TV | Mean original-bin ambiguity if inverse context lost |
|---|---:|---:|---:|---:|---:|
| inverse | 2.272% | 3.466% | 4.024% | 0.000% | 62.831% |
| shared | 2.241% | 3.460% | 3.989% | 0.000% | 63.500% |
| correlated | 6.898% | 11.942% | 14.443% | 0.000% | 62.393% |
| independent | 2.215% | 3.449% | 4.023% | 0.000% | 0.000% |

All 8,000 original-bin inverse bounds collapsed to their exact original masses; anchored floating-point view returned within numerical tolerance. All transfers conserved total mass. Losing frame association and losing within-cell allocation are distinct problems, as the context-independent rebinning control shows.

## 5. Encoding and integration

Actual little-endian unsigned 16-bit count arrays: 64 bytes for four contexts by eight counts; 16 bytes for eight marginal counts. Packed and unpacked all source records. Both exclude common support, schema, context map, IDs, provenance, geometry, transform metadata and container overhead. Joint packet carries additional measured information. No equal-storage advantage over conventional joint inference, actual RAM/runtime measurements, or full integrated engine. No matched prime/nonprime partition comparison in I02 (Q08 treats that question).

Proposed requirements: immutable original observations, declared finite support/range partition, compatible frame/epoch and context identities, ordered transform lineage with exact/assumed mappings, derived admissible-event intervals and separate point-model estimates. Do not overwrite original observations with rebinned estimates. Preserve inherited traversal plane and actual relationship identities. Integrate through established scoped probability and coordinate mathematics.

I03 next: compound uncertain constraints, joint feasibility, original evidence and conflict certificates. I04 hybrid Delta reconstruction, I05 succession, I06 integrated workflow benchmark remain staged.

## 6. Verification and reproduction

114,650 repeated checks passed in-session, including 9000 exact event comparisons and 8,000 inverse original-cell queries. Counts: {"mass fits unsigned 16-bit word":40000,"joint payload exact length":1000,"marginal payload exact length":1000,"joint source packet lossless":1000,"marginal packet lossless":1000,"direct model mass conservation":1000,"chained model mass conservation":1000,"source-preserving bounds equal exhaustive support oracle":9000,"truth covered by support bounds":27000,"lossy context ablation cannot narrow admissible interval":18000,"inverse return original probability range determined":8000,"anchored original range return":1000,"repeated round-trip mass conservation":3000,"context-independent control exact":2250,"small exact allocation extrema attained":400}. Maximum residuals: {"mass fits unsigned 16-bit word":0,"joint payload exact length":0,"marginal payload exact length":0,"joint source packet lossless":0,"marginal packet lossless":0,"direct model mass conservation":2.220446049250313e-16,"chained model mass conservation":2.220446049250313e-16,"source-preserving bounds equal exhaustive support oracle":0,"truth covered by support bounds":0,"lossy context ablation cannot narrow admissible interval":0,"inverse return original probability range determined":0,"anchored original range return":5.551115123125783e-17,"repeated round-trip mass conservation":4.440892098500626e-16,"context-independent control exact":0,"small exact allocation extrema attained":0}. First invocation finished the numerical exercise but failed when generating the report due to an out-of-scope K variable; corrected to r.K and reran successfully. Experimental support, prime boundaries, generators, contexts, shifts, query mix and budgets are provisional. No independent standalone execution, live site deployment, empirical physical validation or actual computational performance measurements.

```js
function exercise(){
 const D=32,H=4,K=8,rep=250,regimes=["inverse","shared","correlated","independent"],A=[0,2,3,5,7,11,17,23,32],B=[0,4,8,12,16,20,24,28,32],C=[0,1,6,10,15,19,25,29,32];
 const range=n=>Array.from({length:n},(_,i)=>i),sum=a=>a.reduce((s,v)=>s+v,0),cells=E=>E.slice(0,-1).map((a,i)=>range(E[i+1]-a).map(j=>a+j)),mod=x=>((x%D)+D)%D,TV=(a,b)=>sum(a.map((x,i)=>Math.abs(x-b[i])))/2;
 const counts={},errors={};function check(k,e,t=1e-10){if(!Number.isFinite(e)||e>t)throw Error(k+": "+e);counts[k]=(counts[k]||0)+1;errors[k]=Math.max(errors[k]||0,e)}
 let seed=0x51493232;function rand(){seed=(seed+0x6D2B79F5)>>>0;let t=seed;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}
 const cA=cells(A),cB=cells(B),cC=cells(C),aggregate=(w,cc)=>cc.map(c=>sum(c.map(x=>w[x]))),jointAggregate=(w,cc)=>w.map(v=>aggregate(v,cc)),marginal=m=>range(m[0].length).map(i=>sum(m.map(a=>a[i]))),rotate=(w,s)=>range(D).map(x=>w[mod(x-s)]),push=(w,s)=>w.map((v,h)=>rotate(v,s[h])),expand=(m,cc)=>{const w=Array(D).fill(0);for(let i=0;i<K;i++)for(const x of cc[i])w[x]=m[i]/cc[i].length;return w},expandJoint=(m,cc)=>m.map(v=>expand(v,cc)),remap=(m,from,to,sh)=>jointAggregate(push(expandJoint(m,from),sh),to);
 function encode(m){const out=new Uint8Array(m.length*2);for(let i=0;i<m.length;i++){check("mass fits unsigned 16-bit word",m[i]>=0&&m[i]<65536&&Number.isInteger(m[i])?0:1,0);out[2*i]=m[i]&255;out[2*i+1]=m[i]>>>8}return out}
 const decode=p=>range(p.length/2).map(i=>p[2*i]|(p[2*i+1]<<8));
 function bounds(m,shifts,event,kind,t1,t2){
  let lo=0,hi=0;
  for(let h=0;h<H;h++)for(let i=0;i<K;i++){
   let yes=false,no=false;
   for(const x of cA[i]){
    const alternatives=kind==="exact"?[shifts[h]]:kind==="forgotAssociation"?shifts:t2.map(v=>mod(t1[h]+v));
    for(const s of alternatives){if(event[mod(x+s)])yes=true;else no=true}
   }
   if(!no)lo+=m[h][i];if(yes)hi+=m[h][i];
  }return [lo,hi]
 }
 function exhaustive(m,sh,event){
  let lo=0,hi=0;
  for(let h=0;h<H;h++)for(let i=0;i<K;i++){
   const feasible=cA[i].map(x=>+event[mod(x+sh[h])]);
   lo+=m[h][i]*Math.min(...feasible);hi+=m[h][i]*Math.max(...feasible);
  }return [lo,hi]
 }
 function fixture(kind){
  let t1=range(H).map(()=>Math.floor(D*rand())),t2=range(H).map(()=>Math.floor(D*rand()));
  if(kind==="inverse")t2=t1.map(x=>mod(-x));
  if(kind==="independent"){t1=Array(H).fill(t1[0]);t2=Array(H).fill(t2[0])}
  const w=range(H).map(h=>range(D).map(x=>{
   if(kind!=="correlated")return Math.floor(12*rand())+1;
   const center=mod(5+7*h),dist=Math.min(mod(x-center),mod(center-x));return 1+Math.floor(2*rand())+(dist<=2?20+Math.floor(30*rand()):0);
  }));return {t1,t2,sh:t1.map((x,h)=>mod(x+t2[h])),w}
 }
 const results={};let eventN=0;
 for(const kind of regimes){
  const v={fixtures:rep,events:0,width:{exact:0,forgotAssociation:0,independentLegs:0},exactZero:0,extra:{forgotAssociation:0,independentLegs:0},directTV:0,chainedTV:0,chainVsDirect:0,returnTV:{1:0,5:0,20:0},anchoredReturnTV:0,exactReturnWidth:0,independentReturnWidth:0,pointOutsideExact:{direct:0,chained:0}};
  for(let t=0;t<rep;t++){
   const {t1,t2,sh,w}=fixture(kind),m=jointAggregate(w,cA),total=sum(m.flat()),orig=marginal(m).map(x=>x/total),p=encode(m.flat()),mp=encode(marginal(m));
   check("joint payload exact length",Math.abs(p.byteLength-64),0);check("marginal payload exact length",Math.abs(mp.byteLength-16),0);
   check("joint source packet lossless",Math.max(...decode(p).map((x,i)=>Math.abs(x-m.flat()[i]))),0);
   check("marginal packet lossless",Math.max(...decode(mp).map((x,i)=>Math.abs(x-marginal(m)[i]))),0);
   const truth=marginal(jointAggregate(push(w,sh),cC)).map(x=>x/total);
   const direct=marginal(remap(m,cA,cC,sh)).map(x=>x/total);
   const intermediate=remap(m,cA,cB,t1),chained=marginal(remap(intermediate,cB,cC,t2)).map(x=>x/total);
   check("direct model mass conservation",Math.abs(sum(direct)-1));check("chained model mass conservation",Math.abs(sum(chained)-1));
   v.directTV+=TV(direct,truth)/rep;v.chainedTV+=TV(chained,truth)/rep;v.chainVsDirect+=TV(direct,chained)/rep;
   const start=Math.floor(D*rand()),len=1+Math.floor((D-1)*rand()),query=range(D).map(x=>mod(x-start)<len),events=[...cC.map(c=>range(D).map(x=>c.includes(x))),query];
   for(let e=0;e<events.length;e++){
    const ev=events[e],b0=bounds(m,sh,ev,"exact",t1,t2),b1=bounds(m,sh,ev,"forgotAssociation",t1,t2),b2=bounds(m,sh,ev,"independentLegs",t1,t2),oracle=exhaustive(m,sh,ev),actual=sum(push(w,sh).flatMap(a=>a.map((x,i)=>ev[i]?x:0)));
    check("source-preserving bounds equal exhaustive support oracle",Math.max(...b0.map((x,i)=>Math.abs(x-oracle[i]))),0);
    for(const b of [b0,b1,b2])check("truth covered by support bounds",Math.max(0,b[0]-actual,actual-b[1]),0);
    for(const b of [b1,b2])check("lossy context ablation cannot narrow admissible interval",Math.max(0,b[0]-b0[0],b0[1]-b[1]),0);
    if(kind==="independent")check("context-independent control exact",Math.max(...b0.map((x,i)=>Math.abs(x-b1[i])),...b0.map((x,i)=>Math.abs(x-b2[i]))),0);
    if(e<K){v.pointOutsideExact.direct+=+(direct[e]<b0[0]/total-1e-12||direct[e]>b0[1]/total+1e-12);v.pointOutsideExact.chained+=+(chained[e]<b0[0]/total-1e-12||chained[e]>b0[1]/total+1e-12)}
    const widths=[b0,b1,b2].map(b=>(b[1]-b[0])/total);for(const [i,key] of ["exact","forgotAssociation","independentLegs"].entries())v.width[key]+=widths[i];
    v.exactZero+=+(widths[0]===0);v.extra.forgotAssociation+=+(widths[1]>widths[0]+1e-12);v.extra.independentLegs+=+(widths[2]>widths[0]+1e-12);v.events++;eventN++;
   }
   const inv=t1.map(x=>mod(-x)),z=range(H).map(()=>0);
   for(const ev0 of cA){const ev=range(D).map(x=>ev0.includes(x)),exact=bounds(m,z,ev,"exact",t1,inv),bad=bounds(m,z,ev,"independentLegs",t1,inv);check("inverse return original probability range determined",exact[1]-exact[0],0);v.exactReturnWidth+=(exact[1]-exact[0])/total/(rep*K);v.independentReturnWidth+=(bad[1]-bad[0])/total/(rep*K)}
   const back=marginal(remap(m,cA,cA,z)).map(x=>x/total);v.anchoredReturnTV+=TV(back,orig)/rep;check("anchored original range return",TV(back,orig));
   let q=m;
   for(let j=1;j<=20;j++){
    q=remap(remap(q,cA,cB,t1),cB,cA,inv);
    if(j===1||j===5||j===20){const out=marginal(q).map(x=>x/total);v.returnTV[j]+=TV(out,orig)/rep;check("repeated round-trip mass conservation",Math.abs(sum(out)-1))}
   }
  }
  for(const key of Object.keys(v.width))v.width[key]/=v.events;
  v.exactZeroRate=v.exactZero/v.events;v.extraRate=Object.fromEntries(Object.entries(v.extra).map(([k,x])=>[k,x/v.events]));results[kind]=v
 }
 for(let a=0;a<=4;a++)for(let b=0;b<=4;b++)for(let mask=0;mask<16;mask++){
  const masses=[a,b],inEvent=range(4).map(i=>!!(mask&(1<<i)));let l=0,u=0,min=Infinity,max=-Infinity;
  for(let i=0;i<2;i++){const f=inEvent.slice(i*2,i*2+2);if(f.every(Boolean))l+=masses[i];if(f.some(Boolean))u+=masses[i]}
  for(let x=0;x<=a;x++)for(let y=0;y<=b;y++){const v=sum([x,a-x,y,b-y].map((z,i)=>inEvent[i]?z:0));min=Math.min(min,v);max=Math.max(max,v)}
  check("small exact allocation extrema attained",Math.max(Math.abs(l-min),Math.abs(u-max)),0);
 }
 return {seed:"0x51493232",D,H,K,A,B,C,rep,regimes,fixtures:rep*regimes.length,eventN,results,payload:{jointBytes:64,marginalBytes:16},counts,errors,assertions:sum(Object.values(counts))};
}
console.log(JSON.stringify(exercise(),null,2));
```
