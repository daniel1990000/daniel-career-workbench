const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const Q=require('../../dist/priority-score-core.js'),L=require('../../dist/to-apply-core.js');
const w={};vm.runInNewContext(fs.readFileSync('dist/priority-scores-data.js','utf8'),{window:w});const data=w.CAREER_PRIORITY_SCORES;
test('dated exact reviewed scores match UID and canonical vacancy without merging requisitions',()=>{
 assert.equal(Object.keys(data.byKey).length,203);
 assert.equal(Q.assess({uid:'efb588dd952e6db3d57'},data).total,61);
 assert.equal(Q.assess({uid:'4f238d1916f5068483e8'},data).total,69);
 const a=Q.assess({url:'https://jobs.smartrecruiters.com/Klick1/744000155833978-other-title'},data);assert.equal(a.total,84);
 assert.equal(Q.assess({uid:'575bebd43b7781b6462e'},data).total,84);
 assert.notEqual(Q.assess({url:'https://jobs.smartrecruiters.com/Klick1/744000155833979-other'},data).label,'20 Oct review');
 assert.equal(Q.assess({url:'https://mdanalytics.bamboohr.com/careers/87/detail'},data).total,79);
 assert.equal(Q.assess({uid:'ee076f51a52ca6740c2a'},data).total,77);
 assert.equal(Q.assess({uid:'ee076f51a52ca6740c2a'},data).label,'22 Oct review');
 assert.equal(JSON.parse(fs.readFileSync('authoring/search_october20/priority-scores.json')).records.find(r=>r.id==='advanis').total,70,'Retain historical score');
 assert.equal(Q.assess({url:'https://jobs.smartrecruiters.com/Torstar/744000151470989-closed'},data).total,0);
});
test('scores preserve holds and outcomes; stale scores do not clear a gap; fallback never masquerades as individual review',()=>{
 const job={uid:'ee076f51a52ca6740c2a',fit_score:99,holds:['Verify software'],initial_record:{applied:true}},before=JSON.stringify(job);assert.equal(Q.assess(job,data).total,77);assert.equal(JSON.stringify(job),before);
 assert.equal(Q.assess({priority_score:88}).label,'Earlier score');
 assert.equal(Q.assess({browseDecision:'Verify first',hunt_review:{reviewDepth:'title_only',reason:'R',biggestGap:'G'}}).total,45);
 for(const d of ['Consider','Verify first','Deprioritize','Optional','Archive','Unknown']){const s=Q.assess({browseDecision:d});assert.equal(s.label,'Triage estimate');assert.ok(s.total>=0&&s.total<=100);}
});
test('score sorting keeps decision groups and stable ordinal tie breaks',()=>{
 const row=(d,n,p)=>({browseDecision:d,browseScore:{total:n},browsePriority:p,employer:'E',title:'T'});
 const rows=[row('Verify first',90,1),row('Consider',70,3),row('Consider',80,2),row('Consider',80,1)];rows.sort(L.compare);assert.deepEqual(rows.map(r=>[r.browseDecision,r.browseScore.total,r.browsePriority]),[['Consider',80,1],['Consider',80,2],['Consider',70,3],['Verify first',90,1]]);
});
