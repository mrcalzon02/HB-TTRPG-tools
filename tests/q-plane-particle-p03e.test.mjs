import * as K from '../tools/q-plane/kernel.mjs';
import * as M from '../tools/q-plane/atomic-spatial-density.mjs';
function verify(K,M){
 const counts={};function check(k,b){if(!b)throw Error(k);counts[k]=(counts[k]??0)+1}
 const a=0.529177210544,near=(x,y,t=1e-9)=>Math.abs(x-y)<=t*Math.max(1,Math.abs(x),Math.abs(y)),orb=["1s","2s","2p0"],req=(o,p,axis=[0,0,1],center=[0,0,0])=>({species:"H1",orbital:o,nucleusAngstrom:center,pointAngstrom:p,axis}),sample=(o,x)=>M.inspect(req(o,[0,0,x*a])),metrics=[];
 let fixtures=0;
 for(const o of orb){
  for(const x of [0,1e-8,0.01,0.5,1,2,4,8,20,64,128]){
   fixtures++;const h=sample(o,x);check("density domain",h.status==="ok"&&h.probabilityDensityPerCubicAngstrom>=0&&h.radialProbabilityDensityPerAngstrom>=0&&h.insideSphereProbability>=0&&h.insideSphereProbability<=1);
   check("normalization complement",Math.abs(h.normalizationResidual)<1e-12);
   const rot=M.inspect(req(o,[x*a,0,0],[1,0,0]));check("rotated orbital equivariance",near(rot.probabilityDensityPerCubicAngstrom,h.probabilityDensityPerCubicAngstrom));
   const shifted=M.inspect(req(o,[2,3,4+x*a],[0,0,1],[2,3,4]));check("common translation equivariance",near(shifted.probabilityDensityPerCubicAngstrom,h.probabilityDensityPerCubicAngstrom)&&near(shifted.insideSphereProbability,h.insideSphereProbability));
   if(x>0.01&&x<20){const d=1e-5,lo=sample(o,x-d),hi=sample(o,x+d);check("CDF derivative",near((hi.insideSphereProbability-lo.insideSphereProbability)/(2*d*a),h.radialProbabilityDensityPerAngstrom,1e-8))}
  }
  // Independent Simpson integration of analytic radial densities and moments, not using module CDF.
  const steps=16384,dx=64/steps,formula=x=>o==="1s"?4*x*x*Math.exp(-2*x):o==="2s"?x*x*(2-x)**2*Math.exp(-x)/8:x**4*Math.exp(-x)/24;
  let m=[0,0,0];for(let i=0;i<=steps;i++){const x=i*dx,w=i===0||i===steps?1:i%2?4:2;for(let j=0;j<3;j++)m[j]+=w*formula(x)*x**j*dx/3}
  const model=sample(o,1).model;check("independent normalization quadrature",near(m[0],1,1e-9));check("independent radial mean",near(m[1]*a,model.meanRadiusAngstrom,1e-9));check("independent radial second moment",near(m[2]*a*a,model.rmsRadiusAngstrom**2,1e-9));
  for(const p of [1e-9,0.1,0.5,0.9,0.95,0.99,1-1e-10]){
   const q=M.quantile({species:"H1",orbital:o,probability:p,iterations:56});check("quantile bracket",q.status==="ok"&&q.endpointCDF[0]<=p+1e-14&&q.endpointCDF[1]>=p-1e-14&&q.radiusIntervalAngstrom[1]-q.radiusIntervalAngstrom[0]<1e-12);
   if(p===0.95)metrics.push({orbital:o,mean:model.meanRadiusAngstrom,rms:model.rmsRadiusAngstrom,r95:q.radiusEstimateAngstrom,insideAtBohr:sample(o,1).insideSphereProbability});
  }
 }
 check("ground density at center",near(sample("1s",0).probabilityDensityPerCubicAngstrom,1/(Math.PI*a**3)));
 check("2s radial node",sample("2s",2).probabilityDensityPerCubicAngstrom===0);
 check("2p angular node",M.inspect(req("2p0",[a,0,0])).probabilityDensityPerCubicAngstrom===0&&sample("2p0",1).probabilityDensityPerCubicAngstrom>0);
 check("2p radial distribution orientation invariant",near(M.inspect(req("2p0",[a,0,0])).radialProbabilityDensityPerAngstrom,sample("2p0",1).radialProbabilityDensityPerAngstrom));
 check("tiny radius probability retained",sample("1s",1e-8).insideSphereProbability>0&&sample("2p0",1e-8).insideSphereProbability>0);
 check("copper not approximated silently",M.inspect({...req("1s",[0,0,0]),species:"Cu63"}).status==="unsupported");
 check("invalid axis",M.inspect(req("1s",[0,0,0],[0,0,0])).status==="invalid");
 check("invalid quantile",M.quantile({species:"H1",orbital:"1s",probability:1,iterations:56}).status==="invalid");
 return {fixtures,assertions:Object.values(counts).reduce((a,b)=>a+b,0),counts,metrics};
}
console.log(JSON.stringify(verify(K,M)));
