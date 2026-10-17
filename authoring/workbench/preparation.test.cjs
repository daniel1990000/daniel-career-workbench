const {test}=require('node:test'),assert=require('node:assert/strict'),P=require('../../dist/preparation-core.js'),T=require('../../dist/tracking.js');
const job={uid:'aaaaaaaaaaaaaaaaaaaa',employer:'Fixture Employer',title:'Researcher',requisition:'REQ-1',url:'https://employer.invalid/jobs/1'},other={...job,uid:'bbbbbbbbbbbbbbbbbbbb',requisition:'REQ-2'},stamp='2026-10-17T12:00:00Z',sha='c'.repeat(64);
const clone=x=>JSON.parse(JSON.stringify(x));
function supported(){const r=P.empty(job,stamp);r.sources=[{id:'ad',kind:'advert',reference:job.url,capturedAt:stamp,sha256:sha,original:true,summary:'Full original advert retained locally.'},{id:'candidate',kind:'candidate',reference:'authoring/source.txt',capturedAt:stamp,sha256:sha,original:true,summary:'Original source.'}];r.evidence=[{id:'e1',claim:'Completed academic source analysis.',kind:'academic',sourceIds:['candidate'],level:'academic',verification:'supported',confirmedAt:null}];r.requirements=[{id:'r1',wording:'Analyse source material',importance:'essential',category:'skill',status:'supported',evidenceIds:['e1'],sourceId:'ad',gap:'none',skill:'Source analysis'}];r.gates=['qualifications','location','employee terms','authorization','NOC/CEC','history'].map(category=>({category,status:'supported',reason:'Offline test fixture only.',sourceIds:['ad']}));r.state='ready to draft';return r;}
function result(packet,r){return {schema:1,kind:'daniel-career-preparation-result',requestId:packet.requestId,requestHash:packet.requestHash,uid:packet.uid,baseRevision:packet.baseRevision,preparation:{...r,revision:packet.baseRevision+1}};}
test('new derived evidence holds preserve readable historical preparation and block a new ready result',()=>{
 const record=supported(),changed={...job,cec_hold:true,scope_decision:'hold',workflow:{holds:['New source check is required.']}},store={schema:1,records:{[job.uid]:record},requests:{}};
 const restored=P.parse(JSON.stringify(store),[changed]);assert.equal(restored.records[job.uid].state,'ready to draft');assert(P.blockers(restored.records[job.uid],changed).includes('New source check is required.'));assert.throws(()=>P.validate(record,changed),/Unresolved/);assert.deepEqual(store.records[job.uid],record);
});
test('exact request round trip changes only the selected preparation record',async()=>{
 const r=P.empty(job,stamp),unrelated=P.empty(other,stamp),packet=await P.request(job,r,{stage:'Submitted',notes:'PRIVATE SECRET',submitted_date:'2026-10-01'},{provenance:'browser'});
 assert(!JSON.stringify(packet).includes('PRIVATE SECRET'));assert.equal(packet.history.record.stage,'Submitted');assert.equal(packet.history.repeatCheckRequired,true);await P.checkRequest(packet);
 const store={schema:1,records:{[job.uid]:r,[other.uid]:unrelated},requests:{[packet.requestId]:packet}},imported=await P.accept(store,result(packet,r),job);
 assert.equal(imported.records[job.uid].revision,1);assert.deepEqual(imported.records[other.uid],unrelated);assert.equal(Object.keys(imported.requests).length,0);assert.equal(r.revision,0);
 assert.deepEqual(P.parse(JSON.stringify(imported),[job,other]),imported);
});
test('malformed imports, wrong requisition, stale revisions and changed bases fail closed',async()=>{
 const r=P.empty(job,stamp),packet=await P.request(job,r,null),store={schema:1,records:{[job.uid]:r},requests:{[packet.requestId]:packet}},good=result(packet,r);
 assert.equal(packet.history.provenance,'unknown');assert.equal(packet.history.record,null);
 for(const change of [x=>x.preparation.identity.requisition='REQ-2',x=>x.uid=other.uid,x=>x.baseRevision=1,x=>x.preparation.outcome='Submitted',x=>x.preparation.holds='clear']){const bad=clone(good);change(bad);await assert.rejects(()=>P.accept(store,bad,job));}
 await assert.rejects(()=>P.accept({...store,records:{[job.uid]:{...r,nextAction:'Newer work'}}},good,job),/Stale/);
 await assert.rejects(()=>P.checkRequest({...packet,task:'Changed task'}),/hash changed/);
 assert.throws(()=>P.parse('{bad',[job]));assert.throws(()=>P.parse('{"schema":8,"records":{},"requests":{}}',[job]));
});
test('AI results cannot clear holds, select submitted files or overwrite historical versions',async()=>{
 const r=P.empty(job,stamp);r.holds=['Unresolved authorization'];r.state='held';const packet=await P.request(job,r,null),store={schema:1,records:{[job.uid]:r},requests:{[packet.requestId]:packet}},bad=result(packet,r);bad.preparation.holds=[];
 await assert.rejects(()=>P.accept(store,bad,job),/cannot clear/);
 const inherited={...job,cec_hold:true};assert.throws(()=>P.validate({...supported(),state:'ready to draft'},inherited),/Unresolved/);
 const ready=supported();ready.documents=[{id:'d1',kind:'resume',version:'v1',reference:'downloads/fixture.pdf',sourceReference:'authoring/fixture.json',sha256:sha,pageCount:1,claims:[{text:'Completed academic source analysis.',evidenceIds:['e1']}],supersedes:null}];
 const p=await P.request(job,ready,null),s={schema:1,records:{[job.uid]:ready},requests:{[p.requestId]:p}},b=result(p,ready);b.preparation.documents=[];await assert.rejects(()=>P.accept(s,b,job),/Historical/);
 const d=result(p,ready);d.preparation.submittedDocumentIds=['d1'];await assert.rejects(()=>P.accept(s,d,job),/cannot select/);
});
test('evidence gates, form counts, unsafe source links and excluded claims are enforced',()=>{
 assert.equal(P.validate(supported(),job).state,'ready to draft');
 for(const change of [r=>r.evidence[0].verification='proposed',r=>r.sources[1].kind='company',r=>r.sources[0].reference='javascript:alert(1)',r=>r.sources[0].reference='https://trusted.invalid@evil.invalid/',r=>r.sources[0].reference='../private.txt',r=>r.evidence[0].claim='Tesco customer-service background',r=>r.requirements[0].status='missing']){const bad=supported();change(bad);assert.throws(()=>P.validate(bad,job));}
 assert.deepEqual(P.counts('One 😀 two'),{words:3,characters:9,utf16Units:10});
 const r=supported();r.formAnswers=[{id:'q1',question:'Why?',answer:'One 😀 two',wordLimit:2,characterLimit:null,claims:[]}];assert.throws(()=>P.validate(r,job),/limit/);
 assert.equal(P.safeURL('https://employer.invalid.evil.invalid/'),'https://employer.invalid.evil.invalid/'); // HTTPS safety is not employer verification.
});
test('review receipts require exact versions and every actual page, independently reviewed',()=>{
 const r=supported();r.documents=[{id:'d1',kind:'resume',version:'v1',reference:'downloads/resume.pdf',sourceReference:'authoring/source.json',sha256:sha,pageCount:2,claims:[{text:'Completed academic source analysis.',evidenceIds:['e1']}],supersedes:null}];r.state='review passed';
 assert.throws(()=>P.validate(r,job),/Every current PDF/);
 const receipt={receiptId:'fixture-receipt',documentId:'d1',sha256:sha,pageCount:2,pdfPagesInspected:[1,2],author:'author',reviewer:'reviewer',independent:true,factualStatus:'passed',visualStatus:'passed',candidateEvidenceRef:'candidate',vacancyEvidenceRef:'ad',reviewedAt:stamp};r.reviews=[receipt];P.validate(r,job);
 for(const change of [x=>x.reviews[0].pdfPagesInspected=[1],x=>x.reviews[0].reviewer='author',x=>x.documents[0].sha256='d'.repeat(64)]){const bad=clone(r);change(bad);assert.throws(()=>P.validate(bad,job));}
});
test('backup imports retain records and refuse conflicting revisions or outcomes',()=>{
 const r=P.empty(job,stamp),store={schema:1,records:{[job.uid]:r},requests:{}};assert.deepEqual(P.merge(store,clone(store),[job]),store);
 assert.throws(()=>P.merge(store,{...store,records:{[job.uid]:{...r,revision:1}}},[job]),/Conflicting/);
 assert.equal(T.KEY,'daniel-career-search-records-v1');assert.notEqual(P.KEY,T.KEY);
});
test('gaps count distinct requisitions and distinguish learning from experience and evidence',()=>{
 const r=supported();r.state='needs evidence';r.requirements[0]={...r.requirements[0],status:'missing',gap:'learning'};
 const duplicate={...job,uid:other.uid};const gaps=P.gapReport({[job.uid]:r,[duplicate.uid]:r},[job,duplicate]);assert.equal(gaps.length,1);assert.deepEqual(gaps[0].vacancies,[job.uid]);
 const different={...r,requirements:[{...r.requirements[0],gap:'experience'}]};const g=P.gapReport({[job.uid]:r,[other.uid]:different},[job,other]);assert.equal(g.length,2);
});
test('progress uses recorded submissions and preserves unknown outcomes and missing dates',()=>{
 const records={[job.uid]:{stage:'Submitted',submitted_date:'2026-10-01'},[other.uid]:{status:'closed',stage:'Prepared - review conditions'}};
 const report=P.outcomes([job,other],records,T,'2026-10-17');assert.equal(report.submitted,1);assert.equal(report.screens,0);assert.equal(report.unknownOutcomes,1);assert.equal(report.closedVacancies,1);
 const next=P.outcomes([job],{[job.uid]:{stage:'Interviewing',interview_dates:'2026-10-15'}},T,'2026-10-17');assert.equal(next.submitted,1);assert.equal(next.unknownSubmissionDates,1);
});
test('progress groups duplicate requisitions, retains contradictory outcomes and keeps their sources',()=>{
 const duplicate={...job,uid:other.uid};
 const report=P.outcomes([job,duplicate],{[job.uid]:{stage:'Submitted',submitted_date:'2026-10-01',outcome:'Rejected'},[duplicate.uid]:{stage:'Submitted',submitted_date:'2026-10-01',outcome:'Offer'}},T,'2026-10-17');
 assert.equal(report.submitted,1);assert.equal(report.groupedDuplicateRecords,1);assert.equal(report.unknownOutcomes,1);assert.deepEqual(report.rows[0].conflictingOutcomes,['Rejected','Offer']);
});
