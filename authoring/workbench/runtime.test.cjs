const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const W=require('../../dist/workbench-core.js'),R=require('../../dist/readiness-core.js'),P=require('../../dist/preparation-core.js'),T=require('../../dist/tracking.js');
test('daily index preserves exact current evidence and every historical identity with a bounded payload',async()=>{
 const {buildRuntime,originalRuntime}=await import('./build-runtime.mjs'),built=buildRuntime(),raw=originalRuntime().window,window={};vm.runInNewContext(built.output,{window});
 const original=W.rows(raw.CAREER_DATA,raw.CAREER_SCOPE),actual=W.rows(window.CAREER_DATA,window.CAREER_SCOPE),byId=new Map(original.map(j=>[j.uid,j]));
 assert.equal(actual.length,original.length);assert(built.stats.bytes<1024*1024);
 for(const j of actual){const r=byId.get(j.uid);assert(r);for(const key of ['uid','url','requisition','initial_record','initial_stage','legacy_pr_id'])assert.equal(JSON.stringify(j[key]),JSON.stringify(r[key]),j.uid+': '+key);
 if(window.CAREER_DATA.meta.runtime.fullUIDs.includes(j.uid))for(const key of ['requirements','duties','evidence','gap','employment','location','form_note','resume_path','letter_path'])assert.equal(JSON.stringify(j[key]),JSON.stringify(r[key]),j.uid+': '+key);}
 assert.equal(fs.readFileSync('dist/workbench-data.js','utf8'),built.output);
 const dentsu=actual.find(j=>j.requisition==='R1131685'),before=JSON.stringify(dentsu);assert(R.assess(dentsu).holds.some(h=>/Outlook/.test(h)));assert(P.inheritedHolds(dentsu).some(h=>/Outlook/.test(h)));const plan=W.plan(actual,window.CAREER_SCOPE,{},T);assert.equal(plan.verify.some(x=>x.job.uid===dentsu.uid),dentsu.vacancy_audit?.state!=='expired','Fresh closure removes the action while retaining its evidence holds');assert.equal(JSON.stringify(dentsu),before);
 for(const [uid,seed]of Object.entries(window.CAREER_PREPARATION_SEEDS))P.validate(seed,actual.find(j=>j.uid===uid));
});
test('promotion is idempotent, keeps aliases, rejects inaccessible adverts and preserves the held lead',async()=>{
 const {promote}=await import('./promote.mjs');const before=fs.readFileSync('authoring/workbench/promoted-leads.json','utf8');
 const first=promote('review-1');assert.equal(first.state,'existing');assert.equal(first.uids.length,1);assert.equal(fs.readFileSync('authoring/workbench/promoted-leads.json','utf8'),before);
 assert.throws(()=>promote('not-a-review'),/complete primary/);assert.throws(()=>promote('review-5'),/complete primary/);
 const row=JSON.parse(before).records[0];assert.equal(row.requisition,'823');assert.equal(row.packet,false);assert.equal(row.scope_decision,'hold');assert(!row.submitted_date&&!row.applied);assert.equal(row.uid,first.uids[0]);
});
test('an incorporated confirmation preserves the preparation revision date and next action',async()=>{
 const {buildRuntime}=await import('./build-runtime.mjs');
 const uid='1258009d35e4143b03f4',registry=JSON.parse(fs.readFileSync('authoring/workbench/retained-assessments.json'));
 const retained=JSON.parse(fs.readFileSync(registry.records[uid])),window={};
 assert(retained.evidence.some(e=>e.id==='outlook-basic-20261017'));
 vm.runInNewContext(buildRuntime().output,{window});
 const seed=window.CAREER_PREPARATION_SEEDS[uid];
 for(const field of ['revision','updatedAt','nextAction'])assert.equal(seed[field],retained[field],field+' changed without new evidence');
});
test('priority actions include due-only tasks and do not export terminal outcomes',()=>{
 const j={uid:'a'.repeat(20),employer:'Fixture',title:'Interview',initial_stage:'Submitted'},scope={active_uids:[],hold_uids:[]};
 const records={[j.uid]:{stage:'Interviewing',next_due:'2026-10-17',next_action:'Prepare actual interview'}};
 const plan=W.plan([j],scope,records,T,{asOf:'2026-10-17'});assert.equal(plan.actions.length,1);assert.equal(plan.actions[0].due,'2026-10-17');assert.equal(W.packet(plan.actions).cases[0].due,'2026-10-17');
 records[j.uid].outcome='Rejected';assert.equal(W.plan([j],scope,records,T,{asOf:'2026-10-17'}).actions.length,0);
});
