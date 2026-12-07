import * as api from "../tools/q-plane/core.mjs";
function runTests(api){
 let count=0;const groups={};
 function check(group,v){if(!v)throw Error(group+" assertion "+count);count++;groups[group]=(groups[group]||0)+1}
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),val=r=>{if(r.status!=="ok")throw Error(JSON.stringify(r));return r.value};
 const B=(attachment,branch,domain)=>({attachment,branch,progression:"P0",frame:"F0",epoch:1,quantity:"label",unit:"dimensionless",context:"ctx",domain});
 const a=B("A","VT+",["a","b"]),b=B("B","VR-",["x","y","z"]),c=B("C","VT+",["0","1"]),d=B("D","VR-",["u","v","w","t"]),h=["h0","h1"];
 const mk=(id,from,to,tuples,contexts=h)=>val(api.createRelation({id,from,to,contexts,tuples}));
 const ab=mk("ab",a,b,[["h0","a","x"],["h1","a","y"],["h0","a","x"]]),bc=mk("bc",b,c,[["h0","x","0"],["h1","y","0"],["h1","x","1"]]);
 const ac=val(api.compose(ab,bc,"ac"));
 check("explicit context retention",eq(ac.tuples,[["h0","a","0"],["h1","a","0"]]));
 check("determined query",api.query(ac,"a").status==="determined");
 check("contradiction query",api.query(ac,"b").status==="contradictory");
 check("undefined query",api.query(ac,"absent").status==="undefined");
 check("ordered provenance",eq(ac.lineage,[{id:"ab",direction:1},{id:"bc",direction:1}]));
 check("converse provenance",eq(val(api.converse(ac,"ca")).lineage,[{id:"bc",direction:-1},{id:"ab",direction:-1}]));
 check("round trip",eq(val(api.restoreRelation(JSON.parse(JSON.stringify(ac)))),ac));
 check("immutability",Object.isFrozen(ac)&&Object.isFrozen(ac.from.domain)&&Object.isFrozen(ac.tuples[0])&&Object.isFrozen(ac.lineage[0])&&!Object.isFrozen(a));
 const mutable=[["h0","a","x"]],m=mk("m",a,b,mutable);mutable[0][2]="z";check("input isolated",m.tuples[0][2]==="x");
 for(const k of Object.keys(b)){
  const t={...b};if(k==="epoch")t[k]=2;else if(k==="branch")t[k]="VT-";else if(k==="domain")t[k]=["z","y","x"];else t[k]+="-different";
  const to=k==="context"?{...c,context:t.context}:c,wrong=mk("wrong",t,to,[]);
  check("typed mismatch",api.compose(ab,wrong,"bad").status==="undefined");
  const missing={...b};delete missing[k];check("missing boundary field",api.boundary(missing).status==="invalid");
 }
 check("context order mismatch",api.compose(ab,mk("bc2",b,c,[],h.slice().reverse()),"bad").status==="undefined");
 for(const tuples of [[["h9","a","x"]],[["h0","absent","x"]],[["h0","a","absent"]],[["h0","a"]],Array(1),null])check("malformed tuples",api.createRelation({id:"bad",from:a,to:b,contexts:h,tuples}).status==="invalid");
 for(const contexts of [[],["h0","h0"],Array(1),null])check("malformed contexts",api.createRelation({id:"bad",from:a,to:b,contexts,tuples:[]}).status==="invalid");
 for(const domain of [[],["a","a"],Array(1),[NaN]])check("malformed domain",api.boundary({...a,domain}).status==="invalid");
 for(const x of [null,{},[],{...a,extra:1},{...a,epoch:Infinity},{...a,branch:"XX+"}])check("malformed boundary",api.boundary(x).status==="invalid");
 check("invalid schema",api.restoreRelation({...ac,schema:"unknown"}).status==="invalid");
 check("invalid lineage",api.restoreRelation({...ac,lineage:[{id:"ab",direction:0}]}).status==="invalid");
 check("link gate ordinary",api.classifyLink(a,b).status==="ok");
 check("no geometric identity permission",api.classifyLink(a,a).code==="nonzero-delta-required");
 check("same family requires Delta",api.classifyLink(a,c).code==="nonzero-delta-required");
 const delta={model:"eccentric-half-wave",amplitude:1,sign:-1,eccentricity:.2};
 check("Delta gate only",api.classifyLink(a,c,delta).geometryVerified===false&&api.classifyLink(a,c,delta).status==="ok");
 for(const v of [0,-1,NaN,Infinity])check("invalid Delta amplitude",api.classifyLink(a,c,{...delta,amplitude:v}).status==="invalid");
 for(const v of [-1,1,NaN])check("invalid eccentricity",api.classifyLink(a,c,{...delta,eccentricity:v}).status==="invalid");
 check("unsupported Delta",api.classifyLink(a,c,{...delta,model:"other"}).status==="unsupported");
 check("unsupported branch",api.classifyLink(a,{...b,branch:"VR+"}).status==="unsupported");
 check("bridge required",api.classifyLink(a,{...b,frame:"F1"}).code==="bridge-required");
 let seed=0x51453031;const random=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296};
 function rel(id,from,to){return mk(id,from,to,h.flatMap(k=>from.domain.flatMap(x=>to.domain.filter(()=>random()<.38).map(y=>[k,x,y]))))}
 function oracle(A,B){return A.contexts.flatMap(h=>A.from.domain.flatMap(x=>B.to.domain.filter(z=>A.to.domain.some(y=>A.tuples.some(t=>eq(t,[h,x,y]))&&B.tuples.some(t=>eq(t,[h,y,z])))).map(z=>[h,x,z])))}
 for(let i=0;i<600;i++){
  const A=rel("a"+i,a,b),B=rel("b"+i,b,c),C=rel("c"+i,c,d),AB=val(api.compose(A,B,"ab")),BC=val(api.compose(B,C,"bc")),L=val(api.compose(AB,C,"abc")),R=val(api.compose(A,BC,"abc"));
  check("exhaustive join oracle",eq(AB.tuples,oracle(A,B)));
  check("associativity and provenance",eq(L,R));
  check("left neutral identity",eq(val(api.compose(val(api.identity(a,h,"i")),A,"a")), {...A,id:"a"}));
  check("right neutral identity",eq(val(api.compose(A,val(api.identity(b,h,"i")),"a")),{...A,id:"a"}));
  check("converse composition",eq(val(api.converse(AB,"rev")),val(api.compose(val(api.converse(B,"b")),val(api.converse(A,"a")),"rev"))));
  check("double converse",eq(val(api.converse(val(api.converse(A,"rev")),A.id)),A));
  for(const x of a.domain)for(const z of [...h,null]){
   const q=api.query(AB,x,z),expected=c.domain.filter(y=>AB.tuples.some(t=>t[1]===x&&t[2]===y&&(z===null||t[0]===z)));
   check("query exactness",eq(q.targets,expected)&&q.status===(expected.length===0?"contradictory":expected.length===1?"determined":"ambiguous"));
  }
 }
 return {assertions:count,randomNetworks:600,groups,seed:"0x51453031"};
}
console.log(JSON.stringify(runTests(api), null, 2));
