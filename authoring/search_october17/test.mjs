import fs from 'node:fs';
import vm from 'node:vm';
import path from 'node:path';
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import {createRequire} from 'node:module';
import {readDashboard,identity} from '../career-ops/core.mjs';
const require=createRequire(import.meta.url),Z=require('../../dist/pair-zip.js');
const b=JSON.parse(fs.readFileSync('authoring/search_october17/records.json'));
const before={window:{}};vm.createContext(before);
const files=['data.js','pr-data.js','availability-data.js','search-october06-data.js','search-october06-overlay.js','search-october10-data.js','search-october10-overlay.js','search-october13-data.js','search-october13-overlay.js','search-october16-data.js','search-october16-overlay.js'];
for(const f of files)vm.runInContext(execFileSync('git',['show','6c924749409835120f673c5277e4cfb9eca12a03:dist/'+f],{encoding:'utf8',maxBuffer:12e6}),before);
const oldMap=new Map();for(const name of ['jobs','history','held','completed','imports','additions','weekend','blue','expansion','september26','october05','october06','october10','october13','october16'])for(const r of before.window.CAREER_DATA[name]||[])oldMap.set(r.uid,r);for(const r of before.window.PR_DATA.jobs){const uid=r.career_uid||r.uid||r.id;if(!oldMap.has(uid))oldMap.set(uid,{...r,uid});}const old=[...oldMap.values()];
const current=readDashboard('dist').rows;
for(const r of old){const found=current.find(j=>j.uid===(r.uid||r.career_uid));assert(found);for(const k of ['id','title','employer','resume_path','letter_path','done_marked_at','applied','submitted_date','initial_stage'])assert.equal(found[k],r[k],`${r.uid}: ${k}`);}
const oldUIDs=new Set(old.map(r=>r.uid||r.career_uid)),oldKeys=new Set(old.flatMap(r=>[r.url,r.application_url].filter(Boolean).map(identity)));
for(const r of b.rows){assert(!oldUIDs.has(r.uid));assert(!oldKeys.has(identity(r.url)),r.id+' duplicates old vacancy');assert.equal(r.initial_stage,'Prepared - review conditions');assert(!r.applied&&!r.submitted_date&&!r.done_marked_at&&!r.closed_at);assert.equal(r.teer,null);assert.equal(r.noc,null);assert(r.gap&&r.reason&&r.requirements&&r.teer_note);assert.equal(r.pair_files.length,5);for(const file of r.pair_files)assert(fs.existsSync('dist/'+file));const bytes=await Z.pair(r,async f=>({ok:true,arrayBuffer:async()=>fs.readFileSync('dist/'+f)}));const zip='/tmp/career-'+r.uid+'.zip';fs.writeFileSync(zip,bytes);execFileSync('python',['-c','import zipfile,sys,pathlib\nz=zipfile.ZipFile(sys.argv[1]);assert z.testzip() is None;assert len(z.namelist())==5\nfor n in z.namelist():assert z.read(n)==(pathlib.Path(sys.argv[2])/n).read_bytes()',zip,'dist/'+r.client_pair_folder]);fs.unlinkSync(zip);}
await assert.rejects(()=>Z.pair({kind:'october17',pair_files:Array(5).fill('https://bad.example/doc.pdf')},async()=>{}));
assert.equal(b.rows.length,9);assert.equal(b.rows.filter(r=>r.user_requested).length,2);
for(const f of ['tracking.js','pr-tracking.js','data.js','career-scope-data.js'])assert.equal(fs.readFileSync('dist/'+f,'utf8'),execFileSync('git',['show','6c924749409835120f673c5277e4cfb9eca12a03:dist/'+f],{encoding:'utf8',maxBuffer:12e6}));
console.log('PASS: all old identities, statuses and base data are unchanged; nine new identities are deduplicated; 45 files exist; all nine ZIPs round-trip byte-for-byte; NOC/TEER is unclassified.');
