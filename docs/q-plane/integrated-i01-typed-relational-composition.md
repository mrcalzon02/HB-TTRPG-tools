# I01 — integrated Q record, typed partial composition and shared referential constraints

Research continuation, 2026-12-06 Alaska. Base revision 2f3bab1881eaf15704cda412d21b949de2f31e1b. [Completed comparative register](comparative-mathematics-research-register.md) · [Foundation](../q-plane-math-theory.md) · [Q03 fractional reconciliation](comparative-q03-fractional-reconciliation.md) · [Q09 collective dependence](comparative-q09-distributed-referentials.md) · [Q11 constraint networks](comparative-q11-compound-relational-networks.md).

Status: proposed integration specification and executed finite-relation exercise. All mathematics uses established typed relations, natural joins, projection and finite reachability. No exclusive Q mathematical or prime-specific advantage, physical interaction law, radiological model, material calculation, particle trajectory, or physical validation. The synthetic states are arbitrary dimensionless finite labels, not the four historical branches or actual physical observations.

## 1. Integrated research program

| Track | Objective | Status |
|---|---|---|
| I01 | Typed Q object, partial arithmetic, shared-context composition | First pass executed here |
| I02 | Source-preserving frame and range transformations with joint uncertainty | Next |
| I03 | Compound uncertain constraints, exact feasibility and conflict certificates | Staged |
| I04 | Hybrid Delta reconstruction with independently justified bounds and model uncertainty | Staged |
| I05 | Temporal model adequacy, succession and validation | Staged |
| I06 | Integrated workflow comparison with matched information, actual bytes, runtime and memory | Staged |

## 2. Proposed integrated Q record (research convention, not a final schema)

Q=(S,E,F,P,G,U,C,H). S and E are source/terminal attachment identities, including their branches, progression/index, and provenance; F specifies actual originating frame/plane, units and epoch; P stores the declared prime progression and its mapping (never conflate radius, sum, reciprocal, or power conventions); G stores the observed or candidate geometry (Strange Entry, signed Delta relative to the inherited traversal plane, maximum absolute Delta, peak B and other shape descriptors); U stores admissible sets and joint probability information with declared support and conditioning; C stores typed constraints and distinct coherence descriptors; H stores ordered observation and derivation history. Missing or uncertain information must remain explicit. A numerical summary is not a substitute for identity. This is a proposed record architecture, not an implemented complete solver or a new axiomatic field.

Preserve original owner requirements: four signed tangential/receding branches; direct same-family self-reference within one progression prohibited without a nonzero parasitic Delta; branch polarity, reciprocal range and Delta sign independent. Do not silently permit a prohibited link, even if a numerical result is zero. Q2 geometric peak B and originating traversal plane are not redefined by this exercise.

Separate the mathematical boundary state type from the record of a geometric link. A boundary type includes attachment identity, branch, progression, frame, epoch, quantity/units and shared-context namespace. Composition requires matching intermediate state types or a separately specified and validated translation relation. Incompatible/missing types mean an undefined operation, not an empty feasible set. A conversion across progressions or frames must use its own assumptions, preserve provenance and not silently equate indices. The tested type checker requires exact equality of the eight illustrative fields. It does not implement conversion bridges, unit algebra, geometry validation or all four-branch admissibility rules.

Result classifications: undefined (type/operation requirements not met); contradictory (well-typed but no admissible joint assignment); feasible with a determined query; feasible with multiple query answers. Probability requires a separate justified measure. A direct geometric same-family self-link is distinct from the internal identity relation used as a neutral algebraic operation. A composite path returning to its original attachment is not automatically an admissible single Delta half-wave. Preserve the constituent path and any geometry-specific constraints.

## 3. Typed relational composition and shared context

For boundary-state domains A,B,C and a shared context variable h in a finite domain H, define R_AB subset A x B x H and R_BC subset B x C x H. The proposed admissibility operator is

    (R_BC o R_AB)(a,c,h) iff exists b: R_AB(a,b,h) and R_BC(b,c,h).

This is ordinary relational composition within each fixed context (implemented as Boolean matrix multiplication). It is associative when intermediate types match and all shared context variables have the same scope and meaning. Proof: either parenthesization of three relations asserts existence of the same two intermediate variables satisfying the same conjunction under the same h. Internal identity I_A(a,a',h) iff a=a' is a neutral operation. It is not a permission to introduce a forbidden original Q self-reference. Converse reverses order of composition; a general relation is not invertible. An admissible composition is a relation over endpoints, not a guarantee of a valid single geometric arc or a unique path. Preserve original edge records and derivation lineage separately; the endpoint/context relation itself is not lossless path history.

Forgetting the context is existential projection pi(R)(a,b) iff exists h R(a,b,h). Then

    pi(R_BC o R_AB) subseteq pi(R_BC) o pi(R_AB).

Proof: a shared h witness for both edges is also a witness for each separately; the converse need not hold because separate existential choices may disagree. Equality holds, for example, if all edges are independent of h and H is nonempty. More generally preserve a common variable until its last use (standard natural join and variable elimination). This is not a new algebra. If multiple independent or correlated context variables exist, use correctly scoped joint constraints rather than treating all occurrences as one variable. This test uses exactly one shared finite context. In Q terminology h can represent an abstract uncertain reference label; no physical state or force is inferred.

Counterexample on residues modulo four: h in {0,1}; B=A+h and C=B+h. With A=0 and the same h, C in {0,2}; independent early projection admits {0,1,2}. C=1 has a witness only if different contexts are allowed on the two edges, contrary to the model. The residue states are arbitrary finite labels, not angular degrees. A reachability certificate can show, for each h, the set of possible intermediate states and that the requested endpoint is excluded. This is a checked impossibility under the declared model, not proof of which observation is wrong.

## 4. Executed comparative protocol

Seed 0x51493131, Mulberry32. D=4 possible values per state; H=4 contexts; lengths 2, 3, 4; 160 independent fixtures per network family and length. 1920 networks, each with all 16 endpoint queries. Each link is a Boolean H-by-D-by-D relation. Four synthetic families:
- sparse: each triple independently admitted with probability .28;
- shift: for each h,a one allowed next state b=(a+h+offset) mod 4, offset independently drawn for each edge;
- incompatibleContext: first edge only supports h=0, second h=1, other edges all h; all use per-edge modular shifts. This is deliberately globally inconsistent by construction;
- contextIndependent: each link draws the same random four-bit output mask per source state for every context. This is a control in which dropping h is harmless.

Compare (1) proposed typed context-retaining fiber composition, (2) conventional exact natural-join enumeration of all intermediate assignments with a single shared h, and (3) conventional lossy early existential projection then composition. Exact relation arithmetic in (1) is an efficient implementation of the same semantics as (2), not a new inference result. Same underlying constraints per test. No probability law assumed; integer path counts from enumeration are used only to establish existence. The early projection is an explicitly weaker representation, not a strong equal-information baseline. Every exact relation was compared to join enumeration, and projection containment, identity, converse, and associativity verified where applicable. Test all spurious endpoint queries with an independently checkable reachability certificate covering every context; a certificate need only contain reachable states and exclude the requested endpoint, and is not necessarily a minimal conflict witness.

## 5. Results

| Family | Links | Mean exact endpoint pairs | Mean early-projected pairs | Extra fraction of projected pairs | Networks with any spurious pair | Infeasible networks accepted |
|---|---:|---:|---:|---:|---:|---:|
| sparse | 2 | 11.331 | 15.063 | 24.77% | 97.50% | 0/0 |
| sparse | 3 | 11.238 | 15.806 | 28.90% | 95.00% | 0/0 |
| sparse | 4 | 10.519 | 15.875 | 33.74% | 95.63% | 2/2 |
| shift | 2 | 8.000 | 16.000 | 50.00% | 100.00% | 0/0 |
| shift | 3 | 16.000 | 16.000 | 0.00% | 0.00% | 0/0 |
| shift | 4 | 4.000 | 16.000 | 75.00% | 100.00% | 0/0 |
| incompatibleContext | 2 | 0.000 | 4.000 | 100.00% | 100.00% | 160/160 |
| incompatibleContext | 3 | 0.000 | 4.000 | 100.00% | 100.00% | 160/160 |
| incompatibleContext | 4 | 0.000 | 4.000 | 100.00% | 100.00% | 160/160 |
| contextIndependent | 2 | 10.969 | 10.969 | 0.00% | 0.00% | 0/0 |
| contextIndependent | 3 | 12.162 | 12.162 | 0.00% | 0.00% | 0/0 |
| contextIndependent | 4 | 12.750 | 12.750 | 0.00% | 0.00% | 0/0 |

Across 1920 networks, 30720 endpoint queries. Exact join and fiber composition agreed in every case. 7305 early-projected pairs were incompatible with the shared-context constraints; 1261 networks had at least one such pair. Of 482 truly empty networks, 482 were accepted after early projection. All 7305 spurious endpoint queries received valid reachability exclusion certificates. The deliberately conflicting family is not evidence of the natural prevalence of such conflicts; the family mix and lengths are provisional experimental choices.

The modulo-four example yields exact endpoints [0,2], early projection [0,1,2] for source 0. Reachability certificate for endpoint 1, bit masks for each stage (bit b denotes state b): [{"h":0,"front":[1,1,1]},{"h":1,"front":[1,2,4]},{"h":2,"front":[1,0,0]},{"h":3,"front":[1,0,0]}].

Encoding: full Boolean link with four contexts and four states is exactly 64 bits, packed into an actual 8-byte array; projected link has 16 Boolean entries, or theoretical 2 bytes if packed. Every full input link was packed/unpacked and checked. This does not measure actual total memory, record metadata, IDs, model description, lineage, or full engine size. A conventional context-aware relation encoded with the same bits is equivalent. The 4x larger context-retaining input carries additional information. No runtime speedup or equal-storage superiority is established. Generic finite relation tables scale with domain size and context cardinality; structured representations may be necessary.

## 6. I01 conclusion and next stage

Typed partial composition is a viable *proposed* Q integration rule for finite admissibility relations and is exactly conventional scoped natural join/relational composition. Retaining shared referential identity prevents false feasibility due to inconsistent existential choices. This is a concrete integration requirement connecting Q01 identity, Q03 provenance, Q09 joint constraints and Q11 network inference. It is not a complete Q calculus, proof of geometric closure, probability model or exclusive capability. Future benchmarks should compare equally informed conventional representations and actual end-to-end costs. I02 next: combine frame conversion and range re-expression in a shared-context workflow, preserve original measurements and uncertainty, compare against an equally informed conventional baseline and lossy ablations. No empirical physical validation.

## Reproduction

30,204 repeated exact checks passed in-session. Counts: {"identical boundary types compose":1,"mismatched boundary type rejected":8,"missing boundary field rejected":8,"shared context bit packet size":5760,"context table round trip":5760,"fiber composition equals exhaustive natural join":1920,"left identity in internal relation algebra":1920,"right identity in internal relation algebra":1920,"converse reverses composition":1920,"early projection outer approximation":1920,"spurious endpoint exclusion certificate valid":7305,"associativity on common-context relations":1280,"context-independent control exact after projection":480,"explicit shared-context example":1,"explicit exclusion witness":1}. Independent standalone execution, runtime/RAM, integrated schema enforcement beyond the illustrative type checker and live site deployment not verified. Full executed source:

```js
function exercise(){
 const D=4,H=4,ALL=(1<<D)-1,counts={},check=(k,v)=>{if(!v)throw Error(k);counts[k]=(counts[k]||0)+1},sum=a=>a.reduce((s,x)=>s+x,0),range=n=>Array.from({length:n},(_,i)=>i),pop=x=>{let n=0;while(x){x&=x-1;n++}return n};
 function rng(seed){let a=seed>>>0;return()=>{a=(a+0x6D2B79F5)>>>0;let t=a;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}}
 const r=rng(0x51493131),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),zero=()=>range(H).map(()=>range(D).map(()=>0)),identity=()=>range(H).map(()=>range(D).map(i=>1<<i)),transpose=A=>range(H).map(h=>range(D).map(b=>sum(range(D).map(a=>(A[h][a]&(1<<b))?1<<a:0))));
 function compose2(A,B){return A.map(row=>{let mask=0;for(let b=0;b<D;b++)if(row&(1<<b))mask|=B[b];return mask})}
 const compose=(A,B)=>A.map((row,h)=>compose2(row,B[h])),project=A=>range(D).map(a=>A.reduce((s,R)=>s|R[a],0)),numPairs=A=>sum(A.map(pop));
 function pack(A){const a=new Uint8Array(H*D*D/8);let k=0;for(let h=0;h<H;h++)for(let x=0;x<D;x++)for(let y=0;y<D;y++,k++)if(A[h][x]&(1<<y))a[k>>3]|=1<<(k&7);return a}
 function unpack(p){const A=zero();let k=0;for(let h=0;h<H;h++)for(let x=0;x<D;x++)for(let y=0;y<D;y++,k++)if(p[k>>3]&(1<<(k&7)))A[h][x]|=1<<y;return A}
 function generate(kind,L){
  return range(L).map((_,i)=>{
   const A=zero(),offset=Math.floor(D*r()),shared=range(D).map(()=>Math.floor(16*r()));
   for(let h=0;h<H;h++)for(let a=0;a<D;a++){
    if(kind==="sparse"){for(let b=0;b<D;b++)if(r()<.28)A[h][a]|=1<<b}
    else if(kind==="shift")A[h][a]=1<<((a+h+offset)%D);
    else if(kind==="incompatibleContext")A[h][a]=(i===0?h===0:i===1?h===1:true)?1<<((a+offset)%D):0;
    else A[h][a]=shared[a];
   }
   return A;
  })
 }
 // Exact ordinary natural join: enumerate one shared h and all intermediate values, retaining counts.
 function joinCount(edges,h,a){
  const out=range(D).map(()=>0);
  function visit(i,x){if(i===edges.length){out[x]++;return}for(let b=0;b<D;b++)if(edges[i][h][x]&(1<<b))visit(i+1,b)}
  visit(0,a);return out;
 }
 function exactJoin(edges){return range(H).map(h=>range(D).map(a=>joinCount(edges,h,a)))}
 function maskCounts(C){return C.map(R=>R.map(row=>sum(row.map((v,b)=>v>0?1<<b:0))))}
 // Conventional early existential projection, dropping the shared context.
 function early(edges){return edges.map(project).reduce(compose2)}
 // Explicit reachability certificate: verifies a negative endpoint query for every shared context.
 function certificate(edges,a,b){
  return range(H).map(h=>{const front=[1<<a];for(const E of edges){let next=0;for(let j=0;j<D;j++)if(front[front.length-1]&(1<<j))next|=E[h][j];front.push(next)}return {h,front}})
 }
 function verifyCertificate(edges,a,b,C){
  if(C.length!==H)return false;
  for(let h=0;h<H;h++){const {h:hh,front}=C[h];if(hh!==h||front.length!==edges.length+1||front[0]!==1<<a||(front[front.length-1]&(1<<b)))return false;
   for(let i=0;i<edges.length;i++)for(let x=0;x<D;x++)if(front[i]&(1<<x))if((edges[i][h][x]&front[i+1])!==edges[i][h][x])return false;
  }return true
 }
 // Type check for a boundary state; strict record identity, not a geometric self-link.
 const type={attachment:"B",branch:"VR-",progression:"P0",frame:"F0",epoch:0,quantity:"abstractState",unit:"dimensionless",context:"H0"};
 const fields=Object.keys(type),compatible=(x,y)=>fields.every(k=>Object.prototype.hasOwnProperty.call(x,k)&&Object.prototype.hasOwnProperty.call(y,k)&&x[k]===y[k]);
 check("identical boundary types compose",compatible(type,{...type}));for(const k of fields){check("mismatched boundary type rejected",!compatible(type,{...type,[k]:String(type[k])+"other"}));const t={...type};delete t[k];check("missing boundary field rejected",!compatible(type,t))}
 const kinds=["sparse","shift","incompatibleContext","contextIndependent"],lengths=[2,3,4],rep=160,summary=[],tot={networks:0,queries:0,spuriousQueries:0,projectedQueries:0,exactQueries:0,networksWithSpurious:0,exactEmpty:0,emptyAccepted:0,certificates:0};
 for(const kind of kinds)for(const L of lengths){
  const s={kind,L,networks:rep,exact:0,projected:0,extra:0,withSpurious:0,empty:0,emptyAccepted:0,conditionalNonempty:0,meanAssignments:0,certificates:0};
  for(let i=0;i<rep;i++){
   const E=generate(kind,L);for(const A of E){const p=pack(A);check("shared context bit packet size",p.byteLength===8);check("context table round trip",same(A,unpack(p)))}
   const C=E.reduce(compose),J=exactJoin(E),M=maskCounts(J),Q=project(C),P=early(E);
   check("fiber composition equals exhaustive natural join",same(C,M));check("left identity in internal relation algebra",same(compose(identity(),C),C));check("right identity in internal relation algebra",same(compose(C,identity()),C));
   if(L>=3)check("associativity on common-context relations",same(compose(compose(E[0],E[1]),E[2]),compose(E[0],compose(E[1],E[2]))));
   check("converse reverses composition",same(transpose(C),E.slice().reverse().map(transpose).reduce(compose)));
   check("early projection outer approximation",Q.every((v,j)=>(v&P[j])===v));
   if(kind==="contextIndependent")check("context-independent control exact after projection",same(P,Q));
   const n=numPairs(Q),m=numPairs(P),extra=m-n;let z=0;for(const R of J)for(const row of R)z+=sum(row);
   s.exact+=n;s.projected+=m;s.extra+=extra;s.withSpurious+=+(extra>0);s.empty+=+(n===0);s.emptyAccepted+=+(n===0&&m>0);s.meanAssignments+=z/rep;
   s.conditionalNonempty+=sum(C.map(numPairs));
   for(let a=0;a<D;a++)for(let b=0;b<D;b++)if((P[a]&(1<<b))&&!(Q[a]&(1<<b))){const cert=certificate(E,a,b);check("spurious endpoint exclusion certificate valid",verifyCertificate(E,a,b,cert));s.certificates++}
   tot.networks++;tot.queries+=D*D;tot.spuriousQueries+=extra;tot.projectedQueries+=m;tot.exactQueries+=n;tot.networksWithSpurious+=+(extra>0);tot.exactEmpty+=+(n===0);tot.emptyAccepted+=+(n===0&&m>0);
  }
  tot.certificates+=s.certificates;s.exactPerNetwork=s.exact/rep;s.projectedPerNetwork=s.projected/rep;s.falseShare=s.projected?s.extra/s.projected:0;s.spuriousRate=s.withSpurious/rep;summary.push(s);
 }
 // Constructive example: H=0 or 1, same modular shift at both links.
 const E=range(2).map(()=>range(H).map(h=>range(D).map(a=>h<2?1<<((a+h)%D):0))),C=E.reduce(compose),P=early(E),Q=project(C);
 check("explicit shared-context example",Q[0]===5&&P[0]===7);
 const cert=certificate(E,0,1);check("explicit exclusion witness",verifyCertificate(E,0,1,cert));
 return {seed:"0x51493131",D,H,kinds,lengths,rep,summary,tot,counts,assertions:sum(Object.values(counts)),packet:{retainedBytes:8,projectedBytes:2},example:{source:0,exact:range(D).filter(b=>Q[0]&(1<<b)),projected:range(D).filter(b=>P[0]&(1<<b)),excluded:1,certificate:cert}};
}
console.log(JSON.stringify(exercise(),null,2));
```
