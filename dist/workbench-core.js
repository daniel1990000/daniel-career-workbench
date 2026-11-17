(function(root,factory){
  'use strict';
  const api=factory(typeof module==='object'&&module.exports?require('./readiness-core.js'):root.CareerReadiness);
  if(typeof module==='object'&&module.exports)module.exports=api;
  else root.CareerWorkbench=api;
})(typeof window!=='undefined'?window:this,function(Readiness){
  'use strict';
  const GROUPS=['jobs','history','held','completed','imports','additions','weekend','blue','expansion','september26','october05','october06','october10','october13','october16','october17','reviewed','october22'];
  const day=value=>typeof value==='string'&&/^\d{4}-\d{2}-\d{2}$/.test(value)&&Number.isFinite(Date.parse(value+'T12:00:00Z'))&&new Date(value+'T12:00:00Z').toISOString().slice(0,10)===value?value:null;
  function today(now=new Date()){return new Intl.DateTimeFormat('en-CA',{timeZone:'America/Toronto',year:'numeric',month:'2-digit',day:'2-digit'}).format(now);}
  function daysBetween(a,b){return (Date.parse(b+'T12:00:00Z')-Date.parse(a+'T12:00:00Z'))/86400000;}
  function rows(data,scope){return [...new Map(GROUPS.flatMap(k=>data[k]||[]).map(j=>[j.uid,{...j,...scope.annotations?.[j.uid]}])).values()];}
  function sourceDate(job){return day(job.vacancy_audit?.checked_date)||day(job.vacancy_audit?.checked_at?.slice(0,10))||day(job.checked_at?.slice(0,10))||day(job.checked);}
  function stateFor(job,records,tracker){
    const record=tracker.record(job,records);
    // Closing or setting aside a record must not erase an earlier submission.
    const submitted=tracker.isApplied(job,records)||tracker.validDay(record.submitted_date)||tracker.validTime(record.applied_at)||['Submitted','Screen invited','Interviewing','Test','Offer','Accepted','Rejected','Withdrawn','Completed (user reported)'].includes(record.stage);
    return {record,submitted,handled:tracker.isApplied(job,records)||tracker.isClosed(job,records)||tracker.isDone(job,records)};
  }
  function plan(jobs,scope,records,tracker,{asOf=today(),freshDays=7,preparation={}}={}){
    if(!day(asOf))throw Error('A real calendar date is required.');
    const active=new Set(scope.active_uids),holds=new Set(scope.hold_uids);
    const result={review:[],verify:[],followup:[],waiting:[],excluded:0,asOf,freshDays};
    for(const job of jobs){
      const {record,submitted,handled}=stateFor(job,records,tracker);
      const terminal=tracker.isClosed(job,records)||tracker.isDone(job,records)||['Rejected','Withdrawn','Offer','Accepted'].includes(record.outcome)||['Rejected','Withdrawn','Accepted'].includes(record.stage);
      const explicitDue=day(record.next_due);
      if(!terminal&&(submitted||active.has(job.uid)||holds.has(job.uid))&&explicitDue&&explicitDue<=asOf&&(submitted||record.next_action?.trim())){result.followup.push({job,task:record.next_action||'Review the next recorded action',reason:'Your recorded task is due '+explicitDue+'. Check the latest employer response and contact restrictions.',due:explicitDue,record});continue;}
      if(submitted){
        if(tracker.isClosed(job,records)||tracker.isDone(job,records)||['Rejected','Withdrawn','Offer','Accepted'].includes(record.outcome)||['Rejected','Withdrawn','Accepted'].includes(record.stage))continue;
        const due=day(record.next_due);
        if(due&&due<=asOf)result.followup.push({job,task:record.next_action||'Review the next recorded action',reason:'Your recorded task is due '+due+'. Check the latest employer response and contact restrictions.',due,record});
        else result.waiting.push({job,record,due});
        continue;
      }
      if(handled)continue;
      if(!active.has(job.uid)&&!holds.has(job.uid)){result.excluded++;continue;}
      const audit=job.vacancy_audit||{},deadline=day(job.deadline);
      if(audit.state==='expired'||job.state==='expired'||(deadline&&deadline<asOf))continue;
      const checked=sourceDate(job),age=checked?daysBetween(checked,asOf):null;
      const issues=Readiness?Readiness.assess(job,preparation[job.uid],{now:asOf===today()?new Date().toISOString():asOf+'T12:00:00Z'}).holds:[];
      if(holds.has(job.uid)||job.cec_hold||job.scope_decision==='hold')issues.push(job.scope_reason||job.cec_note||'Resolve the saved qualification or employment hold.');
      if(job.access_blocked||audit.state==='unverified')issues.push('Vacancy availability is unresolved.');
      if(age===null||age<0||age>freshDays)issues.push(checked?'Recheck the employer posting; last saved check '+checked+'.':'Record a dated employer-posting check.');
      if(job.duplicate_records?.length)issues.push('Check the linked duplicate records and any earlier submission.');
      if(!job.packet||!job.resume_path||(!job.no_cover&&!job.letter_path))issues.push('Read the full advert and prepare the required documents.');
      const item={job,checked,age,deadline,urgent:!!deadline&&daysBetween(asOf,deadline)<=3,issues,task:issues.length?'Resolve before applying':'Review application',reason:issues[0]||'Review the existing documents, essential requirements and live submission form.',gap:job.gap||job.cec_note||'Confirm all essential requirements against the full advert.'};
      result[issues.length?'verify':'review'].push(item);
    }
      const fitOrder=item=>Number.isFinite(item.job.priority_review?.fitRank)?item.job.priority_review.fitRank:(item.job.scope_rank||item.job.action_rank||item.job.rank||999);
      const compare=(a,b)=>fitOrder(a)-fitOrder(b)||Number(b.urgent)-Number(a.urgent)||(a.urgent&&b.urgent?a.deadline.localeCompare(b.deadline):0)||String(a.job.employer).localeCompare(String(b.job.employer))||a.job.uid.localeCompare(b.job.uid);
    result.review.sort(compare);
    // User-selected stretches remain visible without clearing their holds.
    result.verify.sort((a,b)=>Number(!!b.job.user_requested)-Number(!!a.job.user_requested)||compare(a,b));
    result.followup.sort((a,b)=>a.due.localeCompare(b.due)||a.job.uid.localeCompare(b.job.uid));
    result.actions=[...result.followup,...result.review,...result.verify];
    for(const [index,item] of result.actions.entries())item.priority=index+1;
    return result;
  }
  function packet(items,{asOf=today(),scanMeta=null,applicationRecords=null,historyProvenance='unknown',preparation={}}={}){
    return {schema:1,kind:'daniel-career-workbench-handoff',createdAt:new Date().toISOString(),asOf,historyProvenance,applicationHistory:historyProvenance==='browser'?'Selected browser statuses supplied; repeat-application checks still required.':'Browser history unknown; check before applying.',sourceStatus:'Saved dashboard summaries; inspect retained full adverts and original candidate evidence before accepting claims.',upstream:{workbenchVersion:30,policy:'career-evidence-v1'},instructions:[
      'Read CURRENT.md, AGENTS.md, the current candidate-profile version and authoring/Daniel_Spurr_Project_Instructions_v15.md. Earlier current_preferences.md is source history; use the later sourced corrections.',
      'Career-only scope: Toronto/GTA or Ontario-eligible Canada remote. Keep NOC, employee terms, immigration eligibility and candidate fit separate. Preserve holds and explicit user-selected stretches.',
      'Read the complete employer advert and current final application route. Search summaries and prepared PDFs do not establish eligibility or submission.',
      'Use code for identity, hashes, dates, deduplication and serialization. Use AI for short supported language. A larger model cannot replace missing evidence.',
      'Use only documented candidate examples allowed by v15. Preserve exclusions. Do not expand skills, duties, experience or qualifications to match a vacancy.',
      'Reuse unchanged evidence only with its exact source, date and hash. Inspect originals when a compact handoff is incomplete. Reconcile uncertain writes by readback before retrying.',
      'Check final claims against source evidence; independently inspect every page of every newly generated PDF. Bind review receipts to exact file hashes and page numbers. Rendering alone is not review.',
      'Return findings, unresolved gates, original references and a next action for each exact UID. Prepared and submitted are separate. Do not send messages or submit applications.',
      'Measure the full work session including checks and corrections. Report tokens and costs only from actual usage and explicit rates; otherwise leave them unknown.'
    ],scanMeta,cases:items.map(({job,task,issues=[],reason,gap,due})=>({due:due||null,readiness:Readiness?Readiness.assess(job,preparation[job.uid]):null,uid:job.uid,selectedApplicationStatus:historyProvenance==='browser'&&applicationRecords?Object.fromEntries(['status','applied','stage','submitted_date','applied_at','outcome','document_version','updated_at'].filter(k=>Object.hasOwn(applicationRecords[job.uid]||{},k)).map(k=>[k,applicationRecords[job.uid][k]])):null,employer:job.employer,title:job.title,requisition:job.requisition||null,url:job.url,applicationUrl:job.application_url||null,sourceUrls:job.source_urls||[],sourceStatus:job.source_status||null,sourceType:job.source_type||null,sourceCheckedAt:job.checked_at||null,location:job.location||null,employment:job.employment||null,mode:job.mode||null,pay:job.pay||null,formNote:job.form_note||null,applicationNote:job.application_note||null,checked:sourceDate(job),deadline:job.deadline||null,availability:job.vacancy_audit||null,task,reason,issues,gap:gap||job.gap||null,requirements:job.requirements||null,duties:job.duties||null,candidateEvidenceSummary:job.evidence||job.summary||null,scope:{decision:job.scope_decision||null,reason:job.scope_reason||null,hold:!!job.cec_hold||job.scope_decision==='hold',cecNote:job.cec_note||null,teer:job.teer??null,noc:job.noc||null,userSelectedStretch:!!job.user_requested},documents:{resume:job.resume_path||null,cover:job.letter_path||null,notes:job.notes_path||null,version:job.document_version||null}}))};
  }
  return {GROUPS,day,today,rows,sourceDate,stateFor,plan,packet};
});
