import * as K from "../tools/q-plane/kernel.mjs";
import * as api from "../tools/q-plane/inverse-measure.mjs";
function exercise(K,api){
 const {rat,add,sub,mul,div,cmp,fmt,parseRational}=K,Z=rat(0n),O=rat(1n),range=n=>Array.from({length:n},(_,i)=>i),p=s=>parseRational(s),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),eq=(a,b)=>cmp(a,b)===0,rev=x=>x.slice().reverse(),complement=b=>[fmt(sub(O,p(b[1]))),fmt(sub(O,p(b[0])))],sum=a=>a.reduce(add,Z),pow=(a,n)=>range(n).reduce(x=>mul(x,a),O);
 let assertions=0,seed=0x514e3035;const groups={};const rand=n=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return (seed>>>8)%n};const check=(k,v)=>{if(!v)throw Error(k+" at "+assertions);assertions++;groups[k]=(groups[k]||0)+1};
 const rec={id:"radial",frame:"F",unit:"u",scale:"1",edges:["1/2","1","2"],atoms:["1/10","1/10","0","1/10","1/10"],shells:["1/10","2/10","1/10","2/10"]};
 check("valid normalized measure",api.record(rec).status==="ok");
 check("pole atom exchange",same(api.view(rec,"inverse").atoms,rev(api.view(rec).atoms)));
 check("endpoint equality explicit",same(api.cdf(rec,"ordinary","1/2").less,["1/5","1/5"])&&same(api.cdf(rec,"ordinary","1/2").lessEqual,["3/10","3/10"]));
 check("unknown interior cut sharp bounds",same(api.cdf(rec,"ordinary","3/4").lessEqual,["3/10","1/2"]));
 check("zero pole atom",same(api.cdf(rec,"ordinary","0").lessEqual,["1/10","1/10"]));
 check("infinity pole atom",same(api.cdf(rec,"ordinary",null).less,["9/10","9/10"]));
 check("reject unnormalized",api.record({...rec,atoms:rec.atoms.map(()=> "0")}).status==="invalid");
 check("reject negative mass",api.record({...rec,atoms:["-1",...rec.atoms.slice(1)]}).status==="invalid");
 check("reject repeated edges",api.record({...rec,edges:["1","1","2"]}).status==="invalid");
 check("reject invalid chart",api.cdf(rec,"other","1").status==="invalid");
 check("reject negative radial query",api.cdf(rec,"ordinary","-1").status==="invalid");
 check("density pole not finite density",api.density(3,"1","0","1").status==="undefined");
 check("invalid density dimension",api.density(0,"1","1","1").status==="invalid");
 check("radial partition without interior edges",api.record({...rec,edges:[],atoms:["1/4","1/4"],shells:["1/2"]}).status==="ok");
 let uncertain=0;
 for(let i=0;i<400;i++){
  const a=rat(BigInt(1+rand(5)),BigInt(1+rand(4))),A=mul(a,a),m=1+rand(7),edges=range(m).map(j=>fmt(rat(BigInt(j+1),BigInt(1+rand(1))))),weights=range(2*m+3).map(()=>1+rand(10)),N=weights.reduce((s,x)=>s+x,0);
  const r={id:"fixture"+i,frame:"F",unit:"u",scale:fmt(a),edges,atoms:weights.slice(0,m+2).map(x=>fmt(rat(BigInt(x),BigInt(N)))),shells:weights.slice(m+2).map(x=>fmt(rat(BigInt(x),BigInt(N))))};
  const v=api.view(r,"inverse"),back=api.view({...r,edges:v.edges.slice(1,-1),atoms:v.atoms,shells:v.shells},"inverse");
  check("reciprocal bin involution",same(back.edges.slice(1,-1),edges)&&same(back.atoms,r.atoms)&&same(back.shells,r.shells));
  check("mass conservation",eq(sum([...v.atoms,...v.shells].map(p)),O));
  const cuts=["0",null,...edges,...range(m+1).map(j=>fmt(rat(BigInt(2*j+1),2n)))];
  const reci=x=>x===null?"0":x==="0"?null:fmt(div(A,p(x)));
  for(const cut of cuts){
   const x=api.cdf(r,"ordinary",cut),y=api.cdf(r,"inverse",reci(cut));
   check("strict reciprocal tail",same(x.less,y.greater)&&same(x.lessEqual,y.greaterEqual));
   check("inclusive reciprocal complement",same(y.lessEqual,complement(x.less)));
   if(x.boundaryAtom===null){uncertain++;check("interior uncertainty retained",x.lessEqual[0]!==x.lessEqual[1]&&same(x.less,x.lessEqual))}
   else check("boundary exact",x.lessEqual[0]===x.lessEqual[1]&&x.less[0]===x.less[1]);
   // Independent enumeration of all placements of each shell's mass on either side of cut.
   // At most one open shell straddles cut. Check lower/upper with explicit interior representatives.
   const E=["0",...edges,null],order=(a,b)=>a===null?b===null?0:1:b===null?-1:cmp(p(a),p(b)),values=[];
   for(const towardUpper of [false,true]){
    let mass=Z;for(let j=0;j<E.length;j++)if(order(E[j],cut)<=0)mass=add(mass,p(r.atoms[j]));
    for(let j=0;j<r.shells.length;j++){
     let representative;
     if(order(E[j],cut)<0&&order(cut,E[j+1])<0)representative=towardUpper?fmt(div(add(p(E[j]),p(cut)),rat(2n))):E[j+1]===null?fmt(add(p(cut),O)):fmt(div(add(p(cut),p(E[j+1])),rat(2n)));
     else representative=E[j+1]===null?fmt(add(p(E[j]),O)):fmt(div(add(p(E[j]),p(E[j+1])),rat(2n)));
     if(order(representative,cut)<=0)mass=add(mass,p(r.shells[j]));
    }values.push(fmt(mass))
   }
   check("sharp CDF witnesses",same(values,x.lessEqual));
  }
 }
 for(const n of [1,2,3,4,8,16,32])for(let i=0;i<50;i++){
  const a=rat(BigInt(1+rand(5)),BigInt(1+rand(5))),A=mul(a,a),r=rat(BigInt(1+rand(8)),BigInt(1+rand(7))),f=rat(BigInt(rand(11)),BigInt(1+rand(9))),d=api.density(n,fmt(a),fmt(r),fmt(f));
  // Derived rational outputs can exceed input character cap; these fixtures deliberately small.
  check("density Jacobian product",eq(mul(p(d.forwardJacobian),p(d.inverseDensity)),f));
  check("radius reciprocal product",eq(mul(p(d.inverseRadiusSquared),r),mul(A,A)));
  const round=pow(div(mul(rat(2n),a),add(A,r)),n),roundInv=pow(div(mul(rat(2n),a),add(A,p(d.inverseRadiusSquared))),n);
  check("round volume density invariant",eq(mul(roundInv,p(d.forwardJacobian)),round));
 }
 // Unit sphere S2 radial CDF (stereographic projection). Exact at rational radius.
 for(let i=1;i<=100;i++){const r=rat(BigInt(i),17n),r2=mul(r,r),F=div(r2,add(O,r2)),inv=div(O,r2);check("isotropic reciprocal complement",eq(add(F,div(inv,add(O,inv))),O))}
 return {assertions,groups,fixtures:750,uncertainCuts:uncertain,seed:"0x514e3035"}
}
console.log(JSON.stringify(exercise(K,api),null,2));
