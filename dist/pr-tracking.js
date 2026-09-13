(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.PRTracker=api;})(typeof window!=='undefined'?window:this,function(){
  'use strict';
  const KEY='daniel-pr-routes-records-v1', FORMAT='daniel-pr-routes', BAD=new Set(['__proto__','constructor','prototype']);
  const validTime=s=>typeof s==='string'&&/^\d{4}-\d\d-\d\dT/.test(s)&&Number.isFinite(Date.parse(s));
  function validate(value){
    if(!value||typeof value!=='object'||Array.isArray(value))throw Error('Invalid application records.');
    const clean={};
    for(const [id,r] of Object.entries(value)){
      if(BAD.has(id)||!/^PR-\d{3}$/.test(id)||!r||typeof r!=='object'||Array.isArray(r)||typeof r.applied!=='boolean'||!validTime(r.updated_at)||(r.applied&&!validTime(r.applied_at)))throw Error('Invalid application record.');
      clean[id]={applied:r.applied,applied_at:r.applied?new Date(r.applied_at).toISOString():null,updated_at:new Date(r.updated_at).toISOString()};
    }return clean;
  }
  function parse(raw){return raw===null?{}:validate(JSON.parse(raw));}
  function change(records,id,applied,now=new Date()){
    if(!/^PR-\d{3}$/.test(id)||typeof applied!=='boolean')throw Error('Invalid job update.');
    if(Boolean(records[id]?.applied)===applied)return records;
    return {...records,[id]:{applied,applied_at:applied?now.toISOString():null,updated_at:now.toISOString()}};
  }
  function merge(records,backup,known){
    if(!backup||backup.format!==FORMAT||backup.version!==1)throw Error('Choose a PR job routes backup. Career-search backups belong on the other dashboard.');
    const incoming=validate(backup.records),next={...records};let count=0;
    for(const [id,r] of Object.entries(incoming)){if(known.has(id)&&(!next[id]||Date.parse(r.updated_at)>Date.parse(next[id].updated_at))){next[id]=r;count++;}}
    return {records:next,count};
  }
  function rows(jobs,records,state){
    let out=jobs.filter(j=>Boolean(records[j.id]?.applied)===(state.view==='applied'));
    const q=(state.query||'').trim().toLowerCase();
    out=out.filter(j=>(!q||[j.id,j.employer,j.title,j.noc,j.route,j.mode,j.match,j.gap].join(' ').toLowerCase().includes(q))&&(!state.route||j.route===state.route)&&(!state.location||j.location===state.location)&&(!state.fit||j.fit===state.fit)&&(!state.teer||String(j.teer)===state.teer));
    const priority={'Start here':0,'Check conditions':1,'Experience gap':2,'Licence required':3};
    return out.sort((a,b)=>state.sort==='employer'?a.employer.localeCompare(b.employer):state.sort==='recent'?(Date.parse(records[b.id]?.applied_at)||0)-(Date.parse(records[a.id]?.applied_at)||0)||a.id.localeCompare(b.id):(priority[a.fit]??4)-(priority[b.fit]??4)||a.id.localeCompare(b.id));
  }
  function label(r){return r?.applied&&validTime(r.applied_at)?new Intl.DateTimeFormat('en-CA',{timeZone:'America/Toronto',dateStyle:'medium',timeStyle:'short'}).format(new Date(r.applied_at))+' · Toronto time':'';}
  return {KEY,FORMAT,parse,validate,change,merge,rows,label,validTime};
});
