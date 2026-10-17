const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const root=path.resolve(__dirname,'../..'),P=require('../../dist/preparation-core.js'),W=require('../../dist/workbench-core.js'),T=require('../../dist/tracking.js'),PR=require('../../dist/pr-tracking.js');
test('actual preparation page exports, imports exact results, rejects stale updates and restores complete backups without changing outcomes',async()=>{
 const html=fs.readFileSync(root+'/dist/prepare.html','utf8'),ids=new Set([...html.matchAll(/\bid="([^"]+)"/g)].map(m=>m[1])),nodes=new Map(),blobs=[],events={},writes=[];
 const make=()=>({innerHTML:'',textContent:'',hidden:false,disabled:false,value:'',files:[],events:{},addEventListener(k,fn){this.events[k]=fn;},click(){},appendChild(){},remove(){}});
 const get=id=>{assert(ids.has(id),'Missing element '+id);if(!nodes.has(id))nodes.set(id,make());return nodes.get(id);};
 const job={uid:'aaaaaaaaaaaaaaaaaaaa',title:'<img src=x onerror=bad()>',employer:'Fixture',url:'javascript:alert(1)',checked:W.today(),packet:true,resume_path:'r.pdf',letter_path:'c.pdf'},app={[job.uid]:{stage:'Submitted',submitted_date:'2026-10-01',notes:'PRIVATE NOTE',updated_at:'2026-10-01T12:00:00Z'}};
 const memory=new Map([[T.KEY,JSON.stringify(app)]]),storage={getItem:key=>memory.get(key)??null,setItem(key,value){writes.push(key);memory.set(key,value);},removeItem:key=>memory.delete(key)};
 const document={getElementById:get,body:make(),createElement:make,querySelectorAll(){return [];}};
 const window={CareerPreparation:P,CareerWorkbench:W,CareerTracker:T,PRTracker:PR,CAREER_DATA:{jobs:[job]},CAREER_SCOPE:{active_uids:[job.uid],hold_uids:[],annotations:{}},addEventListener(k,fn){events[k]=fn;}};
 class StubURL extends URL{static createObjectURL(blob){blobs.push(blob);return 'blob:test';}static revokeObjectURL(){}}
 vm.runInNewContext(fs.readFileSync(root+'/dist/preparation-ui.js','utf8'),{window,document,localStorage:storage,URL:StubURL,URLSearchParams,Blob,location:{search:'?uid='+job.uid},history:{replaceState(){}},setTimeout(){},console});
 assert.equal(get('prep-error').hidden,true);assert(get('prep-role').innerHTML.includes('&lt;img'));assert(!get('prep-vacancy').innerHTML.includes('javascript:'));
 await get('prep-request').events.click();const packet=JSON.parse(await blobs.at(-1).text());assert.equal(packet.uid,job.uid);assert.equal(packet.history.record.stage,'Submitted');assert(!JSON.stringify(packet).includes('PRIVATE NOTE'));
 const result={schema:1,kind:'daniel-career-preparation-result',requestId:packet.requestId,requestHash:packet.requestHash,uid:job.uid,baseRevision:0,preparation:{...packet.preparation,revision:1,nextAction:'Resolve original evidence.'}};
 const file={size:1000,text:async()=>JSON.stringify(result)};await get('prep-result-file').events.change({target:{files:[file],value:'fixture'}});
 assert.equal(get('prep-error').hidden,true);assert.equal(JSON.parse(memory.get(P.KEY)).records[job.uid].revision,1);assert.deepEqual(JSON.parse(memory.get(T.KEY)),app);assert(!writes.includes(T.KEY));
 await get('prep-result-file').events.change({target:{files:[file],value:'fixture'}});assert.equal(get('prep-error').hidden,false);assert.match(get('prep-error').textContent,/Stale/);
 await get('prep-backup').events.click();const backup=JSON.parse(await blobs.at(-1).text());assert.equal(backup.preparation.records[job.uid].revision,1);assert.deepEqual(backup.applications.records,app);
 const bad={...backup,applications:{...backup.applications,records:{[job.uid]:{...app[job.uid],stage:'Rejected'}}}};
 await get('prep-backup-file').events.change({target:{files:[{size:1000,text:async()=>JSON.stringify(bad)}],value:'fixture'}});assert.match(get('prep-error').textContent,/Conflicting application/);assert.deepEqual(JSON.parse(memory.get(T.KEY)),app);
 memory.set(P.KEY,'{bad');events.storage();assert.equal(get('prep-error').hidden,false);assert.equal(get('prep-request').disabled,true);assert.equal(memory.get(P.KEY),'{bad');
});
// Browser rendering remains a separate verification; this suite exercises actual event handlers in a simulated DOM.
