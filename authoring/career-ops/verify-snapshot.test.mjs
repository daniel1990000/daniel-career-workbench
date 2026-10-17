import {test} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {verifySavedSnapshot} from './verify-snapshot.mjs';

test('completed fresh scan passes; stale formats, metadata and incomplete runs fail',()=>{
  const root=fs.mkdtempSync(path.join(os.tmpdir(),'career-snapshot-'));
  try{
    const latest=JSON.parse(fs.readFileSync('authoring/career-ops/latest-run.json'));
    const files=['authoring/career-ops/latest-run.json','dist/career-ops-data.js',
      'dist/career-ops-report.json',latest.run_directory+'/result.json',latest.run_directory+'/checkpoint.json'];
    for(const file of files){const target=path.join(root,file);fs.mkdirSync(path.dirname(target),{recursive:true});fs.copyFileSync(file,target);}
    assert.equal(verifySavedSnapshot(root).checkedAt,latest.checked_at);
    const changes=[
      [files[1],s=>s.replace(/"checked_at":"[^"]+"/,'"checked_at":"2000-01-01T00:00:00Z"')],
      [files[2],s=>JSON.stringify({...JSON.parse(s),leads:[]})],
      [files[0],s=>JSON.stringify({...JSON.parse(s),checked_at:'2000-01-01T00:00:00Z'})],
      [files[3],s=>JSON.stringify({...JSON.parse(s),checks:[]})],
      [files[4],s=>JSON.stringify({...JSON.parse(s),complete:false})]
    ];
    for(const [file,change]of changes){const target=path.join(root,file),original=fs.readFileSync(target,'utf8'),altered=change(original);assert.notEqual(altered,original);fs.writeFileSync(target,altered);assert.throws(()=>verifySavedSnapshot(root));fs.writeFileSync(target,original);}
    assert.equal(verifySavedSnapshot(root).checkedAt,latest.checked_at);
  }finally{fs.rmSync(root,{recursive:true,force:true});}
});
