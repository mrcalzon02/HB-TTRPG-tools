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
