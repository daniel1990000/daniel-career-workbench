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
for(const [k,v] of Object.entries(old))if(Array.isArray(v))assert.deepEqual(JSON.parse(JSON.stringify(D[k])),v,'Changed old group '+k);
assert.equal(q.state.view,'remotecec');assert.equal(q.filteredRows().length,3);assert(q.filteredRows().every(j=>[0,1,2,3].includes(j.teer)&&!j.cec_hold));
assert.equal(get('nav-remotecec').textContent,3);assert.equal(get('nav-remoteverify').textContent,2);
const originalUIDs=new Set(Object.values(old).filter(Array.isArray).flat().map(j=>j.uid).filter(Boolean));
for(const j of D.october05){assert(!originalUIDs.has(j.uid));assert(!j.packet);assert(j.cec_note&&j.gap&&j.source_status);assert(j.priority_score===Math.round(j.fit_score*.6+j.career_score*.25+j.practical_score*.15));q.openDetail(j.uid);assert(get('detail-content').innerHTML.includes('CEC employment checks'));assert(!get('detail-content').innerHTML.includes('Open resume'));}
q.setView('remoteverify');assert.equal(q.filteredRows().length,2);assert(q.filteredRows().every(j=>j.cec_hold&&j.teer===null));
q.setView('pending');assert(D.october05.filter(j=>!j.cec_hold).every(j=>q.filteredRows().some(x=>x.uid===j.uid)));assert(!q.filteredRows().some(j=>j.cec_hold));
q.setView('remotecec');q.state.teer='3';assert.equal(q.filteredRows().length,1);q.state.teer='';q.state.salary='60000';assert.equal(q.filteredRows().length,1);q.state.salary='';
const fresh=D.october05[0];q.changeApplied(fresh.uid,true);assert.equal(q.filteredRows().length,2);assert(T.isApplied(fresh,q.getRecords()));q.getUndo()();assert.equal(q.filteredRows().length,3);
q.changeClosed(fresh.uid);assert.equal(q.filteredRows().length,2);q.getUndo()();assert.equal(q.filteredRows().length,3);
for(const view of ['remotecec','remoteverify','newsearch','fifo','resources','fresh','expanded','career','checked','blue','weekend','pending','sept17','imports','applied','closed','done','skipped','history','review','audit']){q.setView(view);assert.equal((get('results').innerHTML.match(/<article class=/g)||[]).length,q.filteredRows().length);}
assert.equal(D.october05_audit.length,11);console.log('PASS: 5 leads; 3 provisional skilled, 2 holds; 11 screening decisions; all old arrays unchanged; filters, details, counts, Applied/Closed and Undo work.');
