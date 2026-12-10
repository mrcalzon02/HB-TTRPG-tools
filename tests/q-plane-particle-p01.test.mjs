import * as K from '../tools/q-plane/kernel.mjs';
import * as M from '../tools/q-plane/particle-measurement-benchmark.mjs';
function verify(K,M){
 const counts={};function check(k,b){if(!b)throw Error(k);counts[k]=(counts[k]??0)+1}
 const near=(a,b,t=1e-10)=>Math.abs(a-b)<=t*Math.max(1,Math.abs(a),Math.abs(b)),norm=v=>Math.hypot(...v),dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),base={energyMeV:1,magneticFieldTesla:1,pathLengthM:0.001,pitchCosine:0,minimumCosine:Math.SQRT1_2,samples:32},run=(species,over={})=>M.evaluate({...base,species,...over}),species=["alpha","proton","electron","positron","neutron","gamma"];
 let fixtures=0,metrics=[];
 for(const type of species)for(const E of [0.01,1,100])for(const B of [-1,0,1])for(const z of [-0.6,0,0.6,1]){
  fixtures++;const h=run(type,{energyMeV:E,magneticFieldTesla:B,pitchCosine:z});check("valid track",h.status==="ok");const p=h.particle,m=p.restEnergyMeV;
  check("relativistic mass shell",near(p.totalEnergyMeV*p.totalEnergyMeV-p.momentumMeVPerC*p.momentumMeVPerC,m*m,1e-8));check("speed physical",p.beta>0&&p.beta<=1&&(type==="gamma"?p.beta===1:p.beta<1));
  check("unit heading and Q projection",h.observations.every(o=>near(norm(o.direction),1)&&near(o.headingCosine,dot(o.direction,h.reference.heading))&&near(o.signedDeltaM,dot(o.positionM,h.reference.normal))));
  check("continuous analytic peak covers samples",h.observations.every(o=>Math.abs(o.signedDeltaM)<=h.measurement.maxAbsoluteDeltaM+1e-14&&o.headingCosine>=h.measurement.minHeadingCosine-1e-14));
  check("flight time and path projection",h.observations.every(o=>near(o.positionM[2],z*o.pathLengthM)&&near(o.elapsedSeconds*p.speedMPerS,o.pathLengthM)));
  if(h.field.straight)check("straight controls",h.measurement.maxAbsoluteDeltaM===0&&h.measurement.final.headingCosine===1&&h.measurement.firstNonadherencePathInfimumM===null);
  else{check("Lorentz bending sign",Math.sign(h.measurement.final.signedDeltaM)===Math.sign(-p.chargeE*B)||Math.abs(h.measurement.final.signedDeltaM)<1e-14);check("radius and rigidity",near(h.field.transverseRadiusM,h.field.magneticRigidityTm*Math.sqrt(1-z*z)/Math.abs(B)));}
  if(h.measurement.signedRotationEstimatePerM!==null)check("unaliased signed curvature reconstruction",near(h.measurement.signedRotationEstimatePerM,h.field.signedRotationPerM,1e-8));
  if(h.measurement.firstNonadherencePathInfimumM!==null){const s=h.measurement.firstNonadherencePathInfimumM;check("analytic threshold crossing",s>=0&&s<base.pathLengthM&&near(z*z+(1-z*z)*Math.cos(h.field.signedRotationPerM*s),base.minimumCosine))}
  if(E===1&&B===1&&z===0)metrics.push({species:type,beta:p.beta,momentumMeVPerC:p.momentumMeVPerC,radiusM:h.field.transverseRadiusM,flightSeconds:h.measurement.transitSeconds,deltaM:h.measurement.final.signedDeltaM,coherence:h.measurement.final.headingCosine});
 }
 const e=run("electron"),p=run("positron");check("charge conjugation",e.measurement.final.signedDeltaM===-p.measurement.final.signedDeltaM&&e.measurement.final.headingCosine===p.measurement.final.headingCosine&&e.particle.beta===p.particle.beta);
 const n=run("neutron"),g=run("gamma");check("neutral curvature degeneracy",n.measurement.final.signedDeltaM===g.measurement.final.signedDeltaM&&n.measurement.final.headingCosine===g.measurement.final.headingCosine&&n.measurement.transitSeconds>g.measurement.transitSeconds);
 const momentum=20,kin=(p,m)=>p*p/(Math.hypot(p,m)+m),a=run("alpha",{energyMeV:kin(2*momentum,3727.3794118)}),b=run("proton",{energyMeV:kin(momentum,938.27208943)});
 check("matched rigidity degeneracy",near(a.field.signedRotationPerM,b.field.signedRotationPerM)&&near(a.measurement.final.signedDeltaM,b.measurement.final.signedDeltaM)&&Math.abs(a.particle.beta-b.particle.beta)>0.001);
 const parallel=run("electron",{pitchCosine:1});check("parallel field degeneracy",parallel.field.straight&&parallel.measurement.signedRotationEstimatePerM===null);
 const alias=run("electron",{pathLengthM:0.1,samples:2});check("aliased estimate withheld",alias.measurement.signedRotationEstimatePerM===null&&alias.measurement.firstNonadherencePathInfimumM!==null);
 const crossing=run("electron",{pathLengthM:0.01,minimumCosine:1});check("immediate loss threshold",crossing.measurement.firstNonadherencePathInfimumM===0);
 check("invalid species rejected",run("unknown").code==="particle-record");check("invalid energy rejected",run("gamma",{energyMeV:0}).code==="particle-domain");check("deterministic",JSON.stringify(e)===JSON.stringify(run("electron")));
 // Independent numerical path integration with midpoint heading and explicit signed rotation.
 for(const type of species){const h=run(type),k=h.field.signedRotationPerM,ds=base.pathLengthM/4096;let x=0,y=0;for(let j=0;j<4096;j++){const t=k*(j+0.5)*ds;x+=ds*Math.cos(t);y+=ds*Math.sin(t)}check("independent midpoint integration",Math.hypot(x-h.measurement.final.positionM[0],y-h.measurement.final.positionM[1])<1e-11)}
 return {fixtures,assertions:Object.values(counts).reduce((a,b)=>a+b,0),counts,metrics,matchedRigidity:{alphaBeta:a.particle.beta,protonBeta:b.particle.beta,radiusM:a.field.transverseRadiusM}};
}
console.log(JSON.stringify(verify(K,M)));
