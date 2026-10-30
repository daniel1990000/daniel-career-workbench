import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {createHash} from 'node:crypto';
import {readDashboard,identity} from '../career-ops/core.mjs';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../..');
process.chdir(root);
const c={window:{},URL};vm.createContext(c);
for(const f of ['data.js','pr-data.js','availability-data.js','search-october06-data.js','search-october06-overlay.js','search-october10-data.js','search-october10-overlay.js'])vm.runInContext(fs.readFileSync('dist/'+f,'utf8'),c);
const before={};for(const [k,v]of Object.entries(c.window.CAREER_DATA))if(Array.isArray(v))before[k]=JSON.stringify(v);
const beforePR=JSON.stringify(c.window.PR_DATA);
for(const f of ['search-october13-data.js','search-october13-overlay.js'])vm.runInContext(fs.readFileSync('dist/'+f,'utf8'),c);
const permitted=new Set(['packet','resume_path','letter_path','packet_zip_path','notes_path','document_version','document_note','pay','salary_floor','salary_ceiling','salary_basis','requirements','assets','evidence','gap','form_note','employment','mode','location','checked','posting_note','selection_priority','discovery_provenance']);
for(const [uid,update]of Object.entries(c.window.OCTOBER13_BATCH.existing_updates||{})){
  assert.equal(uid,'16d1fde24fae1ec03dd6','Only explicitly authorized Mappedin refresh is allowed');
  for(const [key,value]of Object.entries(update)){
    assert(permitted.has(key),'Historical outcome/identity mutation is not allowed');
    if(/_path$/.test(key))assert(fs.existsSync(path.join('dist',value)),'Existing refresh download missing');
  }
}
for(const [k,v]of Object.entries(before)){
  const expected=JSON.parse(v);
  for(const r of expected)if(c.window.OCTOBER13_BATCH.existing_updates?.[r.uid])Object.assign(r,c.window.OCTOBER13_BATCH.existing_updates[r.uid]);
  assert.equal(JSON.stringify(c.window.CAREER_DATA[k]),JSON.stringify(expected),`Historical ${k} records changed`);
}
assert.equal(JSON.stringify(c.window.PR_DATA),beforePR);
const b=c.window.OCTOBER13_BATCH,rows=b.rows||[];
const oldUIDs=new Set(Object.keys(before).flatMap(k=>JSON.parse(before[k]).map(r=>r.uid).filter(Boolean)));
const ids=new Set(),uids=new Set(),vacancies=new Set();
for(const r of rows){
  assert(r.id&&r.uid&&r.employer&&r.title&&r.url);
  assert(!ids.has(r.id));ids.add(r.id);assert(!uids.has(r.uid));uids.add(r.uid);assert(!oldUIDs.has(r.uid),'New cohort reused an existing UID');
  const vacancy=(r.employer+'|'+(r.requisition||identity(r.url))).toLowerCase();assert(!vacancies.has(vacancy));vacancies.add(vacancy);
  assert.equal(r.kind,'october13');assert.equal(r.checked,'2026-10-13');
  assert(!r.applied&&!r.submitted_date&&!r.done_marked_at&&!r.closed_at,'Preparation invented a user outcome');
  assert(/full.?time/i.test(r.employment||r.mode),'Full-time employee status must be recorded');
  assert(!/freelance|independent contractor|gig|task.based/i.test(r.employment||''),'Gig cannot enter full-time cohort');
  assert(r.gap&&r.evidence&&r.requirements&&r.posting_note,'Requirement review must be visible');
  assert(b.audit[r.uid],'Dated vacancy evidence missing');
  if(r.packet)for(const key of ['resume_path','letter_path','packet_zip_path','notes_path'])assert(fs.existsSync(path.join('dist',r[key])),key+' missing');
  assert(!Number.isFinite(r.fit_score)&&!Number.isFinite(r.priority_score),'New cohort uses qualitative review, not unrequested numeric scores');
}
assert.equal(c.window.CAREER_DATA.meta.october13_count,rows.length);
assert.equal(c.window.CAREER_DATA.meta.october13_pairs,rows.filter(r=>r.packet).length+Object.keys(b.existing_updates||{}).length);
const subsequent={window:{}};vm.runInNewContext(fs.readFileSync('dist/search-october16-data.js','utf8'),subsequent);
const october22=fs.existsSync('authoring/search_october22/integration.json')?JSON.parse(fs.readFileSync('authoring/search_october22/integration.json')).newTrackedRows:0;
assert.equal(readDashboard('dist').rows.length,909+rows.length+subsequent.window.OCTOBER16_BATCH.rows.length+JSON.parse(fs.readFileSync('authoring/search_october17/records.json')).rows.length+(fs.existsSync('authoring/workbench/promoted-leads.json')?JSON.parse(fs.readFileSync('authoring/workbench/promoted-leads.json')).records.length:0)+october22+(fs.existsSync('authoring/search_october24/integration.json')?JSON.parse(fs.readFileSync('authoring/search_october24/integration.json')).newRows:0)+(fs.existsSync('authoring/search_october30/integration.json')?JSON.parse(fs.readFileSync('authoring/search_october30/integration.json')).newRows:0)+(fs.existsSync('authoring/linkedin_october30/integration.json')?JSON.parse(fs.readFileSync('authoring/linkedin_october30/integration.json')).newTrackedRecords:0));
assert(fs.readFileSync('dist/tracking.js','utf8').includes('daniel-career-search-records-v1'));
assert(fs.readFileSync('dist/pr-tracking.js','utf8').includes('daniel-pr-routes-records-v1'));
if(b.meta.status==='complete'){
  assert.equal(b.meta.requested_minimum,20);assert.equal(b.meta.role_count,rows.length+Object.keys(b.existing_updates||{}).length);
  if(b.meta.qualified_count<20)assert(b.meta.shortfall_reason,'A verified shortfall must be disclosed');
  assert(!JSON.stringify(b).includes('assembling'));
}
console.log(`PASS: October 13 ${rows.length}-role cohort preserves all 909 prior identities, records and storage keys; qualitative screening and downloadable paths are consistent.`);
