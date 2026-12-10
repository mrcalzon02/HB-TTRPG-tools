// P03a tabulated atomic states and nominal internal energy channel ledger.
import * as K from './kernel.mjs';
function createAtomicChannels(K){
 const {rat,add,sub,div,cmp,fmt,parseRational,exact,integer,R,bad}=K,Z=rat(0n);
 function q(s){if(typeof s!=="string"||s.length>96)return null;if(/^-?\d+\.\d+$/.test(s)){const [a,b]=s.split(".");return rat(BigInt(a+b),10n**BigInt(b.length))}return parseRational(s,96)}
 const conversion=q("8065.544005"),neutralSource="https://physics.nist.gov/cgi-bin/ASD/ie.pl?at_num_out=on&e_out=0&el_name_out=on&format=0&order=0&sp_name_out=on&spectra=H-Ds+i&submit=Retrieve+Data&units=1",cuSource="https://physics.nist.gov/cgi-bin/ASD/ie.pl?biblio=on&e_out=0&format=0&shells_out=on&sp_name_out=on&spectra=Cu&unc_out=on&units=1",levelsSource="https://physics.nist.gov/PhysRefData/Handbook/Tables/coppertable5.htm";
 const atoms={H1:[1,1,"H"],C12:[6,12,"C"],O16:[8,16,"O"],Si28:[14,28,"Si"],Cu63:[29,63,"Cu"],Cu65:[29,65,"Cu"]};
 const g=(shells,configuration,ie=null,uncertainty=null)=>({shells,configuration,ie,uncertainty});
 const data={H:[g([1],"1s1","13.598434599702"),g([],"bare nucleus")],C:[g([2,4],"[He] 2s2 2p2","11.2602880"),g([2,3],"[He] 2s2 2p1")],O:[g([2,6],"[He] 2s2 2p4","13.618055"),g([2,5],"[He] 2s2 2p3")],Si:[g([2,8,4],"[Ne] 3s2 3p2","8.15168"),g([2,8,3],"[Ne] 3s2 3p1")],Cu:[g([2,8,18,1],"[Ar] 3d10 4s1","7.726380","0.000004"),g([2,8,18],"[Ar] 3d10","20.29239","0.00006"),g([2,8,17],"[Ar] 3d9","36.841","0.012"),g([2,8,16],"[Ar] 3d8")]};
 const levels=[["D5/2","[Ar] 3d9 4s2","11202.565",[2,8,17,2]],["D3/2","[Ar] 3d9 4s2","13245.423",[2,8,17,2]],["P1/2","[Ar] 3d10 4p1","30535.302",[2,8,18,1]],["P3/2","[Ar] 3d10 4p1","30783.686",[2,8,18,1]]];
 function state(s){
  if(!exact(s,["species","charge","level"])||!Object.hasOwn(atoms,s.species))return null;
  const [z,A,element]=atoms[s.species],states=data[element];if(!integer(s.charge,0,states.length-1)||typeof s.level!=="string")return null;
  const d=states[s.charge];let energy=Z,configuration=d.configuration,shells=d.shells,levelSource=element==="Cu"?cuSource:null,cm=null;
  if(s.level!=="ground"){if(element!=="Cu"||s.charge!==0)return null;const lev=levels.find(x=>x[0]===s.level);if(!lev)return null;energy=div(q(lev[2]),conversion);configuration=lev[1];shells=lev[3];levelSource=levelsSource;cm=lev[2];}
  if(shells.reduce((a,b)=>a+b,0)!==z-s.charge)throw Error("electron occupancy invariant");
  return {species:s.species,element,massNumber:A,protons:z,neutrons:A-z,electrons:z-s.charge,chargeE:s.charge,level:s.level,configuration,shellOccupancy:shells,excitationEnergyEV:fmt(energy),wavenumberCmInverse:cm,levelSource,configurationProvenance:levelSource?"NIST-tabulated":"standard-shell-bookkeeping",nextGroundIonizationEnergyEV:d.ie,nextGroundIonizationUncertaintyEV:d.uncertainty,ionizationSource:d.ie===null?null:element==="Cu"?cuSource:neutralSource,ionizationDataStatus:d.ie!==null?"tabulated":z===s.charge?"no-bound-electrons":"not-in-catalog"};
 }
 function catalog(input){const s=state(input);return s?R("ok",{state:s,limitations:{isotopeSpecificSpectroscopy:false,spatialElectronDensityIncluded:false,completeSpectrum:false}}):bad("atomic-state-domain")}
 function options(s){
  const start=state(s),energy=q(start.excitationEnergyEV),list=[{id:"unchanged",kind:"unchanged",target:start,cost:Z}];
  if(start.element==="Cu"&&s.charge===0)for(const [id] of levels){const target=state({...s,level:id}),cost=sub(q(target.excitationEnergyEV),energy);if(cmp(cost,Z)>0)list.push({id:"excite:"+id,kind:"excitation",target,cost});}
  if(start.nextGroundIonizationEnergyEV!==null){const target=state({...s,charge:s.charge+1,level:"ground"}),cost=sub(q(start.nextGroundIonizationEnergyEV),energy);if(!target||cmp(cost,Z)<=0)throw Error("ionization threshold invariant");list.push({id:"ionize",kind:"single-ionization",target,cost});}
  return list;
 }
 function inspect(input){
  if(!exact(input,["reference","transit","availableInternalEnergyEV"]))return bad("pair-record");
  const a=state(input.reference),b=state(input.transit),budget=q(input.availableInternalEnergyEV);if(!a||!b||!budget||cmp(budget,Z)<0)return bad("pair-domain");
  const channels=[];
  for(const x of options(input.reference))for(const y of options(input.transit)){const cost=add(x.cost,y.cost),left=sub(budget,cost);channels.push({reference:{id:x.id,kind:x.kind,target:x.target},transit:{id:y.id,kind:y.kind,target:y.target},nominalEnergyCostEV:fmt(cost),remainingBudgetEV:fmt(left),energeticallyAccessible:cmp(left,Z)>=0,emittedElectronCount:Number(x.kind==="single-ionization")+Number(y.kind==="single-ionization")});}
  return R("ok",{method:"tabulated-atomic-internal-energy-ledger",reference:a,transit:b,availableInternalEnergyEV:fmt(budget),channels,coverage:{referenceNextIonization:a.ionizationDataStatus,transitNextIonization:b.ionizationDataStatus,referenceSelectedExcitationLevels:a.element==="Cu"&&a.chargeE===0,transitSelectedExcitationLevels:b.element==="Cu"&&b.chargeE===0},limitations:{nominalThresholdsOnly:true,reportedUncertaintiesAreNotHardBounds:true,energyBudgetExternallyDeclared:true,incidentEnergyAutomaticallyConverted:false,momentumConservationSolved:false,selectionRulesApplied:false,transitionProbabilityCalculated:false,simultaneousChannelsDynamicallyPredicted:false,chargeExchangeIncluded:false,deexcitationIncluded:false,completeSpectrum:false,isotopeShiftsIncluded:false,physicalValidation:false}});
 }
 return Object.freeze({catalog,inspect});
}
export const {catalog,inspect}=createAtomicChannels(K);
