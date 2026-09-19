const fs=require('fs'),vm=require('vm'),assert=require('assert'),path=require('path');
const root=path.resolve(__dirname,'../dist'),T=require(root+'/pr-tracking.js');
const D=JSON.parse(fs.readFileSync(root+'/pr-data.js','utf8').split('=').slice(1).join('=').replace(/;\s*$/,''));
const old=JSON.parse(fs.readFileSync(__dirname+'/publication_data.json','utf8'));
const oldRows=Object.values(old).filter(Array.isArray).flat();
const normal=s=>String(s||'').toLowerCase().replace(/[^a-z0-9]+/g,' ').trim();
const canon=s=>{try{const u=new URL(s);if(u.hostname.endsWith('linkedin.com')){const id=u.pathname.match(/-(\d+)$/);if(id)return 'linkedin:'+id[1];}return u.origin+u.pathname.replace(/\/$/,'')+(u.hostname.includes('indeed')?'?jk='+u.searchParams.get('jk'):'');}catch{return '';}};
const urls=new Set(),ids=new Set();
for(const j of D.jobs){assert(!ids.has(j.id));ids.add(j.id);assert(!urls.has(canon(j.url)));urls.add(canon(j.url));assert(['Toronto','Markham','Remote'].includes(j.location));assert([0,1,2,3].includes(j.teer));assert(j.noc_status.includes('Provisional'));assert(j.checked==='2026-09-13');assert(j.gap&&j.duties&&j.match);assert(new URL(j.url).protocol==='https:');
 for(const r of oldRows){assert(!(normal(r.employer)===normal(j.employer)&&normal(r.title)===normal(j.title)),'Duplicate employer/title '+j.id);const priorURLs=[r.url,...(r.urls||[])].filter(Boolean);assert(!priorURLs.some(u=>canon(u)===canon(j.url)),'Duplicate advert '+j.id);}}
assert.equal(D.jobs.length,70);assert.equal(D.jobs.filter(j=>j.fit==='Start here').length,14);assert.equal(D.jobs.filter(j=>j.fit==='Experience gap').length,43);
const html=fs.readFileSync(root+'/pr.html','utf8'),nodes=new Map(),allIDs=new Set([...html.matchAll(/\bid="([^"]+)"/g)].map(x=>x[1]));
function node(){return {innerHTML:'',textContent:'',value:'',hidden:false,dataset:{},events:{},classList:{add(){},remove(){},toggle(){}},addEventListener(k,fn){this.events[k]=fn;},setAttribute(){},removeAttribute(){},focus(){},click(){},appendChild(){},remove(){}};}
function get(id){assert(allIDs.has(id),'Missing element '+id);if(!nodes.has(id))nodes.set(id,node());return nodes.get(id);}
let stored='{}',fail=false,writtenKeys=[];
const c={window:{PR_DATA:D,PRTracker:T,CareerRanking:require(root+'/ranking.js'),location:{href:'https://example.com/pr.html',hash:''},addEventListener(){}},document:{getElementById:get,querySelectorAll(){return [];},createElement:node,body:node()},localStorage:{getItem(k){assert.equal(k,T.KEY);return stored;},setItem(k,v){if(fail)throw Error('quota');writtenKeys.push(k);stored=v;}},URL,Intl,Date,Blob,setTimeout(){},clearTimeout(){},console};vm.createContext(c);
let app=fs.readFileSync(root+'/pr-app.js','utf8').replace(/\}\)\(\);\s*$/,'window.QA={state,setView,render,changeApplied,save,safeURL,escape,records:()=>records,undo:()=>undoAction};})();');vm.runInContext(app,c);const q=c.window.QA;

const available=D.jobs.filter(j=>!j.excluded_sales).length;
assert.equal((get('results').innerHTML.match(/class="job-row"/g)||[]).length,70);
q.changeApplied('PR-001',true);assert.equal(get('nav-applied').textContent,1);
get('results').events.click({target:{closest(selector){return selector==='[data-close]'?{dataset:{close:'PR-001'}}:null;}}});
assert.equal(get('nav-applied').textContent,0);assert.equal(get('nav-closed').textContent,1);assert(T.validTime(q.records()['PR-001'].closed_at));
q.setView('closed');assert.equal(T.rows(D.jobs,q.records(),q.state).length,1);assert(get('results').innerHTML.includes('Reopen'));assert(get('results').innerHTML.includes('Toronto time'));
get('results').events.click({target:{closest(selector){return selector==='[data-close]'?{dataset:{close:'PR-001'}}:null;}}});q.setView('pending');assert.equal(T.rows(D.jobs,q.records(),q.state).length,1);
q.undo()();assert.equal(get('nav-closed').textContent,1);q.changeApplied('PR-001',true);assert.equal(get('nav-closed').textContent,0);
const records=q.records(),backup={format:T.FORMAT,version:1,records};assert.deepEqual(T.merge({},backup,ids).records,T.validate(records));
const legacy={format:T.FORMAT,version:1,records:{'PR-002':{applied:true,applied_at:'2026-09-18T12:00:00Z',updated_at:'2026-09-18T12:00:00Z'}}};assert.equal(T.status(T.merge({},legacy,ids).records,'PR-002'),'applied');
q.setView('pending');q.state.salary='60000';assert(T.rows(D.jobs,q.records(),q.state).every(j=>require(root+'/ranking.js').salary(j)>=60000));q.state.salary='';q.state.sort='priority';const rows=T.rows(D.jobs,q.records(),q.state);assert(rows.every((j,i)=>!i||rows[i-1].fit_score>=j.fit_score));
const before=JSON.stringify(q.records());fail=true;q.changeApplied('PR-003',true);assert.equal(JSON.stringify(q.records()),before);fail=false;
console.log('PASS PR: 70 records; separate storage; Closed/Applied/Reopen/Undo; timestamp display; legacy backups; salary/fit filters; failed-save protection.');

q.setView('done');assert.equal(T.rows(D.jobs,q.records(),q.state).length,69);
get('results').events.click({target:{closest(selector){return selector==='[data-done]'?{dataset:{done:'PR-002'}}:null;}}});
q.setView('pending');assert(T.rows(D.jobs,q.records(),q.state).some(j=>j.id==='PR-002'));q.undo()();assert.equal(T.status(q.records(),'PR-002',D.jobs.find(j=>j.id==='PR-002')),'done');
const j=D.jobs[1],unsubmitted={[j.id]:{applied:false,applied_at:null,updated_at:'2026-09-18T12:00:00Z'}};
assert.equal(T.status(T.parse(JSON.stringify(unsubmitted)),j.id,j),'done');
const reopened=T.done(unsubmitted,j.id,false,new Date('2026-09-20T12:00:00Z'));assert.equal(T.status(T.parse(JSON.stringify(reopened)),j.id,j),'pending');
const done=T.done(reopened,j.id,true);assert.equal(T.status(T.merge({}, {format:T.FORMAT,version:1,records:done},ids).records,j.id,j),'done');
console.log('PASS PR Done: all 70 old unresolved records archived; saved Applied/Closed preserved; Reopen and Undo retain effective state; JSON/backup roundtrips.');
