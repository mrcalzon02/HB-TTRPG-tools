import * as K from '../tools/q-plane/kernel.mjs';
import * as M from '../tools/q-plane/delta-adherence.mjs';
function verify(K,M){
 const {rat,add,sub,mul,div,neg,cmp,fmt,parseRational}=K,Z=rat(0n),O=rat(1n),T=rat(2n),q=x=>parseRational(x),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),sq=x=>mul(x,x),contains=(b,x)=>cmp(q(b[0]),x)<=0&&cmp(x,q(b[1]))<=0,counts={};
 function check(k,b){if(!b)throw Error(k);counts[k]=(counts[k]??0)+1}
 const zeros=n=>Array(n).fill("0"),axis=(n,i)=>Array.from({length:n},(_,j)=>i===j?"1":"0"),scope=n=>({id:"N08e",frame:"absolute",unit:"declared",dimension:n});
 function input(n,p,err="0"){return {duration:"1",coefficients:[...p,...Array.from({length:n-2},()=>["0"])],reference:{id:"plane",frame:"absolute",anchor:zeros(n),heading:axis(n,0),normal:axis(n,1)},positionError:Array(n).fill(err),velocityError:zeros(n),minimumCosineSquared:"1/2"}}
 const run=(p,depth=6)=>M.inspect(scope(p.coefficients.length),p,depth);
 const h=run(input(2,[["0","1"],["0","0","1"]]),5);
 check("analytic crossing bracket",h.adherenceHorizon.status==="bounded-first-nonadherence"&&contains(h.adherenceHorizon.firstNonadherenceElapsedBoundsClosed,rat(1n,2n)));
 check("signed maximum exact",eq(h.signedMaximumDeltaBoundsClosed,["1","1"]));check("absolute maximum squared exact",eq(h.maximumAbsoluteDeltaSquaredBoundsClosed,["1","1"]));
 const straight=run(input(2,[["0","2"],["0","1"]]));check("full prefix adherent",straight.adherenceHorizon.status==="guaranteed-through-observation"&&straight.adherenceHorizon.guaranteedAdherentPrefixEnd==="1");
 const stopped=run(input(2,[["1"],["2"]]));check("zero velocity nonadherence",eq(stopped.adherenceHorizon.firstNonadherenceElapsedBoundsClosed,["0","0"]));
 const reversed=run(input(2,[["0","-1"],["0"]]));check("opposite heading nonadherence",eq(reversed.adherenceHorizon.firstNonadherenceElapsedBoundsClosed,["0","0"]));
 const uncertain=run({...input(2,[["0","1"],["0"]]),velocityError:["1","1"]});check("ambiguous direction retained",uncertain.adherenceHorizon.status==="unresolved-no-certified-failure"&&!uncertain.adherenceHorizon.initialAdherenceGuaranteed);
 const signed=run(input(2,[["0","1"],["-3","1"]],"1/10"));check("negative signed maximum distinguished",eq(signed.signedMaximumDeltaBoundsClosed,["-21/10","-19/10"])&&eq(signed.maximumAbsoluteDeltaSquaredBoundsClosed,["841/100","961/100"]));
 const curve=run(input(2,[["0","1"],["0","1","-1"]]),4);check("interior peak exact",eq(curve.signedMaximumDeltaBoundsClosed,["1/4","1/4"])&&curve.candidateSignedPeakIntervals.some(b=>contains(b,rat(1n,2n))));
 const equality=run(input(2,[["0","1"],["0","1"]]));check("threshold equality adherent",equality.adherenceHorizon.status==="guaranteed-through-observation");
 check("nonunit normal rejected",run({...input(2,[["0","1"],["0"]]),reference:{...input(2,[["0","1"],["0"]]).reference,normal:["0","2"]}}).status==="invalid");
 check("nonorthogonal normal rejected",run({...input(2,[["0","1"],["0"]]),reference:{...input(2,[["0","1"],["0"]]).reference,normal:["1","0"]}}).status==="invalid");
 check("zero threshold rejected",run({...input(2,[["0","1"],["0"]]),minimumCosineSquared:"0"}).status==="invalid");
 check("negative error rejected",run({...input(2,[["0","1"],["0"]]),velocityError:["-1","0"]}).status==="invalid");
 let seed=0x514e3865;function next(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed}
 const val=()=>String((next()>>>8)%7-3),poly=(p,t)=>p.reduceRight((v,c)=>add(mul(v,t),q(c)),Z);
 let fixtures=0;
 for(const n of [2,3,4,8,16,32])for(let j=0;j<8;j++){
  fixtures++;const p=Array.from({length:n},()=>[val(),val(),val(),val()]),i={...input(n,p.slice(0,2),"1/10"),coefficients:p,velocityError:Array(n).fill("1/20"),duration:String(j%3+1)},r=run(i,4);
  check("valid generated trajectory",r.status==="ok");check("ordered cells",r.intervals.length===16&&r.intervals[0].qIntervalClosed[0]==="0"&&r.intervals.at(-1).qIntervalClosed[1]==="1");
  for(let k=0;k<=32;k++){
   const t=rat(BigInt(k),32n),cell=r.intervals[Math.min(15,Math.floor(k/2))],delta=add(poly(p[1],t),rat(k%2?1n:-1n,10n)),v=p.map((x,l)=>add(div(poly(x.slice(1).map((c,i)=>fmt(mul(q(c),rat(BigInt(i+1))))),t),q(i.duration)),rat((k+l)%2?1n:-1n,20n))),norm=v.reduce((s,x)=>add(s,sq(x)),Z),adherent=cmp(v[0],Z)>0&&cmp(mul(T,sq(v[0])),norm)>=0;
   check("sample signed Delta enclosure",contains(cell.signedDeltaBoundsClosed,delta));check("sample speed enclosure",contains(cell.speedSquaredBoundsClosed,norm));check("sample heading enclosure",contains(cell.dotBoundsClosed,v[0]));check("adherence certificate sound",cell.status==="unresolved"||(cell.status==="guaranteed-adherent")===adherent);
   check("maximum bound covers sample",cmp(delta,q(r.signedMaximumDeltaBoundsClosed[1]))<=0&&cmp(sq(delta),q(r.maximumAbsoluteDeltaSquaredBoundsClosed[1]))<=0);
  }
 }
 return {fixtures,counts,assertions:Object.values(counts).reduce((a,b)=>a+b,0)};
}
console.log(JSON.stringify(verify(K,M)));
