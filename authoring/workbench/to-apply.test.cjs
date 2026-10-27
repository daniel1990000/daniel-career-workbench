const {test}=require('node:test');const assert=require('node:assert/strict');const L=require('../../dist/to-apply-core.js');
const a={uid:'a',employer:'Old employer',title:'Research role'},b={uid:'b',employer:'Done employer',title:'Done role'};
const lead=(key,decision,priority)=>({key,title:key,employer:'Lead employer',review:{decision,priority,reason:'Reason',biggestGap:'Gap',nextAction:'Check'}});
test('one To apply list includes held records and every non-archived source lead, highest fit first',()=>{const leads=[lead('stretch','Deprioritize',1),lead('closer','Consider',9),lead('held','Verify first',2),lead('closed','Archive',1)];const rows=L.queue([a],{leads},{hold_uids:['a']},{rankings:{a:{decision:'Consider',fitRank:1}}},()=>false);assert.deepEqual(rows.map(r=>r.browseKey),['a','closer','held','stretch']);assert.equal(rows[3].browseGap,'Gap');assert.equal(rows[1].uid,undefined);});
test('exact source aliases keep the original application UID, documents and handled status',()=>{const original={...a,resume_path:'original.pdf',initial_record:{applied:true}};const leads=[lead('same','Consider',1),lead('new','Verify first',2)];const matches={byKey:{same:'a'},rankings:{}};let rows=L.queue([original],{leads},{active_uids:['a']},matches,()=>false);assert.equal(rows.length,2);assert.equal(rows[0].uid,'a');assert.equal(rows[0].resume_path,'original.pdf');rows=L.queue([original],{leads},{active_uids:['a']},matches,j=>j.initial_record?.applied);assert.deepEqual(rows.map(r=>r.browseKey),['new']);assert.equal(original.initial_record.applied,true);});
test('default queue excludes hard preferences while retaining uncertain or overlapping pay',()=>{
 for(const j of [{employer:'Cineplex'},{employer:'Olive Garden',location:'Vaughan'},{pay:'CAD $45,000-$47,000/year'},{pay:'C$50k annually'},{browseDecision:'Deprioritize'},{hunt_lead:{}}])assert.ok(L.queueReason(j),JSON.stringify(j));
 for(const j of [{location:'Mississauga, ON'},{pay:'CAD $45,000-$55,000/year'},{pay:'Not advertised'},{pay:'C$25/hour'},{pay:'USD $45,000 per year'},{browseDecision:'Verify first',gap:'Ask employer about employee terms and NOC'}])assert.equal(L.queueReason(j),'',JSON.stringify(j));
});
test('queue filtering is a view and does not alter original records or hide them from saved leads',()=>{
 const job={...a,location:'Mississauga',initial_record:{status:'pending'}};const before=JSON.stringify(job);
 const rows=L.queue([job],{leads:[]},{active_uids:['a']},{rankings:{}},()=>false);
 assert.equal(rows.length,1);assert.equal(rows.filter(j=>!L.queueReason(j)).length,1);assert.equal(JSON.stringify(job),before);
});
