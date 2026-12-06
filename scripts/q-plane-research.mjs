// Deterministic Q-Plane research checks. Run with node scripts/q-plane-research.mjs
function experiment(){
const pi=Math.PI,checks={};let total=0;
const check=(name,condition)=>{if(!condition)throw Error(name);checks[name]=(checks[name]||0)+1;total++};
const near=(a,b,t=1e-10)=>Math.abs(a-b)<=t*Math.max(1,Math.abs(a),Math.abs(b));
const phase=(t,e)=>t+e*t*(1-t),arc=(t,e,A=1,s=1)=>s*A*Math.sin(pi*phase(t,e)),slope=(t,e,A,L,s)=>s*pi*A/L*Math.cos(pi*phase(t,e))*(1+e*(1-2*t)),peak=e=>1/(1+e+Math.sqrt(1+e*e));
const primes=[];for(let n=2;primes.length<33;n++)if(!primes.some(p=>p*p<=n&&n%p===0))primes.push(n);
const gaps=primes.slice(1).map((p,i)=>p-primes[i]);
for(const e of [-.999,-.9,-.5,-.1,0,.1,.5,.9,.999])for(const A of [.0001,1,10000])for(const L of [.0001,1,10000])for(const s of [-1,1]){
check("endpoints",near(arc(0,e,A,s)/A,0)&&near(arc(1,e,A,s)/A,0));check("peak and amplitude",near(phase(peak(e),e),.5)&&near(arc(peak(e),e,A,s),s*A));
for(let i=1;i<100;i++){const t=i/100;check("noncrossing and derivative sign",s*arc(t,e,A,s)>0&&s*slope(t,e,A,L,s)*(peak(e)-t)>=-1e-10*Math.max(1,A/L))}
check("reverse junction C1",near(slope(1,e,A,L,s),slope(0,-e,A,L,-s)));check("retained amplitude C1",near(slope(1,e,A,L,s),slope(0,e,A*(1-e)/(1+e),L,-s)));check("retained length C1",near(slope(1,e,A,L,s),slope(0,e,A,L*(1+e)/(1-e),-s)));
for(const t of [.2,.5,.8])check("reflected profile",near(arc(t,-e,A,-s),-arc(1-t,e,A,s)));
}
for(const gs of gaps)for(const ge of gaps){const e=(gs-ge)/(gs+ge),nu=.1,A=nu*(gs+ge)/2;check("prime normalized slopes",near(slope(0,e,A,1,1),pi*nu*gs)&&near(slope(1,e,A,1,1),-pi*nu*ge));check("inferred gap identity",near(2*A/nu-Math.abs(slope(0,e,A,1,1))/(pi*nu),ge))}
for(let i=0;i<gaps.length-2;i++){const [a,b,c]=gaps.slice(i,i+3);check("variable progression junction",near(slope(1,(a-b)/(a+b),.1*(a+b)/2,1,1),slope(0,(b-c)/(b+c),.1*(b+c)/2,1,-1)))}
const v=(a,b)=>[Math.cos(b)*Math.cos(a),Math.cos(b)*Math.sin(a),Math.sin(b)],dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
for(let a=0;a<360;a+=5)for(let b=-90;b<=90;b+=5)check("spherical unit norm",near(dot(v(a*pi/180,b*pi/180),v(a*pi/180,b*pi/180)),1));check("polar azimuth degeneracy",near(dot(v(0,pi/2),v(2,pi/2)),1));
const score=(a,b)=>a>0&&b>0?2*Math.min(a,b)/(a+b):null,probability=(scores,k)=>{const w=scores.map(x=>x**k),z=w.reduce((a,b)=>a+b,0);return z>0?w.map(x=>x/z):null};
for(const g of [.00001,.1,1,2,7.4,15.1,1e8])for(const k of [.1,1,2,10]){const c=gaps.map(h=>score(g,h));check("coherence bounds",c.every(x=>x>0&&x<=1));check("probability normalization",near(probability(c,k).reduce((a,b)=>a+b,0),1))}
check("undefined zero mass",probability([0,0],2)===null);check("undefined nonpositive gap",score(-1,4)===null);check("repeated gap ambiguity",gaps.filter(x=>x===4).length>1);
const interp=(a,b,t)=>a+(b-a)*t;check("fractional reconciliation",near(interp(5,11,1/3),7));
const arcLength=(e,A,L)=>{let sum=0;for(let i=0;i<4096;i++)sum+=Math.hypot(L,L*slope((i+.5)/4096,e,A,L,1))/4096;return sum};
for(const e of [-.8,0,.8]){check("length and reciprocal symmetry",arcLength(e,1,2)>2&&near(arcLength(e,1,2),arcLength(-e,1,2)));check("zero amplitude length",near(arcLength(e,0,2),2))}
const nodes=primes.slice(0,32),span=nodes.at(-1)-nodes[0],pgrid=nodes.map(p=>(p-nodes[0])/span),uniform=nodes.map((_,i)=>i/(nodes.length-1)),dg=nodes.slice(1).map((p,i)=>p-nodes[i]);let state=0x517ab123;
const rand=()=>{state=(Math.imul(state,1664525)+1013904223)>>>0;return state/4294967296};
const shuffle=()=>{const x=dg.slice();for(let i=x.length-1;i>0;i--){const j=Math.floor(rand()*(i+1));[x[i],x[j]]=[x[j],x[i]]}let n=0;return [0,...x.map(y=>(n+=y)/span)]};
const controls=Array.from({length:64},shuffle),signals=[["smooth",t=>.6*Math.sin(2*pi*t)+.2*Math.cos(4*pi*t)],["chirp",t=>.8*Math.sin(2*pi*(t+4*t*t))],["localized",t=>1.2*Math.exp(-((t-.68)**2)/.003)*Math.cos(20*pi*t)],["multiscale",t=>.35*Math.sin(4*pi*t)+.2*Math.cos(14*pi*t)+.12*Math.sin(26*pi*t)]];
const rmse=(grid,f)=>{let j=0,sum=0;for(let i=0;i<4096;i++){const t=(i+.5)/4096;while(j<grid.length-2&&t>grid[j+1])j++;const y=interp(f(grid[j]),f(grid[j+1]),(t-grid[j])/(grid[j+1]-grid[j]));sum+=(y-f(t))**2}return Math.sqrt(sum/4096)};
const comparison=signals.map(([signal,f])=>{const samples=controls.map(g=>rmse(g,f)),prime=rmse(pgrid,f);return {signal,prime,uniform:rmse(uniform,f),shuffledMean:samples.reduce((a,b)=>a+b,0)/samples.length,shuffledMin:Math.min(...samples),shuffledMax:Math.max(...samples),primePercentile:100*samples.filter(x=>x<=prime).length/samples.length}});
const candidate=[2,4,6,8,14],truth=[.08,.17,.31,.29,.15],n=20000,probs=probability(candidate.map(g=>score(7.4,g)),2),flat=candidate.map(()=>1/candidate.length),counts=candidate.map(()=>0);
for(let i=0;i<n;i++){let r=rand(),j=0;while(j<truth.length-1&&r>=truth[j])r-=truth[j++];counts[j]++}
const metrics=p=>({brier:p.reduce((sum,x,j)=>sum+x*x-2*x*counts[j]/n,1),logLoss:-p.reduce((sum,x,j)=>sum+Math.log(x)*counts[j]/n,0)});
return {total,checks,comparison,calibration:{candidate,truth,counts,n,coherence:probs,coherenceMetrics:metrics(probs),uniformMetrics:metrics(flat),oracleMetrics:metrics(truth)},primeNodes:nodes,seed:"0x517ab123",shuffledControls:64,holdoutPoints:4096};
}
console.log(JSON.stringify(experiment(),null,2));
