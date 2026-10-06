// New records have their own dated evidence; preserve the original audit download.
(() => {
  const audit = window.VACANCY_AUDIT, update = window.OCTOBER06_AUDIT;
  if (audit && update) Object.assign(audit.records, update.records);
})();
