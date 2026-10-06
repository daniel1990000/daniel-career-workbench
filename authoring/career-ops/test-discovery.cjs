const fs=require('fs'),vm=require('vm'),assert=require('assert');
const data=JSON.parse(fs.readFileSync('dist/career-ops-report.json'));
const nodes=new Map();function n(){return {innerHTML:'',textContent:'',value:'',hidden:false,events:{},attributes:{},setAttribute(k,v){this.attributes[k]=v},addEventListener(k,f){this.events[k]=f}};}
const tabs=['leads','checks','duplicates','boards'].map(tab=>({...n(),dataset:{tab}}));
const get=id=>{if(!nodes.has(id))nodes.set(id,n());return nodes.get(id)};
const context={window:{CAREER_OPS_DATA:data},document:{getElementById:get,querySelectorAll:()=>tabs},URL,Date,Intl,console};
vm.runInNewContext(fs.readFileSync('dist/career-ops.js','utf8'),context);
for(const tab of tabs){tab.events.click();assert.equal((get('ops-results').innerHTML.match(/<article /g)||[]).length,data[tab.dataset.tab].length);}
tabs[1].events.click();get('ops-status').value='uncertain';get('ops-status').events.change();assert.equal((get('ops-results').innerHTML.match(/<article /g)||[]).length,data.meta.uncertain);
if(data.leads.length){data.leads[0].title='<img src=x onerror=alert(1)>';tabs[0].events.click();assert(!get('ops-results').innerHTML.includes('<img'));assert(get('ops-results').innerHTML.includes('&lt;img'));}
get('ops-search').value='no-such-test-role-984518';get('ops-search').events.input();assert(get('ops-results').innerHTML.includes('No matching results'));
console.log('PASS: discovery, vacancy, duplicate and source tabs render; search/filter and untrusted-content escaping work.');
