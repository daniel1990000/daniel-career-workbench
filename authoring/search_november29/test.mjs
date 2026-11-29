import fs from 'node:fs';import assert from 'node:assert/strict';import {createHash} from 'node:crypto';
import {originalRuntime} from '../workbench/build-runtime.mjs';
const read=p=>JSON.parse(fs.readFileSync(p)),A='authoring/search_november29/';
const c=read(A+'content.json'),m=read(A+'pdf-manifest.json'),summary=read(A+'summary.json');
const review=read(A+'independent-review.json'),receipts=Array.isArray(review)?review:(review.findings||review.receipts);
assert.equal(c.roles.filter(r=>r.selection.new).length,7);assert.equal(summary.closerNew,3);assert.equal(summary.conditionalNew,4);assert.equal(summary.applicationsSubmitted,0);assert.equal(summary.targetEstablished,false);
const w=originalRuntime().window,rows=Object.values(w.CAREER_DATA).filter(Array.isArray).flat().filter(r=>r?.uid);
for(const r of c.roles){
 const selected=m.filter(d=>d.id===r.id);assert.equal(selected.length,2,r.id);
 for(const d of selected){assert.equal(createHash('sha256').update(fs.readFileSync(d.path)).digest('hex'),d.sha256);const q=receipts.find(q=>q.sha256===d.sha256&&q.uid===r.uid);assert(q,d.path);assert.equal(q.factualStatus,'passed');assert.equal(q.visualStatus,'passed');assert.deepEqual(q.pdfPagesInspected,[1]);assert.notEqual(q.author,q.reviewer);if(d.kind==='resume')assert.equal(q.substantiveResumeStatus||q.substantiveStatus,'passed');}
 if(r.selection.new){const j=rows.find(j=>j.uid===r.uid);assert(j,r.id);assert.equal(j.initial_stage,'Prepared');assert.equal(j.scope_decision,r.selection.conditional?'hold':'potential');assert(w.CAREER_SCOPE[r.selection.conditional?'hold_uids':'active_uids'].includes(r.uid));}
 const letter=fs.readFileSync('dist/search-november29/'+r.id+'/cover_letter.txt','utf8').replace(/\n{2,}/g,'\n');assert(letter.endsWith('I’m really interested in the role and I’d love to hear back.\nKind regards,\nDaniel\n'));
 assert(fs.existsSync('dist/search-november29/'+r.id+'/Daniel_Spurr_application_pair.zip'));
}
const activity=read('authoring/workbench/application-activity.json');
for(const id of ['c06831989a66f1d342d5','ce25f081f9b661104346']){assert(activity.records.find(r=>r.uid===id&&r.confirmedSubmitted));assert.equal(c.roles.find(r=>r.uid===id).selection.referenceOnly,true);}
const page=fs.readFileSync('dist/search-november29.html','utf8');assert(page.includes('Seven genuinely new candidates'));assert(page.includes('do not complete the request for 100'));assert.equal((page.match(/data-role=/g)||[]).length,10);assert(fs.readFileSync('dist/index.html','utf8').includes('href="search-november29.html"'));
for(const r of read(A+'deadline-audit.json').records){assert(r.deadline<'2026-11-28');assert(rows.find(j=>j.uid===r.uid).vacancy_audit.state==='expired');}
console.log('PASS: November 29 vacancy counts, no-repeat identities, expiry timezone, document review hashes and downloadable pairs.');
