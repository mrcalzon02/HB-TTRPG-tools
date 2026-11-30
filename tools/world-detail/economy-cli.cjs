#!/usr/bin/env node
"use strict";
const e=require("../../world-economy-engine.js");
(async()=>{const chunks=[];let n=0;for await(const b of process.stdin){n+=b.length;if(n>65536)throw Error("input exceeds 65536 bytes");chunks.push(b);}const i=JSON.parse(new TextDecoder("utf-8",{fatal:true}).decode(Buffer.concat(chunks)));const out=JSON.stringify(e.analyze(i));if(Buffer.byteLength(out)>65536)throw Error("result exceeds 65536 bytes; narrow selection or use compact mode");process.stdout.write(out+"\n");})().catch(e=>{process.stderr.write(e.message+"\n");process.exitCode=2;});
