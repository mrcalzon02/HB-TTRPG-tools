import * as K from '../tools/q-plane/kernel.mjs';
import * as M from '../tools/q-plane/gravity-referential-selection.mjs';
import * as O from '../tools/q-plane/gravity-trajectory.mjs';
function verify(K,M,O){
 const counts={};function check(k,b){if(!b)throw Error(k);counts[k]=(counts[k]??0)+1}
 const zeros=n=>Array(n).fill(0),axis=(n,i)=>zeros(n).map((_,j)=>i===j?1:0),scope=n=>({id:"N09g",frame:"inertial",unit:"normalized",dimension:n});
 const input=(n,steps=32)=>({trajectory:{position:axis(n,0),velocity:axis(n,1),gravityCenter:zeros(n),mu:1,duration:Math.PI/2,steps,sampleEvery:steps/8,minimumRadius:1e-8,minimumChartDenominator:1e-10},candidates:[{id:"gravity",center:zeros(n),scale:1},{id:"start",center:axis(n,0),scale:1},{id:"end",center:axis(n,1),scale:1}],policy:"allow-source",tolerances:{positionDifference:1e-4,velocityDifference:1e-4,specificEnergyDrift:1e-4,angularMomentumDrift:1e-4,sphereDefect:1e-4,tangencyDefect:1e-4,minimumChartDenominator:1e-8},maxRhsEvaluations:12*steps*7});
 let fixtures=0;const metrics=[];
 for(const n of [2,3,4,8,16,32])for(const steps of [32,64]){
  const p=input(n,steps),s=scope(n),h=M.select(s,p);fixtures++;
  check("all candidate routes assessed",h.status==="ok"&&h.records.length===7&&h.records.every(r=>r.eligible));
  check("source selected in circular controls",h.selected.route==="source");
  check("rhs exact accounting",h.budget.actualRhsEvaluations===p.maxRhsEvaluations&&h.budget.plannedUpperBound===p.maxRhsEvaluations);
  check("one source record",h.records.filter(r=>r.route==="source").length===1);
  check("ranking minimal eligible score",h.selected.score===Math.min(...h.records.filter(r=>r.eligible).map(r=>r.score)));
  check("selected fine matches backend",JSON.stringify(h.selected.fineResult)===JSON.stringify(O.compareProjected(s,{...p.trajectory,coordinateCenter:p.candidates[0].center,scale:1,steps:steps*2,sampleEvery:p.trajectory.sampleEvery*2}).source));
  const c=M.select(s,{...p,policy:"require-compact"});check("compact policy respected",c.selected.route!=="source"&&c.records[0].reasons.includes("policy-excluded"));
  const j=M.select(s,{...p,policy:"require-projected"});check("projection policy respected",j.selected.route==="projected"&&j.rankedEligible.every(x=>x.route==="projected"));
  check("no physical certification",!h.limitations.certifiedErrorBounds&&!h.limitations.globalOptimalReferential&&!h.limitations.inFlightChartSwitching);
  if(n===2)metrics.push({steps,source:h.selected.route,compact:{id:c.selected.candidateId,route:c.selected.route,score:c.selected.score},projected:{id:j.selected.candidateId,score:j.selected.score},scores:h.records.map(r=>({id:r.candidateId,route:r.route,score:r.score}))});
 }
 const s=scope(2),p=input(2),h=M.select(s,p);
 check("deterministic result",JSON.stringify(h)===JSON.stringify(M.select(s,p)));
 const reverse=M.select(s,{...p,candidates:p.candidates.slice().reverse()});check("candidate order independent winner",h.selected.route===reverse.selected.route&&h.selected.candidateId===reverse.selected.candidateId&&h.selected.score===reverse.selected.score);
 const no=M.select(s,{...p,tolerances:{...p.tolerances,positionDifference:1e-20}});check("no eligible explicit",no.statusDetail==="no-eligible-route"&&no.selected===null&&no.rankedEligible.length===0);
 const pre=M.select(s,{...p,maxRhsEvaluations:p.maxRhsEvaluations-1});check("budget rejected before evaluation",pre.status==="budget-exceeded"&&pre.actualRhsEvaluations===0);
 const guard=M.select(s,{...p,candidates:[{id:"far",center:[1000,0],scale:1}],trajectory:{...p.trajectory,minimumChartDenominator:0.001}});check("chart guard leaves source available",guard.selected.route==="source"&&guard.records.filter(x=>x.route!=="source").every(x=>x.reasons.includes("incomplete-route"))&&guard.budget.actualRhsEvaluations<guard.budget.plannedUpperBound);
 const required=M.select(s,{...p,policy:"require-compact",candidates:[{id:"far",center:[1000,0],scale:1}],trajectory:{...p.trajectory,minimumChartDenominator:0.001}});check("no silent source fallback",required.selected===null);
 const strict=M.select(s,{...p,policy:"require-compact",tolerances:{...p.tolerances,sphereDefect:1e-12,tangencyDefect:1e-12}});check("geometry gates select projected",strict.selected.route==="projected"&&strict.records.filter(x=>x.route==="compact").every(x=>!x.eligible));
 const collision=M.select(s,{...p,trajectory:{...p.trajectory,position:[0,0]}});check("physical guard backend retained",collision.status==="undefined"&&collision.backend.code==="gravity-radius-guard");
 check("duplicate candidate ids rejected",M.select(s,{...p,candidates:[p.candidates[0],p.candidates[0]]}).code==="candidate-domain");
 check("invalid tolerances",M.select(s,{...p,tolerances:{...p.tolerances,velocityDifference:0}}).code==="policy-or-tolerance");
 check("fine step cap",M.select(s,{...p,trajectory:{...p.trajectory,steps:2049}}).code==="trajectory-record");
 // Distinct ids with identical referentials must tie-break deterministically.
 const tie=M.select(s,{...p,policy:"require-projected",candidates:[{...p.candidates[0],id:"z"},{...p.candidates[0],id:"a"}]});check("lexical tie break",tie.selected.candidateId==="a");
 return {fixtures,counts,assertions:Object.values(counts).reduce((a,b)=>a+b,0),metrics};
}
console.log(JSON.stringify(verify(K,M,O)));
