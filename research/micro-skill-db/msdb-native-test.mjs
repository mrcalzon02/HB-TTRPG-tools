import assert from 'node:assert/strict';
import {spawnSync} from 'node:child_process';
import {createHash} from 'node:crypto';
import * as fs from 'node:fs';
import * as path from 'node:path';
import {tmpdir} from 'node:os';
import {fileURLToPath} from 'node:url';

const dir = fs.mkdtempSync(path.join(tmpdir(), 'msdb-native-'));
const source = path.join(dir, 'source'), worker = path.join(dir, 'worker');
const bundle = path.join(dir, 'transfer.json'), again = path.join(dir, 'again.json');
const digest = bytes => createHash('sha256').update(bytes).digest('hex');
let checks = 0, processes = 0;
function eq(a, b) { assert.deepEqual(a, b); checks++; }
function cli(module, args, failure) {
  const file = fileURLToPath(new URL(module, import.meta.url));
  const r = spawnSync(process.execPath, [file, ...args], {encoding:'utf8', timeout:120000, maxBuffer:8*1024*1024});
  processes++;
  if (r.error) throw r.error;
  assert.equal(r.signal, null);
  if (failure) { eq(r.status, 1); assert.match(r.stderr, failure); checks++; return; }
  assert.equal(r.status, 0, r.stderr || r.stdout);
  checks++;
  return JSON.parse(r.stdout);
}
const compose = (...args) => cli('msdb-compose.mjs', args);
const transfer = (...args) => cli('msdb-bundle.mjs', args);
const p = {type:'integer',shape:[],encoding:'scalar',min:-3,max:3};
function graphFile(name, graph) { const f=path.join(dir,name+'.json'); fs.writeFileSync(f,JSON.stringify(graph)); return f; }
try {
  const integrated = compose('--selftest');
  eq(integrated.research.total,41839);
  eq(integrated.storage.checks,22);
  eq(integrated.composition.checks,1350);
  const portable = transfer('--selftest');
  eq(portable.checks,366);
  const g = graphFile('leaf',{inputs:[p,p],nodes:[{id:'p',skill:'math.mul@1',args:['in:0','in:1']}],output:'node:p'});
  const leaf=compose('--save',source,'macro.native_product@1',g);
  const c=graphFile('top',{inputs:[p,p,p],nodes:[{id:'p',skill:leaf.id,hash:leaf.hash,args:['in:0','in:1']},{id:'s',skill:'math.add@1',args:['node:p','in:2']}],output:'node:s'});
  const top=compose('--compose',source,'macro.native_sum@1',c);
  const exported=transfer('--export',source,top.id,bundle);
  const original=fs.readFileSync(bundle), parsed=JSON.parse(original);
  const {bundleHash,...body}=parsed;
  eq(bundleHash,digest(JSON.stringify(body)));
  eq(exported.bundleHash,bundleHash);
  eq(parsed.records.map(r=>r.id),[leaf.id,top.id]);
  const plan=transfer('--preflight',worker,bundle);
  eq(plan.actions.map(a=>a.action),['publish','publish']);
  eq(compose('--audit',worker).items.length,0);
  eq(transfer('--import',worker,bundle).completed.length,2);
  for(const record of parsed.records) {
    const raw=fs.readFileSync(path.join(worker,'objects',record.hash+'.json'));
    eq(digest(raw),record.hash);
    eq(raw,fs.readFileSync(path.join(source,'objects',record.hash+'.json')));
    eq(fs.readFileSync(path.join(worker,'refs',record.id+'.ref'),'utf8'),record.hash);
  }
  for(const args of [[0,0,0],[-3,3,2],[3,3,3],[2,-2,-3],[-3,-3,-3]]) {
    const expected=args[0]*args[1]+args[2];
    eq(compose('--run',source,top.id,JSON.stringify(args)).result,expected);
    eq(compose('--run',worker,top.id,JSON.stringify(args)).result,expected);
  }
  eq(transfer('--import',worker,bundle).actions.map(a=>a.action),['reuse','reuse']);
  transfer('--export',worker,top.id,again);
  eq(fs.readFileSync(again),original);
  cli('msdb-bundle.mjs',['--export',source,top.id,bundle],/EEXIST/);
  eq(fs.readFileSync(bundle),original);
  const bad=path.join(dir,'tampered.json');
  parsed.records[0].record.output.max=999;
  fs.writeFileSync(bad,JSON.stringify(parsed));
  cli('msdb-bundle.mjs',['--import',worker,bad],/bundle hash/);
  eq(compose('--audit',worker).errors.length,0);
  eq(compose('--audit',worker).items.length,2);
  console.log(JSON.stringify({status:'passed',node:process.version,platform:process.platform,checks,processes,integrated,portable,bundleHash},null,2));
} finally { fs.rmSync(dir,{recursive:true,force:true}); }
