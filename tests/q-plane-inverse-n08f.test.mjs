import * as K from '../tools/q-plane/kernel.mjs';
import * as M from '../tools/q-plane/uncertainty-evaluation.mjs';
import {createEvaluation} from '../tools/q-plane/uncertainty-evaluation.mjs';
import * as C from '../tools/q-plane/inverse-phase-uncertainty.mjs';
import * as E from '../tools/q-plane/inverse-phase-ensemble.mjs';
import * as F from '../tools/q-plane/inverse-frame-uncertainty.mjs';
import * as D from '../tools/q-plane/direction-uncertainty.mjs';
import * as T from '../tools/q-plane/delta-adherence.mjs';
function verify(K,M,C,E,F,D,T){
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),counts={};function check(k,b){if(!b)throw Error(k);counts[k]=(counts[k]??0)+1}
 const scope={id:"N08f",frame:"absolute",unit:"declared",dimension:1,scale:"1"},ds={id:"N08f-dir",frame:"absolute",unit:"declared",dimension:1},ts={...ds,dimension:2},state={position:["0"],momentum:["2"]},cov=[["1","0"],["0","1"]],tol=Object.fromEntries(["positionMeanSquared","momentumMeanSquared","positionCovarianceFrobeniusSquared","momentumCovarianceFrobeniusSquared","crossCovarianceFrobeniusSquared"].map(k=>[k,"0"]));
 const sample=(id,x,p)=>({id,position:[x],momentum:[p],weight:"1"}),ens={kind:"finite-ensemble",input:{samples:[sample("a","-1","2"),sample("b","1","2")],tolerance:tol}},local={kind:"local-covariance",state,covariance:cov},frame={center:["0"],orientation:[["1"]],rotationModes:[]},observer={kind:"observer-covariance",frame,state,covariance:Array.from({length:4},(_,i)=>Array.from({length:4},(_,j)=>i===j?"1":"0"))},region={kind:"ellipsoid",region:{mean:["3"],covariance:[["1"]],radiusSquared:"1"},reference:{id:"heading",frame:"absolute",vector:["1"]},minBits:8,maxBits:96},trajectory={kind:"bounded-cubic",depth:4,input:{duration:"1",coefficients:[["0","1"],["0","0","1"]],reference:{id:"plane",frame:"absolute",anchor:["0","0"],heading:["1","0"],normal:["0","1"]},positionError:["0","0"],velocityError:["0","0"],minimumCosineSquared:"1/2"}};
 const run=(s,goal,policy,evidence)=>M.evaluate(s,{goal,policy,evidence});
 const h=run(scope,"phase-moments","require-exact",ens);check("exact ensemble chosen",h.selectedMethod==="exact-finite-weighted-ensemble"&&eq(h.backend,E.inspect(scope,ens.input)));check("exact mean semantic",h.result.meanSemantics==="exact-declared-ensemble-mean"&&eq(h.result.position,["0","0"]));
 const fallback=run(scope,"phase-moments","prefer-validated-linear",ens);check("linear outside tolerance fallback",fallback.selectedMethod==="exact-finite-weighted-ensemble"&&fallback.reason==="linear-comparison-exceeds-tolerance");
 const single={...ens,input:{...ens.input,samples:[sample("a","0","2")]}},v=run(scope,"phase-moments","prefer-validated-linear",single);check("validated approximation chosen",v.selectedMethod==="first-order-ensemble-validated"&&v.diagnostics.linearEligibleOnSuppliedEnsemble);check("exact comparator retained",eq(v.backend,E.inspect(scope,single.input))&&v.diagnostics.validationScope==="supplied-ensemble-only");check("no speed claim",v.diagnostics.performanceAdvantageEstablished===false);
 check("allow-linear still prefers exact ensemble",run(scope,"phase-moments","allow-linear",single).selectedMethod==="exact-finite-weighted-ensemble");
 const l=run(scope,"phase-moments","allow-linear",local);check("local backend equivalence",eq(l.backend,C.propagate(scope,state,cov))&&l.selectedMethod==="first-order-local-covariance");check("nominal not exact mean",l.result.meanSemantics==="transformed-nominal-not-exact-mean"&&l.diagnostics.linearEligibleOnSuppliedEnsemble===null);
 const o=run(scope,"phase-moments","allow-linear",observer);check("observer backend equivalence",eq(o.backend,F.propagate(scope,frame,state,observer.covariance))&&o.selectedMethod==="first-order-joint-observer-phase-covariance");
 for(const e of [local,observer]){check("exact moments rejected",run(scope,"phase-moments","require-exact",e).reason==="moments-alone-do-not-determine-nonlinear-distribution");check("unvalidated linear rejected",run(scope,"phase-moments","prefer-validated-linear",e).status==="unsupported")}
 const dr=run(ds,"direction-bounds","certified-bounds",region);check("ellipsoid backend equivalence",eq(dr.result,D.inspect(ds,region.region,region.reference,8)));check("precision short circuit",dr.diagnostics.attempts.length===1&&!dr.diagnostics.precisionExhausted);check("no probability claim",dr.diagnostics.populationConfidenceEstablished===false);
 const origin=run(ds,"direction-bounds","certified-bounds",{...region,region:{...region.region,mean:["1"]}});check("origin not cured by precision",origin.result.directionStatus==="zero-direction-possible"&&origin.diagnostics.attempts.length===1);
 const tr=run(ts,"delta-adherence","certified-bounds",trajectory);check("Delta backend equivalence",eq(tr.result,T.inspect(ts,trajectory.input,trajectory.depth)));check("hard bound semantics",tr.diagnostics.physicalPredictionEstablished===false);
 for(const e of [local,observer,ens,trajectory])check("no covariance to hard directional bounds",run(ds,"direction-bounds","certified-bounds",e).status==="unsupported");
 for(const e of [local,observer,ens,region])check("no covariance to hard trajectory bounds",run(ts,"delta-adherence","certified-bounds",e).status==="unsupported");
 check("invalid policy",run(scope,"phase-moments","certified-bounds",local).code==="policy");check("invalid goal",run(scope,"other","allow-linear",local).code==="goal");check("invalid shape",M.evaluate(scope,{goal:"phase-moments"}).code==="request");
 const invalid=run(scope,"phase-moments","allow-linear",{...local,covariance:[["-1","0"],["0","1"]]});check("backend invalid preserved",invalid.status==="invalid"&&invalid.backend.code==="covariance-not-psd"&&invalid.selectedMethod===null);
 check("unknown fields rejected",run(scope,"phase-moments","allow-linear",{...local,extra:true}).code==="covariance-evidence");check("invalid precision",run(ds,"direction-bounds","certified-bounds",{...region,minBits:40,maxBits:8}).code==="ellipsoid-evidence-or-precision");
 const big={...ens,input:{...ens.input,samples:[{...sample("a","0","0"),weight:"1/"+(10n**90n+1n)},{...sample("b","1","1"),weight:"1/"+(10n**90n+3n)}]}};
 const b=run(scope,"phase-moments","prefer-validated-linear",big);check("adapter fallback retains exact",b.selectedMethod==="exact-finite-weighted-ensemble"&&b.reason==="linear-comparison-unavailable"&&b.backend.comparison===null);
 // A thin anisotropic ellipse has a separator margin smaller than the initial dyadic root enclosure.
 // Inject instrumented backend only for refinement-loop protocol checks; real backends tested above.
 let seen=[];const fake={inspect(s,r,h,bits){seen.push(bits);return K.R("ok",{directionStatus:bits<32?"norm-bound-needs-refinement":"certified-enclosure"})}};
 const A=createEvaluation(K,C,E,F,fake,T);
 const ar=A.evaluate(ds,{goal:"direction-bounds",policy:"certified-bounds",evidence:region});check("refine until certified",eq(seen,[8,16,32])&&ar.result.directionStatus==="certified-enclosure");
 seen=[];const er=A.evaluate(ds,{goal:"direction-bounds",policy:"certified-bounds",evidence:{...region,maxBits:12}});check("bounded refinement exhaustion",eq(seen,[8,12])&&er.diagnostics.precisionExhausted);
 // Actual rational near-boundary case: isotropic one-dimensional C=2, mu slightly above sqrt(2).
 const near={...region,region:{mean:["14142135623730951/10000000000000000"],covariance:[["2"]],radiusSquared:"1"}};
 const nr=run(ds,"direction-bounds","certified-bounds",near);check("real near-boundary refinement",nr.diagnostics.attempts.length>1&&nr.result.directionStatus==="certified-enclosure");
 const cap=run(ds,"direction-bounds","certified-bounds",{...near,maxBits:8});check("real precision cap",cap.diagnostics.precisionExhausted&&cap.result.origin.status==="excluded"&&cap.result.projection===null);
 return {counts,assertions:Object.values(counts).reduce((a,b)=>a+b,0)};
}
console.log(JSON.stringify(verify(K,M,C,E,F,D,T)));
