(async function(){
 'use strict';const $=id=>document.getElementById(id),C=window.CareerDiscovery,esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])),url=u=>{try{const v=new URL(u);return v.protocol==='https:'?v.href:'';}catch{return '';}};let data;
 function render(){const q=$('discovery-search').value.toLowerCase(),jobs=data.jobs.filter(j=>($('show-outside').checked||j.inScope)&&[j.title,j.employer,j.location].join(' ').toLowerCase().includes(q));$('discovery-count').textContent=jobs.length+' pending discoveries · '+data.summary.matchedExisting+' already tracked · '+data.summary.dismissed+' dismissed';
  $('schedule-status').textContent=data.automation?('Daily refresh: '+data.automation.state+' · 09:00 America/Toronto. '+data.automation.message):'Daily refresh is awaiting connection and verification. Public sources can be checked using the button above.';
  $('pilot-yield').textContent=data.pilot.uniqueInScopeBySource.length?data.pilot.uniqueInScopeBySource.map(s=>s.source+': '+s.jobs+' unique leads').join(' · ')+'. '+data.pilot.note:'No new in-scope leads measured yet.';
  $('discovery-jobs').innerHTML=jobs.length?jobs.map(j=>`<article><p class="metadata">${esc(j.source)} · ${esc(j.evidence==='alert_excerpt'?'Email excerpt':j.evidence==='advert_body'?'Captured advert text':'Listing excerpt')} · ${esc(j.capturedAt?.slice(0,10))}</p><h3>${esc(j.title)}</h3><p><strong>${esc(j.employer)}</strong> · ${esc(j.location)}</p><p class="metadata">${esc(j.scopeNote)}${j.possibleRepost?' Possible repost: check the existing employer/title record.':''}</p><div class="discovery-actions"><a href="${esc(url(j.employerUrl||j.url))}" target="_blank" rel="noopener noreferrer">Open source ↗</a><button class="button" data-dismiss="${esc(j.key)}">Dismiss lead</button></div><details><summary>Source excerpt and evidence</summary><blockquote>${esc(j.description||'No advert body captured.')}</blockquote>${j.sources.map(s=>`<p class="metadata">${esc(s.source)} · ${esc(s.capturedAt)} <a href="${esc(url(s.url))}" target="_blank" rel="noopener noreferrer">Source ↗</a></p>`).join('')}</details></article>`).join(''):'<p>No matching discoveries. Incoming alerts and future source checks will appear here.</p>';
  $('source-health').innerHTML=[...data.emailHealth.map(h=>({name:h.name,careers_url:'',health:h})),...data.sources].map(s=>`<tr><td>${s.careers_url?`<a href="${esc(url(s.careers_url))}" target="_blank" rel="noopener noreferrer">${esc(s.name)}</a>`:esc(s.name)}</td><td>${esc(s.health?.checkedAt||'Not checked')}</td><td><strong class="source-result">${esc(s.health?.state||'Not checked')}</strong><br>${esc(s.health?.message||'Awaiting the first collection.')}</td></tr>`).join('');
  $('discovery-runs').innerHTML=data.runs.length?data.runs.map(r=>`<p class="receipt"><strong>${esc(r.channel)}${r.state?' · '+esc(r.state):''}</strong> · ${esc(r.completedAt)}<br>${r.newJobs!==undefined?esc(r.newJobs)+' new · '+esc(r.duplicates)+' duplicate occurrences · '+esc(r.existingJobs)+' already tracked':''} ${esc(r.message||'')}<br><code>${esc(r.runId)}</code></p>`).join(''):'<p>No completed refresh has been recorded.</p>';
 }
 async function load(){try{data=await C.load();render();$('discovery-status').textContent='Loaded saved results. '+data.summary.pending+' pending discoveries.';}catch(e){$('discovery-status').textContent=e.message;}}
 $('refresh').onclick=load;$('discovery-search').oninput=()=>data&&render();$('show-outside').onchange=()=>data&&render();
 $('discovery-jobs').onclick=async e=>{const b=e.target.closest('[data-dismiss]');if(!b)return;b.disabled=true;try{await C.request({action:'dismiss',key:b.dataset.dismiss});await load();}catch(error){$('discovery-status').textContent=error.message;b.disabled=false;}};
 $('collect').onclick=async()=>{const b=$('collect');b.disabled=true;let cursor=0,checked=0,problems=0;try{do{const r=await C.request({tool:'career_collect_sources',arguments:{cursor}});checked+=r.results.length;problems+=r.results.filter(s=>!['success'].includes(s.state)).length;cursor=r.nextCursor;$('discovery-status').textContent='Checked '+checked+' of '+r.totalSources+' sources…';}while(cursor!==null);await C.request({tool:'career_discovery_run_result',arguments:{runId:'browser-'+crypto.randomUUID(),state:problems?'partial':'success',message:'Public sources checked from the app. '+problems+' sources were partial, unavailable or unsupported. Email alerts were not checked by this button.'}});await load();$('discovery-status').textContent='Public-source check complete. '+problems+' sources need follow-up.';}catch(e){$('discovery-status').textContent=e.message+' Completed source results were retained; retrying will deduplicate imports.';}finally{b.disabled=false;}};
 $('export-discoveries').onclick=()=>{if(!data)return;const blob=new Blob([JSON.stringify({...data,exportedAt:new Date().toISOString()},null,2)],{type:'application/json'}),u=URL.createObjectURL(blob),a=document.createElement('a');a.href=u;a.download='Daniel_job_discoveries_'+new Date().toISOString().slice(0,10)+'.json';a.click();setTimeout(()=>URL.revokeObjectURL(u),1000);};
 const dateParts = new Intl.DateTimeFormat('en-CA', {timeZone:'America/Toronto', year:'numeric', month:'2-digit', day:'2-digit'}).formatToParts(new Date());
 const getDatePart = type => dateParts.find(part => part.type === type).value;
 const today = [getDatePart('year'), getDatePart('month'), getDatePart('day')].join('-');
 const priorityJobs = $('priority-jobs');
 if (priorityJobs) {
   for (const job of priorityJobs.querySelectorAll('[data-deadline]')) job.hidden = job.dataset.deadline < today;
   $('priority-empty').hidden = !!priorityJobs.querySelector('li:not([hidden])');
 }
 await load();
})();

window.addEventListener('hashchange', openEarlierDiscovery);
openEarlierDiscovery();
function openEarlierDiscovery(){
 const section = document.getElementById(window.location.hash.slice(1));
 const earlier = section?.closest('.earlier-discovery');
 if(earlier){ earlier.open = true; section.scrollIntoView(); }
}
