// Append the new cohort; never mutate historical identities or browser outcomes.
(() => {
  const d=window.CAREER_DATA,b=window.OCTOBER16_BATCH,a=window.VACANCY_AUDIT;
  if(!d||!b)return;
  d.october16=b.rows||[];
  d.october16_audit=b.screening||[];
  d.meta.october16_count=d.october16.length;
  d.meta.october16_pairs=b.meta.pairs;
  d.meta.last_updated='2026-10-16';
  if(a)Object.assign(a.records,b.audit);
})();
