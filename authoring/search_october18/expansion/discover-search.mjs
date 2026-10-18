import fs from 'node:fs';
import path from 'node:path';
import { createHash } from 'node:crypto';
import { makeHttpCtx } from '../../career-ops/vendor/providers/_http.mjs';
const root='authoring/search_october18/expansion/search';
const queries=[
 'Toronto environmental analyst jobs climate careers October 2026',
 'Toronto sustainability coordinator jobs careers October 2026',
 'Toronto GIS analyst geospatial jobs careers October 2026',
 'Ontario climate policy research analyst jobs careers October 2026',
 'Toronto environmental policy research jobs October 2026',
 'Canada remote climate research analyst jobs Ontario eligible October 2026',
 'Toronto environmental nonprofit careers analyst coordinator 2026',
 'site:myworkdayjobs.com Toronto environmental sustainability analyst',
 'site:myworkdayjobs.com Ontario environmental analyst climate GIS jobs',
 'site:myworkdayjobs.com Toronto research analyst policy jobs Canada',
 'Toronto university research coordinator climate environment jobs 2026',
 'Ontario conservation authority career environmental planner analyst jobs 2026'
];
const ctx=makeHttpCtx();let next=0;const out=[];
async function worker(){while(true){const i=next++;if(i>=queries.length)return;const q=queries[i],url='https://www.google.com/search?q='+encodeURIComponent(q)+'&num=100';try{const response=await ctx.fetchResponse(url,{timeoutMs:20000,headers:{'accept-language':'en-CA,en;q=0.9'}});const body=await response.text();const file=`${String(i+1).padStart(2,'0')}.html`;fs.writeFileSync(path.join(root,file),body);out.push({query:q,url,capturedAt:new Date().toISOString(),httpStatus:response.status,bytes:Buffer.byteLength(body),sha256:createHash('sha256').update(body).digest('hex'),file});}catch(e){out.push({query:q,url,capturedAt:new Date().toISOString(),error:String(e.message),status:e.status||null});}}}
await Promise.all(Array.from({length:4},worker));out.sort((a,b)=>queries.indexOf(a.query)-queries.indexOf(b.query));fs.writeFileSync(path.join(root,'manifest.json'),JSON.stringify(out,null,2));console.log(JSON.stringify(out.map(({query,httpStatus,bytes,sha256,error})=>({query,httpStatus,bytes,sha256,error})),null,2));
