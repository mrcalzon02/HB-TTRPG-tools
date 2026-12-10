import { spawnSync } from "node:child_process";
import { performance } from "node:perf_hooks";
import { fileURLToPath } from "node:url";
const root=fileURLToPath(new URL("../",import.meta.url));
const suites=["core","transforms","constraints","geometry","succession","integration","kernel","spline-research","inverse-n01","inverse-center","inverse-n02","inverse-n03","inverse-n04","inverse-n05","inverse-n06","inverse-n06b","inverse-n06c","inverse-n06d","inverse-n06e","inverse-n06f","inverse-n07","inverse-n07b","inverse-n07c","inverse-n07d","inverse-n07e","inverse-n07f","inverse-n07g","inverse-n07h","inverse-n08","inverse-n08b","inverse-n08c","inverse-n08d","inverse-n08e","inverse-n08f","inverse-n08g","inverse-n09","inverse-n09b","inverse-n09c","inverse-n09d","inverse-n09e","inverse-n09f","inverse-n09g","inverse-n09h","inverse-n09i","inverse-n09j","inverse-n09k","inverse-n09l","inverse-n09m","inverse-n09n","inverse-n09o","particle-p01","particle-p02a","particle-p02b","particle-p02c","particle-p02d","particle-p02e","particle-p02f","particle-p02g","particle-p03a","particle-p03b","particle-p03c","particle-p03d","particle-p03e","particle-p03f"],results=[];
for(const name of suites){
 const start=performance.now();
 const r=spawnSync(process.execPath,["--input-type=module","-e",`await import("./tests/q-plane-${name}.test.mjs"); console.log(JSON.stringify({peakRssKiB:process.resourceUsage().maxRSS,heapUsedBytes:process.memoryUsage().heapUsed}));`],{cwd:root,encoding:"utf8",timeout:120000,maxBuffer:4*1024*1024});
 if(r.error||r.status!==0){console.error(r.error??r.stderr);process.exit(1)}
 const lines=r.stdout.trimEnd().split("\n"),metrics=JSON.parse(lines.pop()),report=JSON.parse(lines.join("\n"));
 if(!Number.isSafeInteger(report.assertions)||report.assertions<1)throw Error("Missing test count: "+name);
 results.push({name,assertions:report.assertions,elapsedMs:Math.round(performance.now()-start),...metrics});
}
console.log(JSON.stringify({node:process.version,platform:process.platform,arch:process.arch,totalAssertions:results.reduce((a,r)=>a+r.assertions,0),results},null,2));
