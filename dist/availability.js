(()=>{
'use strict';
const audit=window.VACANCY_AUDIT;
const attach=job=>{
 const observation=audit?.records[job.uid||job.career_uid||job.id];
 if(!observation)return;
 job.vacancy_audit=observation;
 for(const field of ['url','application_url']){
  const url=job[field]||'';
  if(!/jsessionid/i.test(url))continue;
  const match=url.match(/^https:\/\/(?:[a-z]+\.)?jobbank\.gc\.ca\/jobsearch\/jobposting\/\d+/i);
  if(match)job[field]=match[0];
 }
};
if(window.CAREER_DATA)for(const list of Object.values(window.CAREER_DATA))if(Array.isArray(list))list.forEach(attach);
if(window.PR_DATA)window.PR_DATA.jobs.forEach(attach);
const torontoDate=new Intl.DateTimeFormat('en-CA',{timeZone:'America/Toronto',year:'numeric',month:'2-digit',day:'2-digit'});
function passedDeadline(deadline,now){
 if(typeof deadline!=='string')return false;
 if(/^\d{4}-\d{2}-\d{2}$/.test(deadline)){
  const date=Date.parse(deadline+'T12:00:00Z');
  return Number.isFinite(date)&&new Date(date).toISOString().slice(0,10)===deadline&&deadline<torontoDate.format(now);
 }
 return /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?(?:Z|[+-]\d{2}:\d{2})$/.test(deadline)&&Date.parse(deadline)<=Number(now);
}
function expired(job,now=new Date()){
 const observation=job.vacancy_audit;
 if(observation?.state==='expired'||(!observation?.state&&job.state==='expired'))return true;
 return passedDeadline(observation?.deadline||job.deadline,now);
}
function fresh(job,now=new Date()){
 const checked=Date.parse(job.vacancy_audit?.checked_date||job.checked);
 const today=Date.parse(torontoDate.format(now));
 return !expired(job,now)&&checked<=today&&today-checked<=7*86400000;
}
window.VacancyAudit={
 fresh,
 label:job=>expired(job)?'Closed / expired':({advert_live:'Advert live',unverified:'Unable to verify'})[job.vacancy_audit?.state]||'Not checked',
 expired,
 live:job=>job.vacancy_audit?.state==='advert_live'&&!expired(job)
};
})();
