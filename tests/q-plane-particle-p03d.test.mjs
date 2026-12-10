import * as K from '../tools/q-plane/kernel.mjs';
import * as P from '../tools/q-plane/particle-pair-interaction.mjs';
import * as A from '../tools/q-plane/atomic-internal-energy.mjs';
import * as C from '../tools/q-plane/atomic-channel-kinematics.mjs';
import * as N from '../tools/q-plane/neutral-particle-channels.mjs';
import * as S from '../tools/q-plane/particle-strange-entry.mjs';
import * as E from '../tools/q-plane/particle-pair-evolution.mjs';
import * as M from '../tools/q-plane/particle-interaction-registry.mjs';
function verify(K,M,P,A,C,N,S,E,Factory){
 const counts={};function check(k,b){if(!b)throw Error(k);counts[k]=(counts[k]??0)+1}
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),body=(species,x,p)=>({species,positionAngstrom:x,momentumEVPerC:p}),species=["alpha","proton","electron","positron","neutron","gamma","Cu63","Cu65","H1","C12","O16","Si28"],get=(h,id)=>h.operations.find(x=>x.id===id);
 let fixtures=0,coverage={};
 for(const a of species)for(const b of species){
  fixtures++;const reference=body(a,[0,0,0],[100,0,0]),transit=body(b,[1,0.25,0],[-100,0,0]),input={reference,transit},h=M.inspect(input),rev=M.inspect({reference:transit,transit:reference});
  check("all pair records",h.status==="ok"&&h.operations.length===12&&new Set(h.operations.map(x=>x.id)).size===12);
  check("reciprocal capability",h.operations.every(x=>{const id=x.id==="neutral-reference"?"neutral-transit":x.id==="neutral-transit"?"neutral-reference":x.id,y=get(rev,id);return x.status===y.status&&x.semantics===y.semantics&&x.reason===y.reason}));
  check("force preflight backend parity",["point-coulomb","zbl-repulsion"].every(model=>(get(h,model).status==="available")===(P.evaluate({...input,interaction:model}).interaction.status==="ok")));
  check("catalog scope", (get(h,"atomic-thresholds").status==="conditional")===(a.match(/^(Cu|H1|C12|O16|Si28)/)!==null&&b.match(/^(Cu|H1|C12|O16|Si28)/)!==null));
  check("unimplemented capabilities explicit",["quantum-transition-probability","material-transport","detector-response"].every(id=>get(h,id).status==="data-required"&&get(h,id).backend===null));
  check("preflight bounded",h.preflight.pairBackendEvaluations===3&&h.preflight.trajectoryEvaluations===0);
  for(const x of h.operations){const key=x.id+":"+x.status;coverage[key]=(coverage[key]??0)+1}
 }
 const reference=body("Cu63",[0,0,0],[0,0,0]),transit=body("Cu65",[1,0.25,0],[-1e7,0,0]),p={reference,transit},call=(operation,options={},pair=p)=>M.evaluate({...pair,operation,options});
 check("kinematic dispatch parity",eq(call("pair-kinematics").result,P.evaluate({...p,interaction:"kinematics"})));
 check("zbl dispatch parity",eq(call("zbl-repulsion").result,P.evaluate({...p,interaction:"zbl-repulsion"})));
 const charged={reference:body("proton",[0,0,0],[0,0,0]),transit:body("electron",[1,0.25,0],[-100,0,0])};
 check("coulomb dispatch parity",eq(call("point-coulomb",{},charged).result,P.evaluate({...charged,interaction:"point-coulomb"})));
 const opt={durationFs:0.1,steps:16,sampleEvery:4,normal:[0,1,0],minimumHeadingCosine:0.99};
 check("evolution dispatch parity",eq(call("evolve-zbl-repulsion",opt).result,E.integrate({...p,interaction:"zbl-repulsion",...opt})));
 check("charged evolution dispatch parity",eq(call("evolve-point-coulomb",{...opt,durationFs:0.00001},charged).result,E.integrate({...charged,interaction:"point-coulomb",...opt,durationFs:0.00001})));
 const orient={orientation:{id:"lab",frame:"inertial",xAxis:[1,0,0],zAxis:[0,0,1]},minimumRelativeSpeedMPerS:0,poleTolerance:1e-10};
 check("entry dispatch parity",eq(call("strange-entry",orient).result,S.inspect({...p,...orient})));
 const atom=x=>({atomicState:{species:x.species,charge:0,level:"ground"},momentumEVPerC:x.momentumEVPerC});
 check("atomic dispatch parity",eq(call("atomic-thresholds",{thresholdToleranceEV:1e-6}).result,C.inspect({reference:atom(reference),transit:atom(transit),thresholdToleranceEV:1e-6})));
 const gamma={reference:body("gamma",[0,0,0],[1000,0,0]),transit:body("electron",[1,0,0],[0,0,0])};
 check("neutral reference dispatch parity",eq(call("neutral-reference",{scatteringCosine:0},gamma).result,N.inspect({...gamma,projectileRole:"reference",scatteringCosine:0})));
 const flipped={reference:gamma.transit,transit:gamma.reference};
 check("neutral transit dispatch parity",eq(call("neutral-transit",{scatteringCosine:0},flipped).result,N.inspect({...flipped,projectileRole:"transit",scatteringCosine:0})));
 check("blocked no fallback",call("point-coulomb").status==="unsupported"&&call("point-coulomb").backendDispatched===false);
 check("unknown op rejected",call("unknown").code==="registry-operation-record");
 check("extraneous option rejected",call("pair-kinematics",{interaction:"zbl-repulsion"}).code==="operation-options");
 const invalid=call("evolve-zbl-repulsion",{...opt,steps:0});check("backend rejection retained",invalid.backendDispatched===true&&invalid.status===invalid.result.status&&invalid.status!=="ok");
 check("no probability dispatch",call("quantum-transition-probability").backendDispatched===false);
 let eCalls=0,cCalls=0,nCalls=0,sCalls=0;const spy=Factory(K,P,A,{inspect:x=>{cCalls++;return C.inspect(x)}},{inspect:x=>{nCalls++;return N.inspect(x)}},{inspect:x=>{sCalls++;return S.inspect(x)}},{integrate:x=>{eCalls++;return E.integrate(x)}});
 spy.inspect(p);spy.evaluate({...p,operation:"point-coulomb",options:{}});check("preflight no expensive dispatch",eCalls+cCalls+nCalls+sCalls===0);
 spy.evaluate({...p,operation:"atomic-thresholds",options:{thresholdToleranceEV:1e-6}});check("only selected backend dispatched",cCalls===1&&eCalls+nCalls+sCalls===0);
 check("deterministic registry",eq(M.inspect(p),M.inspect(p)));
 return {fixtures,assertions:Object.values(counts).reduce((a,b)=>a+b,0),counts,coverage};
}
console.log(JSON.stringify(verify(K,M,P,A,C,N,S,E,M.createRegistry)));
