(()=>{
'use strict';
const D=window.CAREER_DATA;
const $=id=>document.getElementById(id);
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const safeURL=u=>{try{const v=new URL(u);return v.protocol==='https:'?v.href:'#';}catch{return '#';}};
const STAGES=['Completed (user reported)','Prepared','Verify first','Previously found','Submitted','Screen invited','Interviewing','Test','Offer','Accepted','Rejected','Withdrawn','Archived'];
const KEY='daniel-career-search-records-v1';
const state={view:'packets',lane:'',query:'',location:'',priority:'',stage:'',availability:'',sort:'number',from:'',to:'',mature:false};
let records={},activeUID=null,toastTimer;
try{const stored=JSON.parse(localStorage.getItem(KEY)||'{}');if(stored&&typeof stored==='object'&&!Array.isArray(stored))records=stored;}catch{setTimeout(()=>toast('Browser storage is unavailable. Export your updates before closing.'),500);}
const packets=[...D.jobs,...D.history.filter(j=>j.reopened),...D.held];
const all=[...D.jobs,...D.history,...D.held,...D.completed];
const byUID=new Map(all.map(j=>[j.uid,j]));
const priorityRank={'Start here':0,'Next':1,'Selective':2,'Verify first':3,'Deprioritize':4,'Archive':9};
const day=iso=>{if(!/^\d{4}-\d{2}-\d{2}$/.test(iso||''))return null;const t=Date.parse(iso+'T12:00:00Z');return Number.isFinite(t)?t:null;};
const formatDate=iso=>day(iso)?new Intl.DateTimeFormat('en-CA',{day:'numeric',month:'short',year:'numeric',timeZone:'UTC'}).format(new Date(day(iso))):'Not stated';
const isOld=j=>j.kind==='history';
function sourceGroup(j){const s=(j.source_status||'').toLowerCase();if(s.includes('form issue'))return 'issue';if(s.includes('form inspected'))return 'form';if(j.availability==='closed')return 'closed';if(j.availability==='duplicate')return 'duplicate';if(j.availability==='unconfirmed')return 'unconfirmed';if(j.availability==='advert_available_form_unverified')return 'advert';if(s.includes('unconfirmed'))return 'unconfirmed';return 'advert';}
function record(j){return {...(j.initial_record||{}),stage:j.initial_stage||'Previously found',...(j.initial_record||{}),...(records[j.uid]||{})};}
function locationGroup(j){if(/markham/i.test(j.location||''))return 'Markham';if(/^remote/i.test(j.mode||'')||/^remote/i.test(j.location||''))return 'Remote';return /toronto|north york|etobicoke|scarborough/i.test(j.location||'')?'Toronto':'Other';}
const initials=name=>String(name).replace(/[^A-Za-z0-9 ]/g,'').split(/\s+/).filter(Boolean).slice(0,2).map(w=>w[0]).join('');
function badge(priority){const cl=({'Start here':'start','Next':'next','Selective':'selective','Verify first':'verify','Archive':'archive','Deprioritize':'selective'})[priority]||'next';return `<span class="badge ${cl}">${esc(priority||'Previous lead')}</span>`;}
function stageBadge(stage){return `<span class="stage-badge ${['Submitted','Screen invited','Interviewing','Test','Offer','Accepted'].includes(stage)?'sent':''}">${esc(stage)}</span>`;}
function toast(message){$('toast').textContent=message;$('toast').classList.add('show');clearTimeout(toastTimer);toastTimer=setTimeout(()=>$('toast').classList.remove('show'),4200);}
function saveRecords(){try{localStorage.setItem(KEY,JSON.stringify(records));return true;}catch{toast('Could not save in this browser. Use Export backup before closing.');return false;}}
function download(name,content,type){const blob=new Blob([content],{type});const url=URL.createObjectURL(blob);const a=document.createElement('a');a.href=url;a.download=name;document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);}
function refreshStats(){
 $('nav-apps').textContent=all.filter(j=>day(record(j).submitted_date)).length;
 const counts={'nav-packets':packets.length,'nav-new':D.jobs.length,'nav-reopened':D.history.filter(j=>j.reopened).length,'nav-held':D.held.length,'nav-completed':D.completed.length,'nav-history':D.history.length,'nav-audit':D.audit.length};
 for(const [id,n] of Object.entries(counts))$(id).textContent=n;
 $('stats').innerHTML=[
 ['NEW ROLES',D.jobs.length,D.meta.new_employers+' employers; includes 12 Vosyn placements'],
 ['PREVIOUS ADVERTS FOUND',D.meta.reopened_count,'Filtered from all 239 earlier records'],
 ['HELD PAIRS COMPLETED',D.held.length,'Both documents added; gaps remain visible'],
 ['NUMBERED PDF PAIRS',packets.length,'Folders 001–140 match this dashboard']
 ].map(([label,value,note])=>`<div class="stat"><span class="stat-label">${label}</span><div class="stat-value">${value}</div><span class="stat-note">${note}</span></div>`).join('');
}
function renderLanes(){const lanes=[...new Set(packets.map(j=>j.lane))];lanes.sort((a,b)=>a==='Environment & policy'?-1:b==='Environment & policy'?1:a.localeCompare(b));$('lanes').innerHTML=lanes.map(l=>`<button data-lane="${esc(l)}" class="${state.lane===l?'active':''}"><span>${esc(l)}</span><b>${packets.filter(j=>j.lane===l).length}</b></button>`).join('');}
function renderDates(){
 const picks=['amnesty_campaigns','past_045','past_140','past_232'];
 $('time-sensitive').innerHTML=picks.map(k=>{
  const j=packets.find(j=>j.key===k);if(!j)return '';
  return `<button class="deadline-card" data-open="${j.uid}"><span class="deadline-date">${esc(formatDate(j.deadline))} · DEADLINE</span><strong>${esc(j.id)} · ${esc(j.employer)}</strong><small>${esc(j.priority)} · ${j.kind==='history'?'Check your existing application first.':'Resume and cover letter prepared.'}</small></button>`;
 }).join('');
}
function resetFilters(){Object.assign(state,{lane:'',query:'',location:'',priority:'',stage:'',availability:'',sort:'number',from:'',to:'',mature:false});for(const id of ['search','location','priority','stage','availability','cohort-from','cohort-to','lane-select'])$(id).value='';$('sort').value='number';$('mature-only').checked=false;}
function setView(view){state.view=view;resetFilters();render();}
function baseRows(){if(state.view==='packets')return packets;if(state.view==='reopened')return D.history.filter(j=>j.reopened);if(state.view==='held')return D.held;if(state.view==='completed')return D.completed;if(state.view==='history')return D.history;if(state.view==='audit')return D.audit;if(state.view==='applications')return all.filter(j=>day(record(j).submitted_date)||['Submitted','Screen invited','Interviewing','Test','Offer','Accepted','Rejected','Withdrawn'].includes(record(j).stage));return D.jobs;}
function filteredRows(){
 let rows=baseRows().filter(j=>{
  const r=state.view==='audit'?{}:record(j);
  if(state.lane&&j.lane!==state.lane)return false;
  if(state.location&&locationGroup(j)!==state.location)return false;
  if(state.priority&&j.priority!==state.priority&&j.decision!==state.priority)return false;
  if(state.stage&&r.stage!==state.stage)return false;
  if(state.availability&&sourceGroup(j)!==state.availability)return false;
  if(state.from&&(!r.submitted_date||r.submitted_date<state.from))return false;
  if(state.to&&(!r.submitted_date||r.submitted_date>state.to))return false;
  if(state.mature&&(!day(r.submitted_date)||Date.now()-day(r.submitted_date)<21*86400000))return false;
  if(state.query){const hay=[j.employer,j.title,j.location,j.lane,j.duties,j.requirements,j.assets,j.gap,j.reason,j.pay,j.requisition,j.id,j.prior_id,j.source_status,j.status_reason,j.cohort,r.notes,r.next_action].filter(Boolean).join(' ').toLowerCase();if(!hay.includes(state.query.toLowerCase()))return false;}
  return true;
 });
 rows.sort((a,b)=>{
  if(state.sort==='number'){if(state.view==='history')return String(a.prior_id||a.id).localeCompare(String(b.prior_id||b.id));return (a.batch_number??99999)-(b.batch_number??99999)||String(a.id||a.employer).localeCompare(String(b.id||b.employer));}
  if(state.sort==='employer')return a.employer.localeCompare(b.employer)||a.title.localeCompare(b.title);
  if(state.sort==='deadline')return (a.deadline||'9999').localeCompare(b.deadline||'9999')||a.employer.localeCompare(b.employer);
  if(state.sort==='next_due')return (record(a).next_due||'9999').localeCompare(record(b).next_due||'9999');
  return (priorityRank[a.priority]??8)-(priorityRank[b.priority]??8)||(a.id||a.employer).localeCompare(b.id||b.employer);
 });
 return rows;
}
function docs(j){return j.packet?`<div class="docs-inline"><a href="${esc(j.resume_path)}" target="_blank" rel="noopener" aria-label="Resume for ${esc(j.employer)}">Resume</a><a href="${esc(j.letter_path)}" target="_blank" rel="noopener" aria-label="Cover letter for ${esc(j.employer)}">Cover letter</a></div>`:'';}
function renderJobs(rows){
 if(!rows.length){$('results').innerHTML=`<div class="empty"><strong>${state.view==='applications'?'No matching applications recorded.':'No matches in this view.'}</strong>${state.view==='applications'?'Open a job and enter its actual submission date when you apply.':'Try another route or clear a filter.'}</div>`;return;}
 if(state.view==='audit'){
  $('results').innerHTML=`<table><thead><tr><th style="width:30%">EMPLOYER / ROLE</th><th style="width:17%">DECISION</th><th style="width:43%">REASON</th><th style="width:10%">SOURCE</th></tr></thead><tbody>${rows.map(j=>`<tr><td><div class="employer-name">${esc(j.employer)}</div><div class="subline">${esc(j.title)}</div></td><td>${badge(j.decision)}</td><td class="archive-reason">${esc(j.reason)}<span class="subline">Checked ${formatDate(j.checked)}</span></td><td>${j.url?`<a class="source-link" href="${safeURL(j.url)}" target="_blank" rel="noopener noreferrer">Advert</a>`:'No exact link'}</td></tr>`).join('')}</tbody></table>`;return;
 }
 $('results').innerHTML=`<table><thead><tr><th class="job-col">FOLDER / EMPLOYER / ROLE</th><th class="location-col">LOCATION / PATTERN</th><th class="pay-col">ADVERTISED PAY</th><th class="priority-col">FIT / SOURCE CHECK</th><th class="stage-col">YOUR RECORD / FILES</th></tr></thead><tbody>${rows.map(j=>{
  const r=record(j);const status=j.source_status||'Earlier record';
  return `<tr><td><div class="employer-line"><span class="folder-number">${esc(j.id||j.prior_id)}</span><span class="employer-name">${esc(j.employer)}</span></div><button class="job-title" data-open="${j.uid}">${esc(j.title)}</button><div class="job-meta">${esc(j.cohort||'Earlier work')}${j.prior_id&&j.id!==j.prior_id?' · '+esc(j.prior_id):''}${j.deadline?' · Due '+formatDate(j.deadline):''}</div></td><td>${esc(j.location||'Not established')}<span class="subline">${esc(j.mode||'See record for availability')}</span></td><td>${esc(j.pay||'Not recorded')}<span class="subline">${esc(j.kind==='completed'?'Earlier completed batch':j.employment||'')}</span></td><td>${badge(j.priority)}<span class="subline source-state ${sourceGroup(j)==='closed'?'closed':''}">${esc(status)}</span></td><td>${stageBadge(r.stage)}${r.submitted_date?`<span class="subline">Applied ${formatDate(r.submitted_date)}</span>`:''}${r.next_due?`<span class="subline">Next: ${formatDate(r.next_due)}</span>`:''}${docs(j)}${!j.packet?'<span class="subline">Historical record only</span>':''}</td></tr>`;
 }).join('')}</tbody></table>`;
}
function renderCohort(rows){
 const show=state.view==='applications';$('cohort').hidden=!show;
 if(!show){$('cohort-stats').innerHTML='';return;}
 const dated=rows.filter(j=>day(record(j).submitted_date));const screened=dated.filter(j=>day(record(j).first_screen_date));
 const rate=dated.length?`${Math.round(100*screened.length/dated.length)}%`:'—';
 const submittedCount=dated.length;
 $('cohort-stats').innerHTML=[['Dated submissions',submittedCount],['At least one screen',screened.length],['Screen rate',rate]].map(([label,value])=>`<div class="mini-stat"><b>${value}</b>${esc(label)}${label==='Screen rate'&&dated.length?` (${screened.length}/${dated.length})`:''}</div>`).join('');
}
function render(){
 const titles={
 packets:['All numbered application packs','Folders 001–140 match the ZIP and index. Start here and Next identify the closer matches; Selective and Verify first retain specific gaps. Deprioritize marks a substantial mismatch, even where a requested draft is included.'],
 jobs:['51 new career roles','Distinct from the previous batch, the 239 historical groups and identifiable earlier screening records. Includes 12 separate Vosyn internships; choose the best fits first. An available advert does not prove that every application step is open.'],
 reopened:['Previous roles with adverts available','79 in-scope roles recovered from the previous 239. Check your existing application before submitting again. Qualification gaps and application-form checks are shown separately.'],
 held:['Previously held, now with both documents','All 10 held roles have a resume and cover letter. Unknown credentials, software proficiency, work-authorization details and personal answers remain explicit in the private notes.'],
 completed:['Earlier batch completed','Your report that the previous prepared roles are completed is preserved here. No submission date, receipt or outcome has been invented; existing browser records remain in place. The 10 formerly held roles have their own view.'],
 applications:['Applications & follow-through','Record actual submission and first-screen dates. Filter the submission cohort below; preparing a PDF never counts as submitting an application.'],
 history:['All 239 previous records','Every earlier group was rechecked. The audit distinguishes available adverts, closed or expired roles, unresolved links, duplicate aliases and roles outside the requested locations. Current packet folders are cross-referenced to their PAST identifiers.'],
 audit:['Screening decisions','Earlier screening decisions and the new search exclusions remain available for future duplicate checks. Read each decision date; an old exclusion is not a current availability check.']};
 const [title,help]=titles[state.view];$('view-title').textContent=title;$('view-help').textContent=help;
 document.querySelectorAll('[data-view]').forEach(b=>b.classList.toggle('active',b.dataset.view===state.view));
 const special=state.view==='audit';$('stage').disabled=special;$('location').disabled=special;$('availability').disabled=special;$('lane-select').disabled=special;$('lane-select').value=state.lane;
 const chips=[];
 if(['jobs','packets','reopened','held'].includes(state.view)){
  for(const p of ['Start here','Next','Selective','Verify first','Deprioritize']){const n=baseRows().filter(j=>j.priority===p).length;if(n)chips.push(`<button class="chip ${state.priority===p?'active':''}" data-priority="${p}">${p}<b>${n}</b></button>`);}
  if(state.lane)chips.push(`<button class="chip active" data-clear-lane="true">${esc(state.lane)} ×</button>`);
 }
 $('chips').innerHTML=chips.join('');$('chips').hidden=!chips.length;
 const rows=filteredRows();$('result-count').textContent=`${rows.length} of ${baseRows().length} records${state.lane?' · '+state.lane:''}`;
 refreshStats();renderLanes();renderJobs(rows);renderCohort(rows);
}
function fact(label,text,cls=''){if(!text)return '';return `<section class="detail-section ${cls}"><h3>${label}</h3><p>${esc(text)}</p></section>`;}
function formInput(name,label,value,opts={}){const full=opts.full?' full':'';if(opts.area)return `<label class="${full}">${label}<textarea name="${name}" maxlength="12000">${esc(value||'')}</textarea></label>`;return `<label class="${full}">${label}<input type="${opts.type||'text'}" name="${name}" value="${esc(value||'')}" maxlength="2500"></label>`;}
function openDetail(uid){
 const j=byUID.get(uid);if(!j)return;activeUID=uid;const r=record(j),historical=isOld(j);
 const body=fact('Record',j.cohort)+fact('Current availability',j.source_status)+fact('Central work',j.duties)+fact('Required',j.requirements)+fact('Preferred / assets',j.assets)+fact('Largest gap',j.gap,'detail-note')+fact('Evidence to use',j.evidence,'detail-evidence')+fact('Application route',j.form_note)+fact('Before upload',j.application_note)+fact('Additional material',j.missing_attachment)+fact('Earlier identifier',j.prior_id)+fact('History note',j.status_reason)+fact('Completion report',j.completion_note);
 const titleMeta=(j.id||j.prior_id)+' · '+(j.priority||'History');
 $('detail-content').innerHTML=`<header class="detail-top"><button class="close" id="close-detail" aria-label="Close role details">×</button><h2 id="detail-title">${esc(j.title)}</h2><p class="detail-meta">${esc(titleMeta)}</p><p>${esc(j.employer)} · ${esc(j.location||'Location not recorded')}</p><p>${esc(j.pay||'Pay not recorded')}${j.employment?' · '+esc(j.employment):''}</p>${j.deadline?`<p>Deadline: ${formatDate(j.deadline)}</p>`:''}${j.event?`<p>${esc(j.event.text)}</p>`:''}</header>
 <div class="detail-actions">${j.packet?`<a class="button primary" href="${esc(j.resume_path)}" target="_blank" rel="noopener">Open resume</a><a class="button" href="${esc(j.letter_path)}" target="_blank" rel="noopener">Open cover letter</a>`:!historical?'<span class="badge verify">Historical record</span>':''}${j.notes_path?`<a class="button" href="${esc(j.notes_path)}" target="_blank" rel="noopener">Private notes</a>`:''}${j.application_combined_path?`<a class="button" href="${esc(j.application_combined_path)}" target="_blank" rel="noopener">Combined application PDF</a>`:''}<a class="button" href="${safeURL(j.application_url||j.url)}" target="_blank" rel="noopener noreferrer">Open application route</a></div>
 <div class="detail-body"><div>${body}${fact('Vacancy identity',j.requisition?'Employer requisition: '+j.requisition:j.linkedin_id?'LinkedIn advert ID: '+j.linkedin_id+'; employer requisition not exposed.':'Employer requisition not recorded.')}<section class="detail-section"><h3>Source & check</h3><p>${esc(j.source_type||'Recovered record')} · checked ${formatDate(j.checked||j.checked_date)}</p><a class="source-link" href="${safeURL(j.url)}" target="_blank" rel="noopener noreferrer">${esc(j.employer)} vacancy</a>${j.document_version?`<p style="margin-top:7px">Document version: ${esc(j.document_version)}</p>`:''}</section></div>
 <form id="record-form" class="record-form"><h3>Your application record</h3><p class="form-hint">Keep actual dates and receipt details. Changing a stage does not invent an application date. Your updates save in this browser.</p><div class="form-grid">
 <label>Current stage<select name="stage">${STAGES.map(s=>`<option${s===r.stage?' selected':''}>${s}</option>`).join('')}</select></label>
 ${formInput('submitted_date','Submission date',r.submitted_date,{type:'date'})}
 ${formInput('email','Email used',r.email,{type:'email',full:true})}
 ${formInput('receipt','Receipt / portal evidence',r.receipt,{full:true})}
 ${formInput('first_screen_date','First screen invitation',r.first_screen_date,{type:'date'})}
 ${formInput('last_response_date','Last employer response',r.last_response_date,{type:'date'})}
 ${formInput('interview_dates','Interview dates / rounds',r.interview_dates,{full:true})}
 ${formInput('test_date','Test date',r.test_date,{type:'date'})}
 ${formInput('offer_date','Offer date',r.offer_date,{type:'date'})}
 ${formInput('outcome','Outcome / latest response',r.outcome,{full:true})}
 ${formInput('contact_route','Contact route / actual contact',r.contact_route,{full:true})}
 ${formInput('document_version','Document version used',r.document_version,{full:true})}
 ${formInput('next_action','Next action',r.next_action??j.next_action,{full:true})}
 ${formInput('next_due','Next action due',r.next_due,{type:'date'})}
 ${formInput('feedback','Employer feedback (quote or labelled interpretation)',r.feedback,{area:true,full:true})}
 ${formInput('notes','Your notes',r.notes,{area:true,full:true})}
 </div><div class="form-footer"><button type="submit" class="button primary">Save record</button><small>Preserves earlier dates.</small></div></form></div>`;
 $('close-detail').addEventListener('click',()=>$('detail').close());
 $('record-form').addEventListener('submit',e=>{e.preventDefault();const values=Object.fromEntries(new FormData(e.currentTarget));records[uid]={...records[uid],...values,updated_at:new Date().toISOString()};const ok=saveRecords();render();if(ok)toast('Application record saved in this browser.');});
 if(!$('detail').open)$('detail').showModal();$('detail').scrollTop=0;
}
document.addEventListener('click',e=>{
 const opener=e.target.closest('[data-open]');if(opener){openDetail(opener.dataset.open);return;}
 const nav=e.target.closest('[data-view]');if(nav){setView(nav.dataset.view);return;}
 const lane=e.target.closest('[data-lane]');if(lane){state.view='packets';state.lane=state.lane===lane.dataset.lane?'':lane.dataset.lane;render();return;}
 const chip=e.target.closest('[data-priority]');if(chip){state.priority=state.priority===chip.dataset.priority?'':chip.dataset.priority;$('priority').value=state.priority;render();return;}
 if(e.target.closest('[data-clear-lane]')){state.lane='';render();}
});
$('brand').addEventListener('click',e=>{e.preventDefault();setView('packets');window.scrollTo({top:0,behavior:'smooth'});});
$('clear').addEventListener('click',()=>{resetFilters();render();});
$('search').addEventListener('input',e=>{state.query=e.target.value;render();});
for(const key of ['location','priority','stage','availability','sort'])$(key).addEventListener('change',e=>{state[key]=e.target.value;render();});
$('lane-select').addEventListener('change',e=>{state.lane=e.target.value;render();});
for(const [id,key] of [['cohort-from','from'],['cohort-to','to']])$(id).addEventListener('change',e=>{state[key]=e.target.value;render();});
$('mature-only').addEventListener('change',e=>{state.mature=e.target.checked;render();});
document.addEventListener('keydown',e=>{if(e.key==='/'&&!$('detail').open&&!['INPUT','TEXTAREA','SELECT'].includes(document.activeElement.tagName)){e.preventDefault();$('search').focus();}});
$('detail').addEventListener('click',e=>{if(e.target===$('detail')){const rect=$('detail').getBoundingClientRect();if(e.clientX<rect.left||e.clientX>rect.right||e.clientY<rect.top||e.clientY>rect.bottom)$('detail').close();}});
$('backup').addEventListener('click',()=>download('Daniel_Spurr_tracker_backup_'+new Date().toISOString().slice(0,10)+'.json',JSON.stringify({format:'daniel-career-tracker',version:1,exported_at:new Date().toISOString(),batch:D.meta.checked,records},null,2),'application/json'));
$('restore').addEventListener('click',()=>$('import-file').click());
const fields=new Set(['stage','submitted_date','email','receipt','first_screen_date','last_response_date','interview_dates','test_date','offer_date','outcome','contact_route','document_version','next_action','next_due','feedback','notes','updated_at']);
$('import-file').addEventListener('change',async e=>{
 const file=e.target.files[0];if(!file)return;
 try{
  if(file.size>5e6)throw Error('This backup is too large.');
  const data=JSON.parse(await file.text());if(data.format!=='daniel-career-tracker'||data.version!==1||!data.records||typeof data.records!=='object'||Array.isArray(data.records))throw Error('Choose a backup exported from this dashboard.');
  const imported={};let count=0,kept=0;
  for(const [uid,val]of Object.entries(data.records)){
   if(!/^[a-f0-9]{20}$/.test(uid)||!val||typeof val!=='object'||Array.isArray(val))continue;
   if(!byUID.has(uid))continue;
   const clean={};for(const [k,v]of Object.entries(val)){if(fields.has(k)&&typeof v==='string'&&v.length<=12000)clean[k]=v;}
   if(clean.stage&&!STAGES.includes(clean.stage))delete clean.stage;
   if(records[uid]?.updated_at&&clean.updated_at&&records[uid].updated_at>clean.updated_at){kept++;continue;}
   imported[uid]={...(records[uid]||{}),...clean};count++;
  }
  records={...records,...imported};saveRecords();render();toast(`Imported ${count} records.${kept?' Kept '+kept+' newer local records.':''}`);
 }catch(err){toast(err.message||'Could not read that backup.');}finally{e.target.value='';}
});
const csvValue=v=>{let s=String(v??'');if(/^[=+@\-\t\r]/.test(s))s="'"+s;return '"'+s.replace(/"/g,'""')+'"';};
$('export-csv').addEventListener('click',()=>{
 const rows=filteredRows();let cols,values;
 if(state.view==='audit'){cols=['Employer','Role','Decision','Reason','Source','Checked'];values=rows.map(j=>[j.employer,j.title,j.decision,j.reason,j.url,j.checked]);}
 else{cols=['Folder number','Earlier ID','Cohort','Source status','Employer','Role','Lane','Location','Working pattern','Advertised pay','Employment','Priority','Stage','Source','Requisition','Checked','Deadline','Gap','Resume','Cover letter','Submitted date','Email used','Receipt','First screen invitation','Interview dates','Outcome','Next action','Next due','Feedback','Notes'];values=rows.map(j=>{const r=record(j);return[j.id,j.prior_id,j.cohort,j.source_status,j.employer,j.title,j.lane,j.location,j.mode,j.pay,j.employment,j.priority,r.stage,j.url,j.requisition,j.checked,j.deadline,j.gap,j.resume_path,j.letter_path,r.submitted_date,r.email,r.receipt,r.first_screen_date,r.interview_dates,r.outcome,r.next_action,r.next_due,r.feedback,r.notes];});}
 download('Daniel_Spurr_'+state.view+'_'+new Date().toISOString().slice(0,10)+'.csv','\uFEFF'+[cols,...values].map(r=>r.map(csvValue).join(',')).join('\r\n'),'text/csv;charset=utf-8');
});
for(const s of STAGES){const o=document.createElement('option');o.value=s;o.textContent=s;$('stage').appendChild(o);}
for(const l of [...new Set(packets.map(j=>j.lane))].sort()){const o=document.createElement('option');o.value=l;o.textContent=l;$('lane-select').appendChild(o);}
renderDates();render();
})();
