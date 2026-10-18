const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),os=require('node:os'),path=require('node:path'),crypto=require('node:crypto');
test('new structured review uses its own source directory and requires exact ledger-bound inputs',async()=>{
 const {promote}=await import('./promote.mjs'),base=fs.mkdtempSync(path.join(os.tmpdir(),'career-promote-'));
 const write=(name,data)=>{fs.mkdirSync(path.dirname(path.join(base,name)),{recursive:true});fs.writeFileSync(path.join(base,name),typeof data==='string'?data:JSON.stringify(data));};
 const hash=name=>crypto.createHash('sha256').update(fs.readFileSync(path.join(base,name))).digest('hex');
 try{
  const core=fs.readFileSync(path.join(__dirname,'../career-ops/core.mjs'),'utf8');
  const files=core.match(/for \(const name of \[([^\]]+)\]/)[1].match(/'([^']+)'/g).map(s=>s.slice(1,-1));
  for(const name of files)write('dist/'+name,'');
  write('dist/data.js','window.CAREER_DATA={jobs:[]};');write('dist/pr-data.js','window.PR_DATA={jobs:[]};');write('dist/availability-data.js','window.VACANCY_AUDIT={records:{}};');
  const url='https://example.org/jobs/new',reviewFile='authoring/new-batch/review.json',sourceFile='authoring/new-batch/source.json';
  write(sourceFile,{url,httpStatus:200,checkedAt:'2026-10-18T00:00:00Z'});
  write(reviewFile,{ranked:[{url,source:'source.json',required:'Relevant degree.',title:'Researcher',employer:'Fixture',requisition:'new',location:'Toronto',terms:'Full-time',reason:'Related academic entry route.'}],held:[]});
  const ledger={records:[{id:'new',advert:'complete_primary',urls:[url],structured_reference:reviewFile,evidence:[reviewFile,sourceFile],checked_at:'2026-10-18T00:00:00Z'}],aliases:[],source_hashes:{[reviewFile]:hash(reviewFile),[sourceFile]:hash(sourceFile)}};
  write('authoring/career-ops/review-evidence.json',ledger);
  assert.equal(promote('new',{base,write:false}).state,'promoted_as_held_lead');
  delete ledger.source_hashes[reviewFile];write('authoring/career-ops/review-evidence.json',ledger);assert.throws(()=>promote('new',{base,write:false}),/bound/);
  ledger.source_hashes[reviewFile]=hash(reviewFile);write('authoring/career-ops/review-evidence.json',ledger);write(sourceFile,'changed');assert.throws(()=>promote('new',{base,write:false}),/changed/);
 }finally{fs.rmSync(base,{recursive:true,force:true});}
});
