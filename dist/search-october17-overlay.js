// Append the employer-direct cohort without changing historical identities or outcomes.
(() => {
  const d=window.CAREER_DATA,b=window.OCTOBER17_BATCH,a=window.VACANCY_AUDIT,s=window.CAREER_SCOPE;
  if(!d||!b)return;
  d.october17=b.rows||[];
  d.meta.october17_count=d.october17.length;
  d.meta.october17_pairs=b.meta.pairs;
  d.meta.last_updated='2026-10-17';
  if(a)Object.assign(a.records,b.audit);
  if(s){
    s.hold_uids=[...new Set([...s.hold_uids,...d.october17.map(r=>r.uid)])];
    s.meta.holds=s.hold_uids.length;
  }
})();
