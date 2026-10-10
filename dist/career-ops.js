(() => {
  'use strict';
  const data = window.CAREER_OPS_DATA, $ = id => document.getElementById(id);
  const esc = x => String(x ?? '').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const safe = x => { try { const u = new URL(x); return u.protocol === 'https:' ? u.href : ''; } catch { return ''; } };
  const date = s => new Intl.DateTimeFormat('en-CA',{dateStyle:'medium',timeStyle:'short',timeZone:'America/Toronto'}).format(new Date(s));
  let tab = 'leads';
  if (!data) { $('scan-date').textContent='Scan results could not load. Return to the career dashboard and try again.'; return; }
  $('scan-date').textContent = 'Last checked '+date(data.meta.checked_at)+' Toronto time. Manual refresh.';
  $('ops-stats').innerHTML = [[data.meta.postings,'Postings scanned',data.meta.boards+' source feeds'],[data.leads.filter(r=>r.review_status).length,'Triaged candidates','Decisions appear on each card'],[data.meta.conclusive,'Clear API results',data.meta.uncertain+' inconclusive checks'],[data.duplicates.length,'Duplicate groups','Records and history preserved']].map(([n,title,note])=>`<div class="stat ops-stats-card"><span>${esc(title)}</span><strong>${n}</strong><small>${esc(note)}</small></div>`).join('');
  const labels = {active:'API returns posting',expired:'Removed / inactive',uncertain:'Inconclusive'};
  const descriptions = {
    leads:['Discovery candidates','These postings passed title/location filters. Completed screening decisions are shown on their cards. Untriaged candidates still need full review; this is not the application shortlist. No automatic fit score or TEER classification is assigned.'],
    checks:['Vacancy checks','Read-only employer API checks. Inconclusive results retain the earlier audit. An API response does not prove that the final application form accepts submissions.'],
    duplicates:['Duplicate records','Career Ops identified a shared posting URL or job-board ID. Check the existing application before applying again. Both records and their documents remain available.'],
    boards:['Source coverage',`${data.meta.boards} captured source feeds across Greenhouse, Lever, Ashby, BambooHR, iCIMS, SmartRecruiters, Workday, SuccessFactors and Job Bank. Supplemented by manual employer searches. Zero results and capped sources are coverage gaps, not proof of no vacancies. Different feeds may belong to the same employer.`]
  };
  const link = (url,text) => safe(url) ? `<a href="${esc(safe(url))}" target="_blank" rel="noopener noreferrer">${esc(text)}</a>` : '';
  const recordLink = r => r.page === 'pr' ? '<a href="pr.html">Find on PR routes</a>' : `<a href="index.html?view=availability&amp;job=${encodeURIComponent(r.uid)}">Open existing record ${esc(r.id || '')}</a>`;
  function render() {
    const [title,help] = descriptions[tab]; $('ops-title').textContent=title; $('ops-help').textContent=help;
    $('ops-status').hidden=tab!=='checks';
    document.querySelectorAll('[data-tab]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.tab===tab)));
    const query=$('ops-search').value.trim().toLowerCase();
    const items = data[tab].filter(r=>JSON.stringify(r).toLowerCase().includes(query) && (tab!=='checks'||!$('ops-status').value||r.result===$('ops-status').value));
    $('ops-count').textContent=`${items.length} of ${data[tab].length} ${tab==='duplicates'?'groups':'results'}`;
    $('ops-results').innerHTML=items.length ? items.map(r=>{
      if(tab==='leads')return `<article class="ops-row"><span class="ops-tag">${esc(r.review_status||'Needs full review')}</span><h3>${esc(r.title)}</h3><p>${esc(r.company)} · ${esc(r.location)}</p><p class="ops-meta">${esc(r.location_note)}</p>${r.review_reason?`<p><strong>Screening:</strong> ${esc(r.review_reason)}</p>`:''}<details><summary>Read advert excerpt</summary><p class="ops-meta">${esc(r.description_note)}</p><div class="excerpt">${esc(r.description||'No excerpt returned. Open the employer advert.')}</div></details><div class="ops-actions">${link(r.url,'Open employer advert')}</div></article>`;
      if(tab==='checks')return `<article class="ops-row"><span class="ops-tag ${r.result}">${labels[r.result]}</span><h3>${esc(r.title)}</h3><p>${esc(r.employer)}</p><p>${esc(r.reason)}</p>${r.result==='active'&&r.effective_state==='unverified'?'<p class="ops-notice">Conflicts with an earlier closure. The dashboard now says unable to verify until reopening is confirmed.</p>':''}<p class="ops-stamp">${esc(date(r.checked_at))} Toronto · ${esc(r.provider)}</p><div class="ops-actions">${recordLink(r)}${link(r.url,'Open advert')}</div></article>`;
      if(tab==='duplicates')return `<article class="ops-row"><span class="ops-tag">Shared posting identity</span>${r.map(j=>`<div class="ops-duplicate"><h3>${esc(j.title)}</h3><p>${esc(j.employer)}</p><div class="ops-actions">${recordLink(j)}${link(j.url,'Open advert')}</div></div>`).join('')}</article>`;
      return `<article class="ops-row"><span class="ops-tag ${r.error?'uncertain':''}">${r.error?'Unresolved':r.count===0?'No postings returned':r.count+' postings'}</span><h3>${esc(r.name)}</h3><p>${r.error?esc(r.error):esc(r.provider)+' · Public employer board'}</p>${r.truncated?`<p class="ops-notice">Partial coverage: ${esc(r.truncation_reason)}</p>`:''}${!r.count&&!r.error?'<p class="ops-notice">No postings returned. The source may have moved or need another retrieval method.</p>':''}${link(r.url,'Open source board')}</article>`;
    }).join('') : '<div class="empty"><h3>No matching results.</h3><p>Try a different search or filter.</p></div>';
  }
  document.querySelectorAll('[data-tab]').forEach(b=>b.addEventListener('click',()=>{tab=b.dataset.tab;$('ops-search').value='';$('ops-status').value='';render();}));
  $('ops-search').addEventListener('input',render);$('ops-status').addEventListener('change',render);render();
})();
