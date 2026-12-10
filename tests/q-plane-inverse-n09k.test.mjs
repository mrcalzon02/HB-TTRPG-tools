import * as K from '../tools/q-plane/kernel.mjs';
import * as M from '../tools/q-plane/gravity-referential-selection.mjs';
import {createSelection} from '../tools/q-plane/gravity-referential-selection.mjs';
import * as O from '../tools/q-plane/gravity-trajectory.mjs';
// Frozen N09g selection baseline; backend instrumentation uses current factory.
// N09g bounded numerical referential selection.


function createLegacySelection(K,O){
 const {exact,arr,label,integer,R,bad}=K,finite=x=>typeof x==="number"&&Number.isFinite(x),positive=x=>finite(x)&&x>0,dist=(a,b)=>Math.hypot(...a.map((x,i)=>x-b[i]));
 const keys=["positionDifference","velocityDifference","specificEnergyDrift","angularMomentumDrift","sphereDefect","tangencyDefect","minimumChartDenominator"];
 function select(scope,input){
  if(!exact(scope,["id","frame","unit","dimension"])||!label(scope.id)||!label(scope.frame)||!label(scope.unit)||!integer(scope.dimension,2,32))return bad("scope");
  if(!exact(input,["trajectory","candidates","policy","tolerances","maxRhsEvaluations"]))return bad("selection-record");
  const {trajectory:t,candidates,policy,tolerances:tol,maxRhsEvaluations:budget}=input,n=scope.dimension;
  if(!exact(t,["position","velocity","gravityCenter","mu","duration","steps","sampleEvery","minimumRadius","minimumChartDenominator"])||!integer(t.steps,1,2048)||!integer(t.sampleEvery,1,t.steps)||t.steps%t.sampleEvery!==0||t.steps/t.sampleEvery>64)return bad("trajectory-record");
  if(!["allow-source","require-compact","require-projected"].includes(policy)||!exact(tol,keys)||!keys.every(k=>positive(tol[k]))||tol.minimumChartDenominator>=2)return bad("policy-or-tolerance");
  if(!arr(candidates)||candidates.length<1||candidates.length>8||!integer(budget,1,589824))return bad("candidate-count-or-budget");
  const ids=new Set();for(const c of candidates){if(!exact(c,["id","center","scale"])||!label(c.id)||ids.has(c.id)||!arr(c.center)||c.center.length!==n||!c.center.every(finite)||!positive(c.scale))return bad("candidate-domain");ids.add(c.id)}
  const planned=36*t.steps*candidates.length;
  if(planned>budget)return R("budget-exceeded",{code:"rhs-budget-preflight",requiredUpperBound:planned,maxRhsEvaluations:budget,actualRhsEvaluations:0,selected:null});
  const records=[],routes=new Map();let actual=0;
  function assess(id,kind,coarse,fine){
   const record={candidateId:id,route:kind,coarseStatus:coarse.status,fineStatus:fine.status,coarseCode:coarse.code??null,fineCode:fine.code??null,coarseRhsEvaluations:coarse.rhsEvaluations,fineRhsEvaluations:fine.rhsEvaluations};
   if(coarse.status!=="complete"||fine.status!=="complete")return {...record,eligible:false,reasons:["incomplete-route"],metrics:null,score:null};
   const a=coarse.checkpoints,b=fine.checkpoints;
   if(a.length!==b.length||a.some((x,i)=>x.step*2!==b[i].step||x.time!==b[i].time))return {...record,eligible:false,reasons:["checkpoint-alignment"],metrics:null,score:null};
   const d=fine.diagnostics,c=coarse.diagnostics,metrics={positionDifference:Math.max(...a.map((x,i)=>dist(x.position,b[i].position))),velocityDifference:Math.max(...a.map((x,i)=>dist(x.velocity,b[i].velocity))),specificEnergyDrift:Math.max(d.maxAcceptedSpecificEnergyDrift,c.maxAcceptedSpecificEnergyDrift),angularMomentumDrift:Math.max(d.maxAcceptedAngularMomentumDrift,c.maxAcceptedAngularMomentumDrift),sphereDefect:kind==="source"?null:Math.max(d.maxAcceptedSphereDefect,c.maxAcceptedSphereDefect),tangencyDefect:kind==="source"?null:Math.max(d.maxAcceptedTangencyDefect,c.maxAcceptedTangencyDefect),minimumChartDenominator:kind==="source"?null:Math.min(d.minAcceptedChartDenominator,c.minAcceptedChartDenominator)};
   if(Object.values(metrics).some(x=>x!==null&&!finite(x)))return {...record,eligible:false,reasons:["nonfinite-metric"],metrics:null,score:null};
   const reasons=[];
   if(policy==="require-compact"&&kind==="source"||policy==="require-projected"&&kind!=="projected")reasons.push("policy-excluded");
   for(const k of keys){if(metrics[k]===null)continue;if(k==="minimumChartDenominator"?metrics[k]<tol[k]:metrics[k]>tol[k])reasons.push("tolerance:"+k)}
   // Geometric criteria are gates, not weights in the physical numerical score.
   const ratios=keys.slice(0,4).map(k=>metrics[k]/tol[k]),score=Math.max(...ratios);
   if(!finite(score))reasons.push("nonfinite-score");
   routes.set(JSON.stringify([id,kind]),fine);
   return {...record,eligible:reasons.length===0,reasons,metrics,score:finite(score)?score:null};
  }
  for(let i=0;i<candidates.length;i++){
   const c=candidates[i],p={...t,coordinateCenter:c.center,scale:c.scale},f={...p,steps:2*t.steps,sampleEvery:2*t.sampleEvery};
   const a=O.compareProjected(scope,p);if(a.status!=="ok")return R(a.status,{code:"coarse-backend-rejected",candidateId:c.id,backend:a,actualRhsEvaluations:actual,selected:null});
   actual+=["source","compact","projected"].reduce((s,k)=>s+a[k].rhsEvaluations,0);
   const b=O.compareProjected(scope,f);if(b.status!=="ok")return R(b.status,{code:"fine-backend-rejected",candidateId:c.id,backend:b,actualRhsEvaluations:actual,selected:null});
   actual+=["source","compact","projected"].reduce((s,k)=>s+b[k].rhsEvaluations,0);
   // The source trajectory is independent of chart choice; retain one candidate record.
   if(i===0)records.push(assess(null,"source",a.source,b.source));
   records.push(assess(c.id,"compact",a.compact,b.compact),assess(c.id,"projected",a.projected,b.projected));
  }
  if(actual>planned)throw Error("rhs accounting invariant");
  const order={source:0,compact:1,projected:2},cmpId=(a,b)=>(a??"")<(b??"")?-1:(a??"")>(b??"")?1:0;
  const ranked=records.filter(r=>r.eligible).sort((a,b)=>a.score-b.score||order[a.route]-order[b.route]||cmpId(a.candidateId,b.candidateId)),best=ranked[0]??null;
  return R("ok",{scope,method:"bounded-coarse-fine-referential-selection",policy,tolerances:tol,coarseSteps:t.steps,fineSteps:2*t.steps,budget:{maxRhsEvaluations:budget,plannedUpperBound:planned,actualRhsEvaluations:actual,sourceRepeatedPerCandidate:true},statusDetail:best?"selected":"no-eligible-route",records,rankedEligible:ranked.map(r=>({candidateId:r.candidateId,route:r.route,score:r.score})),selected:best?{candidateId:best.candidateId,route:best.route,score:best.score,referential:best.candidateId===null?null:candidates.find(c=>c.id===best.candidateId),fineResult:routes.get(JSON.stringify([best.candidateId,best.route]))}:null,limitations:{certifiedErrorBounds:false,convergenceOrderEstablished:false,globalOptimalReferential:false,inFlightChartSwitching:false,continuousCollisionClearanceCertified:false,physicalValidation:false,performanceAdvantageEstablished:false}});
 }
 return Object.freeze({select});
}


function verify(K,M,O,Legacy){
 const counts={};function check(k,b){if(!b)throw Error(k);counts[k]=(counts[k]??0)+1}
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),zeros=n=>Array(n).fill(0),axis=(n,i)=>zeros(n).map((_,j)=>i===j?1:0),scope=n=>({id:"N09k",frame:"inertial",unit:"normalized",dimension:n});
 function input(n,k,steps=16){return {trajectory:{position:axis(n,0),velocity:axis(n,1),gravityCenter:zeros(n),mu:1,duration:Math.PI/2,steps,sampleEvery:steps/4,minimumRadius:1e-8,minimumChartDenominator:1e-10},candidates:Array.from({length:k},(_,i)=>({id:"c"+i,center:zeros(n).map((_,j)=>j===0?i/4:j===1?i/8:0),scale:1+i/4})),policy:"allow-source",tolerances:{positionDifference:1e-3,velocityDifference:1e-3,specificEnergyDrift:1e-3,angularMomentumDrift:1e-3,sphereDefect:1e-3,tangencyDefect:1e-3,minimumChartDenominator:1e-8},maxRhsEvaluations:36*steps*k}}
 const metrics=[];let fixtures=0;
 for(const n of [2,3,4,8,16,32])for(const k of [1,3,8]){
  fixtures++;const p=input(n,k),s=scope(n),old=Legacy.select(s,p),h=M.select(s,p),N=p.trajectory.steps;
  check("complete selection",old.status==="ok"&&h.status==="ok");check("rank and records unchanged",eq(h.records,old.records)&&eq(h.rankedEligible,old.rankedEligible)&&eq(h.selected,old.selected)&&h.statusDetail===old.statusDetail);
  check("actual count reduction",h.budget.actualRhsEvaluations===12*N*(1+2*k)&&old.budget.actualRhsEvaluations-h.budget.actualRhsEvaluations===12*N*(k-1));
  check("source once accounting",!h.budget.sourceRepeatedPerCandidate&&h.budget.sourceCoarseRhsEvaluations===4*N&&h.budget.sourceFineRhsEvaluations===8*N&&h.budget.avoidedSourceRhsEvaluations===12*N*(k-1));
  check("tight budget accepted",eq(M.select(s,{...p,maxRhsEvaluations:12*N*(1+2*k)}).selected,h.selected));
  const reject=M.select(s,{...p,maxRhsEvaluations:12*N*(1+2*k)-1});check("tight preflight rejection",reject.status==="budget-exceeded"&&reject.actualRhsEvaluations===0);
  for(const c of p.candidates){const t={...p.trajectory,coordinateCenter:c.center,scale:c.scale},a=O.compareProjected(s,t),b=O.compactRoutes(s,t);check("compact-only exact route parity",eq(a.compact,b.compact)&&eq(a.projected,b.projected)&&!Object.hasOwn(b,"source"))}
  for(const policy of ["require-compact","require-projected"]){const a=Legacy.select(s,{...p,policy}),b=M.select(s,{...p,policy});check("policy parity",eq(a.selected,b.selected)&&eq(a.records,b.records))}
  if(n===2)metrics.push({candidates:k,coarseSteps:N,old:old.budget.actualRhsEvaluations,new:h.budget.actualRhsEvaluations,avoided:h.budget.avoidedSourceRhsEvaluations});
 }
 const s=scope(2),p=input(2,3),far={...p,candidates:[p.candidates[0],{id:"far",center:[1000,0],scale:1},p.candidates[2]],trajectory:{...p.trajectory,minimumChartDenominator:0.001}};
 const a=Legacy.select(s,far),b=M.select(s,far);check("partial guard parity",eq(a.records,b.records)&&eq(a.selected,b.selected)&&b.records.filter(r=>r.candidateId==="far").every(r=>!r.eligible));check("partial actual savings",a.budget.actualRhsEvaluations-b.budget.actualRhsEvaluations===b.budget.avoidedSourceRhsEvaluations);
 const firstFar={...far,candidates:[far.candidates[1],far.candidates[0],far.candidates[2]]};check("first chart failure source reused",eq(M.select(s,firstFar).selected,Legacy.select(s,firstFar).selected));
 const radial={...p,trajectory:{...p.trajectory,velocity:[-1,0],duration:0.5,minimumRadius:0.8}},ra=Legacy.select(s,radial),rb=M.select(s,radial);check("partial physical stop parity",eq(ra.records,rb.records)&&eq(ra.selected,rb.selected)&&ra.budget.actualRhsEvaluations-rb.budget.actualRhsEvaluations===rb.budget.avoidedSourceRhsEvaluations);
 const collision=M.select(s,{...p,trajectory:{...p.trajectory,position:[0,0]}});check("initial physical guard unchanged",collision.status==="undefined"&&collision.backend.code==="gravity-radius-guard");
 // Instrument backend dispatch to prove later charts never execute the source-producing entry point.
 let full=0,compact=0;const instrument={compareProjected:(...a)=>{full++;return O.compareProjected(...a)},compactRoutes:(...a)=>{compact++;return O.compactRoutes(...a)}};
 const A=createSelection(K,instrument),h=A.select(s,p);check("actual dispatch",full===2&&compact===4&&eq(h,M.select(s,p)));
 full=compact=0;A.select(s,{...p,maxRhsEvaluations:1});check("no backend call on budget rejection",full===0&&compact===0);
 return {fixtures,counts,assertions:Object.values(counts).reduce((a,b)=>a+b,0),metrics};
}
console.log(JSON.stringify(verify(K,M,O,createLegacySelection(K,O))));
