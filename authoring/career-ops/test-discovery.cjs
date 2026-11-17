const fs=require('fs'),vm=require('vm'),assert=require('assert');
const original=JSON.parse(fs.readFileSync('dist/career-ops-report.json'));
const review={window:{}};vm.runInNewContext(fs.readFileSync('dist/career-review-data.js','utf8'),review);
function setup(reviewData=review.window.CAREER_REVIEW_DATA){
 const data=JSON.parse(JSON.stringify(original)),nodes=new Map();
 function n(){return {innerHTML:'',textContent:'',value:'',hidden:false,events:{},attributes:{},setAttribute(k,v){this.attributes[k]=v},addEventListener(k,f){this.events[k]=f}};}
 const tabs=['leads','reviews','checks','duplicates','boards'].map(tab=>({...n(),dataset:{tab}}));
 const get=id=>{if(!nodes.has(id))nodes.set(id,n());return nodes.get(id)};
 const context={window:{CAREER_OPS_DATA:data,CAREER_REVIEW_DATA:reviewData},document:{getElementById:get,querySelectorAll:()=>tabs},URL,Date,Intl,console};
 vm.runInNewContext(fs.readFileSync('dist/career-ops.js','utf8'),context);return {data,get,tabs};
}
const {data,get,tabs}=setup();
const cards=()=> (get('ops-results').innerHTML.match(/<article /g)||[]).length;
const count=state=>Object.values(review.window.CAREER_REVIEW_DATA.byKey).filter(x=>x.profile.state===state).length;
assert.equal(get('ops-profile').value,'career_review');assert.equal(cards(),Math.min(20,count('career_review')));assert(cards()<data.leads.length);
for(const state of ['scope_unknown','excluded','all']){get('ops-profile').value=state;get('ops-profile').events.change();assert.equal(cards(),Math.min(20,state==='all'?data.leads.length:count(state)));}
for(const tab of tabs){tab.events.click();const type=tab.dataset.tab;assert.equal(cards(),Math.min(20,data[type].length)+(type==='duplicates'?review.window.CAREER_REVIEW_DATA.aliases.length:0));}
tabs[1].events.click();assert(get('ops-results').innerHTML.includes('NOC 12112 versus 14111 unresolved'));assert(get('ops-results').innerHTML.includes('advert returned HTTP 403'));assert(get('ops-results').innerHTML.includes('permanent'));assert.equal(get('ops-profile-label').hidden,true);
tabs[2].events.click();get('ops-status').value='uncertain';get('ops-status').events.change();assert.equal(cards(),Math.min(20,data.meta.uncertain));while(!get('ops-more').hidden)get('ops-more').events.click();assert.equal(cards(),data.meta.uncertain);
if(data.leads.length){data.leads[0].title='<img src=x onerror=alert(1)>';tabs[0].events.click();assert(!get('ops-results').innerHTML.includes('<img'));assert(get('ops-results').innerHTML.includes('&lt;img'));}
get('ops-search').value='no-such-test-role-984518';get('ops-search').events.input();assert(get('ops-results').innerHTML.includes('No matching results'));
for(const stale of [null,{scan_checked_at:'2000-01-01',byKey:{}}]){const x=setup(stale);assert.equal((x.get('ops-results').innerHTML.match(/<article /g)||[]).length,0);assert(x.get('ops-help').textContent.includes('unavailable or stale'));x.get('ops-profile').value='scope_unknown';x.get('ops-profile').events.change();assert.equal((x.get('ops-results').innerHTML.match(/<article /g)||[]).length,Math.min(20,original.leads.length));}
tabs[0].events.click();get('ops-profile').value='all';get('ops-profile').events.change();while(!get('ops-more').hidden)get('ops-more').events.click();assert.equal(cards(),data.leads.length,'Show more must retain access to every result');
console.log('PASS: career/broad/unknown/excluded views, independent evidence holds, aliases, all result tabs, stale-data fallback, filtering and escaping.');
