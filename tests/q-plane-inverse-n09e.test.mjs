import * as K from '../tools/q-plane/kernel.mjs';
import * as M from '../tools/q-plane/gravity-delta.mjs';
import * as D from '../tools/q-plane/delta-adherence.mjs';
function verify(K,M,D){
 const {rat,add,sub,mul,div,cmp,fmt,parseRational}=K,q=x=>parseRational(x),Z=rat(0n),O=rat(1n),counts={},num=x=>{const [a,b]=q(x);return Number(a)/Number(b)},contains=(b,x)=>cmp(q(b[0]),x)<=0&&cmp(x,q(b[1]))<=0,eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 function check(k,b){if(!b)throw Error(k);counts[k]=(counts[k]??0)+1}
 const zeros=n=>Array(n).fill(0),axis=(n,i,sign=1)=>zeros(n).map((_,j)=>j===i?sign:0),str=v=>v.map(String),scope=n=>({id:"N09e",frame:"inertial",unit:"normalized",dimension:n});
 const input=(n,center,steps=64)=>({trajectory:{position:axis(n,0),velocity:axis(n,1),gravityCenter:zeros(n),coordinateCenter:center,scale:1,mu:1,duration:Math.PI/2,steps,sampleEvery:steps/4,minimumRadius:1e-8,minimumChartDenominator:1e-10},reference:{id:"initial-plane",frame:"inertial",anchor:str(axis(n,0)),heading:str(axis(n,1)),normal:str(axis(n,0,-1))},minimumCosineSquared:"1/2",depth:5});
 let fixtures=0,metrics=[];
 for(const n of [2,3,4,8,16,32])for(const kind of ["gravity","start-pole","end-pole"]){
  const c=kind==="gravity"?zeros(n):axis(n,kind==="start-pole"?0:1),s=scope(n),i=input(n,c),h=M.inspect(s,i);fixtures++;
  check("both reconstructed",h.status==="ok"&&h.source.status==="certified-reconstruction"&&h.compact.status==="certified-reconstruction");check("physical certification withheld",!h.limitations.physicalTrajectoryBoundsCertified&&!h.limitations.interpolationErrorBoundAvailable&&!h.limitations.integratorErrorBoundAvailable);
  for(const route of [h.source,h.compact]){
   check("complete segment coverage",route.segments.length===4&&route.segments[0].elapsedIntervalClosed[0]==="0"&&route.segments.slice(1).every((x,j)=>x.elapsedIntervalClosed[0]===route.segments[j].elapsedIntervalClosed[1]));
   const b=route.bounds.signedMaximumDeltaBoundsClosed;check("analytic circular Delta approximation",Math.abs(num(b[0])-1)<1e-4&&Math.abs(num(b[1])-1)<1e-4);
   const t=route.horizon.firstNonadherenceElapsedBoundsClosed;check("analytic circular threshold approximation",route.horizon.status==="bounded-first-nonadherence"&&Math.abs(num(t[0])-Math.PI/4)<0.02&&Math.abs(num(t[1])-Math.PI/4)<0.02);
   check("reconstructed peak candidate",route.bounds.candidateSignedPeakElapsedIntervalsClosed.length>0);
   for(let j=0;j<route.segments.length;j++){
    const seg=route.segments[j],p=seg.coefficients.map(v=>v.map(q)),dt=q(seg.duration),z=str(zeros(n));
    const backend=D.inspect(s,{duration:seg.duration,coefficients:seg.coefficients,reference:h.reference,positionError:z,velocityError:z,minimumCosineSquared:h.minimumCosineSquared},i.depth);
    check("exact backend parity",eq(backend.signedMaximumDeltaBoundsClosed,seg.signedMaximumDeltaBoundsClosed)&&eq(backend.adherenceHorizon,seg.adherenceHorizon));
    if(j>0){const prev=route.segments[j-1],v=prev.coefficients.map(v=>v.map(q)),pd=q(prev.duration);
     check("exact C1 checkpoint joins",p.every((a,k)=>cmp(a[0],v[k].reduce(add,Z))===0&&cmp(div(a[1],dt),div(v[k].slice(1).reduce((t,x,l)=>add(t,mul(x,rat(BigInt(l+1)))),Z),pd))===0));
    }
   }
  }
  if(n===2)metrics.push({kind,sourceDelta:h.source.bounds.signedMaximumDeltaBoundsClosed.map(num),compactDelta:h.compact.bounds.signedMaximumDeltaBoundsClosed.map(num),sourceHorizon:h.source.horizon.firstNonadherenceElapsedBoundsClosed.map(num),compactHorizon:h.compact.horizon.firstNonadherenceElapsedBoundsClosed.map(num)});
 }
 const i=input(2,[0,0]),s=scope(2),h=M.inspect(s,i);
 const guard=M.inspect(s,{...i,trajectory:{...i.trajectory,coordinateCenter:[1000,0],minimumChartDenominator:0.001}});check("partial routes separated",guard.source.status==="certified-reconstruction"&&guard.compact.status==="insufficient-checkpoints"&&guard.orbit.compact.code==="compact-source-infinity-guard");
 check("invalid reference rejected",M.inspect(s,{...i,reference:{...i.reference,normal:["2","0"]}}).status==="invalid");
 check("invalid depth rejected",M.inspect(s,{...i,depth:7}).code==="gravity-delta-record");
 check("physical initial guard preserved",M.inspect(s,{...i,trajectory:{...i.trajectory,position:[0,0]}}).code==="gravity-radius-guard");
 check("deterministic reconstruction",eq(h,M.inspect(s,i)));
 // Force a large exact binary denominator with a tiny perpendicular component, while ordinary trajectory remains numerically valid.
 const extreme=M.inspect(s,{...i,trajectory:{...i.trajectory,position:[1,Number.MIN_VALUE]}});
 check("derived adapter explicit",extreme.status==="ok"&&extreme.source.status==="derived-rational-adapter-domain"&&extreme.source.bounds===null);
 return {fixtures,counts,assertions:Object.values(counts).reduce((a,b)=>a+b,0),metrics};
}
console.log(JSON.stringify(verify(K,M,D)));
