(function(root,factory){
  'use strict';
  const api=factory();
  if(typeof module==='object'&&module.exports)module.exports=api;
  else root.CareerTracker=api;
})(typeof globalThis!=='undefined'?globalThis:this,function(){
  'use strict';
  const KEY='daniel-career-search-records-v1';
  const TIMEZONE='America/Toronto';
  const APPLIED_STAGES=new Set(['Completed (user reported)','Submitted','Screen invited','Interviewing','Test','Offer','Accepted','Rejected','Withdrawn']);
  const STRING_FIELDS=new Set(['status','closed_at','stage','submitted_date','email','receipt','first_screen_date','last_response_date','interview_dates','test_date','offer_date','outcome','contact_route','document_version','next_action','next_due','feedback','notes','updated_at','applied_at','applied_timezone']);
  const object=v=>v!==null&&typeof v==='object'&&!Array.isArray(v);
  const validUID=s=>/^[a-f0-9]{20}$/.test(s);
  function validDay(s){
    if(!/^\d{4}-\d{2}-\d{2}$/.test(s||''))return false;
    const date=new Date(s+'T12:00:00Z');
    return Number.isFinite(date.getTime())&&date.toISOString().slice(0,10)===s;
  }
  function validTime(s){return typeof s==='string'&&/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}/.test(s)&&Number.isFinite(Date.parse(s));}
  function parseRecords(raw){
    const data=JSON.parse(raw||'{}');
    if(!object(data))throw Error('Saved application records could not be read.');
    const result={};
    for(const [uid,value] of Object.entries(data))if(validUID(uid)&&object(value))result[uid]=value;
    return result;
  }
  function record(job,records){return {stage:job.initial_stage||'Previously found',...(job.initial_record||{}),...(records[job.uid]||{})};}
  function isApplied(job,records){
    const r=record(job,records);
    if(r.status==='closed'||r.status==='done')return false;
    if(typeof r.applied==='boolean')return r.applied;
    return validDay(r.submitted_date)||APPLIED_STAGES.has(r.stage);
  }
  function dateLabel(day){return validDay(day)?new Intl.DateTimeFormat('en-CA',{day:'numeric',month:'short',year:'numeric',timeZone:'UTC'}).format(new Date(day+'T12:00:00Z')):'';}
  function timeLabel(iso){return validTime(iso)?new Intl.DateTimeFormat('en-CA',{day:'numeric',month:'short',year:'numeric',hour:'numeric',minute:'2-digit',hour12:true,timeZone:TIMEZONE}).format(new Date(iso))+' · Toronto':'';}
  function appliedLabel(job,records){
    if(!isApplied(job,records))return '';
    const r=record(job,records);
    if(validTime(r.applied_at))return timeLabel(r.applied_at);
    if(validDay(r.submitted_date))return dateLabel(r.submitted_date)+' · time not recorded';
    return r.stage==='Completed (user reported)'?'Reported completed · date not recorded':'Applied · date not recorded';
  }
  function appliedOrder(job,records){
    if(!isApplied(job,records))return 0;
    const r=record(job,records);
    return validTime(r.applied_at)?Date.parse(r.applied_at):validDay(r.submitted_date)?Date.parse(r.submitted_date+'T12:00:00Z'):0;
  }
  function withApplied(records,job,checked,now=new Date()){
    if(typeof checked!=='boolean'||!validUID(job.uid))throw Error('Invalid application update.');
    const stamp=now.toISOString();
    const r={...(records[job.uid]||{}),applied:checked,status:checked?'applied':'pending',closed_at:null,updated_at:stamp};
    if(checked){r.applied_at=stamp;r.applied_timezone=TIMEZONE;}
    return {...records,[job.uid]:r};
  }
  function isClosed(job,records){return record(job,records).status==='closed';}
  function isDone(job,records){
    if(isApplied(job,records)||isClosed(job,records))return false;
    const r=records[job.uid]||{};
    if(r.status==='done')return true;
    if(r.status==='pending'&&validTime(r.updated_at)&&validTime(job.done_marked_at)&&Date.parse(r.updated_at)>=Date.parse(job.done_marked_at))return false;
    return !!job.done_marked_at;
  }
  function withDone(records,job,done,now=new Date()){
    if(typeof done!=='boolean'||!validUID(job.uid))throw Error('Invalid status update.');
    return {...records,[job.uid]:{...(records[job.uid]||{}),status:done?'done':'pending',applied:false,closed_at:null,updated_at:now.toISOString()}};
  }
  function withClosed(records,job,closed,now=new Date()){
    if(typeof closed!=='boolean'||!validUID(job.uid))throw Error('Invalid status update.');
    const stamp=now.toISOString();
    return {...records,[job.uid]:{...(records[job.uid]||{}),status:closed?'closed':'pending',applied:false,closed_at:closed?stamp:null,updated_at:stamp}};
  }
  function persist(storage,next){storage.setItem(KEY,JSON.stringify(next));return next;}
  function mergeBackup(records,data,knownUIDs){
    if(!object(data)||data.format!=='daniel-career-tracker'||![1,2].includes(data.version)||!object(data.records))throw Error('Choose a backup exported from this dashboard.');
    const next={...records};let imported=0,kept=0;
    for(const [uid,value] of Object.entries(data.records)){
      if(!validUID(uid)||!object(value)||!knownUIDs.has(uid))continue;
      const clean={};
      for(const [key,val] of Object.entries(value)){
        if(key==='closed_at'&&val===null)clean.closed_at=null;
        else if(key==='applied'&&typeof val==='boolean')clean.applied=val;
        else if(STRING_FIELDS.has(key)&&typeof val==='string'&&val.length<=12000)clean[key]=val;
      }
      if(clean.applied_at&&!validTime(clean.applied_at))delete clean.applied_at;
      if(clean.updated_at&&!validTime(clean.updated_at))delete clean.updated_at;
      if(clean.closed_at&&!validTime(clean.closed_at))delete clean.closed_at;
      if(clean.status&&!['applied','pending','closed','done'].includes(clean.status))delete clean.status;
      if(!Object.keys(clean).length)continue;
      const local=records[uid]||{};
      if(validTime(local.updated_at)&&(!validTime(clean.updated_at)||Date.parse(local.updated_at)>Date.parse(clean.updated_at))){kept++;continue;}
      if(typeof clean.applied!=='boolean'&&(clean.stage||clean.submitted_date)&&typeof local.applied==='boolean'){
        clean.applied=validDay(clean.submitted_date)||APPLIED_STAGES.has(clean.stage);
        clean.applied_at='';clean.applied_timezone='';
      }
      if(!clean.status && (typeof clean.applied==='boolean'||clean.stage||clean.submitted_date)){clean.status=(typeof clean.applied==='boolean'?clean.applied:validDay(clean.submitted_date)||APPLIED_STAGES.has(clean.stage))?'applied':'pending';clean.closed_at=null;}
      if(clean.status==='closed'||clean.status==='done')clean.applied=false;
      next[uid]={...local,...clean};imported++;
    }
    return {records:next,imported,kept};
  }
  return {KEY,TIMEZONE,parseRecords,record,isApplied,isClosed,isDone,withDone,withClosed,validDay,validTime,dateLabel,timeLabel,appliedLabel,appliedOrder,withApplied,persist,mergeBackup};
});
