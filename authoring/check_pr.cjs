const fs=require('fs'),vm=require('vm'),assert=require('assert'),path=require('path');
const root=path.resolve(__dirname,'../dist'),T=require(root+'/pr-tracking.js');
const D=JSON.parse(fs.readFileSync(__dirname+'/pr_research.json','utf8'));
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
const c={window:{PR_DATA:D,PRTracker:T,location:{href:'https://example.com/pr.html',hash:''},addEventListener(){}},document:{getElementById:get,querySelectorAll(){return [];},createElement:node,body:node()},localStorage:{getItem(k){assert.equal(k,T.KEY);return stored;},setItem(k,v){if(fail)throw Error('quota');writtenKeys.push(k);stored=v;}},URL,Intl,Date,Blob,setTimeout(){},clearTimeout(){},console};vm.createContext(c);
let app=fs.readFileSync(root+'/pr-app.js','utf8').replace(/\}\)\(\);\s*$/,'window.QA={state,setView,render,changeApplied,save,safeURL,escape,records:()=>records,undo:()=>undoAction};})();');vm.runInContext(app,c);const q=c.window.QA;
assert.equal((get('results').innerHTML.match(/class="job-row"/g)||[]).length,70);
q.changeApplied('PR-001',true);assert.equal(get('nav-pending').textContent,69);assert.equal(get('nav-applied').textContent,1);assert(T.validTime(q.records()['PR-001'].applied_at));
q.setView('applied');assert(get('results').innerHTML.includes('PR-001'));assert(get('results').innerHTML.includes('Toronto time'));assert.equal(T.rows(D.jobs,q.records(),q.state).length,1);
q.undo()();assert.equal(get('nav-applied').textContent,0);q.setView('pending');assert.equal(T.rows(D.jobs,q.records(),q.state).length,70);
q.changeApplied('PR-002',true);const time=q.records()['PR-002'].applied_at;q.changeApplied('PR-002',true);assert.equal(q.records()['PR-002'].applied_at,time);
q.changeApplied('PR-002',false);assert.equal(get('nav-pending').textContent,70);
const before=JSON.stringify(q.records());fail=true;q.changeApplied('PR-003',true);assert.equal(JSON.stringify(q.records()),before);assert(!get('storage-warning').hidden);fail=false;
q.state.fit='Start here';q.render();assert.equal(T.rows(D.jobs,q.records(),q.state).length,14);q.setView('pending');q.state.location='Markham';assert.equal(T.rows(D.jobs,q.records(),q.state).length,D.jobs.filter(j=>j.location==='Markham').length);
q.setView('pending');q.state.query='Kroll';assert.equal(T.rows(D.jobs,q.records(),q.state).length,3);
q.setView('routes');assert(!get('route-guide').hidden);assert(get('job-tools').hidden);q.setView('screening');assert.equal((get('results').innerHTML.match(/class="audit-row"/g)||[]).length,D.review.length);
assert.equal(q.safeURL('javascript:alert(1)'),'#');assert(!q.escape('<img onerror="bad">').includes('<'));
const changed=T.change({},'PR-001',true,new Date('2026-09-14T01:30:00Z'));assert(T.label(changed['PR-001']).includes('Sep 13'));assert(T.label(changed['PR-001']).includes('9:30'));
const backup={format:T.FORMAT,version:1,records:changed};assert.deepEqual(T.merge({},backup,ids).records,changed);assert.equal(T.merge(changed,backup,ids).count,0);assert.throws(()=>T.merge({}, {format:'daniel-career-tracker',version:1,records:{}},ids));assert.throws(()=>T.parse('{bad'));assert.throws(()=>T.parse('{"PR-001":{"applied":true,"updated_at":"bad"}}'));
assert(writtenKeys.every(k=>k===T.KEY));assert.notEqual(T.KEY,require(root+'/tracking.js').KEY);
for(const file of ['index.html','pr.html']){const s=fs.readFileSync(root+'/'+file,'utf8');assert(s.includes('href="pr.html"'));assert(s.includes('href="index.html"'));}
for(const m of html.matchAll(/(?:src|href)="([^"#]+)"/g)){if(!/^(https?:)/.test(m[1]))assert(fs.existsSync(root+'/'+m[1]),'Missing asset '+m[1]);}
console.log('PASS: 70 unique adverts; location and TEER screening; separate storage; checkbox timestamps; Applied and undo; filters; backups; error rollback; escaped markup; assets and dashboard links. Static and logic checks only.');

const previous=JSON.parse(require('child_process').execFileSync('git',['show','HEAD:authoring/pr_research.json'],{cwd:__dirname,encoding:'utf8'}));assert.deepEqual(D.jobs.slice(0,20),previous.jobs.slice(0,20));
const restored=T.merge({},backup,ids).records;assert.equal(T.rows(D.jobs,restored,{view:'pending'}).length,69);assert(D.jobs.slice(20).every(j=>!restored[j.id]?.applied));const latest=T.change(restored,'PR-070',true);assert.equal(T.rows(D.jobs,latest,{view:'applied'}).length,2);assert.equal(T.rows(D.jobs,{}, {view:'pending'})[0].fit,'Start here');assert.equal(get('nav-routes').textContent,13);assert(get('download-all').textContent.includes('70'));console.log('PASS: original 20 records preserved; old backups retain ticks; 50 appended records remain pending; new record ticks; dynamic totals and priority ordering.');
