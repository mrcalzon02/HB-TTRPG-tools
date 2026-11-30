/* Canonical iterative world detail engine. No network or state writes. */
(function(root){
const catalog={
  "bread": [
    "baker",
    [
      "flour",
      "water",
      "fuel"
    ],
    "Bread and other baked staples"
  ],
  "flour": [
    "miller",
    [
      "grain",
      "mill",
      "transport"
    ],
    "Ground grain"
  ],
  "grain": [
    "farmer",
    [
      "seed",
      "water",
      "farm-tools",
      "land"
    ],
    "Cereal crops"
  ],
  "seed": [
    "farmer or seed merchant",
    [],
    "Saved or traded seed"
  ],
  "water": [
    "water carrier or household",
    [
      "water-source",
      "container"
    ],
    "Usable water"
  ],
  "water-source": [
    "watershed or waterworks",
    [],
    "Accessible water source"
  ],
  "fuel": [
    "fuel supplier",
    [
      "wood"
    ],
    "Cooking and heating fuel; substitute other fuel by context"
  ],
  "wood": [
    "woodcutter",
    [
      "trees",
      "axe",
      "transport"
    ],
    "Harvested timber or firewood"
  ],
  "trees": [
    "woodland or managed forestry",
    [],
    "Standing timber"
  ],
  "axe": [
    "smith and haft maker",
    [
      "iron",
      "wood",
      "forge",
      "sharpening"
    ],
    "Woodcutting axe"
  ],
  "sharpening": [
    "tool maintainer",
    [
      "abrasive"
    ],
    "Edge maintenance"
  ],
  "abrasive": [
    "quarry worker or merchant",
    [],
    "Whetstone or abrasive"
  ],
  "iron": [
    "smelter",
    [
      "ore",
      "fuel",
      "furnace"
    ],
    "Worked iron stock; scrap/import can substitute"
  ],
  "ore": [
    "miner",
    [
      "mining-tools",
      "mineral-deposit",
      "transport"
    ],
    "Iron-bearing ore"
  ],
  "mineral-deposit": [
    "geological source",
    [],
    "Mineable deposit"
  ],
  "mining-tools": [
    "toolmaker",
    [
      "iron",
      "wood",
      "sharpening"
    ],
    "Mining implements"
  ],
  "furnace": [
    "furnace builder",
    [
      "stone",
      "clay",
      "fuel"
    ],
    "Smelting furnace"
  ],
  "forge": [
    "smith",
    [
      "fuel",
      "anvil",
      "bellows"
    ],
    "Smithing facility"
  ],
  "anvil": [
    "metalworker",
    [
      "iron"
    ],
    "Anvil"
  ],
  "bellows": [
    "bellows maker",
    [
      "leather",
      "wood"
    ],
    "Air supply for traditional forge"
  ],
  "nails": [
    "smith",
    [
      "iron",
      "forge"
    ],
    "Metal fasteners; pegs/lashing may substitute"
  ],
  "pegs": [
    "woodworker",
    [
      "wood",
      "sharpening"
    ],
    "Wooden fasteners"
  ],
  "stone": [
    "quarry worker",
    [
      "mining-tools",
      "transport"
    ],
    "Building stone"
  ],
  "clay": [
    "clay digger",
    [
      "transport"
    ],
    "Clay"
  ],
  "mortar": [
    "mason or mortar maker",
    [
      "sand",
      "lime",
      "water"
    ],
    "Mortar"
  ],
  "sand": [
    "sand collector",
    [],
    "Sand"
  ],
  "lime": [
    "lime burner",
    [
      "limestone",
      "fuel"
    ],
    "Lime binder"
  ],
  "limestone": [
    "quarry worker",
    [],
    "Limestone"
  ],
  "housing": [
    "builder or household",
    [
      "timber",
      "fasteners",
      "roofing"
    ],
    "Shelter; alternate construction permitted"
  ],
  "timber": [
    "sawyer or carpenter",
    [
      "wood",
      "saw"
    ],
    "Prepared construction timber"
  ],
  "saw": [
    "toolmaker",
    [
      "iron",
      "wood",
      "sharpening"
    ],
    "Saw"
  ],
  "fasteners": [
    "builder or supplier",
    [
      "nails"
    ],
    "Fasteners; alternative recipe may use pegs"
  ],
  "roofing": [
    "roofer",
    [
      "timber",
      "thatch"
    ],
    "Default thatched roof"
  ],
  "thatch": [
    "thatcher or farmer",
    [
      "grain"
    ],
    "Straw or other roofing vegetation"
  ],
  "container": [
    "potter or cooper",
    [
      "clay",
      "fuel"
    ],
    "Default fired vessel; other materials possible"
  ],
  "mill": [
    "millwright",
    [
      "timber",
      "stone",
      "fasteners"
    ],
    "Mill or equivalent grinding facility"
  ],
  "farm-tools": [
    "toolmaker",
    [
      "wood",
      "iron",
      "sharpening"
    ],
    "Farm implements"
  ],
  "land": [
    "landholder or customary steward",
    [],
    "Access to suitable land"
  ],
  "transport": [
    "carrier",
    [
      "route"
    ],
    "Movement of supplies"
  ],
  "route": [
    "road, river or sea access",
    [],
    "Usable transport route"
  ],
  "leather": [
    "tanner",
    [
      "hide",
      "water",
      "tannins"
    ],
    "Processed hide"
  ],
  "hide": [
    "herder, hunter or butcher",
    [
      "livestock"
    ],
    "Animal hide"
  ],
  "tannins": [
    "bark collector or supplier",
    [
      "trees"
    ],
    "Default vegetable tanning agents"
  ],
  "livestock": [
    "herder",
    [
      "fodder",
      "water",
      "land"
    ],
    "Domesticated animals"
  ],
  "fodder": [
    "farmer or herder",
    [
      "land",
      "water"
    ],
    "Animal feed"
  ],
  "wool": [
    "shepherd or wool merchant",
    [
      "sheep",
      "shears"
    ],
    "Raw fleece"
  ],
  "sheep": [
    "shepherd",
    [
      "fodder",
      "water",
      "land"
    ],
    "Sheep"
  ],
  "shears": [
    "smith",
    [
      "iron",
      "sharpening"
    ],
    "Shearing tools"
  ],
  "yarn": [
    "spinner",
    [
      "wool"
    ],
    "Default wool yarn; alternate fiber recipes supported"
  ],
  "flax": [
    "flax grower",
    [
      "seed",
      "land",
      "water"
    ],
    "Flax fiber crop"
  ],
  "linen-yarn": [
    "flax processor and spinner",
    [
      "flax",
      "water"
    ],
    "Prepared linen yarn"
  ],
  "cloth": [
    "weaver",
    [
      "yarn",
      "loom"
    ],
    "Default wool cloth"
  ],
  "linen": [
    "weaver",
    [
      "linen-yarn",
      "loom"
    ],
    "Linen cloth"
  ],
  "loom": [
    "loom builder",
    [
      "wood",
      "fasteners"
    ],
    "Weaving equipment"
  ],
  "clothing": [
    "tailor or household sewer",
    [
      "cloth",
      "thread",
      "needle"
    ],
    "Clothing; replace cloth by context"
  ],
  "thread": [
    "spinner",
    [
      "yarn"
    ],
    "Sewing thread"
  ],
  "needle": [
    "needle maker",
    [
      "iron"
    ],
    "Default metal needle; bone/wood substitutes possible"
  ],
  "boots": [
    "cobbler",
    [
      "leather",
      "thread",
      "needle"
    ],
    "Leather footwear"
  ],
  "arrow": [
    "fletcher",
    [
      "shaft",
      "fletching",
      "arrowhead",
      "binding"
    ],
    "Traditional arrow"
  ],
  "shaft": [
    "shaft maker",
    [
      "wood",
      "sharpening"
    ],
    "Arrow shaft"
  ],
  "fletching": [
    "feather supplier",
    [
      "feathers"
    ],
    "Arrow stabilization"
  ],
  "feathers": [
    "poultry keeper or bird hunter",
    [
      "poultry"
    ],
    "Default domestic feathers; wild birds may substitute"
  ],
  "poultry": [
    "poultry keeper",
    [
      "fodder",
      "water"
    ],
    "Domestic birds"
  ],
  "arrowhead": [
    "smith",
    [
      "iron",
      "forge"
    ],
    "Default metal point; stone/bone alternatives"
  ],
  "binding": [
    "cord maker",
    [
      "thread"
    ],
    "Binding or adhesive substitute"
  ],
  "meat": [
    "butcher or hunter",
    [
      "livestock"
    ],
    "Default domestic meat"
  ],
  "fish": [
    "fisher",
    [
      "water-source",
      "fishing-tools"
    ],
    "Fish catch"
  ],
  "fishing-tools": [
    "net maker or toolmaker",
    [
      "thread",
      "wood"
    ],
    "Fishing implements"
  ],
  "wages": [
    "employer, customer or authority",
    [],
    "Payment or reciprocal compensation"
  ],
  "health": [
    "healer or household",
    [
      "water",
      "food",
      "rest"
    ],
    "Basic health maintenance"
  ],
  "food": [
    "household or food supplier",
    [
      "bread"
    ],
    "Default grain-based staple; change recipe by culture"
  ],
  "rest": [
    "household",
    [
      "housing"
    ],
    "Rest and recovery"
  ],
  "waste": [
    "household or waste worker",
    [
      "sanitation"
    ],
    "Disposal and sanitation"
  ],
  "sanitation": [
    "household or civic authority",
    [
      "water-source",
      "land"
    ],
    "Waste handling"
  ],
  "security": [
    "household, watch or authority",
    [
      "wages",
      "equipment"
    ],
    "Protection and response"
  ],
  "equipment": [
    "equipment supplier",
    [
      "clothing",
      "boots"
    ],
    "Basic working equipment"
  ]
};
const occupations={
  "guard": {
    "work": "stand watch, patrol and hand over the post",
    "tools": [
      "equipment",
      "security"
    ],
    "contacts": [
      "supervisor or relieving watch",
      "food supplier",
      "equipment maintainer"
    ],
    "strain": "A missing replacement or delayed pay can make the next shift harder."
  },
  "woodcutter": {
    "work": "inspect the axe, cut and move timber",
    "tools": [
      "axe",
      "transport"
    ],
    "contacts": [
      "tool maintainer",
      "timber buyer",
      "carrier"
    ],
    "strain": "A damaged edge or inaccessible woodland can reduce the day's output."
  },
  "carpenter": {
    "work": "measure, cut, join and repair timber",
    "tools": [
      "timber",
      "saw",
      "fasteners"
    ],
    "contacts": [
      "sawyer",
      "toolmaker",
      "customer"
    ],
    "strain": "Missing fasteners or sound timber can delay jobs."
  },
  "smith": {
    "work": "prepare the forge, work stock and repair tools",
    "tools": [
      "forge",
      "iron",
      "fuel"
    ],
    "contacts": [
      "metal supplier",
      "fuel supplier",
      "customers"
    ],
    "strain": "Fuel or stock shortages may leave repairs waiting."
  },
  "miner": {
    "work": "inspect implements and extract or sort ore",
    "tools": [
      "mining-tools",
      "transport"
    ],
    "contacts": [
      "carrier",
      "smelter",
      "mine steward"
    ],
    "strain": "Unsafe access or broken tools can halt extraction."
  },
  "tanner": {
    "work": "sort hides, prepare tanning materials and tend batches",
    "tools": [
      "hide",
      "water",
      "tannins"
    ],
    "contacts": [
      "hide supplier",
      "water source steward",
      "cobbler"
    ],
    "strain": "Scarce water or spoiled hides can interrupt processing."
  },
  "weaver": {
    "work": "prepare yarn, tend the loom and weave cloth",
    "tools": [
      "yarn",
      "loom"
    ],
    "contacts": [
      "spinner",
      "tailor",
      "cloth merchant"
    ],
    "strain": "A broken loom or delayed fiber supply can stop work."
  },
  "tailor": {
    "work": "measure, cut, stitch and mend garments",
    "tools": [
      "cloth",
      "thread",
      "needle"
    ],
    "contacts": [
      "weaver",
      "customer",
      "needle supplier"
    ],
    "strain": "Thread and cloth quality constrain repairs."
  },
  "fletcher": {
    "work": "prepare shafts, fit fletching and attach points",
    "tools": [
      "shaft",
      "fletching",
      "arrowhead",
      "binding"
    ],
    "contacts": [
      "woodworker",
      "feather supplier",
      "point maker"
    ],
    "strain": "A missing component can leave arrows unfinished."
  },
  "farmer": {
    "work": "tend crops, maintain implements and plan harvest or storage",
    "tools": [
      "land",
      "seed",
      "farm-tools",
      "water"
    ],
    "contacts": [
      "miller",
      "household",
      "tool maintainer"
    ],
    "strain": "Season and water availability govern field work."
  },
  "fisher": {
    "work": "check gear, fish when conditions permit and handle the catch",
    "tools": [
      "fishing-tools",
      "water-source",
      "transport"
    ],
    "contacts": [
      "gear maker",
      "buyer",
      "household"
    ],
    "strain": "Bad weather or damaged gear may prevent a trip."
  },
  "baker": {
    "work": "prepare dough, manage heat and bake or distribute bread",
    "tools": [
      "flour",
      "fuel",
      "water"
    ],
    "contacts": [
      "miller",
      "fuel supplier",
      "customer"
    ],
    "strain": "Fuel or flour shortages can limit baking."
  },
  "resident": {
    "work": "manage household needs and stated obligations",
    "tools": [],
    "contacts": [
      "household member or neighbor",
      "food supplier"
    ],
    "strain": "Work, care and access to necessities can compete for time."
  }
};
const core=(function engine(C,O){
 "use strict";
 const own=(o,k)=>Object.prototype.hasOwnProperty.call(o,k);
 const obj=x=>x&&typeof x==="object"&&!Array.isArray(x)?x:{};
 const str=(x,n=240)=>typeof x==="string"?x.trim().slice(0,n):"";
 const arr=(x,n=64)=>Array.isArray(x)?x.slice(0,n):[];
 const keys=x=>arr(x).map(v=>str(v,80)).filter(Boolean);
 const num=(v,d,min,max)=>Number.isInteger(v)?Math.max(min,Math.min(max,v)):d;
 const uniq=x=>[...new Set(x)];
 const validId=x=>typeof x==="string"&&/^[a-zA-Z0-9][a-zA-Z0-9_.:-]{0,79}$/.test(x)&&!["__proto__","constructor","prototype"].includes(x);
 const ids=x=>uniq(keys(x).filter(validId));
 function ctx(input){
   const c=obj(input.context), s=obj(c.settlement), p=obj(c.person), o=obj(c.observer);
   return {c,s,p,o,recipes:obj(c.recipes),sources:obj(c.sources),shortages:ids(c.shortages)};
 }
 function recipe(id,c){
   if(own(c.recipes,id)){const r=obj(c.recipes[id]);return {role:str(r.role)||"unspecified provider",needs:ids(r.needs),label:str(r.label)||id,origin:"context-recipe"};}
   if(own(C,id)){const [role,needs,label]=C[id];return {role,needs,label,origin:"default-hypothesis"};}
   return {role:"unknown",needs:[],label:id,origin:"unknown"};
 }
 function source(id,c){
   const s=own(c.sources,id)?obj(c.sources[id]):{};
   const status=["local","imported","household","unavailable","unknown"].includes(s.status)?s.status:"unknown";
   return {status, ...(str(s.provider)?{provider:str(s.provider)}:{}),...(str(s.location)?{location:str(s.location)}:{}),...(str(s.ref)?{ref:str(s.ref)}:{})};
 }
 function dependency(input={}){
   input=obj(input);const c=ctx(input), roots=ids(input.roots);
   const maxDepth=num(input.maxDepth,2,0,8), maxNodes=num(input.maxNodes,18,1,100);
   const q=roots.map(id=>({id,depth:0})), seen=new Set(), nodes=[], edges=[], frontier=[];
   while(q.length){
     const {id,depth}=q.shift();if(seen.has(id))continue;
     if(nodes.length>=maxNodes){frontier.push(id);continue;}
     seen.add(id);const r=recipe(id,c), s=source(id,c);
     const unavailable=c.shortages.includes(id)||s.status==="unavailable";
     nodes.push({id,role:r.role,label:r.label,origin:r.origin,source:s,unavailable});
     // A supplied import is a boundary unless external tracing was requested.
     if(s.status==="imported"&&!input.traceImports)continue;
     for(const need of r.needs){
       edges.push([id,need]);
       if(depth<maxDepth)q.push({id:need,depth:depth+1});else if(!seen.has(need))frontier.push(need);
     }
   }
   const pending=uniq(frontier.filter(id=>!seen.has(id)));
   return {version:"1.0.0",roots,nodes,edges,frontier:pending,truncated:pending.length>0,
     scope:"Dependency hypotheses, not proof of local providers or production capacity. Cycles are shared maintenance dependencies, not infinite requirements."};
 }
 function facts(input){
   const c=ctx(input), observer=c.o, audience=input.audience==="narrator"?"narrator":"resident", personId=str(c.p.id,80), observerId=str(observer.id,80)||personId;
   return arr(c.c.facts,100).map(f=>obj(f)).filter(f=>validId(f.id)&&str(f.text,500)).filter(f=>{
     if(audience==="narrator")return true;
     return f.visibility==="public"||f.visibility==="observed"&&arr(f.observedBy).includes(observerId)||f.visibility==="known"&&arr(f.knownBy).includes(observerId);
   }).map(f=>({id:f.id,text:str(f.text,500),status:["canon","observed","inferred","proposed","rumor"].includes(f.status)?f.status:"unspecified",tags:keys(f.tags),salience:num(f.salience,1,0,4),...(str(f.ref)?{ref:str(f.ref)}:{})}));
 }
 function compactText(lines,max){
   let text="", omitted=0;
   for(const line of lines){const s=(text?" ":"")+line;if(text.length+s.length<=max)text+=s;else omitted++;}
   return {text,omitted};
 }
 function describe(input={}){
   input=obj(input);const c=ctx(input), level=num(input.level,1,0,4), maxChars=num(input.maxChars,400,0,8000), focus=keys(input.focus), all=facts(input);
   const ranked=all.map((f,i)=>({f,i,score:f.salience+5*f.tags.filter(t=>focus.includes(t)).length+8*(focus.includes(f.id)?1:0)})).sort((a,b)=>b.score-a.score||a.i-b.i);
   const selected=ranked.filter(({f})=>focus.includes(f.id)||f.tags.some(t=>focus.includes(t))||f.salience>=Math.max(0,3-level)).slice(0,[1,3,6,12,24][level]).map(x=>x.f);
   const subject=str(input.subject)||str(c.p.name)||str(c.s.name)||"Subject";
   const shown=compactText([subject+".",...selected.map(f=>f.status==="canon"||f.status==="observed"?f.text:"["+f.status+"] "+f.text)],maxChars);
   const visibleIds=new Set(selected.map(f=>f.id));
   return {version:"1.0.0",subject,level,...shown,facts:selected,hooks:ranked.filter(x=>!visibleIds.has(x.f.id)).slice(0,24).map(x=>({id:x.f.id,tags:x.f.tags})),unspecified:selected.length===0, budget:{unit:"UTF-16 code units, not model tokens",maxChars}};
 }
 function expand(input={}){
   input=obj(input);
   if(input.kind==="dependency")return dependency({...input,roots:ids(input.roots||[input.hook])});
   if(input.kind==="fact"&&validId(input.hook))return describe({...input,focus:uniq([input.hook,...keys(input.focus)]),level:num(input.level,2,0,4)});
   throw Error("expand requires kind=dependency or kind=fact with a stable hook");
 }
 function dayInLife(input={}){
   input=obj(input);const c=ctx(input), p=c.p,s=c.s,role=str(p.occupation,80).toLowerCase()||"resident";
   const r=own(O,role)?O[role]:O.resident;
   const roots=uniq(["food","water","housing","clothing","health","waste","wages",...r.tools,...ids(p.needs)]);
   const level=num(input.level,1,0,4),maxChars=num(input.maxChars,800,0,8000);
   const label=str(p.name)||"Resident", settlement=str(s.name)||"unspecified settlement", type=["homestead","hamlet","village","town","city"].includes(s.type)?s.type:"unspecified";
   const profile={name:label,occupation:role,settlement,type,season:str(s.season)||"unknown",weather:str(s.weather)||"unknown",wealth:str(p.wealth)||"unknown",technology:str(s.technology)||"unknown"};
   // No invented family, wage, schedule hours, specific shops, or private belief.
   const schedule=[["start","Obtain food and water; prepare for obligations."],["work",r.work+"."],["upkeep","Maintain clothing, shelter and working equipment."],["relationships","Attend to known household or social obligations, if any."],["end","Arrange rest and preparation for the next day."]];
   const guards={grub:["food","water"],upkeep:uniq(["health","clothing",...r.tools]),accommodation:["housing"],relationships:r.contacts,downtime:["rest"],shifts:["wages",...(role==="guard"?["relief and supervision"]:[])]};
   const geographical=type==="homestead"||type==="hamlet"?"Specialist services may be shared, itinerant, imported or performed by the household.":type==="village"?"Some specialists may be local; verify which services require travel.":type==="town"||type==="city"?"Several occupational roles may be distinct; verify supply districts and upstream imports.":"Provider geography is not established.";
   const d=dependency({...input,roots,maxDepth:num(input.maxDepth,1,0,8),maxNodes:num(input.maxNodes,20,1,100)});
   const pressures=[r.strain,geographical,...(profile.weather==="unknown"?[]:["Assess travel, work exposure and shelter against supplied weather: "+profile.weather+"."]),...d.nodes.filter(n=>n.unavailable).map(n=>"Possible interruption: "+n.id+".")];
   const visible=describe({...input,subject:label,level,maxChars:Math.floor(maxChars/3)});
   const output=compactText(["Proposed routine for "+label+", "+role+".",...schedule.slice(0,level===0?2:5).map(x=>x[1]),...(level>=2?pressures:[]),...(visible.facts.length? [visible.text]:[])],maxChars);
   return {version:"1.0.0",status:"proposed-routine",profile,...output,schedule,guards,contacts:r.contacts,pressures,knownFacts:visible.facts,dependencyRoots:roots,dependencies:d,hooks:[...r.tools.map(id=>({kind:"dependency",id})),...visible.hooks.map(h=>({kind:"fact",...h}))],perspective:"Narrator planning output; not an assertion of the resident's private beliefs or testimony."};
 }
 function consequences(input={}){
   input=obj(input);const c=ctx(input), failed=ids(input.failed), roots=ids(input.roots);
   const d=dependency({...input,roots,maxDepth:num(input.maxDepth,5,0,8),maxNodes:num(input.maxNodes,64,1,100)});
   const affected=new Set(failed);for(const n of d.nodes)if(n.unavailable)affected.add(n.id);
   const initial=new Set(affected), links=[];
   let changed=true;while(changed){changed=false;for(const [consumer,need] of d.edges){if(affected.has(need)&&!affected.has(consumer)){affected.add(consumer);links.push([need,consumer]);changed=true;}}}
   return {version:"1.0.0",failed:[...initial],potentiallyAffected:roots.filter(x=>affected.has(x)),propagated:[...affected].filter(x=>!initial.has(x)),links,frontier:d.frontier,completeWithinGraph:!d.truncated,qualification:"Conditional exposure only. Inventories, substitutes, existing equipment, imports, reserves and recovery time determine actual impact; no automatic economic or canon changes."};
 }
 function selfTest(){
   function check(ok,label){if(!ok)throw Error(label);return label;}
   const passed=[];
   const a=dependency({roots:["axe"],maxDepth:8,maxNodes:100});
   passed.push(check(a.nodes.some(n=>n.id==="ore")&&a.nodes.some(n=>n.id==="sharpening"),"axe traces ore and maintenance"));
   passed.push(check(new Set(a.nodes.map(n=>n.id)).size===a.nodes.length,"cycles deduplicated"));
   const b=dependency({roots:["arrow"],maxNodes:1});
   passed.push(check(b.nodes.length===1&&b.frontier.includes("fletching"),"bounded frontier"));
   const c=dependency({roots:["axe"],context:{sources:{axe:{status:"imported"}}}});
   passed.push(check(c.nodes.length===1,"import boundary"));
   const x=describe({subject:"Door",maxChars:120,level:4,context:{facts:[{id:"hinge",text:"Iron hinge.",visibility:"public",status:"canon"},{id:"secret",text:"Hidden key.",visibility:"narrator",status:"canon"}]}});
   passed.push(check(x.text.includes("Iron hinge")&&!JSON.stringify(x).includes("Hidden key"),"audience filter"));
   passed.push(check(x.text.length<=120,"character limit"));
   const d=dayInLife({context:{person:{occupation:"fletcher"},settlement:{type:"hamlet"}}});
   passed.push(check(d.status==="proposed-routine"&&d.dependencyRoots.includes("fletching")&&d.pressures.some(t=>t.includes("itinerant")),"resident context and fletcher"));
   const e=consequences({roots:["arrow"],failed:["feathers"],maxDepth:8,maxNodes:100});
   passed.push(check(e.potentiallyAffected.includes("arrow"),"reverse exposure"));
   const f=dependency({roots:["fasteners"],context:{recipes:{fasteners:{role:"carpenter",needs:["pegs"]}}},maxDepth:2});
   passed.push(check(f.nodes.some(n=>n.id==="pegs")&&!f.nodes.some(n=>n.id==="nails"),"context overrides defaults"));
   passed.push(check(JSON.stringify(a)===JSON.stringify(dependency({roots:["axe"],maxDepth:8,maxNodes:100})),"deterministic"));
   return {passed:passed.length,checks:passed};
 }
 return Object.freeze({describe,expand,dayInLife,dependencies:dependency,consequences,selfTest});
})(catalog,occupations);
const api=(function wrap(core){
 const ops=["describe","expand","dayInLife","dependencies","consequences"];
 function run(name,i){
   i=i&&typeof i==="object"?i:{};
   const r=core[name](i);
   if(name==="dayInLife"&&i.interview===true){
     const job=r.profile.occupation,work=r.schedule.find(x=>x[0]==="work")[1];
     r.testimony="Proposed resident voice: I begin by seeing to food and water. My work is to "+work+" I maintain my equipment and try to leave time to rest.";
     r.nationalGuards={geography:[r.profile.type,r.profile.weather],utility:[job,...r.dependencyRoots],authority:["Verify who controls pay, access, land and trade."],resources:r.dependencyRoots,danger:r.pressures,society:r.contacts};
   }
   if(i.format!=="compact")return r;
   const g=r.dependencies||(r.nodes&&r.edges?r:null),o={v:r.version,op:name};
   if(r.status)o.status=r.status;if(r.text)o.text=r.text;if(r.testimony)o.testimony=r.testimony;
   if(r.facts||r.knownFacts)o.facts=(r.facts||r.knownFacts).map(x=>[x.id,x.status,x.text]);
   if(r.hooks)o.hooks=r.hooks.map(h=>[h.kind||"fact",h.id]);
   if(g){o.roots=g.roots;o.nodes=g.nodes.map(n=>[n.id,n.role,n.source.status,n.unavailable?1:0]);o.edges=g.edges;o.frontier=g.frontier;}
   if(r.potentiallyAffected)o.affected=r.potentiallyAffected;if(r.propagated)o.propagated=r.propagated;
   if(r.pressures)o.pressures=r.pressures;if(r.nationalGuards)o.nationalGuards=r.nationalGuards;
   const budget=Number.isInteger(i.maxResponseChars)?Math.min(20000,Math.max(160,i.maxResponseChars)):1800;
   if(JSON.stringify(o).length<=budget)return o;
   const omitted=[];
   for(const k of ["pressures","nationalGuards","text","testimony","facts","edges","nodes","propagated","affected","hooks","frontier","roots"]){
     if(!Object.prototype.hasOwnProperty.call(o,k))continue;
     delete o[k];omitted.push(k);o.omitted=omitted;o.retry="Narrow roots/focus or increase maxResponseChars.";
     if(JSON.stringify(o).length<=budget)return o;
   }
   return {v:r.version,op:name,status:"budget-too-small",retry:"Narrow request."};
 }
 const a=Object.fromEntries(ops.map(name=>[name,i=>run(name,i)]));
 a.selfTest=()=>{const r=core.selfTest();const x=a.dependencies({roots:["arrow"],format:"compact",maxResponseChars:240,maxDepth:8});if(JSON.stringify(x).length>240)throw Error("compact budget");r.checks.push("serialized compact budget");const y=a.dayInLife({interview:true,context:{person:{occupation:"fletcher"}}});if(!y.testimony.startsWith("Proposed resident voice:")||!y.nationalGuards.geography)throw Error("interview framing");r.checks.push("resident interview and national GUARDS");return {passed:r.checks.length,checks:r.checks};};
 return Object.freeze(a);
})(core);
root.generator=root.generator||{};
root.generator.world_detail=api;
if(typeof module==='object'&&module.exports)module.exports=api;
})(typeof globalThis!=='undefined'?globalThis:this);
