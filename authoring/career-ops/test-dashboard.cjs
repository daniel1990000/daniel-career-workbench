// Focused application-state and markup checks. No browser or visual session.
const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert');
const root=path.resolve(__dirname,'../../dist');
const T=require(path.join(root,'tracking.js'));
const html=fs.readFileSync(path.join(root,'index.html'),'utf8');
for(const name of ['search-october06-data.js','search-october06-overlay.js','search-october10-data.js','search-october10-overlay.js','search-october13-data.js','search-october13-overlay.js','search-october16-data.js','search-october16-overlay.js'])assert(html.includes(`src="${name}"`),name+' must load in the real page');
assert(html.indexOf('search-october06-overlay.js')<html.indexOf('src="availability.js"'));
const ids=new Set([...html.matchAll(/\bid="([^"]+)"/g)].map(x=>x[1]));
const nodes=new Map(),listeners=new Map(),windowListeners=new Map();let stored='{}',prStored='{}',failSave=false;
function node(){return {innerHTML:'',textContent:'',value:'',hidden:false,checked:false,disabled:false,open:false,tagName:'DIV',dataset:{},parentElement:{hidden:false},children:[],classList:{add(){},remove(){},toggle(){}},addEventListener(k,fn){this.events??={};this.events[k]=fn;},appendChild(n){this.children.push(n);},querySelectorAll(){return [];},querySelector(){return null;},contains(){return false;},setAttribute(){},removeAttribute(){},showModal(){this.open=true;},close(){this.open=false;},focus(){}};}
function get(id){assert(ids.has(id)||['close-detail','detail-title'].includes(id),'Missing HTML element '+id);if(!nodes.has(id))nodes.set(id,node());return nodes.get(id);}
const document={getElementById:get,querySelectorAll(){return [];},addEventListener(k,fn){listeners.set(k,fn);},createElement:node,activeElement:node()};
const context={window:{CareerTracker:T,PRTracker:require(root+'/pr-tracking.js'),CareerRanking:require(root+'/ranking.js'),location:{search:'',href:'https://example.com/'},history:{replaceState(_state,_title,url){context.window.location.href=url.href;}},addEventListener(k,fn){windowListeners.set(k,fn);},matchMedia(){return {matches:false};}},document,URL,URLSearchParams,Intl,Date,Blob,console,setTimeout(){},clearTimeout(){},localStorage:{getItem(key){return key===T.KEY?stored:prStored;},setItem(key,value){if(failSave)throw Error('Quota exceeded');assert.equal(key,T.KEY);stored=value;}}};
vm.createContext(context);for(const f of ['data.js','availability-data.js','search-october06-data.js','search-october06-overlay.js','search-october10-data.js','search-october10-overlay.js','search-october13-data.js','search-october13-overlay.js','search-october16-data.js','search-october16-overlay.js','career-ops-data.js','career-ops-overlay.js','availability.js'])vm.runInContext(fs.readFileSync(path.join(root,f),'utf8'),context);
let script=fs.readFileSync(path.join(root,'app.js'),'utf8');
assert(!/<form\b|record-form|formInput|cohort-from|mature-only|name="submitted_date"/.test(html+script));
script=script.replace(/\}\)\(\);\s*$/,'window.QA={state,setView,filteredRows,changeApplied,changeClosed,changeDone,openDetail,byUID,getRecords:()=>records,getUndo:()=>undoAction};})();');
vm.runInContext(script,context);const q=context.window.QA,D=context.window.CAREER_DATA;




assert.equal(q.state.view,'october16');
const all=[...q.byUID.values()];assert.equal(all.length,786+(D.october06||[]).length+(D.october10||[]).length+(D.october13||[]).length+(D.october16||[]).length);
const fresh=all.find(j=>j.packet&&!T.isApplied(j,{})&&!T.isDone(j,{})&&!T.isClosed(j,{}));
assert(fresh);
const before=JSON.stringify(q.getRecords());
q.changeApplied(fresh.uid,true);assert(T.isApplied(fresh,q.getRecords()));
q.setView('applied');assert(q.filteredRows().some(j=>j.uid===fresh.uid));
q.getUndo()();assert(!T.isApplied(fresh,q.getRecords()));
q.changeClosed(fresh.uid);assert(T.isClosed(fresh,q.getRecords()));q.getUndo()();
q.changeDone(fresh.uid);assert(T.isDone(fresh,q.getRecords()));q.getUndo()();
for(const v of ['career16','income16','october16','october13','october10','october06','live','uncertain','availability','applied','closed','done','pending','audit']){q.setView(v);assert.equal((get('results').innerHTML.match(/<article class=/g)||[]).length,q.filteredRows().length,v);}
q.setView('october06');assert.equal(q.filteredRows().length,D.october06.filter(j=>j.vacancy_audit?.state!=='expired').length);assert.equal(q.filteredRows()[0].action_rank,Math.min(...D.october06.filter(j=>j.vacancy_audit?.state!=='expired').map(j=>j.action_rank)));
assert(get('results').innerHTML.includes('employer form')||get('results').innerHTML.includes('Unable to verify'));
assert(get('results').innerHTML.includes('Check first:'));
for(const j of D.october06){assert(!T.isApplied(j,{}));assert(!T.isDone(j,{}));assert(j.vacancy_audit);}
q.setView('october10');assert.equal(q.filteredRows().length,D.october10.filter(j=>j.vacancy_audit?.state!=='expired').length);assert(get('results').innerHTML.includes('Check first:'));for(const j of D.october10){assert(!T.isApplied(j,{}));assert(!T.isDone(j,{}));assert(j.vacancy_audit);if(j.packet){assert(fs.existsSync(path.join(root,j.resume_path)));assert(fs.existsSync(path.join(root,j.letter_path)));}}
const duplicate=all.find(j=>j.duplicate_records?.length);assert(duplicate);q.openDetail(duplicate.uid);assert(get('detail-content').innerHTML.includes('Duplicate record detected'));
const api=all.find(j=>j.api_check?.result==='uncertain');assert(api);q.openDetail(api.uid);assert(get('detail-content').innerHTML.includes('inconclusive'));
console.log('PASS: existing dashboard renders; Applied/Closed/Done and Undo work; vacancy views and duplicate/inconclusive notes work.');

q.setView('income16');assert.equal(q.filteredRows().length,D.october16.filter(j=>j.route==='income').length);assert(get('results').innerHTML.includes('Optional income'));assert(get('results').innerHTML.includes('data-pair-zip'));const incomeRole=q.filteredRows().find(j=>j.wage_conflict);q.openDetail(incomeRole.uid);assert(get('detail-content').innerHTML.includes('current general minimum'));q.setView('career16');assert.equal(q.filteredRows().length,19);
