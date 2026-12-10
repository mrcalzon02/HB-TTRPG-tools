import * as K from '../tools/q-plane/kernel.mjs';
import * as M from '../tools/q-plane/atomic-internal-energy.mjs';
function verify(K,M){
 const {rat,add,sub,cmp,fmt,parseRational}=K,q=x=>{if(x.includes(".")){const [a,b]=x.split(".");return rat(BigInt(a+b),10n**BigInt(b.length))}return parseRational(x)},counts={};function check(k,b){if(!b)throw Error(k);counts[k]=(counts[k]??0)+1}
 const atoms=["H1","C12","O16","Si28","Cu63","Cu65"],s=(species,charge=0,level="ground")=>({species,charge,level}),run=(a,b,E)=>M.inspect({reference:a,transit:b,availableInternalEnergyEV:E}),find=(h,a,b)=>h.channels.find(x=>x.reference.id===a&&x.transit.id===b);
 let fixtures=0;const metrics=[];
 for(const a of atoms)for(const b of atoms)for(const E of ["0","8","16","100"]){
  fixtures++;const h=run(s(a),s(b),E),rev=run(s(b),s(a),E);check("pair accepted",h.status==="ok"&&rev.status==="ok");
  check("reciprocal energy ledger",h.channels.every(x=>{const y=find(rev,x.transit.id,x.reference.id);return y&&x.nominalEnergyCostEV===y.nominalEnergyCostEV&&x.energeticallyAccessible===y.energeticallyAccessible&&x.emittedElectronCount===y.emittedElectronCount}));
  check("exact budget identity",h.channels.every(x=>cmp(add(q(x.nominalEnergyCostEV),q(x.remainingBudgetEV)),q(E))===0&&x.energeticallyAccessible===(cmp(q(x.remainingBudgetEV),rat(0n))>=0)));
  check("charge and electron balance",h.channels.every(x=>x.reference.target.chargeE+x.transit.target.chargeE-x.emittedElectronCount===0&&x.reference.target.electrons+x.transit.target.electrons+x.emittedElectronCount===h.reference.electrons+h.transit.electrons));
  check("shell counts",h.channels.every(x=>[x.reference.target,x.transit.target].every(y=>y.shellOccupancy.reduce((a,b)=>a+b,0)===y.electrons)));
  check("no probability inferred",h.limitations.transitionProbabilityCalculated===false&&h.limitations.momentumConservationSolved===false);
  if(a==="Cu63"&&b==="Cu63")metrics.push({budget:E,channels:h.channels.length,accessible:h.channels.filter(x=>x.energeticallyAccessible).length,bothIonization:find(h,"ionize","ionize").energeticallyAccessible});
 }
 for(const charge of [0,1,2]){
  const a=s("Cu63",charge),d=M.catalog(a).state,threshold=d.nextGroundIonizationEnergyEV,b=s("H1",1),at=run(a,b,threshold),below=run(a,b,fmt(sub(q(threshold),q("1/1000000"))));check("exact threshold inclusion",find(at,"ionize","unchanged").energeticallyAccessible&&!find(below,"ionize","unchanged").energeticallyAccessible);
  check("ionization target charge",find(at,"ionize","unchanged").reference.target.chargeE===charge+1&&find(at,"ionize","unchanged").emittedElectronCount===1);
 }
 const ex=M.catalog(s("Cu63",0,"D5/2")).state,ground=M.catalog(s("Cu63")).state;check("excited copper occupancy",ex.shellOccupancy[2]===17&&ex.shellOccupancy[3]===2&&ground.shellOccupancy[2]===18);
 const exIon=run(s("Cu63",0,"D5/2"),s("H1",1),"100"),cost=find(exIon,"ionize","unchanged").nominalEnergyCostEV;check("excited ionization energy difference",cmp(add(q(cost),q(ex.excitationEnergyEV)),q(ground.nextGroundIonizationEnergyEV))===0);
 check("no fictitious deexcitation",!exIon.channels.some(x=>x.reference.kind==="excitation"&&cmp(q(x.reference.target.excitationEnergyEV),q(ex.excitationEnergyEV))<=0));
 check("isotope electronic model explicit",M.catalog(s("Cu63")).state.nextGroundIonizationEnergyEV===M.catalog(s("Cu65")).state.nextGroundIonizationEnergyEV&&M.catalog(s("Cu65")).state.neutrons===36);
 check("bare hydrogen no ionization",M.catalog(s("H1",1)).state.ionizationDataStatus==="no-bound-electrons"&&run(s("H1",1),s("H1",1),"100").channels.length===1);
 check("unknown higher stage not zero threshold",M.catalog(s("Cu63",3)).state.ionizationDataStatus==="not-in-catalog"&&run(s("Cu63",3),s("H1",1),"100").channels.length===1);
 check("invalid state rejected",M.catalog(s("Cu63",4)).status==="invalid"&&M.catalog(s("C12",0,"D5/2")).status==="invalid");
 check("negative budget rejected",run(s("Cu63"),s("Cu65"),"-1").status==="invalid");
 check("decimal fraction parity",JSON.stringify(run(s("Cu63"),s("Cu65"),"7.726380"))===JSON.stringify(run(s("Cu63"),s("Cu65"),"386319/50000")));
 check("deterministic",JSON.stringify(run(s("Cu63"),s("Cu65"),"16"))===JSON.stringify(run(s("Cu63"),s("Cu65"),"16")));
 return {fixtures,assertions:Object.values(counts).reduce((a,b)=>a+b,0),counts,metrics,copperExcited:{energyEV:ex.excitationEnergyEV,ionizationCostEV:cost}};
}
console.log(JSON.stringify(verify(K,M)));
