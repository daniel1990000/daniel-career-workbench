(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.CareerReadiness=api;})(typeof window!=='undefined'?window:this,function(){
 'use strict';
 const unique=items=>[...new Set(items.filter(x=>typeof x==='string'&&x.trim()))];
 function assess(job,preparation=null,{now=new Date().toISOString()}={}){
  const workflow=job.workflow||{},issues=[...(workflow.holds||[]),...(preparation?.holds||[])];
  if(job.cec_hold||job.scope_decision==='hold')issues.push(job.scope_reason||job.cec_note||'Resolve the saved eligibility hold.');
  if(workflow.deadlineUtc&&Date.parse(workflow.deadlineUtc)<=Date.parse(now))issues.push('The recorded employer deadline has elapsed. Recheck the exact posting before applying.');
  if(preparation){
   for(const q of preparation.requirements||[])if(q.importance==='essential'&&q.status!=='supported')issues.push(q.wording+': '+q.status);
   for(const g of preparation.gates||[])if(g.status!=='supported')issues.push(g.category+': '+g.reason);
  }
  const holds=unique(issues);
  return {state:holds.length?'held':preparation?.state||'needs review',holds,observations:workflow.observations||[],sourceRefs:workflow.sourceRefs||[],deadlineUtc:workflow.deadlineUtc||null,form:workflow.form||'unverified',limit:'Recorded evidence only. Availability, qualifications, final form, artifact review and submission are separate.'};
 }
 return {assess,unique};
});
