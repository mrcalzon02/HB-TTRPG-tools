/** v0.37 — external ledger prefix anchors. Keep the anchor hash outside the ledger. */
import * as fs from 'node:fs';
import * as path from 'node:path';
import {createHash} from 'node:crypto';
import {pathToFileURL} from 'node:url';
import * as base from './msdb.mjs';
import {createStore} from './msdb-store.mjs';
import {createExtensionStore,enginePin} from './msdb-extension.mjs';
import {pin as searchPin} from './msdb-vector-resume.mjs';
import {createCoordinator} from './msdb-coordinator.mjs';
import {read,write} from './msdb-vector-checkpoint.mjs';
const HASH=/^[a-f0-9]{64}$/,json=JSON.stringify,digest=x=>createHash('sha256').update(json(x)).digest('hex');
function ok(v,m){if(!v)throw Error(m)}
function capture(coord,ep,sp){const s=coord.status();ok(s.events>=1&&s.events<=64,'initialized ledger required');const body={schema:'msdb.ledger-anchor@1',enginePin:ep,searchPin:sp,events:s.events,lastEvent:s.lastEvent,head:s.head,generation:s.generation};return {...body,anchorHash:digest(body)}}
function verify(root,coord,anchor,ep,sp,expected){const {anchorHash,...body}=anchor;ok(typeof expected==='string'&&HASH.test(expected)&&anchorHash===expected&&digest(body)===expected,'trusted anchor hash mismatch');ok(body.schema==='msdb.ledger-anchor@1'&&body.enginePin===ep&&body.searchPin===sp,'anchor fingerprint mismatch');ok(Number.isInteger(body.events)&&body.events>=1&&body.events<=64&&HASH.test(body.lastEvent)&&HASH.test(body.head),'anchor bounds');const s=coord.status();ok(s.events>=body.events,'ledger truncated below trusted anchor');let previous=null,head=null,generation=null;for(let i=0;i<body.events;i++){const e=read(path.join(root,'event-'+String(i).padStart(4,'0')+'.json')),{eventHash,...b}=e;ok(digest(b)===eventHash&&b.sequence===i&&b.previous===previous&&b.enginePin===ep&&b.searchPin===sp,'anchored prefix integrity mismatch');if(b.kind==='genesis'){head=b.state.stateHash;generation=b.state.generation}else if(b.kind==='accept'){head=b.nextHead;generation=b.result.state.generation}previous=eventHash}ok(previous===body.lastEvent&&head===body.head&&generation===body.generation,'anchored prefix changed');return {status:'verified',anchorHash,anchoredEvents:body.events,currentEvents:s.events,head:s.head,lastEvent:s.lastEvent}}
export {capture,verify};
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){try{const [cmd,root,refs,file,expected]=process.argv.slice(2),ep=enginePin(),sp=searchPin();ok(root&&refs&&file,'ledger, references and anchor file required');const coord=createCoordinator(root,createExtensionStore(refs,ep,createStore,base),ep,sp);let out;if(cmd==='--capture'){ok(path.resolve(path.dirname(file))!==path.resolve(root),'store anchor outside ledger');out=capture(coord,ep,sp);write(file,out)}else if(cmd==='--verify')out=verify(root,coord,read(file),ep,sp,expected);else throw Error('use --capture LEDGER REFERENCES ANCHOR or --verify LEDGER REFERENCES ANCHOR TRUSTED_HASH');console.log(JSON.stringify(out,null,2))}catch(e){console.error(e.message);process.exitCode=1}}
