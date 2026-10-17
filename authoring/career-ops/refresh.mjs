import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createHash } from 'node:crypto';
import { readDashboard, urls, duplicateGroups, discover, reconcile, annotateScreening, identity } from './core.mjs';
import { resolveAtsApi, checkLivenessViaApi } from './vendor/liveness-api.mjs';
import greenhouse from './vendor/providers/greenhouse.mjs';
import lever from './vendor/providers/lever.mjs';
import jobbankca from './vendor/providers/jobbankca.mjs';
import workday from './vendor/providers/workday.mjs';
import smartrecruiters from './vendor/providers/smartrecruiters.mjs';
import bamboohr from './vendor/providers/bamboohr.mjs';
import ashby from './vendor/providers/ashby.mjs';
import icims from './vendor/providers/icims.mjs';
import successfactors from './vendor/providers/successfactors.mjs';
import teamtailor from './vendor/providers/teamtailor.mjs';
import {writeReview} from './review.mjs';
async function syncDailyRuntime(root){if(fs.existsSync(path.join(root,'dist/workbench-data.js'))){const {writeRuntime}=await import('../workbench/build-runtime.mjs');writeRuntime(root);}}
import {hash,atomicJSON,openCheckpoint,acquireLock,settledBatch} from './checkpoint.mjs';
import {fetchJson as upstreamJson, fetchText as upstreamText} from './vendor/providers/_http.mjs';

async function main(){
const here = path.dirname(fileURLToPath(import.meta.url)), root = path.resolve(here, '../..'), dist = path.join(root, 'dist');
const release=acquireLock(here);
try{
const cfgIndex=process.argv.indexOf('--board-config');
const config = JSON.parse(fs.readFileSync(cfgIndex>=0?process.argv[cfgIndex+1]:path.join(here, 'config.json')));
const { rows, audit } = readDashboard(dist);
const resumeIndex=process.argv.indexOf('--resume');
const resuming=resumeIndex>=0;
const stamp = new Date().toISOString();
const runDir = resuming ? path.resolve(process.argv[resumeIndex+1]) : path.join(here, 'runs', stamp.replace(/[:.]/g, '-'));
if(!runDir.startsWith(path.join(here,'runs')+path.sep))throw Error('Resume path must be a career-ops/runs subdirectory.');
fs.mkdirSync(runDir, { recursive: true });
const cacheIndex = process.argv.indexOf('--scan-cache');
const cacheFile = cacheIndex >= 0 ? process.argv[cacheIndex + 1] : null;
const cacheBytes=cacheFile?fs.readFileSync(cacheFile):null;
const checkpoint=openCheckpoint(runDir,{config:hash(config),dashboard:hash({rows,audit}),collector:hash([fs.readFileSync(fileURLToPath(import.meta.url),'utf8'),fs.readFileSync(path.join(here,'core.mjs'),'utf8'),fs.readFileSync(path.join(here,'checkpoint.mjs'),'utf8'),fs.readFileSync(path.join(here,'upstream.json'),'utf8')]),capture:cacheBytes?hash(cacheBytes):null,discoveryOnly:process.argv.includes('--discovery-only')},{resume:resuming});
if(checkpoint.state.complete){const latestFile=path.join(here,'latest-run.json');if(checkpoint.state.outputHash&&fs.existsSync(latestFile)&&JSON.parse(fs.readFileSync(latestFile)).run_directory===path.relative(root,runDir)){writeReview(root);await syncDailyRuntime(root);}console.log(JSON.stringify({runDir,status:'already_complete',completedAt:checkpoint.state.completedAt}));return;}
const boards = [];
let requests = 0;
const ctx = { fetchJson: async (url, opts = {}) => {
  requests++;
  const result = await upstreamJson(url, {...opts, timeoutMs: opts.timeoutMs || 20000});
  const name = createHash('sha256').update(url + (opts.body || '')).digest('hex').slice(0,16);
  fs.writeFileSync(path.join(runDir, `${name}.json`), JSON.stringify(result));
  return result;
}, fetchText: async (url, opts = {}) => {
  requests++;
  const raw = await upstreamText(url, {...opts, timeoutMs: opts.timeoutMs || 20000});
  const name = createHash('sha256').update(url + (opts.body || '')).digest('hex').slice(0,16);
  fs.writeFileSync(path.join(runDir, `${name}.html`), raw);
  return raw;
}};
if (cacheFile) {
  const cached = JSON.parse(cacheBytes);
  for (const board of cached) {
    if (!config.boards.some(b => b.careers_url === board.board.careers_url)) throw Error('Cache includes an unconfigured board');
    boards.push(board);
  }
} else {
  for (let n = 0; n < config.boards.length; n += 4) {
  const collected=await settledBatch(config.boards.slice(n,n+4),async (entry,offset) => {
    const key=String(n+offset),saved=checkpoint.state.boards[key];
    if(saved){const bytes=fs.readFileSync(path.join(runDir,saved.file));if(hash(bytes)!==saved.sha256)throw Error('Retained board hash changed; reconcile this run.');return JSON.parse(bytes);}
    const provider = [greenhouse, lever, jobbankca, workday, smartrecruiters, bamboohr, ashby, icims, successfactors, teamtailor].find(p => entry.provider ? p.id === entry.provider : p.detect(entry));
    let board;
    if(!provider)board={board:entry,error:'Unsupported board',jobs:[]};
    else try {
      const jobs = await provider.fetch(entry, ctx);
      const capped = provider.id === 'smartrecruiters' && jobs.length >= 5000;
      board={board:entry,provider:provider.id,checked_at:new Date().toISOString(),truncated:Boolean(jobs.workdayTruncated)||capped,truncation_reason:jobs.workdayTruncatedReason||(capped?'Provider reached its 50-page / 5,000-posting safety limit; coverage is partial.':null),jobs};
      console.log(`${entry.name}: ${jobs.length} postings`);
    }catch(error){board={board:entry,provider:provider.id,error:error.message,jobs:[]};console.log(`${entry.name}: unresolved (${error.message})`);}
    const file=`board-${key}.json`;atomicJSON(path.join(runDir,file),board);
    checkpoint.state.boards[key]={file,sha256:hash(fs.readFileSync(path.join(runDir,file)))};checkpoint.save();
    return board;
  });
  boards.push(...collected);
  }
}
fs.writeFileSync(path.join(runDir, 'boards.json'), JSON.stringify(boards, null, 2));
if(process.argv.includes('--discovery-only')) {checkpoint.state.complete=true;checkpoint.state.completedAt=new Date().toISOString();checkpoint.save();console.log(JSON.stringify({runDir,boards:boards.length,postings:boards.reduce((a,b)=>a+b.jobs.length,0)}));return;}
const tasks = new Map();
for (const row of rows) {
  const url = urls(row).find(u => { const p = resolveAtsApi(u); return p && p.ats !== 'linkedin'; });
  if (!url) continue;
  const key=identity(url);
  if (!tasks.has(key)) tasks.set(key, {url,rows:[]});
  tasks.get(key).rows.push(row);
}
const checks = [], overrides = {};
const queue = [...tasks];
// Bounded concurrency, read-only public APIs. No AI calls or browser fallbacks.
for (let i = 0; i < queue.length; i += 4) {
  const batch = await settledBatch(queue.slice(i,i+4),async ([key,task]) => {
    const {url,rows:matching}=task;
    const saved=checkpoint.state.checks[key];
    if(saved){if(!saved.sha256||hash({rows:saved.rows,overrides:saved.overrides})!==saved.sha256)throw Error('Retained availability hash changed; reconcile this run.');Object.assign(overrides,saved.overrides);return saved.rows;}
    const localOverrides={};
    const result = await checkLivenessViaApi(url);
    const checked_at = new Date().toISOString();
    const results=matching.map(row => {
      const previous = audit.records[row.uid] || null;
      const override = reconcile(previous, result, checked_at, url);
      if (override) localOverrides[row.uid] = override;
      return { uid: row.uid, id: row.id, employer: row.employer, title: row.title, page: row.page, url, checked_at, provider: resolveAtsApi(url).ats, previous_state: previous?.state || 'not_checked', result: result?.result || 'uncertain', reason: result?.reason || 'API check was inconclusive; earlier audit retained.', effective_state: override?.state || previous?.state || 'unverified' };
    });
    checkpoint.state.checks[key]={rows:results,overrides:localOverrides,sha256:hash({rows:results,overrides:localOverrides})};checkpoint.save();Object.assign(overrides,localOverrides);
    return results;
  });
  checks.push(...batch.flat());
  console.log(`API checks: ${Math.min(i+4,queue.length)}/${queue.length}`);
}
const { leads, decisions } = discover(boards, rows, config);
const reviewFile = path.join(root, 'authoring/search_october06_full/reviewed-decisions.json');
if (fs.existsSync(reviewFile)) annotateScreening(leads, JSON.parse(fs.readFileSync(reviewFile)));
const duplicates = duplicateGroups(rows);
const captureDates=[...new Set(boards.map(b=>b.checked_at?.slice(0,10)).filter(Boolean))].sort();
const output = {
  meta: { checked_at: new Date().toISOString(), code_version: '1.35.0', upstream_commit: JSON.parse(fs.readFileSync(path.join(here,'upstream.json'))).commit, records: rows.length, boards: boards.length, board_errors: boards.filter(b=>b.error).length, postings: boards.reduce((n,b)=>n+b.jobs.length,0), leads: leads.length, checked: checks.length, conclusive: checks.filter(c=>c.result!=='uncertain').length, uncertain: checks.filter(c=>c.result==='uncertain').length, duplicate_groups: duplicates.length, ai_calls: 0, resumed:resuming,run_started_at:checkpoint.state.createdAt,completed_api_tasks:queue.length,measurement_scope:'Request count covers this invocation; checked_at on each result retains its actual observation time. Overall effort and provider costs are unknown.', mode: 'Manual refresh; no background schedule', scan_source: cacheFile ? 'Saved provider captures'+(captureDates.length?' from '+captureDates.join(', '):'; capture dates unavailable') : 'Fresh provider fetch', discovery_requests: requests },
  boards: boards.map(b=>({name:b.board.name,url:b.board.careers_url,provider:b.provider,count:b.jobs.length,error:b.error||null,truncated:b.truncated||false,truncation_reason:b.truncation_reason||null})), leads, checks, duplicates, overrides
};
fs.writeFileSync(path.join(runDir,'result.json'), JSON.stringify(output,null,2));
fs.writeFileSync(path.join(runDir,'screening-decisions.json'), JSON.stringify(decisions,null,2));
const serialized = JSON.stringify(output).replace(/</g,'\\u003c');
const out = path.join(dist,'career-ops-data.js');
fs.writeFileSync(out+'.tmp', 'window.CAREER_OPS_DATA='+serialized+';\n'); fs.renameSync(out+'.tmp',out);
atomicJSON(path.join(dist,'career-ops-report.json'),output);
fs.writeFileSync(path.join(here,'latest-run.json'), JSON.stringify({run_directory:path.relative(root,runDir),...output.meta},null,2));
checkpoint.state.complete=true;checkpoint.state.completedAt=new Date().toISOString();checkpoint.state.outputHash=hash(output);checkpoint.save();
{writeReview(root);await syncDailyRuntime(root);}
console.log(JSON.stringify({...output.meta,runDir}));
}finally{release();}
}
await main();
