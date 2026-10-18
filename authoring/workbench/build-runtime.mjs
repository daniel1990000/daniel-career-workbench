import {buildSourceYield} from './source-yield.mjs';
import {packWindow} from './packed-runtime.mjs';
import {validateRankings} from './rankings.mjs';
/** Reproducible daily index. Original records/downloads remain the archive. */
import fs from 'node:fs';import path from 'node:path';import vm from 'node:vm';import {createHash} from 'node:crypto';import {fileURLToPath} from 'node:url';import {createRequire} from 'node:module';import {identity} from '../career-ops/core.mjs';
const require=createRequire(import.meta.url),W=require('../../dist/workbench-core.js'),P=require('../../dist/preparation-core.js');
export const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../..');
const hash=b=>createHash('sha256').update(b).digest('hex');
export function originalRuntime(base=root){
 const window={},sources={};let promotedRecords;const inputs=JSON.parse(fs.readFileSync(path.join(base,'authoring/workbench/runtime-inputs.json')));
 for(const name of inputs){const file=path.join(base,'dist',name);if(!fs.existsSync(file)&&name==='reviewed-leads-data.js')continue;const bytes=fs.readFileSync(file);sources['dist/'+name]=hash(bytes);vm.runInNewContext(bytes.toString(),{window},{timeout:3000});if(name==='reviewed-leads-data.js')promotedRecords=JSON.stringify(window.CAREER_DATA.reviewed||[]);}
 return {window,sources,promotedRecords,inputs:inputs.filter(n=>fs.existsSync(path.join(base,'dist',n)))};
}
export function buildRuntime(base=root){
 const {window,sources,inputs,promotedRecords}=originalRuntime(base),jobs=W.rows(window.CAREER_DATA,window.CAREER_SCOPE),scope=window.CAREER_SCOPE;
 const promoted=path.join(base,'authoring/workbench/promoted-leads.json');if(fs.existsSync(promoted)&&promotedRecords!==JSON.stringify(JSON.parse(fs.readFileSync(promoted)).records))throw Error('Promoted registry and published overlay differ. Reconcile the lead overlay before rebuilding.');
 const extra=file=>{const bytes=fs.readFileSync(path.join(base,file));sources[file]=hash(bytes);return JSON.parse(bytes);};
 const rankFile='authoring/workbench/rankings.json',rankings=fs.existsSync(path.join(base,rankFile))?validateRankings(extra(rankFile),jobs,identity):[];
 for(const rank of rankings){
  const job=jobs.find(j=>j.uid===rank.uid);
  if(!job||![job.url,job.application_url].filter(Boolean).some(u=>identity(u)===rank.key)||!Number.isInteger(rank.fitRank)||rank.fitRank<1)throw Error('Ranking identity or order needs reconciliation: '+rank.uid);
  const bytes=fs.readFileSync(path.join(base,rank.source.reference));
  if(hash(bytes)!==rank.source.sha256)throw Error('Ranking source changed: '+rank.uid);
  sources[rank.source.reference]=rank.source.sha256;
  job.priority_review=rank;
 }
 const ledger=extra('authoring/career-ops/review-evidence.json');
 for(const [name,digest]of Object.entries(ledger.source_hashes||{}))if(hash(fs.readFileSync(path.join(base,name)))!==digest)throw Error('Reconcile changed review evidence: '+name);
 const confirmationsFile='authoring/workbench/candidate-confirmations.json',confirmations=fs.existsSync(path.join(base,confirmationsFile))?extra(confirmationsFile).claims:[];
 for(const item of confirmations)for(const source of item.sources){const bytes=fs.readFileSync(path.join(base,source.reference));if(hash(bytes)!==source.sha256)throw Error('Candidate confirmation source changed: '+source.id);sources[source.reference]=source.sha256;}
 const assessmentFile='authoring/workbench/retained-assessments.json',assessments=fs.existsSync(path.join(base,assessmentFile))?extra(assessmentFile).records:{};
 const seeds={};
 for(const job of jobs){
  const urls=[job.url,job.application_url].filter(Boolean).map(identity),aliases=(ledger.aliases||[]).filter(a=>a.kind==='verified_alias'&&a.uids.includes(job.uid));
  const reviews=ledger.records.filter(r=>r.urls.some(u=>urls.includes(identity(u)))||aliases.some(a=>r.urls.some(u=>a.urls.map(identity).includes(identity(u)))));
  const holds=reviews.flatMap(r=>[...(r.holds||[]),...(!['supported','verified'].includes(r.requirements)?['Requirements: '+r.requirements.replace(/_/g,' ')+'.']:[]),...(r.occupation?.startsWith('hold')?['Occupation: '+r.occupation.replace(/_/g,' ')+'.']:[]),...(r.form!=='verified'?['Final application form remains unverified.']:[])]);
  const observations=reviews.map(r=>({id:r.id,observedAt:r.checked_at,decision:r.decision,terms:r.terms,requirements:r.requirements,occupation:r.occupation,form:r.form}));
  const sourceRefs=reviews.flatMap(r=>r.evidence||[]);
  const cohort=assessments[job.uid]||'authoring/preparation-cohort/'+job.uid+'/record.json';
  if(path.isAbsolute(cohort)||cohort.split(/[\\/]/).includes('..'))throw Error('Invalid retained assessment path.');
  if(fs.existsSync(path.join(base,cohort))){
   const record=extra(cohort);P.validate(record,job);
   const changed=record.sources.filter(s=>!fs.existsSync(path.join(base,s.reference))||hash(fs.readFileSync(path.join(base,s.reference)))!==s.sha256);
   holds.push(...P.blockers(record,job));sourceRefs.push(cohort);
   if(changed.length)holds.push('Retained preparation source bindings need reconciliation: '+changed.map(s=>s.id).join(', ')+'.');
   else {
    const additions=confirmations.filter(c=>c.attachTo[job.uid]);
    let confirmationAdded=false;
    for(const item of additions){for(const source of item.sources)if(!record.sources.some(s=>s.id===source.id)){record.sources.push(source);confirmationAdded=true;}if(!record.evidence.some(e=>e.id===item.evidence.id)){record.evidence.push(item.evidence);confirmationAdded=true;}for(const id of item.attachTo[job.uid]){const q=record.requirements.find(q=>q.id===id);if(!q)throw Error('Unknown confirmation requirement: '+id);if(!q.evidenceIds.includes(item.evidence.id)){q.evidenceIds.push(item.evidence.id);confirmationAdded=true;}}}
    if(confirmationAdded){record.revision++;record.updatedAt=[record.updatedAt,...additions.map(c=>c.evidence.confirmedAt)].sort((a,b)=>Date.parse(a)-Date.parse(b)).at(-1);record.nextAction='Basic Outlook email/calendar use is user-confirmed. Strong/advanced Office proficiency and the other recorded requirements remain unresolved.';P.validate(record,job);}
    seeds[job.uid]=record;
   }
  }
  if(holds.length||observations.length)job.workflow={holds:[...new Set(holds)],observations,sourceRefs:[...new Set(sourceRefs)],deadlineUtc:reviews.find(r=>r.deadline_utc)?.deadline_utc||null,form:reviews[0]?.form||'unverified'};
 }
 const active=new Set([...scope.active_uids,...scope.hold_uids]);
 const trackingFields=['uid','id','employer','title','url','application_url','requisition','initial_record','initial_stage','legacy_pr_id','scope_decision','scope_reason','cec_hold','cec_note','user_requested'];
 const rows=jobs.map(j=>active.has(j.uid)?Object.fromEntries(Object.entries(j).filter(([key])=>!['raw_research','resume','letter'].includes(key))):Object.fromEntries(trackingFields.filter(k=>Object.hasOwn(j,k)).map(k=>[k,j[k]])));
 const annotations=Object.fromEntries(Object.entries(scope.annotations||{}).filter(([id])=>active.has(id)));
 const runtime={schema:1,fullUIDs:[...active],archiveScripts:inputs,sourceHashes:sources,limits:'Daily index: full active career records, tracking identities for historical records. Original archive loads only when selected.'};
 const data={meta:{...window.CAREER_DATA.meta,runtime},jobs:rows};
 const register=new Map();for(const item of confirmations){const id=hash(JSON.stringify([item.evidence.claim,item.evidence.kind,item.evidence.level,item.sources.map(s=>s.sha256)])).slice(0,20);register.set(id,{id,evidence:item.evidence,sources:item.sources});}for(const record of Object.values(seeds))for(const evidence of record.evidence){const refs=evidence.sourceIds.map(id=>record.sources.find(s=>s.id===id));if(evidence.verification!=='supported'||!refs.length||refs.some(s=>s.kind!=='candidate'))continue;const id=hash(JSON.stringify([evidence.claim,evidence.kind,evidence.level,refs.map(s=>s.sha256)])).slice(0,20);register.set(id,{id,evidence,sources:refs});}
 const output=packWindow({CAREER_DATA:data,CAREER_SCOPE:{...scope,annotations},CAREER_OPS_DATA:{meta:window.CAREER_OPS_DATA.meta},CAREER_PREPARATION_SEEDS:seeds,CAREER_EVIDENCE_REGISTER:[...register.values()]});
 const workflow=Object.fromEntries(jobs.filter(j=>j.workflow).map(j=>[j.uid,j.workflow]));
 return {sourceYield:buildSourceYield(base),workflow,output,stats:{records:rows.length,fullRecords:active.size,seedRecords:Object.keys(seeds).length,bytes:Buffer.byteLength(output),sourceFiles:Object.keys(sources).length}};
}
function runtimeOutputs(built){return {'source-yield.json':JSON.stringify(built.sourceYield)+'\n','workbench-data.js':built.output,'workflow-data.js':'window.CAREER_WORKFLOW='+JSON.stringify(built.workflow).replace(/</g,'\\u003c')+';for(const list of Object.values(window.CAREER_DATA||{}))if(Array.isArray(list))for(const job of list)if(window.CAREER_WORKFLOW[job.uid])job.workflow=window.CAREER_WORKFLOW[job.uid];\n'};}
function persist(base,outputs){for(const [name,text]of Object.entries(outputs)){const file=path.join(base,'dist',name);fs.writeFileSync(file+'.tmp',text);fs.renameSync(file+'.tmp',file);}}
export function writeRuntime(base=root){const built=buildRuntime(base);persist(base,runtimeOutputs(built));return built.stats;}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){
 const built=buildRuntime(),outputs=runtimeOutputs(built);
 if(process.argv.includes('--check')){for(const[name,text]of Object.entries(outputs)){const file=path.join(root,'dist',name);if(!fs.existsSync(file)||fs.readFileSync(file,'utf8')!==text)throw Error('Daily index is stale. Run npm run runtime:build after source/review changes.');}}
 else persist(root,outputs);
 console.log(JSON.stringify(built.stats));
}
