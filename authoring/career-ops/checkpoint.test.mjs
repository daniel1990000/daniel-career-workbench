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
