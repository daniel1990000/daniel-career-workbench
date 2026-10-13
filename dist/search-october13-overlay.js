// Append one cohort without changing historical vacancy identities or outcomes.
(() => {
  const d=window.CAREER_DATA,b=window.OCTOBER13_BATCH,a=window.VACANCY_AUDIT;
  if(!d||!b)return;
  d.october13=b.rows||[];
  d.october13_audit=b.screening||[];
  d.meta.october13_count=d.october13.length;
  d.meta.october13_selected=b.meta.role_count||d.october13.length;
  d.meta.october13_pairs=b.meta.pairs||d.october13.filter(r=>r.packet).length;
  if(b.meta?.status==='complete')d.meta.last_updated='2026-10-13';
  // A separately authorized missing-packet refresh never creates a vacancy or
  // changes its stored application outcome, UID, requisition or availability.
  const permitted=new Set(['packet','resume_path','letter_path','packet_zip_path','notes_path','document_version','document_note','pay','salary_floor','salary_ceiling','salary_basis','requirements','assets','evidence','gap','form_note','employment','mode','location','checked','posting_note','selection_priority','discovery_provenance']);
  for(const collection of Object.values(d))if(Array.isArray(collection))for(const row of collection){
    const update=b.existing_updates?.[row.uid];
    if(update)for(const [key,value]of Object.entries(update))if(permitted.has(key))row[key]=value;
  }
  if(a&&b.audit)Object.assign(a.records,b.audit);
})();
