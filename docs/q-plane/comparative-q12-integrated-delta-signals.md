# Q12 — integrated Delta and signal representation: fixed-payload reconstruction

Research continuation, December 2026 Alaska. Base revision e33c9c5b74e2640851c5d2a297ea0a3c7d4208c5. [Comparative register](comparative-mathematics-research-register.md) · [Q02 Delta reconstruction](comparative-q02-delta-reconstruction.md) · [Prior cross-domain experiments](cross-domain-application-experiments.md).

Status: controlled synthetic comparison of ordinary parametric and orthonormal-transform signal coding, with actual fixed-size byte-array packets. No physical trajectory, particle interaction, material or radiological calculation, physical validation, or new general compression law. The Q profile is the inherited signed normal half-wave model only when such a profile is independently appropriate; arbitrary abstract signals in this exercise are not physical Delta trajectories. Strange Entry, B, actual originating plane, traversal history, time convention and attachment identity remain separate metadata.

## 1. Objective and arithmetic

For N sampled scalar values at q_i=(i+1/2)/N, use the original restricted Q baseline

    z(q)=a sin(pi[q+e q(1-q)]), |e|<=0.9,

where signed amplitude a combines the historical sign and positive amplitude (a=0 is allowed as a signal approximation, not as an admissible same-family self-reference). This is a two-parameter model with endpoint zeros and a single-signed interior. It cannot represent arbitrary sign-changing or multi-peak signals alone. Least-squares fit a by projection for each candidate e and search a fixed 61-point grid followed by four local refinements. This is a deterministic heuristic, not a certified globally optimal fit. It uses only the input samples. Quantize the fitted a and e, reconstruct the baseline, and code a sparse DCT expansion of the remaining observed residual. For orthonormal DCT basis v_j, residual coefficients are c_j=<observed-baseline,v_j>. If encoded coefficient is d_j, squared error relative to the observed residual is reduced by 2 c_j d_j - d_j². Selecting the largest such reductions gives optimal index selection for the fixed baseline, coefficient quantizer and number of independent coefficient slots. It is not a globally optimal joint choice of baseline and coefficients. Conventional parametric-plus-residual coding implements the same approach. No exclusive Q operation is asserted.

Matched conventional two-parameter polynomial prior: h(q)=4q(1-q)[a+b(2q-1)]. The two sampled basis vectors are orthogonal by reflection on the symmetric sample grid, so fit each coefficient by projection and quantize. Use the same DCT residual encoder as the Q hybrid. Also compare standard DCT-II, real Fourier and Haar orthonormal bases. Fixed low-frequency DCT uses its predetermined first K coefficients; sparse DCT, Fourier and Haar select indices by the same quantized squared-error reduction. All methods receive the same observed samples, and no family label is supplied to the encoder. No learned dictionary.

## 2. Exact representation budget

N=128 samples; budgets 64, 128, 256 bits (8,16,32 actual bytes), represented as little-endian 16-bit words in Uint8Array. Decoder knows method, sample count, budget and fixed scaling conventions. Common headers, checksums, metadata, model-ID selection, file/container overhead, and implementation code are excluded. This measures actual payload lengths, not RAM/disk allocation or end-to-end codec overhead. It is a fixed-width comparison, not entropy coding. All six compared methods use exactly the same packet size for a given budget.

| Method | Packet contents |
|---|---|
| QResidual | two 16-bit signed parameters (a scaled by 8192; e by 32768), then K-2 sparse DCT coefficient words |
| PolynomialResidual | two 16-bit signed coefficients (scale 8192), then K-2 sparse DCT coefficient words |
| DCTFixed | K signed 16-bit coefficients (scale 1024), indices implied by position |
| DCTSparse / FourierSparse / HaarSparse | K words containing a 7-bit basis index and signed 9-bit coefficient (scale 8) |

Here K=budget/16. Signed integers are clipped to representable range and packed as two's-complement. Baseline parameter quantization is included before fitting residuals; decoder receives no unquantized fit. Sparse transforms are indexed in deterministic known basis order. Q amplitude and polynomial coefficients limited to approximately [-4,4]; e fitted within [-0.9,0.9]. The exact fixed Q baseline alone has a 32-bit parameter payload, reported separately as a lower-budget diagnostic, not an equal-rate winner. Coefficient clipping was counted for emitted transform words only (not unused candidates or baseline parameters). No practical bitrate claim from assuming an arbitrary input file format.

## 3. Independent synthetic test families

Seeds 0x51433132 and 0x514e3132, Mulberry32 and independent Box-Muller noise. 120 randomly generated clean signals per family, 840 total, each evaluated without noise and with additive independent Gaussian sample noise SD 0.08 in dimensionless units. Same signal and noise realization across methods and rates. No training or selection on test outcomes; generator families and all methods/budgets chosen for this exercise. Several deliberately favor different known bases. Reconstruction target is the clean sampled signal; the encoder sees only noisy or noiseless observed samples. No generalization claim to arbitrary real data.

- eccentricArc: signed amplitude magnitude [0.5,1.7), eccentricity [-0.85,0.85).
- arcWithResidual: same arc plus windowed sinusoidal residual, amplitude relative to arc 0.1–0.45, integer frequency 2–5, random phase. May have multiple lobes.
- polynomialArc: signed 4q(1-q)[1+b(2q-1)] shape with b in [-.85,.85), same amplitude.
- periodic: sum of three discrete periodic sine components, random frequencies 1–12, phases and amplitudes, no imposed endpoint zeros.
- dyadicBlocks: eight independent piecewise-constant levels, aligned to dyadic sample blocks; favors Haar.
- localized: sum of three narrow signed Gaussian bumps, random locations and widths.
- chirp: windowed sinusoid with linearly changing instantaneous frequency in normalized progression; not a physical time evolution.

For each fixture, normalized squared error = sum_i (decoded_i-clean_i)^2 / sum_i clean_i^2. Report square root of mean normalized squared error (NRMSE) across fixtures, percent. Peak error = absolute difference of maximum absolute sampled values divided by true maximum absolute sample, averaged across fixtures. These are sampled quantities, not certified continuous maxima. In the original normal-profile interpretation they do not determine full spatial curve, B or Strange Entry. Count lowest per-fixture squared error (ties follow method order); not a significance test. No confidence intervals or representative empirical data.

## 4. Equal-payload results

Normalized reconstruction RMSE against clean signal, lower is better. Pooled averages weight every family equally.

### Noise SD 0

| Payload | QResidual | PolynomialResidual | DCTFixed | DCTSparse | FourierSparse | HaarSparse |
|---:|---:|---:|---:|---:|---:|---:|
| 64 bits | 51.481% | 50.085% | 65.018% | 42.198% | 39.148% | 48.824% |
| 128 bits | 32.029% | 31.371% | 53.944% | 26.831% | 25.322% | 35.987% |
| 256 bits | 15.738% | 15.657% | 37.385% | 13.659% | 13.385% | 25.505% |

128-bit per-family detail:

| Family | QResidual | PolynomialResidual | DCTFixed | DCTSparse | FourierSparse | HaarSparse |
|---|---:|---:|---:|---:|---:|---:|
| eccentricArc | 0.004% | 1.457% | 3.118% | 2.982% | 2.085% | 10.368% |
| arcWithResidual | 2.056% | 2.485% | 13.187% | 5.342% | 4.117% | 16.324% |
| polynomialArc | 1.375% | 0.004% | 3.551% | 3.150% | 2.287% | 9.848% |
| periodic | 29.148% | 27.576% | 83.334% | 19.676% | 1.613% | 59.980% |
| dyadicBlocks | 37.987% | 37.382% | 43.268% | 33.029% | 33.287% | 1.650% |
| localized | 33.940% | 31.565% | 45.166% | 29.001% | 27.564% | 31.138% |
| chirp | 61.075% | 61.043% | 96.524% | 51.701% | 50.908% | 63.440% |

128-bit mean sampled-peak relative error:

| Family | QResidual | PolynomialResidual | DCTFixed | DCTSparse | FourierSparse | HaarSparse |
|---|---:|---:|---:|---:|---:|---:|
| eccentricArc | 0.003% | 0.595% | 1.042% | 0.979% | 0.874% | 3.876% |
| arcWithResidual | 0.908% | 1.035% | 7.890% | 1.564% | 1.381% | 9.008% |
| polynomialArc | 0.595% | 0.003% | 0.983% | 0.792% | 0.820% | 3.250% |
| periodic | 6.349% | 5.867% | 56.427% | 4.917% | 0.652% | 22.149% |
| dyadicBlocks | 13.039% | 14.146% | 15.015% | 13.845% | 13.983% | 0.831% |
| localized | 16.342% | 14.763% | 28.498% | 13.597% | 13.524% | 12.608% |
| chirp | 11.403% | 11.458% | 61.475% | 10.021% | 9.822% | 16.558% |

### Noise SD 0.08

| Payload | QResidual | PolynomialResidual | DCTFixed | DCTSparse | FourierSparse | HaarSparse |
|---:|---:|---:|---:|---:|---:|---:|
| 64 bits | 51.705% | 50.330% | 65.082% | 42.472% | 39.428% | 49.057% |
| 128 bits | 32.660% | 32.042% | 54.100% | 27.549% | 26.184% | 36.508% |
| 256 bits | 18.042% | 18.011% | 37.836% | 16.351% | 16.321% | 27.073% |

128-bit per-family detail:

| Family | QResidual | PolynomialResidual | DCTFixed | DCTSparse | FourierSparse | HaarSparse |
|---|---:|---:|---:|---:|---:|---:|
| eccentricArc | 6.572% | 6.742% | 4.558% | 6.812% | 6.902% | 11.378% |
| arcWithResidual | 6.034% | 6.204% | 13.553% | 7.135% | 6.496% | 16.841% |
| polynomialArc | 6.446% | 6.186% | 4.644% | 6.300% | 6.298% | 10.605% |
| periodic | 29.613% | 28.092% | 83.443% | 20.385% | 8.000% | 60.504% |
| dyadicBlocks | 38.203% | 37.690% | 43.412% | 33.399% | 33.703% | 5.200% |
| localized | 35.079% | 32.860% | 45.620% | 30.347% | 28.813% | 32.307% |
| chirp | 61.471% | 61.444% | 96.607% | 52.189% | 51.377% | 63.818% |

128-bit mean sampled-peak relative error:

| Family | QResidual | PolynomialResidual | DCTFixed | DCTSparse | FourierSparse | HaarSparse |
|---|---:|---:|---:|---:|---:|---:|
| eccentricArc | 6.566% | 6.042% | 1.756% | 4.663% | 5.873% | 3.862% |
| arcWithResidual | 2.998% | 2.840% | 7.940% | 2.588% | 2.443% | 7.771% |
| polynomialArc | 6.661% | 6.741% | 1.884% | 4.367% | 5.320% | 3.510% |
| periodic | 6.169% | 6.138% | 55.643% | 5.575% | 2.987% | 20.127% |
| dyadicBlocks | 13.386% | 14.070% | 14.755% | 14.012% | 14.430% | 3.450% |
| localized | 16.032% | 14.385% | 28.270% | 13.521% | 13.358% | 12.659% |
| chirp | 11.002% | 10.840% | 61.060% | 11.537% | 10.346% | 16.385% |


32-bit baseline-only diagnostic (Q fitted quantized signed amplitude/eccentricity, no residual) versus raw observed signal, not a matched-payload comparison:

| Noise SD | Family | Q32 NRMSE | Raw input NRMSE |
|---:|---|---:|---:|
| 0 | eccentricArc | 0.004% | 0.000% |
| 0 | arcWithResidual | 21.479% | 0.000% |
| 0 | polynomialArc | 3.151% | 0.000% |
| 0 | periodic | 98.611% | 0.000% |
| 0 | dyadicBlocks | 89.571% | 0.000% |
| 0 | localized | 83.776% | 0.000% |
| 0 | chirp | 99.973% | 0.000% |
| 0.08 | eccentricArc | 1.680% | 12.985% |
| 0.08 | arcWithResidual | 21.528% | 12.348% |
| 0.08 | polynomialArc | 3.497% | 12.106% |
| 0.08 | periodic | 98.627% | 17.108% |
| 0.08 | dyadicBlocks | 89.584% | 14.600% |
| 0.08 | localized | 83.817% | 24.542% |
| 0.08 | chirp | 99.987% | 16.217% |

The code emits every family, budget, noise condition, method, NRMSE, peak error and per-fixture win count. The half-wave prior can efficiently encode matching shapes but is misspecified on other families; residual correction competes for finite coefficient slots. A conventional polynomial prior with the same residual coder provides a direct matched-structure control. DCTFixed spends all bits on coefficient precision, whereas sparse encoders spend bits on indices; the comparison deliberately exposes this cost. At higher payload with noise, more residual coefficients may preserve more noise rather than improve clean reconstruction. The results characterize this chosen rate-distortion benchmark, not all Fourier/wavelet methods, an entropy-coded codec or a theorem of global superiority. An adaptive method selection protocol would need to count its method ID and validate the selection criterion; per-fixture best method using clean truth is not implementable at inference without additional information.

## 5. Q12 conclusions and limits

Retain signed eccentric Delta as a compact specialized curve representation when appropriate, with optional residual coding and uncertainty/shape-family provenance. Use conventional transforms when the shape calls for them. Report rate-distortion and sampled peak error at matched actual payload budgets instead of treating a small number of descriptors as proof of storage superiority. A scalar signal fit cannot recover full referential geometry or causal identity. No prime-related effect is tested by this codec. Actual wall-clock speed, RAM, entropy coding, other wavelet families, realistic signal corpora, independent replication and physical validation are untested.

This completes the **first comparative pass** of the 12-track research register, not mathematical validation of the full proposed Q system. Next phase should synthesize a typed relational specification and select tasks where integrated provenance is itself valuable; compare full workflows against established systems under equal information and storage/compute budgets. Prioritize proofs, counterexamples, real independent data where appropriate, and actual engineering measurements. Do not rename conventional mathematics as a new discovery or infer a physical law from synthetic agreement.

## 6. Verification and reproduction

311,211 repeated numerical assertions passed. 1,680 signal/noise combinations, 30,240 actual encode/decode packets. Transform-word clipping 0 / 262080. Counts: {"basis complete":3,"orthonormal basis":24768,"nonzero reference energy":840,"signed descriptor round trip":10080,"sparse index unique":215040,"actual packet bit length":30240,"finite reconstruction":30240}. Maximum numerical residuals: {"basis complete":0,"orthonormal basis":1.5893428066682258e-14,"nonzero reference energy":0,"signed descriptor round trip":0,"sparse index unique":0,"actual packet bit length":0,"finite reconstruction":0}. Orthogonality and packet-length checks are mathematical verification, not independent experiments. All runs executed in-session; standalone execution and live website deployment not independently verified. Synthetic signal families, sampling, quantizer, parameter ranges, payload budgets and metrics are provisional experimental choices.

```js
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
```
