function exercise(){
 const D=32,H=4,K=8,rep=250,regimes=["inverse","shared","correlated","independent"],A=[0,2,3,5,7,11,17,23,32],B=[0,4,8,12,16,20,24,28,32],C=[0,1,6,10,15,19,25,29,32];
 const range=n=>Array.from({length:n},(_,i)=>i),sum=a=>a.reduce((s,v)=>s+v,0),cells=E=>E.slice(0,-1).map((a,i)=>range(E[i+1]-a).map(j=>a+j)),mod=x=>((x%D)+D)%D,TV=(a,b)=>sum(a.map((x,i)=>Math.abs(x-b[i])))/2;
 const counts={},errors={};function check(k,e,t=1e-10){if(!Number.isFinite(e)||e>t)throw Error(k+": "+e);counts[k]=(counts[k]||0)+1;errors[k]=Math.max(errors[k]||0,e)}
 let seed=0x51493232;function rand(){seed=(seed+0x6D2B79F5)>>>0;let t=seed;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}
 const cA=cells(A),cB=cells(B),cC=cells(C),aggregate=(w,cc)=>cc.map(c=>sum(c.map(x=>w[x]))),jointAggregate=(w,cc)=>w.map(v=>aggregate(v,cc)),marginal=m=>range(m[0].length).map(i=>sum(m.map(a=>a[i]))),rotate=(w,s)=>range(D).map(x=>w[mod(x-s)]),push=(w,s)=>w.map((v,h)=>rotate(v,s[h])),expand=(m,cc)=>{const w=Array(D).fill(0);for(let i=0;i<K;i++)for(const x of cc[i])w[x]=m[i]/cc[i].length;return w},expandJoint=(m,cc)=>m.map(v=>expand(v,cc)),remap=(m,from,to,sh)=>jointAggregate(push(expandJoint(m,from),sh),to);
 function encode(m){const out=new Uint8Array(m.length*2);for(let i=0;i<m.length;i++){check("mass fits unsigned 16-bit word",m[i]>=0&&m[i]<65536&&Number.isInteger(m[i])?0:1,0);out[2*i]=m[i]&255;out[2*i+1]=m[i]>>>8}return out}
 const decode=p=>range(p.length/2).map(i=>p[2*i]|(p[2*i+1]<<8));
 function bounds(m,shifts,event,kind,t1,t2){
  let lo=0,hi=0;
  for(let h=0;h<H;h++)for(let i=0;i<K;i++){
   let yes=false,no=false;
   for(const x of cA[i]){
    const alternatives=kind==="exact"?[shifts[h]]:kind==="forgotAssociation"?shifts:t2.map(v=>mod(t1[h]+v));
    for(const s of alternatives){if(event[mod(x+s)])yes=true;else no=true}
   }
   if(!no)lo+=m[h][i];if(yes)hi+=m[h][i];
  }return [lo,hi]
 }
 function exhaustive(m,sh,event){
  let lo=0,hi=0;
  for(let h=0;h<H;h++)for(let i=0;i<K;i++){
   const feasible=cA[i].map(x=>+event[mod(x+sh[h])]);
   lo+=m[h][i]*Math.min(...feasible);hi+=m[h][i]*Math.max(...feasible);
  }return [lo,hi]
 }
 function fixture(kind){
  let t1=range(H).map(()=>Math.floor(D*rand())),t2=range(H).map(()=>Math.floor(D*rand()));
  if(kind==="inverse")t2=t1.map(x=>mod(-x));
  if(kind==="independent"){t1=Array(H).fill(t1[0]);t2=Array(H).fill(t2[0])}
  const w=range(H).map(h=>range(D).map(x=>{
   if(kind!=="correlated")return Math.floor(12*rand())+1;
   const center=mod(5+7*h),dist=Math.min(mod(x-center),mod(center-x));return 1+Math.floor(2*rand())+(dist<=2?20+Math.floor(30*rand()):0);
  }));return {t1,t2,sh:t1.map((x,h)=>mod(x+t2[h])),w}
 }
 const results={};let eventN=0;
 for(const kind of regimes){
  const v={fixtures:rep,events:0,width:{exact:0,forgotAssociation:0,independentLegs:0},exactZero:0,extra:{forgotAssociation:0,independentLegs:0},directTV:0,chainedTV:0,chainVsDirect:0,returnTV:{1:0,5:0,20:0},anchoredReturnTV:0,exactReturnWidth:0,independentReturnWidth:0,pointOutsideExact:{direct:0,chained:0}};
  for(let t=0;t<rep;t++){
   const {t1,t2,sh,w}=fixture(kind),m=jointAggregate(w,cA),total=sum(m.flat()),orig=marginal(m).map(x=>x/total),p=encode(m.flat()),mp=encode(marginal(m));
   check("joint payload exact length",Math.abs(p.byteLength-64),0);check("marginal payload exact length",Math.abs(mp.byteLength-16),0);
   check("joint source packet lossless",Math.max(...decode(p).map((x,i)=>Math.abs(x-m.flat()[i]))),0);
   check("marginal packet lossless",Math.max(...decode(mp).map((x,i)=>Math.abs(x-marginal(m)[i]))),0);
   const truth=marginal(jointAggregate(push(w,sh),cC)).map(x=>x/total);
   const direct=marginal(remap(m,cA,cC,sh)).map(x=>x/total);
   const intermediate=remap(m,cA,cB,t1),chained=marginal(remap(intermediate,cB,cC,t2)).map(x=>x/total);
   check("direct model mass conservation",Math.abs(sum(direct)-1));check("chained model mass conservation",Math.abs(sum(chained)-1));
   v.directTV+=TV(direct,truth)/rep;v.chainedTV+=TV(chained,truth)/rep;v.chainVsDirect+=TV(direct,chained)/rep;
   const start=Math.floor(D*rand()),len=1+Math.floor((D-1)*rand()),query=range(D).map(x=>mod(x-start)<len),events=[...cC.map(c=>range(D).map(x=>c.includes(x))),query];
   for(let e=0;e<events.length;e++){
    const ev=events[e],b0=bounds(m,sh,ev,"exact",t1,t2),b1=bounds(m,sh,ev,"forgotAssociation",t1,t2),b2=bounds(m,sh,ev,"independentLegs",t1,t2),oracle=exhaustive(m,sh,ev),actual=sum(push(w,sh).flatMap(a=>a.map((x,i)=>ev[i]?x:0)));
    check("source-preserving bounds equal exhaustive support oracle",Math.max(...b0.map((x,i)=>Math.abs(x-oracle[i]))),0);
    for(const b of [b0,b1,b2])check("truth covered by support bounds",Math.max(0,b[0]-actual,actual-b[1]),0);
    for(const b of [b1,b2])check("lossy context ablation cannot narrow admissible interval",Math.max(0,b[0]-b0[0],b0[1]-b[1]),0);
    if(kind==="independent")check("context-independent control exact",Math.max(...b0.map((x,i)=>Math.abs(x-b1[i])),...b0.map((x,i)=>Math.abs(x-b2[i]))),0);
    if(e<K){v.pointOutsideExact.direct+=+(direct[e]<b0[0]/total-1e-12||direct[e]>b0[1]/total+1e-12);v.pointOutsideExact.chained+=+(chained[e]<b0[0]/total-1e-12||chained[e]>b0[1]/total+1e-12)}
    const widths=[b0,b1,b2].map(b=>(b[1]-b[0])/total);for(const [i,key] of ["exact","forgotAssociation","independentLegs"].entries())v.width[key]+=widths[i];
    v.exactZero+=+(widths[0]===0);v.extra.forgotAssociation+=+(widths[1]>widths[0]+1e-12);v.extra.independentLegs+=+(widths[2]>widths[0]+1e-12);v.events++;eventN++;
   }
   const inv=t1.map(x=>mod(-x)),z=range(H).map(()=>0);
   for(const ev0 of cA){const ev=range(D).map(x=>ev0.includes(x)),exact=bounds(m,z,ev,"exact",t1,inv),bad=bounds(m,z,ev,"independentLegs",t1,inv);check("inverse return original probability range determined",exact[1]-exact[0],0);v.exactReturnWidth+=(exact[1]-exact[0])/total/(rep*K);v.independentReturnWidth+=(bad[1]-bad[0])/total/(rep*K)}
   const back=marginal(remap(m,cA,cA,z)).map(x=>x/total);v.anchoredReturnTV+=TV(back,orig)/rep;check("anchored original range return",TV(back,orig));
   let q=m;
   for(let j=1;j<=20;j++){
    q=remap(remap(q,cA,cB,t1),cB,cA,inv);
    if(j===1||j===5||j===20){const out=marginal(q).map(x=>x/total);v.returnTV[j]+=TV(out,orig)/rep;check("repeated round-trip mass conservation",Math.abs(sum(out)-1))}
   }
  }
  for(const key of Object.keys(v.width))v.width[key]/=v.events;
  v.exactZeroRate=v.exactZero/v.events;v.extraRate=Object.fromEntries(Object.entries(v.extra).map(([k,x])=>[k,x/v.events]));results[kind]=v
 }
 for(let a=0;a<=4;a++)for(let b=0;b<=4;b++)for(let mask=0;mask<16;mask++){
  const masses=[a,b],inEvent=range(4).map(i=>!!(mask&(1<<i)));let l=0,u=0,min=Infinity,max=-Infinity;
  for(let i=0;i<2;i++){const f=inEvent.slice(i*2,i*2+2);if(f.every(Boolean))l+=masses[i];if(f.some(Boolean))u+=masses[i]}
  for(let x=0;x<=a;x++)for(let y=0;y<=b;y++){const v=sum([x,a-x,y,b-y].map((z,i)=>inEvent[i]?z:0));min=Math.min(min,v);max=Math.max(max,v)}
  check("small exact allocation extrema attained",Math.max(Math.abs(l-min),Math.abs(u-max)),0);
 }
 return {seed:"0x51493232",D,H,K,A,B,C,rep,regimes,fixtures:rep*regimes.length,eventN,results,payload:{jointBytes:64,marginalBytes:16},counts,errors,assertions:sum(Object.values(counts))};
}
console.log(JSON.stringify(exercise(),null,2));
