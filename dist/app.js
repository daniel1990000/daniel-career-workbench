(()=>{
'use strict';
const D=window.CAREER_DATA,T=window.CareerTracker,R=window.CareerRanking,Q=window.CareerPriority,$=id=>document.getElementById(id);
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const safeURL=u=>{try{const url=new URL(u);return url.protocol==='https:'?url.href:'';}catch{return '';}};
const scope=window.CAREER_SCOPE,scopeActive=new Set(scope.active_uids),scopeHolds=new Set(scope.hold_uids);
const all=window.CareerJobList.withEmailActivity([...new Map([...D.jobs,...D.history,...D.held,...D.completed,...(D.imports||[]),...(D.additions||[]),...(D.weekend||[]),...(D.blue||[]),...(D.expansion||[]),...(D.september26||[]),...(D.october05||[]),...(D.october06||[]),...(D.october10||[]),...(D.october13||[]),...(D.october16||[]),...(D.october17||[]),...(D.reviewed||[]),...(D.october22||[])].map(j=>[j.uid,{...j,...scope.annotations[j.uid]}])).values()],window.CAREER_APPLICATION_ACTIVITY);
const reviewed=[...(D.expansion||[]),...(D.september26||[]),...(D.october05||[]),...(D.october06||[]),...(D.october10||[]),...(D.october13||[]),...(D.october16||[]),...(D.october17||[])];
const expansionUIDs=new Set((D.expansion||[]).map(j=>j.uid));
let screening=[...(D.audit||[]),...(D.september26_audit||[]),...(D.october05_audit||[]),...(D.october06_audit||[]),...(D.october10_audit||[]),...(D.october13_audit||[]),...(D.october16_audit||[])];
const byUID=new Map(all.map(j=>[j.uid,j]));
const october13RefreshUIDs=new Set(Object.keys(window.OCTOBER13_BATCH?.existing_updates||{}));
const october13Rows=()=>[...(D.october13||[]),...(D.october16||[]),...all.filter(j=>october13RefreshUIDs.has(j.uid))];
const numbered=all.filter(j=>j.batch_number&&j.packet);
const latestUIDs=new Set(D.meta.latest_batch_uids||[]);
const rawRequestedView=new URLSearchParams(window.location.search).get('view');
const requestedView=['income16','blue','fifo','resources'].includes(rawRequestedView)?'scopearchive':rawRequestedView;
const state={view:['today','skilled','scopehold','scopearchive','october17','october16','career16','income16','live','uncertain','availability','october13','october10','october06','remotecec','remoteverify','newsearch','fifo','resources','fresh','expanded','career','checked','blue','weekend','pending','recommended','allleads','sept17','imports','applied','closed','done','skipped','history','review','audit'].includes(requestedView)?requestedView:'today',query:'',lane:'',location:'',priority:'',cohort:'',salary:'',teer:'',eligibility:'',sort:'priority'};
const priorityRank={'Start here':0,'Next':1,'Selective':2,'Verify first':3,'Deprioritize':4,'Archive':9};
let jobListLimit=40;
let records={},storageReady=true,activeUID=null,toastTimer,undoAction=null;
let liveDiscoveries=[];
const withDiscoveries=rows=>[...rows,...liveDiscoveries.filter(j=>!expired(j)&&!rows.some(r=>r.browseKey===j.browseKey))];
function mergePR(raw){
 const previousPR=window.PRTracker.parse(raw);
 for(const j of all){const r=previousPR[j.legacy_pr_id];if(r&&T.validTime(r.updated_at)&&(!records[j.uid]||Date.parse(r.updated_at)>Date.parse(records[j.uid].updated_at||0)))records[j.uid]={...records[j.uid],...r};}
}
function restorePrevious(job,had,previous){
 const baseline=had?{[job.uid]:previous}:{};
 const status=previous?.status|| (T.isApplied(job,baseline)?'applied':T.isClosed(job,baseline)?'closed':T.isDone(job,baseline)?'done':'pending');
 return {...(previous||{}),status,applied:status==='applied',closed_at:status==='closed'?previous?.closed_at||null:null,updated_at:new Date().toISOString()};
}
try{records=T.parseRecords(localStorage.getItem(T.KEY));mergePR(localStorage.getItem(window.PRTracker.KEY));}
catch{storageReady=false;setTimeout(()=>toast('Saved ticks could not be read. Import a backup to restore them.'),300);}
records=window.CareerJobList.reconcileEmails(all,records,T);
const applied=j=>T.isApplied(j,records);
const V=window.VacancyAudit,expired=j=>V.expired(j);
function availabilityNote(j){const extra=(j.duplicate_records?.length?`<p class="metadata"><a href="career-ops.html">Duplicate record detected: check your existing application.</a></p>`:'')+(j.api_check?.result==='uncertain'?`<p class="metadata">Latest API check was inconclusive; earlier evidence retained. <a href="career-ops.html">Check details</a></p>`:'');const a=j.vacancy_audit;if(!a)return '';return extra+`<div class="vacancy-note ${a.state}"><strong>${esc(V.label(j))}</strong><span>Checked ${esc(T.dateLabel(a.checked_date))}</span><p>${esc(a.reason)}</p>${safeURL(a.evidence_url)?`<a href="${safeURL(j.url||a.evidence_url)}" target="_blank" rel="noopener noreferrer">Check source</a>`:''}</div>`;}
const closed=j=>T.isClosed(j,records);
const finished=j=>T.isDone(j,records);
let preparationRecords={},preparationRaw=null,preparationWarning=false;
function refreshPreparation(){if(!window.CareerPreparation)return;let raw;try{raw=localStorage.getItem(window.CareerPreparation.KEY);}catch{preparationWarning=true;return;}if(raw===preparationRaw)return;preparationRaw=raw;try{preparationRecords=window.CareerPreparation.parse(raw,all).records;preparationWarning=false;}catch{preparationRecords={};preparationWarning=true;}}
const recordedHolds=j=>preparationWarning?['Preparation records could not be read. Restore a complete backup in Prepare before preparing this role.']:window.CareerReadiness?.assess(j,preparationRecords[j.uid]).holds||[];
const available=j=>!recordedHolds(j).length&&scopeActive.has(j.uid)&&!expired(j)&&!j.access_blocked&&!applied(j)&&!closed(j)&&!finished(j)&&!j.excluded_sales;
const blueRows=()=>[...new Map([...(D.blue||[]),...reviewed.filter(j=>j.blue_collar)].map(j=>[j.uid,j])).values()].filter(available);
const pendingBase=()=>withDiscoveries(window.CareerJobList&&window.CAREER_HUNT?window.CareerJobList.queue(all,window.CAREER_HUNT,scope,window.CAREER_BROWSE_MATCHES||{},j=>expired(j)||applied(j)||closed(j)||finished(j),window.CAREER_APPLICATION_ACTIVITY,{unavailable:expired}):all.filter(available));
let renderQueues=null;
const cachedQueue=(key,build)=>renderQueues?(renderQueues[key]||(renderQueues[key]=build())):build();
const savedLeads=()=>cachedQueue('saved',()=>pendingBase().map(j=>({...j,browseScore:Q.assess(j,window.CAREER_PRIORITY_SCORES)})).sort(window.CareerJobList.compare));
const recommended=()=>cachedQueue('recommended',()=>savedLeads().filter(j=>!window.CareerJobList.queueReason(j)));
const pending=()=>cachedQueue('pending',()=>window.CareerJobList.distinct(
 withDiscoveries(window.CareerJobList.queue(all,window.CAREER_HUNT||{},scope,window.CAREER_BROWSE_MATCHES||{},j=>expired(j)||applied(j)||closed(j)||finished(j),window.CAREER_APPLICATION_ACTIVITY,{allTracked:true,unavailable:expired}))
  .map(j=>({...j,browseScore:j.browseScore||Q.assess(j,window.CAREER_PRIORITY_SCORES)})).sort(window.CareerJobList.compare),all.filter(j=>applied(j)||closed(j)||finished(j)||window.CareerJobList.protectedActivity(j,window.CAREER_APPLICATION_ACTIVITY))));
const currentRows=()=>cachedQueue('current',()=>pending().filter(j=>j.current_priority&&V.fresh(j)).sort((a,b)=>a.current_priority-b.current_priority).map(j=>j.current_review?{...j.current_review,vacancy_audit:j.vacancy_audit}:j));
const auditView=()=>['audit','review'].includes(state.view);
const cohort=j=>j.kind==='history'&&j.reopened?'reopened':j.kind;
function locationGroup(j){if(/^remote/i.test(j.mode||'')||/^remote/i.test(j.location||''))return 'Remote';if(/markham/i.test(j.location||''))return 'Markham';if(/ajax/i.test(j.location||''))return 'Ajax';return /toronto|north york|etobicoke|scarborough/i.test(j.location||'')?'Toronto':'Other';}
function badge(value){const style=({'Consider':'start','High stretch':'selective','Stretch':'selective','Start here':'start','Will train':'start','Strong fit':'start','Employer form open':'start','Closes soon':'verify','Next':'next','Selective':'selective','Verify first':'verify','Deprioritize':'gap','Optional income':'selective','Hold':'verify','Archive':'archive','Added':'next','Already recorded':'archive','Unconfirmed':'verify','Outside requested area':'gap','Speculative, no vacancy':'archive'})[value]||'archive';return `<span class="badge ${style}">${esc(value||'Earlier record')}</span>`;}
function toast(message,undo=null){
 $('toast-message').textContent=message;undoAction=undo;$('undo').hidden=!undo;
 $('toast').classList.add('show');clearTimeout(toastTimer);
 toastTimer=setTimeout(()=>{$('toast').classList.remove('show');undoAction=null;$('undo').hidden=true;},undo?10000:6500);
}
function download(name,content,type){const url=URL.createObjectURL(new Blob([content],{type}));const a=document.createElement('a');a.href=url;a.download=name;document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);}
function save(next){
 if(!storageReady){toast('Restore a backup before changing ticks; your unreadable saved data has been kept.');return false;}
 try{records=T.persist(localStorage,next);return true;}catch{toast('Couldn’t save this change in your browser. Your previous ticks are unchanged.');return false;}
}
function resetFilters(){jobListLimit=40;for(const key of ['query','lane','location','priority','cohort','salary','teer','eligibility'])state[key]='';state.sort=state.view==='applied'?'recent':'priority';$('search').value='';for(const key of ['lane','location','priority','cohort','salary','teer','eligibility','sort'])$(key).value=state[key];}
let archiveReady=false;
async function ensureBrowseArchive(){if(!window.CareerBrowseRuntime||archiveReady)return;const archive=await window.CareerBrowseRuntime.archive();Object.assign(D,archive);for(const value of Object.values(archive))if(Array.isArray(value))for(const job of value)if(byUID.has(job.uid))Object.assign(byUID.get(job.uid),job);screening=[...(D.audit||[]),...(D.september26_audit||[]),...(D.october05_audit||[]),...(D.october06_audit||[]),...(D.october10_audit||[]),...(D.october13_audit||[]),...(D.october16_audit||[])];archiveReady=true;}
async function setView(view){state.view=view;resetFilters();const url=new URL(window.location.href);url.searchParams.set('view',view);window.history.replaceState(null,'',url);if(!['today','pending'].includes(view)&&window.CareerBrowseRuntime)try{await ensureBrowseArchive();}catch(error){toast(error.message);if(state.view===view)render();return;}if(state.view===view)render();}
function legacyBaseRows(){
 if(state.view==='live')return all.filter(j=>V.live(j)&&available(j));
 if(state.view==='uncertain')return all.filter(j=>j.vacancy_audit?.state==='unverified');
 if(state.view==='availability')return all;
 if(state.view==='remotecec')return (D.october05||[]).filter(j=>!j.cec_hold&&available(j));
 if(state.view==='remoteverify')return (D.october05||[]).filter(j=>j.cec_hold&&available(j));
 if(state.view==='career16')return (D.october16||[]).filter(j=>j.route!=='income'&&!expired(j)&&!applied(j)&&!closed(j)&&!finished(j));
 if(state.view==='income16')return (D.october16||[]).filter(j=>j.route==='income'&&available(j));
 if(state.view==='october16')return (D.october16||[]).filter(j=>!expired(j)&&!applied(j)&&!closed(j)&&!finished(j));
 if(state.view==='october13')return october13Rows().filter(available);
 if(state.view==='october10')return (D.october10||[]).filter(available);
 if(state.view==='october06')return (D.october06||[]).filter(available);
 if(state.view==='newsearch')return (D.september26||[]).filter(available);
 if(state.view==='fifo')return (D.expansion||[]).filter(j=>j.transport?.category==='ontario'&&available(j));
 if(state.view==='resources')return (D.expansion||[]).filter(j=>(['resources','fifo'].includes(j.raw_research?._sector)||/natural resources/i.test(j.title))&&available(j));
 if(state.view==='fresh')return (D.expansion||[]).filter(j=>['wave2','wave3','resources','fifo'].includes(j.raw_research?._sector)&&available(j));
 if(state.view==='expanded')return (D.expansion||[]).filter(available);
 if(state.view==='career')return reviewed.filter(j=>j.career_score>=85&&available(j));
 if(state.view==='checked')return reviewed;
 if(state.view==='blue')return blueRows();
 if(state.view==='weekend')return (D.weekend||[]).filter(available);
 if(state.view==='closed')return all.filter(j=>closed(j)||expired(j));
 if(state.view==='done')return all.filter(finished);
 if(state.view==='skipped')return all.filter(j=>j.excluded_sales&&!applied(j)&&!closed(j)&&!finished(j));
 if(state.view==='pending')return pending();
 if(state.view==='recommended')return recommended();
 if(state.view==='allleads')return savedLeads();
 if(state.view==='sept17')return all.filter(j=>latestUIDs.has(j.uid)&&available(j));
 if(state.view==='imports')return (D.imports||[]).filter(available);
 if(state.view==='applied')return all.filter(applied);
 if(state.view==='history')return D.history;
 if(state.view==='review')return D.claude_audit||[];
 return screening;
}
function baseRows(){
 if(state.view==='today')return currentRows();
 if(state.view==='pending')return pending();
 if(state.view==='recommended')return recommended();
 if(state.view==='allleads')return savedLeads();
 if(state.view==='october17')return (D.october17||[]).filter(j=>!expired(j)&&!applied(j)&&!closed(j)&&!finished(j));
 if(state.view==='skilled')return all.filter(available);
 if(state.view==='scopehold')return all.filter(j=>(scopeHolds.has(j.uid)||recordedHolds(j).length)&&!expired(j)&&!applied(j)&&!closed(j)&&!finished(j));
 if(state.view==='scopearchive')return all.filter(j=>!scopeActive.has(j.uid)&&!scopeHolds.has(j.uid));
 const rows=legacyBaseRows().map(j=>byUID.get(j.uid)||j);
 return ['applied','closed','done','history','availability','review','audit','checked'].includes(state.view)?rows:rows.filter(available);
}
function filteredRows(){
 const review=auditView();
 if(state.view==='today')return currentRows();
 return baseRows().filter(j=>{
  if(!review&&!R.salaryPass(j,state.salary))return false;
  if(!review&&state.teer&&(state.teer==='matched'?j.noc_confidence!=='Duties matched':state.teer==='unknown'?Number.isInteger(j.teer):String(j.teer)!==state.teer))return false;
  if(!review&&state.eligibility&&(state.eligibility==='new'?!j.new_vacancy:j.eligibility!==state.eligibility))return false;
  if(!review&&state.lane&&j.lane!==state.lane)return false;
  if(!review&&state.location&&locationGroup(j)!==state.location)return false;
  if(!review&&state.priority&&j.priority!==state.priority)return false;
  if(!review&&state.cohort&&(state.cohort==='expansion'?!expansionUIDs.has(j.uid):state.cohort==='extra'?!j.extra_search:state.cohort==='wide'?!j.wide_search:state.cohort==='latest8'?!j.latest_search:state.cohort==='october13'?(j.kind!=='october13'&&!october13RefreshUIDs.has(j.uid)):cohort(j)!==state.cohort))return false;
  const hay=j.browseSearch||[j.employer,j.title,j.location,j.lane,j.requirements,j.duties,j.gap,j.reason,j.pay,j.requisition,j.id,j.prior_id,j.ref,j.claude_ref,j.decision,j.existing_record,j.packet_number,j.cohort].filter(Boolean).join(' ').toLowerCase();
  return !state.query||hay.includes(state.query.toLowerCase());
 }).sort((a,b)=>{
  if(['pending','recommended','allleads'].includes(state.view)&&window.CareerJobList&&['priority','fit'].includes(state.sort))return window.CareerJobList.compare(a,b);
  if(state.view==='skilled'&&['priority','fit'].includes(state.sort))return (a.priority_review?.fitRank||a.scope_rank||999)-(b.priority_review?.fitRank||b.scope_rank||999);
  if(['october17','october16','career16','income16'].includes(state.view)&&['priority','fit'].includes(state.sort))return a.rank-b.rank;
  if(state.view==='october13'&&state.sort==='priority'){const order=window.OCTOBER13_BATCH.selection_order||{};return order[a.uid]-order[b.uid];}
  if(['october06','october10'].includes(state.view)&&state.sort==='priority'&&a.action_rank!==b.action_rank)return a.action_rank-b.action_rank;
  if(!review&&state.sort==='salary')return R.compareSalary(a,b);
  if(state.sort==='employer')return a.employer.localeCompare(b.employer)||a.title.localeCompare(b.title);
  if(!review&&state.sort==='fit')return R.score(b)-R.score(a)||a.employer.localeCompare(b.employer);
  if(!review&&state.sort==='priority')return (b.priority_score??R.score(b))-(a.priority_score??R.score(a))||(a.batch_number??9999)-(b.batch_number??9999);
  if(!review&&state.sort==='deadline')return (a.deadline||'9999').localeCompare(b.deadline||'9999')||a.employer.localeCompare(b.employer);
  if(!review&&state.sort==='recent')return T.appliedOrder(b,records)-T.appliedOrder(a,records)||(a.batch_number??9999)-(b.batch_number??9999);
  if(state.view==='history')return String(a.prior_id||a.id).localeCompare(String(b.prior_id||b.id));
  if(state.view==='review')return a.ref.localeCompare(b.ref);
  return (a.batch_number??9999)-(b.batch_number??9999)||String(a.id||a.employer).localeCompare(String(b.id||b.employer));
 });
}
function checkControl(j,detail=false){
 const checked=applied(j),label=checked?(j.email_activity?(j.email_activity.confirmedSubmitted?'Submitted':'Email sent'):'Applied'):'Mark applied';
 return `<label class="apply-check${checked?' checked':''}"><input type="checkbox" data-applied="${j.uid}" ${checked?'checked':''} aria-label="${label}: ${esc(j.employer)}, ${esc(j.title)}"><span>${detail||j.email_activity?label:'Applied'}</span></label>`;
}
function closedControl(j){if(expired(j))return '<span class="badge archive">Expired</span>';return `<button class="quiet close-role" data-closed="${j.uid}" aria-label="${closed(j)?'Reopen':'Mark closed'}: ${esc(j.employer+' '+j.title)}">${closed(j)?'Reopen':'Closed'}</button>`;}
function doneControl(j){return `<button class="quiet" data-done="${j.uid}" aria-label="${finished(j)?'Reopen':'Mark done'}: ${esc(j.employer+' '+j.title)}">${finished(j)?'Reopen':'Done'}</button>`;}
function latestPreparationLinks(j){const p=j.latest_preparation;return p?`<div class="doc-links latest-preparation"><strong>30 October reviewed reference pair</strong><a href="${esc(p.resume_path)}" target="_blank" rel="noopener">Latest resume</a><a href="${esc(p.letter_path)}" target="_blank" rel="noopener">Latest cover letter</a><a href="${esc(p.pair_path)}" download>Download latest pair</a><span class="metadata">Existing history and sent versions retained; check the role notes before use.</span></div>`:'';}
function docLinks(j){if(j.latest_documents)j={...j,...j.latest_documents};return latestPreparationLinks(j)+(j.packet?`<div class="doc-links"><a href="${esc(j.resume_path)}" target="_blank" rel="noopener">Resume</a>${j.letter_path?`<a href="${esc(j.letter_path)}" target="_blank" rel="noopener">Cover letter</a>`:''}${j.resume_docx_path?`<a href="${esc(j.resume_docx_path)}" download>Resume DOCX</a><a href="${esc(j.letter_docx_path)}" download>Cover DOCX</a>`:''}${j.writing_sample_path?`<a href="${esc(j.writing_sample_path)}" target="_blank" rel="noopener">Writing sample</a>`:''}${j.packet_zip_path?`<a href="${esc(j.packet_zip_path)}" download>Download pair</a>`:j.client_pair_folder?`<button class="text-button pair-download" data-pair-zip="${j.uid}">Download pair</button>`:''}${j.application_combined_path?`<a href="${esc(j.application_combined_path)}" target="_blank" rel="noopener"${j.submission_filename?` download="${esc(j.submission_filename)}"`:""}>Combined PDF</a>`:''}</div>`:'<span class="metadata">No application documents for this record</span>');}
function priorityBadge(j){const s=j.browseScore||Q.assess(j,window.CAREER_PRIORITY_SCORES);return `<span class="priority-score" aria-label="Application priority ${s.total} out of 100">${s.total}<small>/100</small></span><span class="score-basis">${esc(s.label)}</span>`;}
function priorityDetails(j){const s=j.browseScore||Q.assess(j,window.CAREER_PRIORITY_SCORES);return `<section class="score-breakdown"><strong>Priority ${s.total}/100 · ${esc(s.label)}</strong><p>${Object.entries(s.components).map(([k,v])=>esc(k)+': '+esc(v)).join(' · ')}</p><p>${esc(s.override||s.reason||'Subjective application priority; requirements and holds remain separate.')}</p>${s.checkedAt?`<p class="metadata">Source checked ${esc(String(s.checkedAt).slice(0,10))}</p>`:''}<p class="metadata">Application priority is a judgement, not a probability of being hired. Eligibility checks remain separate.</p></section>`;}
function renderToApply(rows){
 const ranks=new Map((state.view==='allleads'?savedLeads():state.view==='recommended'?recommended():pending()).map((j,i)=>[j.browseKey,i+1]));
 $('result-count').textContent=`Showing ${Math.min(jobListLimit,rows.length)} of ${rows.length} jobs`;
 if(!rows.length){$('results').innerHTML='<div class="empty"><h3>No matching jobs.</h3><p>Clear the filters or check Applied, Closed and Done.</p></div>';return;}
 $('results').innerHTML='<div class="job-list">'+rows.slice(0,jobListLimit).map(j=>{
  const activity=window.CAREER_APPLICATION_ACTIVITY?.records.find(a=>a.uid===j.uid),lead=j.hunt_lead,review=j.hunt_review||lead?.review,rank=ranks.get(j.browseKey),gap=j.browseGap||recordedHolds(j)[0]||'Review the current advert and employment terms.',reason=j.browseReason||'',url=safeURL(j.application_url||j.url);
  return `<article class="job-row to-apply-row" data-job-key="${esc(j.browseKey)}" data-rank="${rank}">
   <div class="queue-rank">${priorityBadge(j)}<span class="score-position">#${rank}</span></div><div class="job-main"><div class="employer-line"><strong>${esc(j.employer)}</strong>${badge(j.browseDecision)}</div><h3>${esc(j.title)}</h3><p class="metadata">${esc(j.location||'Location needs checking')}${j.pay?' · '+esc(j.pay):''}${j.deadline?' · Due '+esc(T.dateLabel(j.deadline)):''}</p><p class="metadata"><strong>Check first:</strong> ${esc(gap.length>190?gap.slice(0,187)+'…':gap)}</p>
   ${state.view!=='recommended'&&window.CareerJobList.queueReason(j)?`<p class="metadata"><strong>Not in Recommended:</strong> ${esc(window.CareerJobList.queueReason(j))}</p>`:''}${activity?`<p class="metadata"><strong>${esc(activity.label)}.</strong> ${esc(activity.detail)} <a href="application-settings.html">Application activity</a></p>`:''}<details ${lead&&!j.liveDiscovery?`data-lead-key="${esc(lead.key)}"`:""}><summary>Score, details &amp; gaps</summary>${priorityDetails(j)}<p>${esc(reason)}</p><p><strong>Main gap:</strong> ${esc(gap)}</p>${review?.evidenceMatch?`<p><strong>Your evidence:</strong> ${esc(review.evidenceMatch)}</p>`:''}${review?.nextAction?`<p><strong>Next action:</strong> ${esc(review.nextAction)}</p>`:''}${(review?.sourceQuotes||[]).map(q=>`<blockquote>${esc(q)}</blockquote>`).join('')}${review?.sourceLimit?`<p class="metadata">${esc(review.sourceLimit)}</p>`:''}${!lead&&recordedHolds(j).length?`<p><strong>Application checks:</strong> ${esc(recordedHolds(j).join(' '))}</p>`:''}<p class="metadata">${lead?esc(lead.source)+' · '+(lead.checkedAt?'Source checked '+esc(lead.checkedAt.slice(0,10)):'Capture date unknown')+'. Source lead; previous application status needs checking.':esc(j.source_status||'Saved application record; recheck the current advert.')}</p>${lead?(safeURL(lead.url)?`<a href="${esc(safeURL(lead.url))}" target="_blank" rel="noopener noreferrer">${esc(lead.provider||lead.source)} source ↗</a>`:'<span class="metadata">Posting URL not captured</span>'):`<button class="text-button" data-open="${j.uid}">Full application record</button>`}</details></div>
   <div class="job-actions">${url?`<a class="application-link" href="${esc(url)}" target="_blank" rel="noopener noreferrer">Open job ↗</a>`:''}${!lead?docLinks(j):'<span class="metadata">Documents not prepared</span>'}${!lead?checkControl(j)+closedControl(j)+doneControl(j):''}</div></article>`;
 }).join('')+'</div>'+(jobListLimit<rows.length?'<div class="queue-more"><button class="button primary" data-job-more="100">Show 100 more jobs</button><button class="button" data-job-more="all">Show all '+rows.length+' jobs</button></div>':'');
}

function renderCurrent(rows){
 if(!rows.length){
  $('results').innerHTML='<div class="current-empty"><p>No recently checked jobs left in this queue.</p><button class="button" data-view="pending">Browse saved leads</button></div>';
  return;
 }
 const groups=[['east','East York and the Danforth'],['income','Toronto income roles'],['career','Climate, research and related work'],['check','Verify before applying'],['markham','Markham backups']];
 const expanded=new Set([...$('results').querySelectorAll('.current-secondary[open]')].map(group=>group.dataset.group));
 $('results').innerHTML=groups.map(([key,label])=>{
  const jobs=rows.filter(job=>job.current_track===key);
  if(!jobs.length)return '';
  const secondary=key==='check'||key==='markham';
  const section=secondary?`<details class="current-group current-secondary" data-group="${key}" ${expanded.has(key)?'open':''}><summary>${label} (${jobs.length})</summary>`:`<section class="current-group"><h3>${label}</h3>`;
  return `${section}<div class="current-deck">${jobs.map(job=>{
   const url=safeURL(job.application_url||job.url), advert=safeURL(job.url);
   const date=job.vacancy_audit?.checked_date||job.checked;
   const deadline=job.vacancy_audit?.deadline||job.deadline;
   const status=job.current_status||'Advert checked';
   return `<article class="current-card" data-current-job="${esc(job.uid)}"><div class="current-primary">
    <div class="employer-line"><strong>${esc(job.employer)}</strong>${badge(status)}</div><h4>${esc(job.title)}</h4>
    <p class="current-meta">${esc([job.location,job.pay,deadline?'Due '+T.dateLabel(deadline.slice(0,10)):'',Number.isInteger(job.teer)?'TEER '+job.teer+(job.noc_confidence==='Duties matched'?'':' estimate'):''].filter(Boolean).join(' · '))}</p>
    <p class="current-note">${esc(job.reason)}</p>
    ${job.gap?`<p class="current-note"><strong>Check:</strong> ${esc(job.gap)}</p>`:''}
    <details class="current-source"><summary>Source checked ${esc(T.dateLabel(date))}</summary><p>${esc(job.vacancy_audit?.reason||status)}</p>
    ${advert?`<p><a href="${esc(advert)}" target="_blank" rel="noopener noreferrer">Read posting</a></p>`:''}<button class="text-button" data-open="${esc(job.uid)}">Full job record</button> ${closedControl(job)} ${doneControl(job)}</details></div>
    <div class="current-actions">${url?`<a class="button primary" href="${esc(url)}" target="_blank" rel="noopener noreferrer">${key==='check'?'Check opening':'Open application'}</a>`:''}
    ${docLinks(job)}${checkControl(job,true)}</div></article>`;
  }).join('')}</div>${secondary?'</details>':'</section>'}`;
 }).join('');
}
function renderJobs(rows){
 if(state.view==='today'){renderCurrent(rows);return;}
 if(['pending','recommended','allleads'].includes(state.view)&&window.CareerJobList&&window.CAREER_HUNT){renderToApply(rows);return;}
 if(!rows.length){
  const noFilters=!['query','lane','location','priority','cohort','salary','teer','eligibility'].some(k=>state[k]);
  const done=noFilters&&['october17','october13','october10','october06','remotecec','remoteverify','newsearch','fifo','resources','fresh','expanded','career','blue','weekend','pending','imports','sept17'].includes(state.view);
  $('results').innerHTML=`<div class="empty"><h3>${done?'All done in this list.':state.view==='applied'&&noFilters?'Your applications will appear here.':'No matching roles.'}</h3><p>${done?'Handled roles are in Applied, Closed or Done.':state.view==='applied'&&noFilters?'Tick a job after you submit it.':'Try another keyword or clear the filters.'}</p>${done?'<button class="button" data-view="applied">Go to Applied</button>':''}</div>`;return;
 }
 $('results').innerHTML=`<div class="job-list">${rows.slice(0,jobListLimit).map(j=>{
  const done=applied(j),url=safeURL(j.application_url||j.url);
  return `<article class="job-row${done?' is-applied':''}" aria-label="${esc(j.employer)}: ${esc(j.title)}">
   <div class="check-cell">${checkControl(j)}${closedControl(j)}${doneControl(j)}</div>
   <div class="job-main"><div class="employer-line"><span class="folder-number">${esc(j.id||j.prior_id)}</span><strong>${esc(j.employer)}</strong></div><button class="job-title" data-open="${j.uid}">${esc(j.title)}</button><p class="metadata">${esc(j.location||'Location not confirmed')} · ${esc(j.mode||'See role details')}${j.deadline?' · <strong>Due '+esc(T.dateLabel(j.deadline))+'</strong>':''}</p><p class="metadata">${esc(j.cohort||'Previous work')}${j.checked>='2026-09-22'?' · '+(october13RefreshUIDs.has(j.uid)?'Existing record; packet refreshed':['october16','october17'].includes(j.kind)?(j.packet?'New to dashboard':'New lead; on hold'):j.kind==='october13'?(j.previously_screened?'Previously screened; newly prepared':'New discovery'):j.kind==='october10'?'New to this search':j.new_vacancy?'New vacancy':'Previously found'):''}${j.prior_id&&j.id!==j.prior_id?' · '+esc(j.prior_id):''}</p>${['october06','october10','october13','october16','october17'].includes(j.kind)?`<p class="metadata">${esc(j.posting_note)}</p><p class="metadata"><strong>Check first:</strong> ${esc(j.gap)}</p>${j.deadline_note?`<p class="metadata">${esc(j.deadline_note)}</p>`:''}`:''}${recordedHolds(j).length?`<p class="metadata"><strong>Resolve first:</strong> ${esc(recordedHolds(j)[0])}</p>`:''}${j.scope_reason?`<p class="metadata"><strong>Duty review:</strong> ${esc(j.scope_reason)}</p>`:''}${j.cec_note?`<p class="metadata"><strong>${j.cec_hold?'CEC hold':'CEC provisional'}</strong> · ${esc(j.gap)}</p>`:''}${j.transport?`<p class="access-note"><strong>${esc(j.transport.label)}</strong><br>${esc(j.transport.gateway||j.transport.journey)}</p>`:''}${availabilityNote(j)}${j.missing_attachment?`<p class="metadata"><strong>${esc(j.missing_attachment)}</strong></p>`:''}${closed(j)?`<p class="closed-time">Closed ${esc(T.timeLabel(T.record(j,records).closed_at))}</p>`:''}${finished(j)?'<p class="metadata">Done · outcome not recorded</p>':''}${j.email_activity?`<p class="metadata"><strong>${j.email_activity.confirmedSubmitted?'Submitted; receipt confirmed.':'Email sent.'}</strong> ${esc(j.email_activity.detail)} ${j.email_activity.confirmedSubmitted?'':'Awaiting employer acknowledgement.'}</p>`:''}${(j.email_activity||j.response_activity)?.responseEvents?.length?`<p class="metadata"><strong>Latest update:</strong> ${esc((j.email_activity||j.response_activity).responseEvents[0].detail)}</p>`:''}${done?`<p class="applied-time">${esc(T.appliedLabel(j,records))}</p>`:''}</div>
   <div class="job-fit"><strong class="fit-score" title="Relative priority, not hiring probability">${j.priority_review?'Review rank '+j.priority_review.fitRank:j.kind==='october17'?'Requirements review':j.scope_rank?'Career rank '+j.scope_rank:j.kind==='october16'?'Rank '+j.rank:j.kind==='october13'||october13RefreshUIDs.has(j.uid)?'Evidence review':(j.priority_score??R.score(j))+'/100 priority'}</strong>${j.priority_score!==undefined?`<span class="metadata">Hiring fit ${R.score(j)}/100 · Career fit ${j.career_score}/100</span>`:''}${badge(j.priority)}${j.fit_classification?`<span class="metadata">${esc(j.fit_classification)}</span>`:''}${Number.isInteger(j.teer)?`<span class="teer-label">TEER ${j.teer} · NOC ${esc(j.noc)}${j.noc_confidence!=='Duties matched'?' · provisional':''}</span>`:j.checked>='2026-09-22'?'<span class="teer-label">TEER needs confirmation</span>':''}<p>${esc(j.pay||'Pay not stated')}</p><span class="metadata">${esc(j.vacancy_audit?V.label(j):(j.source_status||j.status_reason||'Earlier record'))}</span>${j.kind==='blue'&&j.checked<'2026-09-22'?`<p class="metadata">${j.teer_source&&j.teer_source.includes('CPV=73401')?'Possible TEER 3 · confirm duties':'Income option · TEER 0–3 unconfirmed'}</p>`:''}</div>
   <div class="job-actions">${priorityBadge(j)}${docLinks(j)}${url?`<a class="application-link" href="${url}" target="_blank" rel="noopener noreferrer">${expired(j)?'View expired advert':['october06','october10','october13','october16','october17'].includes(j.kind)&&j.state==='unverified'?'Check opening':'Open application'} <span aria-hidden="true">↗</span></a>`:''}<button class="text-button detail-link" data-open="${j.uid}">Role details & gaps</button></div>
  </article>`;
 }).join('')}</div>`+(jobListLimit<rows.length?'<button class="button" data-job-more="100">Show 100 more jobs</button>':'');
}
function renderAudit(rows){
 if(!rows.length){$('results').innerHTML='<div class="empty"><h3>No matching decisions.</h3><p>Try another keyword.</p></div>';return;}
 $('results').innerHTML=`<div class="audit-list">${rows.slice(0,jobListLimit).map(j=>{
  const url=safeURL(j.verified_url||j.url);const match=numbered.find(x=>x.id===j.packet_number);
  return `<article class="audit-row"><div><span class="metadata">${esc(j.ref||'Earlier screening')}</span><h3>${esc(j.employer)}</h3><p>${esc(j.title)}</p>${j.existing_record?`<p class="metadata">Existing record: ${esc(j.existing_record)}</p>`:''}</div><div>${badge(j.decision)}<p>${esc(j.reason)}</p><span class="metadata">Checked ${esc(T.dateLabel(j.checked))}</span></div><div class="audit-links">${match?`<button class="text-button" data-open="${match.uid}">Open folder ${esc(match.id)}</button>`:''}${url?`<a href="${url}" target="_blank" rel="noopener noreferrer">${j.verified_url?'Verified advert':'Original source'} ↗</a>`:'<span class="metadata">No individual source link</span>'}</div></article>`;
 }).join('')}</div>`+(jobListLimit<rows.length?'<button class="button" data-job-more="100">Show 100 more decisions</button>':'');
}
function refreshStats(){
 const counts={today:currentRows().length,october17:(D.october17||[]).filter(j=>!expired(j)&&!applied(j)&&!closed(j)&&!finished(j)).length,skilled:all.filter(available).length,scopehold:all.filter(j=>(scopeHolds.has(j.uid)||recordedHolds(j).length)&&!expired(j)&&!applied(j)&&!closed(j)&&!finished(j)).length,scopearchive:all.filter(j=>!scopeActive.has(j.uid)&&!scopeHolds.has(j.uid)).length,career16:(D.october16||[]).filter(j=>j.route!=='income'&&!applied(j)&&!closed(j)&&!finished(j)).length,income16:(D.october16||[]).filter(j=>j.route==='income'&&available(j)).length,october16:(D.october16||[]).filter(j=>!applied(j)&&!closed(j)&&!finished(j)).length,october13:october13Rows().filter(available).length,october10:(D.october10||[]).filter(available).length,october06:(D.october06||[]).filter(available).length,live:all.filter(j=>V.live(j)&&available(j)).length,uncertain:all.filter(j=>j.vacancy_audit?.state==='unverified').length,availability:all.length,remotecec:(D.october05||[]).filter(j=>!j.cec_hold&&available(j)).length,remoteverify:(D.october05||[]).filter(j=>j.cec_hold&&available(j)).length,newsearch:(D.september26||[]).filter(available).length,fifo:(D.expansion||[]).filter(j=>j.transport?.category==='ontario'&&available(j)).length,resources:(D.expansion||[]).filter(j=>(['resources','fifo'].includes(j.raw_research?._sector)||/natural resources/i.test(j.title))&&available(j)).length,fresh:(D.expansion||[]).filter(j=>['wave2','wave3','resources','fifo'].includes(j.raw_research?._sector)&&available(j)).length,expanded:(D.expansion||[]).filter(available).length,career:reviewed.filter(j=>j.career_score>=85&&available(j)).length,checked:reviewed.length,blue:blueRows().length,done:all.filter(finished).length,weekend:(D.weekend||[]).filter(available).length,closed:all.filter(j=>closed(j)||expired(j)).length,skipped:all.filter(j=>j.excluded_sales&&!applied(j)&&!closed(j)&&!finished(j)).length,pending:pending().length,recommended:recommended().length,sept17:all.filter(j=>latestUIDs.has(j.uid)&&available(j)).length,imports:(D.imports||[]).filter(available).length,applied:all.filter(applied).length,history:D.history.length,review:(D.claude_audit||[]).length,audit:screening.length};
 for(const [id,n] of Object.entries(counts)){const node=$('nav-'+id);if(node)node.textContent=n;}
 $('stats').innerHTML=[['All pending',counts.pending,'Unsubmitted records and research leads','pending'],['Recommended',counts.recommended,'Preference-filtered shortlist','recommended'],['Applied',counts.applied,'Your recorded applications','applied'],['Closed / expired',counts.closed,'Unavailable or closed jobs','closed'],['Done',counts.done,'Jobs you have set aside','done']].map(([label,value,note,view])=>`<button class="stat" data-view="${view}"><span>${label}</span><strong>${value}</strong><small>${note}</small></button>`).join('');
}
function render(){
 renderQueues={};
 try{
 try{sessionStorage.setItem('career-browse-view-v1',JSON.stringify({state,limit:jobListLimit,scroll:scrollY}));}catch{}
 document.body?.classList.toggle('jobs-view',['pending','recommended','allleads'].includes(state.view));
 const today=state.view==='today';
 document.body?.classList.toggle('today-view',today);
 for(const id of ['job-toolbar','job-results-line','score-guide','export-csv'])$(id).hidden=today;
 refreshPreparation();
 const titles={
  today:['Apply next','East York and Toronto first. Markham jobs are at the bottom.'],
  october17:['17 October · direct employer applications',`${D.meta.october17_count||0} distinct new records with ${D.meta.october17_pairs||0} tailored resume and cover pairs, including both requested WSP stretches. All remain conditional: review experience, software and employment gaps. NOC/TEER is unclassified. Prepared is not submitted. Handled roles move to Applied, Closed or Done.`],
  skilled:['Career shortlist · potential TEER 0–3','Full-time career roles first, ranked by fit and practical value. Duties were compared with official NOC descriptions. These are provisional classifications, not confirmed CEC eligibility. Employee terms, actual duties, qualifications and work authorization still need checking. Check your current permit and leave time to accumulate qualifying work. The 93 stopgap income roles are outside this search.'],
  scopehold:['Career roles · resolve first','These recent career leads have an unresolved NOC, employment arrangement, part-time timetable or mandatory experience gate. They are excluded from the active shortlist until resolved. No CEC outcome is assumed.'],
  scopearchive:['Research archive · outside active scope','Earlier unreviewed roles and out-of-scope work, including the 93 income adverts. This is historical research, not the current career shortlist. Files and all application outcomes are preserved. Older TEER labels have not been recertified.'],
  live:['Live adverts','Matching adverts or employer application routes found in the audit, with newer API checks where available. Read the check date on each role. Final submission forms were not tested. Your Applied, Done and manual Closed records stay out of this list.'],
  uncertain:['Unable to verify','Each source was checked, but access errors, missing links or conflicting evidence prevent a reliable availability decision. These are not confirmed open vacancies.'],
  availability:['Full availability audit',`${D.october10?.length||0} new records added on 10 October and ${D.october06?.length||0} on 6 October, alongside the 786 career records checked on 5 October. This page now holds ${all.length} records; the separate PR page adds 49. Each new record carries its own evidence date. The audit download is the original 5 October snapshot; Discovery & checks contains newer API results. Vacancy status does not change your application history.`],
  remotecec:['Remote roles · 5 October','Three Canadian remote leads with provisional TEER 1 or 3 assessments. All are stretches against your documented experience. Employer adverts were checked; YouSet has conflicting availability signals. These are potential routes, not confirmed CEC eligibility. No application documents prepared in this batch.'],
  remoteverify:['Remote · verify before applying','Two additional leads held out of To apply. Confirm the Canadian employing entity, employee terms and skilled duties; Optro also needs Ontario and vacancy confirmation. Neither is counted as a TEER 0–3 match.'],
  career16:['16 October: career routes','19 records: five closer options, ten conditional fits, one high stretch and three holds. Documents lead with current paid AI review, business education, research and real projects. Read the requirements and application conditions.'],
  income16:['16 October: trainable income routes','93 employer adverts with tailored packs, grouped once per employer, duty family and worksite. Eight list full-time hours; most are part-time. Prior sector experience is not required. Days/evenings/weekends, standing and lifting up to 23 kg are confirmed. Exact hours, pay and travel still need checking. Explicit early/overnight roles are excluded; stale wages are flagged. Your excluded service history is absent from all new documents.'],
  october16:['16 October: ranked broad search',`${D.meta.october16_count||0} new ranked records with ${D.meta.october16_pairs||0} tailored pairs and three holds. Includes 19 career-route records and 93 optional income roles. These are not equally strong or fully cleared matches: read the hours, pay, physical duties and travel checks. No applications submitted.`],
  october13:['13 October: AI experience routes',`${D.meta.october13_selected||0} full-time opportunities with ${D.meta.october13_pairs||0} tailored pairs: 5 stronger starting options, 13 conditional fits and 2 high stretches. 19 records added, including 4 previously screened; the existing Mappedin packet is refreshed. Felix has three related team/shift alternatives. No applications submitted.`],
  october10:['10 October · full new search',`${D.meta.october10_count||0} new leads, including ${D.meta.october10_pairs||0} tailored resume and cover pairs. Hundreds of additional prospects were screened. Start with the Consider roles, then review each conditional match and its experience, tools and commute requirements. No applications submitted.`],
  october06:['6 October · fresh search','32 records from the expanded search, with 20 tailored document pairs. Start with Michener research, Treow environmental coordination and Klick media planning. Conditional matches and older active adverts are labelled; verify each stated gap before applying. No applications submitted.'],
  newsearch:['26 September · 103 new leads','103 additions, each with a tailored resume and short cover letter. 7 closer matches, 44 to verify and 52 selective stretches. Pay below your preference and first-management gaps are labelled. These are leads to assess, not confirmed eligibility or submitted applications.'],
  fifo:['Camp routes from Markham','Ontario pickup comes first. These two adverts provide the last leg to the lodge, not confirmed door-to-door travel from Markham. Both remain conditional on travel arrangements and cook-versus-helper duties; TEER 0–3 is not yet confirmed.'],
  resources:['Mining, resources & camp support','Includes Ontario camp routes, explicitly labelled western connections, and local resource-sector work. Six earlier SGS leads are excluded from actionable lists because a no-driving route from Markham was not established. They remain in All reviewed and Screening decisions.'],
  fresh:['New on 23 September','Additional adverts across mining, camp support, marketing, climate, office, property, pharmacy, retail and food service. Access-blocked records are excluded here. Verify first identifies a real gap or an unchecked condition; no application has been submitted.'],
  expanded:['22–23 September search',`${D.meta.expansion_new||0} new vacancies and ${D.meta.expansion_previous||0} earlier records checked. ${D.meta.expansion_consider||0} closer matches; the remaining leads need conditions checked. Scores guide effort, not hiring odds. Handled jobs stay in Applied, Closed or Done.`],
  career:['ESG, sustainability & environment','Environmental and climate roles first. Review the experience and duty requirements before investing time in an application.'],
  checked:['All reviewed vacancies','Includes earlier records and jobs you have handled. New vacancy means absent from the recovered dashboard, not newly posted. No application status has been reset.'],
  blue:['Practical & blue-collar routes','Operations, retail supervision and trainable pharmacy support, plus your seven earlier income leads. Check each TEER label: the earlier income leads are not all TEER 0–3.'],
  weekend:['This weekend','58 adverts: your previous 48 plus 10 additions, checked 19 September. Use the Newest 10 batch filter for this search. Highest fit first. Open the requirements before applying; use Closed for unavailable adverts.'],
  done:['Done','Earlier roles cleared at your request, including jobs you skipped or decided against. No application date has been invented. Reopen a role if you want to revisit it.'],
  closed:['Closed / expired','Includes source-confirmed closures and roles you marked closed. An expired advert can still appear in Applied; this does not record a rejection. Documents and application dates remain available.'],
  skipped:['Sales roles set aside','Earlier sales and prospecting roles, kept out of To apply. Your application ticks remain intact.'],
  pending:['Saved leads','Open research and tracking records. Recheck the posting before using an older application pack.'],
  recommended:['Recommended','The smaller preference-filtered shortlist, not your entire backlog. Research-only leads and selective stretches remain in All pending. No list certifies vacancy availability or immigration eligibility.'],
  allleads:['All saved leads','Research leads, selective stretches and excluded roles remain here for reference. Applied, closed and done records retain their existing views.'],
  sept17:['17 September applications','Eight tailored pairs: five added roles and three refreshed records. Read the pay and eligibility notes before applying. Ticked roles move to Applied.'],
  imports:['Claude additions','16 new document pairs, after duplicate and location checks. Ticked roles move to Applied. Most are substantial stretches; read the gaps first.'],
  applied:['Applied','Your ticked jobs and the earlier batch you reported completed. Used Applied to hide a closed advert? Press Closed on that row to correct it.'],
  history:['Previous work','All 239 earlier records, with availability checks and links to the 79 recovered packs. Check an existing application before submitting again.'],
  review:['Claude list review','56 rows reviewed: 16 additions, 19 already recorded, 4 outside your area, 16 unconfirmed and 1 speculative entry.'],
  audit:['Screening decisions','Exclusions from this search and earlier work: mandatory experience gaps, unsuitable duties and closed adverts. Each decision has its own date.']
 };
 document.querySelectorAll('.dashboard-switch a').forEach(a=>{const active=a.getAttribute('href')===(state.view==='blue'?'index.html?view=blue':'index.html');if(active)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current');});
 const [title,help]=titles[state.view];$('view-title').textContent=title;$('view-help').textContent=help;
 $('queue-views').hidden=!['pending','recommended','allleads'].includes(state.view);$('queue-all-count').textContent=pending().length;$('queue-recommended-count').textContent=recommended().length;
 $('cec-review').hidden=!['skilled','scopehold','remotecec','remoteverify'].includes(state.view);
 $('access-review').hidden=!['fifo','resources'].includes(state.view);
 document.querySelectorAll('[data-view]').forEach(b=>{const active=b.dataset.view===state.view;b.classList.toggle('active',active);if(active)b.setAttribute('aria-current','page');else b.removeAttribute('aria-current');});
 for(const id of ['lane','location','priority','cohort','salary','teer','eligibility'])$(id).parentElement.hidden=auditView();
 $('sort').disabled=auditView();
 const rows=filteredRows();$('result-count').textContent=`${rows.length} of ${baseRows().length} ${auditView()?'decisions':'roles'}`;
 if(auditView())renderAudit(rows);else renderJobs(rows);refreshStats();
 }finally{renderQueues=null;}
}
function fact(label,text,cls=''){return text?`<section class="detail-section ${cls}"><h3>${esc(label)}</h3><p>${esc(text)}</p></section>`:'';}
function transportDetail(j){
 const t=j.transport;if(!t)return '';
 return `<section class="travel-summary"><h3>${esc(t.label)}</h3>${j.access_blocked?'<p><strong>Excluded from actionable lists. Your application history is preserved.</strong></p>':''}${fact('Journey from Markham',t.journey)}${fact('Employer transport',t.employer_leg)}${fact('Costs still yours or unresolved',t.costs)}${fact('Driving licence',t.licence)}${fact('Camp and rotation',[t.camp,t.rotation].filter(Boolean).join(' '))}${fact('Questions to resolve before accepting',t.questions)}${(t.links||[]).filter(l=>safeURL(l.url)).map(l=>`<p><a href="${safeURL(l.url)}" target="_blank" rel="noopener noreferrer">${esc(l.label)} ↗</a></p>`).join('')}</section>`;
}
async function openDetail(uid){
 const j=byUID.get(uid);if(!j)return;activeUID=uid;
 if(window.CareerBrowseRuntime&&!j._fullDetails){
  $('detail-content').innerHTML='<button id="close-detail" class="close" aria-label="Close role details">×</button><h2 id="detail-title">'+esc(j.title)+'</h2><p role="status">Loading saved details…</p>';$('close-detail').onclick=()=>$('detail').close();if(!$('detail').open)$('detail').showModal();
  try{const full=await window.CareerBrowseRuntime.role(uid);if(activeUID!==uid||!$('detail').open)return;Object.assign(j,full,{_fullDetails:true});}catch(error){if(activeUID===uid&&$('detail').open)$('detail-content').innerHTML+='<p role="alert">'+esc(error.message)+'</p><button data-open="'+uid+'">Retry full details</button>';return;}
 }const doc=j.latest_documents||j,url=safeURL(j.application_url||j.url),source=safeURL(j.url);
 $('detail-content').innerHTML=`<header class="detail-top"><button class="close" id="close-detail" aria-label="Close role details">×</button><h2 id="detail-title">${esc(j.title)}</h2><p>${esc(j.id||j.prior_id)} · ${esc(j.employer)}</p><p>${esc(j.location||'Location not recorded')} · ${esc(j.mode||'')}</p><p>${esc(j.pay||'Pay not stated')}${j.employment?' · '+esc(j.employment):''}</p>${j.deadline?`<p><strong>Deadline: ${esc(T.dateLabel(j.deadline))}</strong></p>`:''}</header>
  <div class="detail-check">${checkControl(j,true)}${closedControl(j)}${doneControl(j)}<span>${applied(j)?esc(T.appliedLabel(j,records)):'Tick after submitting. Date and time save automatically.'}</span></div>
  ${latestPreparationLinks(j)}<div class="detail-actions">${j.packet?`<a class="button" href="${esc(doc.resume_path)}" target="_blank" rel="noopener">Open resume</a><a class="button" href="${esc(doc.letter_path)}" target="_blank" rel="noopener">Open cover letter</a>${j.resume_docx_path?`<a class="button" href="${esc(j.resume_docx_path)}" download>Resume DOCX</a><a class="button" href="${esc(j.letter_docx_path)}" download>Cover DOCX</a>`:''}`:''}${j.writing_sample_path?`<a class="button" href="${esc(j.writing_sample_path)}" target="_blank" rel="noopener">Open writing sample</a>`:''}${doc.packet_zip_path?`<a class="button" href="${esc(doc.packet_zip_path)}" download>Download pair</a>`:j.client_pair_folder?`<button class="button" data-pair-zip="${j.uid}">Download pair</button>`:''}${j.application_combined_path?`<a class="button" href="${esc(j.application_combined_path)}" target="_blank" rel="noopener">Combined application PDF</a>`:''}${j.academic_cv_path?`<a class="button" href="${esc(j.academic_cv_path)}" target="_blank" rel="noopener">Academic CV</a>`:''}${url?`<a class="button primary" href="${url}" target="_blank" rel="noopener noreferrer">${expired(j)?'View expired advert':['october06','october10','october13','october16','october17'].includes(j.kind)&&j.state==='unverified'?'Check opening':'Open application'} ↗</a>`:''}</div>
  <div class="detail-body">${priorityDetails(j)}${fact('Recorded evidence holds',recordedHolds(j).join(' '),'detail-note')}${j.priority_review?fact('Current priority review',j.priority_review.decision+': '+j.priority_review.reason+' Check: '+j.priority_review.gap,'detail-note'):''}${transportDetail(j)}${j.priority_score!==undefined?fact('Application priority',`${j.priority_score}/100 = 60% hiring fit (${j.fit_score}) + 25% career fit (${j.career_score}) + 15% practical fit (${j.practical_score}). Unknown essential requirements keep a role in Verify first regardless of score.`):''}${j.kind==='october17'?fact('Evidence review',j.reason):j.scope_rank?fact('Career search rank',`#${j.scope_rank}. ${j.scope_reason} Provisional NOC comparison, not a CEC decision.`):j.kind==='october16'?fact('Application rank',`#${j.rank} · ${j.priority}. ${j.reason} Ordinal effort ranking, not hiring probability.`):j.kind==='october13'||october13RefreshUIDs.has(j.uid)?fact('Evidence review',j.reason||j.evidence):fact('Fit score',`${R.score(j)}/100. ${j.score_reason||'Based on the earlier screening judgement; not a fresh vacancy check.'} Priority score, not a hiring probability.`)}${fact('Salary comparison',R.salaryNote(j))}${fact('Fit and main gap',j.gap,'detail-note')}${fact('Commute and attendance',j.transport_note)}${fact('Central work',j.duties)}${fact('Required experience',j.requirements)}${fact('Preferred experience',j.assets)}${fact('Evidence in your documents',j.evidence)}${fact('Document update',j.document_note)}${fact('TEER assessment',j.teer_note)}${fact('CEC employment checks',j.cec_note,'detail-note')}${j.noc_confidence?fact('Classification confidence',j.noc_confidence+'. A duty-based assessment; employer classification and immigration eligibility remain separate.'):''}${safeURL(j.teer_source)?`<p><a href="${safeURL(j.teer_source)}" target="_blank" rel="noopener noreferrer">Official occupation / eligibility source ↗</a></p>`:''}${safeURL(j.alternate_url)?`<p><a href="${safeURL(j.alternate_url)}" target="_blank" rel="noopener noreferrer">Alternative night-shift advert ↗</a></p>`:''}${fact('Application instructions',[j.form_note,j.application_note,j.missing_attachment].filter(Boolean).join(' '))}${availabilityNote(j)}${fact('Earlier availability check',[j.source_status,j.status_reason].filter(Boolean).join('. '))}${fact('Earlier record',[j.prior_id,j.completion_note].filter(Boolean).join(' · '))}${j.event?fact('Timing',j.event.text):''}<section class="detail-section"><h3>Source and check</h3><p>${esc(j.source_type||'Earlier record')} · ${esc(T.dateLabel(j.checked||j.checked_date))}${j.requisition?' · Requisition '+esc(j.requisition):''}</p>${source?`<a href="${source}" target="_blank" rel="noopener noreferrer">Open source advert ↗</a>`:''}${safeURL(j.discovery_url)?`<p><a href="${safeURL(j.discovery_url)}" target="_blank" rel="noopener noreferrer">Discovery board ↗</a></p>`:''}${doc.notes_path?`<p><a href="${esc(doc.notes_path)}" target="_blank" rel="noopener">Read private preparation notes</a></p>`:''}</section></div>`;
 $('close-detail').addEventListener('click',()=>$('detail').close());
 if(!$('detail').open){$('detail').showModal();$('detail').scrollTop=0;}
}
function changeApplied(uid,checked){
 const job=byUID.get(uid);if(!job)return;
 const had=Object.prototype.hasOwnProperty.call(records,uid),previous=records[uid];
 const next=T.withApplied(records,job,checked),stamp=next[uid].updated_at;
 if(!save(next)){render();if($('detail').open)openDetail(uid);return;}
 render();if($('detail').open)openDetail(uid);
 toast(checked?`Moved ${job.id||job.employer} to Applied. Date and time saved.`:`Removed ${job.id||job.employer} from Applied.`,()=>{
  if(records[uid]?.updated_at!==stamp){toast('This job has a newer update. Use its checkbox to change it.');return;}
  const restored={...records,[uid]:restorePrevious(job,had,previous)};
  if(!save(restored))return;render();if($('detail').open)openDetail(uid);toast('Undone. Your previous record is restored.');
 });
}
function changeClosed(uid){
 const job=byUID.get(uid);if(!job)return;
 const had=Object.prototype.hasOwnProperty.call(records,uid),previous=records[uid],value=!closed(job);
 const next=T.withClosed(records,job,value),stamp=next[uid].updated_at;
 if(!save(next)){render();return;}render();if($('detail').open)openDetail(uid);
 toast(value?'Moved to Closed. Removed from the Applied count.':'Reopened in To apply.',()=>{
  if(records[uid]?.updated_at!==stamp)return;
  const restored={...records,[uid]:restorePrevious(job,had,previous)};
  if(save(restored)){render();if($('detail').open)openDetail(uid);toast('Status change undone.');}
 });
 $('view-title').focus();
}
function changeDone(uid){
 const job=byUID.get(uid);if(!job)return;
 const previous=records[uid],had=Object.prototype.hasOwnProperty.call(records,uid),value=!finished(job);
 const next=T.withDone(records,job,value),stamp=next[uid].updated_at;
 if(!save(next)){render();return;}render();if($('detail').open)openDetail(uid);
 toast(value?'Moved to Done. Not counted as Applied.':'Reopened in To apply.',()=>{
  if(records[uid]?.updated_at!==stamp)return;
  const restored={...records,[uid]:restorePrevious(job,had,previous)};
  if(save(restored)){render();if($('detail').open)openDetail(uid);toast('Status change undone.');}
 });
 $('view-title').focus();
}
document.addEventListener('click',e=>{
 const more=e.target.closest('[data-job-more]');if(more){jobListLimit=more.dataset.jobMore==='all'?Infinity:jobListLimit+100;render();return;}
 const pairButton=e.target.closest('[data-pair-zip]');if(pairButton){
  const job=byUID.get(pairButton.dataset.pairZip);if(!job)return;pairButton.disabled=true;
  window.CareerPairZip.pair(job,url=>fetch(url)).then(bytes=>download('Daniel_Spurr_'+job.id+'_application_pair.zip',bytes,'application/zip')).catch(error=>toast(error.message||'Could not download this pair. The separate files remain available.')).finally(()=>{pairButton.disabled=false;});return;
 }
 const doneButton=e.target.closest('[data-done]');if(doneButton){changeDone(doneButton.dataset.done);return;}
 const closer=e.target.closest('[data-closed]');if(closer){changeClosed(closer.dataset.closed);return;}
 const opener=e.target.closest('[data-open]');if(opener){openDetail(opener.dataset.open);return;}
 const nav=e.target.closest('[data-view]');if(nav){setView(nav.dataset.view);return;}
});
document.addEventListener('change',e=>{
 if(!e.target.matches('[data-applied]'))return;
 const inputs=[...$('results').querySelectorAll('[data-applied]')],index=inputs.indexOf(e.target),inDetail=$('detail').contains(e.target),uid=e.target.dataset.applied;
 changeApplied(uid,e.target.checked);
 if(inDetail){$('detail').querySelector('[data-applied]')?.focus();return;}
 const remaining=[...$('results').querySelectorAll('[data-applied]')];
 if(remaining.length)remaining[Math.min(Math.max(index,0),remaining.length-1)].focus();else $('undo').focus();
});
$('undo').addEventListener('click',()=>{const action=undoAction;if(action)action();});
$('brand').addEventListener('click',e=>{e.preventDefault();setView('today');window.scrollTo({top:0,behavior:window.matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth'});});
$('clear').addEventListener('click',()=>{resetFilters();render();});
let searchTimer;$('search').addEventListener('input',e=>{state.query=e.target.value;clearTimeout(searchTimer);searchTimer=setTimeout(render,100);});
for(const key of ['lane','location','priority','cohort','salary','teer','eligibility','sort'])$(key).addEventListener('change',e=>{state[key]=e.target.value;render();});
document.addEventListener('keydown',e=>{if(e.key==='/'&&!$('detail').open&&!['INPUT','TEXTAREA','SELECT'].includes(document.activeElement.tagName)){e.preventDefault();$('search').focus();}});
$('detail').addEventListener('close',()=>{const button=$('results').querySelector(`[data-open="${activeUID}"]`);if(button)button.focus();else $('view-title').focus();activeUID=null;});
$('detail').addEventListener('click',e=>{if(e.target===$('detail')){const r=$('detail').getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)$('detail').close();}});
window.addEventListener('storage',e=>{if(e.key!==T.KEY&&e.key!==window.PRTracker.KEY)return;try{
 if(e.key===T.KEY){records=T.parseRecords(e.newValue);storageReady=true;mergePR(localStorage.getItem(window.PRTracker.KEY));records=window.CareerJobList.reconcileEmails(all,records,T);}
 else mergePR(e.newValue);
 render();if($('detail').open)openDetail(activeUID);
}catch{toast('Another tab changed the saved data, but it could not be read.');}});
$('backup').addEventListener('click',()=>{
 let content;if(storageReady)content=JSON.stringify({format:'daniel-career-tracker',version:2,tracker_version:4,exported_at:new Date().toISOString(),timezone:T.TIMEZONE,records},null,2);
 else{try{content=localStorage.getItem(T.KEY)||'{}';}catch{toast('Browser storage is unavailable. Try importing a saved backup.');return;}}
 download('Daniel_Spurr_tracker_backup_'+new Date().toISOString().slice(0,10)+'.json',content,'application/json');
});
$('restore').addEventListener('click',()=>$('import-file').click());
$('import-file').addEventListener('change',async e=>{
 const file=e.target.files[0];if(!file)return;
 try{
  if(file.size>5e6)throw Error('This backup is too large.');
  const merged=T.mergeBackup(records,JSON.parse(await file.text()),new Set(byUID.keys()));
  records=T.persist(localStorage,window.CareerJobList.reconcileEmails(all,merged.records,T));storageReady=true;render();if($('detail').open)openDetail(activeUID);
  toast(`Imported ${merged.imported} records.${merged.kept?' Kept '+merged.kept+' newer records.':''}`);
 }catch(error){toast(error.message||'Could not import that backup.');}finally{e.target.value='';}
});
const csvValue=value=>{let s=String(value??'');if(/^[=+@\-\t\r]/.test(s))s="'"+s;return '"'+s.replace(/"/g,'""')+'"';};
$('export-csv').addEventListener('click',()=>{
 let cols,values;const rows=filteredRows();
 if(['pending','recommended','allleads'].includes(state.view)){cols=['Rank','Priority / 100','Score basis','Employer','Role','Location','Decision','Reason','Main gap','Next action','Source','Checked','Resume','Cover letter'];const ranks=new Map((state.view==='allleads'?savedLeads():state.view==='recommended'?recommended():pending()).map((j,i)=>[j.browseKey,i+1]));values=rows.map(j=>[ranks.get(j.browseKey),j.browseScore.total,j.browseScore.label,j.employer,j.title,j.location,j.browseDecision,j.browseReason,j.browseGap,j.hunt_lead?.review?.nextAction||j.hunt_review?.nextAction||'',j.application_url||j.url,j.checked,j.resume_path||'',j.letter_path||'']);}
 else if(auditView()){cols=['Reference','Employer','Role','Decision','Reason','New folder','Existing record','Verified source','Original source','Checked'];values=rows.map(j=>[j.ref,j.employer,j.title,j.decision,j.reason,j.packet_number,j.existing_record,j.verified_url,j.url,j.checked]);}
 else{cols=['Folder','Earlier ID','Batch','Employer','Role','Location','Pattern','Pay','Fit score / 100','Priority / 100','Career fit / 100','TEER','NOC','NOC confidence','CEC checks','Eligibility','Status','Closed timestamp','Fit','Applied','Applied date and time (Toronto)','Applied timestamp (ISO)','Earlier submission date','Deadline','Source status','Source','Checked','Resume','Cover letter','Current vacancy status','Availability checked','Availability reason','Availability evidence','Career application rank'];values=rows.map(j=>{const r=T.record(j,records);return [j.id,j.prior_id,j.cohort,j.employer,j.title,j.location,j.mode,j.pay,j.scope_rank||['october16','october17'].includes(j.kind)?'':R.score(j),j.priority_score,j.career_score,j.teer,j.noc,j.noc_confidence,j.cec_note,j.eligibility,closed(j)?'Closed':applied(j)?'Applied':finished(j)?'Done':'To apply',r.closed_at||'',j.priority,applied(j)?'Yes':'No',T.appliedLabel(j,records),applied(j)?r.applied_at:'',r.submitted_date,j.deadline,j.source_status,j.url,j.checked,j.resume_path,j.letter_path,V.label(j),j.vacancy_audit?.checked_date,j.vacancy_audit?.reason,j.vacancy_audit?.evidence_url,j.scope_rank||(j.kind==='october16'?j.rank:'')];});}
 download('Daniel_Spurr_'+state.view+'_'+new Date().toISOString().slice(0,10)+'.csv','\uFEFF'+[cols,...values].map(row=>row.map(csvValue).join(',')).join('\r\n'),'text/csv;charset=utf-8');
});
for(const lane of [...new Set(all.filter(j=>j.packet||j.kind==='weekend'||j.kind==='expansion').map(j=>j.lane).filter(Boolean))].sort()){const option=document.createElement('option');option.value=lane;option.textContent=lane;$('lane').appendChild(option);}
try{const saved=JSON.parse(sessionStorage.getItem('career-browse-view-v1')||'null');if(saved&&saved.state.view===state.view){for(const k of Object.keys(state))if(typeof saved.state[k]==='string')state[k]=saved.state[k];jobListLimit=Math.max(40,Math.min(all.length+2000,saved.limit||40));$('search').value=state.query;for(const k of ['lane','location','priority','cohort','salary','teer','eligibility','sort'])$(k).value=state[k];requestAnimationFrame(()=>scrollTo(0,saved.scroll||0));}}catch{}
window.addEventListener('pagehide',()=>{try{sessionStorage.setItem('career-browse-view-v1',JSON.stringify({state,limit:jobListLimit,scroll:scrollY}));}catch{}});
document.addEventListener('toggle',async event=>{const detail=event.target;if(!detail.matches?.('details[data-lead-key]')||!detail.open||detail.dataset.loaded||!window.CareerBrowseRuntime)return;detail.dataset.loaded='loading';const box=document.createElement('div');box.setAttribute('role','status');box.textContent='Loading retained source excerpts…';detail.append(box);try{const lead=await window.CareerBrowseRuntime.lead(detail.dataset.leadKey);box.innerHTML=(lead.review?.evidenceMatch?'<p><strong>Your evidence:</strong> '+esc(lead.review.evidenceMatch)+'</p>':'')+(lead.review?.sourceQuotes||[]).map(q=>'<blockquote>'+esc(q)+'</blockquote>').join('');detail.dataset.loaded='yes';}catch(error){box.textContent=error.message+' Close and reopen to retry.';delete detail.dataset.loaded;}},true);
render();
if(window.CareerDiscovery){
 const notice=document.createElement('p');notice.id='live-discovery-status';notice.setAttribute('role','status');notice.innerHTML='<a href="discovery.html">New sources &amp; discoveries</a> · Loading recent imports…';$('results').before(notice);
 window.CareerDiscovery.load().then(data=>{liveDiscoveries=window.CareerDiscovery.queue(data);notice.innerHTML='<a href="discovery.html">New sources &amp; discoveries</a> · '+liveDiscoveries.length+' new leads match your title/location filters.';render();}).catch(()=>{notice.innerHTML='<a href="discovery.html">New sources &amp; discoveries</a> · Recent imports could not be loaded. Your saved list is available.';});
}
if(!['today','pending'].includes(state.view))ensureBrowseArchive().then(render).catch(error=>toast(error.message));
const requestedJob=new URLSearchParams(window.location.search).get('job');
if(requestedJob&&byUID.has(requestedJob))openDetail(requestedJob);
})();
