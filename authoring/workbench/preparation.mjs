/** Explicit local preparation commands. No provider, browser-state discovery or sending. */
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import {createRequire} from 'node:module';
import {fileURLToPath} from 'node:url';
import {spawnSync} from 'node:child_process';
import {originalRuntime} from './build-runtime.mjs';
import {identity as vacancyKey} from '../career-ops/core.mjs';
const require=createRequire(import.meta.url);
export const P=require('../../dist/preparation-core.js'),W=require('../../dist/workbench-core.js'),T=require('../../dist/tracking.js');
export const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../..');
export function loadJobs(){
  const window={};
  for(const [,name]of fs.readFileSync(path.join(root,'dist/workbench.html'),'utf8').matchAll(/<script defer src="([^"]+)"/g)){
    if(!/(?:data|overlay|availability)\.js$/.test(name))continue;
    vm.runInNewContext(fs.readFileSync(path.join(root,'dist',name),'utf8'),{window},{timeout:3000});
  }
  const compact=W.rows(window.CAREER_DATA,window.CAREER_SCOPE);
  if(window.CAREER_DATA.meta?.runtime){const original=originalRuntime().window,full=W.rows(original.CAREER_DATA,original.CAREER_SCOPE),byId=new Map(compact.map(j=>[j.uid,j]));for(const j of full)if(byId.get(j.uid)?.workflow)j.workflow=byId.get(j.uid).workflow;return full;}
  return compact;
}
export async function interview(packet,{stage='screen',feedback=[],operatingRecords=null}={}){
  await P.checkRequest(packet);
  P.validate(packet.preparation,loadJobs().find(j=>j.uid===packet.uid));
  const r=packet.preparation,docs=r.documents.filter(d=>r.submittedDocumentIds.includes(d.id));
  const debriefs=operatingRecords?.debriefs||[],submissions=operatingRecords?.submissions||[];if(operatingRecords)require('../../dist/career-loop-core.js').validate(operatingRecords,r);
  return {schema:1,kind:'daniel-career-interview-packet',uid:packet.uid,identity:packet.identity,stage,history:packet.history,submittedDocuments:docs,submittedDocumentStatus:docs.length?'Explicitly selected versions; confirm against submission receipt.':'Submitted versions are missing. Latest drafts are not assumed submitted.',earlierDebriefs:debriefs,submissionBindings:submissions.map(s=>({date:s.date,documentIds:s.documentIds})),earlierFeedback:feedback,questions:[...debriefs.flatMap(d=>['Practice the actual earlier '+d.stage+' questions: '+d.questions,...(d.feedback?['Check earlier feedback ('+d.feedbackKind+'): '+d.feedback]:[])]),...feedback.map(f=>'Clarify the earlier feedback: '+f),...r.requirements.map(q=>(q.status==='supported'?'Explain your evidence for: ':'Give an honest response to the gap: ')+q.wording),...({screen:['Why this role?','What are your current availability and confirmed work authorization?'],technical:['Walk through a relevant method and its limitations.','How would you approach a duty you have not performed professionally?'],later:['What did earlier rounds leave unresolved?','Which role expectations should both sides clarify?']}[stage]||[])],examples:r.examples.filter(e=>e.status==='supported'),proposedExamples:r.examples.filter(e=>e.status==='proposed'),companyFacts:r.research,consistencyClaims:docs.flatMap(d=>d.claims.map(c=>({documentId:d.id,sha256:d.sha256,...c}))),questionsToAsk:['What would the first three months need to achieve?','Which tasks need independent experience from day one?','How will the team evaluate this role’s work?'],mockHandoff:'Practice one question at a time in Codex. Check each example against cited evidence; proposed new details remain unconfirmed. Do not manufacture actions or results.',limits:['Original company sources still require checking; cached summaries are not independent verification.','An evidence reference is not a semantic factual review. No invented proficiency or outcomes.']};
}
async function main(){
  const [command,...args]=process.argv.slice(2),value=flag=>{const i=args.indexOf(flag);return i<0?null:args[i+1];};
  const read=flag=>JSON.parse(fs.readFileSync(value(flag),'utf8')),jobs=loadJobs();let result;
  if(command==='packet'){
    const job=jobs.find(j=>j.uid===value('--uid'));if(!job)throw Error('Choose an exact known vacancy UID.');
    const incoming=value('--store')?JSON.parse(fs.readFileSync(value('--store'),'utf8')):null;
    const store=incoming?P.parse(JSON.stringify(incoming.preparation||incoming),jobs):{records:{}};
    const record=store.records[job.uid]||P.empty(job);
    result=await P.request(job,record,null,{task:value('--task')||'prepare',provenance:'unknown'});
    result.localSourceBindings=await Promise.all(['CURRENT.md','authoring/candidate-profile/index.json','AGENTS.md','authoring/current_preferences.md','authoring/Daniel_Spurr_Project_Instructions_v15.md'].map(async reference=>({reference,sha256:await P.digest(fs.readFileSync(path.join(root,reference),'utf8'))})));
    // Bind the local references into the request, too.
    delete result.requestHash;result.requestHash=await P.digest(result);
  }else if(command==='result'){
    const packet=await P.checkRequest(read('--request')),job=jobs.find(j=>j.uid===packet.uid),record=P.validate(read('--record'),job);
    if(record.revision!==packet.baseRevision+1)throw Error('Advance the preparation revision by one.');
    const store={schema:1,records:{[job.uid]:packet.preparation},requests:{[packet.requestId]:packet}};
    result={schema:1,kind:'daniel-career-preparation-result',requestId:packet.requestId,requestHash:packet.requestHash,uid:packet.uid,baseRevision:packet.baseRevision,preparation:record};
    await P.accept(store,result,job);
    // Reuse local evidence only while its actual original bytes still match.
    for(const source of record.sources){
      if(/^https:\/\//.test(source.reference))continue;
      const candidates=[path.resolve(root,source.reference),path.resolve(root,'dist',source.reference)];
      const original=candidates.find(file=>file.startsWith(root+path.sep)&&fs.existsSync(file));
      if(!original)throw Error('Original local source bytes are required for '+source.id+'.');
      const sha256=(await import('node:crypto')).createHash('sha256').update(fs.readFileSync(original)).digest('hex');
      if(sha256!==source.sha256)throw Error('Original source bytes changed for '+source.id+'; reconcile evidence before importing a result.');
    }
    // Validate actual local artifact bytes as well as the browser metadata.
    for(const doc of record.documents){
      const candidates=[path.resolve(root,doc.reference),path.resolve(root,'dist',doc.reference)];
      const file=candidates.find(p=>p.startsWith(root+path.sep)&&fs.existsSync(p));
      if(!file)throw Error('Original local PDF bytes are required for '+doc.id+'.');
      const review=record.reviews.find(r=>r.documentId===doc.id&&r.sha256===doc.sha256);
      const program="import sys,json,importlib.util;from pathlib import Path;p=Path(sys.argv[1]);s=importlib.util.spec_from_file_location('checks',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);x=json.load(sys.stdin);r=m.check(x['file'],x['document']['pageCount'],[c['text'] for c in x['document']['claims']],x['receipt']);print(json.dumps(r))";
      const receipt=review?{...review,uid:job.uid}:null;
      const checked=spawnSync('python',['-c',program,path.join(root,'authoring/workbench/check-document.py')],{input:JSON.stringify({file,document:doc,receipt}),encoding:'utf8',maxBuffer:1e6});
      if(checked.status!==0)throw Error('Artifact checks failed for '+doc.id+': '+checked.stderr.slice(0,1000));
      const actual=JSON.parse(checked.stdout);
      if(actual.sha256!==doc.sha256||actual.automatedChecks!=='passed'||record.state==='review passed'&&!actual.deliveryReady)throw Error('Exact artifact bytes, content or review failed for '+doc.id+': '+JSON.stringify(actual.failures));
    }
  }else if(command==='validate'){
    const packet=await P.checkRequest(read('--request')),job=jobs.find(j=>j.uid===packet.uid);
    await P.accept({schema:1,records:{[job.uid]:packet.preparation},requests:{[packet.requestId]:packet}},read('--result'),job);
    result={status:'passed',uid:packet.uid,requestHash:packet.requestHash,limits:'Structural and binding checks only; independent factual and visual review are separate.'};
  }else if(command==='interview'){
    const packet=read('--request');let operatingRecords=null;
    if(value('--store')){const incoming=read('--store'),store=P.parse(JSON.stringify(incoming.preparation||incoming),jobs);if(store.records[packet.uid]&&P.canonical(store.records[packet.uid])!==P.canonical(packet.preparation))throw Error('The request and operating backup have different preparation revisions. Export a current request and backup.');operatingRecords=store.operations?.[packet.uid]||null;}
    result=await interview(packet,{stage:value('--stage')||'screen',feedback:value('--feedback')?read('--feedback'):[],operatingRecords});
  }
  else if(command==='gaps'){
    const incoming=JSON.parse(fs.readFileSync(value('--store'),'utf8')),store=P.parse(JSON.stringify(incoming.preparation||incoming),jobs),relevant=jobs.filter(j=>['active','potential','hold'].includes(j.scope_decision));
    result={schema:1,kind:'daniel-career-gap-report',gaps:P.gapReport(store.records,relevant,j=>vacancyKey(j.application_url||j.url)),policy:'Explicit mapped requirements only, once per canonical vacancy. Learning, evidence, credentials, experience and eligibility stay separate. Completion never clears holds.',recommendations:'Choose a small exercise only for a recurring learning gap. Check official resources and record original URL, capture date and hash before recommending it. No resources have been fabricated.'};
  }else if(command==='evidence'){
    const reference=value('--file');if(!reference)throw Error('--file is required.');
    const bytes=fs.readFileSync(reference);result={reference,sha256:(await import('node:crypto')).createHash('sha256').update(bytes).digest('hex'),capturedAt:new Date().toISOString(),bytes:bytes.length,policy:'A file hash records bytes, not ownership, proficiency or independent truth.'};
  }else throw Error('Usage: preparation.mjs packet --uid UID --out FILE | result --request FILE --record FILE --out FILE | validate --request FILE --result FILE | interview --request FILE --stage screen|technical|later --out FILE | gaps --store FILE --out FILE | evidence --file FILE');
  if(value('--out')){const out=path.resolve(value('--out'));fs.mkdirSync(path.dirname(out),{recursive:true});fs.writeFileSync(out,JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify({out,kind:result.kind||result.status}));}
  else console.log(JSON.stringify(result,null,2));
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url))await main();
