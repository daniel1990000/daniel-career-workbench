import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {createHash} from 'node:crypto';
import {readDashboard,identity} from '../career-ops/core.mjs';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../..');process.chdir(root);
const c={window:{}};vm.createContext(c);
for(const f of ['data.js','pr-data.js','availability-data.js','search-october06-data.js','search-october06-overlay.js','search-october10-data.js','search-october10-overlay.js','search-october13-data.js','search-october13-overlay.js'])vm.runInContext(fs.readFileSync('dist/'+f,'utf8'),c);
const before={};for(const[k,v]of Object.entries(c.window.CAREER_DATA))if(Array.isArray(v))before[k]=JSON.stringify(v);
const priorPR=JSON.stringify(c.window.PR_DATA);
const old=JSON.parse(fs.readFileSync('authoring/search_october16/existing-records.json'));
assert.equal(old.length,928);
const oldUIDs=new Set(old.map(r=>r.uid)),oldVacancies=new Set(old.flatMap(r=>[r.url,r.application_url].filter(Boolean).map(identity)));
for(const f of ['search-october16-data.js','search-october16-overlay.js'])vm.runInContext(fs.readFileSync('dist/'+f,'utf8'),c);
for(const[k,v]of Object.entries(before))assert.equal(JSON.stringify(c.window.CAREER_DATA[k]),v,'Historical '+k+' changed');
assert.equal(JSON.stringify(c.window.PR_DATA),priorPR);
const b=c.window.OCTOBER16_BATCH,rows=b.rows,ids=new Set(),uids=new Set(),vacancies=new Set();
assert.equal(rows.length,19);assert.equal(rows.filter(r=>r.packet).length,16);assert.equal(b.meta.requested_minimum,100);assert(b.meta.shortfall_reason);
for(const[rIndex,r]of rows.entries()){
 assert.equal(r.rank,rIndex+1);assert.equal(r.kind,'october16');assert.equal(r.checked,'2026-10-16');
 assert(!ids.has(r.id));ids.add(r.id);assert(!uids.has(r.uid)&&!oldUIDs.has(r.uid));uids.add(r.uid);
 const k=identity(r.url);assert(!vacancies.has(k)&&!oldVacancies.has(k),'Duplicate vacancy '+r.id);vacancies.add(k);
 assert(r.reason&&r.gap&&r.requirements&&r.form_note&&b.audit[r.uid]);
 assert(!r.applied&&!r.submitted_date&&!r.closed_at&&!r.done_marked_at,'Invented application outcome');
 assert(!Number.isFinite(r.priority_score)&&!Number.isFinite(r.fit_score));
 if(!r.packet){assert(r.access_blocked);assert.equal(r.state,'unverified');assert(!r.resume_path&&!r.letter_path);}
 for(const[k,v]of Object.entries(r))if(k.endsWith('_path'))assert(fs.existsSync(path.join('dist',v)),r.id+' '+k);
}
assert.equal(readDashboard('dist').rows.length,947);
const evidence=JSON.parse(fs.readFileSync('dist/batch_2026-10-16/source_evidence.json'));
for(const e of evidence)assert.equal(createHash('sha256').update(e.full_text).digest('hex'),e.sha256);
const bank=JSON.parse(fs.readFileSync('authoring/search_october16/parent_content.json'));
assert.equal(bank.roles.length,16);assert.equal(bank.employment[0].date,'March 2026 - present');assert.equal(bank.employment[1].date,'November 2024 - September 2026');
const prohibited=/\b(Tesco|KFC|Cineplex|XOYO|Wetherspoons|Superdrug|Tim Hortons|Wendy.s|Brands Hatch|customer.service background|Nature publication)\b/i;
assert(!prohibited.test(JSON.stringify(bank)));
for(const r of bank.roles){const words=r.cover_paragraphs.join(' ').split(/\s+/).length;assert(words>=100&&words<=150);assert(JSON.stringify(r.skills).includes('PivotTables'));}
const planning=rows.find(r=>r.requisition==='R1131685');assert.equal(planning.priority,'Consider');assert(/confirmed/i.test(planning.gap));
assert(fs.readFileSync('dist/tracking.js','utf8').includes('daniel-career-search-records-v1'));
assert(fs.readFileSync('dist/pr-tracking.js','utf8').includes('daniel-pr-routes-records-v1'));
console.log('PASS: 19 unique new identities, 16 specific document pairs, 100-target shortfall disclosure, source hashes, confirmed Excel, qualitative ranks and all 928 prior identities/history preserved.');
