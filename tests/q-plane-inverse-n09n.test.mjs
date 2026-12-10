import * as K from '../tools/q-plane/kernel.mjs';
import * as M from '../tools/q-plane/gravity-integrator-selection.mjs';
import * as S from '../tools/q-plane/gravity-structure-integration.mjs';
import * as V from '../tools/q-plane/gravity-validated-evolution.mjs';
function verify(K,M,S,V,Factory){
 const counts={};function check(k,b){if(!b)throw Error(k);counts[k]=(counts[k]??0)+1}
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),zeros=n=>Array(n).fill(0),axis=(n,i)=>zeros(n).map((_,j)=>i===j?1:0),scope=n=>({id:"N09n",frame:"inertial",unit:"normalized",dimension:n});
 function numeric(n,ratio){return {kind:"numerical",policy:{representation:"any",structure:"any",priority:"accuracy"},evidence:{input:{position:axis(n,0),velocity:axis(n,1),gravityCenter:zeros(n),coordinateCenter:zeros(n),scale:1,mu:1,duration:Math.PI/2,steps:32,sampleEvery:4,minimumRadius:1e-8,minimumChartDenominator:1e-10,verletStepRatio:ratio}},limits:{maxForceEvaluations:3*32*(4+2*ratio)+4,positionDifference:0.01,velocityDifference:0.01,maxEnergyDrift:0.01,maxAngularMomentumDrift:0.01,sphereDefect:1e-8,cotangentDefect:1e-8,minimumChartDenominator:1e-8}}}
 let fixtures=0;const metrics=[];
 for(const n of [2,3,4,8,16,32])for(const ratio of [1,4]){
  fixtures++;const p=numeric(n,ratio),s=scope(n),h=M.evaluate(s,p);
  check("numerical selection complete",h.status==="ok"&&h.statusDetail==="selected"&&h.records.every(x=>x.eligible));
  check("accuracy ranking",h.selected.route==="rk4"&&h.rankedEligible[0]==="rk4");
  check("exact force accounting",h.budget.actual===p.limits.maxForceEvaluations&&h.budget.plannedUpperBound===h.budget.actual);
  check("backend parity",eq(h.evidence.coarse,S.compare(s,p.evidence.input))&&eq(h.selected.result,h.evidence.fine.rk4));
  for(const priority of ["balanced","conservation","work"]){const a=M.evaluate(s,{...p,policy:{...p.policy,priority}});check("priority ranking",a.records.find(x=>x.route===a.selected.route).scores[priority]===Math.min(...a.records.filter(x=>x.eligible).map(x=>x.scores[priority])))}
  const a=M.evaluate(s,{...p,policy:{...p.policy,structure:"exact-real-symplectic"}});check("structure policy",a.selected.route!=="rk4"&&a.records[0].reasons.includes("structure-excluded")&&!a.limitations.binary64SymplecticityCertified);
  const b=M.evaluate(s,{...p,policy:{...p.policy,representation:"compact"}});check("compact policy",b.selected.route==="compactVerlet"&&b.rankedEligible.length===1);
  check("no uncertified guarantee",h.selected.semantics==="uncertified-numerical-estimate"&&!h.limitations.certifiedErrorBounds);
  if(n===2)metrics.push({ratio,accuracy:h.selected.route,conservation:M.evaluate(s,{...p,policy:{...p.policy,priority:"conservation"}}).selected.route,work:M.evaluate(s,{...p,policy:{...p.policy,priority:"work"}}).selected.route,forceEvaluations:h.budget.actual,scores:h.records.map(x=>({route:x.route,scores:x.scores}))});
 }
 const p=numeric(2,1),s=scope(2);
 const reject=M.evaluate(s,{...p,limits:{...p.limits,maxForceEvaluations:p.limits.maxForceEvaluations-1}});check("numerical preflight",reject.status==="budget-exceeded"&&reject.actualForceEvaluations===0);
 const no=M.evaluate(s,{...p,limits:{...p.limits,positionDifference:1e-30}});check("no numerical fallback",no.selected===null&&no.statusDetail==="no-eligible-route");
 const far={...p,evidence:{input:{...p.evidence.input,coordinateCenter:[1000,0],minimumChartDenominator:0.001}}};const f=M.evaluate(s,far);check("independent chart failure",f.selected.route==="rk4"&&f.records[2].reasons.includes("incomplete-route")&&f.budget.actual<f.budget.plannedUpperBound);check("compact failure no fallback",M.evaluate(s,{...far,policy:{...p.policy,representation:"compact"}}).selected===null);
 const collision=M.evaluate(s,{...p,evidence:{input:{...p.evidence.input,position:[0,0]}}});check("initial physical guard",collision.status==="undefined"&&collision.backend.code==="gravity-radius-guard");
 const c={kind:"certified",policy:"require-complete",evidence:{input:{relativePositionBoundsClosed:[["1","1"],["0","0"]],velocityBoundsClosed:[["-2/3","-2/3"],["0","0"]],muBoundsClosed:["2/9","2/9"],duration:"271/1000"},options:{bits:40,maxStep:"1/32",maxSteps:32,maxHalvings:6,maxIterations:6,positionPadding:"1/1024",velocityPadding:"1/1024",minimumRadiusSquared:"1/64"}},limits:{maxFieldEvaluations:1344,maxPositionWidth:"1/100",maxVelocityWidth:"1/10"}};
 const v=M.evaluate(s,c);check("certified selection complete",v.statusDetail==="selected"&&v.selected.semantics==="conditional-certified-enclosure"&&v.selected.result.continuousClearance.requestedIntervalCertified);check("validated backend parity",eq(v.selected.result,V.integrate(s,c.evidence.input,c.evidence.options)));check("field accounting",v.budget.actual===v.evidence.work.fieldEvaluations&&v.budget.actual<=v.budget.plannedUpperBound);
 const partial={...c,evidence:{...c.evidence,options:{...c.evidence.options,maxSteps:1}}};
 check("complete requirement rejects prefix",M.evaluate(s,partial).selected===null&&M.evaluate(s,partial).records[0].reasons.includes("complete-certificate-required"));
 const accepted=M.evaluate(s,{...partial,policy:"allow-certified-prefix"});check("explicit prefix acceptance",accepted.selected.result.statusDetail==="certified-prefix"&&accepted.records[0].certifiedElapsed==="1/32");
 const wide=M.evaluate(s,{...c,limits:{...c.limits,maxPositionWidth:"0"}});check("certificate width gate",wide.selected===null&&wide.records[0].reasons.includes("tolerance:position-width")&&wide.evidence.statusDetail==="certified-complete");
 const badInitial={...c,evidence:{...c.evidence,input:{...c.evidence.input,relativePositionBoundsClosed:[["-1","1"],["0","0"]]}}};check("uncertified zero prefix rejected",M.evaluate(s,{...badInitial,policy:"allow-certified-prefix"}).selected===null);
 check("certified preflight",M.evaluate(s,{...c,limits:{...c.limits,maxFieldEvaluations:1343}}).status==="budget-exceeded");
 let num=0,cert=0;const I=Factory(K,{compare:(...a)=>{num++;return S.compare(...a)}},{integrate:(...a)=>{cert++;return V.integrate(...a)}});
 I.evaluate(s,c);check("certified dispatch isolation",num===0&&cert===1);I.evaluate(s,p);check("numerical dispatch isolation",num===2&&cert===1);
 I.evaluate(s,{...c,limits:{...c.limits,maxFieldEvaluations:1}});I.evaluate(s,{...p,limits:{...p.limits,maxForceEvaluations:1}});check("budget rejects before dispatch",num===2&&cert===1);
 check("unsupported cross-policy",M.evaluate(s,{...p,policy:"require-complete"}).code==="numerical-contract");check("deterministic",eq(v,M.evaluate(s,c))&&eq(M.evaluate(s,p),M.evaluate(s,p)));
 return {fixtures,counts,assertions:Object.values(counts).reduce((a,b)=>a+b,0),metrics,certified:{record:v.records[0],budget:v.budget}};
}
console.log(JSON.stringify(verify(K,M,S,V,M.createIntegratorSelection)));
