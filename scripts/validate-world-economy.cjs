const e=require("../world-economy-engine.js");
console.log(JSON.stringify(e.selfTest(),null,2));
const a=e.analyze(require("../tools/world-detail/examples/village-300.json")),b=e.analyze(require("../tools/world-detail/examples/village-300-disrupted.json"));
if(!(b.issues.length>a.issues.length))throw Error("fixtures must expose disruption");
console.log(JSON.stringify({baseline:a.issues,disrupted:b.issues},null,2));
