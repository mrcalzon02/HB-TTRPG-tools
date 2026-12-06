function exercise(){
 const counts={},errors={};function check(k,e,t=1e-11){if(!Number.isFinite(e)||e>t)throw Error(k+": "+e);counts[k]=(counts[k]||0)+1;errors[k]=Math.max(errors[k]||0,e)}
 let seed=0x51463033;function rand(){seed=(seed+0x6D2B79F5)>>>0;let t=seed;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}
 const gcd=(a,b)=>{a=a<0n?-a:a;b=b<0n?-b:b;while(b){[a,b]=[b,a%b]}return a},R=(n,d=1n)=>{n=BigInt(n);d=BigInt(d);if(!d)throw Error("zero denominator");if(d<0n){n=-n;d=-d}const g=gcd(n,d);return [n/g,d/g]},add=(a,b)=>R(a[0]*b[1]+b[0]*a[1],a[1]*b[1]),neg=a=>[-a[0],a[1]],sub=(a,b)=>add(a,neg(b)),mul=(a,b)=>R(a[0]*b[0],a[1]*b[1]),div=(a,b)=>R(a[0]*b[1],a[1]*b[0]),cmp=(a,b)=>a[0]*b[1]-b[0]*a[1],eq=(a,b)=>cmp(a,b)===0n,num=a=>Number(a[0])/Number(a[1]),str=a=>a[0]+"/"+a[1],sum=a=>a.reduce((s,v)=>s+v,0),rsum=a=>a.reduce(add,R(0)),tv=(a,b)=>sum(a.map((v,i)=>Math.abs(v-b[i])))/2;
 function coordinate(P,x){if(cmp(x,P[0])<0n||cmp(x,P[P.length-1])>0n)return null;let i=0;while(i<P.length-2&&cmp(x,P[i+1])>0n)i++;return add(R(i+1),div(sub(x,P[i]),sub(P[i+1],P[i])))}
 function radius(P,t){if(cmp(t,R(1))<0n||cmp(t,R(P.length))>0n)return null;let i=Number(t[0]/t[1])-1;i=Math.min(P.length-2,i);return add(P[i],mul(sub(t,R(i+1)),sub(P[i+1],P[i])))}
 const charts=[[2,3,5,7,11,13,17,19,23],[2,5,11,17,23],[2,7,13,19,23],[2,4,9,15,20,23]].map(p=>p.map(x=>R(x)));
 const reciprocal=charts.map(p=>p.map(x=>div(R(1),x)).reverse());
 let nearestSquared=0,nearestMax=0,nearestN=0;
 for(let i=0;i<2000;i++){
  const P=i%2?charts:reciprocal,x=i%2?R(200+Math.floor(rand()*2101),100):R(100+Math.floor(rand()*1051),2300);
  const [a,b,c]=[0,1,2].map(()=>P[Math.floor(rand()*P.length)]);
  const ta=coordinate(a,x),tb=coordinate(b,x),tc=coordinate(c,x);
  if(!ta||!tb||!tc)throw Error("fixture outside domain");
  check("exact rational inverse",eq(radius(a,ta),x)?0:1,0);
  check("exact conversion composition",eq(coordinate(c,radius(b,coordinate(b,radius(a,ta)))),tc)?0:1,0);
  check("exact round trip",eq(coordinate(a,radius(b,tb)),ta)?0:1,0);
  const bf=b.map(num),xf=num(x);let j=0;while(j<bf.length-2&&xf>bf[j+1])j++;
  const conventional=j+1+(xf-bf[j])/(bf[j+1]-bf[j]);check("ordinary linear chart agrees",Math.abs(conventional-num(tb)));
  const nearest=b[Math.max(0,Math.min(b.length-1,Math.round(num(tb))-1))],relativeErr=Math.abs(num(sub(nearest,x)))/(num(b[b.length-1])-num(b[0]));nearestSquared+=relativeErr**2;nearestMax=Math.max(nearestMax,relativeErr);nearestN++;
 }
 check("outside coordinate explicit",coordinate(charts[0],R(1))===null?0:1,0);
 check("outside index explicit",radius(charts[0],R(0))===null?0:1,0);
 const exampleIndex=str(coordinate(charts[1],R(7)));
 const L=152,A=[0,16,24,40,56,88,104,136,152],U=Array.from({length:9},(_,i)=>19*i),B=[0,7,29,47,67,91,112,133,152],C=[0,12,31,49,73,83,107,139,152];
 const overlap=(a,b,c,d)=>Math.max(0,Math.min(b,d)-Math.max(a,c));
 const cells=E=>E.slice(0,-1).map((v,i)=>[v,E[i+1]]);
 const aggregate=(w,E)=>cells(E).map(([a,b])=>sum(w.slice(a,b)));
 const remap=(m,F,T)=>cells(T).map(([c,d])=>sum(cells(F).map(([a,b],i)=>m[i]*overlap(a,b,c,d)/(b-a))));
 const exact=(m,F,T)=>cells(T).map(([c,d])=>rsum(cells(F).map(([a,b],i)=>mul(m[i],R(overlap(a,b,c,d),b-a)))));
 const cdf=(m,F,T)=>{const cum=[0];for(const v of m)cum.push(cum[cum.length-1]+v);function at(x){let i=0;while(i<F.length-2&&x>F[i+1])i++;return cum[i]+m[i]*(x-F[i])/(F[i+1]-F[i])}return T.slice(1).map((v,i)=>at(v)-at(T[i]))};
 const midpoint=(m,F,T)=>{const out=Array(T.length-1).fill(0);for(let i=0;i<m.length;i++){const x=(F[i]+F[i+1])/2;let j=0;while(j<T.length-2&&x>=T[j+1])j++;out[j]+=m[i]}return out};
 function bounds(m,F,T){return cells(T).map(([c,d])=>{let lo=0,hi=0;for(const [i,[a,b]] of cells(F).entries()){if(a>=c&&b<=d)lo+=m[i];if(overlap(a,b,c,d)>0)hi+=m[i]}return [lo,hi]})}
 const families=["cellConstant","smooth","sparsePeaks"],sources={prime:A,uniform:U},N=300;
 const summary={};let largestExactDenominatorBits=0;
 for(const family of families){summary[family]={};
  for(const [key,F] of Object.entries(sources)){
   const v={directTV:0,cdfTV:0,midpointTV:0,meanBoundWidth:0,cycles:{1:0,5:0,20:0},chainedVsDirectTV:0,anchoredRoundTripTV:0,exactOneStepError:0};
   for(let t=0;t<N;t++){
    let w=Array(L).fill(0);
    if(family==="cellConstant"){for(const [a,b] of cells(F)){const z=1+Math.floor(99*rand());for(let i=a;i<b;i++)w[i]=z}}
    else if(family==="smooth"){const phi=2*Math.PI*rand(),k=.5+2*rand();w=w.map((_,i)=>Math.round(100*Math.exp(k*Math.sin(2*Math.PI*(i+.5)/L+phi))))}
    else{w=w.map(()=>1+Math.floor(3*rand()));for(let j=0;j<4;j++){const k=Math.floor(L*rand());w[k]+=200+Math.floor(800*rand())}}
    const total=sum(w),counts=aggregate(w,F),m=counts.map(x=>x/total),truth=aggregate(w,B).map(x=>x/total),q=remap(m,F,B),c=cdf(m,F,B),p=midpoint(m,F,B),ex=exact(counts.map(x=>R(x,total)),F,B);
    check("exact probability conservation",eq(rsum(ex),R(1))?0:1,0);
    check("floating probability conservation",Math.abs(sum(q)-1));check("nonnegative transfer",Math.max(0,-Math.min(...q)));
    check("CDF and overlap equivalence",Math.max(...q.map((x,i)=>Math.abs(x-c[i]))));
    const diff=Math.max(...q.map((x,i)=>Math.abs(x-num(ex[i]))));check("rational and floating overlap agree",diff);v.exactOneStepError=Math.max(v.exactOneStepError,diff);
    for(const e of ex)largestExactDenominatorBits=Math.max(largestExactDenominatorBits,e[1].toString(2).length);
    if(family==="cellConstant")check("exact recovery on declared cell-constant family",tv(q,truth));
    const lim=bounds(m,F,B);for(let j=0;j<lim.length;j++)check("sharp event interval contains truth",Math.max(0,lim[j][0]-truth[j],truth[j]-lim[j][1]));
    v.directTV+=tv(q,truth)/N;v.cdfTV+=tv(c,truth)/N;v.midpointTV+=tv(p,truth)/N;v.meanBoundWidth+=sum(lim.map(x=>x[1]-x[0]))/lim.length/N;
    const directC=remap(m,F,C),chainC=remap(q,B,C);v.chainedVsDirectTV+=tv(directC,chainC)/N;
    let cur=m;for(let j=1;j<=20;j++){cur=remap(remap(cur,F,B),B,F);if(j===1||j===5||j===20){v.cycles[j]+=tv(m,cur)/N;check("round trip mass conservation",Math.abs(sum(cur)-1))}}
    // Preserve original cells and masses; evaluate the original partition directly.
    const back=remap(m,F,F);v.anchoredRoundTripTV+=tv(back,m)/N;check("anchored original view exact",tv(back,m));
   }
   summary[family][key]=v;
  }
 }
 const simpleF=[0,2,4],simpleT=[0,1,3,4],m=[R(1),R(0)],q=exact(m,simpleF,simpleT),back=exact(q,simpleT,simpleF);check("exact round trip not inverse",eq(back[0],R(3,4))&&eq(back[1],R(1,4))?0:1,0);
 let cur=m;const cycleExample=[];for(let i=0;i<=8;i++){cycleExample.push({cycle:i,masses:cur.map(str),first:num(cur[0]),tv:num(sub(R(1),cur[0]))});cur=exact(exact(cur,simpleF,simpleT),simpleT,simpleF)}
 const count=Object.values(counts).reduce((a,b)=>a+b,0);
 return {seed:"0x51463033",chart:{fixtures:2000,exampleIndex,nearestNormalizedRMSE:Math.sqrt(nearestSquared/nearestN),nearestMaxNormalizedError:nearestMax},partitions:{prime:A,uniform:U,destination:B,third:C,domain:L},families,fixturesPerFamilyAndSource:N,summary,largestExactDenominatorBits,example:{forward:q.map(str),back:back.map(str),cycleExample},counts,errors,assertions:count};
}
console.log(JSON.stringify(exercise(),null,2));
