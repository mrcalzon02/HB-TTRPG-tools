/** Conservative terrain-only recovery screening. Never applies vehicle or map edits. */
function qualifyGrid(g){
  if(!g||!Number.isInteger(g.width)||!Number.isInteger(g.height)||g.width<2||g.height<2||g.width>8192||g.height>8192||g.samples.length!==g.width*g.height)throw Error("invalid heightfield dimensions");
  if(![g.x0,g.z0,g.dx,g.dz,g.heightScale,g.heightOffset,g.uncertainty].every(Number.isFinite)||g.dx===0||g.dz===0||g.heightScale<=0||g.uncertainty<0)throw Error("invalid coordinate/height mapping");
  if(!["verified","hypothetical"].includes(g.calibration))throw Error("explicit mapping qualification required");
  return g;
}

function terrainClearance(g,footprint,policy={}){
  qualifyGrid(g);
  const {x,z,dirX,dirZ,length,width,originY,bottomOffset,pitchSlope=0,rollSlope=0}=footprint;
  const {margin=.1,maxRaise=1,maxSlopeDeg=15}=policy;
  if(![x,z,dirX,dirZ,length,width,originY,bottomOffset,pitchSlope,rollSlope,margin,maxRaise,maxSlopeDeg].every(Number.isFinite)||length<=0||width<=0||margin<0||maxRaise<0||maxSlopeDeg<0||maxSlopeDeg>=90)throw Error("invalid envelope or policy");
  const n=Math.hypot(dirX,dirZ);
  if(Math.abs(n-1)>.01)throw Error("invalid heading");
  const ux=dirX/n,uz=dirZ/n,vx=-uz,vz=ux;
  const ex=Math.abs(ux)*length/2+Math.abs(vx)*width/2,ez=Math.abs(uz)*length/2+Math.abs(vz)*width/2;
  const ix=[(x-ex-g.x0)/g.dx,(x+ex-g.x0)/g.dx].sort((a,b)=>a-b),iz=[(z-ez-g.z0)/g.dz,(z+ez-g.z0)/g.dz].sort((a,b)=>a-b);
  const qualification=g.calibration==="verified"&&footprint.envelopeQualification==="verified"?"qualified-inputs":"hypothetical-inputs";
  if(ix[0]<0||iz[0]<0||ix[1]>g.width-1||iz[1]>g.height-1)return {status:"outside-heightfield",qualification};
  const left=Math.floor(ix[0]),right=Math.ceil(ix[1]),top=Math.floor(iz[0]),bottom=Math.ceil(iz[1]);
  if((right-left+1)*(bottom-top+1)>100000)throw Error("footprint sample cap");
  const H=(i,j)=>{const q=g.samples[j*g.width+i];if(!Number.isInteger(q)||q<0||q>65535)throw Error("invalid R16 sample");return g.heightOffset+g.heightScale*q/65535};
  const underside=(i,j)=>{const wx=g.x0+i*g.dx-x,wz=g.z0+j*g.dz-z;return originY+bottomOffset+pitchSlope*(wx*ux+wz*uz)+rollSlope*(wx*vx+wz*vz)};
  let min=Infinity,max=-Infinity,minGap=Infinity,edgeX=0,edgeZ=0,worst=null;
  for(let j=top;j<=bottom;j++)for(let i=left;i<=right;i++){
    const h=H(i,j),gap=underside(i,j)-h-g.uncertainty;
    min=Math.min(min,h);max=Math.max(max,h);
    if(gap<minGap){minGap=gap;worst={i,j,x:g.x0+i*g.dx,z:g.z0+j*g.dz,terrainY:h,undersideY:underside(i,j)}}
    if(i<right)edgeX=Math.max(edgeX,Math.abs(H(i+1,j)-h)/Math.abs(g.dx));
    if(j<bottom)edgeZ=Math.max(edgeZ,Math.abs(H(i,j+1)-h)/Math.abs(g.dz));
  }
  const slope=Math.atan(Math.hypot(edgeX,edgeZ))*180/Math.PI;
  const raise=Math.max(0,margin-minGap);
  const status=slope>maxSlopeDeg+1e-9?"slope-bound-exceeds-policy":raise>maxRaise+1e-9?"vertical-correction-exceeds-policy":raise>1e-9?"vertical-correction-candidate":"clearance-bound-satisfied";
  return {status,qualification,terrainMin:min,terrainMax:max,conservativeClearance:minGap,requiredRaise:raise,proposedOriginY:originY+raise,slopeUpperBoundDeg:slope,sampledVertices:(right-left+1)*(bottom-top+1),worstVertex:worst,method:"bilinear cell-corner upper bound over expanded footprint AABB; conservative, may reject valid placement",physicalCollisionVerified:false,autoApply:false};
}

function examples(){
  const base={width:9,height:9,x0:-4,z0:-4,dx:1,dz:1,heightScale:64,heightOffset:0,uncertainty:.001,calibration:"hypothetical"};
  const grid=(fn)=>({...base,samples:Array.from({length:81},(_,i)=>Math.round(fn(i%9-4,Math.floor(i/9)-4)*65535/64))});
  const f={x:0,z:0,dirX:1,dirZ:0,length:4,width:2,originY:17,bottomOffset:-.5,envelopeQualification:"hypothetical"};
  return [
    {name:"E08 lab flat 16384/65535, 64 m provisional scale",result:terrainClearance({...base,samples:Array(81).fill(16384)},f)},
    {name:"Underground synthetic spawn",result:terrainClearance(grid(()=>16),{...f,originY:15},{maxRaise:2})},
    {name:"Excessively buried synthetic spawn",result:terrainClearance(grid(()=>16),{...f,originY:11},{maxRaise:2})},
    {name:"Steep synthetic bank",result:terrainClearance(grid((x,z)=>16+.6*x),f,{maxSlopeDeg:15,maxRaise:4})},
    {name:"Off-map synthetic footprint",result:terrainClearance(grid(()=>16),{...f,x:4})}
  ];
}

function selfTest(){
 let passed=0;function ok(v,msg){if(!v)throw Error(msg);passed++}
 const g={width:9,height:9,x0:-4,z0:-4,dx:1,dz:1,heightScale:65535,heightOffset:0,uncertainty:0,calibration:"verified",samples:Array(81).fill(16)};
 const f={x:0,z:0,dirX:1,dirZ:0,length:4,width:2,originY:17,bottomOffset:-.5,envelopeQualification:"verified"};
 let r=terrainClearance(g,f);ok(r.status==="clearance-bound-satisfied"&&r.conservativeClearance===.5,"flat clearance");
 ok(r.qualification==="qualified-inputs"&&!r.physicalCollisionVerified&&!r.autoApply,"qualification no autoapply");
 r=terrainClearance(g,{...f,originY:15},{maxRaise:2});ok(r.status==="vertical-correction-candidate"&&Math.abs(r.requiredRaise-1.6)<1e-10,"buried candidate");
 ok(terrainClearance(g,{...f,originY:15},{maxRaise:1}).status==="vertical-correction-exceeds-policy","raise cap");
 ok(terrainClearance(g,{...f,x:4}).status==="outside-heightfield","bounds");
 ok(terrainClearance({...g,x0:4,dx:-1,z0:4,dz:-1},f).conservativeClearance===.5,"reversed axes");
 ok(terrainClearance(g,{...f,dirX:0,dirZ:1}).conservativeClearance===.5,"rotated");
 ok(terrainClearance({...g,uncertainty:.6},f).status==="vertical-correction-candidate","uncertainty");
 ok(terrainClearance({...g,calibration:"hypothetical"},f).qualification==="hypothetical-inputs","scale qualification");
 ok(terrainClearance(g,{...f,pitchSlope:.25}).status==="vertical-correction-candidate","pitch");
 const hill={...g,samples:g.samples.map((_,i)=>16+(i%9))};
 ok(terrainClearance(hill,{...f,originY:30}).status==="slope-bound-exceeds-policy","slope cap");
 const bump={...g,samples:g.samples.map((v,i)=>i===40?17:v)};
 ok(terrainClearance(bump,f,{maxSlopeDeg:89}).conservativeClearance===-.5,"interior bump");
 let rejected=false;try{terrainClearance({...g,dx:0},f)}catch(e){rejected=true}ok(rejected,"invalid transform");
 rejected=false;try{terrainClearance(g,{...f,dirX:0,dirZ:0})}catch(e){rejected=true}ok(rejected,"invalid heading");
 rejected=false;try{terrainClearance({...g,samples:g.samples.map((v,i)=>i===40?NaN:v)},f)}catch(e){rejected=true}ok(rejected,"invalid sample");
 return {passed,examples:examples()};
}

export {terrainClearance,examples,selfTest};
