(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.CareerLoop=api;})(typeof window!=='undefined'?window:this,function(){
'use strict';
const object=v=>v!==null&&typeof v==='object'&&!Array.isArray(v),text=v=>typeof v==='string'&&v.length<=12000,filled=v=>text(v)&&!!v.trim();
const day=v=>typeof v==='string'&&/^\d{4}-\d\d-\d\d$/.test(v)&&Number.isFinite(Date.parse(v+'T12:00:00Z'))&&new Date(v+'T12:00:00Z').toISOString().slice(0,10)===v;
const time=v=>typeof v==='string'&&/^\d{4}-\d\d-\d\dT/.test(v)&&Number.isFinite(Date.parse(v));
const fields=(v,keys)=>object(v)&&Object.keys(v).length===keys.length&&keys.every(k=>Object.hasOwn(v,k));
const array=v=>Array.isArray(v)&&v.length<=500,strings=v=>array(v)&&v.every(filled)&&new Set(v).size===v.length;
const safe=v=>{try{const u=new URL(v);return u.protocol==='https:'&&!u.username&&!u.password;}catch{return false;}};
const TERMS=['duties','employerPayroll','hours','location','payBenefits','term','startDate','permitConstraints','immigrationReview'];
const empty=()=>({submissions:[],debriefs:[],contacts:[],offers:[],sourceReviews:[],factChanges:[]});
function validate(cycle,record){
 if(!fields(cycle,Object.keys(empty()))||Object.values(cycle).some(v=>!array(v)))throw Error('Unreadable operating records. Export the original before recovery.');
 const docs=new Map((record?.documents||[]).map(d=>[d.id,d])),answers=new Set((record?.formAnswers||[]).map(a=>a.id)),examples=new Set((record?.examples||[]).map(a=>a.id)),sources=new Map((record?.sources||[]).map(s=>[s.id,s]));
 const docRefs=ids=>strings(ids)&&ids.every(id=>docs.has(id)),sourceRefs=ids=>strings(ids)&&ids.every(id=>sources.has(id));
 for(const rows of Object.values(cycle)){const ids=new Set();for(const r of rows){if(!object(r)||!filled(r.id)||ids.has(r.id)||!time(r.recordedAt))throw Error('Invalid or duplicate operating event.');ids.add(r.id);}}
 for(const [i,s]of cycle.submissions.entries())if(!(fields(s,['id','recordedAt','date','email','receipt','documentIds'])||fields(s,['id','recordedAt','date','email','receipt','documentIds','amends','reason']))||!day(s.date)||!filled(s.email)||!filled(s.receipt)||!docRefs(s.documentIds)||i===0&&Object.hasOwn(s,'amends')||i>0&&(s.amends!==cycle.submissions[i-1].id||!filled(s.reason)))throw Error('An existing submission needs its actual date, email, receipt and exact file selections; amendments must name the preceding receipt and reason.');
 const latest=cycle.submissions.at(-1);if(latest&&JSON.stringify([...latest.documentIds].sort())!==JSON.stringify([...(record?.submittedDocumentIds||[])].sort()))throw Error('Selected file IDs conflict with the recorded submission receipt. Use an explicit receipt amendment.');
 for(const d of cycle.debriefs)if(!fields(d,['id','recordedAt','date','stage','questions','feedback','feedbackKind','nextExperiment','documentIds'])||!day(d.date)||!['screen','technical','later','test'].includes(d.stage)||!filled(d.questions)||!text(d.feedback)||!['employer words','candidate recollection'].includes(d.feedbackKind)||!text(d.nextExperiment)||!docRefs(d.documentIds))throw Error('A debrief needs actual questions, a real date and labelled feedback.');
 for(const c of cycle.contacts)if(!fields(c,['id','recordedAt','owner','relationship','team','office','status','nextAction','dueDate','restriction','sourceIds'])||!filled(c.owner)||!['unconfirmed','confirmed'].includes(c.relationship)||!text(c.team)||!text(c.office)||!['research','introduction drafted','requested by user','response recorded'].includes(c.status)||!filled(c.nextAction)||!(c.dueDate===null||day(c.dueDate))||!text(c.restriction)||!sourceRefs(c.sourceIds))throw Error('A referral needs an owner, relationship status and a next action.');
 for(const o of cycle.offers)if(!fields(o,['id','recordedAt','sourceId','terms'])||!sources.has(o.sourceId)||sources.get(o.sourceId).kind!=='offer'||!fields(o.terms,TERMS)||!Object.values(o.terms).every(text))throw Error('Offer comparison needs an original written-offer source and all term fields. Leave unknown values blank.');
 for(const s of cycle.sourceReviews)if(!fields(s,['id','recordedAt','boardURL','seconds','result','limitations'])||!safe(s.boardURL)||!Number.isSafeInteger(s.seconds)||s.seconds<0||!filled(s.result)||!filled(s.limitations))throw Error('A source review needs a source URL, recorded effort, result and coverage limits.');
 for(const f of cycle.factChanges)if(!(fields(f,['id','recordedAt','evidenceId','sourceId','reason','documentIds'])||fields(f,['id','recordedAt','evidenceId','sourceId','reason','documentIds','answerIds','exampleIds','binding']))||f.binding&&(typeof f.binding!=='string'||f.binding!==signature(record,record.evidence.find(e=>e.id===f.evidenceId)))||f.answerIds&&(!strings(f.answerIds)||f.answerIds.some(id=>!answers.has(id)))||f.exampleIds&&(!strings(f.exampleIds)||f.exampleIds.some(id=>!examples.has(id)))||!record?.evidence.some(e=>e.id===f.evidenceId)||sources.get(f.sourceId)?.kind!=='candidate'||!filled(f.reason)||!docRefs(f.documentIds))throw Error('A fact change needs original candidate evidence and affected document references.');
 return cycle;
}
function validateStore(operations,jobs,records){
 if(!object(operations))throw Error('Invalid operating records.');const known=new Set(jobs.map(j=>j.uid));
 for(const [id,cycle]of Object.entries(operations)){if(!known.has(id))throw Error('Unknown operating vacancy.');validate(cycle,records[id]);}
 const store={records,operations};for(const r of Object.values(records))if(['ready to draft','drafted','review passed'].includes(r.state)&&r.evidence.some(e=>isDisputed(store,r,e)))throw Error('A material candidate-fact change still affects this preparation. Reconcile the original evidence before a ready state.');return operations;
}
function append(store,uid,kind,event){
 if(!Object.hasOwn(empty(),kind))throw Error('Unknown operating event type.');
 const cycle=store.operations?.[uid]||empty(),next={...cycle,[kind]:[...cycle[kind],event]};validate(next,store.records[uid]);
 return {...store,operations:{...store.operations,[uid]:next}};
}
function merge(local,incoming){const next={...local};for(const [id,cycle]of Object.entries(incoming||{})){if(next[id]&&JSON.stringify(next[id])!==JSON.stringify(cycle))throw Error('Conflicting operating backup for '+id+'. Existing events are retained.');next[id]=cycle;}return next;}
const signature=(r,e)=>JSON.stringify([e.claim,e.kind,e.level,e.sourceIds.map(id=>{const s=r.sources.find(s=>s.id===id);return [s?.reference,s?.sha256];}).sort((a,b)=>JSON.stringify(a).localeCompare(JSON.stringify(b)))]);
function isDisputed(store,record,evidence){const key=signature(record,evidence);return Object.entries(store.operations||{}).some(([uid,c])=>c.factChanges.some(f=>{if(f.binding)return f.binding===key;const original=store.records[uid],e=original?.evidence.find(e=>e.id===f.evidenceId);return e&&signature(original,e)===key;}));}
function checkNewEvidence(store,record,previous=null){for(const e of record.evidence)if(e.verification==='supported'&&isDisputed(store,record,e)&&!previous?.evidence.some(old=>signature(previous,old)===signature(record,e))&&!store.operations?.[record.uid]?.factChanges.some(f=>f.evidenceId===e.id&&(f.binding||signature(record,e))===signature(record,e)))throw Error('A recorded material change affects this supported claim. Reconcile its current original before adding this assessment or importing new evidence.');}

function invalidate(store,uid,evidenceId,sourceId,reason,{id,recordedAt}={}){
 const original=store.records[uid],evidence=original?.evidence.find(e=>e.id===evidenceId),source=original?.sources.find(s=>s.id===sourceId);
 if(!evidence||source?.kind!=='candidate'||!filled(reason)||!filled(id)||!time(recordedAt))throw Error('Choose a recorded claim, an original candidate source and the material change.');
 const key=signature(original,evidence);let next={...store,records:{...store.records},operations:{...store.operations}},affected=[];
 for(const [role,r]of Object.entries(store.records)){
  const matches=r.evidence.filter(e=>signature(r,e)===key);if(!matches.length)continue;const ids=new Set(matches.map(e=>e.id));
  const documents=r.documents.filter(d=>d.claims.some(c=>c.evidenceIds.some(e=>ids.has(e)))).map(d=>d.id);
  const answerIds=r.formAnswers.filter(a=>a.claims.some(c=>c.evidenceIds.some(e=>ids.has(e)))).map(a=>a.id),exampleIds=r.examples.filter(e=>e.evidenceIds.some(id=>ids.has(id))).map(e=>e.id);
  const existingSource=r.sources.find(s=>s.sha256===source.sha256&&s.reference===source.reference),localSource=existingSource||{...source,id:'change-'+id};
  const hold='Candidate fact needs renewed review: '+evidence.claim+' ('+reason+').';
  next.records[role]={...r,examples:r.examples.map(e=>exampleIds.includes(e.id)?{...e,status:'proposed'}:e),sources:existingSource?r.sources:[...r.sources,localSource],requirements:r.requirements.map(q=>q.evidenceIds.some(e=>ids.has(e))?{...q,status:'unresolved',gap:'evidence'}:q),holds:[...new Set([...r.holds,hold])],state:'held',nextAction:hold,revision:r.revision+1,updatedAt:recordedAt};
  for(const match of matches)next=append(next,role,'factChanges',{id:id+'-'+match.id,recordedAt,evidenceId:match.id,sourceId:localSource.id,reason,documentIds:documents,answerIds,exampleIds,binding:key});
  affected.push({uid:role,documentIds:documents,answerIds,exampleIds});
 }
 return {store:next,affected};
}
function persist(storage,entries){
 const originals=entries.map(([key])=>[key,storage.getItem(key)]);let written=0;
 try{for(const [key,value]of entries){storage.setItem(key,value);written++;}}catch(error){let failed=false;for(const [key,value]of originals.slice(0,written).reverse()){try{if(value===null)storage.removeItem(key);else storage.setItem(key,value);}catch{failed=true;}}throw Error(failed?'Storage write and recovery failed. Stop edits and export raw storage for reconciliation.':'Storage write failed; prior records were restored. '+error.message);}
}
function submission(P,T,store,records,jobs,uid,event,{asOf}={}){
 const job=jobs.find(j=>j.uid===uid),record=store.records[uid];if(!job||!record||!day(asOf)||!day(event.date)||event.date>asOf)throw Error('Record an existing submission with a real date, through today.');
 const app=T.record(job,records),date=T.validDay(app.submitted_date)?app.submitted_date:T.validTime(app.applied_at)?app.applied_at.slice(0,10):null;
 const cycle=store.operations?.[uid]||empty(),last=cycle.submissions.at(-1),amending=last&&event.amends===last.id&&filled(event.reason);
 if(date&&date!==event.date&&!amending)throw Error('The submission date conflicts with existing history. Reconcile it in All applications first.');
 if(last&&!amending)throw Error('A submission receipt is already recorded. Choose an explicit amendment and preserve its original.');
 const base={...store,records:{...store.records,[uid]:{...record,submittedDocumentIds:event.documentIds,revision:record.revision+1,updatedAt:event.recordedAt}}};
 const next=append(base,uid,'submissions',event);
 P.parse(JSON.stringify(next),jobs);
 const advanced=['Screen invited','Interviewing','Test','Offer','Accepted','Rejected','Withdrawn','Completed (user reported)'].includes(app.stage);
 return {store:next,applications:{...records,[uid]:{...app,stage:advanced?app.stage:'Submitted',status:app.status==='closed'||app.status==='done'?app.status:'applied',applied:app.status==='closed'||app.status==='done'?false:true,submitted_date:event.date,email:event.email,receipt:event.receipt,document_version:event.documentIds.map(id=>{const d=record.documents.find(d=>d.id===id);return d.id+' · '+d.version+' · '+d.sha256;}).join('\n'),updated_at:event.recordedAt}}};
}
function offerChecks(offer){return TERMS.map(key=>({key,value:offer?.terms[key]||null,status:offer?.terms[key]?.trim()?'recorded; verify against written source':'missing'}));}
function weekly(P,T,jobs,records,preparation,{from=null,to,observation='',nextExperiment=''}={}){
 if(!day(to)||from!==null&&(!day(from)||from>to))throw Error('Choose a real submission-cohort date range.');
 const all=P.outcomes(jobs,records,T,to),rows=all.rows.filter(r=>r.submitted&&r.submittedDate&&(!from||r.submittedDate>=from)&&r.submittedDate<=to),n=rows.length;
 const counts={submissions:n,screens:rows.filter(r=>r.screen||r.interview||r.offer).length,interviews:rows.filter(r=>r.interview).length,tests:rows.filter(r=>r.test).length,offers:rows.filter(r=>r.offer).length,unknownOutcomes:rows.filter(r=>r.outcome==='unknown').length};
 const ratios=Object.fromEntries(['screens','interviews','tests','offers'].map(k=>[k,{numerator:counts[k],denominator:n,percent:n?100*counts[k]/n:null}]));
 const changes=Object.values(preparation.operations||{}).flatMap(c=>c.factChanges),effort=Object.values(preparation.records).flatMap(r=>r.effort);
 return {schema:1,kind:'daniel-career-weekly-review',from,to,counts,ratios,unknownSubmissionDates:all.unknownSubmissionDates,conflictingOutcomeVacancies:all.rows.filter(r=>r.conflictingOutcomes.length).map(r=>({uid:r.uid,aliases:r.duplicateUIDs,outcomes:r.conflictingOutcomes})),groupedDuplicateRecords:all.groupedDuplicateRecords,preparedRecords:Object.values(preparation.records).filter(r=>r.documents.length).length,recordedEffortSeconds:effort.reduce((n,e)=>n+e.seconds,0),factChangeEvents:changes.length,observation,nextExperiment,limits:['Counts use recorded browser states, including explicit source defaults; reconcile them against actual receipts.','Submission dates outside the range and unknown dates are excluded from rates. Small cohorts do not establish causes.','Effort covers explicitly recorded phases across all records, not this cohort alone or the full session. Tokens and costs remain unknown.']};
}
return {empty,validate,validateStore,append,merge,invalidate,offerChecks,weekly,TERMS,day,persist,submission,isDisputed,checkNewEvidence};
});
