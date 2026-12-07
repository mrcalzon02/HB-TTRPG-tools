import * as K from "../tools/q-plane/kernel.mjs";
import * as Q from "../tools/q-plane/index.mjs";
function test(){
 let assertions=0;const groups={};function check(k,b){if(!b)throw Error(k);assertions++;groups[k]=(groups[k]||0)+1}
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),p=s=>K.parseRational(s),fmt=K.fmt;
 for(const [raw,expected] of [["0/-2","0"],["-6/-8","3/4"],["00012/0009","4/3"],["9007199254740993/3","3002399751580331"],["-2/3","-2/3"]])check("canonical rational",fmt(p(raw))===expected);
 for(const s of [null,1,"","1.0"," 1","1/0","1/-0","+1","1/2/3","1e2"])check("malformed rational rejected",p(s)===null);
 check("explicit length limit",K.parseRational("123",2)===null&&fmt(K.parseRational("123",3))==="123");
 for(const [s,f,c] of [["-7/3",-3n,-2n],["-2",-2n,-2n],["-1/9",-1n,0n],["0",0n,0n],["7/3",2n,3n]])check("signed floor and ceil",K.floor(p(s))===f&&K.ceil(p(s))===c);
 for(const a of [Array(2),null,{0:"a",length:1},Object.assign(["a"],{extra:true})])check("dense array validation",!K.arr(a));
 check("dense array accepted",K.arr([])&&K.arr(["x",null]));
 check("plain records",K.plain(Object.create(null))&&!K.plain([])&&!K.plain(new Date()));
 check("exact keys",K.exact({a:1,b:2},["a","b"])&&!K.exact({a:1,b:2},["a","c"]));
 check("ordered equality unchanged",!K.eq({a:1,b:2},{b:2,a:1}));
 check("label contract",K.label("x")&&!K.label(" x")&&!K.label("x".repeat(257))&&!K.labels(["x","x"]));
 const nested={a:{b:[1,2]}},r=K.R("ok",{value:nested});check("deep immutable output",Object.isFrozen(r)&&Object.isFrozen(nested.a.b));
 let seed=0x51453037;const random=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return BigInt(seed)};
 for(let i=0;i<1200;i++){
  const a=(random()<<40n)+random(),b=1n+(random()<<12n),c=(random()<<48n)+random(),d=1n+(random()<<10n),n=i%2?-a:a,m=i%3?-c:c,A=K.rat(n,b),B=K.rat(m,d);
  const oracle=(x,num,den)=>x[1]>0n&&K.gcd(x[0],x[1])===1n&&x[0]*den===x[1]*num;
  check("addition cross-product oracle",oracle(K.add(A,B),n*d+m*b,b*d));
  check("subtraction cross-product oracle",oracle(K.sub(A,B),n*d-m*b,b*d));
  check("multiplication cross-product oracle",oracle(K.mul(A,B),n*m,b*d));
  check("division cross-product oracle",oracle(K.div(A,B),n*d,b*m));
  const diff=n*d-m*b;check("comparison oracle",K.cmp(A,B)===(diff<0n?-1:diff>0n?1:0));
  const f=K.floor(A),z=K.ceil(A);check("floor and ceil inequalities",f*A[1]<=A[0]&&A[0]<(f+1n)*A[1]&&(z-1n)*A[1]<A[0]&&A[0]<=z*A[1]);
  check("canonical round trip",fmt(p(fmt(A)))===fmt(A));
  for(const op of ["add","sub","mul","div"]){const out=Q.transforms.arithmetic(op,fmt(A),fmt(B));check("public arithmetic contract",out.status==="ok"&&out.value===fmt(K[op](A,B)))}
 }
 check("public divide by zero status",Q.transforms.arithmetic("div","1","0").status==="undefined");
 check("public unsupported operator status",Q.transforms.arithmetic("other","1","2").status==="unsupported");
 return {assertions,groups,fixtures:1200,seed:"0x51453037"};
}
console.log(JSON.stringify(test(),null,2));
