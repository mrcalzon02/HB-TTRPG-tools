import * as K from '../tools/q-plane/kernel.mjs';
import * as M from '../tools/q-plane/atomic-screened-density.mjs';
import * as H from '../tools/q-plane/atomic-spatial-density.mjs';
function verify(K,M,H){
 const counts={};function check(k,b){if(!b)throw Error(k);counts[k]=(counts[k]??0)+1}
 const near=(a,b,t=1e-9)=>Math.abs(a-b)<=t*Math.max(1,Math.abs(a),Math.abs(b)),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),state=(species,charge=0)=>({species,charge,level:"ground"}),req=(atomicState,r)=>({atomicState,nucleusAngstrom:[0,0,0],pointAngstrom:[r,0,0]});
 let fixtures=0,metrics=[];
 for(const species of ["Cu63","Cu65"])for(const charge of [0,1,2,3]){
  let last=-1;
  for(const r of [0,1e-7,0.01,0.1,0.25,0.5,1,2,10,100]){
   fixtures++;const p=req(state(species,charge),r),h=M.inspect(p);
   check("valid nonnegative density",h.status==="ok"&&h.electronDensityPerCubicAngstrom>=0&&h.groups.every(g=>g.electronDensityPerCubicAngstrom>=0));
   check("electron normalization",Math.abs(h.electronCountResidual)<1e-12&&near(h.enclosedElectrons+h.outsideElectrons,29-charge));
   check("screened net charge",near(h.netEnclosedChargeE,29-h.enclosedElectrons)&&h.netEnclosedChargeE>=charge);
   check("monotonic enclosed charge",h.enclosedElectrons>=last-1e-12);last=h.enclosedElectrons;
   const rot=M.inspect({...p,pointAngstrom:[0,r,0]});check("spherical equivariance",eq(h.groups,rot.groups));
   const translated=M.inspect({...p,nucleusAngstrom:[2,3,4],pointAngstrom:[2+r,3,4]});check("translation equivariance",near(h.electronDensityPerCubicAngstrom,translated.electronDensityPerCubicAngstrom,1e-8)&&near(h.enclosedElectrons,translated.enclosedElectrons,1e-8));
   if(species==="Cu63"&&charge===0&&[0.1,0.5,1,2].includes(r))metrics.push({radiusAngstrom:r,enclosedElectrons:h.enclosedElectrons,outsideElectrons:h.outsideElectrons,density:h.electronDensityPerCubicAngstrom});
  }
  const m=M.inspect(req(state(species,charge),0)).model;
  // Independent dimensionless Simpson integration for each normalized radial group.
  for(const g of m.groups){let total=0,mean=0;const k=2*g.n,N=8192,dx=64/N;let f=1;for(let j=2;j<=k;j++)f*=j;for(let i=0;i<=N;i++){const x=i*dx,w=i===0||i===N?1:i%2?4:2,p=x**k*Math.exp(-x)/f;total+=w*p*dx/3;mean+=w*x*p*dx/3}check("independent group normalization",near(total,1,1e-8));check("independent group mean",near(mean/g.radialRatePerAngstrom,g.meanRadiusAngstrom,1e-8))}
 }
 const cu=M.inspect(req(state("Cu63"),0)).model;
 const expected=[28.7,24.85,17.75,7.85,3.7];check("neutral copper Slater charges",cu.groups.every((g,i)=>near(g.effectiveCharge,expected[i]))&&cu.groups.length===5);
 check("Cu isotope spatial approximation",eq(M.inspect(req(state("Cu63"),0.5)).groups,M.inspect(req(state("Cu65"),0.5)).groups));
 for(const r of [0,1e-8,0.1,0.5,1,3,10]){
  const a=M.inspect(req(state("H1"),r)),b=H.inspect({species:"H1",orbital:"1s",nucleusAngstrom:[0,0,0],pointAngstrom:[r,0,0],axis:[0,0,1]});check("hydrogen analytic parity",near(a.electronDensityPerCubicAngstrom,b.probabilityDensityPerCubicAngstrom,1e-10)&&near(a.enclosedElectrons,b.insideSphereProbability,1e-10));
 }
 const bare=M.inspect(req(state("H1",1),1));check("bare proton no electronic density",bare.groups.length===0&&bare.electronDensityPerCubicAngstrom===0&&bare.netEnclosedChargeE===1);
 const a={atomicState:state("Cu63"),positionAngstrom:[0,0,0]},b={atomicState:state("Cu65",1),positionAngstrom:[0.5,0,0]},p=M.pair({reference:a,transit:b}),rev=M.pair({reference:b,transit:a});
 check("reciprocal spatial sampling",eq(p.referenceDensityAtTransitCenter,rev.transitDensityAtReferenceCenter)&&eq(p.transitDensityAtReferenceCenter,rev.referenceDensityAtTransitCenter));
 check("distinct charge-state densities",p.referenceDensityAtTransitCenter.electronDensityPerCubicAngstrom!==p.transitDensityAtReferenceCenter.electronDensityPerCubicAngstrom);
 check("coincident point sampling finite",M.pair({reference:a,transit:{...b,positionAngstrom:[0,0,0]}}).status==="ok");
 check("unsupported excited state explicit",M.inspect(req({...state("Cu63"),level:"D5/2"},1)).status==="unsupported");
 check("unsupported other atom explicit",M.inspect(req(state("C12"),1)).status==="unsupported");
 check("deterministic",eq(p,M.pair({reference:a,transit:b})));
 return {fixtures,assertions:Object.values(counts).reduce((a,b)=>a+b,0),counts,metrics,neutralCopperGroups:cu.groups};
}
console.log(JSON.stringify(verify(K,M,H)));
