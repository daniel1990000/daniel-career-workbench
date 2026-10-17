const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const root=path.resolve(__dirname,'../..'),T=require('../../dist/tracking.js'),W=require('../../dist/workbench-core.js');
test('actual page renders safely, exports its selected queue, refreshes across tabs and fails closed on corrupt storage',()=>{
  const html=fs.readFileSync(root+'/dist/workbench.html','utf8'),ids=new Set([...html.matchAll(/\bid="([^"]+)"/g)].map(x=>x[1])),nodes=new Map(),listeners={},clicks=[],blobs=[];
  function node(){return {innerHTML:'',textContent:'',hidden:false,disabled:false,value:'',events:{},addEventListener(k,fn){this.events[k]=fn;},appendChild(){},click(){clicks.push(this);},remove(){}};}
  const get=id=>{assert(ids.has(id),'Missing page element '+id);if(!nodes.has(id))nodes.set(id,node());return nodes.get(id);};
  const document={getElementById:get,addEventListener(k,fn){listeners[k]=fn;},body:node(),createElement:node};
  let stored='{}';const uid='aaaaaaaaaaaaaaaaaaaa';
  const window={CareerWorkbench:W,CareerTracker:T,PRTracker:require('../../dist/pr-tracking.js'),CAREER_DATA:{jobs:[{uid,employer:'<img src=x onerror=alert(1)>',title:'Researcher',checked:W.today(),packet:true,resume_path:'r.pdf',letter_path:'c.pdf',url:'javascript:alert(1)',gap:'Read <script>bad</script>'}]},CAREER_SCOPE:{active_uids:[uid],hold_uids:[],annotations:{}},CAREER_OPS_DATA:{meta:{checked_at:'2026-10-16T00:00:00Z',boards:77,board_errors:2}},events:{},addEventListener(k,fn){this.events[k]=fn;}};
  const context={window,document,localStorage:{getItem(key){return key===T.KEY?stored:'{}';},setItem(){throw Error('Queue must not mutate application records');}},URL:{createObjectURL(blob){blobs.push(blob);return 'blob:test';},revokeObjectURL(){}},Blob,console,setTimeout(){}};
  // Safe source checks use the real URL parser; static object URLs are stubbed separately.
  context.URL=class extends URL{static createObjectURL(blob){blobs.push(blob);return 'blob:test';}static revokeObjectURL(){}};
  vm.runInNewContext(fs.readFileSync(root+'/dist/workbench.js','utf8'),context);
  assert(get('wb-review').innerHTML.includes('&lt;img'));assert(!get('wb-review').innerHTML.includes('<img'));assert(!get('wb-review').innerHTML.includes('javascript:'));
  assert.equal(get('wb-error').hidden,true);get('wb-export').events.click();assert.equal(clicks.length,1);assert.equal(blobs.length,1);
  get('wb-search').value='missing';get('wb-search').events.input();assert(get('wb-review').innerHTML.includes('No matching'));
  stored=JSON.stringify({[uid]:{status:'applied',applied:true}});window.events.storage();assert(!get('wb-review').innerHTML.includes('Researcher'));
  stored='{corrupt';window.events.focus();assert.equal(get('wb-error').hidden,false);assert.equal(get('wb-export').disabled,true);assert.equal(get('wb-review').innerHTML,'');
});
test('handoff re-plans after delayed archive loading and never exports an action that became terminal',async()=>{
 async function run(update){
  const ids=new Set([...fs.readFileSync(root+'/dist/workbench.html','utf8').matchAll(/\bid="([^"]+)"/g)].map(x=>x[1])),nodes=new Map(),blobs=[];let stored='{}',release;
  const make=()=>({innerHTML:'',textContent:'',hidden:false,disabled:false,value:'',events:{},addEventListener(k,fn){this.events[k]=fn;},appendChild(){},click(){},remove(){}}),get=id=>{assert(ids.has(id));if(!nodes.has(id))nodes.set(id,make());return nodes.get(id);};
  const uid='aaaaaaaaaaaaaaaaaaaa',wait=new Promise(resolve=>release=resolve),window={CareerWorkbench:W,CareerTracker:T,PRTracker:require('../../dist/pr-tracking.js'),CareerRuntime:{role:()=>wait},CAREER_DATA:{jobs:[{uid,employer:'Fixture',title:'Research',url:'https://fixture.invalid',checked:W.today(),packet:true,resume_path:'r.pdf',letter_path:'c.pdf'}]},CAREER_SCOPE:{active_uids:[uid],hold_uids:[],annotations:{}},addEventListener(){}},document={getElementById:get,addEventListener(){},body:make(),createElement:make};
  class StubURL extends URL{static createObjectURL(blob){blobs.push(blob);return 'blob:test';}static revokeObjectURL(){}}
  vm.runInNewContext(fs.readFileSync(root+'/dist/workbench.js','utf8'),{window,document,localStorage:{getItem:k=>k===T.KEY?stored:'{}'},URL:StubURL,Blob,setTimeout(){},console});get('wb-export').events.click();stored=JSON.stringify({[uid]:update});release(null);await new Promise(setImmediate);return {blobs,error:get('wb-error').textContent};
 }
 const terminal=await run({stage:'Rejected',outcome:'Rejected'});assert.equal(terminal.blobs.length,0);assert.match(terminal.error,/no longer actionable/);
 const changed=await run({stage:'Submitted',next_action:'Prepare the actual interview',next_due:W.today()});assert.equal(changed.blobs.length,1);const packet=JSON.parse(await changed.blobs[0].text());assert.equal(packet.cases[0].task,'Prepare the actual interview');assert.equal(packet.cases[0].selectedApplicationStatus.stage,'Submitted');
});
