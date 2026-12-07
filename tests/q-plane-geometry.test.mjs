import * as api from "../tools/q-plane/geometry.mjs";
function tests(api){
 let count=0,groups={};const check=(k,v)=>{if(!v)throw Error(k+" "+count);count++;groups[k]=(groups[k]||0)+1},value=r=>{if(r.status!=="ok")throw Error(JSON.stringify(r));return r},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),range=n=>Array.from({length:n},(_,i)=>i);
 const parts=s=>s.split("/").map(BigInt),cmp=(a,b)=>{const [n,d=1n]=parts(a),[m,e=1n]=parts(b);return n*e-m*d},inside=(x,b)=>cmp(x,b[0])>=0n&&cmp(x,b[1])<=0n;
 const scope={frame:"F",plane:"origin",epoch:1,unit:"u",source:"S",terminal:"E",progression:"q"};
 const s=(id,q,delta,lateral)=>({id,q,delta,lateral});
 const base={schema:api.SCHEMA,id:"fixture",scope,chord:"1",sign:1,normalM:"8",lateralM:"0",samples:[s("a","0",["0","0"],["0","0"]),s("b","1",["0","0"],["0","0"])],startSlope:["4","4"],endSlope:["-4","-4"]};
 const E=value(api.envelope(base,8));check("exact quadratic peak",inside("1",E.maximumMagnitude));check("exact tangent ratio",eq(E.tangentRatio,["0","0"]));check("conditional envelope not feasibility",E.globallyFeasible===null);
 check("immutable records",Object.isFrozen(E.source.samples[0].delta)&&!Object.isFrozen(base.samples[0].delta));
 const b=value(api.append(base,s("m","1/2",["1","1"],["0","0"]))).value;
 check("original evidence retained",b.samples.length===3&&base.samples.length===2&&eq(b.samples[0],base.samples[0]));
 check("duplicate position rejected",api.append(b,s("duplicate","2/4",["1","1"],null)).status==="invalid");
 check("duplicate ID rejected",api.append(base,s("a","1/2",["1","1"],null)).status==="invalid");
 check("impossible observation",api.envelope({...b,normalM:"0"},8).status==="contradictory");
 check("invalid normal bound",api.record({...base,normalM:"-1"}).status==="invalid");
 check("missing lateral endpoints",api.record({...base,samples:[s("a","0",["0","0"],null),base.samples[1]]}).status==="invalid");
 check("invalid scope",api.record({...base,scope:{...scope,terminal:"S"}}).status==="invalid");
 check("grid limit",api.envelope(base,257).status==="invalid");
 check("outside q",api.at(base,"-1").status==="undefined");
 check("preferred model separate",value(api.preferred({model:"eccentric-half-wave",amplitude:2,sign:-1,eccentricity:0},.5)).certified===false);
 check("preferred signed peak",value(api.preferred({model:"eccentric-half-wave",amplitude:2,sign:-1,eccentricity:0},.5)).delta===-2);
 check("preferred invalid eccentricity",api.preferred({model:"eccentric-half-wave",amplitude:2,sign:1,eccentricity:1},.5).status==="invalid");
 let seed=0x51453034;const rand=n=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed%n};
 const frac=(n,d)=>`${n}/${d}`;
 const narrow=(a,b)=>cmp(a[0],b[0])>=0n&&cmp(a[1],b[1])<=0n;
 // Independent integer polynomial oracle, dyadic q=k/32. Exact analytic maximum at q=1/2.
 const fixtures=160,gridN=16;let sampleChecks=0,peakChecks=0;
 for(let j=0;j<fixtures;j++){
  const A=1+rand(8),C=rand(9),B=rand(9)-4,D=rand(9)-4,sign=j%2?1:-1,L=1+rand(5);
  const z=(k,n)=>sign*(A*k*(n-k)*n*n+C*k*k*(n-k)*(n-k)),y=(k,n)=>B*k*(n-k)*n+D*k*(n-k)*(2*k-n);
  const data=range(9).map(i=>{const n=8,zz=z(i,n),yy=y(i,n),a=i===0||i===8?0:rand(65)-32,c=i===0||i===8?0:rand(9)-4;return s("s"+i,frac(i,n),[frac(zz+a-(i===0||i===8?0:32),n**4),frac(zz+a+(i===0||i===8?0:32),n**4)],[frac(yy+c-(i===0||i===8?0:4),n**3),frac(yy+c+(i===0||i===8?0:4),n**3)])});
  const x={...base,id:"p"+j,chord:String(L),sign,normalM:String(2*A+2*C),lateralM:String(2*Math.abs(B)+6*Math.abs(D)),samples:[data[0],data[2],data[4],data[6],data[8]],startSlope:[String(sign*A),String(sign*A)],endSlope:[String(-sign*A),String(-sign*A)]};
  const e=value(api.envelope(x,gridN)),f=value(api.envelope({...x,samples:data},gridN)),peak=frac(4*A+C,16),ratio=frac(D,2*L);
  check("continuous maximum retained",inside(peak,e.maximumMagnitude)&&inside(peak,f.maximumMagnitude));peakChecks+=2;
  check("peak location retained",f.peakCells.some(c=>inside("1/2",c.q)));
  check("peak heading ratio retained",f.peakCells.some(c=>inside("1/2",c.q)&&inside(ratio,c.tangentRatio)));
  check("nested peak bounds",narrow(f.maximumMagnitude,e.maximumMagnitude));
  check("nested peak cells",f.peakCells.every(c=>e.peakCells.some(d=>eq(c.q,d.q))));
  check("nested heading bounds",narrow(f.tangentRatio,e.tangentRatio));
  for(let k=0;k<=32;k++){
   const q=value(api.at({...x,samples:data},frac(k,32))),zz=frac(z(k,32),32**4),yy=frac(y(k,32),32**3);
   check("exact signed normal coverage",inside(zz,q.signedDelta));check("exact lateral coverage",inside(yy,q.lateral));sampleChecks+=2;
  }
  check("exact replay",eq(f,value(api.envelope(JSON.parse(JSON.stringify(f.source)),gridN))));
 }
 return {assertions:count,groups,fixtures,sampleChecks,peakChecks,seed:"0x51453034"};
}
console.log(JSON.stringify(tests(api),null,2));
