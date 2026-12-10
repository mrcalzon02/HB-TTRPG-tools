import * as K from '../tools/q-plane/kernel.mjs';
import * as M from '../tools/q-plane/neutral-particle-channels.mjs';
function verify(K,M){
 const counts={};function check(k,b){if(!b)throw Error(k);counts[k]=(counts[k]??0)+1}
 const near=(a,b,t=1e-9)=>Math.abs(a-b)<=t*Math.max(1,Math.abs(a),Math.abs(b)),body=(species,p)=>({species,positionAngstrom:[0,0,0],momentumEVPerC:[p,0,0]}),run=(a,b,cos,role="transit")=>M.inspect({reference:b,transit:a,projectileRole:role,scatteringCosine:cos}),m=939565421.94;
 let fixtures=0,metrics=[];
 for(const species of ["H1","C12","O16","Si28","Cu63","Cu65","proton","neutron"])for(const E of [1,1000,100000])for(const cos of [-1,0,1]){
  fixtures++;const a=body("neutron",Math.sqrt(E*(E+2*m))),b=body(species,0),h=run(a,b,cos),r=run(b,a,cos,"reference"),x=h.control;
  check("elastic kinematics",h.status==="ok"&&x.id==="intact-target-elastic"&&near(x.incidentKineticEV,E)&&x.targetRecoilKineticEV>=0&&x.outgoingNeutronKineticEV>=-1e-8);
  check("conservation",near(x.targetRecoilKineticEV+x.outgoingNeutronKineticEV,E));
  check("angle endpoints",cos===1?x.targetRecoilKineticEV===0:cos===-1?near(x.targetRecoilKineticEV,x.maxTargetRecoilKineticEV):near(x.targetRecoilKineticEV,x.maxTargetRecoilKineticEV/2));
  check("reference role invariance",JSON.stringify(x)===JSON.stringify(r.control));
  check("no probability invented",h.channels.every(c=>c.crossSection===null&&c.probability===null));
  if(species==="Cu63"&&E===1000&&cos===0)metrics.push({control:"neutron-Cu63",incident:E,recoil:x.targetRecoilKineticEV,remaining:x.outgoingNeutronKineticEV});
 }
 for(const E of [1000,100000,1000000])for(const cos of [-1,0,1]){
  fixtures++;const a=body("gamma",E),b=body("electron",0),h=run(a,b,cos),r=run(b,a,cos,"reference"),x=h.control;
  check("Compton energy balance",h.status==="ok"&&near(x.outgoingPhotonEnergyEV+x.electronRecoilKineticEV,E));
  check("Compton recoil mass shell",near(x.electronRecoilMomentumEVPerC**2,x.electronRecoilKineticEV*(x.electronRecoilKineticEV+2*510998.95069),1e-8));
  check("Compton reciprocal roles",JSON.stringify(x)===JSON.stringify(r.control));
  check("Compton forward no transfer",cos!==1||x.electronRecoilKineticEV===0);
  if(E===100000&&cos===0)metrics.push({control:"photon-free-electron",incident:E,recoil:x.electronRecoilKineticEV,remaining:x.outgoingPhotonEnergyEV});
 }
 for(const s of ["H1","C12","O16","Si28","Cu63","Cu65"]){const h=run(body("gamma",100000),body(s,0),0);check("bound atom not free electron",h.control===null&&h.channels.length===4&&h.channels.every(x=>x.status==="data-required"))}
 const moving=run(body("gamma",100000),body("electron",100000),0),E=100000*(Math.hypot(510998.95069,100000)-100000)/510998.95069;check("moving target Doppler energy",near(moving.targetRestFrame.incidentEnergyEV,E));
 check("nonneutral projectile rejected",run(body("proton",1000),body("Cu63",0),0).code==="neutral-projectile-required");
 check("photon target rest frame rejected",run(body("gamma",1000),body("gamma",-1000),0).code==="massive-target-required");
 check("invalid cosine",run(body("gamma",1000),body("electron",0),2).status==="invalid");
 check("deterministic",JSON.stringify(moving)===JSON.stringify(run(body("gamma",100000),body("electron",100000),0)));
 return {fixtures,assertions:Object.values(counts).reduce((a,b)=>a+b,0),counts,metrics};
}
console.log(JSON.stringify(verify(K,M)));
