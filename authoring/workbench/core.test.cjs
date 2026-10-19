const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const W=require('../../dist/workbench-core.js'),T=require('../../dist/tracking.js');
const root=path.resolve(__dirname,'../..'),uid='aaaaaaaaaaaaaaaaaaaa';
const scope={active_uids:[uid],hold_uids:[],annotations:{}};
const job={uid,employer:'Example',title:'Research Coordinator',packet:true,resume_path:'resume.pdf',letter_path:'cover.pdf',checked:'2026-10-17',gap:'Employee terms need confirmation',url:'https://example.org/jobs/1'};
const plan=(j=job,s=scope,r={},asOf='2026-10-17')=>W.plan([j],s,r,T,{asOf});
test('current prepared career option remains a final review, not eligibility or submission',()=>{
  const result=plan();assert.equal(result.review.length,1);assert.equal(result.review[0].task,'Review application');assert.equal(T.isApplied(job,{}),false);assert(result.review[0].gap.includes('Employee terms'));
});
test('stale, missing, future and unresolved evidence require verification without inventing closure',()=>{
  for(const changed of [{checked:'2026-10-01'},{checked:null},{checked:'2026-10-18'},{vacancy_audit:{state:'unverified',checked_date:'2026-10-17'}}]){
    const j={...job,...changed},before=JSON.stringify(j),p=plan(j);assert.equal(p.review.length,0);assert.equal(p.verify.length,1);assert.equal(JSON.stringify(j),before);
  }
});
test('holds and selected stretches remain held regardless of documents or recent sources',()=>{
  const p=plan({...job,user_requested:true},{...scope,active_uids:[],hold_uids:[uid]});assert.equal(p.review.length,0);assert.equal(p.verify.length,1);assert.equal(p.verify[0].job.user_requested,true);
});
test('out-of-scope income, archived and handled records never enter application queue',()=>{
  assert.equal(plan(job,{...scope,active_uids:[]}).excluded,1);
  for(const status of ['done','closed','applied']){const p=plan(job,scope,{[uid]:{status,applied:status==='applied'}});assert.equal(p.review.length+p.verify.length,0);}
  const p=plan({...job,vacancy_audit:{state:'expired',checked_date:'2026-10-17'}});assert.equal(p.review.length+p.verify.length,0);
});
test('deadline parsing is strict and urgent dates are flagged without guessed dates',()=>{
  assert.equal(W.day('2026-02-30'),null);assert.equal(W.day('17 October 2026'),null);
  assert.equal(plan({...job,deadline:'2026-10-16'}).review.length,0);
  assert.equal(plan({...job,deadline:'2026-10-18'}).review[0].urgent,true);
  assert.equal(plan({...job,deadline:'Open until filled'}).review[0].deadline,null);
  assert.throws(()=>plan(job,scope,{},'2026-02-30'),/calendar date/);
  assert.equal(W.today(new Date('2026-10-17T02:00:00Z')),'2026-10-16');
});
test('checked fit precedes urgency, held roles stay separate, and due tasks retain first priority',()=>{
 const close={...job,uid:'b'.repeat(20),scope_rank:1,deadline:'2026-11-01'},urgent={...job,uid:'c'.repeat(20),scope_rank:8,deadline:'2026-10-18'},held={...job,uid:'d'.repeat(20),scope_rank:0,deadline:'2026-10-18',cec_hold:true};
 const s={active_uids:[close.uid,urgent.uid,held.uid],hold_uids:[held.uid]};
 const p=W.plan([urgent,held,close],s,{},T,{asOf:'2026-10-17'});
 assert.deepEqual(p.actions.map(x=>x.job.uid),[close.uid,urgent.uid,held.uid]);
 assert.equal(p.verify[0].job.uid,held.uid);assert.deepEqual(p.actions.map(x=>x.priority),[1,2,3]);
 const due=W.plan([urgent,held,close],s,{[held.uid]:{next_due:'2026-10-17',next_action:'Resolve recorded evidence question'}},T,{asOf:'2026-10-17'});
 assert.equal(due.actions[0].job.uid,held.uid);assert.equal(due.actions[0].task,'Resolve recorded evidence question');
});
test('duplicates route to verification and missing documents do not become prepared',()=>{
  assert.equal(plan({...job,duplicate_records:[{uid:'b'}]}).verify.length,1);
  assert.equal(plan({...job,packet:false}).verify.length,1);
});
test('follow-ups need explicit due dates and preserve terminal outcomes',()=>{
  const r={stage:'Submitted',submitted_date:'2026-10-01',next_due:'2026-10-16',next_action:'Check employer timeline'};
  assert.equal(plan(job,scope,{[uid]:r}).followup.length,1);
  assert.equal(plan(job,scope,{[uid]:{...r,next_due:''}}).followup.length,0);
  assert.equal(plan(job,scope,{[uid]:{...r,next_due:'2026-10-20'}}).waiting.length,1);
  for(const outcome of ['Rejected','Withdrawn','Offer','Accepted'])assert.equal(plan(job,scope,{[uid]:{...r,outcome}}).followup.length,0);
  assert.equal(plan(job,scope,{[uid]:{...r,status:'closed'}}).followup.length,0);
});
test('closing a previously submitted vacancy does not turn it back into a new application',()=>{
  const records={[uid]:{status:'pending',applied:false,applied_at:'2026-10-01T12:00:00Z'}};
  const p=plan(job,scope,records);assert.equal(p.review.length,0);assert.equal(p.waiting.length,1);
});
test('handoffs preserve exact IDs, gaps and source limits without browser personal notes',()=>{
  const item=plan().review[0];item.record={notes:'private response',email:'private@example.org'};
  const packet=W.packet([item],{asOf:'2026-10-17'});
  assert.equal(packet.cases[0].uid,uid);assert.equal(packet.cases[0].url,job.url);assert.equal(packet.cases[0].gap,job.gap);
  assert.match(packet.sourceStatus,/summaries/);assert(!JSON.stringify(packet).includes('private response'));assert(!JSON.stringify(packet).includes('private@example.org'));
  assert(packet.instructions.some(x=>x.includes('every page')));assert(packet.instructions.some(x=>x.includes('v15')));
});
test('real saved scope preserves WSP holds, historical data and browser storage keys',()=>{
  const window={},html=fs.readFileSync(path.join(root,'dist/workbench.html'),'utf8');
  for(const [,name] of html.matchAll(/<script defer src="([^"]+)"/g)){
    if(['tracking.js','pr-tracking.js','workbench-core.js','workbench.js','cloud-sync.js'].includes(name))continue;
    vm.runInNewContext(fs.readFileSync(path.join(root,'dist',name),'utf8'),{window},{timeout:3000});
  }
  const before=JSON.stringify(window.CAREER_DATA),s=window.CAREER_SCOPE,jobs=W.rows(window.CAREER_DATA,s),p=W.plan(jobs,s,{},T,{asOf:'2026-10-17'});
  assert(p.verify.filter(x=>x.job.employer==='WSP'&&x.job.user_requested).length===2);
  for(const item of [...p.review,...p.verify])assert([...s.active_uids,...s.hold_uids].includes(item.job.uid));
  assert(![...p.review,...p.verify].some(x=>x.job.source_pool==='income'));
  assert.equal(JSON.stringify(window.CAREER_DATA),before);assert.equal(T.KEY,'daniel-career-search-records-v1');
  console.log(JSON.stringify({savedScopePilot:{review:p.review.length,verify:p.verify.length,excluded:p.excluded,records:jobs.length}}));
});
