// Focused application-state and markup checks. No browser or visual session.
const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert');
const root=path.resolve(__dirname,'../../dist');
const T=require(path.join(root,'tracking.js'));
const html=fs.readFileSync(path.join(root,'index.html'),'utf8');
assert(html.includes('src="browse-index.js"'),'The main page must use its generated compact index');
assert(!html.includes('src="data.js"'),'Historical data must not load at startup');
const ids=new Set([...html.matchAll(/\bid="([^"]+)"/g)].map(x=>x[1]));
const nodes=new Map(),listeners=new Map(),windowListeners=new Map();let stored='{}',prStored='{}',failSave=false;
function node(){return {innerHTML:'',textContent:'',value:'',hidden:false,checked:false,disabled:false,open:false,tagName:'DIV',dataset:{},parentElement:{hidden:false},children:[],classList:{add(){},remove(){},toggle(){}},addEventListener(k,fn){this.events??={};this.events[k]=fn;},appendChild(n){this.children.push(n);},querySelectorAll(){return [];},querySelector(){return null;},contains(){return false;},setAttribute(){},removeAttribute(){},showModal(){this.open=true;},close(){this.open=false;},focus(){}};}
function get(id){if(id.startsWith('nav-')&&!ids.has(id))return null;assert(ids.has(id)||['close-detail','detail-title'].includes(id),'Missing HTML element '+id);if(!nodes.has(id))nodes.set(id,node());return nodes.get(id);}
const document={getElementById:get,querySelectorAll(){return [];},addEventListener(k,fn){listeners.set(k,fn);},createElement:node,activeElement:node()};
class HistoricalDate extends Date{constructor(...args){super(...(args.length?args:['2026-10-18T12:00:00Z']));}static now(){return Date.parse('2026-10-18T12:00:00Z');}}
const context={window:{CareerTracker:T,PRTracker:require(root+'/pr-tracking.js'),CareerRanking:require(root+'/ranking.js'),location:{search:'',href:'https://example.com/'},history:{replaceState(_state,_title,url){context.window.location.href=url.href;}},addEventListener(k,fn){windowListeners.set(k,fn);},matchMedia(){return {matches:false};}},document,URL,URLSearchParams,Intl,Date:HistoricalDate,Blob,console,setTimeout(){},clearTimeout(){},localStorage:{getItem(key){return key===T.KEY?stored:prStored;},setItem(key,value){if(failSave)throw Error('Quota exceeded');assert.equal(key,T.KEY);stored=value;}}};
vm.createContext(context);for(const f of ['data.js','availability-data.js','search-october06-data.js','search-october06-overlay.js','search-october10-data.js','search-october10-overlay.js','search-october13-data.js','search-october13-overlay.js','search-october16-data.js','search-october16-overlay.js','search-october17-data.js','search-october17-overlay.js','career-ops-data.js','career-ops-overlay.js','availability.js','career-scope-data.js','search-october17-overlay.js','ranked-jobs-data.js','to-apply-matches.js','to-apply-core.js','priority-scores-data.js','priority-score-core.js'])vm.runInContext(fs.readFileSync(path.join(root,f),'utf8'),context);
let script=fs.readFileSync(path.join(root,'app.js'),'utf8');
assert(!/<form\b|record-form|formInput|cohort-from|mature-only|name="submitted_date"/.test(html+script));
script=script.replace(/\}\)\(\);\s*$/,'window.QA={state,setView,filteredRows,changeApplied,changeClosed,changeDone,openDetail,byUID,getRecords:()=>records,getUndo:()=>undoAction};})();');
vm.runInContext(script,context);const q=context.window.QA,D=context.window.CAREER_DATA;




assert.equal(q.state.view,'today');
q.setView('pending');
assert(get('results').innerHTML.includes('class="priority-score"'),'Each saved lead displays its score');
const backlog=q.filteredRows();assert(backlog.length>1000,'Saved leads include research and lower-fit roles');
q.state.view='recommended';const actionable=q.filteredRows();assert(actionable.length>0&&actionable.length<backlog.length,'Recommended is a separate smaller shortlist');assert(actionable.every(j=>!context.window.CareerJobList.queueReason(j)),'Recommended respects practical preferences');
q.state.view='allleads';assert(q.filteredRows().length>1000,'All saved leads remain accessible');q.state.view='pending';
const all=[...q.byUID.values()];assert.equal(all.length,786+(D.october06||[]).length+(D.october10||[]).length+(D.october13||[]).length+(D.october16||[]).length+(D.october17||[]).length+(D.reviewed||[]).length);
const fresh=all.find(j=>j.packet&&!T.isApplied(j,{})&&!T.isDone(j,{})&&!T.isClosed(j,{}));
assert(fresh);
const before=JSON.stringify(q.getRecords());
q.changeApplied(fresh.uid,true);assert(T.isApplied(fresh,q.getRecords()));
q.setView('applied');assert(q.filteredRows().some(j=>j.uid===fresh.uid));
q.setView('pending');assert(!q.filteredRows().some(j=>j.uid===fresh.uid),'Applied role stays out of All pending');q.setView('recommended');assert(!q.filteredRows().some(j=>j.uid===fresh.uid),'Applied role stays out of Recommended');
q.getUndo()();assert(!T.isApplied(fresh,q.getRecords()));
q.changeClosed(fresh.uid);assert(T.isClosed(fresh,q.getRecords()));q.getUndo()();
q.changeDone(fresh.uid);assert(T.isDone(fresh,q.getRecords()));q.getUndo()();
for(const v of ['october17','skilled','scopehold','scopearchive','career16','income16','october16','october13','october10','october06','live','uncertain','availability','applied','closed','done','pending','recommended','audit']){q.setView(v);assert.equal((get('results').innerHTML.match(/<article class=/g)||[]).length,Math.min(40,q.filteredRows().length),v);}
q.setView('october06');assert.equal(q.filteredRows().length,0,'Unreviewed earlier batch is outside the active scope');q.setView('skilled');
assert(get('results').innerHTML.includes('Duty review:'));
assert(get('results').innerHTML.includes('Check first:'));
for(const j of D.october06){assert(!T.isApplied(j,{}));assert(!T.isDone(j,{}));assert(j.vacancy_audit);}
q.setView('october10');assert.equal(q.filteredRows().length,0,'Earlier NOC-unknown roles need a scope review');for(const j of D.october10){assert(!T.isApplied(j,{}));assert(!T.isDone(j,{}));assert(j.vacancy_audit);if(j.packet){assert(fs.existsSync(path.join(root,j.resume_path)));assert(fs.existsSync(path.join(root,j.letter_path)));}}
const duplicate=all.find(j=>j.duplicate_records?.length);assert(duplicate);q.openDetail(duplicate.uid);assert(get('detail-content').innerHTML.includes('Duplicate record detected'));
const api=all.find(j=>j.api_check?.result==='uncertain');assert(api);q.openDetail(api.uid);assert(get('detail-content').innerHTML.includes('inconclusive'));
console.log('PASS: existing dashboard renders; Applied/Closed/Done and Undo work; vacancy views and duplicate/inconclusive notes work.');

q.setView('income16');assert.equal(q.filteredRows().length,0,'Income search is excluded even through an old view URL');
q.setView('skilled');const scope=context.window.CAREER_SCOPE;
assert(q.filteredRows().length>0);assert(q.filteredRows().every(j=>scope.active_uids.includes(j.uid)&&Number.isInteger(j.teer)&&j.teer>=0&&j.teer<=3));
assert(q.filteredRows().every(j=>j.route!=='income'&&!/Clipboard|Felix/.test(j.employer)),'Generic support must not be relabelled as skilled work');
assert(q.filteredRows().every(j=>!context.window.VacancyAudit.expired(j)),'Current expired listings stay out of the skilled shortlist');assert(get('results').innerHTML.includes('Career rank'));
q.setView('scopehold');assert(q.filteredRows().some(j=>j.id==='O16-003'));assert(q.filteredRows().every(j=>scope.hold_uids.includes(j.uid)));
q.setView('scopearchive');assert(q.filteredRows().some(j=>j.route==='income'));assert(q.filteredRows().some(j=>j.id==='O16-004'));
q.setView('career16');assert(q.filteredRows().every(j=>scope.active_uids.includes(j.uid)));
assert(html.includes('Daniel_Spurr_Career_TEER_2026-10-16.zip'));assert(!html.includes('data-view="income16"'));
console.log('PASS: current homepage, full saved leads, separate provisional TEER 0–3 gate, separate holds/archive, superseded income view blocked, new career download and all history controls preserved.');

// New employer-direct cohort remains visible without claiming a NOC classification.
q.setView('october17');
const openOctober17=D.october17.filter(j=>!context.window.VacancyAudit.expired(j));
assert.equal(q.filteredRows().length,openOctober17.length);
assert.equal(D.october17.length,10);
assert(get('results').innerHTML.includes('Lower-priority adjacent stretch'));
q.state.query='IntuitionLabs';assert.equal(q.filteredRows().length,1);q.state.query='';
assert(q.filteredRows().every(j=>!Number.isInteger(j.teer)&&scope.hold_uids.includes(j.uid)));
q.state.query='WSP';assert.equal(q.filteredRows().length,openOctober17.filter(j=>/WSP/.test(j.employer)).length);q.state.query='';
q.state.teer='unknown';assert.equal(q.filteredRows().length,openOctober17.length);q.state.teer='1';assert.equal(q.filteredRows().length,0);q.state.teer='';
for(const j of D.october17){q.openDetail(j.uid);const detail=get('detail-content').innerHTML;assert(detail.includes(j.resume_path)&&detail.includes(j.letter_path)&&detail.includes(j.resume_docx_path)&&detail.includes(j.letter_docx_path));assert(detail.includes('Evidence review'));assert(!detail.includes('0/100'));}
const newJob=openOctober17.find(j=>j.uid==='54699580952398837fec')||openOctober17[0],oldRecords=JSON.stringify(q.getRecords());
q.changeApplied(newJob.uid,true);assert.equal(q.filteredRows().length,openOctober17.length-1);assert(T.isApplied(newJob,q.getRecords()));
const saved=T.parseRecords(stored);assert(T.isApplied(newJob,saved));
for(const[uid,record]of Object.entries(JSON.parse(oldRecords)))assert.deepEqual(saved[uid],record,'Existing status changed when applying new role');
q.getUndo()();assert.equal(q.filteredRows().length,openOctober17.length);
q.changeClosed(newJob.uid);assert.equal(q.filteredRows().length,openOctober17.length-1);q.getUndo()();
q.changeDone(newJob.uid);assert.equal(q.filteredRows().length,openOctober17.length-1);q.getUndo()();
q.setView('skilled');assert(!q.filteredRows().some(j=>j.kind==='october17'),'Unclassified roles must not inflate TEER 0–3 shortlist');
q.setView('scopehold');assert(openOctober17.every(j=>q.filteredRows().some(x=>x.uid===j.uid)));
console.log('PASS: all ten direct-employer pairs render, both selected WSP stretches remain visible, DOCX links and details work, unclassified filters and saved application outcomes are preserved.');
