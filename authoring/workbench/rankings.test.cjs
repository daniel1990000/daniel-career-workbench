const {test}=require('node:test'),assert=require('node:assert/strict');
test('reviewed ranking rejects duplicate identities/orders, wrong vacancies and escaping source paths',async()=>{
 const {validateRankings}=await import('./rankings.mjs');const jobs=[{uid:'a',url:'https://example.org/1'},{uid:'b',url:'https://example.org/2'}],rank={uid:'a',key:jobs[0].url,fitRank:1,decision:'Consider',reason:'Academic entry route explicitly accepted.',gap:'Final form unverified.',checkedAt:'2026-10-18T00:00:00Z',source:{reference:'authoring/review.json',sha256:'a'.repeat(64)}};
 const check=records=>validateRankings({schema:1,records},jobs,x=>x);
 assert.equal(check([rank]).length,1);assert.throws(()=>check([rank,rank]),/Duplicate/);
 assert.throws(()=>check([rank,{...rank,uid:'b',key:jobs[1].url}]),/Duplicate/);
 assert.throws(()=>check([{...rank,key:jobs[1].url}]),/identity/);
 for(const reference of ['../private','/private','authoring/../../private'])assert.throws(()=>check([{...rank,source:{...rank.source,reference}}]),/source/);
 assert.throws(()=>validateRankings({schema:1},jobs,x=>x),/schema/);
});
