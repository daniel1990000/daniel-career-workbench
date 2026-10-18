import {test} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {verifySavedSnapshot} from './verify-snapshot.mjs';
import {packWindow} from '../workbench/packed-runtime.mjs';

test('completed fresh scan passes; stale formats, metadata and incomplete runs fail',()=>{
  const root=fs.mkdtempSync(path.join(os.tmpdir(),'career-snapshot-'));
  try{
    const latest=JSON.parse(fs.readFileSync('authoring/career-ops/latest-run.json'));
    const files=['authoring/career-ops/latest-run.json','dist/career-ops-data.js',
      'dist/career-ops-report.json',latest.run_directory+'/result.json',latest.run_directory+'/checkpoint.json'];
    for(const file of files){const target=path.join(root,file);fs.mkdirSync(path.dirname(target),{recursive:true});fs.copyFileSync(file,target);}
    assert.equal(verifySavedSnapshot(root).checkedAt,latest.checked_at);
    const dataTarget=path.join(root,files[1]),packed=fs.readFileSync(dataTarget,'utf8'),report=JSON.parse(fs.readFileSync(path.join(root,files[2])));
    assert.match(packed,/^\/\* lz-string 1\.5\.0/);
    const payloadMarker='decompressFromBase64("',markerAt=packed.indexOf(payloadMarker);
    assert.notEqual(markerAt,-1);const payloadAt=markerAt+payloadMarker.length;
    fs.writeFileSync(dataTarget,packed.slice(0,payloadAt)+(packed[payloadAt]==='A'?'B':'A')+packed.slice(payloadAt+1));
    assert.throws(()=>verifySavedSnapshot(root),/packed|Published saved scan/);
    fs.writeFileSync(dataTarget,packed.replace('const module=undefined','const module=null'));
    assert.throws(()=>verifySavedSnapshot(root),/packed/);
    fs.writeFileSync(dataTarget,packWindow({CAREER_OPS_DATA:report,EXTRA_GLOBAL:true}));
    assert.throws(()=>verifySavedSnapshot(root),/unexpected globals/);
    fs.writeFileSync(dataTarget,packWindow({CAREER_OPS_DATA:{...report,checks:[]}}));
    assert.throws(()=>verifySavedSnapshot(root),/Published saved scan/);
    fs.writeFileSync(dataTarget,'window.CAREER_OPS_DATA='+JSON.stringify(report)+';\n');
    assert.equal(verifySavedSnapshot(root).checkedAt,latest.checked_at);
    fs.writeFileSync(dataTarget,packed);
    const changes=[
      [files[2],s=>JSON.stringify({...JSON.parse(s),leads:[]})],
      [files[0],s=>JSON.stringify({...JSON.parse(s),checked_at:'2000-01-01T00:00:00Z'})],
      [files[3],s=>JSON.stringify({...JSON.parse(s),checks:[]})],
      [files[4],s=>JSON.stringify({...JSON.parse(s),complete:false})]
    ];
    for(const [file,change]of changes){const target=path.join(root,file),original=fs.readFileSync(target,'utf8'),altered=change(original);assert.notEqual(altered,original);fs.writeFileSync(target,altered);assert.throws(()=>verifySavedSnapshot(root));fs.writeFileSync(target,original);}
    assert.equal(verifySavedSnapshot(root).checkedAt,latest.checked_at);
  }finally{fs.rmSync(root,{recursive:true,force:true});}
});
