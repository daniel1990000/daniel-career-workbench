import fs from 'node:fs';
import vm from 'node:vm';
import path from 'node:path';
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import {createRequire} from 'node:module';
import {readDashboard,identity} from '../career-ops/core.mjs';
import {verifySavedSnapshot} from '../career-ops/verify-snapshot.mjs';
const require=createRequire(import.meta.url),Z=require('../../dist/pair-zip.js');
const b=JSON.parse(fs.readFileSync('authoring/search_october17/records.json'));
const before={window:{}};vm.createContext(before);
const files=['data.js','pr-data.js','availability-data.js','search-october06-data.js','search-october06-overlay.js','search-october10-data.js','search-october10-overlay.js','search-october13-data.js','search-october13-overlay.js','search-october16-data.js','search-october16-overlay.js'];
for(const f of files)vm.runInContext(execFileSync('git',['show','6c924749409835120f673c5277e4cfb9eca12a03:dist/'+f],{encoding:'utf8',maxBuffer:12e6}),before);
const oldMap=new Map();for(const name of ['jobs','history','held','completed','imports','additions','weekend','blue','expansion','september26','october05','october06','october10','october13','october16'])for(const r of before.window.CAREER_DATA[name]||[])oldMap.set(r.uid,r);for(const r of before.window.PR_DATA.jobs){const uid=r.career_uid||r.uid||r.id;if(!oldMap.has(uid))oldMap.set(uid,{...r,uid});}const old=[...oldMap.values()];
const current=readDashboard('dist').rows;
const october22Fills=new Set(fs.existsSync('authoring/search_october22/backlog-completion.json')?JSON.parse(fs.readFileSync('authoring/search_october22/backlog-completion.json')).items.filter(r=>r.disposition==='prepared_current_with_checks').map(r=>r.uid):[]);
for(const r of old){const found=current.find(j=>j.uid===(r.uid||r.career_uid));assert(found);for(const k of ['id','title','employer','resume_path','letter_path','done_marked_at','applied','submitted_date','initial_stage']){
 const historicalKey={resume_path:'resume',letter_path:'letter'}[k];
 if(historicalKey&&!r[k]&&october22Fills.has(r.uid)){assert(found[k].startsWith('search-october22/'));assert(fs.existsSync('dist/'+found[k]));}
 else if(historicalKey&&found.current_pair_files&&found[k]!==r[k]){assert.equal(found.historical_document_paths?.[historicalKey],r[k],`${r.uid}: original ${k}`);assert(fs.existsSync('dist/'+r[k]));}
 else assert.equal(found[k],r[k],`${r.uid}: ${k}`);
}}
const oldUIDs=new Set(old.map(r=>r.uid||r.career_uid)),oldKeys=new Set(old.flatMap(r=>[r.url,r.application_url].filter(Boolean).map(identity)));
for(const r of b.rows){assert(!oldUIDs.has(r.uid));assert(!oldKeys.has(identity(r.url)),r.id+' duplicates old vacancy');assert.equal(r.initial_stage,'Prepared - review conditions');assert(!r.applied&&!r.submitted_date&&!r.done_marked_at&&!r.closed_at);assert.equal(r.teer,null);assert.equal(r.noc,null);assert(r.gap&&r.reason&&r.requirements&&r.teer_note);assert.equal(r.pair_files.length,5);for(const file of r.pair_files)assert(fs.existsSync('dist/'+file));const bytes=await Z.pair(r,async f=>({ok:true,arrayBuffer:async()=>fs.readFileSync('dist/'+f)}));const zip='/tmp/career-'+r.uid+'.zip';fs.writeFileSync(zip,bytes);execFileSync('python',['-c','import zipfile,sys,pathlib\nz=zipfile.ZipFile(sys.argv[1]);assert z.testzip() is None;assert len(z.namelist())==5\nfor n in z.namelist():assert z.read(n)==(pathlib.Path(sys.argv[2])/n).read_bytes()',zip,'dist/'+r.client_pair_folder]);fs.unlinkSync(zip);}
await assert.rejects(()=>Z.pair({kind:'october17',pair_files:Array(5).fill('https://bad.example/doc.pdf')},async()=>{}));
assert.equal(b.rows.length,10);assert.equal(b.rows.filter(r=>r.user_requested).length,2);
for(const f of ['tracking.js','pr-tracking.js','data.js','career-scope-data.js'])assert.equal(fs.readFileSync('dist/'+f,'utf8'),execFileSync('git',['show','6c924749409835120f673c5277e4cfb9eca12a03:dist/'+f],{encoding:'utf8',maxBuffer:12e6}));
console.log('PASS: all old identities, statuses and base data are unchanged; ten new identities are deduplicated; 50 files exist; all ten ZIPs round-trip byte-for-byte; NOC/TEER is unclassified.');

// v33 is the exact published parent. All nine existing new-batch records survive unchanged.
const v33=JSON.parse(execFileSync('git',['show','b694e2e98870a23d452a909d1c667c805c155804:authoring/search_october17/records.json'],{encoding:'utf8'}));
assert.deepEqual(b.rows.slice(0,9),v33.rows);
const add=b.rows.at(-1);assert.equal(add.uid,'54699580952398837fec');assert.equal(add.employer,'IntuitionLabs');assert.equal(add.fit_classification,'Lower-priority adjacent stretch');assert.equal(add.rank,10);
assert(add.requirements.includes('0-3 years')&&add.requirements.includes('flawless'));assert(add.gap.includes('Zero years is permitted'));
for(const file of ['employer-coverage-october17.csv','role-assessments-october17.csv'])assert.equal(fs.readFileSync('dist/'+file,'utf8'),execFileSync('git',['show','b694e2e98870a23d452a909d1c667c805c155804:dist/'+file],{encoding:'utf8',maxBuffer:20e6}));
verifySavedSnapshot();
const coverage=JSON.parse(fs.readFileSync('dist/direct-employer-search-october17.json'));
const oldCoverage=JSON.parse(execFileSync('git',['show','b694e2e98870a23d452a909d1c667c805c155804:dist/direct-employer-search-october17.json'],{encoding:'utf8',maxBuffer:2e6}));
for(const k of Object.keys(oldCoverage))assert.deepEqual(coverage[k],oldCoverage[k]);
assert.equal(coverage.followup_addenda.length,1);assert.equal(coverage.coverage.length,81);assert.equal(coverage.roles.length,139);
console.log('PASS: v33 nine records and original 81-employer/139-assessment scan preserved; one separately labelled IntuitionLabs addendum.');
