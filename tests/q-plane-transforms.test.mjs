import * as api from "../tools/q-plane/transforms.mjs";
function test(api){
 let count=0,groups={};const check=(k,v)=>{if(!v)throw Error(k+" "+count);count++;groups[k]=(groups[k]||0)+1},v=r=>{if(r.status!=="ok")throw Error(JSON.stringify(r));return r.value},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const P=(id,mode,nodes)=>({id,mode,coordinate:"radius",unit:"u",frame:"F0",epoch:1,branch:"VT+",nodes}),p=P("p","prime-radius",["2","5","11","17","23"]),q=P("q","declared",["2","4","9","14","23"]),w=P("w","reciprocal",["2","7","15","23"]);
 check("example",v(api.locate(p,"7"))==="7/3");check("big integer",v(api.arithmetic("add","9007199254740993","1/3"))==="27021597764222980/3");
 check("canonical",v(api.rational("-6/-8"))==="3/4");check("zero division",api.arithmetic("div","1","0").status==="undefined");
 for(const x of ["1/0","1.5","NaN",null,1])check("invalid rational",api.rational(x).status==="invalid");
 check("outside grid",api.locate(p,"1").status==="undefined");check("outside index",api.evaluate(p,"6").status==="undefined");
 check("duplicate node",api.progression({...p,nodes:["2","2"]}).status==="invalid");check("incompatible frame",api.convert(p,{...q,frame:"F1"},"2").status==="undefined");
 check("conflicting id",api.convert(p,{...q,id:p.id},"2").status==="invalid");
 let seed=0x51453032;const rand=n=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed%n};
 const F=id=>({id,epoch:1,unit:"u",context:"H"}),H=["a","b","c"],rots=[[1,2,3],[-2,1,3],[3,1,2],[-1,-2,3],[1,-3,2]],V=()=>Array.from({length:3},()=>`${rand(200)-100}/${1+rand(9)}`),B=(id,a,b)=>({id,from:F(a),to:F(b),contexts:H,maps:H.map(()=>({rotation:rots[rand(rots.length)].slice(),translation:V()}))});
 for(let i=0;i<1000;i++){
  const r=`${20+rand(211)}/10`,index=v(api.locate(p,r)),c=v(api.convert(p,q,index)),d=v(api.convert(q,w,c.targetIndex)),direct=v(api.convert(p,w,index));
  check("progression inverse",v(api.evaluate(p,index))===v(api.rational(r)));
  check("bridge composition",d.targetIndex===direct.targetIndex);
  check("bridge roundtrip",v(api.convert(q,p,c.targetIndex)).targetIndex===index);
  const s={id:"s"+i,frame:F("F0"),contexts:H,point:V(),planeOrigin:V(),normal:["3/5","4/5","0"]},a=B("a","F0","F1"),b=B("b","F1","F2"),start=v(api.view(s,[])),first=v(api.view(s,[a])),second=v(api.append(first,b)),back=v(api.view(s,[a,b,v(api.inverse(b,"bi")),v(api.inverse(a,"ai"))]));
  check("exact delta invariance",second.states.every((x,j)=>x.delta===start.states[j].delta));
  check("exact frame roundtrip",eq(back.states,start.states));
  check("source retained",eq(second.source,start.source)&&second.bridges.length===2&&Object.isFrozen(second.source.point));
  check("append equivalent",eq(second,v(api.view(s,[a,b]))));
  if(i===0){check("tampered view",api.append({...first,states:[]},b).status==="invalid");check("wrong source frame",api.view(s,[b]).status==="undefined");check("context ordering",api.view(s,[{...a,contexts:H.slice().reverse()}]).status==="undefined");check("reject reflection",api.bridge({...a,maps:a.maps.map(m=>({...m,rotation:[-1,2,3]}))}).status==="invalid");check("nonunit normal",api.source({...s,normal:["1","1","0"]}).status==="invalid");check("epoch bridge",api.bridge({...a,to:{...a.to,epoch:2}}).status==="undefined");check("same frame nonidentity",api.bridge({...a,to:a.from}).status==="invalid")}
 }
 return {assertions:count,groups,fixtures:1000,seed:"0x51453032"};
}
console.log(JSON.stringify(test(api),null,2));
