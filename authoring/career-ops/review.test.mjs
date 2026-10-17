import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
import os from 'node:os';
import path from 'node:path';
import {createHash} from 'node:crypto';
import {execFileSync} from 'node:child_process';
import {careerProfile,historyDecision,evidenceGates,buildReview} from './review.mjs';
import {embeddedAdvert} from './embedded-advert.mjs';
import {identity,reconcile} from './core.mjs';
const root=process.cwd();
const sha=x=>createHash('sha256').update(x).digest('hex');
test('career view separates frontline and uncertain scope without a fit/TEER claim',()=>{
 for(const title of ['Pharmacy Assistant','Shipping Coordinator','Machine Operator','Sales Development Representative'])assert.equal(careerProfile({title,location:'Toronto'}).state,'excluded');
 assert.equal(careerProfile({title:'Research Assistant',location:'Remote, United States'}).state,'excluded');
 assert.equal(careerProfile({title:'Research Assistant',location:'Toronto'}).state,'career_review');
 assert.equal(careerProfile({title:'Retail Marketing Analyst',location:'Toronto'}).state,'career_review');
 assert.equal(careerProfile({title:'Operations Associate',location:'Toronto'}).state,'scope_unknown');
});
test('different requisitions remain possible reposts and never imply unsubmitted',()=>{
 const earlier={uid:'old',source:'dashboard',url:'https://x.com/jobs/1'},index={exact:new Map(),similar:new Map([['range|social impact coordinator',new Map([['https://x.com/jobs/1',earlier]])]])};
 const h=historyDecision({company:'Range',title:'Social Impact Coordinator',url:'https://x.com/jobs/2'},index);
 assert.equal(h.state,'possible_repost');assert.deepEqual(h.related_uids,['old']);assert.match(h.note,/prior applications/);
 assert.equal(historyDecision({url:'https://x.com/jobs/3'},index).state,'no_retained_match');
});
test('API availability cannot clear independent deadline, requirement, term or occupation holds',()=>{
 const g=evidenceGates({availability:'api_active_at_capture',deadline_utc:'2026-10-03T03:59:00Z',requirements:'hold_professional_gis_year',occupation:'hold_12112_vs_14111',terms:'Advert temporary one year; API permanent',holds:['Need evidence']},'2026-10-17T00:00:00Z');
 assert.equal(g.deadline,'elapsed');assert.equal(g.availability,'api_active_at_capture');assert.equal(g.requirements,'hold_professional_gis_year');assert.equal(g.occupation,'hold_12112_vs_14111');assert.match(g.terms,/temporary.*permanent/);assert.equal(g.form,'unverified');assert.equal(g.holds.length,2);
 assert.throws(()=>evidenceGates({deadline_utc:'2026-10-03'},'2026-10-17'),/timezone/);
 assert.equal(reconcile({state:'expired'},{result:'active',reason:'Returns posting'},'2026-10-17T00:00:00Z','https://x.com/jobs/1').state,'unverified');
});
test('public structured capture extraction drops application/session fields and rejects inaccessible or incomplete captures',()=>{
 const old=JSON.parse(fs.readFileSync('authoring/search_october17_live/sources/wch-823.json'));
 const job={...old.response,hasApplied:true,canApplyAgain:false,session:{secret:'not-vacancy-data'}};
 const html=Buffer.from('<script type="application/json" id="__NEXT_DATA__">'+JSON.stringify({props:{pageProps:{jobData:job,session:'private'}}})+'</script>');
 const meta={url:old.url,capturedAt:old.checkedAt,httpStatus:200},out=embeddedAdvert(html,meta);
 assert.equal(out.response.jobPostingId,old.response.jobPostingId);assert.equal(out.response.jobPostingContent.jobDescription,old.response.jobPostingContent.jobDescription);assert.equal(out.rawSha256,sha(html));assert.equal(out.form,'unverified');assert(!JSON.stringify(out).includes('hasApplied'));assert(!JSON.stringify(out).includes('canApplyAgain'));assert(!JSON.stringify(out).includes('session'));
 assert.throws(()=>embeddedAdvert(html,{...meta,httpStatus:403}),/HTTP 200/);
 assert.throws(()=>embeddedAdvert(Buffer.from('<script>alert(1)</script>'),meta),/one public/);
 assert.throws(()=>embeddedAdvert(Buffer.from('<script id="__NEXT_DATA__">{"props":{}}</script>'),meta),/missing/);
});
test('published review is exactly derived from the current saved scan and hash-bound manual evidence',()=>{
 const expected=buildReview(root),context={window:{}};vm.runInNewContext(fs.readFileSync('dist/career-review-data.js','utf8'),context);
 assert.equal(JSON.stringify(context.window.CAREER_REVIEW_DATA),JSON.stringify(expected));
 const md=expected.reviews.find(r=>r.employer==='MD Analytics');assert.equal(md.gates.advert,'catalog_only_detail_403');assert.equal(md.gates.form,'unverified');assert(md.history.related_uids.includes('6fe26d0ebb7f5b5695ff'));assert(md.history.related_uids.includes('5ad7f215384453239cb6'));
 const range=expected.reviews.find(r=>r.employer==='Range');assert.equal(range.history.state,'known_source');assert(range.history.related_uids.includes('d38f0b9fa0ae21c1c6e2'));
 const torstar=expected.reviews.find(r=>r.id==='torstar-pr');assert.equal(torstar.gates.deadline,'elapsed');assert.equal(torstar.gates.availability,'api_active_at_capture');
 const uhn=expected.reviews.find(r=>r.id==='uhn-social');assert.match(uhn.gates.terms,/temporary.*permanent/);
 assert.equal(expected.reviews.find(r=>r.employer==='WildBrain').gates.occupation,'hold_12112_vs_14111');
 assert.equal(expected.reviews.find(r=>r.employer==='Canacre').gates.requirements,'hold_professional_gis_year');
});
test('changed retained evidence prevents publishing a derived review',()=>{
 const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'career-evidence-'));
 try{fs.mkdirSync(path.join(tmp,'dist'),{recursive:true});fs.copyFileSync('dist/career-ops-report.json',path.join(tmp,'dist/career-ops-report.json'));fs.mkdirSync(path.join(tmp,'authoring/career-ops'),{recursive:true});fs.writeFileSync(path.join(tmp,'changed.txt'),'Changed after review');fs.writeFileSync(path.join(tmp,'authoring/career-ops/review-evidence.json'),JSON.stringify({source_hashes:{'changed.txt':sha('Reviewed before change')}}));assert.throws(()=>buildReview(tmp),/Review source changed/);}finally{fs.rmSync(tmp,{recursive:true,force:true});}
});
test('startup refuses the separate sales checkout and bounded search preserves exact IDs',()=>{
 const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'career-startup-'));
 try{execFileSync('git',['init','--quiet',tmp]);execFileSync('git',['remote','add','origin','https://github.com/daniel1990000/daniel-workbench.git'],{cwd:tmp});assert.throws(()=>execFileSync(process.execPath,[root+'/authoring/career-ops/startup.mjs'],{cwd:tmp,stdio:'pipe'}),/Wrong repository/);}finally{fs.rmSync(tmp,{recursive:true,force:true});}
 const out=JSON.parse(execFileSync(process.execPath,['authoring/career-ops/records.mjs','--query','MD Analytics','--limit','1','--excerpt','50'],{encoding:'utf8'}));
 assert.equal(out.returned,1);assert(out.truncated);assert.equal(out.records[0].uid,'6fe26d0ebb7f5b5695ff');assert.match(out.browser_history,/Unknown/);assert(out.records[0].gaps.gap.length<=50);
 assert.throws(()=>execFileSync(process.execPath,['authoring/career-ops/records.mjs','--query','MD','--limit','100000'],{stdio:'pipe'}));
});
