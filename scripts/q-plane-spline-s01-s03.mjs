import * as K from "../tools/q-plane/kernel.mjs";
function exercise(K){
 const {rat,add,sub,mul,div,cmp,fmt}=K,Z=rat(0n),O=rat(1n),half=rat(1n,2n),range=n=>Array.from({length:n},(_,i)=>i);
 let assertions=0,seed=0x51533031;const groups={};function check(k,v){if(!v)throw Error(k);assertions++;groups[k]=(groups[k]||0)+1}
 const random=n=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return (seed>>>8)%n};
 const vec=(n)=>range(n).map(()=>rat(BigInt(random(17)-8),BigInt(1+random(5)))),zero=n=>range(n).map(()=>Z),plus=(a,b)=>a.map((x,i)=>add(x,b[i])),minus=(a,b)=>a.map((x,i)=>sub(x,b[i])),scale=(a,t)=>a.map(x=>mul(x,t)),norm=a=>a.map(x=>mul(x,x)).reduce(add,Z),equal=(a,b)=>a.every((x,i)=>cmp(x,b[i])===0),mix=(a,b,t)=>plus(scale(a,sub(O,t)),scale(b,t)),max=a=>a.reduce((x,y)=>cmp(x,y)>=0?x:y);
 function split(P,t){const a=mix(P[0],P[1],t),b=mix(P[1],P[2],t),c=mix(P[2],P[3],t),d=mix(a,b,t),e=mix(b,c,t),f=mix(d,e,t);return [[P[0],a,d,f],[f,e,c,P[3]]]}
 const at=(p,t)=>split(p,t)[0][3],bound=pieces=>[max(pieces.flatMap(p=>[norm(p[0]),norm(p[3])])),max(pieces.flatMap(p=>p.map(norm)))];
 const result=[];
 for(const n of [3,4,6,12,32]){
  let widths=Array(5).fill(0);const d=n-2;
  for(let i=0;i<40;i++){
   const J=vec(d),v=vec(d),h=rat(2n,7n),h2=sub(O,h),P=[zero(d),vec(d),minus(J,scale(v,div(h,rat(3n)))),J],Q=[J,plus(J,scale(v,div(h2,rat(3n)))),vec(d),zero(d)];
   check("outer attachments return to plane",equal(P[0],zero(d))&&equal(Q[3],zero(d)));
   check("C0 junction",equal(P[3],Q[0]));
   check("C1 in global progression",equal(scale(minus(P[3],P[2]),div(rat(3n),h)),scale(minus(Q[1],Q[0]),div(rat(3n),h2))));
   const changed=P.map(x=>x.slice());changed[1][0]=add(changed[1][0],O);check("local change preserves junction tangent",equal(changed[2],P[2])&&equal(changed[3],Q[0]));
   const samples=[P,Q].flatMap(p=>range(17).map(j=>norm(at(p,rat(BigInt(j),16n)))));
   const reverse=Q.map(x=>x.slice().reverse().map(z=>mul(z,rat(-1n))));check("orthogonal normal basis norm",cmp(norm(at(reverse,half)),norm(at(Q,half)))===0);
   let pieces=[P,Q],previous=null;
   for(let l=0;l<5;l++){
    const b=bound(pieces);check("control hull bounds dense samples",samples.every(x=>cmp(x,b[1])<=0));
    check("lower attained at endpoints",cmp(b[0],b[1])<=0);
    if(previous)check("subdivision monotone certificate",cmp(previous[0],b[0])<=0&&cmp(b[1],previous[1])<=0);
    const width=sub(b[1],b[0]);widths[l]+=Number(width[0])/Number(width[1])/40;
    previous=b;if(l<4)pieces=pieces.flatMap(p=>split(p,half));
   }
  }result.push({ambient:n,normal:d,meanSquaredWidth:widths})
 }
 // Exact 4D polynomial case from proposed extension: u=2q-1, D^2=(1-u²)^2(1+u²).
 for(let i=0;i<=100;i++){const u=rat(BigInt(i-50),50n),u2=mul(u,u);check("interior vector maximum",cmp(mul(mul(sub(O,u2),sub(O,u2)),add(O,u2)),O)<=0)}
 // External harmonic-flow control: exact rotations of scaled (x,p). The quarter turn maps opposite positions to same position, distinct momenta.
 const a=[O,Z],b=[rat(-1n),Z],rot=(v,c,s)=>[add(mul(c,v[0]),mul(s,v[1])),sub(mul(c,v[1]),mul(s,v[0]))];
 const A=rot(a,Z,O),B=rot(b,Z,O);check("phase space crossing not full state collision",cmp(A[0],B[0])===0&&cmp(A[1],B[1])!==0);
 for(let i=0;i<100;i++){const t=rat(BigInt(i-50),17n),t2=mul(t,t),den=add(O,t2),c=div(sub(O,t2),den),s=div(mul(rat(2n),t),den);check("symplectic rotation determinant",cmp(add(mul(c,c),mul(s,s)),O)===0);check("preserved phase space separation",cmp(norm(minus(rot(a,c,s),rot(b,c,s))),norm(minus(a,b)))===0)}
 return {assertions,groups,fixtures:200,result,seed:"0x51533031"};
}
console.log(JSON.stringify(exercise(K),null,2));
