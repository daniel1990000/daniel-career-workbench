(()=>{
'use strict';
const A=window.VACANCY_AUDIT;
const attach=j=>{const a=A.records[j.uid||j.career_uid||j.id];if(a){j.vacancy_audit=a;for(const field of ['url','application_url']){const u=j[field]||'';if(/jsessionid/i.test(u)){const m=u.match(/^https:\/\/(?:[a-z]+\.)?jobbank\.gc\.ca\/jobsearch\/jobposting\/\d+/i);if(m)j[field]=m[0];}}}};
if(window.CAREER_DATA)for(const list of Object.values(window.CAREER_DATA))if(Array.isArray(list))list.forEach(attach);
if(window.PR_DATA)window.PR_DATA.jobs.forEach(attach);
window.VacancyAudit={label:j=>({advert_live:'Advert live',expired:'Closed / expired',unverified:'Unable to verify'})[j.vacancy_audit?.state]||'Not checked',expired:j=>j.vacancy_audit?.state==='expired',live:j=>j.vacancy_audit?.state==='advert_live'};
})();
