// P03d explicit capability registry and operation dispatcher.
import * as K from './kernel.mjs';
import * as P from './particle-pair-interaction.mjs';
import * as A from './atomic-internal-energy.mjs';
import * as C from './atomic-channel-kinematics.mjs';
import * as N from './neutral-particle-channels.mjs';
import * as S from './particle-strange-entry.mjs';
import * as E from './particle-pair-evolution.mjs';
function createRegistry(K,P,A,C,N,S,E){
 const {exact,R,bad}=K;
 const operations=["pair-kinematics","point-coulomb","zbl-repulsion","evolve-point-coulomb","evolve-zbl-repulsion","strange-entry","atomic-thresholds","neutral-reference","neutral-transit","quantum-transition-probability","material-transport","detector-response"];
 function inspect(input){
  if(!exact(input,["reference","transit"]))return bad("registry-pair-record");
  const {reference,transit}=input,base=P.evaluate({reference,transit,interaction:"kinematics"});
  if(base.status!=="ok")return R(base.status,{code:"pair-backend-rejected",backend:base});
  const a=base.reference,b=base.transit,rows=[];
  const row=(id,status,semantics,backend,requirements=[],reason=null)=>rows.push({id,status,semantics,backend,requirements,reason});
  row("pair-kinematics","available","simultaneous-lab-and-invariant-pair-kinematics","particle-pair-interaction");
  for(const model of ["point-coulomb","zbl-repulsion"]){
   const h=P.evaluate({reference,transit,interaction:model}),ok=h.status==="ok"&&h.interaction.status==="ok",reason=ok?null:h.status==="ok"?h.interaction.code:h.code;
   row(model,ok?"available":"blocked","ideal-central-force-control","particle-pair-interaction",[],reason);
   row("evolve-"+model,ok?"conditional":"blocked","classical-numerical-two-body-control","particle-pair-evolution",["durationFs","steps","sampleEvery","normal","minimumHeadingCosine"],reason);
  }
  row("strange-entry","conditional","lab-relative-direction-and-linear-geometry","particle-strange-entry",["orientation","minimumRelativeSpeedMPerS","poleTolerance"]);
  const state=x=>({species:x.species,charge:0,level:"ground"}),atom=a.kind==="neutral-atom"&&b.kind==="neutral-atom";
  const catalog=atom&&A.catalog(state(a)).status==="ok"&&A.catalog(state(b)).status==="ok";
  row("atomic-thresholds",catalog?"conditional":"blocked","nominal-ground-state-atomic-channel-kinematics","atomic-channel-kinematics",["thresholdToleranceEV"],catalog?null:"two-catalogued-neutral-atoms-required");
  for(const [role,p,t] of [["reference",a,b],["transit",b,a]]){
   const supported=(p.species==="gamma"||p.species==="neutron")&&t.restEnergyEV>0;
   const control=supported&&(p.species==="gamma"?t.species==="electron":t.kind==="neutral-atom"||["proton","neutron","alpha"].includes(t.species));
   row("neutral-"+role,supported?"conditional":"blocked",control?"isolated-kinematic-control-and-channel-registry":"channel-registry-only","neutral-particle-channels",["scatteringCosine"],supported?null:"neutral-projectile-and-massive-target-required");
  }
  row("quantum-transition-probability","data-required","not-implemented",null,["validated-channel-specific-interaction-data"],"no-probability-backend");
  row("material-transport","data-required","not-implemented",null,["validated-material-model"],"no-material-transport-backend");
  row("detector-response","data-required","not-implemented",null,["detector-model-and-calibration"],"no-detector-backend");
  return R("ok",{method:"explicit-particle-interaction-capability-registry",species:{reference:a.species,transit:b.species},operations:rows,preflight:{pairBackendEvaluations:3,trajectoryEvaluations:0},limitations:{availabilityAtInitialStateOnly:true,conditionalRequiresBackendValidation:true,modelSelectionDoesNotValidatePhysics:true,automaticFallback:false,atomicThresholdAdapterGroundNeutralOnly:true,probabilitiesImplemented:false,physicalValidation:false}});
 }
 function evaluate(input){
  if(!exact(input,["reference","transit","operation","options"])||!operations.includes(input.operation))return bad("registry-operation-record");
  const {reference,transit,operation,options}=input,report=inspect({reference,transit});
  if(report.status!=="ok")return report;
  const cap=report.operations.find(x=>x.id===operation);
  if(!["available","conditional"].includes(cap.status))return R("unsupported",{code:"operation-not-available",capability:cap,backendDispatched:false});
  if(!exact(options,cap.requirements))return bad("operation-options");
  let result;
  if(["pair-kinematics","point-coulomb","zbl-repulsion"].includes(operation))result=P.evaluate({reference,transit,interaction:operation==="pair-kinematics"?"kinematics":operation});
  else if(operation.startsWith("evolve-"))result=E.integrate({reference,transit,interaction:operation.slice(7),...options});
  else if(operation==="strange-entry")result=S.inspect({reference,transit,...options});
  else if(operation==="atomic-thresholds")result=C.inspect({reference:{atomicState:{species:reference.species,charge:0,level:"ground"},momentumEVPerC:reference.momentumEVPerC},transit:{atomicState:{species:transit.species,charge:0,level:"ground"},momentumEVPerC:transit.momentumEVPerC},...options});
  else if(operation.startsWith("neutral-"))result=N.inspect({reference,transit,projectileRole:operation.slice(8),...options});
  else throw Error("unhandled operation");
  return R(result.status,{method:"explicit-interaction-operation-dispatch",operation,capability:cap,backendDispatched:true,result,limitations:{automaticFallback:false,physicalValidation:false,backendStatusPreserved:true}});
 }
 return Object.freeze({inspect,evaluate});
}
export {createRegistry};
export const {inspect,evaluate}=createRegistry(K,P,A,C,N,S,E);
