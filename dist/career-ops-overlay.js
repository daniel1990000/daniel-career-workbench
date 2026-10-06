(() => {
  'use strict';
  const ops = window.CAREER_OPS_DATA, audit = window.VACANCY_AUDIT;
  if (!ops || !audit) return;
  // Vacancy observations only. Never write browser application records.
  for (const [uid, observation] of Object.entries(ops.overrides)) {
    const old = audit.records[uid];
    if (old && Date.parse(old.checked_at || old.checked_date) > Date.parse(observation.checked_at)) continue;
    audit.records[uid] = observation;
  }
  const groups = new Map();
  for (const group of ops.duplicates) for (const row of group) groups.set(row.uid, group.filter(r => r.uid !== row.uid));
  const checks = new Map(ops.checks.map(c => [c.uid, c]));
  const attach = row => {
    const uid = row.uid || row.career_uid || row.id;
    if (groups.has(uid)) row.duplicate_records = groups.get(uid);
    if (checks.has(uid)) row.api_check = checks.get(uid);
  };
  for (const value of Object.values(window.CAREER_DATA || {})) if (Array.isArray(value)) value.forEach(attach);
  (window.PR_DATA?.jobs || []).forEach(attach);
})();
