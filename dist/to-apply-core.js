(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.CareerJobList=api;})(typeof window!=='undefined'?window:this,function(){
'use strict';
const groups={'Consider':0,'Start here':0,'Next':1,'Verify first':1,'Hold':1,'Selective':2,'Stretch':2,'High stretch':2,'Deprioritize':2,'Optional':3,'Archive':4};
// Query parameters and fragments may identify distinct ATS requisitions.
const normalizedURLs=new Map();
function normalizeURL(value){if(typeof value!=='string'||!value)return null;if(normalizedURLs.has(value))return normalizedURLs.get(value);let key=null;try{const u=new URL(value);if(/^https?:$/.test(u.protocol)){u.searchParams.sort();key=u.protocol+'//'+u.host.toLowerCase().replace(/^www\./,'')+u.pathname.replace(/\/$/,'')+u.search+u.hash;}}catch{}if(normalizedURLs.size>=8192)normalizedURLs.clear();normalizedURLs.set(value,key);return key;}
function delivered(a){return ['email_sent_receipt_unconfirmed','email_sent_verified'].includes(a.state)||(a.confirmedSubmitted===true&&['portal_submitted_receipt_confirmed','submitted_confirmed','historical_application_verified','historical_portal_submitted_receipt_confirmed_rejected'].includes(a.state));}
function responseEvents(a,activity){
 const events=(activity?.amendments||[]).filter(e=>e.uid===a.uid).map(e=>({...e,detail:e.detail||e.summary||(e.outcome==='rejected'?'Employer rejection recorded; original submission preserved.':undefined),type:e.type==='subsequent_employer_rejection'||(e.eventType==='employer_response'&&e.outcome==='rejected')?'employer_rejection':e.type})).filter(e=>['employer_rejection','video_interview_completed_user_confirmed','generic_employer_acknowledgement'].includes(e.type));
 if(a.state==='historical_portal_submitted_receipt_confirmed_rejected')events.push({type:'employer_rejection',employerResponseAt:a.latestResponseAt,recordedAt:a.checkedAt,detail:a.outcome,source:a.source});
 return events.sort((x,y)=>String(y.employerResponseAt||y.recordedAt||'').localeCompare(String(x.employerResponseAt||x.recordedAt||'')));
}
function presentation(a,activity){const rawTime=a.sentAt||a.submittedAt,time=typeof rawTime==='string'&&(/T\d\d:\d\d/.test(rawTime)||/^[A-Za-z]{3},.*\d\d:\d\d:\d\d [+-]\d{4}$/.test(rawTime))&&Number.isFinite(Date.parse(rawTime))?new Date(rawTime).toISOString():undefined;return {...a,sentAt:time,deliveryVerified:delivered(a),reconciliationObservedAt:activity?.checkedAt,confirmedSubmitted:!['email_sent_receipt_unconfirmed','email_sent_verified'].includes(a.state)&&a.confirmedSubmitted===true,responseEvents:responseEvents(a,activity)};}
function matchesActivity(job,a){return ((typeof job.uid==='string'&&job.uid.length>0&&(a.uid===job.uid||a.browserUID===job.uid||(a.relatedUIDs||[]).includes(job.uid)))||[job.url,job.application_url,job.employerUrl].some(u=>{const key=normalizeURL(u);return key&&(a.urls||[a.url]).some(v=>key===normalizeURL(v));}));}
function protectedActivity(job,activity){return (activity?.records||[]).find(a=>(a.doNotRepeat===true||/submit.*unconfirmed|unconfirmed.*submission/.test(a.state||''))&&matchesActivity(job,a));}
function emailActivity(job,activity){return (activity?.records||[]).find(a=>delivered(a)&&matchesActivity(job,a));}
function withEmailActivity(jobs,activity){
 const relevant=(activity?.records||[]).filter(a=>delivered(a)||responseEvents(a,activity).length);
 const rows=jobs.map(j=>{const a=relevant.find(a=>matchesActivity(j,a));return a?{...j,[delivered(a)?'email_activity':'response_activity']:presentation(a,activity)}:j;});
 for(const raw of relevant)if(!rows.some(j=>j.uid===(raw.browserUID||raw.uid))){const a=presentation(raw,activity);rows.push({uid:a.browserUID||a.uid,activity_uid:a.uid,employer:a.employer,title:a.title,url:a.url,kind:a.deliveryVerified?(a.confirmedSubmitted?'portal':'email'):'historical_response',cohort:a.deliveryVerified?'Applications sent':'Historical employer responses',...(a.deliveryVerified?{email_activity:a}:{response_activity:a,initial_record:{applied:false},initial_stage:'Prior application history'})});}
 return rows;
}
function reconcileEmails(jobs,records,tracker){
 const next={...records};
 for(const j of jobs){const a=j.email_activity||j.response_activity,r=tracker.record(j,next);
  const observedAt=a&&(a.sentAt||a.checkedAt||a.recordedAt||a.updatedAt||a.reconciliationObservedAt);
  if(!a||['closed','done'].includes(r.status))continue;
  const newerThan=time=>tracker.validTime(r.updated_at)&&Date.parse(r.updated_at)>=Date.parse(time);
  if(a.deliveryVerified&&tracker.validTime(observedAt)&&!tracker.isApplied(j,next)&&!['Rejected','Withdrawn'].includes(r.stage)&&!newerThan(observedAt))
   next[j.uid]={...r,status:'applied',applied:true,stage:a.confirmedSubmitted?'Submitted':'Email sent',...(tracker.validTime(a.sentAt)?{applied_at:a.sentAt}:{}),updated_at:observedAt};
  const event=(a.responseEvents||[]).find(e=>['employer_rejection','video_interview_completed_user_confirmed'].includes(e.type));
  const eventTime=event&&(tracker.validTime(event.employerResponseAt)?event.employerResponseAt:event.recordedAt);
  if(!event||!tracker.validTime(eventTime)||newerThan(eventTime)||['Accepted','Withdrawn','Offer'].includes(r.stage))continue;
  if(event.type==='video_interview_completed_user_confirmed'&&r.stage==='Rejected')continue;
  const rejected=event.type==='employer_rejection';
  const wasApplied=a.deliveryVerified||tracker.isApplied(j,next);
  next[j.uid]={...tracker.record(j,next),status:wasApplied?'applied':(r.status||'pending'),applied:wasApplied,stage:rejected?'Rejected':'Interviewing',next_action:rejected?'Employer declined or filled the role; do not repeat.':'Video interview completed; await employer outcome. Significant lag was reported.',...(rejected&&tracker.validTime(event.employerResponseAt)?{last_response_date:event.employerResponseAt.slice(0,10)}:{}),updated_at:eventTime};
 }
 return next;
}

function compare(a,b){return (groups[a.browseDecision]??2)-(groups[b.browseDecision]??2)||Number(!!b.latest_refresh)-Number(!!a.latest_refresh)||((b.browseScore?.total??-1)-(a.browseScore?.total??-1))||(a.browsePriority??9999)-(b.browsePriority??9999)||(a.hunt_lead?1:0)-(b.hunt_lead?1:0)||a.employer.localeCompare(b.employer)||a.title.localeCompare(b.title);}
// Filter presentation only: never edits application records or source evidence.
function queueReason(j){
 if(/cineplex/i.test(j.employer||'')||(/olive garden/i.test(j.employer||'')&&/vaughan/i.test(j.location||'')))return 'Excluded employer/location.';
 if(j.excluded_sales)return 'Sales route previously set aside.';
 if(j.vacancy_audit?.state==='unverified')return 'Current source availability needs verification.';
 const pay=String(j.pay||'');
 // Only explicit annual CAD/default-$ ranges. Unknown, hourly, estimated,
 // variable compensation and other currencies remain questions, not exclusions.
 if(/(?:annual|per year|\/year|\/yr|yearly)/i.test(pay)&&!/(?:USD|US\$|OTE|estimated|total compensation|GBP|EUR)/i.test(pay)){
  const base=pay.split(/\b(?:plus|bonus|commission)\b/i)[0];
  const amounts=[...base.matchAll(/(?:C?\$|CAD\s*)?\s*(\d{2,3}(?:,\d{3})|\d{5,6}|\d{2,3}(?:\.\d+)?\s*k)\b/gi)].map(m=>Number(m[1].replace(/[,k\s]/gi,''))*(/k/i.test(m[1])?1000:1));
  if(amounts.length&&Math.max(...amounts)<50000)return 'Advertised annual pay is below your C$50,000 floor.';
 }
 if(['Deprioritize','Archive','Optional','Optional income','High stretch','Stretch','Selective'].includes(j.browseDecision))return 'Selective or lower-fit research; review separately.';
 if(j.hunt_lead)return 'Research lead: inspect the full advert and establish a tracked application record first.';
 return '';
}
function queue(jobs,hunt,scope,matches,handled,activity,options={}){
 const selected=new Set([...(scope.active_uids||[]),...(scope.hold_uids||[]),...Object.keys(matches.rankings||{})]),byUID=new Map(jobs.map(j=>[j.uid,j])),rows=new Map();
 function tracked(j,lead){const rank=matches.rankings?.[j.uid]||j.priority_review;return {...j,hunt_review:lead?.review,browseDecision:rank?.decision||lead?.review?.decision||j.priority||'Verify first',browsePriority:rank?.fitRank||lead?.review?.priority||j.scope_rank||9999,browseReason:rank?.reason||lead?.review?.reason||j.reason||j.summary,browseGap:rank?.gap||lead?.review?.biggestGap||j.gap,browseKey:j.uid};}
 for(const j of jobs)if((options.allTracked||selected.has(j.uid))&&!handled(j)&&!protectedActivity(j,activity))rows.set(j.uid,tracked(j));
 for(const lead of hunt.leads||[]){
  if(lead.review?.decision==='Archive'||options.unavailable?.(lead)||emailActivity(lead,activity)||protectedActivity(lead,activity))continue;
  const known=byUID.get(matches.byKey?.[lead.key]);
  if(known){if(!handled(known)&&!protectedActivity(known,activity))rows.set(known.uid,tracked(known,lead));continue;}
  rows.set(lead.key,{hunt_lead:lead,browseKey:lead.key,browseDecision:lead.review?.decision||'Verify first',browsePriority:lead.review?.priority??9999,browseReason:lead.review?.reason,browseGap:lead.review?.biggestGap,title:lead.title,employer:lead.employer,location:lead.location,deadline:lead.deadline||undefined,url:lead.url,application_url:lead.employerUrl||lead.url,priority:lead.review?.decision,eligibility:lead.review?.decision,reason:lead.review?.reason,gap:lead.review?.biggestGap,kind:'discovery',cohort:'Saved job leads',checked:lead.checkedAt?.slice(0,10)});
 }
 return [...rows.values()].sort(compare);
}
function postingKey(value){
 try{
  const url=new URL(value),host=url.hostname,path=url.pathname;
  const workday=/\.myworkdayjobs\.com$/.test(host)&&path.match(/_([A-Z]+-?[A-Z0-9-]+)(?:\/apply)?\/?$/i)?.[1];
  if(workday)return 'workday:'+host.split('.')[0]+':'+workday.toLowerCase();
  const jobBank=/(^|\.)jobbank\.gc\.ca$/.test(host)&&path.match(/\/jobsearch\/jobposting\/(\d+)/)?.[1];
  if(jobBank)return 'jobbank:'+jobBank;
  const indeed=/(^|\.)indeed\.com$/.test(host)&&url.searchParams.get('jk');
  if(indeed)return 'indeed:'+indeed;
  const linkedin=/(^|\.)linkedin\.com$/.test(host)&&path.match(/\/jobs\/view\/(?:[^/]+-)?(\d+)\/?$/)?.[1];
  if(linkedin)return 'linkedin:'+linkedin;
  return normalizeURL(value);
 }catch{return null;}
}
function distinct(jobs,handled=[]){
 const keys=job=>[...new Set([job.url,job.application_url].map(postingKey).filter(Boolean))];
 const seen=new Set(handled.flatMap(keys));
 const ordered=[...jobs].sort((a,b)=>(a.current_priority||9999)-(b.current_priority||9999)||Number(Boolean(a.hunt_lead))-Number(Boolean(b.hunt_lead)));
 const keep=new Set();
 for(const job of ordered){
  const ids=keys(job);
  if(ids.some(key=>seen.has(key)))continue;
  ids.forEach(key=>seen.add(key));
  keep.add(job);
 }
 return jobs.filter(job=>keep.has(job));
}
return {queue,queueReason,compare,emailActivity,withEmailActivity,reconcileEmails,distinct,protectedActivity};
});
