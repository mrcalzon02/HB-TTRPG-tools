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
  // Distinct orthogonal context/concept centers; global averaging dilutes contextual information.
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
