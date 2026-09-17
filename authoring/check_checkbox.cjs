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
const context={window:{CareerTracker:T,location:{search:'?view=sept17',href:'https://example.com/?view=sept17'},history:{replaceState(_state,_title,url){context.window.location.href=url.href;}},addEventListener(){},matchMedia(){return {matches:false};}},document,URL,URLSearchParams,Intl,Date,Blob,console,setTimeout(){},clearTimeout(){},localStorage:{getItem(){return stored;},setItem(key,value){if(failSave)throw Error('Quota exceeded');assert.equal(key,T.KEY);stored=value;}}};
vm.createContext(context);vm.runInContext(fs.readFileSync(path.join(root,'data.js'),'utf8'),context);
let script=fs.readFileSync(path.join(root,'app.js'),'utf8');
assert(!/<form\b|record-form|formInput|cohort-from|mature-only|name="submitted_date"/.test(html+script));
script=script.replace(/\}\)\(\);\s*$/,'window.QA={state,setView,filteredRows,changeApplied,openDetail,byUID,getRecords:()=>records,getUndo:()=>undoAction};})();');
vm.runInContext(script,context);const q=context.window.QA,D=context.window.CAREER_DATA;
assert.equal(q.state.view,'sept17');assert.equal(q.filteredRows().length,8);
for(const job of q.filteredRows()){assert(job.packet_zip_path);assert(job.teer_note);for(const key of ['resume_path','letter_path','notes_path','packet_zip_path'])assert(fs.existsSync(path.join(root,job[key])),job.id+' '+key);}
// 61 user-reported completions plus the preserved PAST-231 dated submission.
for(const [view,count] of [['pending',161],['sept17',8],['imports',16],['applied',62],['history',239],['review',56],['audit',122]]){
 q.setView(view);assert.equal(q.filteredRows().length,count,view);
 assert.equal((get('results').innerHTML.match(/<article class=/g)||[]).length,count,view+' markup');
}
const fresh=D.imports[0],older=D.completed[0],uid=fresh.uid;
assert(T.appliedLabel(older,{}).includes('date not recorded'));assert(!T.record(older,{}).applied_at);
q.setView('imports');q.changeApplied(uid,true);
assert.equal(q.filteredRows().length,15);assert.equal(q.getRecords()[uid].applied,true);
assert(T.validTime(q.getRecords()[uid].applied_at));assert(T.appliedLabel(fresh,q.getRecords()).includes('Toronto'));
assert.equal(JSON.parse(stored)[uid].applied,true);
q.setView('applied');assert.equal(q.filteredRows().length,63);assert(q.filteredRows().some(j=>j.uid===uid));
q.getUndo()();assert.equal(q.filteredRows().length,62);assert(!q.getRecords()[uid]);
q.changeApplied(uid,true);q.changeApplied(uid,false);assert(!T.isApplied(fresh,q.getRecords()));
q.setView('pending');assert(q.filteredRows().some(j=>j.uid===uid));
q.changeApplied(older.uid,false);assert(q.filteredRows().some(j=>j.uid===older.uid));q.getUndo()();assert(!q.filteredRows().some(j=>j.uid===older.uid));
const before=JSON.stringify(q.getRecords());failSave=true;q.changeApplied(uid,true);assert.equal(JSON.stringify(q.getRecords()),before);failSave=false;
const legacy={[uid]:{stage:'Submitted',submitted_date:'2026-09-12',receipt:'saved receipt',notes:'saved notes',updated_at:'2026-09-12T15:00:00.000Z'}};
assert(T.isApplied(fresh,legacy));assert(T.appliedLabel(fresh,legacy).includes('time not recorded'));
const unticked=T.withApplied(legacy,fresh,false,new Date('2026-09-13T15:30:00.000Z'));
assert(!T.isApplied(fresh,unticked));assert.equal(unticked[uid].receipt,'saved receipt');assert.equal(unticked[uid].submitted_date,'2026-09-12');
const ticked=T.withApplied(unticked,fresh,true,new Date('2026-09-14T01:30:00.000Z'));
assert.equal(ticked[uid].applied_at,'2026-09-14T01:30:00.000Z');assert(/Sep 13|13 Sep/.test(T.appliedLabel(fresh,ticked)));assert(T.appliedLabel(fresh,ticked).includes('9:30'));
const backup={format:'daniel-career-tracker',version:1,records:ticked},known=new Set([uid]);
assert.deepEqual(T.mergeBackup({},JSON.parse(JSON.stringify(backup)),known).records,ticked);
assert.equal(T.mergeBackup(ticked,{format:'daniel-career-tracker',version:1,records:legacy},known).kept,1);
assert.equal(T.mergeBackup({}, {format:'daniel-career-tracker',version:1,records:legacy},known).records[uid].receipt,'saved receipt');
assert.throws(()=>T.parseRecords('{broken'));assert.throws(()=>T.mergeBackup({}, {records:[]},known));assert(!T.validDay('2026-02-30'));
q.setView('pending');q.state.cohort='new';assert.equal(q.filteredRows().length,51);q.state.cohort='reopened';assert.equal(q.filteredRows().length,79);q.state.cohort='held';assert.equal(q.filteredRows().length,10);q.state.cohort='import';assert.equal(q.filteredRows().length,16);
q.setView('sept17');const newJob=D.additions[0],refreshed=D.jobs.find(j=>j.id==='041');
q.changeApplied(newJob.uid,true);assert.equal(q.filteredRows().length,7);q.getUndo()();assert.equal(q.filteredRows().length,8);
q.changeApplied(refreshed.uid,true);assert.equal(q.filteredRows().length,7);q.getUndo()();assert.equal(q.filteredRows().length,8);
q.openDetail(newJob.uid);assert(get('detail-content').innerHTML.includes('TEER assessment'));assert(get('detail-content').innerHTML.includes('Download pair'));
q.setView('sept17');q.state.location='Ajax';assert.equal(q.filteredRows().length,1);assert.equal(q.filteredRows()[0].employer,'Amazon');
q.setView('pending');q.state.cohort='addition';assert.equal(q.filteredRows().length,5);
q.setView('pending');q.state.query='sustainability';assert(q.filteredRows().length>=5);
const humber=D.imports.find(j=>j.claude_ref==='DS26-310');q.openDetail(humber.uid);assert(get('detail-content').innerHTML.includes('Academic CV'));assert(get('detail-content').innerHTML.includes('Combined application PDF'));assert(!get('detail-content').innerHTML.includes('<form'));
console.log('PASS: seven views and latest-batch deep link; eight document pairs; new and refreshed record movement; saved checkbox state; timestamp and Toronto day conversion; Applied movement; untick; Undo; old dates and records preserved; failed-save rollback; legacy and new backups; source cohorts; search; detail documents. No browser session run.');
