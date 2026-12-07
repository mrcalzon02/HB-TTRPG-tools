import * as Q from "../tools/q-plane/index.mjs";
function integrationTests(Q){
 const {core,transforms,constraints,geometry,succession,integration}=Q;let assertions=0;const groups={};
 const check=(k,x)=>{if(!x)throw Error(k);assertions++;groups[k]=(groups[k]||0)+1},v=r=>{if(r.status!=="ok")throw Error(JSON.stringify(r));return r.value};
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),scope={frame:"F0",plane:"P",epoch:1,unit:"u",source:"S",terminal:"E",progression:"q"},sample=(id,q,delta,lateral)=>({id,q,delta,lateral}),graph=(epoch,A)=>({schema:geometry.SCHEMA,id:`g${epoch}`,scope:{...scope,epoch},chord:"1",sign:1,normalM:String(8*A),lateralM:"0",samples:[sample("start","0",["0","0"],["0","0"]),sample("end","1",["0","0"],["0","0"])],startSlope:[String(4*A),String(4*A)],endSlope:[String(-4*A),String(-4*A)]});
 const f=(id,epoch)=>({id,epoch,unit:"u",context:"H"}),H=["h0","h1"];
 function makeGraph(epoch,A){
  const s={id:`point${epoch}`,frame:f("F0",epoch),contexts:H,point:["1/2","0",String(A)],planeOrigin:["0","0","0"],normal:["0","0","1"]};
  const b={id:`bridge${epoch}`,from:f("F0",epoch),to:f("F1",epoch),contexts:H,maps:[{rotation:[2,3,1],translation:["100000000000000000000","2","-3"]},{rotation:[-1,-2,3],translation:["-4","7","9"]}]};
  const view=v(transforms.view(s,[b])),g=graph(epoch,A),binding={graphId:g.id,sourceId:s.id,plane:"P",context:"h0",sampleId:"middle",q:"1/2"},a=integration.appendViewSample(g,view,binding);
  check("frame to graph exact signed Delta",a.status==="ok"&&a.provenance.derivedDelta===String(A)&&eq(a.value.samples[1].delta,[String(A),String(A)]));
  check("view retains origin",a.provenance.view.source.frame.id==="F0"&&a.provenance.view.frame.id==="F1");
  check("incompatible plane rejected",integration.appendViewSample(g,view,{...binding,plane:"other"}).status==="undefined");
  check("tampered view rejected",integration.appendViewSample(g,{...view,states:[]},binding).status==="invalid");
  check("immutable provenance",Object.isFrozen(a.provenance.view.source.point)&&!Object.isFrozen(g));
  return a.value
 }
 const g1=makeGraph(1,1),g2=makeGraph(2,2);
 const p=integration.integerPeakBounds(g2,16);check("geometry to integer peak",p.status==="ok"&&p.lower==="2"&&p.upper==="2");
 const ts={series:"S-E",frame:"F0",unit:"u",context:"H"},input={scope:ts,graphs:[g1,g2],states:[0,1,2,3],contexts:[0,1],stateCost:3,grid:16,budget:200000};
 const h=integration.peakSuccession(input);check("geometry to temporal optimal cost",h.status==="ok"&&h.temporal.optimalCost===3&&h.temporal.optimalPathCount==="2");
 check("temporal peak candidates",h.temporal.alternatives.every((a,i)=>a.candidates.every(j=>h.temporal.candidates[j].x===i+1)));
 check("temporal retains unresolved context",new Set(h.temporal.alternatives[1].candidates.map(j=>h.temporal.candidates[j].h)).size===2);
 check("global feasibility not claimed",h.globallyFeasible===null&&h.temporal.calibrated===false);
 check("no catalog candidate explicit",integration.peakSuccession({...input,states:[0,1]}).code==="no-catalog-peak");
 check("series plane mismatch",integration.peakSuccession({...input,graphs:[g1,{...g2,scope:{...g2.scope,plane:"other"}}]}).status==="undefined");
 const B=(attachment,branch,domain)=>({attachment,branch,progression:"q",frame:"F0",epoch:2,quantity:"peak-label",unit:"u",context:"H",domain}),from=B("S","VT+",["known"]),mid=B("M","VR-",["2"]),to=B("E","VT+",["0","1","2","3"]),mk=(id,from,to,tuples)=>v(core.createRelation({id,from,to,contexts:H,tuples}));
 const a=mk("geometry-support",from,mid,H.map(h=>[h,"known",p.lower])),b=mk("labels",mid,to,H.map(h=>[h,p.lower,p.lower])),r=v(core.compose(a,b,"support"));
 const mapping=H.flatMap(context=>to.domain.map(target=>({state:`${context}:${target}`,context,target}))),cs={population:"one-system",frame:"F0",epoch:2,context:"H",unit:"count"},n={schema:constraints.SCHEMA,scope:cs,states:mapping.map(x=>x.state),total:1,observations:[]},binding={population:cs.population,source:"known",observationId:"allowed-support",mapping};
 const c=integration.constrainCounts(n,r,binding);check("relation to population excludes unsupported labels",c.status==="ok"&&c.value.observations[0].event.length===6&&c.provenance.relation.lineage.length===2);
 const ans=constraints.solve(c.value,[{id:"peak2",event:mapping.filter(x=>x.target==="2").map(x=>x.state)},{id:"h0",event:mapping.filter(x=>x.context==="h0").map(x=>x.state)}]);
 check("joint exact peak query",ans.status==="ok"&&eq(ans.bounds[0].probability,["1","1"])&&ans.feasibleCount==="2");
 check("no invented context probability",eq(ans.bounds[1].probability,["0","1"]));
 check("relation population scope mismatch",integration.constrainCounts({...n,scope:{...cs,epoch:3}},r,binding).status==="undefined");
 check("mapping duplication rejected",integration.constrainCounts(n,r,{...binding,mapping:[mapping[0],...mapping.slice(1,-1),mapping[0]]}).status==="invalid");
 check("replay exact",eq(integration.peakSuccession(JSON.parse(JSON.stringify(input))),h));
 const neg={...g1,sign:-1,startSlope:["-4","-4"],endSlope:["4","4"],samples:g1.samples.map(s=>({...s,delta:s.id==="middle"?["-1","-1"]:s.delta}))};
 check("negative signed excursion",integration.integerPeakBounds(neg,16).lower==="1");
 return {assertions,groups,workflow:{peakBounds:[p.lower,p.upper],optimalCost:h.temporal.optimalCost,optimalPaths:h.temporal.optimalPathCount,feasibleHistograms:ans.feasibleCount,peakProbability:ans.bounds[0].probability,contextProbability:ans.bounds[1].probability}}
}
console.log(JSON.stringify(integrationTests(Q),null,2));
