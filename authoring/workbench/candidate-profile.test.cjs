const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),os=require('node:os'),path=require('node:path');
const C=require('../../dist/candidate-profile-core.js'),D=require('../../dist/candidate-profile-data.js'),P=require('../../dist/preparation-core.js'),A=require('../../dist/application-settings-core.js'),R=require('../../dist/readiness-core.js');
const clone=x=>JSON.parse(JSON.stringify(x)),job={uid:'a'.repeat(20),employer:'Fixture',title:'Source analyst',url:'https://fixture.invalid/job'},stamp='2026-10-19T06:00:00Z';
function record(){const r=P.empty(job,stamp),source=D.sources.find(s=>s.id==='preferences');r.sources=[{id:'ad',kind:'advert',reference:job.url,capturedAt:stamp,sha256:'b'.repeat(64),original:true,summary:'Synthetic advert.'},{id:'candidate',kind:'candidate',reference:source.reference,capturedAt:stamp,sha256:source.sha256,original:true,summary:'Historical candidate source.'}];r.evidence=[{id:'e1',claim:'Daniel confirmed his current work permit expires in February 2028.',kind:'confirmed',sourceIds:['candidate'],level:'Self-report',verification:'supported',confirmedAt:stamp}];r.requirements=[{id:'r1',wording:'Authorized to work',importance:'essential',category:'authorization',status:'supported',evidenceIds:['e1'],sourceId:'ad',gap:'none',skill:null}];r.gates=['qualifications','location','employee terms','authorization','NOC/CEC','history'].map(category=>({category,status:'supported',reason:'Synthetic check',sourceIds:['ad']}));r.documents=[{id:'pdf1',kind:'resume',version:'historical',reference:'fixture.pdf',sha256:'c'.repeat(64),sourceReference:'fixture.txt',pageCount:1,claims:[{text:r.evidence[0].claim,evidenceIds:['e1']}],supersedes:null}];r.formAnswers=[{id:'answer1',question:'When does your work permit expire?',answer:'2028-02',wordLimit:null,characterLimit:null,claims:[]}];r.examples=[{id:'example1',situation:'Fixture',task:'Fixture',action:'Fixture',result:'Fixture',evidenceIds:['e1'],status:'supported'}];r.state='drafted';return r;}
test('current profile validates original sources and rejects changed bytes, stale outputs and invented defaults',async()=>{
 const {loadProfile,writeProfile}=await import('./candidate-profile.mjs'),root=path.resolve(__dirname,'../..');assert.equal(loadProfile().version,D.version);assert.equal(writeProfile({check:true}).facts,D.facts.length);
 const temp=fs.mkdtempSync(path.join(os.tmpdir(),'career-profile-'));try{
  const profileIndex=JSON.parse(fs.readFileSync(path.join(root,'authoring/candidate-profile/index.json')));const refs=['authoring/candidate-profile/index.json',...D.sources.map(s=>s.reference),...profileIndex.versions.map(v=>v.reference)];for(const ref of refs){fs.mkdirSync(path.dirname(path.join(temp,ref)),{recursive:true});fs.copyFileSync(path.join(root,ref),path.join(temp,ref));}
  fs.appendFileSync(path.join(temp,D.sources[0].reference),' ');assert.throws(()=>loadProfile(temp),/Original profile source changed/);
  fs.copyFileSync(path.join(root,D.sources[0].reference),path.join(temp,D.sources[0].reference));
  const profile=JSON.parse(fs.readFileSync(path.join(temp,D.reference)));profile.defaults.profile.workPermitExpiryMonth='2030-02';fs.writeFileSync(path.join(temp,D.reference),JSON.stringify(profile));assert.throws(()=>loadProfile(temp),/Profile version changed/);
  const index=JSON.parse(fs.readFileSync(path.join(temp,refs[0]))),{sha256}=await import('./candidate-profile.mjs');index.versions.find(v=>v.id===index.current).sha256=sha256(fs.readFileSync(path.join(temp,D.reference)));fs.writeFileSync(path.join(temp,refs[0]),JSON.stringify(index));assert.throws(()=>loadProfile(temp),/default differs/);
 }finally{fs.rmSync(temp,{recursive:true,force:true});}
});
test('superseded facts hold every linked dependency without rewriting historical records',()=>{
 const r=record(),before=JSON.stringify(r),impact=C.impacts(r,D)[0];assert.deepEqual(impact.evidenceIds,['e1']);assert.deepEqual(impact.requirementIds,['r1']);assert.deepEqual(impact.documentIds,['pdf1']);assert.deepEqual(impact.answerIds,['answer1']);assert.deepEqual(impact.exampleIds,['example1']);
 assert.equal(JSON.stringify(r),before);assert(R.assess(job,r).holds.some(h=>h.includes('candidate fact')));assert(P.blockers(r,job).some(h=>h.includes('candidate fact')));assert.throws(()=>P.validate(r,job),/Unresolved/);
 const restored=P.parse(JSON.stringify({schema:1,records:{[job.uid]:r},requests:{}}),[job]);assert.equal(JSON.stringify(restored.records[job.uid]),before);
});
test('later supported correction can mention the historical year without becoming a stale claim',()=>{
 const r=record(),fact=D.facts.find(f=>f.id==='workPermitExpiryMonth'),source=D.sources.find(s=>s.id===fact.sourceIds[0]);r.sources[1]={...r.sources[1],reference:source.reference,sha256:source.sha256};r.evidence[0].claim=fact.currentClaims[0];r.documents=[];r.formAnswers=[];r.examples=[];assert.deepEqual(C.impacts(r,D),[]);
});
test('reconciled current dependencies release the hold while superseded file and source history stay intact',()=>{
 const r=record(),fact=D.facts.find(f=>f.id==='workPermitExpiryMonth'),source=D.sources.find(s=>s.id===fact.sourceIds[0]),old=clone(r.documents[0]);
 r.sources.push({...r.sources[1],id:'current-source',reference:source.reference,sha256:source.sha256});r.evidence.push({...r.evidence[0],id:'current-evidence',claim:fact.currentClaims[0],sourceIds:['current-source']});
 r.requirements[0].evidenceIds=['current-evidence'];r.documents.push({...old,id:'pdf2',version:'current',supersedes:old.id,claims:[{text:fact.currentClaims[0],evidenceIds:['current-evidence']}]});r.formAnswers=[];r.examples=[];
 assert.equal(C.impacts(r,D)[0].needsReconciliation,false);assert.deepEqual(C.impacts(r,D)[0].historicalDocumentIds,['pdf1']);assert.deepEqual(C.holds(r,D),[]);assert.deepEqual(r.documents[0],old);assert.doesNotThrow(()=>P.validate(r,job));
 r.formAnswers.push({id:'old-answer',question:'Permit expiry?',answer:'2028-02',claims:[],wordLimit:null,characterLimit:null});assert(C.holds(r,D).length);assert.throws(()=>P.validate(r,job),/Unresolved/);
});
test('browser differences and conditional unknowns preserve local values and are carried into setup exports',()=>{
 const settings=clone(D.defaults);settings.profile.workPermitExpiryMonth='2028-02';settings.profile.phone='4160000000';settings.revision=20;settings.updatedAt=stamp;const before=JSON.stringify(settings);
 const differences=C.differences(settings,D);assert(differences.some(d=>d.factId==='workPermitExpiryMonth'));assert(A.globalHolds(settings,{executor:{verified:true}}).some(h=>h.includes('expiry')));assert.equal(JSON.stringify(settings),before);
 assert(C.unknowns(settings,D).some(q=>q.id==='permit-day'));settings.profile.workPermitExpiryDate='2028-02-20';assert(!C.unknowns(settings,D).some(q=>q.id==='permit-day'));
 const packet=A.exportBatch(settings,{defaults:D.defaults,sources:D.sources,executor:{verified:true}},[]);assert.equal(packet.candidateProfile.version,D.version);assert(packet.candidateProfile.browserDifferences.length);assert.equal(packet.settings.profile.phone,'4160000000');
 const context=C.context(D);assert(!JSON.stringify(context.facts).includes(D.defaults.profile.email));assert(!JSON.stringify(context.facts).includes(D.defaults.profile.phone));
});
test('profile-bound requests reject stale profile results and retain pending work',async()=>{
 const r=P.empty(job,stamp),packet=await P.request(job,r,null);assert.equal(packet.candidateProfile.version,D.version);assert(!JSON.stringify(packet).includes(D.defaults.profile.email));
 packet.candidateProfile.sha256='0'.repeat(64);delete packet.requestHash;packet.requestHash=await P.digest(packet);
 const store={schema:1,records:{[job.uid]:r},requests:{[packet.requestId]:packet}},before=JSON.stringify(store),result={schema:1,kind:'daniel-career-preparation-result',requestId:packet.requestId,requestHash:packet.requestHash,uid:job.uid,baseRevision:r.revision,preparation:{...r,revision:r.revision+1}};
 await assert.rejects(P.accept(store,result,job),/profile changed/);assert.equal(JSON.stringify(store),before);
});
