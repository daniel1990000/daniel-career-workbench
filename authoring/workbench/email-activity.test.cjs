const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs');
const L=require('../../dist/to-apply-core.js'),T=require('../../dist/tracking.js');
const rawTracker=T;
const E={isApplied:(j,r)=>T.isApplied(j,L.reconcileEmails([j],r,T)),record:(j,r)=>T.record(j,L.reconcileEmails([j],r,T))};
const activity=JSON.parse(fs.readFileSync('authoring/workbench/application-activity.json'));
test('verified application emails become ticked rows; unconfirmed browser attempts do not',()=>{
 const rows=L.withEmailActivity([],activity);assert.equal(rows.length,activity.records.filter(x=>['email_sent_receipt_unconfirmed','portal_submitted_receipt_confirmed'].includes(x.state)).length);assert(rows.length>=11);
 for(const j of rows){assert.equal(E.isApplied(j,{}),true);assert.equal(E.record(j,{}).stage,j.email_activity.confirmedSubmitted?'Submitted':'Email sent');}
 assert.equal(rows.filter(j=>j.employer==='Elmer Press').length,1);
});
test('sent aliases disappear from To apply while unrelated leads remain',()=>{
 const leads=activity.records.filter(a=>a.sentAt).flatMap(a=>(a.urls||[]).map(url=>({key:url,url,employer:a.employer,title:a.title,review:{decision:'Consider'}})));
 leads.push({key:'remaining',url:'https://example.com/another-job',employer:'Remaining',title:'Role',review:{decision:'Consider'}});
 assert.deepEqual(L.queue([],{leads},{},{},()=>false,activity).map(j=>j.browseKey),['remaining']);
 const alias=L.withEmailActivity([{uid:'e15eed873fcc6aa6fdd3',employer:'Elmer Press',title:'Copyeditor'}],activity)[0];assert.equal(E.isApplied(alias,{}),true);
});
test('sent URL matching preserves query, fragment and port vacancy identities and rejects invalid URLs',()=>{
 const sent={records:[{uid:'sent',state:'email_sent_receipt_unconfirmed',urls:['https://jobs.example.com/apply?jobId=100&lang=en']}]};
 const job=url=>({uid:'other',url});
 assert.ok(L.emailActivity(job('https://jobs.example.com/apply?lang=en&jobId=100'),sent));
 assert.equal(L.emailActivity(job('https://jobs.example.com/apply?jobId=200&lang=en'),sent),undefined);
 assert.equal(L.emailActivity(job('https://jobs.example.com:8443/apply?jobId=100&lang=en'),sent),undefined);
 const fragment={records:[{uid:'sent',state:'email_sent_receipt_unconfirmed',url:'https://jobs.example.com/#/job/100'}]};
 assert.equal(L.emailActivity(job('https://jobs.example.com/#/job/200'),fragment),undefined);
 const invalid={records:[{uid:'sent',state:'email_sent_receipt_unconfirmed',url:'not a URL'}]};
 assert.equal(L.emailActivity(job('another invalid URL'),invalid),undefined);
 const noIdentity={records:[{state:'email_sent_receipt_unconfirmed',url:'also bad'}]};
 assert.equal(L.emailActivity({url:'bad'},noIdentity),undefined);
 assert.equal(L.emailActivity({uid:'',url:'bad'},{records:[{uid:'',state:'email_sent_receipt_unconfirmed',url:'also bad'}]}),undefined);
 assert.equal(L.emailActivity({url:'bad'},{records:[{relatedUIDs:[null,undefined],state:'email_sent_receipt_unconfirmed',url:'also bad'}]}),undefined);
 assert.ok(L.emailActivity({url:'https://jobs.example.com/apply?jobId=100&lang=en'},sent));
 assert.equal(L.emailActivity(job('mailto:other@example.com'),{records:[{uid:'sent',state:'email_sent_receipt_unconfirmed',url:'mailto:sent@example.com'}]}),undefined);
 const leads=[100,200].map(id=>({key:String(id),url:`https://jobs.example.com/apply?jobId=${id}&lang=en`,employer:'Employer',title:'Role',review:{decision:'Consider'}}));
 assert.deepEqual(L.queue([],{leads},{},{},()=>false,sent).map(j=>j.browseKey),['200']);
});
test('older pending ticks reconcile; newer edits, outcome history, notes and underlying data survive',()=>{
 const j=L.withEmailActivity([],activity)[0];
 const old={[j.uid]:{status:'pending',applied:false,notes:'Keep this',updated_at:'2026-10-17T00:00:00Z'}};
 const before=JSON.stringify(old);assert.equal(E.isApplied(j,old),true);assert.equal(E.record(j,old).notes,'Keep this');assert.equal(JSON.stringify(old),before);
 for(const status of ['closed','done'])assert.equal(E.record(j,{[j.uid]:{...old[j.uid],status}}).status,status);
 const newer={[j.uid]:{...old[j.uid],updated_at:'2026-10-19T00:00:00Z'}};assert.equal(E.isApplied(j,newer),false);
 assert.equal(E.record(j,{[j.uid]:{stage:'Rejected',notes:'Outcome'}}).stage,'Rejected');
});
test('real runtime queue excludes every sent identity and exact saved source alias',async()=>{
 const {originalRuntime}=await import('./build-runtime.mjs');const {window:w}=originalRuntime();
 const jobs=[...new Map(Object.values(w.CAREER_DATA).filter(Array.isArray).flat().filter(j=>j?.uid).map(j=>[j.uid,j])).values()];
 const rows=L.withEmailActivity(jobs,activity),hunt=JSON.parse(fs.readFileSync('authoring/search_october18/dashboard-data.json'));
 const queue=L.queue(rows,hunt,w.CAREER_SCOPE,{},j=>E.isApplied(j,{}),activity);
 assert.equal(queue.filter(j=>L.emailActivity(j,activity)).length,0);
 for(const a of activity.records.filter(a=>a.sentAt&&['email_sent_receipt_unconfirmed','portal_submitted_receipt_confirmed'].includes(a.state)))assert.ok(rows.some(j=>j.uid===a.uid&&E.isApplied(j,{})));
});

test('employer-confirmed portal receipt clears queue and preserves newer edits and unconfirmed attempts',()=>{const j=L.withEmailActivity([],activity).find(j=>j.email_activity.state==='portal_submitted_receipt_confirmed');assert(j);assert.equal(E.record(j,{}).stage,'Submitted');assert.equal(j.email_activity.confirmedSubmitted,true);const newer={[j.uid]:{status:'pending',applied:false,notes:'Keep',updated_at:'2026-10-31T00:00:00Z'}};assert.equal(E.isApplied(j,newer),false);assert.equal(E.record(j,newer).notes,'Keep');assert(!L.withEmailActivity([],activity).some(j=>j.email_activity.state==='submission_unconfirmed'));});
