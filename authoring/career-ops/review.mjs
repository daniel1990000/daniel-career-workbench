/** Derived discovery review. No fetch, candidate inference or application writes. */
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {createHash} from 'node:crypto';
import {gunzipSync} from 'node:zlib';
import {readDashboard,identity,locationDecision} from './core.mjs';
import {packWindow} from '../workbench/packed-runtime.mjs';
const digest=x=>createHash('sha256').update(x).digest('hex');
const norm=x=>String(x||'').toLowerCase().replace(/[^a-z0-9]+/g,' ').trim();
export function careerProfile(job){
 const title=String(job.title||'');
 if(!locationDecision(job.location))return {state:'excluded',reason:'Outside Toronto/GTA or Ontario-eligible remote review area; verify exact worksite.'};
 if(/\b(pharmacy (?:assistant|technician)|pharmacist|warehouse (?:associate|worker|operator)|shipping (?:coordinator|clerk|associate)|forklift|cashier|retail (?:sales|associate|assistant)|receptionist|food service|housekeep\w*|machine operator|production operator|sales development|business development representative|call cent(?:er|re))\b/i.test(title))return {state:'excluded',reason:'Outside the current career-only search scope.'};
 if(/\b(research|analyst|editor|content|environment\w*|sustainab\w*|climate|GIS|geospatial|policy|communications?|scientific|evaluator|reviewer|marketing|underwriting|document|program|programme|procurement|planner|writer|copywriter|social impact|digital asset)\b/i.test(title))return {state:'career_review',reason:'Career-route title; employee terms, essential requirements and full advert still need review.'};
 return {state:'scope_unknown',reason:'Broad title match; career scope and employee terms require manual review.'};
}
export function historyIndex(root,cutoff){
 const {rows}=readDashboard(path.join(root,'dist')),exact=new Map(),similar=new Map(),inputs=[{source:'current_dashboard_records',sha256:digest(JSON.stringify(rows))}];
 const add=(job,source,uid=null)=>{
  if(!job.url)return; const key=identity(job.url);if(!key)return;
  const ref={source,...(uid?{uid}:{}),url:job.url,title:job.title,employer:job.employer||job.company};
  if(!exact.has(key))exact.set(key,[]);
  if(!exact.get(key).some(x=>x.source===source&&x.uid===uid))exact.get(key).push(ref);
  const pair=norm(ref.employer)+'|'+norm(job.title);
  if(!similar.has(pair))similar.set(pair,new Map());similar.get(pair).set(key,ref);
 };
 for(const row of rows)for(const url of [row.url,row.application_url].filter(Boolean))add({...row,url},'dashboard',row.uid);
 const runs=path.join(root,'authoring/career-ops/runs');
 for(const name of fs.readdirSync(runs).sort()){
  const dir=path.join(runs,name),result=path.join(dir,'result.json');if(!fs.existsSync(result))continue;
  const resultBytes=fs.readFileSync(result),data=JSON.parse(resultBytes);if(!(Date.parse(data.meta?.checked_at)<Date.parse(cutoff)))continue;
  inputs.push({source:path.relative(root,result),sha256:digest(resultBytes),result_checked_at:data.meta.checked_at});
  for(const job of data.leads||[])add(job,path.relative(root,result));
  const capture=['boards.json.gz','boards.json'].map(f=>path.join(dir,f)).find(f=>fs.existsSync(f));
  if(capture){const bytes=fs.readFileSync(capture),boards=JSON.parse(capture.endsWith('.gz')?gunzipSync(bytes):bytes);inputs.push({source:path.relative(root,capture),sha256:digest(bytes)});for(const board of boards)for(const job of board.jobs||[])add(job,path.relative(root,capture));}
 }
 return {exact,similar,inputs};
}
export function historyDecision(job,index,aliases=[]){
 const key=identity(job.url),direct=index.exact.get(key)||[];
 const explicit=aliases.filter(a=>a.urls.some(u=>identity(u)===key));
 const same=index.similar.get(norm(job.company||job.employer)+'|'+norm(job.title));
 const related=[...(same?.entries()||[])].filter(([k])=>k!==key).map(([,v])=>v);
 const state=direct.some(x=>x.uid)?'known_dashboard':direct.length?'known_source':explicit.some(a=>a.kind==='verified_alias')?'known_alias':explicit.length||related.length?'possible_repost':'no_retained_match';
 return {state,records:direct.filter(x=>x.uid).map(x=>x.uid),sources:[...new Set(direct.map(x=>x.source))].slice(0,3),related_uids:[...new Set(explicit.flatMap(a=>a.uids||[]).concat(related.map(x=>x.uid).filter(Boolean)))],note:state==='no_retained_match'?'No match in the indexed captures; earlier applications remain unknown.':'Known records/source or possible repost. Check prior applications; do not count a new hiring seat.'};
}
export function evidenceGates(record={},at){
 const deadline=record.deadline_utc;
 if(deadline&&(!/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})$/.test(deadline)||!Number.isFinite(Date.parse(deadline))))throw Error('Deadline needs an exact ISO timestamp with timezone.');
 if(deadline&&!/(Z|[+-]\d\d:\d\d)$/.test(deadline))throw Error('Deadline timezone is required.');
 const expired=record.deadline_state==='elapsed_at_capture'||(deadline?Date.parse(deadline)<=Date.parse(at):false);
 return {advert:record.advert||'excerpt_only',form:record.form||'unverified',availability:record.availability||'not_rechecked',deadline:expired?'elapsed':deadline?'future_at_capture':'unknown',deadline_utc:deadline||null,requirements:record.requirements||'not_assessed',occupation:record.occupation||'not_assessed',terms:record.terms||'not_verified',holds:[...(record.holds||[]),...(expired?['Explicit employer deadline has elapsed.']:[])]};
}
export function buildReview(root){
 const scanBytes=fs.readFileSync(path.join(root,'dist/career-ops-report.json')),scan=JSON.parse(scanBytes);
 const evidenceFile=path.join(root,'authoring/career-ops/review-evidence.json'),evidenceBytes=fs.readFileSync(evidenceFile),evidence=JSON.parse(evidenceBytes);
 for(const [file,sha] of Object.entries(evidence.source_hashes||{}))if(digest(fs.readFileSync(path.join(root,file)))!==sha)throw Error('Review source changed; reconcile evidence: '+file);
 const index=historyIndex(root,scan.meta.checked_at),byKey={};
 for(const job of scan.leads){const record=evidence.records.find(r=>r.urls.some(u=>identity(u)===identity(job.url)));byKey[job.key||identity(job.url)]={profile:careerProfile(job),history:historyDecision(job,index,evidence.aliases),...(record?{review_id:record.id}: {})};}
 const reviews=evidence.records.map(r=>({...r,gates:evidenceGates(r,scan.meta.checked_at),history:historyDecision({...r,url:r.urls[0]},index,evidence.aliases)}));
 const checkReviews=Object.fromEntries(scan.checks.flatMap(c=>{const r=reviews.find(r=>r.urls.some(u=>identity(u)===identity(c.url)));return r?[[c.uid,r.id]]:[];}));
 return {schema:1,history_inputs:index.inputs,checkReviews,scan_checked_at:scan.meta.checked_at,scan_sha256:digest(scanBytes),evidence_sha256:digest(evidenceBytes),policy:'Derived from retained captures. No new source check, qualification, application history or NOC determination.',byKey,reviews,aliases:evidence.aliases};
}
export function writeReview(root){const out=buildReview(root);const file=path.join(root,'dist/career-review-data.js');fs.writeFileSync(file+'.tmp',packWindow({CAREER_REVIEW_DATA:out}));fs.renameSync(file+'.tmp',file);return out;}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){const out=writeReview(path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../..'));console.log(JSON.stringify({records:Object.keys(out.byKey).length,reviews:out.reviews.length,scan:out.scan_checked_at}));}
