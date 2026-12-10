import * as K from '../tools/q-plane/kernel.mjs';
import * as M from '../tools/q-plane/gravity-chart-switching.mjs';
import * as O from '../tools/q-plane/gravity-trajectory.mjs';
function verify(K,M,O){
 const counts={};function check(k,b){if(!b)throw Error(k);counts[k]=(counts[k]??0)+1}
 const zeros=n=>Array(n).fill(0),axis=(n,i,s=1)=>zeros(n).map((_,j)=>i===j?s:0),scope=n=>({id:"N09j",frame:"inertial",unit:"normalized",dimension:n}),dist=(a,b)=>Math.hypot(...a.map((x,i)=>x-b[i]));
 const input=(n,steps)=>({trajectory:{position:axis(n,0),velocity:axis(n,1),gravityCenter:zeros(n),mu:1,duration:2*Math.PI,steps,sampleEvery:steps/16,minimumRadius:1e-8,minimumChartDenominator:0.01},charts:[{id:"east",center:axis(n,0),scale:0.5},{id:"north",center:axis(n,1),scale:0.5},{id:"west",center:axis(n,0,-1),scale:0.5},{id:"south",center:axis(n,1,-1),scale:0.5}],initialChartId:"east",switchPolicy:{triggerDenominator:0.8,minimumGain:0.2,maxSwitches:16}});
 const metrics=[];let fixtures=0;
 for(const n of [2,3,4,8,16,32])for(const steps of [256,512]){
  fixtures++;const i=input(n,steps),s=scope(n),h=M.integrate(s,i),fixed=O.compare(s,{...i.trajectory,coordinateCenter:i.charts[0].center,scale:0.5});
  check("adaptive route complete",h.status==="ok"&&h.statusDetail==="complete"&&h.stepsCompleted===steps);check("switches executed",h.switches.length>=3&&h.switches.length<=16);
  check("aligned checkpoints",h.checkpoints.length===17&&h.final.step===steps);check("rhs budget",h.diagnostics.rhsEvaluations===4*steps&&h.diagnostics.conditioningEvaluations===steps*i.charts.length);
  check("state continuity",h.switches.every(x=>x.positionJump<1e-13&&x.unitMassMomentumJump<1e-13));check("conditioning gains",h.switches.every(x=>x.newDenominator-x.oldDenominator>=i.switchPolicy.minimumGain&&x.oldDenominator<i.switchPolicy.triggerDenominator));
  check("switch provenance",h.switches[0].from===i.initialChartId&&h.switches.slice(1).every((x,k)=>x.from===h.switches[k].to&&x.step>h.switches[k].step));
  check("chart conditioning improved",h.diagnostics.minAcceptedChartDenominator>0.5&&h.diagnostics.minAcceptedChartDenominator>fixed.compact.diagnostics.minAcceptedChartDenominator);
  check("analytic orbit proximity",dist(h.final.position,i.trajectory.position)<1e-3&&dist(h.final.velocity,i.trajectory.velocity)<1e-3);
  check("no physical certificate",!h.limitations.certifiedErrorBounds&&!h.limitations.uncertaintyTransportIncluded&&!h.limitations.symplecticIntegrator);
  const no=M.integrate(s,{...i,switchPolicy:{...i.switchPolicy,maxSwitches:0}});
  check("no-switch fixed parity",no.switches.length===0&&no.checkpoints.every((p,j)=>JSON.stringify(p.position)===JSON.stringify(fixed.compact.checkpoints[j].position)&&JSON.stringify(p.velocity)===JSON.stringify(fixed.compact.checkpoints[j].velocity)));
  check("budget suppression disclosed",no.diagnostics.suppressedSwitches>0);
  if(n===2)metrics.push({steps,switches:h.switches.map(x=>({step:x.step,from:x.from,to:x.to,old:x.oldDenominator,new:x.newDenominator})),adaptiveMinDenominator:h.diagnostics.minAcceptedChartDenominator,fixedMinDenominator:fixed.compact.diagnostics.minAcceptedChartDenominator,adaptivePositionError:dist(h.final.position,i.trajectory.position),fixedPositionError:dist(fixed.compact.final.position,i.trajectory.position),sourcePositionError:dist(fixed.source.final.position,i.trajectory.position),adaptiveVelocityError:dist(h.final.velocity,i.trajectory.velocity),fixedVelocityError:dist(fixed.compact.final.velocity,i.trajectory.velocity),maxPositionJump:h.diagnostics.maxSwitchPositionJump,maxMomentumJump:h.diagnostics.maxSwitchUnitMassMomentumJump});
 }
 const s=scope(2),i=input(2,256);
 const initial=M.integrate(s,{...i,initialChartId:"west",trajectory:{...i.trajectory,minimumChartDenominator:0.2}});check("initial poor chart rescued",initial.statusDetail==="complete"&&initial.switches[0].step===0&&initial.switches[0].to==="east"&&initial.switches[0].oldCompactCovector===null);
 const stop=M.integrate(s,{...i,initialChartId:"west",trajectory:{...i.trajectory,minimumChartDenominator:0.2},switchPolicy:{...i.switchPolicy,maxSwitches:0}});check("guard no silent fallback",stop.statusDetail==="stopped"&&stop.stop.code==="compact-source-infinity-guard"&&stop.final===null);
 const limited=M.integrate(s,{...i,switchPolicy:{...i.switchPolicy,maxSwitches:1}});check("switch cap",limited.switches.length===1&&limited.diagnostics.suppressedSwitches>0);
 check("collision guard",M.integrate(s,{...i,trajectory:{...i.trajectory,position:[0,0]}}).code==="gravity-radius-guard");
 check("invalid duplicate",M.integrate(s,{...i,charts:[i.charts[0],i.charts[0]]}).code==="chart-domain");
 check("invalid hysteresis",M.integrate(s,{...i,switchPolicy:{...i.switchPolicy,minimumGain:0}}).code==="switch-policy");
 check("determinism",JSON.stringify(M.integrate(s,i))===JSON.stringify(M.integrate(s,i)));
 return {fixtures,counts,assertions:Object.values(counts).reduce((a,b)=>a+b,0),metrics};
}
console.log(JSON.stringify(verify(K,M,O)));
