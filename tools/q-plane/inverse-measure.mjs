// N05 experimental exact radial probability and local density transport.
import * as K from "./kernel.mjs";
function createMeasure(K){
 const {rat,add,sub,mul,div,cmp,fmt,parseRational,arr,exact,label,integer,R,bad}=K,Z=rat(0n),O=rat(1n),T=rat(2n);
 const zero=x=>cmp(x,Z)===0,sum=a=>a.reduce(add,Z),sq=x=>mul(x,x),pow=(x,n)=>{let y=O;for(let i=0;i<n;i++)y=mul(y,x);return y};
 const parse=x=>parseRational(x,96),nonnegative=x=>x&&cmp(x,Z)>=0,radial=x=>x===null?{valid:true,value:null}:(()=>{const v=parse(x);return {valid:!!nonnegative(v),value:v}})();
 const order=(a,b)=>a===null?b===null?0:1:b===null?-1:cmp(a,b),out=x=>x===null?null:fmt(x),reciprocal=(x,A)=>x===null?Z:zero(x)?null:div(A,x);
 function normalized(input){
  if(!exact(input,["id","frame","unit","scale","edges","atoms","shells"])||!label(input.id)||!label(input.frame)||!label(input.unit)||!arr(input.edges)||input.edges.length>64||!arr(input.atoms)||!arr(input.shells)||input.atoms.length!==input.edges.length+2||input.shells.length!==input.edges.length+1)return bad("record");
  const a=parse(input.scale),e=input.edges.map(parse),m=input.atoms.map(parse),s=input.shells.map(parse);
  if(!a||cmp(a,Z)<=0||e.some((x,i)=>!x||cmp(x,Z)<=0||i&&cmp(e[i-1],x)>=0)||m.some(x=>!nonnegative(x))||s.some(x=>!nonnegative(x)))return bad("measure-domain");
  if(cmp(sum([...m,...s]),O)!==0)return bad("normalization");
  return {a,A:sq(a),edges:[Z,...e,null],atoms:m,shells:s,source:{id:input.id,frame:input.frame,unit:input.unit,scale:fmt(a),edges:e.map(fmt),atoms:m.map(fmt),shells:s.map(fmt)}};
 }
 function record(input){const n=normalized(input);return n.status?n:R("ok",{value:n.source})}
 function view(input,chart="ordinary"){
  const n=normalized(input);if(n.status)return n;if(!["ordinary","inverse"].includes(chart))return bad("chart");
  const inverse=chart==="inverse",edges=inverse?n.edges.slice().reverse().map(x=>reciprocal(x,n.A)):n.edges,atoms=inverse?n.atoms.slice().reverse():n.atoms,shells=inverse?n.shells.slice().reverse():n.shells;
  return R("ok",{source:n.source,chart,edges:edges.map(out),atoms:atoms.map(fmt),shells:shells.map(fmt),support:"endpoint atoms and open shells",angularInformation:"not represented"})
 }
 // Strict and inclusive CDFs on extended nonnegative radius. Null denotes infinity.
 function cdf(input,chart,cut){
  const n=normalized(input);if(n.status)return n;if(!["ordinary","inverse"].includes(chart))return bad("chart");const q=radial(cut);if(!q.valid)return bad("cut");
  const inverse=chart==="inverse",e=inverse?n.edges.slice().reverse().map(x=>reciprocal(x,n.A)):n.edges,m=inverse?n.atoms.slice().reverse():n.atoms,s=inverse?n.shells.slice().reverse():n.shells;
  let l=Z,u=Z,atom=Z;
  for(let i=0;i<e.length;i++){const c=order(e[i],q.value);if(c<0){l=add(l,m[i]);u=add(u,m[i])}else if(c===0)atom=m[i]}
  for(let i=0;i<s.length;i++){if(order(e[i+1],q.value)<=0){l=add(l,s[i]);u=add(u,s[i])}else if(order(e[i],q.value)<0){u=add(u,s[i])}}
  // Interior atom at a cut is unknown, so the two CDFs have the same sharp marginal extrema.
  const inclusive=[add(l,atom),add(u,atom)],strict=[l,u],tail=b=>[sub(O,b[1]),sub(O,b[0])];
  return R("ok",{source:n.source,chart,cut:out(q.value),less:strict.map(fmt),lessEqual:inclusive.map(fmt),greater:tail(inclusive).map(fmt),greaterEqual:tail(strict).map(fmt),boundaryAtom: e.some(x=>order(x,q.value)===0)?fmt(atom):null})
 }
 // Exact local density transport with respect to n-dimensional Lebesgue measure.
 function density(dimension,scale,radiusSquared,value){
  if(!integer(dimension,1,32))return bad("dimension");
  const a=parse(scale),r=parse(radiusSquared),f=parse(value);if(!a||cmp(a,Z)<=0||!nonnegative(r)||!nonnegative(f))return bad("density-domain");if(zero(r))return bad("pole","undefined");
  const A=sq(a),jac=pow(div(A,r),dimension),y=div(sq(A),r);
  return R("ok",{dimension,scale:fmt(a),sourceRadiusSquared:fmt(r),inverseRadiusSquared:fmt(y),sourceDensity:fmt(f),forwardJacobian:fmt(jac),inverseDensity:fmt(div(f,jac)),sourceMeasure:"Lebesgue",poleAtoms:"not represented by density"})
 }
 return Object.freeze({record,view,cdf,density});
}
export const {record,view,cdf,density}=createMeasure(K);
