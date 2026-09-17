(()=>{
'use strict';
const D=window.CAREER_DATA,T=window.CareerTracker,$=id=>document.getElementById(id);
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const safeURL=u=>{try{const url=new URL(u);return url.protocol==='https:'?url.href:'';}catch{return '';}};
const all=[...D.jobs,...D.history,...D.held,...D.completed,...(D.imports||[]),...(D.additions||[])];
const byUID=new Map(all.map(j=>[j.uid,j]));
const numbered=all.filter(j=>j.batch_number&&j.packet);
const latestUIDs=new Set(D.meta.latest_batch_uids||[]);
const requestedView=new URLSearchParams(window.location.search).get('view');
const state={view:['pending','sept17','imports','applied','history','review','audit'].includes(requestedView)?requestedView:'pending',query:'',lane:'',location:'',priority:'',cohort:'',sort:'number'};
const priorityRank={'Start here':0,'Next':1,'Selective':2,'Verify first':3,'Deprioritize':4,'Archive':9};
let records={},storageReady=true,activeUID=null,toastTimer,undoAction=null;
try{records=T.parseRecords(localStorage.getItem(T.KEY));}catch{storageReady=false;setTimeout(()=>toast('Saved ticks could not be read. Import a backup to restore them.'),300);}
const applied=j=>T.isApplied(j,records);
const pending=()=>all.filter(j=>j.packet&&!applied(j));
const auditView=()=>['audit','review'].includes(state.view);
const cohort=j=>j.kind==='history'&&j.reopened?'reopened':j.kind;
function locationGroup(j){if(/^remote/i.test(j.mode||'')||/^remote/i.test(j.location||''))return 'Remote';if(/markham/i.test(j.location||''))return 'Markham';if(/ajax/i.test(j.location||''))return 'Ajax';return /toronto|north york|etobicoke|scarborough/i.test(j.location||'')?'Toronto':'Other';}
function badge(value){const style=({'Start here':'start','Next':'next','Selective':'selective','Verify first':'verify','Deprioritize':'gap','Archive':'archive','Added':'next','Already recorded':'archive','Unconfirmed':'verify','Outside requested area':'gap','Speculative, no vacancy':'archive'})[value]||'archive';return `<span class="badge ${style}">${esc(value||'Earlier record')}</span>`;}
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
function resetFilters(){for(const key of ['query','lane','location','priority','cohort'])state[key]='';state.sort=state.view==='applied'?'recent':'number';$('search').value='';for(const key of ['lane','location','priority','cohort','sort'])$(key).value=state[key];}
function setView(view){state.view=view;resetFilters();const url=new URL(window.location.href);url.searchParams.set('view',view);window.history.replaceState(null,'',url);render();}
function baseRows(){
 if(state.view==='pending')return pending();
 if(state.view==='sept17')return all.filter(j=>latestUIDs.has(j.uid)&&!applied(j));
 if(state.view==='imports')return (D.imports||[]).filter(j=>!applied(j));
 if(state.view==='applied')return all.filter(applied);
 if(state.view==='history')return D.history;
 if(state.view==='review')return D.claude_audit||[];
 return D.audit;
}
function filteredRows(){
 const review=auditView();
 return baseRows().filter(j=>{
  if(!review&&state.lane&&j.lane!==state.lane)return false;
  if(!review&&state.location&&locationGroup(j)!==state.location)return false;
  if(!review&&state.priority&&j.priority!==state.priority)return false;
  if(!review&&state.cohort&&cohort(j)!==state.cohort)return false;
  const hay=[j.employer,j.title,j.location,j.lane,j.requirements,j.duties,j.gap,j.reason,j.pay,j.requisition,j.id,j.prior_id,j.ref,j.claude_ref,j.decision,j.existing_record,j.packet_number,j.cohort].filter(Boolean).join(' ').toLowerCase();
  return !state.query||hay.includes(state.query.toLowerCase());
 }).sort((a,b)=>{
  if(state.sort==='employer')return a.employer.localeCompare(b.employer)||a.title.localeCompare(b.title);
  if(!review&&state.sort==='priority')return (priorityRank[a.priority]??8)-(priorityRank[b.priority]??8)||(a.batch_number??9999)-(b.batch_number??9999);
  if(!review&&state.sort==='deadline')return (a.deadline||'9999').localeCompare(b.deadline||'9999')||a.employer.localeCompare(b.employer);
  if(!review&&state.sort==='recent')return T.appliedOrder(b,records)-T.appliedOrder(a,records)||(a.batch_number??9999)-(b.batch_number??9999);
  if(state.view==='history')return String(a.prior_id||a.id).localeCompare(String(b.prior_id||b.id));
  if(state.view==='review')return a.ref.localeCompare(b.ref);
  return (a.batch_number??9999)-(b.batch_number??9999)||String(a.id||a.employer).localeCompare(String(b.id||b.employer));
 });
}
function checkControl(j,detail=false){
 const checked=applied(j),label=checked?'Applied':'Mark applied';
 return `<label class="apply-check${checked?' checked':''}"><input type="checkbox" data-applied="${j.uid}" ${checked?'checked':''} aria-label="${label}: ${esc(j.employer)}, ${esc(j.title)}"><span>${detail?label:'Applied'}</span></label>`;
}
function docLinks(j){return j.packet?`<div class="doc-links"><a href="${esc(j.resume_path)}" target="_blank" rel="noopener">Resume</a><a href="${esc(j.letter_path)}" target="_blank" rel="noopener">Cover letter</a>${j.packet_zip_path?`<a href="${esc(j.packet_zip_path)}" download>Download pair</a>`:''}${j.application_combined_path?`<a href="${esc(j.application_combined_path)}" target="_blank" rel="noopener">Combined PDF</a>`:''}</div>`:'<span class="metadata">Historical record; no current pack</span>';}
function renderJobs(rows){
 if(!rows.length){
  const noFilters=!['query','lane','location','priority','cohort'].some(k=>state[k]);
  const done=noFilters&&['pending','imports','sept17'].includes(state.view);
  $('results').innerHTML=`<div class="empty"><h3>${done?'All done in this list.':state.view==='applied'&&noFilters?'Your applications will appear here.':'No matching roles.'}</h3><p>${done?'Your ticked jobs are in Applied.':state.view==='applied'&&noFilters?'Tick a job after you submit it.':'Try another keyword or clear the filters.'}</p>${done?'<button class="button" data-view="applied">Go to Applied</button>':''}</div>`;return;
 }
 $('results').innerHTML=`<div class="job-list">${rows.map(j=>{
  const done=applied(j),url=safeURL(j.application_url||j.url);
  return `<article class="job-row${done?' is-applied':''}" aria-label="${esc(j.employer)}: ${esc(j.title)}">
   <div class="check-cell">${checkControl(j)}</div>
   <div class="job-main"><div class="employer-line"><span class="folder-number">${esc(j.id||j.prior_id)}</span><strong>${esc(j.employer)}</strong></div><button class="job-title" data-open="${j.uid}">${esc(j.title)}</button><p class="metadata">${esc(j.location||'Location not confirmed')} · ${esc(j.mode||'See role details')}${j.deadline?' · <strong>Due '+esc(T.dateLabel(j.deadline))+'</strong>':''}</p><p class="metadata">${esc(j.cohort||'Previous work')}${j.prior_id&&j.id!==j.prior_id?' · '+esc(j.prior_id):''}</p>${done?`<p class="applied-time">${esc(T.appliedLabel(j,records))}</p>`:''}</div>
   <div class="job-fit">${badge(j.priority)}<p>${esc(j.pay||'Pay not stated')}</p><span class="metadata">${esc(j.source_status||j.status_reason||'Earlier record')}</span></div>
   <div class="job-actions">${docLinks(j)}${url?`<a class="application-link" href="${url}" target="_blank" rel="noopener noreferrer">Open application <span aria-hidden="true">↗</span></a>`:''}<button class="text-button detail-link" data-open="${j.uid}">Role details & gaps</button></div>
  </article>`;
 }).join('')}</div>`;
}
function renderAudit(rows){
 if(!rows.length){$('results').innerHTML='<div class="empty"><h3>No matching decisions.</h3><p>Try another keyword.</p></div>';return;}
 $('results').innerHTML=`<div class="audit-list">${rows.map(j=>{
  const url=safeURL(j.verified_url||j.url);const match=numbered.find(x=>x.id===j.packet_number);
  return `<article class="audit-row"><div><span class="metadata">${esc(j.ref||'Earlier screening')}</span><h3>${esc(j.employer)}</h3><p>${esc(j.title)}</p>${j.existing_record?`<p class="metadata">Existing record: ${esc(j.existing_record)}</p>`:''}</div><div>${badge(j.decision)}<p>${esc(j.reason)}</p><span class="metadata">Checked ${esc(T.dateLabel(j.checked))}</span></div><div class="audit-links">${match?`<button class="text-button" data-open="${match.uid}">Open folder ${esc(match.id)}</button>`:''}${url?`<a href="${url}" target="_blank" rel="noopener noreferrer">${j.verified_url?'Verified advert':'Original source'} ↗</a>`:'<span class="metadata">No individual source link</span>'}</div></article>`;
 }).join('')}</div>`;
}
function refreshStats(){
 const counts={pending:pending().length,sept17:all.filter(j=>latestUIDs.has(j.uid)&&!applied(j)).length,imports:(D.imports||[]).filter(j=>!applied(j)).length,applied:all.filter(applied).length,history:D.history.length,review:(D.claude_audit||[]).length,audit:D.audit.length};
 for(const [id,n] of Object.entries(counts))$('nav-'+id).textContent=n;
 $('stats').innerHTML=[['To apply',counts.pending,'Documents ready','pending'],['Applied',counts.applied,'Your saved and reported applications','applied'],['17 September',latestUIDs.size,'5 new roles · 3 refreshed document pairs','sept17']].map(([label,value,note,view])=>`<button class="stat" data-view="${view}"><span>${label}</span><strong>${value}</strong><small>${note}</small></button>`).join('');
}
function render(){
 const titles={
  pending:['To apply','Open the documents and application link. Tick the box once you have submitted.'],
  sept17:['17 September applications','Eight tailored pairs: five added roles and three refreshed records. Read the pay and eligibility notes before applying. Ticked roles move to Applied.'],
  imports:['Claude additions','16 new document pairs, after duplicate and location checks. Ticked roles move to Applied. Most are substantial stretches; read the gaps first.'],
  applied:['Applied','Your ticked jobs and the earlier batch you reported completed. Untick a job to remove it from this section.'],
  history:['Previous work','All 239 earlier records, with availability checks and links to the 79 recovered packs. Check an existing application before submitting again.'],
  review:['Claude list review','56 rows reviewed: 16 additions, 19 already recorded, 4 outside your area, 16 unconfirmed and 1 speculative entry.'],
  audit:['Earlier screening','Earlier search exclusions remain here for duplicate checks. Each decision has its own date.']
 };
 const [title,help]=titles[state.view];$('view-title').textContent=title;$('view-help').textContent=help;
 document.querySelectorAll('[data-view]').forEach(b=>{const active=b.dataset.view===state.view;b.classList.toggle('active',active);if(active)b.setAttribute('aria-current','page');else b.removeAttribute('aria-current');});
 for(const id of ['lane','location','priority','cohort'])$(id).parentElement.hidden=auditView();
 $('sort').disabled=auditView();
 const rows=filteredRows();$('result-count').textContent=`${rows.length} of ${baseRows().length} ${auditView()?'decisions':'roles'}`;
 if(auditView())renderAudit(rows);else renderJobs(rows);refreshStats();
}
function fact(label,text,cls=''){return text?`<section class="detail-section ${cls}"><h3>${esc(label)}</h3><p>${esc(text)}</p></section>`:'';}
function openDetail(uid){
 const j=byUID.get(uid);if(!j)return;activeUID=uid;const url=safeURL(j.application_url||j.url),source=safeURL(j.url);
 $('detail-content').innerHTML=`<header class="detail-top"><button class="close" id="close-detail" aria-label="Close role details">×</button><h2 id="detail-title">${esc(j.title)}</h2><p>${esc(j.id||j.prior_id)} · ${esc(j.employer)}</p><p>${esc(j.location||'Location not recorded')} · ${esc(j.mode||'')}</p><p>${esc(j.pay||'Pay not stated')}${j.employment?' · '+esc(j.employment):''}</p>${j.deadline?`<p><strong>Deadline: ${esc(T.dateLabel(j.deadline))}</strong></p>`:''}</header>
  <div class="detail-check">${checkControl(j,true)}<span>${applied(j)?esc(T.appliedLabel(j,records)):'Tick after submitting. Date and time save automatically.'}</span></div>
  <div class="detail-actions">${j.packet?`<a class="button" href="${esc(j.resume_path)}" target="_blank" rel="noopener">Open resume</a><a class="button" href="${esc(j.letter_path)}" target="_blank" rel="noopener">Open cover letter</a>`:''}${j.packet_zip_path?`<a class="button" href="${esc(j.packet_zip_path)}" download>Download pair</a>`:''}${j.application_combined_path?`<a class="button" href="${esc(j.application_combined_path)}" target="_blank" rel="noopener">Combined application PDF</a>`:''}${j.academic_cv_path?`<a class="button" href="${esc(j.academic_cv_path)}" target="_blank" rel="noopener">Academic CV</a>`:''}${url?`<a class="button primary" href="${url}" target="_blank" rel="noopener noreferrer">Open application ↗</a>`:''}</div>
  <div class="detail-body">${fact('Fit and main gap',j.gap,'detail-note')}${fact('Central work',j.duties)}${fact('Required experience',j.requirements)}${fact('Preferred experience',j.assets)}${fact('Evidence in your documents',j.evidence)}${fact('TEER assessment',j.teer_note)}${fact('Application instructions',[j.form_note,j.application_note,j.missing_attachment].filter(Boolean).join(' '))}${fact('Availability',[j.source_status,j.status_reason].filter(Boolean).join('. '))}${fact('Earlier record',[j.prior_id,j.completion_note].filter(Boolean).join(' · '))}${j.event?fact('Timing',j.event.text):''}<section class="detail-section"><h3>Source and check</h3><p>${esc(j.source_type||'Earlier record')} · ${esc(T.dateLabel(j.checked||j.checked_date))}${j.requisition?' · Requisition '+esc(j.requisition):''}</p>${source?`<a href="${source}" target="_blank" rel="noopener noreferrer">Open source advert ↗</a>`:''}${j.notes_path?`<p><a href="${esc(j.notes_path)}" target="_blank" rel="noopener">Read private preparation notes</a></p>`:''}</section></div>`;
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
  const restored={...records};if(had)restored[uid]=previous;else delete restored[uid];
  if(!save(restored))return;render();if($('detail').open)openDetail(uid);toast('Undone. Your previous record is restored.');
 });
}
document.addEventListener('click',e=>{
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
$('brand').addEventListener('click',e=>{e.preventDefault();setView('pending');window.scrollTo({top:0,behavior:window.matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth'});});
$('clear').addEventListener('click',()=>{resetFilters();render();});
$('search').addEventListener('input',e=>{state.query=e.target.value;render();});
for(const key of ['lane','location','priority','cohort','sort'])$(key).addEventListener('change',e=>{state[key]=e.target.value;render();});
document.addEventListener('keydown',e=>{if(e.key==='/'&&!$('detail').open&&!['INPUT','TEXTAREA','SELECT'].includes(document.activeElement.tagName)){e.preventDefault();$('search').focus();}});
$('detail').addEventListener('close',()=>{const button=$('results').querySelector(`[data-open="${activeUID}"]`);if(button)button.focus();else $('view-title').focus();activeUID=null;});
$('detail').addEventListener('click',e=>{if(e.target===$('detail')){const r=$('detail').getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)$('detail').close();}});
window.addEventListener('storage',e=>{if(e.key!==T.KEY)return;try{records=T.parseRecords(e.newValue);storageReady=true;render();if($('detail').open)openDetail(activeUID);}catch{toast('Another tab changed the saved data, but it could not be read.');}});
$('backup').addEventListener('click',()=>{
 let content;if(storageReady)content=JSON.stringify({format:'daniel-career-tracker',version:1,tracker_version:2,exported_at:new Date().toISOString(),timezone:T.TIMEZONE,records},null,2);
 else{try{content=localStorage.getItem(T.KEY)||'{}';}catch{toast('Browser storage is unavailable. Try importing a saved backup.');return;}}
 download('Daniel_Spurr_tracker_backup_'+new Date().toISOString().slice(0,10)+'.json',content,'application/json');
});
$('restore').addEventListener('click',()=>$('import-file').click());
$('import-file').addEventListener('change',async e=>{
 const file=e.target.files[0];if(!file)return;
 try{
  if(file.size>5e6)throw Error('This backup is too large.');
  const merged=T.mergeBackup(records,JSON.parse(await file.text()),new Set(byUID.keys()));
  records=T.persist(localStorage,merged.records);storageReady=true;render();if($('detail').open)openDetail(activeUID);
  toast(`Imported ${merged.imported} records.${merged.kept?' Kept '+merged.kept+' newer records.':''}`);
 }catch(error){toast(error.message||'Could not import that backup.');}finally{e.target.value='';}
});
const csvValue=value=>{let s=String(value??'');if(/^[=+@\-\t\r]/.test(s))s="'"+s;return '"'+s.replace(/"/g,'""')+'"';};
$('export-csv').addEventListener('click',()=>{
 let cols,values;const rows=filteredRows();
 if(auditView()){cols=['Reference','Employer','Role','Decision','Reason','New folder','Existing record','Verified source','Original source','Checked'];values=rows.map(j=>[j.ref,j.employer,j.title,j.decision,j.reason,j.packet_number,j.existing_record,j.verified_url,j.url,j.checked]);}
 else{cols=['Folder','Earlier ID','Batch','Employer','Role','Location','Pattern','Pay','Fit','Applied','Applied date and time (Toronto)','Applied timestamp (ISO)','Earlier submission date','Deadline','Source status','Source','Checked','Resume','Cover letter'];values=rows.map(j=>{const r=T.record(j,records);return [j.id,j.prior_id,j.cohort,j.employer,j.title,j.location,j.mode,j.pay,j.priority,applied(j)?'Yes':'No',T.appliedLabel(j,records),applied(j)?r.applied_at:'',r.submitted_date,j.deadline,j.source_status,j.url,j.checked,j.resume_path,j.letter_path];});}
 download('Daniel_Spurr_'+state.view+'_'+new Date().toISOString().slice(0,10)+'.csv','\uFEFF'+[cols,...values].map(row=>row.map(csvValue).join(',')).join('\r\n'),'text/csv;charset=utf-8');
});
for(const lane of [...new Set(all.filter(j=>j.packet).map(j=>j.lane).filter(Boolean))].sort()){const option=document.createElement('option');option.value=lane;option.textContent=lane;$('lane').appendChild(option);}
render();
})();
