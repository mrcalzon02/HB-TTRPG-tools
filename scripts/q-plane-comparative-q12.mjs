function exercise(){
 const N=128,rep=120,budgets=[64,128,256],noiseLevels=[0,.08],families=["eccentricArc","arcWithResidual","polynomialArc","periodic","dyadicBlocks","localized","chirp"],methods=["QResidual","PolynomialResidual","DCTFixed","DCTSparse","FourierSparse","HaarSparse"],counts={},maxErrors={};
 const sum=a=>a.reduce((s,v)=>s+v,0),dot=(a,b)=>{let s=0;for(let i=0;i<a.length;i++)s+=a[i]*b[i];return s},range=n=>Array.from({length:n},(_,i)=>i),clamp=(v,a,b)=>Math.max(a,Math.min(b,v)),pi=Math.PI;
 function check(k,e,t=1e-10){if(!Number.isFinite(e)||e>t)throw Error(k+": "+e);counts[k]=(counts[k]||0)+1;maxErrors[k]=Math.max(maxErrors[k]||0,e)}
 function rng(seed){let a=seed>>>0;return()=>{a=(a+0x6D2B79F5)>>>0;let t=a;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}}
 const r=rng(0x51433132),nr=rng(0x514e3132),normal=()=>Math.sqrt(-2*Math.log(Math.max(nr(),1e-15)))*Math.cos(2*pi*nr()),t=range(N).map(i=>(i+.5)/N);
 const dct=range(N).map(k=>t.map(x=>Math.sqrt((k===0?1:2)/N)*Math.cos(pi*k*x)));
 const fft=[range(N).map(()=>1/Math.sqrt(N))];for(let k=1;k<N/2;k++){fft.push(range(N).map(i=>Math.sqrt(2/N)*Math.cos(2*pi*k*i/N)));fft.push(range(N).map(i=>Math.sqrt(2/N)*Math.sin(2*pi*k*i/N)))}fft.push(range(N).map(i=>(i%2?-1:1)/Math.sqrt(N)));
 const haar=[range(N).map(()=>1/Math.sqrt(N))];for(let width=N;width>=2;width/=2)for(let a=0;a<N;a+=width){haar.push(range(N).map(i=>i<a||i>=a+width?0:i<a+width/2?1/Math.sqrt(width):-1/Math.sqrt(width)))}
 for(const B of [dct,fft,haar]){check("basis complete",Math.abs(B.length-N),0);for(let i=0;i<N;i++)for(let j=0;j<=i;j++)check("orthonormal basis",Math.abs(dot(B[i],B[j])-(i===j?1:0)))}
 const projection=(B,y)=>B.map(v=>dot(v,y)),shape=e=>t.map(x=>Math.sin(pi*(x+e*x*(1-x)))),poly1=t.map(x=>4*x*(1-x)),poly2=t.map((x,i)=>poly1[i]*(2*x-1)),normP1=dot(poly1,poly1),normP2=dot(poly2,poly2);
 const qGrid=range(61).map(i=>{const e=-.9+.03*i,v=shape(e);return {e,v,d:dot(v,v)}});
 const bytes=n=>new Uint8Array(n*2),put=(p,i,v)=>{p[2*i]=v&255;p[2*i+1]=(v>>>8)&255},get=(p,i)=>p[2*i]|(p[2*i+1]<<8),signed=(v,bits)=>v&(1<<(bits-1))?v-(1<<bits):v;
 const stats={saturated:0,words:0};
 function qint(x,scale,bits){const z=Math.round(x*scale);return clamp(z,-(2**(bits-1)),2**(bits-1)-1)}
 function record(x,scale,bits){const z=Math.round(x*scale),q=qint(x,scale,bits);stats.saturated+=+(z!==q);stats.words++;return q}
 function qfit(y){
  let best=null;
  function trial(e,v=shape(e),d=dot(v,v)){const a=clamp(dot(y,v)/d,-3.999,3.999),loss=dot(y,y)-2*a*dot(y,v)+a*a*d;if(!best||loss<best.loss)best={a,e,loss}}
  for(const v of qGrid)trial(v.e,v.v,v.d);
  let step=.03;for(let k=0;k<4;k++){const c=best.e;step/=5;for(let j=-5;j<=5;j++)trial(clamp(c+j*step,-.9,.9))}
  return [qint(best.a,8192,16),qint(best.e,32768,16)];
 }
 function pfit(y){return [qint(dot(poly1,y)/normP1,8192,16),qint(dot(poly2,y)/normP2,8192,16)]}
 function base(type,ints){return type==="QResidual"?shape(ints[1]/32768).map(v=>v*ints[0]/8192):poly1.map((v,i)=>v*ints[0]/8192+poly2[i]*ints[1]/8192)}
 function sparseOrder(c){
  return c.map((v,i)=>{const q=qint(v,8,9),d=q/8;return {i,v,q,gain:2*v*d-d*d}}).sort((a,b)=>b.gain-a.gain||a.i-b.i)
 }
 function encodeSparse(p,offset,order,n){for(let j=0;j<n;j++){const {i,v}=order[j],q=record(v,8,9);put(p,offset+j,(i<<9)|(q&511))}}
 function decodeSparse(p,offset,B,y){const used=new Set;for(let j=offset;j<p.length/2;j++){const w=get(p,j),i=w>>>9,v=signed(w&511,9)/8;check("sparse index unique",used.has(i)?1:0,0);used.add(i);for(let k=0;k<N;k++)y[k]+=v*B[i][k]}return y}
 function encodeDecode(method,nb,prepared){
  const words=nb/16,p=bytes(words);let reconstructed;
  if(method==="QResidual"||method==="PolynomialResidual"){
   const z=prepared[method];for(let i=0;i<2;i++)put(p,i,z.ints[i]&65535);
   encodeSparse(p,2,z.order,words-2);const ints=[signed(get(p,0),16),signed(get(p,1),16)];check("signed descriptor round trip",Math.max(...ints.map((v,i)=>Math.abs(v-z.ints[i]))),0);
   reconstructed=decodeSparse(p,2,dct,base(method,ints))
  }else if(method==="DCTFixed"){
   for(let j=0;j<words;j++)put(p,j,record(prepared.dc[j],1024,16)&65535);
   reconstructed=range(N).map(i=>sum(range(words).map(j=>signed(get(p,j),16)*dct[j][i]/1024)));
  }else{
   const B=method==="DCTSparse"?dct:method==="FourierSparse"?fft:haar;
   encodeSparse(p,0,prepared[method],words);reconstructed=decodeSparse(p,0,B,Array(N).fill(0));
  }
  check("actual packet bit length",Math.abs(p.byteLength*8-nb),0);check("finite reconstruction",reconstructed.every(Number.isFinite)?0:1,0);return reconstructed;
 }
 function generate(f){
  const A=(r()<.5?-1:1)*(.5+1.2*r()),e=-.85+1.7*r();
  if(f==="eccentricArc")return shape(e).map(v=>A*v);
  if(f==="arcWithResidual"){const a=.1+.35*r(),k=2+Math.floor(4*r()),ph=2*pi*r();return t.map(x=>A*(Math.sin(pi*(x+e*x*(1-x)))+a*4*x*(1-x)*Math.sin(2*pi*k*x+ph)))}
  if(f==="polynomialArc"){const b=(2*r()-1)*.85;return poly1.map((v,i)=>A*(v+b*poly2[i]))}
  if(f==="periodic"){const w=range(3).map((_,i)=>({k:1+Math.floor(r()*12),a:(.25+.5*r())/(1+.25*i),ph:2*pi*r()}));return range(N).map(i=>sum(w.map(v=>v.a*Math.sin(2*pi*v.k*i/N+v.ph))))}
  if(f==="dyadicBlocks"){const a=range(8).map(()=>2*r()-1);return range(N).map(i=>a[Math.floor(i/16)])}
  if(f==="localized"){const w=range(3).map(()=>({a:(r()<.5?-1:1)*(.4+.9*r()),c:.12+.76*r(),s:.018+.055*r()}));return t.map(x=>sum(w.map(v=>v.a*Math.exp(-.5*((x-v.c)/v.s)**2))))}
  const a=1+3*r(),b=5+12*r(),phase=2*pi*r();return t.map(x=>A*(.35+.65*Math.sin(pi*x))*Math.sin(2*pi*(a*x+b*x*x/2)+phase));
 }
 function prepare(y){
  const out={dc:projection(dct,y)};out.DCTSparse=sparseOrder(out.dc);out.FourierSparse=sparseOrder(projection(fft,y));out.HaarSparse=sparseOrder(projection(haar,y));
  for(const name of ["QResidual","PolynomialResidual"]){const ints=name==="QResidual"?qfit(y):pfit(y),v=base(name,ints),res=y.map((z,i)=>z-v[i]);out[name]={ints,v,order:sparseOrder(projection(dct,res))}}
  return out;
 }
 function metrics(y,x){const E=dot(x,x),P=Math.max(...x.map(Math.abs)),delta=y.map((v,i)=>v-x[i]);return {nse:dot(delta,delta)/E,peak:Math.abs(Math.max(...y.map(Math.abs))-P)/P}}
 const data={};for(const s of noiseLevels){data[s]={};for(const f of families){data[s][f]={rawNSE:0,baseNSE:0,basePeak:0,budgets:{}};for(const b of budgets)data[s][f].budgets[b]=Object.fromEntries(methods.map(m=>[m,{nse:0,peak:0,wins:0}]))}}
 for(const f of families)for(let k=0;k<rep;k++){
  const x=generate(f),noise=range(N).map(normal);check("nonzero reference energy",dot(x,x)>1e-10?0:1,0);
  for(const sigma of noiseLevels){const y=x.map((v,i)=>v+sigma*noise[i]),p=prepare(y),d=data[sigma][f],bm=metrics(p.QResidual.v,x);d.rawNSE+=metrics(y,x).nse/rep;d.baseNSE+=bm.nse/rep;d.basePeak+=bm.peak/rep;
   for(const b of budgets){let best=Infinity,winner=null;for(const m of methods){const z=encodeDecode(m,b,p),e=metrics(z,x),s=d.budgets[b][m];s.nse+=e.nse/rep;s.peak+=e.peak/rep;if(e.nse<best){best=e.nse;winner=m}}d.budgets[b][winner].wins++}
  }
 }
 for(const s of noiseLevels)for(const f of families){const a=data[s][f];a.rawNRMSE=Math.sqrt(a.rawNSE);a.baseNRMSE=Math.sqrt(a.baseNSE);for(const b of budgets)for(const m of methods)a.budgets[b][m].nrmse=Math.sqrt(a.budgets[b][m].nse)}
 const pooled={};for(const sigma of noiseLevels){pooled[sigma]={};for(const b of budgets)pooled[sigma][b]=Object.fromEntries(methods.map(m=>[m,{nrmse:Math.sqrt(sum(families.map(f=>data[sigma][f].budgets[b][m].nse))/families.length),peak:sum(families.map(f=>data[sigma][f].budgets[b][m].peak))/families.length,wins:sum(families.map(f=>data[sigma][f].budgets[b][m].wins))}]))}
 // A 32-bit Q descriptor alone is a lower-rate diagnostic. It is not compared as a 64+ bit packet.
 const diagnostic=Object.fromEntries(noiseLevels.map(s=>[s,Object.fromEntries(families.map(f=>[f,{q32NRMSE:data[s][f].baseNRMSE,rawNRMSE:data[s][f].rawNRMSE}]))]));
 return {seeds:["0x51433132","0x514e3132"],N,rep,budgets,noiseLevels,families,methods,fixtures:rep*families.length,conditions:rep*families.length*noiseLevels.length,packets:rep*families.length*noiseLevels.length*budgets.length*methods.length,data,pooled,diagnostic,stats,counts,maxErrors,assertions:sum(Object.values(counts))};
}
console.log(JSON.stringify(exercise(),null,2));
