import * as K from '../tools/q-plane/kernel.mjs';
import * as M from '../tools/q-plane/particle-directional-ensemble.mjs';
import * as T from '../tools/q-plane/particle-entry-transition.mjs';
function verify(K,M,T,Factory){
 const counts={};function check(k,b){if(!b)throw Error(k);counts[k]=(counts[k]??0)+1}
 const near=(a,b,t=1e-9)=>Math.abs(a-b)<=t*Math.max(1,Math.abs(a),Math.abs(b)),dist=(a,b)=>Math.hypot(...a.map((x,i)=>x-b[i])),neg=a=>a.map(x=>-x),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),body=(species,positionAngstrom,momentumEVPerC)=>({species,positionAngstrom,momentumEVPerC});
 const evo={interaction:"zbl-repulsion",durationFs:4,steps:256,sampleEvery:16,normal:[0,1,0],minimumHeadingCosine:0.99},limits={maxForceEvaluations:100000,maxRoutePositionDifferenceAngstrom:1e-9,maxRouteMomentumDifferenceEVPerC:0.01,minimumRelativeMomentumEVPerC:0,directionTolerance:1e-10,resultantTolerance:1e-10},request=(samples,over={})=>({samples,evolution:evo,limits,policy:"require-all",...over});
 const atom=(id,a,b,y,z,w=1)=>({id,weight:w,reference:body(a,[0,0,0],[0,0,0]),transit:body(b,[1,y,z],[-1e7,0,0])});
 let fixtures=0,metrics=[];
 for(const [A,B] of [["Cu63","Cu63"],["Cu63","Cu65"],["Cu65","Cu63"]])for(const offsets of [[[0,0],[0.25,0],[0,0.25]],[[0.25,0],[-0.25,0],[0,0.25],[0,-0.25]]]){
  fixtures++;const samples=offsets.map(([y,z],i)=>atom("s"+i,A,B,y,z)),h=M.inspect(request(samples)),s=h.conditionalSummary,rev=M.inspect(request(samples.map(a=>({...a,reference:a.transit,transit:a.reference})))),r=rev.conditionalSummary;
  check("selected ensemble",h.statusDetail==="selected"&&h.weight.failed===0&&s.outgoing.definedWeight===samples.length);
  check("exact evaluation budget",h.budget.actualForceEvaluations===samples.length*2*(evo.steps+1));
  check("reciprocal lab vector means",dist(s.lab.mean.slice(0,3),neg(r.lab.mean.slice(0,3)))<1e-11&&dist(s.outgoing.meanVector,neg(r.outgoing.meanVector))<1e-11);
  check("reciprocal direction covariance",s.outgoing.covariance.every((v,i)=>v.every((x,j)=>near(x,r.outgoing.covariance[i][j])))&&near(s.outgoing.resultantLength,r.outgoing.resultantLength));
  check("reciprocal local residual",near(s.incidentBasis.mean[0],r.incidentBasis.mean[0])&&near(s.incidentBasis.mean[1],-r.incidentBasis.mean[1])&&near(s.incidentBasis.mean[2],r.incidentBasis.mean[2])&&near(s.incidentBasis.mean[3],r.incidentBasis.mean[3]));
  check("reciprocal reversal weights",s.turn.reversalWeight===r.turn.reversalWeight&&near(s.turn.meanCosine,r.turn.meanCosine));
  check("direction second moment trace",near(s.outgoing.secondMoment.reduce((v,x,i)=>v+x[i],0),1));
  check("backend endpoint parity",h.records.every((r,i)=>eq(r.atom.interactionResidual,T.inspect({evolution:{...evo,reference:samples[i].reference,transit:samples[i].transit},minimumRelativeMomentumEVPerC:0,directionTolerance:1e-10,maxForceEvaluations:2*(evo.steps+1)}).direct.final.interactionResidual)));
  if(offsets.length===4)check("symmetric transverse means cancel",Math.abs(s.incidentBasis.mean[1])<1e-12&&Math.abs(s.incidentBasis.mean[2])<1e-12&&s.incidentBasis.mean[3]>1&&s.incidentBasis.covariance[1][1]>0&&s.incidentBasis.covariance[2][2]>0);
  if(A==="Cu63"&&B==="Cu63")metrics.push({samples:samples.length,resultant:s.outgoing.resultantLength,meanDirection:s.outgoing.meanDirection,meanIncidentResidual:s.incidentBasis.mean,incidentResidualCovariance:s.incidentBasis.covariance,reversalWeight:s.turn.reversalWeight,meanAngleRadians:s.turn.meanAngleRadians});
 }
 const az=d=>[Math.cos(d*Math.PI/180),Math.sin(d*Math.PI/180),0],direction=(samples)=>M.summarizeDirections({samples,resultantTolerance:1e-10});
 const seam=direction([{weight:1,direction:az(359)},{weight:1,direction:az(1)}]);check("azimuth seam not averaged",seam.status==="resolved-resultant"&&dist(seam.meanDirection,[1,0,0])<1e-12&&near(seam.resultantLength,Math.cos(Math.PI/180)));
 const antipodes=direction([{weight:1,direction:[1,0,0]},{weight:1,direction:[-1,0,0]}]);check("antipodal mean undefined",antipodes.meanDirection===null&&antipodes.resultantLength===0&&antipodes.secondMoment[0][0]===1);
 const missing=direction([{weight:3,direction:[0,0,1]},{weight:2,direction:null}]);check("undefined direction weight",missing.definedWeight===3&&missing.undefinedWeight===2&&eq(missing.meanDirection,[0,0,1]));
 check("all directions undefined",direction([{weight:1,direction:null}]).status==="no-resolved-directions");
 check("nonunit direction rejected",direction([{weight:1,direction:[2,0,0]}]).code==="direction-domain");
 const a=atom("good","Cu63","Cu63",0.25,0,3),b={...a,id:"bad",weight:2,transit:{...a.transit,positionAngstrom:[0,0,0]}};
 const strict=M.inspect(request([a,b])),conditional=M.inspect(request([a,b],{policy:"allow-conditional"}));check("failed mass not hidden",strict.selected===null&&conditional.weight.failed===2&&conditional.selected.semantics==="conditional-on-accepted-supplied-atoms"&&conditional.conditionalSummary.lab.weight===3);
 const unresolved=M.inspect(request([a],{limits:{...limits,minimumRelativeMomentumEVPerC:1e9}}));check("unresolved headings retain impulse",unresolved.selected!==null&&unresolved.conditionalSummary.outgoing.undefinedWeight===3&&unresolved.conditionalSummary.incidentBasis===null&&unresolved.conditionalSummary.lab.weight===3);
 check("route disagreement rejected",M.inspect(request([a],{limits:{...limits,maxRoutePositionDifferenceAngstrom:1e-30}})).records[0].reason==="route-agreement-gate");
 let calls=0;const I=Factory(K,{inspect:x=>{calls++;return T.inspect(x)}});check("preflight no dispatch",I.inspect(request([a],{limits:{...limits,maxForceEvaluations:513}})).status==="budget-exceeded"&&calls===0);
 check("deterministic",eq(conditional,M.inspect(request([a,b],{policy:"allow-conditional"}))));
 return {fixtures,assertions:Object.values(counts).reduce((a,b)=>a+b,0),counts,metrics,seamResultant:seam.resultantLength,antipodalResultant:antipodes.resultantLength};
}
console.log(JSON.stringify(verify(K,M,T,M.createDirectionalEnsemble)));
