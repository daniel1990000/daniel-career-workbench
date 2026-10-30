(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.CareerJobList=api;})(typeof window!=='undefined'?window:this,function(){
'use strict';
const groups={'Consider':0,'Start here':0,'Next':1,'Verify first':1,'Hold':1,'Selective':2,'Stretch':2,'High stretch':2,'Deprioritize':2,'Optional':3,'Archive':4};
// Query parameters and fragments may identify distinct ATS requisitions.
function normalizeURL(value){try{const u=new URL(value);if(!/^https?:$/.test(u.protocol))return null;u.searchParams.sort();return u.protocol+'//'+u.host.toLowerCase().replace(/^www\./,'')+u.pathname.replace(/\/$/,'')+u.search+u.hash;}catch{return null;}}
function delivered(a){return a.state==='email_sent_receipt_unconfirmed'||(a.state==='portal_submitted_receipt_confirmed'&&a.confirmedSubmitted===true);}
function emailActivity(job,activity){return (activity?.records||[]).find(a=>delivered(a)&&((typeof job.uid==='string'&&job.uid.length>0&&(a.uid===job.uid||(a.relatedUIDs||[]).includes(job.uid)))||[job.url,job.application_url,job.employerUrl].some(u=>{const key=normalizeURL(u);return key&&(a.urls||[a.url]).some(v=>key===normalizeURL(v));})));}
function withEmailActivity(jobs,activity){
 const rows=jobs.map(j=>{const a=emailActivity(j,activity);return a?{...j,email_activity:a}:j;});
 for(const a of activity?.records||[])if(delivered(a)&&!rows.some(j=>j.uid===a.uid))rows.push({uid:a.uid,employer:a.employer,title:a.title,url:a.url,kind:a.confirmedSubmitted?'portal':'email',cohort:'Applications sent',email_activity:a});
 return rows;
}
function reconcileEmails(jobs,records,tracker){
 const next={...records};
 for(const j of jobs){const a=j.email_activity,r=tracker.record(j,records);
  if(!a||!tracker.validTime(a.sentAt)||['closed','done'].includes(r.status)||tracker.isApplied(j,records)||['Rejected','Withdrawn'].includes(r.stage))continue;
  if(tracker.validTime(r.updated_at)&&Date.parse(r.updated_at)>=Date.parse(a.sentAt))continue;
  next[j.uid]={...r,status:'applied',applied:true,stage:a.confirmedSubmitted?'Submitted':'Email sent',applied_at:a.sentAt,updated_at:a.sentAt};
 }
 return next;
}
function compare(a,b){return (groups[a.browseDecision]??2)-(groups[b.browseDecision]??2)||((b.browseScore?.total??-1)-(a.browseScore?.total??-1))||(a.browsePriority??9999)-(b.browsePriority??9999)||(a.hunt_lead?1:0)-(b.hunt_lead?1:0)||a.employer.localeCompare(b.employer)||a.title.localeCompare(b.title);}
// Filter presentation only: never edits application records or source evidence.
function queueReason(j){
 if(/cineplex/i.test(j.employer||'')||(/olive garden/i.test(j.employer||'')&&/vaughan/i.test(j.location||'')))return 'Excluded employer/location.';
 if(j.excluded_sales)return 'Sales route previously set aside.';
 const pay=String(j.pay||'');
 // Only explicit annual CAD/default-$ ranges. Unknown, hourly, estimated,
 // variable compensation and other currencies remain questions, not exclusions.
 if(/(?:annual|per year|\/year|\/yr|yearly)/i.test(pay)&&!/(?:USD|US\$|OTE|estimated|total compensation|GBP|EUR)/i.test(pay)){
  const base=pay.split(/\b(?:plus|bonus|commission)\b/i)[0];
  const amounts=[...base.matchAll(/(?:C?\$|CAD\s*)?\s*(\d{2,3}(?:,\d{3})|\d{5,6}|\d{2,3}(?:\.\d+)?\s*k)\b/gi)].map(m=>Number(m[1].replace(/[,k\s]/gi,''))*(/k/i.test(m[1])?1000:1));
  if(amounts.length&&Math.max(...amounts)<=50000)return 'Advertised annual pay does not exceed your C$50,000 floor.';
 }
 if(['Deprioritize','Archive','Optional','Optional income','High stretch','Stretch','Selective'].includes(j.browseDecision))return 'Selective or lower-fit research; review separately.';
 if(j.hunt_lead)return 'Research lead: inspect the full advert and establish a tracked application record first.';
 return '';
}
function queue(jobs,hunt,scope,matches,handled,activity,options={}){
 const selected=new Set([...(scope.active_uids||[]),...(scope.hold_uids||[]),...Object.keys(matches.rankings||{})]),byUID=new Map(jobs.map(j=>[j.uid,j])),rows=new Map();
 function tracked(j,lead){const rank=matches.rankings?.[j.uid]||j.priority_review;return {...j,hunt_review:lead?.review,browseDecision:rank?.decision||lead?.review?.decision||j.priority||'Verify first',browsePriority:rank?.fitRank||lead?.review?.priority||j.scope_rank||9999,browseReason:rank?.reason||lead?.review?.reason||j.reason||j.summary,browseGap:rank?.gap||lead?.review?.biggestGap||j.gap,browseKey:j.uid};}
 for(const j of jobs)if((options.allTracked||selected.has(j.uid))&&!handled(j))rows.set(j.uid,tracked(j));
 for(const lead of hunt.leads||[]){
  if(lead.review?.decision==='Archive'||emailActivity(lead,activity))continue;
  const known=byUID.get(matches.byKey?.[lead.key]);
  if(known){if(!handled(known))rows.set(known.uid,tracked(known,lead));continue;}
  rows.set(lead.key,{hunt_lead:lead,browseKey:lead.key,browseDecision:lead.review?.decision||'Verify first',browsePriority:lead.review?.priority??9999,browseReason:lead.review?.reason,browseGap:lead.review?.biggestGap,title:lead.title,employer:lead.employer,location:lead.location,url:lead.url,application_url:lead.employerUrl||lead.url,priority:lead.review?.decision,eligibility:lead.review?.decision,reason:lead.review?.reason,gap:lead.review?.biggestGap,kind:'discovery',cohort:'Saved job leads',checked:lead.checkedAt?.slice(0,10)});
 }
 return [...rows.values()].sort(compare);
}
return {queue,queueReason,compare,emailActivity,withEmailActivity,reconcileEmails};
});
