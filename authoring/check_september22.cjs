// Focused application-state and markup checks. No browser or visual session.
const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert');
const root=path.resolve(__dirname,'../dist');
const T=require(path.join(root,'tracking.js'));
const html=fs.readFileSync(path.join(root,'index.html'),'utf8');
const ids=new Set([...html.matchAll(/\bid="([^"]+)"/g)].map(x=>x[1]));
const nodes=new Map(),listeners=new Map(),windowListeners=new Map();let stored='{}',prStored='{}',failSave=false;
function node(){return {innerHTML:'',textContent:'',value:'',hidden:false,checked:false,disabled:false,open:false,tagName:'DIV',dataset:{},parentElement:{hidden:false},children:[],classList:{add(){},remove(){},toggle(){}},addEventListener(k,fn){this.events??={};this.events[k]=fn;},appendChild(n){this.children.push(n);},querySelectorAll(){return [];},querySelector(){return null;},contains(){return false;},setAttribute(){},removeAttribute(){},showModal(){this.open=true;},close(){this.open=false;},focus(){}};}
function get(id){assert(ids.has(id)||['close-detail','detail-title'].includes(id),'Missing HTML element '+id);if(!nodes.has(id))nodes.set(id,node());return nodes.get(id);}
const document={getElementById:get,querySelectorAll(){return [];},addEventListener(k,fn){listeners.set(k,fn);},createElement:node,activeElement:node()};
const context={window:{CareerTracker:T,PRTracker:require(root+'/pr-tracking.js'),CareerRanking:require(root+'/ranking.js'),location:{search:'',href:'https://example.com/'},history:{replaceState(_state,_title,url){context.window.location.href=url.href;}},addEventListener(k,fn){windowListeners.set(k,fn);},matchMedia(){return {matches:false};}},document,URL,URLSearchParams,Intl,Date,Blob,console,setTimeout(){},clearTimeout(){},localStorage:{getItem(key){return key===T.KEY?stored:prStored;},setItem(key,value){if(failSave)throw Error('Quota exceeded');assert.equal(key,T.KEY);stored=value;}}};
vm.createContext(context);vm.runInContext(fs.readFileSync(path.join(root,'data.js'),'utf8'),context);
let script=fs.readFileSync(path.join(root,'app.js'),'utf8');
assert(!/<form\b|record-form|formInput|cohort-from|mature-only|name="submitted_date"/.test(html+script));
script=script.replace(/\}\)\(\);\s*$/,'window.QA={state,setView,filteredRows,changeApplied,changeClosed,changeDone,openDetail,byUID,getRecords:()=>records,getUndo:()=>undoAction};})();');
vm.runInContext(script,context);const q=context.window.QA,D=context.window.CAREER_DATA;


const old=JSON.parse(require('child_process').execFileSync('git',['show','HEAD:dist/data.js'],{encoding:'utf8',maxBuffer:10*1024*1024}).split('=').slice(1).join('=').replace(/;\s*$/,''));
assert.equal(q.state.view,'expanded');assert(D.expansion.length>=200);assert.equal(new Set(D.expansion.map(j=>j.uid)).size,D.expansion.length);
const all=[...q.byUID.values()];
for(const k of ['jobs','history','held','completed','imports','additions','weekend','blue'])assert.deepEqual(JSON.parse(JSON.stringify(D[k])),old[k],'Changed prior group '+k);
assert.deepEqual(JSON.parse(JSON.stringify(D.audit.slice(0,old.audit.length))),old.audit);
for(const j of D.expansion){assert(j.teer===null||[0,1,2,3].includes(j.teer));assert(/^https:\/\//.test(j.url));assert(j.priority_score===Math.round(j.fit_score*.6+j.career_score*.25+j.practical_score*.15));if(j.packet)for(const k of ['resume_path','letter_path'])assert(fs.existsSync(path.join(root,j[k])),j.employer+' missing '+k);if(j.document_version==='22 September 2026')for(const k of ['notes_path','packet_zip_path'])assert(fs.existsSync(path.join(root,j[k])),j.employer+' missing '+k);}
assert(q.filteredRows().every((j,i,a)=>!i||a[i-1].priority_score>=j.priority_score));
q.state.teer='3';assert(q.filteredRows().every(j=>j.teer===3));q.state.teer='';q.state.eligibility='Consider';assert(q.filteredRows().every(j=>j.eligibility==='Consider'));q.state.eligibility='new';assert(q.filteredRows().every(j=>j.new_vacancy));q.state.eligibility='';q.state.sort='fit';assert(q.filteredRows().every((j,i,a)=>!i||a[i-1].fit_score>=j.fit_score));
q.state.query='zzzzthisjobdoesnotexist';assert.equal(q.filteredRows().length,0);q.setView('checked');assert.equal(q.filteredRows().length,D.expansion.length);
const fresh=D.expansion.find(j=>j.new_vacancy&&j.packet),uid=fresh.uid;
q.changeApplied(uid,true);assert(T.isApplied(fresh,q.getRecords()));q.getUndo()();assert(!T.isApplied(fresh,q.getRecords()));
q.changeApplied(uid,true);const stamp=q.getRecords()[uid].applied_at;q.changeClosed(uid);assert(T.isClosed(fresh,q.getRecords()));assert.equal(q.getRecords()[uid].applied_at,stamp);q.changeClosed(uid);assert(!T.isClosed(fresh,q.getRecords()));assert(!T.isApplied(fresh,q.getRecords()));
q.changeDone(uid);assert(T.isDone(fresh,q.getRecords()));q.getUndo()();assert(!T.isDone(fresh,q.getRecords()));
const before=JSON.stringify(q.getRecords());failSave=true;q.changeClosed(uid);assert.equal(JSON.stringify(q.getRecords()),before);failSave=false;
q.openDetail(uid);assert(get('detail-content').innerHTML.includes('Application priority'));assert(get('detail-content').innerHTML.includes('TEER assessment'));assert(get('detail-content').innerHTML.includes('Download pair'));
for(const view of ['fifo','resources','fresh','expanded','career','checked','blue','weekend','pending','sept17','imports','applied','closed','done','skipped','history','review','audit']){q.setView(view);assert.equal((get('results').innerHTML.match(/<article class=/g)||[]).length,q.filteredRows().length);if(view==='resources'){assert(q.filteredRows().some(j=>j.employer==='SGS'));assert.equal(Number(get('nav-resources').textContent),q.filteredRows().length);}if(view==='blue')assert.equal(Number(get('nav-blue').textContent),q.filteredRows().length);if(view==='fresh'){assert.equal(q.filteredRows().length,36);assert(q.filteredRows().every(j=>['wave2','wave3','resources','fifo'].includes(j.raw_research._sector)));}}
q.setView('fifo');assert.equal(q.filteredRows().length,2);assert(q.filteredRows().every(j=>j.transport.category==='ontario'&&j.teer===null));assert.equal(Number(get('nav-fifo').textContent),2);q.openDetail(q.filteredRows()[0].uid);assert(get('detail-content').innerHTML.includes('Journey from Markham'));assert(get('detail-content').innerHTML.includes('Costs still yours or unresolved'));
const blocked=D.expansion.filter(j=>j.access_blocked);assert.equal(blocked.length,6);for(const view of ['expanded','resources','pending','fresh']){q.setView(view);assert(q.filteredRows().every(j=>!j.access_blocked));}q.setView('checked');assert(blocked.every(j=>q.filteredRows().some(r=>r.uid===j.uid)));
const oldRows=new Map(old.expansion.map(j=>[j.uid,j]));for(const j of D.expansion){const prev=oldRows.get(j.uid);if(prev){assert.equal(j.id,prev.id);for(const key of ['resume_path','letter_path','initial_stage','done_marked_at','applied_at'])assert.equal(j[key],prev[key],'preserve '+j.id+' '+key);}}
const pr=JSON.parse(fs.readFileSync(root+'/pr-data.js','utf8').split('=').slice(1).join('=').replace(/;\s*$/,''));
const aliases=D.expansion.filter(j=>j.legacy_pr_id);assert.equal(new Set(aliases.map(j=>j.legacy_pr_id)).size,aliases.length,'PR role aliased more than once');
for(const j of aliases)assert(pr.jobs.find(x=>x.id===j.legacy_pr_id&&x.career_uid===j.uid));
const linked=D.expansion.find(j=>j.legacy_pr_id),now='2026-09-22T15:00:00.000Z';assert(linked);prStored=JSON.stringify({[linked.legacy_pr_id]:{applied:true,status:'applied',applied_at:now,closed_at:null,updated_at:now}});windowListeners.get('storage')({key:context.window.PRTracker.KEY,newValue:prStored});assert(T.isApplied(linked,q.getRecords()),'PR status mirrored to main');q.changeClosed(linked.uid);assert(T.isClosed(linked,q.getRecords()));q.getUndo()();assert(T.isApplied(linked,q.getRecords()),'Undo restores PR effective status');windowListeners.get('storage')({key:context.window.PRTracker.KEY,newValue:prStored});assert(T.isApplied(linked,q.getRecords()),'stale other-key event cannot undo later status');
console.log(JSON.stringify({result:'PASS',reviewed:D.expansion.length,new:D.meta.expansion_new,old_groups_unchanged:true,views:18,checks:'rank and TEER filters; fresh leads; links; status changes and Undo; failed-save protection; PR identities; counts'}));
