/** Preserve all source files; prepare compressed compatible assets or verified R2 delivery. */
import fs from 'node:fs';import path from 'node:path';import{createHash}from'node:crypto';import{gzipSync}from'node:zlib';import{fileURLToPath}from'node:url';
import{originalRuntime}from'../../authoring/workbench/build-runtime.mjs';
import W from '../../dist/workbench-core.js';
import L from '../../dist/to-apply-core.js';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../..'),storage=JSON.parse(fs.readFileSync(path.join(root,'runtime/storage-mode.json'))),mode=storage.mode,entries={};
// New small document batches can ship with the exact Worker archive. Existing
// verified objects retain R2 delivery; no prepublication manifest bypass is needed.
const bundled=relative=>(storage.bundleFiles||[]).includes(relative)||(storage.bundlePrefixes||[]).some(prefix=>relative.startsWith(prefix));
const types={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.json':'application/json','.css':'text/css; charset=utf-8','.txt':'text/plain; charset=utf-8','.md':'text/markdown; charset=utf-8','.csv':'text/csv; charset=utf-8','.pdf':'application/pdf','.zip':'application/zip','.docx':'application/vnd.openxmlformats-officedocument.wordprocessingml.document','.ttf':'font/ttf','.svg':'image/svg+xml'};
fs.rmSync(path.join(root,'runtime/public'),{recursive:true,force:true});fs.mkdirSync(path.join(root,'runtime/public/__career_static'),{recursive:true});
let sourceBytes=0,bundledBytes=0,offloadBytes=0;const objects=new Map();
function walk(dir){for(const name of fs.readdirSync(dir)){const file=path.join(dir,name);if(fs.statSync(file).isDirectory())walk(file);else{const relative=path.relative(path.join(root,'dist'),file).split(path.sep).join('/'),bytes=fs.readFileSync(file),sha256=createHash('sha256').update(bytes).digest('hex'),ext=path.extname(file),offload=['.pdf','.zip','.docx'].includes(ext)&&!bundled(relative),gzip=['.html','.js','.json','.css','.txt','.md','.csv','.svg'].includes(ext)&&bytes.length>512,body=gzip?gzipSync(bytes,{level:9,mtime:0}):bytes,staticPath='/__career_static/'+sha256+(gzip?'.gz':''),entry={sha256,bytes:bytes.length,mime:types[ext]||'application/octet-stream',offload,gzip,encodedBytes:body.length,staticPath};entries['/'+relative]=entry;sourceBytes+=bytes.length;if(offload){offloadBytes+=bytes.length;objects.set(sha256,{sha256,bytes:bytes.length,path:relative});}if(mode!=='thin'||!offload){const target=path.join(root,'runtime/public',staticPath);fs.writeFileSync(target,body);bundledBytes+=body.length;}}}}
walk(path.join(root,'dist'));const manifest={schema:1,mode,entries,objects:[...objects.values()],stats:{files:Object.keys(entries).length,uniqueObjects:objects.size,sourceBytes,offloadBytes,bundledBytes}};
fs.writeFileSync(path.join(root,'runtime/generated/assets.json'),JSON.stringify(manifest)+'\n');
const {window:w}=originalRuntime(),jobs=L.withEmailActivity(W.rows(w.CAREER_DATA,w.CAREER_SCOPE),JSON.parse(fs.readFileSync(path.join(root,'dist/application-activity-data.js'),'utf8').replace(/^window.CAREER_APPLICATION_ACTIVITY = /,'').replace(/;\s*$/,''))).map(j=>({uid:j.uid,requisition:j.requisition||null,url:j.url||'',title:j.title,employer:j.employer}));fs.writeFileSync(path.join(root,'runtime/generated/identities.json'),JSON.stringify([...new Map(jobs.map(j=>[j.uid,j])).values()])+'\n');
const known=W.rows(w.CAREER_DATA,w.CAREER_SCOPE).map(j=>({uid:j.uid,url:j.url||'',application_url:j.application_url||'',urls:j.source_urls||[],title:j.title,employer:j.employer}));
known.push(...jobs);
for(const lead of w.CAREER_HUNT?.leads||[])known.push({uid:'lead:'+lead.key,url:lead.url,application_url:lead.employerUrl||'',title:lead.title,employer:lead.employer});
fs.writeFileSync(path.join(root,'runtime/generated/discovery-known.json'),JSON.stringify(known)+'\n');
console.log(JSON.stringify({mode,...manifest.stats}));
