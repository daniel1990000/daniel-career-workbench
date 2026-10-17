import {identity} from '../career-ops/core.mjs';

/** Canonical ATS aliases and result order do not change a vacancy's decision.
 * Every other field remains in the comparison; original URL changes are reported.
 */
export function scannerSemantics(report){
  return {
    boards:report.boards,leads:report.leads,duplicates:report.duplicates,
    checks:report.checks.map(({checked_at,...row})=>({...row,url:identity(row.url)})).sort((a,b)=>a.uid.localeCompare(b.uid)),
    overrides:Object.fromEntries(Object.entries(report.overrides).sort(([a],[b])=>a.localeCompare(b)).map(([uid,{checked_at,checked_date,...row}])=>[uid,{...row,evidence_url:identity(row.evidence_url)}])),
  };
}
