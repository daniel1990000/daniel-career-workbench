(function(root,factory){const api=factory(typeof module==='object'&&module.exports?require('./candidate-profile-core.js'):root.CareerCandidateProfile,typeof module==='object'&&module.exports?require('./candidate-profile-data.js'):root.CAREER_CANDIDATE_PROFILE);if(typeof module==='object'&&module.exports)module.exports=api;else root.CareerReadiness=api;})(typeof window!=='undefined'?window:this,function(Profile,profile){
 'use strict';
 const unique=items=>[...new Set(items.filter(x=>typeof x==='string'&&x.trim()))];
 function assess(job,preparation=null,{now=new Date().toISOString()}={}){
  const workflow=job.workflow||{},issues=[...(workflow.holds||[]),...(preparation?.holds||[])];
  if(job.cec_hold||job.scope_decision==='hold')issues.push(job.scope_reason||job.cec_note||'Resolve the saved eligibility hold.');
  const deadlineUtc=workflow.deadlineUtc||job.deadline_utc||null,checked=job.vacancy_audit?.checked_at||job.checked_at||job.checked||null,today=new Intl.DateTimeFormat('en-CA',{timeZone:'America/Toronto',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date(now)),deadlineDay=typeof job.deadline==='string'&&/^\d{4}-\d\d-\d\d$/.test(job.deadline)&&Number.isFinite(Date.parse(job.deadline+'T12:00:00Z'))&&new Date(job.deadline+'T12:00:00Z').toISOString().slice(0,10)===job.deadline?job.deadline:null,elapsed=deadlineUtc&&Date.parse(deadlineUtc)<=Date.parse(now)||deadlineDay&&deadlineDay<today;
  if(['expired','closed'].includes(job.vacancy_audit?.state)||job.state==='expired')issues.push('The saved vacancy observation reports closure/expiry. Recheck the employer source before applying.');
  if(elapsed)issues.push('The recorded employer deadline has elapsed. Recheck the exact posting before applying.');
  if(preparation){
   for(const q of preparation.requirements||[])if(q.importance==='essential'&&q.status!=='supported')issues.push(q.wording+': '+q.status);
   for(const g of preparation.gates||[])if(g.status!=='supported')issues.push(g.category+': '+g.reason);
  }
  const candidateFactImpacts=Profile&&profile?Profile.impacts(preparation,profile):[];issues.push(...candidateFactImpacts.filter(i=>i.needsReconciliation).map(i=>'Current candidate fact needs reconciliation: '+i.reason));
  const holds=unique(issues);
  const checks=['qualifications','location','employee terms','authorization','NOC/CEC','history'].map(category=>{const gate=preparation?.gates?.find(g=>g.category===category);return {category,status:gate?.status||'unresolved',reason:gate?.reason||'No supported check is recorded.',sourceIds:gate?.sourceIds||[]};});
  checks.unshift({category:'availability',status:['expired','closed'].includes(job.vacancy_audit?.state)||job.state==='expired'?'held':!checked||job.access_blocked||job.vacancy_audit?.state==='unverified'?'unresolved':'dated observation only',reason:checked?'Last recorded posting observation: '+checked+'. Recheck the employer source.':'No dated employer observation is recorded.',sourceIds:workflow.sourceRefs||[]},{category:'deadline',status:elapsed?'held':deadlineUtc||deadlineDay?'dated observation only':'unresolved',reason:deadlineUtc||job.deadline||'No deadline is recorded.',sourceIds:workflow.sourceRefs||[]});
  checks.push({category:'form',status:workflow.form==='verified'?'recorded verified':'unresolved',reason:'Check current final questions, limits, required formats and parser fields separately from PDF review.',sourceIds:workflow.sourceRefs||[]},{category:'artifacts',status:preparation?.documents?.length&&preparation.documents.every(d=>preparation.reviews?.some(r=>r.documentId===d.id&&r.sha256===d.sha256&&r.factualStatus==='passed'&&r.visualStatus==='passed'))?'recorded reviews; check current evidence':'unresolved',reason:'Review binds exact file hashes and every page. A passed PDF review does not check the employer form.',sourceIds:preparation?.reviews?.map(r=>r.receiptId)||[]});
  return {candidateFactImpacts,checks,state:holds.length?'held':preparation?.state||'needs review',holds,observations:workflow.observations||[],sourceRefs:workflow.sourceRefs||[],deadlineUtc,form:workflow.form||'unverified',limit:'Recorded evidence only. Availability, qualifications, final form, artifact review and submission are separate.'};
 }
 return {assess,unique};
});
