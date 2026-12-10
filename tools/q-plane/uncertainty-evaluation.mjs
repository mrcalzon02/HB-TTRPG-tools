// N08f evidence-aware uncertainty evaluation.
import * as K from './kernel.mjs';
import * as C from './inverse-phase-uncertainty.mjs';
import * as E from './inverse-phase-ensemble.mjs';
import * as F from './inverse-frame-uncertainty.mjs';
import * as D from './direction-uncertainty.mjs';
import * as T from './delta-adherence.mjs';
function createEvaluation(K,C,E,F,D,T){
 const {exact,integer,R,bad}=K;
 function evaluate(scope,request){
  if(!exact(request,["goal","policy","evidence"]))return bad("request");
  const {goal,policy,evidence:e}=request;
  if(!e||typeof e!=="object")return bad("evidence");
  const phase=goal==="phase-moments",direction=goal==="direction-bounds",delta=goal==="delta-adherence";
  if(!phase&&!direction&&!delta)return bad("goal");
  if(phase?!["require-exact","allow-linear","prefer-validated-linear"].includes(policy):policy!=="certified-bounds")return bad("policy");
  const reject=(reason)=>R("unsupported",{goal,policy,evidenceKind:typeof e.kind==="string"?e.kind:null,reason,selectedMethod:null,result:null});
  const failed=(method,r)=>R(r.status,{goal,policy,evidenceKind:e.kind,attemptedMethod:method,selectedMethod:null,result:null,reason:"backend-rejected-evidence",backend:r});
  const finish=(method,reason,result,diagnostics,extra={})=>R("ok",{goal,policy,evidenceKind:e.kind,selectedMethod:method,reason,result,diagnostics,...extra});
  if(phase&&e.kind==="finite-ensemble"){
   if(!exact(e,["kind","input"]))return bad("ensemble-evidence");
   const r=E.inspect(scope,e.input);if(r.status!=="ok")return failed("exact-finite-weighted-ensemble",r);
   const validated=r.linearizedComparisonStatus==="within-declared-tolerance",chooseLinear=policy==="prefer-validated-linear"&&validated;
   const reason=chooseLinear?"declared-tolerances-met-on-this-ensemble":policy==="require-exact"?"exact-finite-distribution-required":policy==="allow-linear"?"exact-finite-evidence-available":r.linearizedComparisonStatus==="linearized-adapter-domain"?"linear-comparison-unavailable":"linear-comparison-exceeds-tolerance";
   const selected=chooseLinear?{position:r.comparison.nominalCompact.position,momentum:r.comparison.nominalCompact.momentum,covariance:r.comparison.linearizedCovariance,meanSemantics:"transformed-nominal-not-exact-mean"}:{position:r.compact.meanPosition,momentum:r.compact.meanMomentum,covariance:r.compact.covariance,meanSemantics:"exact-declared-ensemble-mean"};
   return finish(chooseLinear?"first-order-ensemble-validated":"exact-finite-weighted-ensemble",reason,selected,{linearComparisonStatus:r.linearizedComparisonStatus,linearEligibleOnSuppliedEnsemble:validated,validationScope:"supplied-ensemble-only",bothMethodsComputed:true,performanceAdvantageEstablished:false},{backend:r});
  }
  if(phase&&(e.kind==="local-covariance"||e.kind==="observer-covariance")){
   const observer=e.kind==="observer-covariance";
   if(!exact(e,observer?["kind","frame","state","covariance"]:["kind","state","covariance"]))return bad("covariance-evidence");
   if(policy!=="allow-linear")return reject(policy==="require-exact"?"moments-alone-do-not-determine-nonlinear-distribution":"no-finite-ensemble-to-validate-linear-approximation");
   const method=observer?"first-order-joint-observer-phase-covariance":"first-order-local-covariance",r=observer?F.propagate(scope,e.frame,e.state,e.covariance):C.propagate(scope,e.state,e.covariance);
   if(r.status!=="ok")return failed(method,r);
   return finish(method,"linear-approximation-explicitly-permitted",{position:r.compact.position,momentum:r.compact.momentum,covariance:r.compact.covariance,meanSemantics:"transformed-nominal-not-exact-mean"},{linearEligibleOnSuppliedEnsemble:null,validationScope:"none",finiteDistributionExact:false},{backend:r});
  }
  if(direction&&e.kind==="ellipsoid"){
   if(!exact(e,["kind","region","reference","minBits","maxBits"])||!integer(e.minBits,8,96)||!integer(e.maxBits,e.minBits,96))return bad("ellipsoid-evidence-or-precision");
   let bits=e.minBits;const attempts=[];let r;
   while(true){
    r=D.inspect(scope,e.region,e.reference,bits);if(r.status!=="ok")return failed("certified-ellipsoid",r);
    attempts.push({bits,status:r.directionStatus});
    if(r.directionStatus!=="norm-bound-needs-refinement"||bits===e.maxBits)break;
    bits=Math.min(e.maxBits,bits*2);
   }
   return finish("certified-ellipsoid","explicit-bounded-direction-region",r,{attempts,precisionExhausted:r.directionStatus==="norm-bound-needs-refinement",boundSemantics:"conditional-on-declared-region",populationConfidenceEstablished:false});
  }
  if(delta&&e.kind==="adaptive-bounded-cubic"){
   if(!exact(e,["kind","input","options"]))return bad("adaptive-bounded-cubic-evidence");
   const r=T.inspectAdaptive(scope,e.input,e.options);if(r.status!=="ok")return failed("adaptive-bernstein-intervals",r);
   return finish("adaptive-bernstein-intervals","explicit-bounded-cubic-with-refinement-budget",r,{boundSemantics:"conditional-on-declared-hard-bounds",physicalPredictionEstablished:false,stopReason:r.adaptive.stopReason,targetsMet:r.adaptive.targetsMet});
  }
  if(delta&&e.kind==="bounded-cubic"){
   if(!exact(e,["kind","input","depth"])||!integer(e.depth,0,8))return bad("bounded-cubic-evidence");
   const r=T.inspect(scope,e.input,e.depth);if(r.status!=="ok")return failed("certified-bernstein-intervals",r);
   return finish("certified-bernstein-intervals","explicit-pointwise-position-and-velocity-bounds",r,{boundSemantics:"conditional-on-declared-hard-bounds",physicalPredictionEstablished:false});
  }
  return reject("evidence-does-not-support-requested-goal");
 }
 return Object.freeze({evaluate});
}
export {createEvaluation};
export const {evaluate}=createEvaluation(K,C,E,F,D,T);
