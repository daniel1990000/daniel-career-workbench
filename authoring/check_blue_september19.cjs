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


const old=JSON.parse(require('child_process').execFileSync('git',['show','HEAD:dist/data.js'],{encoding:'utf8',maxBuffer:8*1024*1024}).split('=').slice(1).join('=').replace(/;\s*$/,''));
for(const k of Object.keys(old)){if(k!=='meta')assert.deepEqual(D[k],old[k],'Existing data changed '+k);}
assert.equal(D.meta.pair_count,226);assert.equal(D.blue.length,7);
q.setView('pending');assert.equal(q.filteredRows().length,65);
q.setView('blue');assert.equal(q.filteredRows().length,7);assert.equal(q.filteredRows()[0].id,'221');
assert.equal(get('nav-blue').textContent,7);assert.equal(get('nav-weekend').textContent,58);
q.state.sort='salary';assert.equal(q.filteredRows()[0].employer,'DECIEM');q.state.salary='40000';assert.equal(q.filteredRows().length,1);
q.setView('blue');const fresh=D.blue[0],uid=fresh.uid;
q.openDetail(uid);assert(get('detail-content').innerHTML.includes(fresh.alternate_url));assert(get('detail-content').innerHTML.includes('Official occupation'));
q.changeApplied(uid,true);assert.equal(q.filteredRows().length,6);assert(T.validTime(q.getRecords()[uid].applied_at));
const stamp=q.getRecords()[uid].applied_at;q.changeClosed(uid);assert(!T.isApplied(fresh,q.getRecords()));assert(T.isClosed(fresh,q.getRecords()));assert.equal(q.getRecords()[uid].applied_at,stamp);
q.changeClosed(uid);assert.equal(q.filteredRows().length,7);q.changeDone(uid);assert.equal(q.filteredRows().length,6);q.getUndo()();assert.equal(q.filteredRows().length,7);
const before=JSON.stringify(q.getRecords());failSave=true;q.changeApplied(uid,true);assert.equal(JSON.stringify(q.getRecords()),before);failSave=false;
assert.deepEqual(T.mergeBackup({}, {format:'daniel-career-tracker',version:2,records:q.getRecords()},new Set(q.byUID.keys())).records,q.getRecords());
for(const j of D.blue){assert(j.packet);for(const k of ['resume_path','letter_path','notes_path','packet_zip_path'])assert(fs.existsSync(path.join(root,j[k])));}
assert.equal(q.byUID.size,447);
for(const view of ['blue','weekend','pending','sept17','imports','applied','closed','done','skipped','history','review','audit']){q.setView(view);assert.equal((get('results').innerHTML.match(/<article class=/g)||[]).length,q.filteredRows().length);}
console.log('PASS: 7 blue roles + 58 weekend = 65 pending; 226 numbered pairs; all previous data preserved; new status timestamps/undo/backup/failed-save checks; salary sorting; all views and document links.');
