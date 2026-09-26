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


const old=JSON.parse(require('child_process').execFileSync('git',['show','HEAD:dist/data.js'],{encoding:'utf8',maxBuffer:20*1024*1024}).split('=').slice(1).join('=').replace(/;\s*$/,''));
assert.equal(q.state.view,'newsearch');
assert.equal(D.september26.length,103);
assert.equal(q.filteredRows().length,103);
assert.equal(Number(get('nav-newsearch').textContent),103);
for(const k of ['jobs','history','held','completed','imports','additions','weekend','blue','expansion','audit','claude_audit'])assert.deepEqual(JSON.parse(JSON.stringify(D[k])),old[k],'Prior records changed: '+k);
assert.equal(new Set(D.september26.map(j=>j.uid)).size,103);
const oldUIDs=new Set(Object.values(old).filter(Array.isArray).flat().map(j=>j.uid));
for(const j of D.september26){
 assert(!oldUIDs.has(j.uid));assert(j.new_vacancy);assert(j.initial_stage.startsWith('Prepared'));assert(!T.isApplied(j,{}));
 assert(j.teer===null||[0,1,2,3].includes(j.teer));assert(/^https:\/\//.test(j.url));
 assert(Math.abs(j.priority_score-(j.fit_score*.6+j.career_score*.25+j.practical_score*.15))<=.5);
 for(const k of ['resume_path','letter_path','notes_path','packet_zip_path'])assert(fs.existsSync(path.join(root,j[k])),j.id+' '+k);
}
assert(q.filteredRows().every((j,i,a)=>!i||a[i-1].priority_score>=j.priority_score));
q.state.eligibility='Consider';assert.equal(q.filteredRows().length,7);
q.state.eligibility='Stretch';assert.equal(q.filteredRows().length,52);
q.state.eligibility='Verify first';assert.equal(q.filteredRows().length,44);
q.setView('newsearch');q.state.teer='unknown';assert.equal(q.filteredRows().length,1);assert.equal(q.filteredRows()[0].employer,'Cohere');
q.setView('newsearch');q.state.salary='60000';assert(q.filteredRows().every(j=>j.salary_floor>=60000));assert(!q.filteredRows().some(j=>j.employer==='Clipboard'));
q.setView('newsearch');q.state.query='zzzznotarole';assert.equal(q.filteredRows().length,0);
q.setView('pending');q.state.cohort='september26';assert.equal(q.filteredRows().length,103);
q.setView('checked');assert.equal(q.filteredRows().length,D.expansion.length+103);
q.state.cohort='expansion';assert.equal(q.filteredRows().length,D.expansion.length);
q.setView('newsearch');const fresh=D.september26[0],uid=fresh.uid;
q.changeApplied(uid,true);assert(T.isApplied(fresh,q.getRecords()));assert.equal(q.filteredRows().length,102);q.getUndo()();assert(!T.isApplied(fresh,q.getRecords()));assert.equal(q.filteredRows().length,103);
q.changeApplied(uid,true);const stamp=q.getRecords()[uid].applied_at;q.changeClosed(uid);assert(T.isClosed(fresh,q.getRecords()));assert.equal(q.getRecords()[uid].applied_at,stamp);q.changeClosed(uid);assert(!T.isClosed(fresh,q.getRecords()));
q.changeDone(uid);assert(T.isDone(fresh,q.getRecords()));q.getUndo()();assert(!T.isDone(fresh,q.getRecords()));
const before=JSON.stringify(q.getRecords());failSave=true;q.changeClosed(uid);assert.equal(JSON.stringify(q.getRecords()),before);failSave=false;
q.openDetail(uid);assert(get('detail-content').innerHTML.includes('Commute and attendance'));assert(get('detail-content').innerHTML.includes('part-time')||get('detail-content').innerHTML.includes('Part-time'));assert(get('detail-content').innerHTML.includes('Download pair'));
for(const view of ['newsearch','fifo','resources','fresh','expanded','career','checked','blue','weekend','pending','sept17','imports','applied','closed','done','skipped','history','review','audit']){q.setView(view);assert.equal((get('results').innerHTML.match(/<article class=/g)||[]).length,q.filteredRows().length,view);}
const cohorts=D.september26.filter(j=>j.employer==='Michel\'s Bakery Cafe'&&j.title==='floor manager - retail');assert.equal(cohorts.length,2);assert.notEqual(cohorts[0].requisition,cohorts[1].requisition);assert.notEqual(cohorts[0].location,cohorts[1].location);
assert.equal(D.september26.find(j=>j.employer==='Ultramar Gas Station').salary_floor,65208);
assert.equal(D.september26.find(j=>j.employer==='Lago Italian Bakery').salary_floor,57980);
assert.equal(D.september26.find(j=>j.employer==="Chuck's Roadhouse Bar & Grill").salary_floor,38025);
assert(html.includes('Daniel_Spurr_Applications_2026-09-26.zip'));
console.log(JSON.stringify({result:'PASS',new_leads:103,document_links:412,previous_arrays_unchanged:true,views:19,checks:'new batch; filtering; ranks; pay units; no duplicate IDs; application status and undo; failed-save preservation; markup and all document links'}));
