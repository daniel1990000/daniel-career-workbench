// Focused application-state and markup checks. No browser or visual session.
const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert');
const root=path.resolve(__dirname,'../dist');
const T=require(path.join(root,'tracking.js'));
const html=fs.readFileSync(path.join(root,'index.html'),'utf8');
const ids=new Set([...html.matchAll(/\bid="([^"]+)"/g)].map(x=>x[1]));
const nodes=new Map(),listeners=new Map();let stored='{}',failSave=false;
function node(){return {innerHTML:'',textContent:'',value:'',hidden:false,checked:false,disabled:false,open:false,tagName:'DIV',dataset:{},parentElement:{hidden:false},children:[],classList:{add(){},remove(){},toggle(){}},addEventListener(k,fn){this.events??={};this.events[k]=fn;},appendChild(n){this.children.push(n);},querySelectorAll(){return [];},querySelector(){return null;},contains(){return false;},setAttribute(){},removeAttribute(){},showModal(){this.open=true;},close(){this.open=false;},focus(){}};}
function get(id){assert(ids.has(id)||['close-detail','detail-title'].includes(id),'Missing HTML element '+id);if(!nodes.has(id))nodes.set(id,node());return nodes.get(id);}
const document={getElementById:get,querySelectorAll(){return [];},addEventListener(k,fn){listeners.set(k,fn);},createElement:node,activeElement:node()};
const context={window:{CareerTracker:T,CareerRanking:require(root+'/ranking.js'),location:{search:'',href:'https://example.com/'},history:{replaceState(_state,_title,url){context.window.location.href=url.href;}},addEventListener(){},matchMedia(){return {matches:false};}},document,URL,URLSearchParams,Intl,Date,Blob,console,setTimeout(){},clearTimeout(){},localStorage:{getItem(){return stored;},setItem(key,value){if(failSave)throw Error('Quota exceeded');assert.equal(key,T.KEY);stored=value;}}};
vm.createContext(context);vm.runInContext(fs.readFileSync(path.join(root,'data.js'),'utf8'),context);
let script=fs.readFileSync(path.join(root,'app.js'),'utf8');
assert(!/<form\b|record-form|formInput|cohort-from|mature-only|name="submitted_date"/.test(html+script));
script=script.replace(/\}\)\(\);\s*$/,'window.QA={state,setView,filteredRows,changeApplied,changeClosed,changeDone,openDetail,byUID,getRecords:()=>records,getUndo:()=>undoAction};})();');
vm.runInContext(script,context);const q=context.window.QA,D=context.window.CAREER_DATA;

const R=require(root+'/ranking.js'),old=JSON.parse(require('child_process').execFileSync('git',['show','HEAD:dist/data.js'],{encoding:'utf8',maxBuffer:8*1024*1024}).split('=').slice(1).join('=').replace(/;\s*$/,''));
assert.equal(q.state.view,'weekend');assert.equal(q.filteredRows().length,58);
assert.equal(q.filteredRows()[0].employer,'Ipsos');q.state.cohort='extra';assert.equal(q.filteredRows().length,10);assert(q.filteredRows().every(j=>j.batch_number>=210&&j.batch_number<=219));q.state.cohort='wide';assert.equal(q.filteredRows().length,15);assert(q.filteredRows().every(j=>j.batch_number>=195&&j.batch_number<=209));q.state.cohort='latest8';assert.equal(q.filteredRows().length,8);q.state.cohort='';assert(q.filteredRows().every((j,i,a)=>!i||a[i-1].fit_score>=j.fit_score));
const all=[...D.jobs,...D.history,...D.held,...D.completed,...D.imports,...D.additions,...D.weekend];
const oldAll=[...old.jobs,...old.history,...old.held,...old.completed,...old.imports,...old.additions,...old.weekend];
for(const prev of oldAll){const cur=all.find(j=>j.uid===prev.uid);assert(cur);for(const key of Object.keys(prev))assert.deepEqual(cur[key],prev[key],'Changed old data '+prev.uid+' '+key);}
assert.equal(new Set(all.map(j=>j.uid)).size,all.length);assert.deepEqual(D.audit.slice(0,old.audit.length),old.audit);assert.equal(D.audit.length,old.audit.length+55);
for(const j of D.weekend){assert(j.packet);assert(j.fit_score===j.score_parts.reduce((a,b)=>a+b,0));for(const k of ['resume_path','letter_path','notes_path','packet_zip_path'])assert(fs.existsSync(path.join(root,j[k])));}
const fresh=D.weekend[48],uid=fresh.uid;const baseApplied=all.filter(j=>T.isApplied(j,{})).length;
q.changeApplied(uid,true);assert.equal(q.filteredRows().length,57);assert(T.validTime(q.getRecords()[uid].applied_at));
const stamp=q.getRecords()[uid].applied_at;q.changeClosed(uid);assert(T.isClosed(fresh,q.getRecords()));assert(!T.isApplied(fresh,q.getRecords()));assert.equal(q.getRecords()[uid].applied_at,stamp);
q.setView('applied');assert.equal(q.filteredRows().length,baseApplied);q.setView('closed');assert.equal(q.filteredRows().length,1);assert(get('results').innerHTML.includes('Reopen'));
q.changeClosed(uid);q.setView('weekend');assert.equal(q.filteredRows().length,58);assert(!T.isApplied(fresh,q.getRecords()));
q.getUndo()();assert(T.isClosed(fresh,q.getRecords()));q.changeApplied(uid,true);assert(!T.isClosed(fresh,q.getRecords()));
q.setView('pending');assert(q.filteredRows().every(j=>!j.excluded_sales));q.setView('skipped');assert(q.filteredRows().every(j=>j.excluded_sales));assert.equal(q.filteredRows().length,0);q.setView('done');assert.equal(q.filteredRows().length,320);const archived=q.filteredRows().find(j=>j.packet&&!j.excluded_sales);q.changeDone(archived.uid);q.setView('pending');assert(q.filteredRows().some(j=>j.uid===archived.uid));q.getUndo()();assert(!q.filteredRows().some(j=>j.uid===archived.uid));
q.setView('weekend');q.state.salary='60000';assert.deepEqual(Array.from(q.filteredRows().map(j=>j.employer)),['Drug Intelligence','EcoOnline','Osler, Hoskin & Harcourt','Stalwart Insurance Group','Zynga','Honda Canada','EY']);
q.state.salary='';q.state.sort='salary';const sorted=q.filteredRows();assert.equal(sorted[0].salary_floor,90000);let unknown=false;for(const j of sorted){if(R.salary(j)===null)unknown=true;else assert(!unknown);}
assert.equal(R.salary({pay:'$60,000-$80,000 CAD base + $20,000 bonus'}),60000);assert.equal(R.salary({pay:'US$60,000 base'}),null);assert.equal(R.salary({pay:'$100,000 OTE'}),null);assert.equal(R.salary({pay:'$25/hour',employment:'Full-time'}),48750);assert.equal(R.salary({pay:'$25/hour',employment:'Part-time'}),null);
const before=JSON.stringify(q.getRecords());failSave=true;q.changeClosed(uid);assert.equal(JSON.stringify(q.getRecords()),before);failSave=false;
const closed=T.withClosed({},fresh,true,new Date('2026-09-19T12:00:00Z'));
const newerOld={format:'daniel-career-tracker',version:1,records:{[uid]:{applied:true,applied_at:'2026-09-20T12:00:00Z',updated_at:'2026-09-20T12:00:00Z',notes:'receipt retained'}}};
const merged=T.mergeBackup(closed,newerOld,new Set([uid])).records;assert(T.isApplied(fresh,merged));assert(!T.isClosed(fresh,merged));assert.equal(merged[uid].notes,'receipt retained');
assert.deepEqual(T.mergeBackup({}, {format:'daniel-career-tracker',version:2,records:closed},new Set([uid])).records,closed);
q.setView('history');assert.equal(q.filteredRows().length,239);q.setView('applied');q.changeClosed(oldAll.find(j=>T.isApplied(j,{})).uid);assert.equal(q.filteredRows().length,baseApplied); // one new applied replaces the closed historical record
q.openDetail(fresh.uid);assert(get('detail-content').innerHTML.includes('Fit score'));assert(get('detail-content').innerHTML.includes('Download pair'));
for(const view of ['weekend','pending','sept17','imports','applied','closed','done','skipped','history','review','audit']){q.setView(view);assert.equal((get('results').innerHTML.match(/<article class=/g)||[]).length,q.filteredRows().length);}
for(const prev of old.weekend){assert.deepEqual(D.weekend.find(j=>j.uid===prev.uid),prev,'Changed existing weekend role');}
console.log('PASS main revised: 58 weekend pairs; all 430 previous role fields preserved; 320 baseline Done; Done/Reopen/Undo; Applied/Closed/Reopen/Undo; real-time counts; saved timestamps; old/new backup migration; sales exclusions; salary and fit ordering; unknown salaries; failed-save protection; all views.');

{
const archived=D.jobs.find(j=>!T.isApplied(j,{})&&!j.excluded_sales);assert(T.isDone(archived,{}));
const legacyPending={[archived.uid]:{applied:false,status:'pending',updated_at:'2026-09-18T12:00:00Z',notes:'kept'}};assert(T.isDone(archived,legacyPending));
const legacyApplied=T.withApplied({},archived,true,new Date('2026-09-18T12:00:00Z'));assert(!T.isDone(archived,legacyApplied));
const legacyClosed=T.withClosed({},archived,true,new Date('2026-09-18T12:00:00Z'));assert(!T.isDone(archived,legacyClosed));
const reopened=T.withDone(legacyPending,archived,false,new Date('2026-09-20T12:00:00Z'));assert(!T.isDone(archived,reopened));assert.equal(reopened[archived.uid].notes,'kept');
const finished=T.withDone(legacyApplied,archived,true);assert(!T.isApplied(archived,finished));assert(T.isDone(archived,finished));assert.equal(finished[archived.uid].applied_at,legacyApplied[archived.uid].applied_at);
assert.deepEqual(T.mergeBackup({}, {format:'daniel-career-tracker',version:2,records:finished},new Set([archived.uid])).records,finished);
assert.equal(all.filter(j=>T.isDone(j,{})).length,320);assert.equal(all.filter(j=>!T.isApplied(j,{})&&!T.isClosed(j,{})&&!T.isDone(j,{})&&!j.excluded_sales).length,58);
console.log('PASS Done migration: old pending archived; Applied and Closed preserved; Reopen survives reload; old notes and original applied timestamps preserved; Done backup roundtrip.');

}
