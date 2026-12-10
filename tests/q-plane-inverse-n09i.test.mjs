import * as K from '../tools/q-plane/kernel.mjs';
import * as M from '../tools/q-plane/gravity-structure-integration.mjs';
function verify(K,M){
 const counts={};function check(k,b){if(!b)throw Error(k);counts[k]=(counts[k]??0)+1}
 const zeros=n=>Array(n).fill(0),scope=n=>({id:"N09i",frame:"inertial",unit:"normalized",dimension:n}),dist=(a,b)=>Math.hypot(...a.map((x,i)=>x-b[i]));
 const input=(n,speed,periods,steps,ratio=1)=>({position:[1,...zeros(n-1)],velocity:[0,speed,...zeros(n-2)],gravityCenter:zeros(n),coordinateCenter:[1,...zeros(n-1)],scale:1,mu:1,duration:periods*2*Math.PI*(1/(2-speed*speed))**1.5,steps,sampleEvery:steps/16,minimumRadius:1e-6,minimumChartDenominator:1e-10,verletStepRatio:ratio});
 let fixtures=0,metrics=[];
 for(const n of [2,3,4,8,16,32])for(const speed of [1,0.85])for(const ratio of [1,4]){
  const i=input(n,speed,8,2048,ratio),h=M.compare(scope(n),i),a=h.rk4,b=h.verlet,c=h.compactVerlet;fixtures++;
  check("routes complete",h.status==="ok"&&[a,b,c].every(x=>x.status==="complete"));check("force accounting",a.forceEvaluations===4*i.steps&&b.forceEvaluations===i.steps*ratio+1&&c.forceEvaluations===b.forceEvaluations);
  check("aligned sample times",h.comparison.verletCompact.matched.length===17&&a.checkpoints.every((p,k)=>p.time===b.checkpoints[k].time&&p.time===c.checkpoints[k].time));
  check("canonical conjugacy numerical control",h.comparison.verletCompact.matched.every(x=>x.positionDifference<1e-8&&x.velocityDifference<1e-8));
  check("compact sphere and cotangent",c.diagnostics.maxSphereDefect<1e-14&&c.diagnostics.maxCotangentDefect<1e-13);
  check("angular momentum Verlet conservation",b.diagnostics.maxSpecificAngularMomentumDrift<1e-11&&c.diagnostics.maxSpecificAngularMomentumDrift<1e-10);
  check("finite energy diagnostics", [a,b,c].every(x=>Number.isFinite(x.diagnostics.maxAbsoluteSpecificEnergyDrift)&&Math.abs(x.diagnostics.finalSpecificEnergyDrift)<=x.diagnostics.maxAbsoluteSpecificEnergyDrift));
  check("analytic period proximity",[a,b,c].every(x=>dist(x.final.position,i.position)<0.15&&dist(x.final.velocity,i.velocity)<0.15));
  check("explicit limitations",!h.limitations.certifiedErrorBounds&&!h.limitations.binary64SymplecticityCertified&&!h.limitations.independentCompactForceLaw);
  if(n===2)metrics.push({speed,ratio,periods:8,steps:i.steps,rk4:{force:a.forceEvaluations,energy:a.diagnostics.maxAbsoluteSpecificEnergyDrift,finalEnergy:a.diagnostics.finalSpecificEnergyDrift,angular:a.diagnostics.maxSpecificAngularMomentumDrift,positionError:dist(a.final.position,i.position),velocityError:dist(a.final.velocity,i.velocity)},verlet:{force:b.forceEvaluations,energy:b.diagnostics.maxAbsoluteSpecificEnergyDrift,finalEnergy:b.diagnostics.finalSpecificEnergyDrift,angular:b.diagnostics.maxSpecificAngularMomentumDrift,positionError:dist(b.final.position,i.position),velocityError:dist(b.final.velocity,i.velocity)},compactDifference:h.comparison.verletCompact.final});
 }
 // Independent one-step kick/drift/kick formula on a circular initial state.
 const s=scope(2),i={...input(2,1,1,16),duration:0.1,steps:1,sampleEvery:1},h=M.compare(s,i),x=[0.995,0.1],rho=Math.hypot(...x),v=[-0.05-0.05*x[0]/rho**3,1-0.05*x[1]/rho**3];
 check("independent one step",dist(h.verlet.final.position,x)<1e-15&&dist(h.verlet.final.velocity,v)<1e-15);
 const rev=M.compare(s,{...i,position:h.verlet.final.position,velocity:h.verlet.final.velocity.map(x=>-x)});check("time reversal one step",dist(rev.verlet.final.position,i.position)<1e-14&&dist(rev.verlet.final.velocity,i.velocity.map(x=>-x))<1e-14);
 const guard=M.compare(s,{...i,coordinateCenter:[1000,0],minimumChartDenominator:0.001});check("chart guard independent",guard.rk4.status==="complete"&&guard.verlet.status==="complete"&&guard.compactVerlet.code==="compact-source-infinity-guard");
 check("physical collision guard",M.compare(s,{...i,position:[0,0]}).code==="gravity-radius-guard");
 check("invalid ratio rejected",M.compare(s,{...i,verletStepRatio:2}).code==="domain");
 check("determinism",JSON.stringify(h)===JSON.stringify(M.compare(s,i)));
 return {fixtures,assertions:Object.values(counts).reduce((a,b)=>a+b,0),counts,metrics};
}
console.log(JSON.stringify(verify(K,M)));
