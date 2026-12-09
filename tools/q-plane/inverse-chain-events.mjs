// N07d multi-segment pole event orchestration.
import * as K from './kernel.mjs';
import * as E from './inverse-pole-events.mjs';
import * as J from './inverse-joins.mjs';
function createChain(K,E,J){
 const {add,fmt,parseRational,integer,R,bad}=K,q=x=>parseRational(x);
 function inspect(scope,input,depth=24){
  if(!integer(depth,1,64))return bad("depth");
  const chain=J.audit(scope,input);if(chain.status!=="ok")return chain;
  const events=[],segments=[],junctions=[];let roots=0,unresolved=0,residences=0,merged=0,lastEnd=null;
  for(let i=0;i<chain.segments.length;i++){
   const s=chain.segments[i],offset=q(s.startTime),record={id:s.id,frame:scope.frame,center:s.center,scale:s.scale,coefficients:s.coefficients};
   const loc=E.locate(record,s.duration,depth);if(loc.status!=="ok")return bad("segment-locator");
   const join=i?chain.joins[i-1]:null,connected=join&&join.classification!=="position-gap",residence=loc.statusDetail==="identically-pole",startPole=loc.poleRoots.start,endPole=loc.poleRoots.end;
   if(i)junctions.push({left:join.left,right:join.right,time:join.time,sourceContinuity:join.classification,chartChanged:join.chartChanged,leftPole:segments[i-1].endPole,rightPole:startPole,relationship:!connected?"disconnected":segments[i-1].endPole&&startPole?"shared-pole-contact":segments[i-1].endPole||startPole?"one-sided-chart-pole":"regular",leftResidence:segments[i-1].residence,rightResidence:residence});
   segments.push({id:s.id,startTime:s.startTime,endTime:s.endTime,center:s.center,scale:s.scale,classification:loc.poleClassification,rootCount:loc.distinctEvents,unresolvedDistinctRoots:loc.unresolvedDistinctEvents,startPole,endPole,residence});
   if(residence){residences++;events.push({kind:"pole-residence",segment:s.id,elapsedTimeIntervalClosed:[s.startTime,s.endTime],distinctRoots:null});lastEnd=null;continue}
   roots+=loc.distinctEvents;unresolved+=loc.unresolvedDistinctEvents;
   let nextEnd=null;
   for(const e of loc.events){
    const entry={segment:s.id,center:s.center,scale:s.scale,...e};
    if(e.kind==="exact"){
     const time=fmt(add(offset,q(e.elapsedTime)));
     if(e.q==="0"&&connected&&lastEnd&&lastEnd.time===time){
      lastEnd.kind="shared-junction-pole";lastEnd.contacts.push(entry);lastEnd.junction={left:join.left,right:join.right,sourceContinuity:join.classification,chartChanged:join.chartChanged};merged++;
     }else{
      const event={kind:"exact-pole",time,contacts:[entry],junction:null,distinctRoots:1};events.push(event);if(e.q==="1")nextEnd=event;
     }
    }else events.push({kind:e.kind,elapsedTimeIntervalOpen:e.elapsedTimeIntervalOpen.map(t=>fmt(add(offset,q(t)))),contacts:[entry],distinctRoots:e.distinctRoots});
   }
   lastEnd=nextEnd;
  }
  return R("ok",{scope:chain.scope,mass:chain.mass,duration:chain.duration,depth,sourcePositionContinuous:chain.positionContinuous,segments,junctions,events,summary:{segmentRootOccurrences:roots,mergedEndpointPairs:merged,finiteContactOccurrencesAfterMerge:roots-merged,unresolvedDistinctRoots:unresolved,residenceSegments:residences,finiteGlobalEventCount:residences||!chain.positionContinuous?null:roots-merged,classification:residences?"includes-pole-residence":unresolved?"partial-isolation":"complete-isolation"}});
 }
 return Object.freeze({inspect});
}
export const {inspect}=createChain(K,E,J);
