const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),os=require('node:os'),{spawnSync}=require('node:child_process'),{createHash}=require('node:crypto');
const root=path.resolve(__dirname,'../..');
test('local results reject changed original evidence bytes before import',()=>{
 const base=root+'/authoring/preparation-cohort/1258009d35e4143b03f4',dir=fs.mkdtempSync(path.join(os.tmpdir(),'career-source-binding-'));
 try{const record=JSON.parse(fs.readFileSync(base+'/record.json'));record.sources[0].sha256='0'.repeat(64);fs.writeFileSync(dir+'/record.json',JSON.stringify(record));const checked=spawnSync(process.execPath,[root+'/authoring/workbench/preparation.mjs','result','--request',base+'/request.json','--record',dir+'/record.json','--out',dir+'/result.json'],{encoding:'utf8'});assert.notEqual(checked.status,0);assert.match(checked.stderr,/Original source bytes changed/);assert(!fs.existsSync(dir+'/result.json'));}finally{fs.rmSync(dir,{recursive:true,force:true});}
});
test('local command validates the real held cohort and rejects metadata-only PDF results',()=>{
 const base=root+'/authoring/preparation-cohort/1258009d35e4143b03f4',script=root+'/authoring/workbench/preparation.mjs';
 const valid=spawnSync(process.execPath,[script,'validate','--request',base+'/request.json','--result',base+'/result.json'],{encoding:'utf8'});assert.equal(valid.status,0,valid.stderr);
 const dir=fs.mkdtempSync(path.join(os.tmpdir(),'career-preparation-cli-'));
 try{const r=JSON.parse(fs.readFileSync(base+'/record.json'));r.documents.push({id:'invented-pdf',kind:'resume',version:'v1',reference:'authoring/missing-fixture-never-created.pdf',sha256:'f'.repeat(64),sourceReference:'authoring/missing.json',pageCount:1,claims:[],supersedes:null});fs.writeFileSync(dir+'/record.json',JSON.stringify(r));const rejected=spawnSync(process.execPath,[script,'result','--request',base+'/request.json','--record',dir+'/record.json','--out',dir+'/result.json'],{encoding:'utf8'});assert.notEqual(rejected.status,0);assert.match(rejected.stderr,/Original local PDF bytes/);assert(!fs.existsSync(dir+'/result.json'));}
 finally{fs.rmSync(dir,{recursive:true,force:true});}
});
test('feedback checks exact source hash and writes a new unaccepted version',()=>{
 const dir=fs.mkdtempSync(path.join(os.tmpdir(),'career-feedback-'));try{
 const source=dir+'/draft.txt',out=dir+'/revised.txt',finding=dir+'/finding.json',text='A specific original sentence.';fs.writeFileSync(source,text);
 const data={expectedSha256:'0'.repeat(64),before:text,after:'A proposed revised sentence.',reason:'Defined factual correction for review.'};fs.writeFileSync(finding,JSON.stringify(data));
 const run=()=>spawnSync(process.execPath,[root+'/authoring/workbench/apply-feedback.mjs','--source',source,'--finding',finding,'--out',out],{encoding:'utf8'});
 assert.notEqual(run().status,0);assert(!fs.existsSync(out));data.expectedSha256=createHash('sha256').update(text).digest('hex');fs.writeFileSync(finding,JSON.stringify(data));const good=run();assert.equal(good.status,0,good.stderr);assert.equal(fs.readFileSync(source,'utf8'),text);assert.equal(JSON.parse(good.stdout).state,'changes requested');assert.notEqual(run().status,0);
 }finally{fs.rmSync(dir,{recursive:true,force:true});}
});
