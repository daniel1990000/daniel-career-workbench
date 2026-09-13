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
const context={window:{CareerTracker:T,addEventListener(){},matchMedia(){return {matches:false};}},document,URL,Intl,Date,Blob,console,setTimeout(){},clearTimeout(){},localStorage:{getItem(){return stored;},setItem(key,value){if(failSave)throw Error('Quota exceeded');assert.equal(key,T.KEY);stored=value;}}};
vm.createContext(context);vm.runInContext(fs.readFileSync(path.join(root,'data.js'),'utf8'),context);
let script=fs.readFileSync(path.join(root,'app.js'),'utf8');
assert(!/<form\b|record-form|formInput|cohort-from|mature-only|name="submitted_date"/.test(html+script));
script=script.replace(/\}\)\(\);\s*$/,'window.QA={state,setView,filteredRows,changeApplied,openDetail,byUID,getRecords:()=>records,getUndo:()=>undoAction};})();');
vm.runInContext(script,context);const q=context.window.QA,D=context.window.CAREER_DATA;
// 130 previous dashboard packs, 61 earlier completions and the dated PAST-231 submission.
for(const [view,count] of [['pending',26],['imports',16],['applied',192],['history',239],['review',56],['audit',122]]){
 q.setView(view);assert.equal(q.filteredRows().length,count,view);
 assert.equal((get('results').innerHTML.match(/<article class=/g)||[]).length,count,view+' markup');
}
const fresh=D.imports[0],older=D.completed[0],uid=fresh.uid;
assert(T.appliedLabel(older,{}).includes('date not recorded'));assert(!T.record(older,{}).applied_at);
q.setView('imports');q.changeApplied(uid,true);
assert.equal(q.filteredRows().length,15);assert.equal(q.getRecords()[uid].applied,true);
assert(T.validTime(q.getRecords()[uid].applied_at));assert(T.appliedLabel(fresh,q.getRecords()).includes('Toronto'));
assert.equal(JSON.parse(stored)[uid].applied,true);
q.setView('applied');assert.equal(q.filteredRows().length,193);assert(q.filteredRows().some(j=>j.uid===uid));
q.getUndo()();assert.equal(q.filteredRows().length,192);assert(!q.getRecords()[uid]);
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
q.setView('pending');q.state.cohort='new';assert.equal(q.filteredRows().length,0);q.state.cohort='reopened';assert.equal(q.filteredRows().length,0);q.state.cohort='held';assert.equal(q.filteredRows().length,10);q.state.cohort='import';assert.equal(q.filteredRows().length,16);
q.setView('pending');q.state.query='Amphenol';assert.equal(q.filteredRows().length,1);
const humber=D.imports.find(j=>j.claude_ref==='DS26-310');q.openDetail(humber.uid);assert(get('detail-content').innerHTML.includes('Academic CV'));assert(get('detail-content').innerHTML.includes('Combined application PDF'));assert(!get('detail-content').innerHTML.includes('<form'));
console.log('PASS: six views; saved checkbox state; timestamp and Toronto day conversion; Applied movement; untick; Undo; old dates and records preserved; failed-save rollback; legacy and new backups; source cohorts; search; detail documents. No browser session run.');

const prior=D.jobs[0],held=D.held[0];
assert(T.isApplied(prior,{[prior.uid]:{applied:false}}));
assert(!T.isApplied(held,{[held.uid]:{applied:true,applied_at:"2026-09-12T10:00:00Z"}}));
assert(!T.isApplied(prior,T.withApplied({},prior,false)));
assert(T.isApplied(held,T.withApplied({},held,true)));
assert(!T.record(prior,{}).applied_at);
console.log("PASS: previous-dashboard report overrides older checkbox state once; later ticks and unticks are respected; held jobs stay pending.");
