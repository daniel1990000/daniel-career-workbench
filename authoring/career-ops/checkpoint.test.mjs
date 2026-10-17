import {test} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {openCheckpoint,acquireLock,settledBatch} from './checkpoint.mjs';
test('resume reuses exact completed results and rejects changed scope, evidence or collector',()=>{
  const dir=fs.mkdtempSync(path.join(os.tmpdir(),'career-checkpoint-'));
  try{
    const inputs={config:'career-only',dashboard:'hash1',collector:'v2',source:'capture1'};
    const first=openCheckpoint(dir,inputs);first.state.checks.a={result:'uncertain'};first.save();
    assert.deepEqual(openCheckpoint(dir,inputs,{resume:true}).state.checks.a,{result:'uncertain'});
    for(const key of Object.keys(inputs))assert.throws(()=>openCheckpoint(dir,{...inputs,[key]:'changed'},{resume:true}),/inputs changed/);
    assert.throws(()=>openCheckpoint(dir,inputs),/already has/);
    fs.writeFileSync(path.join(dir,'checkpoint.json.tmp'),'{interrupted');
    assert.equal(openCheckpoint(dir,inputs,{resume:true}).state.checks.a.result,'uncertain');
  }finally{fs.rmSync(dir,{recursive:true,force:true});}
});
test('only one refresh owns the scanner; locks release explicitly',()=>{
  const dir=fs.mkdtempSync(path.join(os.tmpdir(),'career-lock-'));
  try{const release=acquireLock(dir);assert.throws(()=>acquireLock(dir),/Another refresh/);release();acquireLock(dir)();}
  finally{fs.rmSync(dir,{recursive:true,force:true});}
});
test('a failing task settles its active peers before releasing ownership',async()=>{
  let completed=false;
  await assert.rejects(()=>settledBatch([1,2],async n=>{if(n===1)throw Error('disk failure');await new Promise(resolve=>setTimeout(resolve,10));completed=true;}),/disk failure/);
  assert.equal(completed,true);
});
test('atomic per-result recovery retains orphaned completed work and rejects missing, corrupted and incompatible entries',()=>{
  const dir=fs.mkdtempSync(path.join(os.tmpdir(),'career-atomic-'));
  try{
    const inputs={fixture:'atomic'},first=openCheckpoint(dir,inputs);first.state.checks.a={rows:[{checked_at:'2026-10-17T12:00:00Z',result:'uncertain'}]};first.save();
    const manifest=JSON.parse(fs.readFileSync(first.file)),name=manifest.checks.a.file;
    // Simulate a crash after the atomic result rename but before the manifest save.
    delete manifest.checks.a;fs.writeFileSync(first.file,JSON.stringify(manifest));
    assert.equal(openCheckpoint(dir,inputs,{resume:true}).state.checks.a.rows[0].checked_at,'2026-10-17T12:00:00Z');
    const rowPath=path.join(dir,'checkpoint-results',name),original=fs.readFileSync(rowPath),row=JSON.parse(original);
    row.value.rows[0].result='active';fs.writeFileSync(rowPath,JSON.stringify(row));assert.throws(()=>openCheckpoint(dir,inputs,{resume:true}),/hash changed/);
    fs.writeFileSync(rowPath,original);const missing=JSON.parse(fs.readFileSync(first.file));missing.checks.a={file:name,sha256:row.sha256};fs.writeFileSync(first.file,JSON.stringify(missing));fs.unlinkSync(rowPath);assert.throws(()=>openCheckpoint(dir,inputs,{resume:true}),/Missing retained/);
    const incompatible={...missing,schema:999};fs.writeFileSync(first.file,JSON.stringify(incompatible));assert.throws(()=>openCheckpoint(dir,inputs,{resume:true}),/inputs changed/);
  }finally{fs.rmSync(dir,{recursive:true,force:true});}
});
