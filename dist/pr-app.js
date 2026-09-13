(()=>{
  'use strict';
  const D=window.PR_DATA,T=window.PRTracker,$=id=>document.getElementById(id),known=new Set(D.jobs.map(j=>j.id));
  const escape=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const safeURL=s=>{try{const u=new URL(s,window.location.href);return u.protocol==='https:'?escape(u.href):'#';}catch{return '#';}};
  let records={},undoAction=null,timer=null,storageBlocked=false;
  const state={view:'pending',query:'',route:'',location:'',fit:'',teer:'',sort:'priority'};
  function warning(message){$('storage-warning').textContent=message;$('storage-warning').hidden=!message;}
  try{records=T.parse(localStorage.getItem(T.KEY));}catch{storageBlocked=true;warning('Saved PR ticks could not be read. Nothing has been overwritten. Reload with browser storage enabled, or import a valid PR backup.');}
  function toast(message,undo=null){clearTimeout(timer);$('toast-message').textContent=message;undoAction=undo;$('undo').hidden=!undo;$('toast').classList.add('show');timer=setTimeout(()=>{$('toast').classList.remove('show');undoAction=null;},10000);}
  function save(next,repair=false){
    if(storageBlocked&&!repair){toast('Ticks were not saved. Resolve the storage notice or import a PR backup.');return false;}
    try{localStorage.setItem(T.KEY,JSON.stringify(next));records=next;storageBlocked=false;warning('');return true;}
    catch{warning('This browser could not save your update. Free storage or allow site storage, then try again. Your existing records are unchanged.');return false;}
  }
  function resetFilters(){for(const k of ['query','route','location','fit','teer'])state[k]='';state.sort='priority';$('search').value='';for(const k of ['route','location','fit','teer','sort'])$(k).value=state[k];}
  function setView(view){if(!['pending','applied','routes','screening'].includes(view))return;state.view=view;resetFilters();render();}
  function row(j){const applied=Boolean(records[j.id]?.applied),badge=j.fit==='Start here'?'start':j.fit==='Check conditions'?'verify':'gap';
    return `<article class="job-row" data-job="${j.id}"><div class="check-cell"><label class="apply-check ${applied?'checked':''}"><input type="checkbox" data-check="${j.id}" ${applied?'checked':''} aria-label="Mark ${escape(j.employer+' '+j.title)} as ${applied?'not applied':'applied'}"><span>${applied?'Applied':'Done?'}</span></label></div><div class="job-main"><div class="employer-line"><span class="folder-number">${j.id}</span><span>${escape(j.employer)}</span></div><h3 class="job-title">${escape(j.title)}</h3><span class="metadata">${escape(j.mode)}</span><span class="metadata">${escape(j.pay)} · ${escape(j.hours)}</span><span class="pr-code">TEER ${j.teer} · NOC ${j.noc} <span class="source-label">(provisional)</span></span>${applied?`<p class="applied-time">Applied ${escape(T.label(records[j.id]))}</p>`:''}<details class="pr-more"><summary>Fit, duties &amp; requirements</summary><dl><dt>What transfers from your background</dt><dd>${escape(j.match)}</dd><dt>Why this NOC is plausible</dt><dd>${escape(j.duties)} ${escape(j.confidence)}; employer classification not confirmed.</dd><dt>What to check</dt><dd>${escape(j.gap)}</dd><dt>Source check</dt><dd>${escape(j.source)} · 13 September 2026. ${escape(j.availability)}. Vacancy status can change.</dd></dl></details></div><div class="job-fit"><span class="badge ${badge}">${escape(j.fit)}</span><p>${escape(j.gap)}</p></div><div class="job-actions"><a class="application-link" href="${safeURL(j.url)}" target="_blank" rel="noopener">Open advert</a><span class="metadata">${escape(j.route)}</span></div></article>`;
  }
  function render(){
    const totalApplied=D.jobs.filter(j=>records[j.id]?.applied).length,isJobs=['pending','applied'].includes(state.view);
    $('nav-pending').textContent=D.jobs.length-totalApplied;$('nav-applied').textContent=totalApplied;
    const routeCount=new Set(D.jobs.map(j=>j.route)).size;
    $('nav-routes').textContent=routeCount;$('download-all').textContent=`Download all ${D.jobs.length} roles`;
    const fitCount=label=>D.jobs.filter(j=>j.fit===label).length;
    $('fit-summary').textContent=`${fitCount('Start here')} adverts have more accessible entry requirements; ${fitCount('Check conditions')} need conditions checked, ${fitCount('Experience gap')} have experience gaps and ${fitCount('Licence required')} require a licence. Pharmacy dispensary roles are included; hospitality and retail-floor roles are excluded.`;
    $('summary').innerHTML=`<span><strong>${D.jobs.length-totalApplied}</strong> to apply</span><span><strong>${totalApplied}</strong> applied</span><span><strong>${routeCount}</strong> routes explored</span>`;
    document.querySelectorAll('[data-pr-view]').forEach(b=>{const on=b.dataset.prView===state.view;b.classList.toggle('active',on);if(on)b.setAttribute('aria-current','page');else b.removeAttribute('aria-current');});
    $('view-title').textContent={pending:'To apply',applied:'Applied',routes:'Route guide',screening:'Screening notes'}[state.view];
    $('view-help').textContent={pending:`${D.jobs.length} adverts, with more accessible entry requirements first. “Start here” means more accessible entry requirements, not guaranteed eligibility or an interview. Open each role for the duty assessment.`,applied:'Jobs you have ticked on this PR dashboard. Untick one to return it to To apply.',routes:'How these alternative occupations could contribute to qualifying Canadian work experience.',screening:`Roles excluded or needing more verification. These are not counted in the ${D.jobs.length}-job shortlist.`}[state.view];
    $('job-tools').hidden=!isJobs;$('results-line').hidden=!isJobs;$('export-csv').hidden=!isJobs;$('route-guide').hidden=state.view!=='routes';
    if(isJobs){const rows=T.rows(D.jobs,records,state);$('result-count').textContent=`${rows.length} ${rows.length===1?'role':'roles'} shown`;$('results').innerHTML=rows.length?rows.map(row).join(''):`<div class="empty"><h3>${state.view==='applied'?'No matching applications yet':'No matching jobs'}</h3><p>${state.view==='applied'?'Tick a role after applying, or clear your filters.':'Try another route or clear the filters to see the full list.'}</p></div>`;}
    else if(state.view==='screening')$('results').innerHTML=D.review.map(r=>`<article class="audit-row"><div><span class="metadata">${escape(r.employer)}</span><h3>${escape(r.title)}</h3></div><p>${escape(r.reason)}</p><div class="audit-links"><a href="${safeURL(r.url)}" target="_blank" rel="noopener">View source</a></div></article>`).join('');else $('results').innerHTML='';
  }
  function changeApplied(id,value){if(!known.has(id))return;const previous=records[id],next=T.change(records,id,value);if(next===records)return;if(!save(next)){render();return;}render();toast(value?'Applied. Date and time saved.':'Returned to To apply.',()=>{const restored={...records};if(previous)restored[id]={...previous,updated_at:new Date().toISOString()};else restored[id]={applied:false,applied_at:null,updated_at:new Date().toISOString()};if(save(restored)){render();toast('Change undone.');}});$('view-title').focus();}
  function download(name,content,type){const a=document.createElement('a'),u=URL.createObjectURL(new Blob([content],{type}));a.href=u;a.download=name;document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),1000);}
  function exportCSV(){const cols=['id','employer','title','location','mode','route','noc','teer','fit','pay','hours','url','gap','checked'];const quote=v=>'"'+String(v??'').replace(/"/g,'""')+'"';const rows=T.rows(D.jobs,records,state).map(j=>[...cols.map(k=>j[k]),records[j.id]?.applied?'Applied':'To apply',records[j.id]?.applied_at||'']);download('PR_jobs_'+state.view+'.csv','\uFEFF'+[[...cols,'status','applied_at_utc'],...rows].map(r=>r.map(quote).join(',')).join('\r\n'),'text/csv;charset=utf-8');}
  document.querySelectorAll('[data-pr-view]').forEach(b=>b.addEventListener('click',()=>setView(b.dataset.prView)));
  $('guide-link').addEventListener('click',e=>{e.preventDefault();setView('routes');$('view-title').focus();});
  $('results').addEventListener('change',e=>{if(e.target.dataset.check)changeApplied(e.target.dataset.check,e.target.checked);});
  $('search').addEventListener('input',e=>{state.query=e.target.value;render();});
  for(const key of ['route','location','fit','teer','sort'])$(key).addEventListener('change',e=>{state[key]=e.target.value;render();});
  $('clear').addEventListener('click',()=>{resetFilters();render();});$('export-csv').addEventListener('click',exportCSV);
  $('undo').addEventListener('click',()=>{const f=undoAction;undoAction=null;if(f)f();});
  $('backup').addEventListener('click',()=>{if(storageBlocked){toast('Existing saved ticks could not be read. Export is paused to protect them.');return;}download('Daniel_PR_routes_backup.json',JSON.stringify({format:T.FORMAT,version:1,exported_at:new Date().toISOString(),records},null,2),'application/json');toast('PR backup downloaded.');});
  $('restore').addEventListener('click',()=>$('import-file').click());
  $('import-file').addEventListener('change',async e=>{const file=e.target.files[0];if(!file)return;try{if(file.size>2000000)throw Error('This file is too large for a PR backup.');const merged=T.merge(records,JSON.parse(await file.text()),known);if(save(merged.records,true)){render();toast(`Imported ${merged.count} newer PR records.`);}}catch(err){toast(err.message||'Unable to read that backup.');}finally{e.target.value='';}});
  window.addEventListener('storage',e=>{if(e.key!==T.KEY)return;try{records=T.parse(e.newValue);storageBlocked=false;warning('');undoAction=null;render();}catch{storageBlocked=true;warning('PR records changed in another tab but could not be read. Reload or import a valid backup.');}});
  $('route').innerHTML+=[...new Set(D.jobs.map(j=>j.route))].sort().map(r=>`<option>${escape(r)}</option>`).join('');
  if(window.location.hash==='#routes')state.view='routes';render();
})();
