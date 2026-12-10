import * as K from '../tools/q-plane/kernel.mjs';
import * as M from '../tools/q-plane/gravity-nonlinear-bounds.mjs';
function verify(K,M){
 const {rat,add,sub,mul,div,neg,cmp,fmt,parseRational}=K,Z=rat(0n),O=rat(1n),q=x=>parseRational(x),sq=x=>mul(x,x),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),contains=(b,x)=>cmp(q(b[0]),x)<=0&&cmp(x,q(b[1]))<=0,subset=(a,b)=>contains(b,q(a[0]))&&contains(b,q(a[1])),dot=(a,b)=>a.reduce((s,x,i)=>add(s,mul(x,b[i])),Z),counts={};
 function check(k,b){if(!b)throw Error(k);counts[k]=(counts[k]??0)+1}
 const zeros=n=>Array(n).fill("0"),axis=(n,i)=>zeros(n).map((x,j)=>i===j?"1":x),scope=n=>({id:"N09h",frame:"absolute",unit:"declared",dimension:n}),base=n=>({position:axis(n,0),gravityCenter:zeros(n),mu:"1",mass:"2",modes:[],direction:null}),mode=(id,p,g,u="0")=>({id,position:p,gravityCenter:g,mu:u}),opts={bits:40,maxDepth:6,maxCells:64,maxCellAccelerationWidth:"1/8"},run=(x,o=opts)=>M.inspect(scope(x.position.length),x,o);
 const b=base(2),p=run(b);
 check("exact point radius",p.clearance.status==="certified-positive"&&eq(p.region.radiusSquaredBoundsClosed,["1","1"]));check("exact point field",eq(p.field.accelerationBoundsClosed,[["-1","-1"],["0","0"]])&&eq(p.field.forceBoundsClosed,[["-2","-2"],["0","0"]])&&eq(p.field.specificPotentialBoundsClosed,["-1","-1"]));
 const common=run({...b,modes:[mode("shared",["100","-50"],["100","-50"])]});check("common mode exact cancellation",eq(common.field,p.field)&&common.refinement.cellCount===1);
 const correlated={...b,position:["1","1"],modes:[mode("t",["1","-1"],zeros(2))]},root=run(correlated,{...opts,maxCells:1}),refined=run(correlated,opts);
 check("root box cannot exclude zero",root.clearance.status==="not-excluded"&&root.field===null);check("subdivision proves clearance",refined.clearance.status==="certified-positive"&&refined.field!==null&&cmp(q(refined.region.radiusSquaredBoundsClosed[0]),Z)>0);
 check("subdivision accounting",refined.refinement.evaluated===2*refined.refinement.cellCount-1&&refined.refinement.trace.length===refined.refinement.cellCount-1);
 const collision=run({...b,position:["0","0"],modes:[mode("t",["1","0"],zeros(2))]});check("midpoint collision witness",collision.clearance.status==="collision-witness"&&eq(collision.clearance.witness,["0"])&&collision.field===null);
 const end=run({...b,modes:[mode("t",["1","0"],zeros(2))]});check("endpoint collision witness",end.clearance.status==="collision-witness"&&eq(end.clearance.witness,["-1"]));
 const off=run({...b,position:["1/3","0"],modes:[mode("t",["1","0"],zeros(2))]});check("nondyadic collision not falsely excluded",off.clearance.status==="not-excluded"&&off.field===null);
 const strength=run({...b,modes:[mode("mu",zeros(2),zeros(2),"1/2")]});check("strength bounds",eq(strength.region.muBoundsClosed,["1/2","3/2"])&&eq(strength.field.accelerationMagnitudeBoundsClosed,["1/2","3/2"]));
 check("nonpositive strength rejected",run({...b,modes:[mode("mu",zeros(2),zeros(2),"1")]}).code==="nonpositive-gravity-strength-region");
 const dir={id:"inward",frame:"absolute",vector:["-1","0"],minimumCosineSquared:"1/2"};
 check("direction exact adherent",run({...b,direction:dir}).direction.status==="guaranteed-adherent");check("direction exact nonadherent",run({...b,direction:{...dir,vector:["1","0"]}}).direction.status==="guaranteed-nonadherent");
 check("no division at collision",run({...b,position:zeros(2)}).clearance.status==="collision-witness");check("invalid budget",run(b,{...opts,maxCells:0}).code==="domain-or-options");check("invalid direction",run({...b,direction:{...dir,vector:zeros(2)}}).code==="direction-domain");
 const irr=run({...b,position:["1","1"]}),irr2=run({...b,position:["1","1"]},{...opts,bits:8});check("irrational nested bounds",subset(irr.field.accelerationBoundsClosed[0],irr2.field.accelerationBoundsClosed[0])&&subset(irr.field.specificPotentialBoundsClosed,irr2.field.specificPotentialBoundsClosed));
 function compareRadical(b,c,x){ // compare b/sqrt(c) to rational x; c>0
  const sb=cmp(b,Z),sx=cmp(x,Z);if(sb!==sx)return sb<sx?-1:1;if(sb===0)return 0;
  const z=cmp(sq(b),mul(c,sq(x)));return sb>0?z:-z;
 }
 function radicalContained(bounds,b,c){return compareRadical(b,c,q(bounds[0]))>=0&&compareRadical(b,c,q(bounds[1]))<=0;}
 let seed=0x514e3968;function next(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed}
 const val=()=>fmt(rat(BigInt((next()>>>8)%7)-3n,8n)),vec=n=>Array.from({length:n},val);
 let fixtures=0,samples=0;
 for(const n of [2,3,4,8,16,32])for(let j=0;j<6;j++){
  fixtures++;const x=vec(n);x[0]="4";const g=zeros(n),modes=Array.from({length:1+j%3},(_,i)=>mode("m"+i,vec(n),vec(n),"1/8")),i={...base(n),position:x,gravityCenter:g,mu:"2",modes,direction:{id:"inward",frame:"absolute",vector:axis(n,0).map((x,i)=>i===0?"-1":x),minimumCosineSquared:"1/4"}};
  const a=run(i,{...opts,maxDepth:3,maxCells:8}),b=run(i,{...opts,maxCells:1});
  check("valid generated region",a.status==="ok"&&a.clearance.status==="certified-positive");check("global radius nesting",subset(a.region.radiusSquaredBoundsClosed,b.region.radiusSquaredBoundsClosed));check("global field nesting",subset(a.field.accelerationMagnitudeBoundsClosed,b.field.accelerationMagnitudeBoundsClosed)&&a.field.accelerationBoundsClosed.every((x,i)=>subset(x,b.field.accelerationBoundsClosed[i])));
  check("budget and accounting",a.cells.length<=8&&a.refinement.evaluated===2*a.cells.length-1&&a.cells.every(c=>c.depth<=3));
  check("deterministic",eq(a,run(i,{...opts,maxDepth:3,maxCells:8})));
  for(let k=0;k<9;k++){
   samples++;const t=modes.map((_,l)=>rat(BigInt(((k+2*l)%9)-4),4n)),r=x.map((v,l)=>modes.reduce((s,m,j)=>add(s,mul(t[j],sub(q(m.position[l]),q(m.gravityCenter[l])))),q(v))),u=modes.reduce((s,m,j)=>add(s,mul(t[j],q(m.mu))),q(i.mu)),s=dot(r,r),cell=a.cells.find(c=>c.parameterBoundsClosed.every((b,j)=>contains(b,t[j])));
   check("parameter region cover",!!cell);check("radius and strength enclosure",contains(cell.radiusSquaredBoundsClosed,s)&&contains(cell.muBoundsClosed,u));
   check("magnitude enclosure",contains(cell.accelerationMagnitudeBoundsClosed,div(u,s))&&contains(a.field.accelerationMagnitudeBoundsClosed,div(u,s)));
   check("nonlinear acceleration enclosure",r.every((v,l)=>radicalContained(cell.accelerationBoundsClosed[l],neg(div(mul(u,v),s)),s)&&radicalContained(a.field.accelerationBoundsClosed[l],neg(div(mul(u,v),s)),s)));
   check("nonlinear force and potential enclosure",r.every((v,l)=>radicalContained(cell.forceBoundsClosed[l],neg(div(mul(rat(2n),mul(u,v)),s)),s))&&radicalContained(cell.specificPotentialBoundsClosed,neg(u),s));
   const adherent=cmp(r[0],Z)>0&&cmp(mul(rat(4n),sq(r[0])),s)>=0;
   check("direction certificate sound",cell.direction.status==="unresolved"||(cell.direction.status==="guaranteed-adherent")===adherent);
  }
 }
 return {fixtures,samples,counts,assertions:Object.values(counts).reduce((a,b)=>a+b,0),clearanceControl:{initial:root.region.radiusSquaredBoundsClosed,refined:refined.region.radiusSquaredBoundsClosed,leaves:refined.cells.length,field:refined.field.accelerationMagnitudeBoundsClosed}};
}
console.log(JSON.stringify(verify(K,M)));
