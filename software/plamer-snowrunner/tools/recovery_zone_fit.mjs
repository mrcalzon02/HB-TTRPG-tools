/** Planar zone/vehicle-envelope screening only; not a collision engine or an editor mutation tool. */
function basis(z) {
 const n=Math.hypot(z.dx,z.dz);
 if(![z.x,z.z,z.dx,z.dz,z.length,z.width].every(Number.isFinite)||Math.abs(n-1)>.01||z.length<=0||z.width<=0)throw Error("invalid rectangle");
 const u=[z.dx/n,z.dz/n];return {c:[z.x,z.z],u,v:[-u[1],u[0]],l:z.length/2,w:z.width/2};
}

function dot(a,b){return a[0]*b[0]+a[1]*b[1]}

function extent(r,axis){return r.l*Math.abs(dot(r.u,axis))+r.w*Math.abs(dot(r.v,axis))}

function containment(zone,vehicle,margin=0){
 if(!Number.isFinite(margin)||margin<0)throw Error("invalid margin");
 const a=basis(zone),b=basis(vehicle),d=[b.c[0]-a.c[0],b.c[1]-a.c[1]];
 const along=a.l-extent(b,a.u)-Math.abs(dot(d,a.u))-margin,across=a.w-extent(b,a.v)-Math.abs(dot(d,a.v))-margin;
 return {fits:along>=-1e-9&&across>=-1e-9,remaining_along:along,remaining_across:across};
}

function separation(a,b,margin=0){
 if(!Number.isFinite(margin)||margin<0)throw Error("invalid margin");
 const p=basis(a),q=basis(b),d=[q.c[0]-p.c[0],q.c[1]-p.c[1]];
 const gap=Math.max(...[p.u,p.v,q.u,q.v].map(axis=>Math.abs(dot(d,axis))-extent(p,axis)-extent(q,axis)));
 return {separated:gap>=margin-1e-9,axis_gap:gap,required_margin:margin};
}

function candidateCenters(zone,vehicle,obstacles=[],margin=.5,step=.5){
 if(!Number.isFinite(step)||step<.1||!Number.isFinite(margin)||margin<0||obstacles.length>100)throw Error("invalid search bounds");
 const a=basis(zone),b=basis(vehicle),l=a.l-extent(b,a.u)-margin,w=a.w-extent(b,a.v)-margin;
 if(l<0||w<0)return {status:"footprint-too-large",candidates:[],evaluated:0};
 if((2*Math.ceil(l/step)+1)*(2*Math.ceil(w/step)+1)>50000)throw Error("search cap");
 const values=(h)=>{const r=[0];for(let k=1;k*step<=h+1e-9;k++)r.push(k*step,-k*step);return r};
 let evaluated=0;const candidates=[];
 for(const x of values(l))for(const z of values(w)){
  evaluated++;
  const p={...vehicle,x:a.c[0]+x*a.u[0]+z*a.v[0],z:a.c[1]+x*a.u[1]+z*a.v[1]};
  if(!containment(zone,p,margin).fits||obstacles.some(o=>!separation(p,o,margin).separated))continue;
  candidates.push({x:p.x,z:p.z,local_along:x,local_across:z,offset:Math.hypot(x,z)});
 }
 candidates.sort((a,b)=>a.offset-b.offset||a.local_along-b.local_along||a.local_across-b.local_across);
 return {status:candidates.length?"geometric-candidates":"no-geometric-candidate",evaluated,candidates:candidates.slice(0,10)};
}

function recoveryExamples(){
 const lagner={x:108.65865325927734,z:-62.05125045776367,dx:.6167700290679932,dz:-.7871400713920593,length:15,width:10};
 const central={x:1.9155199527740479,z:198.39833068847656,dx:1,dz:0,length:15,width:10};
 const platform={x:-42.4920311,z:-16.842926,dx:1,dz:0,length:5,width:5};
 const truck={x:0,z:0,dx:1,dz:0,length:10,width:3};
 const trailer={...truck,length:6};
 const align=(z,o)=>({...o,x:z.x,z:z.z,dx:z.dx,dz:z.dz});
 const centered=align(central,truck),shifted={...centered,z:centered.z-1};
 return {schema:"plamer.planar-fit-examples.v1",assumptions:{margin_m:.5,footprints:"synthetic 10x3 truck and 6x3 trailer, NOT measured game collision boxes",zone_dimensions:"verified locator geometry, NOT physical boundaries",physics_verified:false,terrain_clearance_verified:false},examples:[
 {name:"Lagner trailer-store, aligned single trailer",result:candidateCenters(lagner,align(lagner,trailer))},
 {name:"Central trailer-store, truck centered",result:candidateCenters(central,align(central,trailer),[centered])},
 {name:"Central trailer-store, truck shifted 1 m sideways",result:candidateCenters(central,align(central,trailer),[shifted])},
 {name:"Lumber cargo platform, full truck envelope",result:candidateCenters(platform,align(platform,truck))},
 {name:"Lumber cargo platform, synthetic 2x2 cargo envelope",result:candidateCenters(platform,align(platform,{...truck,length:2,width:2}))}]};
}

function selfTest(){
 let passed=0;function check(v,msg){if(!v)throw Error(msg);passed++}
 const z={x:0,z:0,dx:1,dz:0,length:15,width:10},v={...z,length:10,width:3};
 check(containment(z,v,.5).fits,"aligned fit");
 check(!containment(z,{...v,x:3},.5).fits,"offcenter rejects");
 check(!containment({...z,length:5,width:5},v,.5).fits,"large envelope rejects");
 check(!separation(v,{...v,x:1},.5).separated,"overlap rejects");
 check(separation(v,{...v,x:11},.5).separated,"gap passes");
 check(!separation(v,{...v,x:10.2},.5).separated,"insufficient margin rejects");
 const rotated={...z,dx:0,dz:1};
 check(containment(rotated,{...v,dx:0,dz:1},.5).fits,"rotated fit");
 check(!containment(rotated,v,.5).fits,"rotated mismatch");
 check(candidateCenters(z,{...v,length:6},[v],.5).status==="no-geometric-candidate","centered truck blocks fit");
 const obs={...v,z:-1};const r=candidateCenters(z,{...v,length:6},[obs],.5);
 check(r.candidates.length>0&&r.candidates.every(p=>separation({...v,length:6,...p},obs,.5).separated),"search avoids occupancy");
 check(candidateCenters({...z,length:4},v).status==="footprint-too-large","oversize search");
 let rejected=false;try{candidateCenters(z,v,[],.5,0)}catch(e){rejected=true}check(rejected,"unbounded search rejects");
 rejected=false;try{containment(z,{...v,dx:0,dz:0})}catch(e){rejected=true}check(rejected,"invalid vector rejects");
 const e=recoveryExamples();check(e.examples[3].result.status==="footprint-too-large","cargo platform not full truck");
 check(e.examples[4].result.status==="geometric-candidates","cargo envelope fits");
 return {passed,examples:e};
}

export {containment,separation,candidateCenters,recoveryExamples,selfTest};
