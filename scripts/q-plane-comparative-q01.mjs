function exercise(){
 const P=[];for(let n=2;P.length<256;n++){if(P.every(p=>p*p>n||n%p!==0))P.push(n)}
 const bits=n=>n===0n?0:n.toString(2).length,clog=n=>bits(n-1n),sum=a=>a.reduce((s,v)=>s+v,0),gcd=(a,b)=>{while(b){const t=a%b;a=b;b=t}return a},counts={};
 function check(k,v){if(!v)throw Error(k);counts[k]=(counts[k]||0)+1}
 function decode(x,p){let a=-1,b=-1;for(let i=0;i<p.length;i++){let e=0;while(x%p[i]===0n){x/=p[i];e++}if(e===1){if(a>=0)return null;a=i}else if(e===2){if(b>=0)return null;b=i}else if(e===3){if(a>=0||b>=0)return null;a=b=i}else if(e!==0)return null;if(x===1n)break}return x===1n&&a>=0&&b>=0?[a,b]:null}
 const pairs=[];
 for(const n of [16,64,256]){
  const p=P.slice(0,n).map(BigInt),U=new Set(),O=new Set(),R=new Set();let bu=0,bo=0,mu=0,mo=0;
  for(let i=0;i<n;i++)for(let j=0;j<n;j++){
   const a=p[i],b=p[j],u=a*b,o=a*b*b,g=gcd(a,b);U.add(String(u));O.add(String(o));R.add(String(b/g)+"/"+String(a/g));
   const x=bits(u),y=bits(o);bu+=x;bo+=y;mu=Math.max(mu,x);mo=Math.max(mo,y);
   if(n<256||(i*257+j)%17===0){const d=decode(o,p);check("ordered prime decoding",d&&d[0]===i&&d[1]===j)}
   check("packed pair decoding",Math.floor((i*n+j)/n)===i&&(i*n+j)%n===j)
  }
  check("unordered cardinality",U.size===n*(n+1)/2);check("ordered cardinality",O.size===n*n);check("ratio cardinality",R.size===n*(n-1)+1);
  pairs.push({labels:n,largestPrime:P[n-1],pairs:n*n,unordered:U.size,ordered:O.size,ratios:R.size,packedOrderedBits:clog(BigInt(n*n)),packedUnorderedBits:clog(BigInt(n*(n+1)/2)),productMeanBits:bu/(n*n),productMaxBits:mu,roleMeanBits:bo/(n*n),roleMaxBits:mo})
 }
 const n=8,k=5,p=P.slice(0,n).map(BigInt),ep=P.slice(0,n*n).map(BigInt),sets={endpointRatio:new Set(),nodeProduct:new Set(),edgeProduct:new Set(),positionTagged:new Set(),packed:new Set()};let roleBits=0,roleMax=0,nodeBits=0,edgeBits=0;
 for(let t=0;t<n**k;t++){
  let x=t;const a=Array(k);for(let j=k-1;j>=0;j--){a[j]=x%n;x=Math.floor(x/n)}
  let m=1n,e=1n,o=1n,b=0n,num=1n,den=1n;
  for(let j=0;j<k;j++){m*=p[a[j]];o*=p[a[j]]**(1n<<BigInt(j));b=b*BigInt(n)+BigInt(a[j]);if(j){e*=ep[a[j-1]*n+a[j]];num*=p[a[j]];den*=p[a[j-1]]}}
  const f=p[a[0]],l=p[a[k-1]],g=gcd(f,l);
  sets.endpointRatio.add(String(l/g)+"/"+String(f/g));sets.nodeProduct.add(String(m));sets.edgeProduct.add(String(e));sets.positionTagged.add(String(o));sets.packed.add(String(b));
  roleBits+=bits(o);nodeBits+=bits(m);edgeBits+=bits(e);roleMax=Math.max(roleMax,bits(o));check("ratio telescoping",num*f===den*l);
  if(t%17===0){let z=o;const d=Array(k).fill(-1);for(let i=0;i<n;i++){let h=0;while(z%p[i]===0n){z/=p[i];h++}for(let j=0;j<k;j++)if((h>>j)&1){if(d[j]>=0)throw Error("invalid position");d[j]=i}}check("prime path decoding",z===1n&&d.every((v,i)=>v===a[i]))}
 }
 const cardinality=Object.fromEntries(Object.entries(sets).map(([a,b])=>[a,b.size]));
 check("path role uniqueness",cardinality.positionTagged===n**k);check("packed uniqueness",cardinality.packed===n**k);check("multiset count",cardinality.nodeProduct===792);
 const A=[0,1,0,2,0],B=[0,2,0,1,0],edge=a=>a.slice(1).reduce((s,j,i)=>s*ep[a[i]*n+j],1n);
 check("same edge multiset different history",edge(A)===edge(B)&&A.join()!==B.join());
 let seed=0x51535452;function rand(){seed=(seed+0x6D2B79F5)>>>0;let t=seed;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}
 const code=a=>a.reduce((s,e,i)=>s*p[i]**BigInt(e),1n);
 for(let t=0;t<2000;t++){const a=p.map(()=>Math.floor(rand()*5)),b=p.map(()=>Math.floor(rand()*5)),u=code(a),v=code(b),g=gcd(u,v);
 check("multiplication adds counts",u*v===code(a.map((x,i)=>x+b[i])));check("divisibility is containment",(v%u===0n)===a.every((x,i)=>x<=b[i]));check("gcd is multiset intersection",g===code(a.map((x,i)=>Math.min(x,b[i]))));check("lcm is max-multiplicity union",u/g*v===code(a.map((x,i)=>Math.max(x,b[i]))))}
 const growth=[2,4,8,12,16].map(k=>({length:k,packedBits:3*k,primeWorstBits:bits(p[n-1]**((1n<<BigInt(k))-1n))}));
 return {pairs,path:{labels:n,length:k,total:n**k,cardinality,packedBits:3*k,roleMeanBits:roleBits/n**k,roleMaxBits:roleMax,nodeMeanBits:nodeBits/n**k,edgeMeanBits:edgeBits/n**k,collision:[A,B]},growth,counts,assertions:sum(Object.values(counts))};
}
console.log(JSON.stringify(exercise(),null,2));
