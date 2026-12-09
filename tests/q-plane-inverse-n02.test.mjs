import * as K from "../tools/q-plane/kernel.mjs";
function exercise(K){
 const {rat,add,sub,mul,div,cmp}=K,Z=rat(0n),O=rat(1n),range=n=>Array.from({length:n},(_,i)=>i),eq=(a,b)=>cmp(a,b)===0;
 let seed=0x514e3032,assertions=0;const groups={};
 const rand=n=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return (seed>>>8)%n};
 const check=(k,v)=>{if(!v)throw Error(k+" at "+assertions);assertions++;groups[k]=(groups[k]||0)+1};
 const plus=([p,q],[r,s])=>[p+r,q+s],tensor=([p,q],[r,s])=>[p*r+q*s,p*s+q*r],swap=([p,q])=>[q,p],signed=([p,q])=>p-q,total=([p,q])=>p+q,reduce=([p,q])=>[p>q?p-q:0n,q>p?q-p:0n],same=(a,b)=>a.length===b.length&&a.every((x,i)=>x===b[i]),pair=()=>[BigInt(rand(100)),BigInt(rand(100))];
 for(let i=0;i<1000;i++){
  const A=pair(),B=pair(),C=pair(),D=plus(A,swap(A));
  check("signed direct sum",signed(plus(A,B))===signed(A)+signed(B));
  check("signed tensor",signed(tensor(A,B))===signed(A)*signed(B));
  check("total tensor",total(tensor(A,B))===total(A)*total(B));
  check("tensor associativity",same(tensor(tensor(A,B),C),tensor(A,tensor(B,C))));
  check("tensor distributivity",same(tensor(A,plus(B,C)),plus(tensor(A,B),tensor(A,C))));
  check("swap involution",same(swap(swap(A)),A));
  check("signed cancellation retains raw total",signed(D)===0n&&total(D)===2n*total(A));
  check("formal quotient preserves index only",signed(reduce(A))===signed(A)&&total(reduce(A))===(signed(A)<0n?-signed(A):signed(A)));
 }
 // Z-graded counts. Tensor adds actual exponents; parity collapse differs from exponent reflection.
 const norm=M=>[...M].filter(([,v])=>v!==0n).sort((a,b)=>a[0]-b[0]),sameG=(A,B)=>{const a=norm(A),b=norm(B);return a.length===b.length&&a.every(([w,c],i)=>w===b[i][0]&&c===b[i][1])};
 const grade=()=>new Map(range(9).map(i=>[i-4,BigInt(rand(6))]));
 const combine=(A,B)=>{const M=new Map;for(const [a,c] of A)for(const [b,d] of B)M.set(a+b,(M.get(a+b)||0n)+c*d);return M};
 const reflect=A=>new Map([...A].map(([k,c])=>[-k,c])),mass=A=>[...A.values()].reduce((a,b)=>a+b,0n),moment=A=>[...A].reduce((a,[k,c])=>a+BigInt(k)*c,0n),parity=A=>[...A].reduce((a,[k,c])=>a+(k%2===0?c:-c),0n);
 const pow=(x,k)=>k<0?div(O,pow(x,-k)):range(k).reduce(a=>mul(a,x),O),evalG=(A,t)=>[...A].reduce((a,[k,c])=>add(a,mul(rat(c),pow(t,k))),Z);
 for(let i=0;i<400;i++){
  const A=grade(),B=grade(),C=combine(A,B),t=rat(BigInt(1+rand(9)),BigInt(1+rand(7)));
  check("Laurent reflection",eq(evalG(reflect(A),t),evalG(A,div(O,t))));
  check("Laurent tensor evaluation",eq(evalG(C,t),mul(evalG(A,t),evalG(B,t))));
  check("graded tensor reflection",sameG(reflect(C),combine(reflect(A),reflect(B))));
  check("grading multiplicity",mass(C)===mass(A)*mass(B));
  check("grading first moment product rule",moment(C)===moment(A)*mass(B)+mass(A)*moment(B));
  check("grading first moment reflection",moment(reflect(A))===-moment(A));
  check("parity reflection unchanged",parity(reflect(A))===parity(A));
  check("parity product",parity(C)===parity(A)*parity(B));
 }
 // Independent exact rank from planted diagonal form and invertible row/column operations.
 function rank(M,n){const a=M.map(r=>r.map(x=>rat(x)));let r=0;for(let j=0;j<n&&r<a.length;j++){let i=r;while(i<a.length&&eq(a[i][j],Z))i++;if(i===a.length)continue;[a[r],a[i]]=[a[i],a[r]];for(let k=r+1;k<a.length;k++){const v=div(a[k][j],a[r][j]);for(let l=j;l<n;l++)a[k][l]=sub(a[k][l],mul(v,a[r][l]))}r++}return r}
 const summary={sameIndexDifferentNullity:0,consistent:0,inconsistent:0};
 for(let i=0;i<300;i++){
  const p=1+rand(6),q=1+rand(6),n=p+q,m=1+rand(8),r=rand(Math.min(m,n)+1);
  const M=range(m).map(a=>range(n).map(b=>a===b&&a<r?1n:0n));
  for(let j=0;j<20;j++){
   const a=rand(m),b=rand(m),c=rand(n),d=rand(n),v=BigInt(rand(5)-2);
   if(a!==b)for(let k=0;k<n;k++)M[a][k]+=v*M[b][k];
   if(c!==d)for(let k=0;k<m;k++)M[k][c]+=v*M[k][d];
  }
  check("rank matches planted independent oracle",rank(M,n)===r);
  const x=range(n).map(()=>BigInt(rand(9)-4)),rhs=M.map(row=>row.reduce((s,v,j)=>s+v*x[j],0n));
  check("consistent augmented rank",rank(M.map((row,j)=>[...row,rhs[j]]),n+1)===r);summary.consistent++;
  const bad=[...M.map((row,j)=>[...row,rhs[j]]),[...range(n).map(()=>0n),1n]];
  check("inconsistent augmented rank",rank(bad,n+1)===r+1);summary.inconsistent++;
  check("rank nullity identity",n-r>=0&&n-r<=n);
  summary.sameIndexDifferentNullity+=+(p-q!==n-r);
  // Pair p and q through k independent equality constraints, not formal subtraction.
  const k=rand(Math.min(p,q)+1),C=range(k).map(a=>range(n).map(b=>b===a?1n:b===p+a?-1n:0n));
  check("paired equality rank",rank(C,n)===k);
  check("full pairing retains larger sector",n-Math.min(p,q)===Math.max(p,q));
 }
 check("zero index not zero space",signed([3n,3n])===0n&&total([3n,3n])===6n);
 const A=new Map([[1,1n]]),B=new Map([[-1,1n]]);
 check("negative exponent not odd cancellation",parity(A)===parity(B)&&moment(A)===-moment(B));
 check("reciprocal weights multiply to grade zero",sameG(combine(A,B),new Map([[0,1n]])));
 check("opposite weights direct sum retain two states",mass(new Map([[1,1n],[-1,1n]]))===2n);
 return {assertions,groups,fixtures:1700,summary,seed:"0x514e3032"};
}
console.log(JSON.stringify(exercise(K),null,2));
