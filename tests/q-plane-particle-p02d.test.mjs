import * as K from '../tools/q-plane/kernel.mjs';
import * as M from '../tools/q-plane/particle-strange-entry.mjs';
function verify(K,M){
 const counts={};function check(k,b){if(!b)throw Error(k);counts[k]=(counts[k]??0)+1}
 const near=(a,b,t=1e-10)=>Math.abs(a-b)<=t*Math.max(1,Math.abs(a),Math.abs(b)),dist=(a,b)=>Math.hypot(...a.map((x,i)=>x-b[i])),neg=a=>a.map(x=>-x),dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),body=(species,positionAngstrom,momentumEVPerC)=>({species,positionAngstrom,momentumEVPerC});
 const f={id:"lab",frame:"inertial",xAxis:[1,0,0],zAxis:[0,0,1]},rot={id:"rotated",frame:"inertial",xAxis:[0,1,0],zAxis:[0,0,1]},turn=a=>[-a[1],a[0],a[2]],req=(A,B,orientation=f)=>({reference:A,transit:B,orientation,minimumRelativeSpeedMPerS:0,poleTolerance:1e-10});
 let fixtures=0;const metrics=[];
 for(const species of ["Cu63","Cu65","alpha","proton","electron","positron","neutron","gamma"])for(const theta of [0,Math.PI/6,Math.PI/2,5*Math.PI/6,Math.PI])for(const phi of [0,Math.PI/2,Math.PI,3*Math.PI/2]){
  fixtures++;const v=theta===0?[0,0,1]:theta===Math.PI?[0,0,-1]:[Math.sin(theta)*Math.cos(phi),Math.sin(theta)*Math.sin(phi),Math.cos(theta)],A=body("Cu63",[1,2,3],[0,0,0]),B=body(species,[2,2.25,3.5],v.map(x=>x*10000)),p=req(A,B),h=M.inspect(p),e=h.entry.transitRelativeToReference,rev=M.inspect(req(B,A));
  check("full spherical domain",h.status==="ok"&&near(e.polarRadians,theta)&&e.polarRadians>=0&&e.polarRadians<=Math.PI);
  check("reciprocal vector",dist(h.entry.labDirection,neg(rev.entry.labDirection))<1e-12&&dist(e.localDirection,neg(rev.entry.transitRelativeToReference.localDirection))<1e-12);
  check("antipodal polar",near(e.polarRadians+rev.entry.transitRelativeToReference.polarRadians,Math.PI));
  check("radial approach invariant",near(h.entry.approachCosine,rev.entry.approachCosine)&&near(h.entry.approachAngleRadians,rev.entry.approachAngleRadians));
  check("impact geometry reciprocal",near(h.linearGeometry.impactMagnitudeAngstrom,rev.linearGeometry.impactMagnitudeAngstrom)&&dist(h.linearGeometry.impactVectorAngstrom,neg(rev.linearGeometry.impactVectorAngstrom))<1e-12&&near(h.linearGeometry.closestApproachTimeFs,rev.linearGeometry.closestApproachTimeFs));
  check("impact orthogonality",Math.abs(dot(h.linearGeometry.impactVectorAngstrom,h.entry.labDirection))<1e-12&&near(h.linearGeometry.impactMagnitudeAngstrom**2+h.linearGeometry.signedAlongTrackAngstrom**2,h.relative.separationAngstrom**2));
  const d=M.decode({orientation:f,direction:{polarRadians:e.polarRadians,azimuthRadians:e.azimuthRadians}});check("angle roundtrip",d.status==="ok"&&dist(d.labDirection,h.entry.labDirection)<1e-12);
  const rr=M.inspect(req({...A,positionAngstrom:turn(A.positionAngstrom),momentumEVPerC:turn(A.momentumEVPerC)},{...B,positionAngstrom:turn(B.positionAngstrom),momentumEVPerC:turn(B.momentumEVPerC)},rot));
  check("rotated frame equivariance",dist(rr.entry.transitRelativeToReference.localDirection,e.localDirection)<1e-12&&near(rr.entry.approachCosine,h.entry.approachCosine));
  check("pole semantics",theta===0||theta===Math.PI?e.azimuthStatus==="pole"&&e.azimuthRadians===null:e.azimuthStatus==="defined"&&near(Math.cos(e.azimuthRadians),Math.cos(phi))&&near(Math.sin(e.azimuthRadians),Math.sin(phi)));
  if(species==="Cu63"&&theta===Math.PI/2)metrics.push({phi,polar:e.polarRadians,azimuth:e.azimuthRadians,approachCosine:h.entry.approachCosine,impactAngstrom:h.linearGeometry.impactMagnitudeAngstrom,closestTimeFs:h.linearGeometry.closestApproachTimeFs});
 }
 const A=body("Cu63",[0,0,0],[10000,0,0]),B=body("Cu63",[1,0.25,0],[-10000,0,0]),h=M.inspect(req(A,B));
 check("moving copper pair",h.entry.motionClass==="approaching"&&near(h.linearGeometry.impactMagnitudeAngstrom,0.25)&&h.linearGeometry.closestApproachTimeFs>0);
 const rec=M.inspect(req(B,{...A,momentumEVPerC:[-20000,0,0]}));check("receding motion",rec.entry.motionClass==="receding"&&rec.linearGeometry.closestApproachTimeFs<0);
 const zero=M.inspect(req(A,{...B,momentumEVPerC:A.momentumEVPerC}));check("zero speed explicit",zero.relative.directionStatus==="zero-relative-motion"&&zero.entry.transitRelativeToReference===null&&zero.linearGeometry===null);
 const low=M.inspect({...req(A,B),minimumRelativeSpeedMPerS:1e9});check("resolution threshold",low.relative.directionStatus==="below-speed-threshold"&&low.entry.labDirection===null);
 const co=M.inspect(req(A,{...B,positionAngstrom:A.positionAngstrom}));check("coincident radial direction undefined",co.relative.radialStatus==="coincident-centers"&&co.entry.approachAngleRadians===null&&co.linearGeometry.impactMagnitudeAngstrom===0);
 const nearPole=M.inspect(req(body("Cu63",[0,0,0],[0,0,0]),body("Cu63",[1,0,0],[1e-8,0,10000])));check("near pole vector retained",nearPole.entry.transitRelativeToReference.azimuthStatus==="ill-conditioned"&&nearPole.entry.transitRelativeToReference.azimuthRadians===null&&nearPole.entry.transitRelativeToReference.localDirection[0]>0);
 check("near pole missing azimuth not invented",M.decode({orientation:f,direction:{polarRadians:nearPole.entry.transitRelativeToReference.polarRadians,azimuthRadians:null}}).code==="azimuth-required-away-from-pole");
 check("invalid orientation rejected",M.inspect(req(A,B,{...f,xAxis:[0,0,1]})).code==="orientation-domain");
 check("invalid angle rejected",M.decode({orientation:f,direction:{polarRadians:-1,azimuthRadians:0}}).code==="polar-domain");
 check("translation invariance",dist(M.inspect(req({...A,positionAngstrom:[3,2,1]},{...B,positionAngstrom:[4,2.25,1]})).linearGeometry.impactVectorAngstrom,h.linearGeometry.impactVectorAngstrom)<1e-12);
 check("determinism",JSON.stringify(h)===JSON.stringify(M.inspect(req(A,B))));
 return {fixtures,assertions:Object.values(counts).reduce((a,b)=>a+b,0),counts,metrics,movingCopper:{entry:h.entry,linearGeometry:h.linearGeometry}};
}
console.log(JSON.stringify(verify(K,M)));
