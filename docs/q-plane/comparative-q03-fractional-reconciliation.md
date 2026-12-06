# Q03 — fractional progression reconciliation, conservation and history

Research continuation, December 2026 Alaska. Base revision 1f5fe7fca92053ae76a5db7d890dbe3f8dce5738. [Comparative register](comparative-mathematics-research-register.md) · [Foundational specification](../q-plane-math-theory.md) · [Joint probability transport](referential-consistency-and-joint-transport.md) · [Joint-range observability](quantum-measurement-and-joint-range-observability.md).

Status: exact ordinary rational interpolation and conservative probability remapping, with proposed Q provenance conventions and executed abstract tests. No physical model, radiological prediction, new probability law or prime-specific advantage established. The progressions, synthetic densities and test geometry are illustrative choices.

## 1. Preserve the distinction between coordinate conversion and range conversion

The original Q convention assigns a fractional index i+(r-r_i)/(r_(i+1)-r_i) on a strictly increasing progression. Retain branch, source/return identity, frame, units and progression mode; different modes (prime radii, sums, powers, reciprocal coordinates) are not interchangeable. A fractional index is not a fractional prime. In this exercise index i is one-based. Reciprocal grids are sorted by increasing radius for numerical interpolation; original traversal order/branch identity must be retained separately. Require a common underlying scalar coordinate and compatible units; reject points outside a shared domain instead of silently clipping or extrapolating. No claim is made about adding angles or incompatible physical frames.

Define E_P(t) by piecewise linear interpolation of radius at fractional index t, and I_P(r)=E_P^(-1)(r). For strictly increasing grids they are inverse on their domains. Conversion T_AB=I_B o E_A gives T_BC o T_AB=T_AC wherever the common coordinate lies in all relevant domains, and T_BA o T_AB=identity. These are exact identities for the declared coordinate chart, not a new arithmetic on physical relationships. Rounding to a node destroys information. Fractions remain exact for rational grid values and rational inputs; arbitrary real exponents need an appropriate real-number or interval representation. Arithmetic on fractional indices from different charts is not automatically meaningful.

Example 7 in progression [2,5,11,17,23] has index 7/3 = 2+1/3. Executed 2000 random rational coordinates on four increasing finite grids and their increasing reciprocal grids: exact inverse, direct versus mediated conversion, exact round trip, conventional floating interpolation agreement and domain checks. Nearest-index rounding (deliberately lossy baseline) has RMSE 11.3696% of the common domain span and maximum 38.3810% in these fixtures. No benefit specific to primality; this is ordinary piecewise-linear coordinate conversion.

## 2. Probability range reconciliation

For a partition F of a common scalar domain, let cell masses m_i be known. Adopt the *additional assumption* of uniform density within each source cell in that scalar coordinate. For destination cell T_j, the conservative transfer is

    q_j = sum_i m_i * length(F_i intersect T_j)/length(F_i).

The weights sum to one for each source cell when the destination partition exhausts the same domain; probability mass and nonnegativity are preserved. This is the ordinary one-dimensional first-order conservative remapping formula, not a new Q-specific algorithm. An equivalent conventional implementation linearly interpolates the cumulative mass at the destination boundaries, then takes differences. See [ESMF regridding methods](https://earthsystemmodeling.org/regrid/) for the established overlap-based method. The choice of uniform-within-cell measure matters; uniform in radius is not necessarily uniform in angle, volume or a different nonlinear chart. This is scalar interval bookkeeping only.

If within-cell distribution is unknown, do not assume an exact fractional split. Under the stated finite-support model, sharp individual event limits are L_j=sum of masses of cells contained entirely in T_j, U_j=sum of masses of cells intersecting T_j. For half-open continuous partitions and unrestricted probability measures with possible atoms, boundary membership must be specified explicitly; the benchmark uses integer tick cells with a finite midpoint support, so positive overlap is equivalent to at least one shared support point. Individual interval extrema may not be jointly attainable. Preserve the joint transfer constraints and original observation provenance. No renormalization of missing tails or unclassified support.

## 3. Exact rational arithmetic does not make coarse rebinning reversible

For source edges [0,2,4], masses [1,0], and target edges [0,1,3,4], the uniform-density rule yields ["1/2","1/2","0/1"]. Rebin the resulting target histogram back to the source, assuming uniformity *again* within its new cells: ["3/4","1/4"]. These fractions are exact. The lost distinction is which part of the middle target interval originally had mass, not roundoff.

In general the overlap matrices for distinct partitions are not inverses and their composition through an intermediate partition need not equal the direct overlap matrix. Replacing the density after each translation with a new piecewise-constant approximation is an information-losing projection. Repeated translations can accumulate distortion despite total mass conservation.

| Round trips | Mass in first source cell | TV from original |
|---:|---:|---:|
| 0 | 1/1 | 0.0000% |
| 1 | 3/4 | 25.0000% |
| 2 | 5/8 | 37.5000% |
| 3 | 9/16 | 43.7500% |
| 4 | 17/32 | 46.8750% |
| 5 | 33/64 | 48.4375% |
| 6 | 65/128 | 49.2188% |
| 7 | 129/256 | 49.6094% |
| 8 | 257/512 | 49.8047% |

If the original piecewise-constant density is the *declared model*, retain its source cells/masses (or their common refinement with correctly allocated subcell masses) and compute each requested view directly. This prevents further information loss from repeated rebinning of the assumed density. It does not recover the true within-cell distribution. If only original masses are known without a density assumption, preserve constraints on refinement masses rather than inventing point values. This is proposed Q provenance-preserving reconciliation; ordinary source-preserving data structures can do the same.

## 4. Executed comparative experiment

Seed 0x51463033, Mulberry32. Common integer coordinate domain [0,152] and one midpoint per unit interval. Eight source cells for each partition: prime-scaled edges [0,16,24,40,56,88,104,136,152] (zero and primes multiplied by eight, up to 19); equal-width [0,19,38,57,76,95,114,133,152]. Fixed nonuniform destination B=[0,7,29,47,67,91,112,133,152] and third C=[0,12,31,49,73,83,107,139,152]. Each source/family combination has 300 independent positive integer-weight distributions. Families: source-cell constant (different generating density aligned to each source; not a fair cross-partition comparison), smooth sinusoidal exponential density sampled/rounded at each midpoint, sparse four-peak distribution with positive background. The smooth and sparse draws have the same generating rules across source grids, but different random realizations; comparisons are descriptive, not paired significance tests. Source masses and independently known fine-support truth are aggregated from the same fixture.

Compare ordinary floating overlap, linear-CDF differences, exact rational overlap and a deliberately coarse midpoint allocation baseline. Exact rational one-step results are checked against floating arithmetic. Fine truth is used for evaluation only. All methods receive the same source masses. Report mean total variation (TV = half the L1 difference of normalized probability vectors) from true destination masses. Smaller is better.

| Family | Source | Overlap TV | Linear CDF TV | Midpoint TV | Mean sharp cell interval width |
|---|---|---:|---:|---:|---:|
| cellConstant | prime | 0.0000% | 0.0000% | 16.5787% | 23.6519% |
| cellConstant | uniform | 0.0000% | 0.0000% | 23.3313% | 18.7166% |
| smooth | prime | 5.1287% | 5.1287% | 15.8365% | 23.2689% |
| smooth | uniform | 2.9637% | 2.9637% | 22.4477% | 18.5296% |
| sparsePeaks | prime | 26.3944% | 26.3944% | 25.0495% | 23.7012% |
| sparsePeaks | uniform | 22.0785% | 22.0785% | 24.2029% | 18.6623% |

Both conventional conservative implementations agree within numerical tolerance; the exact variant has exact mass conservation, but gives the same inference under the same density assumption. On cell-constant fixtures direct remapping is exact (with midpoint support and integer boundaries). Smooth and spiky fixtures reveal model error not repairable by increased arithmetic precision. Sharp intervals retain valid uncertainty in all exercised cases. No universal prime advantage: different spacing changes what can be resolved. Actual RAM/runtime and alternative higher-order reconstruction methods not benchmarked.

## 5. Repeated conversion results

Source A→B→A, repeated 1, 5, 20 times, discarding the original within-cell representation after each step. Also compare A→C directly with A→B→C using the successive reconstructed histograms. TV is measured against the initial source masses or the direct C representation, respectively.

| Family | Source | 1 round trip | 5 | 20 | Chained vs direct C | Anchored original round trip |
|---|---|---:|---:|---:|---:|---:|
| cellConstant | prime | 10.5149% | 17.7778% | 21.3329% | 4.7366% | 0.0000% |
| cellConstant | uniform | 10.6425% | 16.2915% | 19.1967% | 3.9096% | 0.0000% |
| smooth | prime | 6.6295% | 17.9836% | 29.5173% | 3.5081% | 0.0000% |
| smooth | uniform | 5.8083% | 15.7391% | 25.8894% | 2.4670% | 0.0000% |
| sparsePeaks | prime | 22.8618% | 38.4937% | 45.8562% | 10.1251% | 0.0000% |
| sparsePeaks | uniform | 20.9604% | 33.6961% | 40.7399% | 7.4954% | 0.0000% |

An anchored original view retains the original distribution model by construction; this requires retaining original information, not an equal-storage victory over an overwritten histogram. Mean source-round-trip error increases in these chosen tests; monotonic TV distance from the initial distribution is not asserted generally. All intermediate transfers retained total mass. Largest exact one-step rational denominator length observed: 21 bits (not actual memory use). Preserve original observation ID, range partition, chosen base measure, assumptions, frame, and transformation lineage. Distinguish an exact chart conversion, inferred allocation, marginalization and observed state change.

## 6. Q03 conclusion and next investigation

Exact scalar chart reconciliation works, but is conventional rational interpolation. Range reconciliation by overlap is equivalent to standard conservative remapping and cannot recover unknown subcell structure. Retaining original range information or joint constraints is useful for Q referential identity and exclusion, but no exclusive advantage is established. This does not yet define full signed branch addition, angular composition or a fractional prime number system. Next Q04: prime-product holonomy versus ordinary spherical geometry, emphasizing inversion conditioning, reciprocal identities and prime/nonprime comparisons.

39,203 repeated mathematical checks passed. Counts: {"exact rational inverse":2000,"exact conversion composition":2000,"exact round trip":2000,"ordinary linear chart agrees":2000,"outside coordinate explicit":1,"outside index explicit":1,"exact probability conservation":1800,"floating probability conservation":1800,"nonnegative transfer":1800,"CDF and overlap equivalence":1800,"rational and floating overlap agree":1800,"exact recovery on declared cell-constant family":600,"sharp event interval contains truth":14400,"round trip mass conservation":5400,"anchored original view exact":1800,"exact round trip not inverse":1}. Largest residuals: {"exact rational inverse":0,"exact conversion composition":0,"exact round trip":0,"ordinary linear chart agrees":1.7763568394002505e-15,"outside coordinate explicit":0,"outside index explicit":0,"exact probability conservation":0,"floating probability conservation":3.3306690738754696e-16,"nonnegative transfer":0,"CDF and overlap equivalence":2.220446049250313e-16,"rational and floating overlap agree":1.1102230246251565e-16,"exact recovery on declared cell-constant family":7.28583859910259e-17,"sharp event interval contains truth":0,"round trip mass conservation":6.661338147750939e-16,"anchored original view exact":5.551115123125783e-17,"exact round trip not inverse":0}. All tests are abstract and synthetic, not empirical physical observations. Independent standalone execution, actual storage/runtime and live website deployment remain unverified.

## Reproduction

```js
function exercise(){
 const counts={},errors={};function check(k,e,t=1e-11){if(!Number.isFinite(e)||e>t)throw Error(k+": "+e);counts[k]=(counts[k]||0)+1;errors[k]=Math.max(errors[k]||0,e)}
 let seed=0x51463033;function rand(){seed=(seed+0x6D2B79F5)>>>0;let t=seed;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}
 const gcd=(a,b)=>{a=a<0n?-a:a;b=b<0n?-b:b;while(b){[a,b]=[b,a%b]}return a},R=(n,d=1n)=>{n=BigInt(n);d=BigInt(d);if(!d)throw Error("zero denominator");if(d<0n){n=-n;d=-d}const g=gcd(n,d);return [n/g,d/g]},add=(a,b)=>R(a[0]*b[1]+b[0]*a[1],a[1]*b[1]),neg=a=>[-a[0],a[1]],sub=(a,b)=>add(a,neg(b)),mul=(a,b)=>R(a[0]*b[0],a[1]*b[1]),div=(a,b)=>R(a[0]*b[1],a[1]*b[0]),cmp=(a,b)=>a[0]*b[1]-b[0]*a[1],eq=(a,b)=>cmp(a,b)===0n,num=a=>Number(a[0])/Number(a[1]),str=a=>a[0]+"/"+a[1],sum=a=>a.reduce((s,v)=>s+v,0),rsum=a=>a.reduce(add,R(0)),tv=(a,b)=>sum(a.map((v,i)=>Math.abs(v-b[i])))/2;
 function coordinate(P,x){if(cmp(x,P[0])<0n||cmp(x,P[P.length-1])>0n)return null;let i=0;while(i<P.length-2&&cmp(x,P[i+1])>0n)i++;return add(R(i+1),div(sub(x,P[i]),sub(P[i+1],P[i])))}
 function radius(P,t){if(cmp(t,R(1))<0n||cmp(t,R(P.length))>0n)return null;let i=Number(t[0]/t[1])-1;i=Math.min(P.length-2,i);return add(P[i],mul(sub(t,R(i+1)),sub(P[i+1],P[i])))}
 const charts=[[2,3,5,7,11,13,17,19,23],[2,5,11,17,23],[2,7,13,19,23],[2,4,9,15,20,23]].map(p=>p.map(x=>R(x)));
 const reciprocal=charts.map(p=>p.map(x=>div(R(1),x)).reverse());
 let nearestSquared=0,nearestMax=0,nearestN=0;
 for(let i=0;i<2000;i++){
  const P=i%2?charts:reciprocal,x=i%2?R(200+Math.floor(rand()*2101),100):R(100+Math.floor(rand()*1051),2300);
  const [a,b,c]=[0,1,2].map(()=>P[Math.floor(rand()*P.length)]);
  const ta=coordinate(a,x),tb=coordinate(b,x),tc=coordinate(c,x);
  if(!ta||!tb||!tc)throw Error("fixture outside domain");
  check("exact rational inverse",eq(radius(a,ta),x)?0:1,0);
  check("exact conversion composition",eq(coordinate(c,radius(b,coordinate(b,radius(a,ta)))),tc)?0:1,0);
  check("exact round trip",eq(coordinate(a,radius(b,tb)),ta)?0:1,0);
  const bf=b.map(num),xf=num(x);let j=0;while(j<bf.length-2&&xf>bf[j+1])j++;
  const conventional=j+1+(xf-bf[j])/(bf[j+1]-bf[j]);check("ordinary linear chart agrees",Math.abs(conventional-num(tb)));
  const nearest=b[Math.max(0,Math.min(b.length-1,Math.round(num(tb))-1))],relativeErr=Math.abs(num(sub(nearest,x)))/(num(b[b.length-1])-num(b[0]));nearestSquared+=relativeErr**2;nearestMax=Math.max(nearestMax,relativeErr);nearestN++;
 }
 check("outside coordinate explicit",coordinate(charts[0],R(1))===null?0:1,0);
 check("outside index explicit",radius(charts[0],R(0))===null?0:1,0);
 const exampleIndex=str(coordinate(charts[1],R(7)));
 const L=152,A=[0,16,24,40,56,88,104,136,152],U=Array.from({length:9},(_,i)=>19*i),B=[0,7,29,47,67,91,112,133,152],C=[0,12,31,49,73,83,107,139,152];
 const overlap=(a,b,c,d)=>Math.max(0,Math.min(b,d)-Math.max(a,c));
 const cells=E=>E.slice(0,-1).map((v,i)=>[v,E[i+1]]);
 const aggregate=(w,E)=>cells(E).map(([a,b])=>sum(w.slice(a,b)));
 const remap=(m,F,T)=>cells(T).map(([c,d])=>sum(cells(F).map(([a,b],i)=>m[i]*overlap(a,b,c,d)/(b-a))));
 const exact=(m,F,T)=>cells(T).map(([c,d])=>rsum(cells(F).map(([a,b],i)=>mul(m[i],R(overlap(a,b,c,d),b-a)))));
 const cdf=(m,F,T)=>{const cum=[0];for(const v of m)cum.push(cum[cum.length-1]+v);function at(x){let i=0;while(i<F.length-2&&x>F[i+1])i++;return cum[i]+m[i]*(x-F[i])/(F[i+1]-F[i])}return T.slice(1).map((v,i)=>at(v)-at(T[i]))};
 const midpoint=(m,F,T)=>{const out=Array(T.length-1).fill(0);for(let i=0;i<m.length;i++){const x=(F[i]+F[i+1])/2;let j=0;while(j<T.length-2&&x>=T[j+1])j++;out[j]+=m[i]}return out};
 function bounds(m,F,T){return cells(T).map(([c,d])=>{let lo=0,hi=0;for(const [i,[a,b]] of cells(F).entries()){if(a>=c&&b<=d)lo+=m[i];if(overlap(a,b,c,d)>0)hi+=m[i]}return [lo,hi]})}
 const families=["cellConstant","smooth","sparsePeaks"],sources={prime:A,uniform:U},N=300;
 const summary={};let largestExactDenominatorBits=0;
 for(const family of families){summary[family]={};
  for(const [key,F] of Object.entries(sources)){
   const v={directTV:0,cdfTV:0,midpointTV:0,meanBoundWidth:0,cycles:{1:0,5:0,20:0},chainedVsDirectTV:0,anchoredRoundTripTV:0,exactOneStepError:0};
   for(let t=0;t<N;t++){
    let w=Array(L).fill(0);
    if(family==="cellConstant"){for(const [a,b] of cells(F)){const z=1+Math.floor(99*rand());for(let i=a;i<b;i++)w[i]=z}}
    else if(family==="smooth"){const phi=2*Math.PI*rand(),k=.5+2*rand();w=w.map((_,i)=>Math.round(100*Math.exp(k*Math.sin(2*Math.PI*(i+.5)/L+phi))))}
    else{w=w.map(()=>1+Math.floor(3*rand()));for(let j=0;j<4;j++){const k=Math.floor(L*rand());w[k]+=200+Math.floor(800*rand())}}
    const total=sum(w),counts=aggregate(w,F),m=counts.map(x=>x/total),truth=aggregate(w,B).map(x=>x/total),q=remap(m,F,B),c=cdf(m,F,B),p=midpoint(m,F,B),ex=exact(counts.map(x=>R(x,total)),F,B);
    check("exact probability conservation",eq(rsum(ex),R(1))?0:1,0);
    check("floating probability conservation",Math.abs(sum(q)-1));check("nonnegative transfer",Math.max(0,-Math.min(...q)));
    check("CDF and overlap equivalence",Math.max(...q.map((x,i)=>Math.abs(x-c[i]))));
    const diff=Math.max(...q.map((x,i)=>Math.abs(x-num(ex[i]))));check("rational and floating overlap agree",diff);v.exactOneStepError=Math.max(v.exactOneStepError,diff);
    for(const e of ex)largestExactDenominatorBits=Math.max(largestExactDenominatorBits,e[1].toString(2).length);
    if(family==="cellConstant")check("exact recovery on declared cell-constant family",tv(q,truth));
    const lim=bounds(m,F,B);for(let j=0;j<lim.length;j++)check("sharp event interval contains truth",Math.max(0,lim[j][0]-truth[j],truth[j]-lim[j][1]));
    v.directTV+=tv(q,truth)/N;v.cdfTV+=tv(c,truth)/N;v.midpointTV+=tv(p,truth)/N;v.meanBoundWidth+=sum(lim.map(x=>x[1]-x[0]))/lim.length/N;
    const directC=remap(m,F,C),chainC=remap(q,B,C);v.chainedVsDirectTV+=tv(directC,chainC)/N;
    let cur=m;for(let j=1;j<=20;j++){cur=remap(remap(cur,F,B),B,F);if(j===1||j===5||j===20){v.cycles[j]+=tv(m,cur)/N;check("round trip mass conservation",Math.abs(sum(cur)-1))}}
    // Preserve original cells and masses; evaluate the original partition directly.
    const back=remap(m,F,F);v.anchoredRoundTripTV+=tv(back,m)/N;check("anchored original view exact",tv(back,m));
   }
   summary[family][key]=v;
  }
 }
 const simpleF=[0,2,4],simpleT=[0,1,3,4],m=[R(1),R(0)],q=exact(m,simpleF,simpleT),back=exact(q,simpleT,simpleF);check("exact round trip not inverse",eq(back[0],R(3,4))&&eq(back[1],R(1,4))?0:1,0);
 let cur=m;const cycleExample=[];for(let i=0;i<=8;i++){cycleExample.push({cycle:i,masses:cur.map(str),first:num(cur[0]),tv:num(sub(R(1),cur[0]))});cur=exact(exact(cur,simpleF,simpleT),simpleT,simpleF)}
 const count=Object.values(counts).reduce((a,b)=>a+b,0);
 return {seed:"0x51463033",chart:{fixtures:2000,exampleIndex,nearestNormalizedRMSE:Math.sqrt(nearestSquared/nearestN),nearestMaxNormalizedError:nearestMax},partitions:{prime:A,uniform:U,destination:B,third:C,domain:L},families,fixturesPerFamilyAndSource:N,summary,largestExactDenominatorBits,example:{forward:q.map(str),back:back.map(str),cycleExample},counts,errors,assertions:count};
}
console.log(JSON.stringify(exercise(),null,2));
```
