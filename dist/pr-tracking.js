(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.PRTracker=api;})(typeof window!=='undefined'?window:this,function(){
  'use strict';
  const KEY='daniel-pr-routes-records-v1', FORMAT='daniel-pr-routes', BAD=new Set(['__proto__','constructor','prototype']);
  const validTime=s=>typeof s==='string'&&/^\d{4}-\d\d-\d\dT/.test(s)&&Number.isFinite(Date.parse(s));
  function validate(value){
    if(!value||typeof value!=='object'||Array.isArray(value))throw Error('Invalid application records.');
    const clean={};
    for(const [id,r] of Object.entries(value)){
      if(BAD.has(id)||!/^PR-\d{3}$/.test(id)||!r||typeof r!=='object'||Array.isArray(r)||typeof r.applied!=='boolean'||!validTime(r.updated_at)||(r.applied&&!validTime(r.applied_at)))throw Error('Invalid application record.');
      clean[id]={applied:['closed','done'].includes(r.status)?false:r.applied,status:['closed','done'].includes(r.status)?r.status:r.applied?'applied':'pending',closed_at:validTime(r.closed_at)?r.closed_at:null,applied_at:validTime(r.applied_at)?new Date(r.applied_at).toISOString():null,updated_at:new Date(r.updated_at).toISOString()};
    }return clean;
  }
  function parse(raw){return raw===null?{}:validate(JSON.parse(raw));}
  function change(records,id,applied,now=new Date()){
    if(!/^PR-\d{3}$/.test(id)||typeof applied!=='boolean')throw Error('Invalid job update.');
    if(status(records,id)===(applied?'applied':'pending'))return records;
    return {...records,[id]:{...records[id],applied,status:applied?'applied':'pending',closed_at:null,applied_at:applied?now.toISOString():records[id]?.applied_at||null,updated_at:now.toISOString()}};
  }
  function status(records,id,job={}){
    const r=records[id]||{};
    if(r.status==='closed'||r.status==='done')return r.status;
    if(r.applied)return 'applied';
    if(job.done_marked_at&&!(r.status==='pending'&&validTime(r.updated_at)&&Date.parse(r.updated_at)>=Date.parse(job.done_marked_at)))return 'done';
    return 'pending';
  }
  function done(records,id,value,now=new Date()){
    if(!/^PR-\d{3}$/.test(id)||typeof value!=='boolean')throw Error('Invalid job update.');
    return {...records,[id]:{...records[id],applied:false,status:value?'done':'pending',closed_at:null,applied_at:records[id]?.applied_at||null,updated_at:now.toISOString()}};
  }
  function close(records,id,closed,now=new Date()){
    if(!/^PR-\d{3}$/.test(id))throw Error('Invalid job update.');
    return {...records,[id]:{...records[id],applied:false,status:closed?'closed':'pending',closed_at:closed?now.toISOString():null,applied_at:records[id]?.applied_at||null,updated_at:now.toISOString()}};
  }
  function merge(records,backup,known){
    if(!backup||backup.format!==FORMAT||backup.version!==1)throw Error('Choose a PR job routes backup. Career-search backups belong on the other dashboard.');
    const incoming=validate(backup.records),next={...records};let count=0;
    for(const [id,r] of Object.entries(incoming)){if(known.has(id)&&(!next[id]||Date.parse(r.updated_at)>Date.parse(next[id].updated_at))){next[id]=r;count++;}}
    return {records:next,count};
  }
  function rows(jobs,records,state){
    let out=jobs.filter(j=>state.view==='availability'||(state.view==='closed'?(status(records,j.id,j)==='closed'||j.vacancy_audit?.state==='expired'):status(records,j.id,j)===(['applied','done'].includes(state.view)?state.view:'pending'))&&(state.view!=='pending'||(!j.excluded_sales&&j.vacancy_audit?.state!=='expired')));
    const R=typeof module==='object'&&module.exports?require('./ranking.js'):window.CareerRanking;
    out=out.filter(j=>R.salaryPass(j,state.salary));
    const q=(state.query||'').trim().toLowerCase();
    out=out.filter(j=>(!q||[j.id,j.employer,j.title,j.noc,j.route,j.mode,j.match,j.gap].join(' ').toLowerCase().includes(q))&&(!state.route||j.route===state.route)&&(!state.location||j.location===state.location)&&(!state.fit||j.fit===state.fit)&&(!state.teer||String(j.teer)===state.teer));
    const priority={'Start here':0,'Check conditions':1,'Experience gap':2,'Licence required':3};
    return out.sort((a,b)=>state.sort==='salary'?R.compareSalary(a,b):state.sort==='priority'?R.score(b)-R.score(a)||a.id.localeCompare(b.id):state.sort==='employer'?a.employer.localeCompare(b.employer):state.sort==='recent'?(Date.parse(records[b.id]?.applied_at)||0)-(Date.parse(records[a.id]?.applied_at)||0)||a.id.localeCompare(b.id):(priority[a.fit]??4)-(priority[b.fit]??4)||a.id.localeCompare(b.id));
  }
  function label(r){return r?.applied&&validTime(r.applied_at)?new Intl.DateTimeFormat('en-CA',{timeZone:'America/Toronto',dateStyle:'medium',timeStyle:'short'}).format(new Date(r.applied_at))+' · Toronto time':'';}
  return {KEY,FORMAT,status,close,done,parse,validate,change,merge,rows,label,validTime};
});
