// N09h certified nonlinear Newtonian gravity over shared bounded parameters.
import * as K from './kernel.mjs';
function createNonlinearGravity(K){
 const {rat,add,sub,mul,div,neg,cmp,fmt,parseRational,arr,exact,label,integer,R,bad}=K,Z=rat(0n),O=rat(1n),T=rat(2n),q=x=>parseRational(x,96),zero=x=>cmp(x,Z)===0,min=(a,b)=>cmp(a,b)<=0?a:b,max=(a,b)=>cmp(a,b)>=0?a:b,abs=x=>max(x,neg(x)),sq=x=>mul(x,x),sum=a=>a.reduce(add,Z),dot=(a,b)=>sum(a.map((x,i)=>mul(x,b[i]))),str=a=>a.map(fmt),mid=(a,b)=>div(add(a,b),T),hull=a=>[a.reduce(min),a.reduce(max)],scale=(b,c)=>hull(b.map(x=>mul(x,c))),product=(a,b)=>hull(a.flatMap(x=>b.map(y=>mul(x,y)))),square=b=>[cmp(b[0],Z)<=0&&cmp(b[1],Z)>=0?Z:min(sq(b[0]),sq(b[1])),max(sq(b[0]),sq(b[1]))],negate=b=>[neg(b[1]),neg(b[0])];
 function isqrt(n){if(n<2n)return n;let x=1n<<BigInt(Math.ceil(n.toString(2).length/2));while(true){const y=(x+n/x)>>1n;if(y>=x)return x;x=y}}
 function sqrtBounds(x,bits){const [n,d]=x,N=isqrt(n),D=isqrt(d);if(N*N===n&&D*D===d){const v=rat(N,D);return [v,v]}const shift=Math.max(0,Math.ceil((d.toString(2).length-n.toString(2).length)/2))+bits,s=1n<<BigInt(shift),k=isqrt(n*s*s/d);return [rat(k,s),rat(k+1n,s)]}
 function affine(b,c,box){const a=c.map((x,i)=>scale(box[i],x));return [add(b,sum(a.map(x=>x[0]))),add(b,sum(a.map(x=>x[1])))];}
 function inspect(scope,input,options){
  if(!exact(scope,["id","frame","unit","dimension"])||!label(scope.id)||!label(scope.frame)||!label(scope.unit)||!integer(scope.dimension,2,32))return bad("scope");
  if(!exact(input,["position","gravityCenter","mu","mass","modes","direction"])||!exact(options,["bits","maxDepth","maxCells","maxCellAccelerationWidth"]))return bad("record");
  const n=scope.dimension,vec=v=>{if(!arr(v)||v.length!==n)return null;const a=v.map(q);return a.every(Boolean)?a:null},X=vec(input.position),G=vec(input.gravityCenter),mu=q(input.mu),m=q(input.mass),tol=q(options.maxCellAccelerationWidth);
  if(!X||!G||!mu||!m||cmp(mu,Z)<=0||cmp(m,Z)<=0||!tol||cmp(tol,Z)<0||!integer(options.bits,8,96)||!integer(options.maxDepth,0,8)||!integer(options.maxCells,1,256)||!arr(input.modes)||input.modes.length>8)return bad("domain-or-options");
  let H=null,c=null;
  if(input.direction!==null){const d=input.direction;if(!exact(d,["id","frame","vector","minimumCosineSquared"])||!label(d.id)||d.frame!==scope.frame)return bad("direction-record");H=vec(d.vector);c=q(d.minimumCosineSquared);if(!H||H.every(zero)||!c||cmp(c,Z)<=0||cmp(c,O)>0)return bad("direction-domain");}
  const r=X.map((x,i)=>sub(x,G[i])),modes=[],ids=new Set();
  for(const mode of input.modes){
   if(!exact(mode,["id","position","gravityCenter","mu"])||!label(mode.id)||ids.has(mode.id))return bad("mode-record");ids.add(mode.id);
   const p=vec(mode.position),g=vec(mode.gravityCenter),u=q(mode.mu);if(!p||!g||!u)return bad("mode-domain");
   modes.push({id:mode.id,position:p,gravityCenter:g,r:p.map((x,i)=>sub(x,g[i])),mu:u});
  }
  const root=modes.map(()=>[neg(O),O]),muC=modes.map(x=>x.mu),rC=r.map((_,i)=>modes.map(x=>x.r[i])),fullMu=affine(mu,muC,root);
  if(cmp(fullMu[0],Z)<=0)return R("invalid",{code:"nonpositive-gravity-strength-region",muBoundsClosed:str(fullMu)});
  const hn=H?dot(H,H):null,heading0=H?neg(dot(H,r)):null,headingC=H?modes.map(x=>neg(dot(H,x.r))):null;
  let evaluated=0;
  function analyze(box,depth){
   evaluated++;
   const rb=r.map((x,i)=>affine(x,rC[i],box)),rr=rb.map(square),s=[sum(rr.map(x=>x[0])),sum(rr.map(x=>x[1]))],u=affine(mu,muC,box);
   let witness=null;
   if(zero(s[0])){
    const points=[box.map(b=>mid(...b)),box.map(b=>b[0]),box.map(b=>b[1])];
    for(const p of points)if(r.every((x,i)=>zero(add(x,dot(rC[i],p))))){witness=p;break}
   }
   let field=null,dir=null;
   if(!zero(s[0])){
    const alpha=[sqrtBounds(div(O,s[1]),options.bits)[0],sqrtBounds(div(O,s[0]),options.bits)[1]],k=[div(mul(u[0],alpha[0]),s[1]),div(mul(u[1],alpha[1]),s[0])],mag=[div(u[0],s[1]),div(u[1],s[0])],acc=rb.map(b=>negate(product(b,k)));
    field={inverseRadius:alpha,accelerationMagnitude:mag,acceleration:acc,force:acc.map(b=>scale(b,m)),potential:negate(product(u,alpha))};
    if(H){
     const hd=affine(heading0,headingC,box),lo=max(Z,hd[0]),hi=max(Z,hd[1]),th=mul(c,hn);
     const status=cmp(hd[0],Z)>0&&cmp(sq(lo),mul(th,s[1]))>=0?"guaranteed-adherent":cmp(hd[1],Z)<=0||cmp(sq(hi),mul(th,s[0]))<0?"guaranteed-nonadherent":"unresolved";
     dir={status,inwardDotBoundsClosed:str(hd)};
    }
   }
   // Select a split using its contribution to relative-position width; if already clear,
   // include strength uncertainty via a dimensionless fractional strength contribution.
   let axis=null,score=Z;
   for(let j=0;j<modes.length;j++){
    const width=sub(box[j][1],box[j][0]),rInfluence=sum(modes[j].r.map(abs));
    const v=mul(width,field?add(div(rInfluence,add(O,sum(r.map(abs)))),div(abs(modes[j].mu),mu)):rInfluence);
    if(cmp(v,score)>0){score=v;axis=j}
   }
   return {box,depth,rb,s,u,witness,field,dir,axis,wide:field?cmp(sub(field.accelerationMagnitude[1],field.accelerationMagnitude[0]),tol)>0:false};
  }
  let cells=[analyze(root,0)],trace=[],stop;
  while(true){
   const eligible=cells.map((c,i)=>({c,i})).filter(({c})=>c.depth<options.maxDepth&&c.axis!==null&&c.witness===null&&(!c.field||c.wide||c.dir?.status==="unresolved"));
   if(!eligible.length){stop="no-refinable-candidate";break}
   if(cells.length>=options.maxCells){stop="cell-budget-exhausted";break}
   eligible.sort((a,b)=>Number(!!a.c.field)-Number(!!b.c.field)||(!a.c.field&&!b.c.field?0:cmp(sub(b.c.field.accelerationMagnitude[1],b.c.field.accelerationMagnitude[0]),sub(a.c.field.accelerationMagnitude[1],a.c.field.accelerationMagnitude[0])))||a.i-b.i);
   const {c,i}=eligible[0],j=c.axis,cut=mid(...c.box[j]),left=c.box.map((b,k)=>k===j?[b[0],cut]:b),right=c.box.map((b,k)=>k===j?[cut,b[1]]:b);
   trace.push({modeId:modes[j].id,depth:c.depth,parameterIntervalClosed:str(c.box[j]),split:fmt(cut),reason:!c.field?"clearance":c.wide?"magnitude-width":"direction"});
   cells.splice(i,1,analyze(left,c.depth+1),analyze(right,c.depth+1));
  }
  const allClear=cells.every(c=>!!c.field),witness=cells.find(c=>c.witness!==null),aggregate=b=>[b.map(x=>x[0]).reduce(min),b.map(x=>x[1]).reduce(max)],globalS=aggregate(cells.map(c=>c.s));
  const field=allClear?{inverseRadiusBoundsClosed:str(aggregate(cells.map(c=>c.field.inverseRadius))),accelerationMagnitudeBoundsClosed:str(aggregate(cells.map(c=>c.field.accelerationMagnitude))),accelerationBoundsClosed:r.map((_,i)=>str(aggregate(cells.map(c=>c.field.acceleration[i])))),forceBoundsClosed:r.map((_,i)=>str(aggregate(cells.map(c=>c.field.force[i])))),specificPotentialBoundsClosed:str(aggregate(cells.map(c=>c.field.potential)))}:null;
  const direction=H?{id:input.direction.id,frame:scope.frame,vector:str(H),minimumCosineSquared:fmt(c),status:allClear&&cells.every(c=>c.dir.status==="guaranteed-adherent")?"guaranteed-adherent":allClear&&cells.every(c=>c.dir.status==="guaranteed-nonadherent")?"guaranteed-nonadherent":"unresolved",inwardDotBoundsClosed:str(affine(heading0,headingC,root))}:null;
  const records=cells.map(c=>({depth:c.depth,parameterBoundsClosed:c.box.map(str),relativePositionBoundsClosed:c.rb.map(str),radiusSquaredBoundsClosed:str(c.s),muBoundsClosed:str(c.u),clearance:c.field?"certified-positive":c.witness!==null?"collision-witness":"not-excluded",collisionWitness:c.witness===null?null:str(c.witness),accelerationMagnitudeBoundsClosed:c.field?str(c.field.accelerationMagnitude):null,accelerationBoundsClosed:c.field?c.field.acceleration.map(str):null,forceBoundsClosed:c.field?c.field.force.map(str):null,specificPotentialBoundsClosed:c.field?str(c.field.potential):null,direction:c.dir}));
  const widthTargetsMet=allClear&&cells.every(c=>!c.wide),directionResolved=H===null||allClear&&cells.every(c=>c.dir.status!=="unresolved");
  return R("ok",{scope,method:"shared-affine-parameter-box-nonlinear-gravity-enclosure",nominal:{position:str(X),gravityCenter:str(G),relativePosition:str(r),mu:fmt(mu),mass:fmt(m)},modes:modes.map(x=>({id:x.id,position:str(x.position),gravityCenter:str(x.gravityCenter),relativePosition:str(x.r),mu:fmt(x.mu)})),region:{parameterBoundsClosed:root.map(str),muBoundsClosed:str(fullMu),radiusSquaredBoundsClosed:str(globalS)},clearance:{status:allClear?"certified-positive":witness?"collision-witness":"not-excluded",witness:witness?str(witness.witness):null,finiteGlobalFieldCertified:allClear},field,direction,cells:records,refinement:{bits:options.bits,maxDepth:options.maxDepth,maxCells:options.maxCells,maxCellAccelerationWidth:fmt(tol),cellCount:cells.length,evaluated,stopReason:widthTargetsMet&&directionResolved?"targets-met":stop,widthTargetsMet,directionResolved,trace},limitations:{conditionalOnDeclaredHardRegion:true,covarianceConvertedToHardBounds:false,sharpBoundsGuaranteed:false,collisionFeasibilityComplete:false,finiteTrajectoryCertified:false,physicalValidation:false}});
 }
 return Object.freeze({inspect});
}
export const {inspect}=createNonlinearGravity(K);
