import * as K from '../tools/q-plane/kernel.mjs';
import * as M from '../tools/q-plane/inverse-phase-ensemble.mjs';
function verify(K,M){
 const {rat,add,cmp,fmt,parseRational}=K,Z=rat(0n),O=rat(1n),q=x=>parseRational(x),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),counts={};
 function check(k,b){if(!b)throw Error(k);counts[k]=(counts[k]??0)+1}
 const tol={positionMeanSquared:"0",momentumMeanSquared:"0",positionCovarianceFrobeniusSquared:"0",momentumCovarianceFrobeniusSquared:"0",crossCovarianceFrobeniusSquared:"0"},scope=n=>({id:"N08c",frame:"relative",unit:"declared",dimension:n,scale:"1"}),sample=(id,x,p,w="1")=>({id,position:x,momentum:p,weight:w}),run=(s,t=tol,n=s[0].position.length)=>M.inspect(scope(n),{samples:s,tolerance:t});
 const h=run([sample("a",["-1"],["2"]),sample("b",["1"],["2"])]);
 check("symmetric pole ensemble exact mean",eq(h.compact.meanPosition,["0","0"]));check("nominal differs from ensemble mean",eq(h.comparison.nominalCompact.position,["0","1"])&&h.comparison.errors.positionMeanSquared==="1");
 check("nonlinear momentum mean",eq(h.compact.meanMomentum,["0","0"])&&eq(h.comparison.nominalCompact.momentum,["-1","0"]));
 check("nonlinear covariance exact",eq(h.compact.covariance,[["1","0","0","2"],["0","0","0","0"],["0","0","0","0"],["2","0","0","4"]]));
 check("linear covariance differs",h.comparison.linearizedCovariance[0][0]==="4"&&h.comparison.errors.positionCovarianceFrobeniusSquared==="9");
 check("pole mean not pole probability",h.compact.poleProbability==="0"&&h.source.meanPosition[0]==="0");
 check("zero tolerance rejects nonlinear approximation",h.linearizedComparisonStatus==="outside-declared-tolerance");
 const c=run([sample("a",["0"],["3"],"2"),sample("b",["1"],["1"],"1")]);check("weighted pole mass",c.compact.poleProbability==="2/3"&&c.weightTotal==="3");check("exact weighted source mean",eq(c.source.meanPosition,["1/3"])&&eq(c.source.meanMomentum,["7/3"]));
 const single=run([sample("a",["0"],["3"])]);check("singleton exact linear agreement",single.linearizedComparisonStatus==="within-declared-tolerance"&&single.compact.poleProbability==="1");
 const same=run([sample("a",["1"],["2"],"1"),sample("b",["1"],["2"],"3")]);check("identical atoms exact agreement",same.comparison.allWithinTolerance);
 const loose=Object.fromEntries(Object.keys(tol).map(k=>[k,"1000000"]));check("declared tolerance selected",run([sample("a",["-1"],["2"]),sample("b",["1"],["2"])],loose).linearizedComparisonStatus==="within-declared-tolerance");
 check("zero weight invalid",run([sample("a",["1"],["2"],"0")]).code==="weight");check("duplicate id invalid",run([sample("a",["1"],["2"]),sample("a",["0"],["2"])]).code==="sample-id-or-record");
 check("negative tolerance invalid",run([sample("a",["0"],["0"])],{...tol,positionMeanSquared:"-1"}).code==="tolerance");
 check("empty samples invalid",M.inspect(scope(1),{samples:[],tolerance:tol}).status==="invalid");
 const big=run([sample("a",["0"],["0"],"1/"+(10n**90n+1n)),sample("b",["1"],["1"],"1/"+(10n**90n+3n))]);
 check("derived adapter limitation retains exact ensemble",big.status==="ok"&&big.linearizedComparisonStatus==="linearized-adapter-domain"&&big.comparison===null);
 let seed=0x514e3863;function next(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed}const val=()=>fmt(rat(BigInt((next()>>>8)%7)-3n,BigInt((next()>>>16)%3+1))),vec=n=>Array.from({length:n},val);
 let fixtures=0;
 for(const n of [1,2,3,4,8,16,32])for(let j=0;j<(n>=16?2:8);j++){
  fixtures++;const s=Array.from({length:3},(_,i)=>sample("s"+i,i===0&&j%2===0?Array(n).fill("0"):vec(n),vec(n),String(i+1))),r=run(s,loose,n);
  check("valid seeded ensemble",r.status==="ok");check("normalization",fmt(r.samples.reduce((a,v)=>add(a,q(v.normalizedWeight)),Z))==="1");check("sphere expectation identity",r.constraintBalances.sphere==="1");check("tangency expectation identity",r.constraintBalances.tangency==="0");
  check("symmetric compact covariance",r.compact.covariance.every((row,i)=>row.every((v,k)=>v===r.compact.covariance[k][i])));
  check("nonnegative diagonal",r.compact.covariance.every((row,i)=>cmp(q(row[i]),Z)>=0));check("nominal mean is inside unit ball",cmp(q(r.compact.meanPositionNormSquared),O)<=0);
  const reversed=run([...s].reverse(),loose,n);check("permutation invariant moments",eq(reversed.source,r.source)&&eq(reversed.compact,r.compact));
  if(r.comparison){check("nonnegative error diagnostics",Object.values(r.comparison.errors).every(x=>cmp(q(x),Z)>=0));check("linearized dimension",r.comparison.linearizedCovariance.length===2*(n+1));}
 }
 return {fixtures,counts,assertions:Object.values(counts).reduce((a,b)=>a+b,0)};
}
console.log(JSON.stringify(verify(K,M)));
