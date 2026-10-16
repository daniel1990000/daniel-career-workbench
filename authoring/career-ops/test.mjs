import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {createHash} from 'node:crypto';
import {readDashboard,duplicateGroups,locationDecision,reconcile,discover,identity,annotateScreening} from './core.mjs';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../..');
process.chdir(root);
const d=JSON.parse(fs.readFileSync('dist/career-ops-report.json'));
assert.equal(d.checks.length,d.meta.checked);
assert.equal(d.meta.conclusive+d.meta.uncertain,d.meta.checked);
assert.equal(d.leads.length,d.meta.leads);
assert.equal(d.duplicates.length,d.meta.duplicate_groups);
assert.equal(reconcile({state:'advert_live'},null,'2026-10-06T12:00:00Z','https://example.com/job'),null);
assert.equal(reconcile({state:'expired'},{result:'active',reason:'API returns posting'},'2026-10-06T12:00:00Z','https://example.com/job').state,'unverified');
assert.equal(locationDecision('Vancouver, Canada (Remote)'),null);
assert.equal(locationDecision('Remote, United States'),null);
assert.equal(locationDecision(''),null);
assert(locationDecision('Toronto, Canada'));
assert(locationDecision('Remote, Canada'));
assert.equal(locationDecision('Scarborough, ME, United States'),null);
assert(locationDecision('Mississauga, Ontario'));
assert.equal(identity('https://walmart.wd5.myworkdayjobs.com/WalmartExternal/job/Old-title_R-123'),identity('https://walmart.wd504.myworkdayjobs.com/en-US/WalmartExternal/job/New-title_R-123'));
assert.equal(identity('https://bmo.wd3.myworkdayjobs.com/en-US/External/job/Toronto/Old-title_R260026580'),identity('https://bmo.wd3.myworkdayjobs.com/External/job/Markham/New-title_R260026580/apply'));
assert.equal(identity('https://jobs.smartrecruiters.com/UHN/744000152523209-old-title'),identity('https://jobs.smartrecruiters.com/UHN/744000152523209-new-title'));
const annotation=annotateScreening([{url:'https://x.com/jobs/1?utm_source=a',status:'Needs full advert review'}],[{url:'https://x.com/jobs/1',decision:'Deprioritize',reason:'Licence missing',checked:'2026-10-06'}])[0];assert.equal(annotation.review_status,'Deprioritize');assert.equal(annotation.status,'Needs full advert review');
assert.notEqual(identity('https://example.com/jobs?gh_jid=123'),identity('https://example.com/jobs?gh_jid=456'));
assert.equal(identity('https://example.com/jobs/123?utm_source=test'),identity('https://example.com/jobs/123'));
assert.equal(duplicateGroups([{uid:'a',url:'https://x.com/job1',source_urls:['https://canada.ca/policy']},{uid:'b',url:'https://x.com/job2',source_urls:['https://canada.ca/policy']}]).length,0);
const {rows}=readDashboard('dist');assert(rows.length>=d.meta.records,'Current records must include the saved scan cohort');
for(const check of d.checks)assert(rows.some(r=>r.uid===check.uid),'Checked identity missing from current dashboard');
assert.equal(duplicateGroups(rows).length,d.duplicates.length);
const provenance=JSON.parse(fs.readFileSync('authoring/career-ops/upstream.json'));
for(const [name,sha] of Object.entries(provenance.files))assert.equal(createHash('sha256').update(fs.readFileSync('authoring/career-ops/vendor/'+name)).digest('hex'),sha,name+' differs from pinned upstream');
for(const l of d.leads){assert(locationDecision(l.location));assert(l.status==='Needs full advert review');assert(!l.fit_score&&!l.teer&&!l.resume_path);}
const c={window:{},URL,console};vm.createContext(c);
for(const f of ['data.js','pr-data.js','availability-data.js','search-october06-data.js','search-october06-overlay.js','search-october10-data.js','search-october10-overlay.js','search-october13-data.js','search-october13-overlay.js','search-october16-data.js','search-october16-overlay.js','career-ops-data.js'])vm.runInContext(fs.readFileSync('dist/'+f,'utf8'),c);
const initial=JSON.stringify(c.window.CAREER_DATA);
const initialAudit=JSON.parse(JSON.stringify(c.window.VACANCY_AUDIT.records));
vm.runInContext(fs.readFileSync('dist/career-ops-overlay.js','utf8'),c);

for(const [uid,o] of Object.entries(d.overrides)){
 const old=initialAudit[uid];
 const expected=old&&Date.parse(old.checked_at||old.checked_date)>Date.parse(o.checked_at)?old.state:o.state;
 assert.equal(c.window.VACANCY_AUDIT.records[uid].state,expected,'A newer human observation must survive an older API replay');
}
// Removing read-only annotations must recover the exact original candidate/application dataset.
for(const arr of Object.values(c.window.CAREER_DATA))if(Array.isArray(arr))for(const r of arr){delete r.duplicate_records;delete r.api_check;delete r.vacancy_audit;}
assert.equal(createHash('sha256').update(JSON.stringify(c.window.CAREER_DATA)).digest('hex'),createHash('sha256').update(initial).digest('hex'),'Overlay changed underlying application data');
vm.runInContext(fs.readFileSync('dist/availability.js','utf8'),c);
console.log('PASS: pinned upstream checksums, record counts, vacancy reconciliation, location filters, duplicate isolation and candidate/history preservation.');

const {execFileSync}=await import('node:child_process');
for(const script of ['test-dashboard.cjs','test-discovery.cjs'])execFileSync(process.execPath,['authoring/career-ops/'+script],{stdio:'inherit'});
execFileSync(process.execPath,['authoring/search_october13/test.mjs'],{stdio:'inherit'});

execFileSync(process.execPath,['authoring/search_october16/test.mjs'],{stdio:'inherit'});
