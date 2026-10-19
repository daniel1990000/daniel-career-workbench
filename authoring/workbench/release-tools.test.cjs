const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),os=require('node:os'),path=require('node:path'),{execFileSync}=require('node:child_process');
test('release reports reject failed checks, changed source, untracked changes and changed archives',async()=>{
 const {sourceState,verifyReport,hash}=await import('./release-tools.mjs'),dir=fs.mkdtempSync(path.join(os.tmpdir(),'career-release-')),archive=path.join(os.tmpdir(),'career-archive-'+process.pid+'.bin');
 const git=(...args)=>execFileSync('git',args,{cwd:dir,stdio:'pipe'});try{
  git('init','--quiet');git('config','user.email','fixture@example.invalid');git('config','user.name','Fixture');fs.writeFileSync(path.join(dir,'source.txt'),'original');git('add','.');git('commit','-qm','Fixture');fs.writeFileSync(archive,'exact archive');
  const source=sourceState(dir),report={schema:1,status:'passed',source,checks:[{exitCode:0}],package:{commit:source.commit,archive,sha256:hash(fs.readFileSync(archive)),allGitBlobsVerified:true}};
  assert.equal(verifyReport(report,dir).status,'passed');assert.throws(()=>verifyReport({...report,status:'failed'},dir),/failed, stale/);assert.throws(()=>verifyReport({...report,checks:[{exitCode:1}]},dir),/failed, stale/);
  fs.writeFileSync(path.join(dir,'source.txt'),'changed');assert.throws(()=>verifyReport(report,dir),/Commit all/);git('checkout','--','source.txt');fs.writeFileSync(path.join(dir,'unexpected.txt'),'untracked');assert.throws(()=>verifyReport(report,dir),/Commit all/);fs.unlinkSync(path.join(dir,'unexpected.txt'));
  fs.writeFileSync(archive,'different');assert.throws(()=>verifyReport(report,dir),/archive changed/);
 }finally{fs.rmSync(dir,{recursive:true,force:true});fs.rmSync(archive,{force:true});}
});
