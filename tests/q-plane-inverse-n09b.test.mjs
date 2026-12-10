import * as K from '../tools/q-plane/kernel.mjs';
import * as M from '../tools/q-plane/gravity-trajectory.mjs';
function verify(K,M){
 const counts={};function check(k,b){if(!b)throw Error(k);counts[k]=(counts[k]??0)+1}
 const norm=v=>Math.hypot(...v),dist=(a,b)=>norm(a.map((x,i)=>x-b[i])),scope=n=>({id:"N09b",frame:"inertial",unit:"declared",dimension:n}),zeros=n=>Array(n).fill(0);
 const input=(n,steps,C)=>({position:[1,...zeros(n-1)],velocity:[0,1,...zeros(n-2)],gravityCenter:zeros(n),coordinateCenter:C,scale:1,mu:1,duration:Math.PI/2,steps,sampleEvery:steps/8,minimumRadius:1e-8,minimumChartDenominator:1e-10});
 const metrics=[];
 for(const n of [2,3,4,8,16,32]){
  for(const center of ["gravity","start-pole","end-pole"]){
   const C=zeros(n);if(center==="start-pole")C[0]=1;if(center==="end-pole")C[1]=1;
   const target=[0,1,...zeros(n-2)],vel=[-1,...zeros(n-1)],rows=[];
   for(const steps of [32,64,128]){
    const h=M.compare(scope(n),input(n,steps,C)),s=h.source,c=h.compact;
    check("both complete",h.status==="ok"&&h.comparison.status==="complete");
    check("matched rhs budget",s.rhsEvaluations===4*steps&&c.rhsEvaluations===4*steps);
    check("sample alignment",h.comparison.matched.length===9&&h.comparison.final.step===steps);
    const se=dist(s.final.position,target)+dist(s.final.velocity,vel),ce=dist(c.final.position,target)+dist(c.final.velocity,vel);
    check("analytic circular orbit accuracy",se<0.00001&&ce<0.0001);
    check("compact constraints near tangent bundle",c.diagnostics.maxAcceptedSphereDefect<0.0001&&c.diagnostics.maxAcceptedTangencyDefect<0.0001);
    check("physical energy drift bounded in control",s.diagnostics.maxAcceptedSpecificEnergyDrift<0.00001&&c.diagnostics.maxAcceptedSpecificEnergyDrift<0.0001);
    check("independent reference and method agreement",h.comparison.final.positionDifference+h.comparison.final.velocityDifference<=se+ce+1e-14);
    check("no certification claim",!h.limitations.certifiedErrorBounds&&!h.limitations.continuousCollisionClearanceCertified);
    rows.push({steps,sourceError:se,compactError:ce,sourceEnergyDrift:s.diagnostics.maxAcceptedSpecificEnergyDrift,compactEnergyDrift:c.diagnostics.maxAcceptedSpecificEnergyDrift,sphereDefect:c.diagnostics.maxAcceptedSphereDefect});
   }
   for(let j=1;j<rows.length;j++){check("source fourth-order convergence control",rows[j-1].sourceError/rows[j].sourceError>10&&rows[j-1].sourceError/rows[j].sourceError<24);check("compact fourth-order convergence control",rows[j-1].compactError/rows[j].compactError>10&&rows[j-1].compactError/rows[j].compactError<24);}
   if(n===2)metrics.push({center,rows});
  }
 }
 const s=scope(2),p=input(2,32,[0,0]);
 const coll=M.compare(s,{...p,position:[0,0]});check("physical collision guard",coll.status==="undefined"&&coll.code==="gravity-radius-guard");
 const guard=M.compare(s,{...p,coordinateCenter:[1000,0],minimumChartDenominator:0.001});check("coordinate guard separate",guard.source.status==="complete"&&guard.compact.status==="stopped"&&guard.compact.code==="compact-source-infinity-guard"&&guard.comparison.status==="partial");
 const rad=M.compare(s,{...p,position:[1,0],velocity:[-1,0],duration:0.5,minimumRadius:0.8});check("radius guard during evolution",rad.source.status==="stopped"&&rad.source.code==="gravity-radius-guard"&&rad.compact.status==="stopped");
 check("nonfinite input rejected",M.compare(s,{...p,mu:Infinity}).status==="invalid");check("invalid step budget",M.compare(s,{...p,steps:4097}).status==="invalid");check("invalid sample cadence",M.compare(s,{...p,sampleEvery:3}).status==="invalid");
 const translated=M.compare(s,{...p,position:[11,20],gravityCenter:[10,20],coordinateCenter:[10,20]});const normal=M.compare(s,p);
 check("translation covariance",dist(translated.source.final.position.map((x,i)=>x-[10,20][i]),normal.source.final.position)<1e-12&&dist(translated.compact.final.position.map((x,i)=>x-[10,20][i]),normal.compact.final.position)<1e-12);
 check("deterministic",JSON.stringify(normal)===JSON.stringify(M.compare(s,p)));
 return {fixtures:54,counts,assertions:Object.values(counts).reduce((a,b)=>a+b,0),metrics};
}
console.log(JSON.stringify(verify(K,M)));
