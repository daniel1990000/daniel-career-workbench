import {test} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import {fileURLToPath} from 'node:url';
import {execFileSync} from 'node:child_process';
const here=path.dirname(fileURLToPath(import.meta.url)),root=path.resolve(here,'../..');
test('actual scanner resumes retained discovery, refuses altered captures and leaves published scan untouched',()=>{
  const temp=fs.mkdtempSync(path.join(os.tmpdir(),'career-refresh-fixture-'));
  const config=path.join(temp,'config.json');
  // Unsupported fictional provider is deterministic and cannot make a request.
  fs.writeFileSync(config,JSON.stringify({boards:[{name:'Fictional offline fixture',provider:'unsupported-fictional',careers_url:'https://fixture.invalid/jobs'}]}));
  const before=fs.readFileSync(path.join(root,'dist/career-ops-data.js'));
  const run=args=>execFileSync(process.execPath,[path.join(here,'refresh.mjs'),'--board-config',config,'--discovery-only',...args],{cwd:root,encoding:'utf8',stdio:['ignore','pipe','pipe']});
  let directory;
  try{
    const output=run([]);directory=JSON.parse(output.trim().split('\n').at(-1)).runDir;
    assert(directory.startsWith(path.join(here,'runs')+path.sep));
    const file=path.join(directory,'checkpoint.json'),state=JSON.parse(fs.readFileSync(file));
    assert.equal(state.complete,true);assert.equal(Object.keys(state.boards).length,1);
    assert.match(run(['--resume',directory]),/already_complete/);
    state.complete=false;fs.writeFileSync(file,JSON.stringify(state));
    const saved=fs.readFileSync(path.join(directory,'board-0.json'));
    run(['--resume',directory]);assert.deepEqual(fs.readFileSync(path.join(directory,'board-0.json')),saved);
    const changed=JSON.parse(fs.readFileSync(file));changed.complete=false;fs.writeFileSync(file,JSON.stringify(changed));
    fs.writeFileSync(path.join(directory,'board-0.json'),'{}');
    assert.throws(()=>run(['--resume',directory]),error=>error.stderr.toString().includes('hash changed'));
    assert(!fs.existsSync(path.join(here,'.refresh.lock')));
    assert.deepEqual(fs.readFileSync(path.join(root,'dist/career-ops-data.js')),before);
  }finally{if(directory)fs.rmSync(directory,{recursive:true,force:true});fs.rmSync(temp,{recursive:true,force:true});}
});
