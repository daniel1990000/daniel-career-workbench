(()=>{
  'use strict';
  const W=window.CareerWorkbench,T=window.CareerTracker,$=id=>document.getElementById(id);
  const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const safeURL=value=>{try{const u=new URL(value);return u.protocol==='https:'?u.href:'';}catch{return '';}};
  const jobs=W.rows(window.CAREER_DATA,window.CAREER_SCOPE),byUID=new Map(jobs.map(j=>[j.uid,j]));
  let current,records={},preparation={},limit=4;
  const matches=(item,query)=>!query||[item.job.employer,item.job.title,item.gap,item.reason,item.task].join(' ').toLowerCase().includes(query);
  function read(){
    records=T.parseRecords(localStorage.getItem(T.KEY));
    const legacy=window.PRTracker.parse(localStorage.getItem(window.PRTracker.KEY));
    for(const job of jobs){const r=legacy[job.legacy_pr_id];if(r&&T.validTime(r.updated_at)&&(!records[job.uid]||Date.parse(r.updated_at)>Date.parse(records[job.uid].updated_at||0)))records[job.uid]={...records[job.uid],...r};}
    preparation=window.CareerPreparation?window.CareerPreparation.parse(localStorage.getItem(window.CareerPreparation.KEY),jobs).records:{};
    current=W.plan(jobs,window.CAREER_SCOPE,records,T,{preparation});
  }
  async function download(items){
    const requestedUIDs=items.map(item=>item.job.uid),view={query:$('wb-search').value,scope:$('wb-export-scope')?.value};
    if(window.CareerRuntime)for(const item of items){const full=await window.CareerRuntime.role(item.job.uid);if(full)Object.assign(item.job,full);}
    read();if(view.query!==$('wb-search').value||view.scope!==$('wb-export-scope')?.value)throw Error('The displayed queue changed while loading evidence. Export again from the current view.');items=requestedUIDs.map(uid=>current.actions.find(item=>item.job.uid===uid)).filter(Boolean);if(!items.length)throw Error('Those actions are no longer actionable. Export again from the current queue.');
    const payload=W.packet(items,{asOf:current.asOf,scanMeta:window.CAREER_OPS_DATA?.meta||null,applicationRecords:records,historyProvenance:'browser',preparation});
    const url=URL.createObjectURL(new Blob([JSON.stringify(payload,null,2)],{type:'application/json'}));
    const link=document.createElement('a');link.href=url;link.download='Daniel_Career_Codex_'+current.asOf+'.json';document.body.appendChild(link);link.click();link.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);
  }
  function card(item){
    const j=item.job,source=safeURL(j.application_url||j.url),detail='index.html?view=availability&job='+encodeURIComponent(j.uid);
    return `<article class="wb-card"><div><span class="wb-employer">${item.priority?'Priority '+item.priority+' · ':''}${esc(j.employer)}</span><h3>${esc(j.title)}</h3><p>${j.user_requested?'<span class="wb-tag">Your selected stretch</span>':''}${item.urgent?'<span class="wb-tag">Deadline within 3 days</span>':''}<strong>${esc(item.task)}</strong></p>${j.priority_review?`<p><strong>${esc(j.priority_review.decision)}:</strong> ${esc(j.priority_review.reason)}</p>`:''}<p>${esc(item.reason)}</p>${item.gap?`<p><strong>Check:</strong> ${esc(item.gap)}</p>`:''}${item.issues?.length>1?`<details><summary>${item.issues.length-1} other checks</summary><ul>${item.issues.slice(1).map(s=>`<li>${esc(s)}</li>`).join('')}</ul></details>`:''}<p class="wb-card-meta">${esc(j.location)} · Saved check: ${esc(item.checked||W.sourceDate(j)||'not recorded')}${item.deadline?' · Deadline: '+esc(item.deadline):''}</p></div><div class="wb-card-actions"><a class="button primary" href="prepare.html?uid=${encodeURIComponent(j.uid)}">Preparation workspace</a><a class="button" href="${detail}">Open role &amp; files</a>${source?`<a class="button" href="${esc(source)}" target="_blank" rel="noopener noreferrer">Employer source</a>`:''}<button class="button" data-handoff="${esc(j.uid)}">Download for Codex</button></div></article>`;
  }
  function render(){
    const query=$('wb-search').value.trim().toLowerCase(),visible=item=>matches(item,query);
    const stats=[['Review application',current.review.length],['Resolve first',current.verify.length],['Recorded tasks due',current.followup.length],['Awaiting next action',current.waiting.length]];
    $('wb-stats').innerHTML=stats.map(([label,n])=>`<div class="wb-stat"><strong>${n}</strong><span>${label}</span></div>`).join('');
    let count=0,shown=0;for(const group of ['review','verify','followup']){const list=current[group].filter(visible);count+=list.length;shown+=Math.min(list.length,limit);$('wb-'+group).innerHTML=list.length?list.slice(0,limit).map(card).join(''):`<p class="wb-empty">${query?'No matching roles in this group.':group==='followup'?'No saved tasks are due. Review your recorded applications for the next action.':group==='review'?'No roles meet this queue’s recent-check and document conditions. Start with a specific check below.':'No unresolved roles in the current career scope.'}</p>`;}
    $('wb-count').textContent='Showing '+shown+' of '+count+' actions';$('wb-date').textContent='Today · '+current.asOf+' · Toronto';
    const meta=window.CAREER_OPS_DATA?.meta;$('wb-scan').textContent=meta?'Saved discovery scan: '+meta.checked_at.slice(0,10)+' · '+meta.boards+' sources · '+meta.board_errors+' source errors. Posting counts describe coverage, not eligible vacancies.':'No saved discovery scan is available.';
    const filtered=$('wb-export-scope')?.value==='filtered';
    $('wb-export').disabled=!current.actions.some(item=>!filtered||visible(item));
    $('wb-export').textContent=filtered?'Download first 5 filtered actions':'Download next 5 for Codex';
    if($('wb-more'))$('wb-more').hidden=shown>=count;
  }
  function refresh(){try{read();$('wb-error').hidden=true;render();}catch{current=null;$('wb-error').textContent='Application records could not be read. Open All applications and restore a backup before using this queue.';$('wb-error').hidden=false;$('wb-export').disabled=true;for(const id of ['wb-stats','wb-review','wb-verify','wb-followup'])$(id).innerHTML='';}}
  $('wb-search').addEventListener('input',()=>{limit=4;if(current)render();});
  $('wb-export-scope')?.addEventListener('change',()=>{if(current)render();});
  $('wb-more')?.addEventListener('click',()=>{limit+=4;if(current)render();});
  $('wb-export').addEventListener('click',()=>{if(current){const q=$('wb-search').value.trim().toLowerCase(),filtered=$('wb-export-scope')?.value==='filtered';download(current.actions.filter(item=>!filtered||matches(item,q)).slice(0,5)).catch(error=>{$('wb-error').hidden=false;$('wb-error').textContent=error.message;});}});
  document.addEventListener('click',event=>{const button=event.target.closest('[data-handoff]');if(button&&current){const item=current.actions.find(x=>x.job.uid===button.dataset.handoff);if(item&&byUID.has(item.job.uid))download([item]).catch(error=>{$('wb-error').hidden=false;$('wb-error').textContent=error.message;});}});
  window.addEventListener('storage',refresh);window.addEventListener('focus',refresh);refresh();
})();
