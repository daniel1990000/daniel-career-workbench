/** Optional offline profiler. Never use this instrumentation for timing comparisons. */
import fs from 'node:fs';
import {performance} from 'node:perf_hooks';
const start=performance.now(), counts={read:{calls:0,bytes:0,ms:0},write:{calls:0,bytes:0,ms:0},checkpointWrite:{calls:0,bytes:0,ms:0},stringify:{calls:0,bytes:0,ms:0},checkpointSerialize:{calls:0,bytes:0,ms:0},parse:{calls:0,bytes:0,ms:0}};
const bytes=x=>typeof x==='string'?Buffer.byteLength(x):x?.byteLength||0;
function count(key,ms,n){counts[key].calls++;counts[key].ms+=ms;counts[key].bytes+=n;}
const read=fs.readFileSync,write=fs.writeFileSync,stringify=JSON.stringify,parse=JSON.parse;
fs.readFileSync=function(...args){const t=performance.now(),out=read.apply(this,args);count('read',performance.now()-t,bytes(out));return out;};
fs.writeFileSync=function(file,data,...args){const t=performance.now(),out=write.call(this,file,data,...args),ms=performance.now()-t;count('write',ms,bytes(data));if(String(file).includes('checkpoint'))count('checkpointWrite',ms,bytes(data));return out;};
JSON.stringify=function(value,...args){const t=performance.now(),out=stringify(value,...args),ms=performance.now()-t;count('stringify',ms,bytes(out));if(value?.binding&&value?.checks)count('checkpointSerialize',ms,bytes(out));return out;};
JSON.parse=function(value,...args){const t=performance.now(),out=parse(value,...args);count('parse',performance.now()-t,bytes(value));return out;};
globalThis.careerPhase=(name)=>{const now=performance.now();phases.push({name,atMs:now-start});};
const phases=[];
process.on('exit',()=>{if(process.env.CAREER_PROFILE_OUT)write(process.env.CAREER_PROFILE_OUT,stringify({elapsedMs:performance.now()-start,counts,phases,limits:'Instrumented retained-input diagnostic. Categories overlap; do not add them or compare these timings with uninstrumented trials.'},null,2)+'\n');});
