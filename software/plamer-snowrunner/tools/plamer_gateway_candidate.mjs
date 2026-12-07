/** Actual Plamer gateway candidate; run against authenticated E04l port-experiment files. Never installs or edits originals. */
const SPEC=[
  {
    "map": "lagnerbay",
    "departure": "To Central",
    "destination": "level_central_plamer",
    "arrival": "From Lagner",
    "extra": "From Central Extra",
    "extraLength": 40,
    "extraWidth": 10,
    "arrivalGap": 24.03051633641602,
    "eligible": true
  },
  {
    "map": "level_central_plamer",
    "departure": "To Lagner",
    "destination": "lagnerbay",
    "arrival": "From Central",
    "extra": "From Lagner Extra",
    "extraLength": 40,
    "extraWidth": 10,
    "arrivalGap": -4.855599622092567,
    "eligible": false
  }
];
const HASHES={
  "lagnerbay/zone_settings.json": "dfeb393d7280b92ab48eabdfe13bffba9ef73f6934f025bb58424d759af73512",
  "level_central_plamer/zone_settings.json": "4fee7e825fbb94138a52a23436f65f7eb08d69101a6e1ae2c6f7cf6eb6d2923d",
  "plamer.6/zone_settings.json": "3631d8115fdd434d887d723ab7fa08563561741a5cc405fa795119d70de7cc85"
};
function clone(x){return JSON.parse(JSON.stringify(x))}

function serialized(name){return "~#@%$"+String.fromCharCode(96)+"*"+name+"~#@%$"+String.fromCharCode(96)+"*"}

function unique(rows,name){const hits=rows.filter(r=>r.name===name);if(hits.length!==1)throw Error("Non-unique zone/map: "+name);return hits[0]}

function patchPlamer(configs,includeCentral=false){
 const out=clone(configs),rev=clone(configs),changes=[],blocked=[];
 const regionKey="plamer.6/zone_settings.json";
 const maps=out[regionKey].SslValue.data.Plamer.mapDescs;
 const oldMaps=rev[regionKey].SslValue.data.Plamer.mapDescs;
 for(const s of SPEC){
  const localKey=s.map+"/zone_settings.json", local=out[localKey].SslValue, regional=unique(maps,local.name);
  if(local.name!==serialized(s.map))throw Error("Map identifier drift");
  const dest=out[s.destination+"/zone_settings.json"].SslValue;
  const target=unique(dest.zoneDesc,s.arrival);const regionalTarget=unique(unique(maps,dest.name).zoneDesc,s.arrival);
  if(JSON.stringify(target.props)!==JSON.stringify(regionalTarget.props))throw Error("Destination scope drift");
  const extraLocal=unique(local.zoneDesc,s.extra),extraRegional=unique(regional.zoneDesc,s.extra);
  if(Object.keys(extraLocal.props).length||Object.keys(extraRegional.props).length)throw Error("Extra zone already used");
  const dep=unique(regional.zoneDesc,s.departure),g=dep.props.ZonePropertyGateway;
  if(!g||g.levelZoneLink!==serialized(s.destination)+" || "+s.arrival||g.extraZoneToPlaceTrucks!==""||g.extraZoneToPlaceWinch!=="")throw Error("Gateway precondition drift");
  const localDep=local.zoneDesc.filter(r=>r.name===s.departure);
  if(localDep.length>1)throw Error("Local departure ambiguity");
  const lg=localDep[0]?.props?.ZonePropertyGateway;
  if(lg&&JSON.stringify(lg)!==JSON.stringify(g))throw Error("Gateway scope drift");
  if(!s.eligible&&!includeCentral){blocked.push({map:s.map,departure:s.departure,extra:s.extra,reason:"overlap with incoming locator; physical clearance unverified"});continue}
  for(const field of ["extraZoneToPlaceTrucks","extraZoneToPlaceWinch"]){
   g[field]=s.extra;
   changes.push({file:regionKey,map:s.map,zone:s.departure,field,old:"",value:s.extra});
   if(lg){lg[field]=s.extra;changes.push({file:localKey,map:s.map,zone:s.departure,field,old:"",value:s.extra})}
  }
 }
 const inverse=clone(out);
 for(const c of changes){
  const rows=c.file===regionKey?unique(inverse[regionKey].SslValue.data.Plamer.mapDescs,serialized(c.map)).zoneDesc:inverse[c.file].SslValue.zoneDesc;
  const g=unique(rows,c.zone).props.ZonePropertyGateway;
  if(g[c.field]!==c.value)throw Error("Inverse drift");
  g[c.field]=c.old;
 }
 if(JSON.stringify(inverse)!==JSON.stringify(rev))throw Error("Unintended semantic change");
 return {configs:out,changes,blocked,inverseExact:true,gameplayVerified:false};
}

function selfTest(){
 const cfg={};const reg=[];
 for(const s of SPEC){
  const g={levelZoneLink:serialized(s.destination)+" || "+s.arrival,extraZoneToPlaceTrucks:"",extraZoneToPlaceWinch:"",cameraDir:[1,0,0]};
  const other=SPEC.find(x=>x.destination===s.map);
  const local={name:serialized(s.map),zoneDesc:[{name:s.departure,props:{}},{name:other.arrival,props:{}},{name:s.extra,props:{}},{name:"unrelated",props:{Cargo:{amount:4}}}]};
  cfg[s.map+"/zone_settings.json"]={SslValue:clone(local)};
  const r=clone(local);r.zoneDesc[0].props.ZonePropertyGateway=g;reg.push(r)
 }
 cfg["plamer.6/zone_settings.json"]={SslValue:{data:{Plamer:{mapDescs:reg}}}};
 let passed=0;const ok=(x,m)=>{if(!x)throw Error(m);passed++};
 const before=JSON.stringify(cfg),a=patchPlamer(cfg);
 ok(a.changes.length===2&&a.blocked.length===1,"Lagner only");
 ok(a.changes.every(x=>x.map==="lagnerbay"&&x.value==="From Central Extra"),"exact same-map extra");
 ok(a.inverseExact&&JSON.stringify(cfg)===before,"inverse/no mutation");
 const b=patchPlamer(cfg,true);ok(b.changes.length===4&&b.blocked.length===0,"explicit Central variant");
 ok(b.changes.filter(x=>x.map==="level_central_plamer").every(x=>x.value==="From Lagner Extra"),"correct Central same-map extra");
 const bad=clone(cfg);bad["lagnerbay/zone_settings.json"].SslValue.zoneDesc[2].props.Other={};
 let rejected=false;try{patchPlamer(bad)}catch(e){rejected=true}ok(rejected,"nonempty extra rejected");
 const drift=clone(cfg);drift["plamer.6/zone_settings.json"].SslValue.data.Plamer.mapDescs[0].zoneDesc[0].props.ZonePropertyGateway.extraZoneToPlaceTrucks="other";
 rejected=false;try{patchPlamer(drift)}catch(e){rejected=true}ok(rejected,"changed gateway rejected");
 const mirror=clone(cfg);mirror["lagnerbay/zone_settings.json"].SslValue.zoneDesc[0].props.ZonePropertyGateway=clone(reg[0].zoneDesc[0].props.ZonePropertyGateway);
 ok(patchPlamer(mirror).changes.length===4,"existing mirrored gateway kept in sync");
 return {passed,changes:a.changes,blocked:a.blocked,centralVariant:b.changes};
}

export {patchPlamer,selfTest,SPEC,HASHES};

async function cli(){
 const fs=await import("node:fs/promises");
 const path=await import("node:path");
 const crypto=await import("node:crypto");
 const args=process.argv.slice(2);
 if(args.length===1&&args[0]==="--self-test"){console.log(JSON.stringify(selfTest()));return}
 if(args.length!==2&&!(args.length===3&&args[2]==="--include-overlapping-central"))throw Error("usage: node plamer_gateway_candidate.mjs <port-experiment> <new-output-directory> [--include-overlapping-central]");
 const input=path.resolve(args[0]),output=path.resolve(args[1]);
 if(input===output)throw Error("Input/output collision");
 const cfg={},sha=b=>crypto.createHash("sha256").update(b).digest("hex");
 for(const [rel,h] of Object.entries(HASHES)){
  const f=path.join(input,rel),stat=await fs.lstat(f);
  if(!stat.isFile()||stat.isSymbolicLink()||stat.size>2*1024*1024)throw Error("Invalid input "+rel);
  const raw=await fs.readFile(f);if(sha(raw)!==h)throw Error("Input hash drift "+rel);
  cfg[rel]=JSON.parse(raw);
 }
 const r=patchPlamer(cfg,args[2]==="--include-overlapping-central");
 await fs.mkdir(output,{recursive:false});
 const files=[];
 for(const [rel,obj] of Object.entries(r.configs)){
  const f=path.join(output,rel),b=Buffer.from(JSON.stringify(obj,null,2)+"\n","utf8");
  await fs.mkdir(path.dirname(f),{recursive:true});await fs.writeFile(f,b,{flag:"wx"});
  if(sha(await fs.readFile(f))!==sha(b))throw Error("Output readback "+rel);
  files.push({relative:rel,bytes:b.length,sha256:sha(b)});
 }
 const receipt={schema:"plamer.gateway-candidate.v1",files,changes:r.changes,blocked:r.blocked,inverseExact:r.inverseExact,gameplayVerified:false,physicalClearanceVerified:false,installed:false};
 await fs.writeFile(path.join(output,"gateway-repair-receipt.json"),JSON.stringify(receipt,null,2)+"\n",{flag:"wx"});
 console.log(JSON.stringify(receipt));
}
if(typeof process!=="undefined"&&process.argv[1]&&import.meta.url===(await import("node:url")).pathToFileURL(process.argv[1]).href)await cli();
