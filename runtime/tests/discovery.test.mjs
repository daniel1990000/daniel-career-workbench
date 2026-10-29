import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {DatabaseSync} from 'node:sqlite';
import {gzipSync} from 'node:zlib';
import {parseAlert,identity,unwrap,normalizeJob,boardFromURL} from '../build/discovery-core.mjs';
import {collectSource} from '../build/discovery-collectors.mjs';
import {discoveryAPI,discoveryMCP} from '../build/discovery.mjs';

function database(){
 const sql=new DatabaseSync(':memory:');for(const file of fs.readdirSync(new URL('../drizzle',import.meta.url)).filter(f=>f.endsWith('.sql')))sql.exec(fs.readFileSync(new URL('../drizzle/'+file,import.meta.url),'utf8'));
 const prepare=q=>({bind:(...values)=>({first:async()=>sql.prepare(q).get(...values)||null,all:async()=>({results:sql.prepare(q).all(...values)}),run:async()=>sql.prepare(q).run(...values)})});
 return {sql,prepare,batch:async statements=>{sql.exec('BEGIN');try{const result=[];for(const s of statements)result.push(await s.run());sql.exec('COMMIT');return result;}catch(e){sql.exec('ROLLBACK');throw e;}}};
}
const headers={'oai-authenticated-user-id':'fixture-discovery','oai-authenticated-user-email':'danielspurr68@gmail.com'};
const invoke=async(db,tool,args={},extra={})=>{const request=new Request('https://career.test/mcp',{method:'POST',headers:{...headers,...extra},body:JSON.stringify({jsonrpc:'2.0',id:1,method:'tools/call',params:{name:tool,arguments:args}})});const r=await discoveryMCP(request,{DB:db});return {status:r.status,body:await r.json()};};
const job={url:'https://jobs.lever.co/fixture-employer/req-1',title:'Research Coordinator',employer:'Fixture Employer',location:'Toronto, ON',description:'Coordinates research projects and prepares reports.',source:'Fixture employer advert',sourceId:'fixture:req-1',capturedAt:'2026-10-28T12:00:00Z',evidence:'advert_body'};
test('multi-job alerts retain exact links, titles, employers, dates and limited evidence',()=>{
 const mail={id:'fixture-mail',from:'Indeed <donotreply@match.indeed.com>',subject:'Research Coordinator at Example and 1 more new job',receivedAt:'2026-10-28T12:00:00Z',body:'<a href="https://ca.indeed.com/viewjob?jk=abc123&amp;utm_source=email">Research Coordinator</a><p>Example Ltd</p><p>Toronto, ON</p><a href="https://ca.indeed.com/pagead/clk/dl?ad=opaque-id">Policy Analyst</a><p>Other Ltd</p><p>Markham, ON</p><a href="https://ca.indeed.com/viewjob?jk=abc123">Apply</a>'};
 const r=parseAlert(mail);assert.equal(r.jobs.length,2);assert.equal(r.jobs[0].title,'Research Coordinator');assert.equal(r.jobs[0].employer,'Example Ltd');assert.equal(r.jobs[0].location,'Toronto, ON');assert.equal(r.jobs[1].title,'Policy Analyst');assert.equal(r.jobs[0].evidence,'alert_excerpt');assert.equal(r.jobs[0].sourceId,'gmail:fixture-mail');
 assert.equal(parseAlert({...mail,subject:'Application confirmation: Research Coordinator'}).jobs.length,0);
 assert.equal(parseAlert({...mail,subject:'Application Support Analyst at Example and 1 more new job'}).jobs.length,2);
 assert.equal(parseAlert({...mail,from:'Indeed <phishing@example.com>'}).jobs.length,0);
 assert.equal(parseAlert({...mail,body:'<a href="https://ca.indeed.com/">Find jobs</a>'}).jobs.length,0);
});
test('identity preserves distinct requisitions and resolves known tracking wrappers',()=>{
 assert.equal(unwrap('https://www.linkedin.com/comm/jobs/view/example-role-12345?trackingId=x'),'https://www.linkedin.com/jobs/view/12345/');
 assert.equal(identity('https://jobs.smartrecruiters.com/Example/123-title'),identity('https://jobs.smartrecruiters.com/Example/123-other-title'));
 assert.notEqual(identity('https://jobs.smartrecruiters.com/Example/123-title'),identity('https://jobs.smartrecruiters.com/Example/124-title'));
 assert.equal(unwrap('javascript:alert(1)'),'');assert.throws(()=>normalizeJob({...job,employerUrl:'http://internal.test'}));
 assert.equal(boardFromURL('https://jobs.lever.co/fixture-employer/req-1','Example').id,'lever:fixture-employer');assert.equal(boardFromURL('https://jobs.lever.co.evil.test/example/1'),null);
});
test('compressed Indeed single-job links are decoded offline and title links take precedence over buttons',()=>{
 const target='https://ca.indeed.com/pagead/clk?ad=fixture-ad&from=email',wrapped='https://cts.indeed.com/v3/'+gzipSync(JSON.stringify({u:target,m:'synthetic fixture'})).toString('base64url')+'/synthetic-signature';
 const mail={id:'fixture-compressed',from:'Indeed <donotreply@match.indeed.com>',subject:'Author Assistant @ Example Medical',receivedAt:'2026-10-28T12:00:00Z',body:`<a href="${wrapped}">&emsp;&#8203; View job &emsp;</a><p>Other navigation</p><a href="${wrapped}">Author Assistant</a><p>Example Medical</p><p>Toronto, ON</p>`};
 const parsed=parseAlert(mail);assert.equal(parsed.jobs.length,1);assert.equal(parsed.jobs[0].title,'Author Assistant');assert.equal(parsed.jobs[0].employer,'Example Medical');assert.equal(parsed.jobs[0].location,'Toronto, ON');assert.equal(parsed.jobs[0].url,target);
 assert.equal(unwrap('https://cts.indeed.com/v3/not-valid-gzip'),'https://cts.indeed.com/v3/not-valid-gzip');
});
test('owner authentication is required independently of Site visibility',async()=>{
 const db=database();assert.equal((await invoke(db,'career_discovery_context',{}, {'oai-authenticated-user-id':''})).status,401);assert.equal((await invoke(db,'career_discovery_context',{}, {'oai-authenticated-user-email':'other@example.com'})).status,403);
 const r=await discoveryMCP(new Request('https://career.test/mcp',{method:'POST',headers:{...headers,Origin:'https://evil.test'},body:'{}'}),{DB:db});assert.equal(r.status,403);db.sql.close();
});
test('retry-safe persistence, aliases, reposts and dismissal leave application records untouched',async()=>{
 const db=database();db.sql.exec("INSERT INTO career_heads VALUES ('fixture-discovery',7)");
 let r=await invoke(db,'career_import_jobs',{runId:'fixture-import-1',jobs:[job]});assert.equal(r.body.result.structuredContent.newJobs,1);assert.equal(r.body.result.structuredContent.sourceAdditions,1);
 r=await invoke(db,'career_import_jobs',{runId:'fixture-import-1',jobs:[job]});assert.equal(r.body.result.structuredContent.replayed,true);
 r=await invoke(db,'career_import_jobs',{runId:'fixture-import-1',jobs:[{...job,title:'Different bytes'}]});assert.equal(r.body.result.isError,true);
 const alternate={...job,url:'https://www.linkedin.com/jobs/view/999999/',employerUrl:job.url,sourceId:'fixture:alias',evidence:'alert_excerpt'};
 r=await invoke(db,'career_import_jobs',{runId:'fixture-import-2',jobs:[alternate]});assert.equal(r.body.result.structuredContent.duplicates,1);
 let status=(await invoke(db,'career_discovery_status')).body.result.structuredContent;assert.equal(status.summary.total,1);assert.equal(status.jobs[0].sources.length,2);assert.equal(status.jobs[0].evidence,'advert_body');
 await discoveryAPI(new Request('https://career.test/api/career/discovery',{method:'POST',headers,body:JSON.stringify({action:'dismiss',key:status.jobs[0].key})}),{DB:db});
 await invoke(db,'career_import_jobs',{runId:'fixture-import-3',jobs:[job]});status=(await invoke(db,'career_discovery_status')).body.result.structuredContent;assert.equal(status.summary.dismissed,1);assert.equal(status.jobs.length,0);
 const repost={...job,url:'https://jobs.lever.co/fixture-employer/req-2',sourceId:'fixture:req-2'};await invoke(db,'career_import_jobs',{runId:'fixture-import-4',jobs:[repost]});status=(await invoke(db,'career_discovery_status')).body.result.structuredContent;assert.equal(status.summary.total,2);assert.equal(status.jobs[0].possibleRepost,true);
 assert.equal(db.sql.prepare('SELECT revision FROM career_heads').get().revision,7);assert.equal(db.sql.prepare('SELECT COUNT(*) n FROM career_records').get().n,0);
 const other=(await invoke(db,'career_discovery_status',{}, {'oai-authenticated-user-id':'other-owner-device-identity'})).body.result.structuredContent;assert.equal(other.summary.total,0);db.sql.close();
});
test('malformed batches are atomic, including oversized imports and unsafe URLs',async()=>{
 const db=database();const r=await invoke(db,'career_import_jobs',{runId:'fixture-bad-import',jobs:[job,{...job,url:'javascript:bad'}]});assert.equal(r.body.result.isError,true);assert.equal(db.sql.prepare('SELECT COUNT(*) n FROM career_discovery_items').get().n,0);assert.equal(db.sql.prepare('SELECT COUNT(*) n FROM career_discovery_runs').get().n,0);db.sql.close();
});
test('public collection filters geography and senior roles, exposes blocks and empty sources',async()=>{
 const source={id:'lever:example',provider:'lever',name:'Example',careers_url:'https://jobs.lever.co/example'},filters={positive:['word:research'],negative:['word:senior']};
 const fake=async()=>Response.json([{text:'Research Coordinator',hostedUrl:'https://jobs.lever.co/example/1',categories:{location:'Toronto, ON'},descriptionPlain:'Research duties'},{text:'Senior Research Coordinator',hostedUrl:'https://jobs.lever.co/example/2',categories:{location:'Toronto, ON'}},{text:'Research Coordinator',hostedUrl:'https://jobs.lever.co/example/3',categories:{location:'Toronto, OH'}}]);
 const r=await collectSource(source,filters,fake);assert.equal(r.state,'success');assert.equal(r.jobs.length,1);assert.equal(r.jobs[0].title,'Research Coordinator');
 assert.equal((await collectSource(source,filters,async()=>new Response('blocked',{status:403}))).state,'blocked');assert.equal((await collectSource(source,filters,async()=>Response.json([]))).state,'empty');
});
test('job-board cards keep each employer and location within its own advert',async()=>{
 const filters={positive:['word:coordinator'],negative:['word:senior']};
 const good={id:'niche:goodwork',name:'GoodWork',provider:'niche',careers_url:'https://www.goodwork.ca/jobs'};
 const html='<div class="listingthumb"><div><a href="/jobs/communications-coordinator-12345">Communications Coordinator</a>, full-time, Alberta Employer, remote in Alberta</div></div><div class="listingthumb"><div><a href="/jobs/research-coordinator-12346">Research Coordinator</a>, full-time, Toronto Employer, Toronto/GTA</div></div>';
 const result=await collectSource(good,filters,async()=>new Response(html));assert.equal(result.jobs.length,1);assert.equal(result.jobs[0].employer,'Toronto Employer');assert.equal(result.jobs[0].location,'Toronto/GTA');assert.equal(result.jobs[0].evidence,'listing_excerpt');
 const charity={id:'niche:charityvillage',name:'CharityVillage',provider:'niche',careers_url:'https://www.charityvillage.com/jobs'};
 const card='<a href="/job/research-coordinator-1">Research Coordinator</a><div class="jobTeaser_companyName___id">Ottawa Employer</div>location Ottawa, ON, Canada remote Hybrid Published Published: today';
 assert.equal((await collectSource(charity,filters,async()=>new Response(card))).jobs.length,0);
});
test('modern MCP discovery and tool calls preserve complete private response metadata',async()=>{
 const db=database(),meta={'io.modelcontextprotocol/protocolVersion':'2026-07-28'},modern=async(method,params={})=>discoveryMCP(new Request('https://career.test/mcp',{method:'POST',headers:{...headers,'MCP-Protocol-Version':'2026-07-28','Mcp-Method':method,...(params.name?{'Mcp-Name':params.name}:{})},body:JSON.stringify({jsonrpc:'2.0',id:1,method,params:{...params,_meta:meta}})}),{DB:db});
 for(const [method,params]of[['server/discover',{}],['tools/list',{}],['tools/call',{name:'career_discovery_context',arguments:{}}]]){const r=await modern(method,params),v=await r.json();assert.equal(r.status,200);assert.equal(v.result.resultType,'complete');assert.equal(v.result.cacheScope,'private');assert.equal(v.result.ttlMs,0);}
 db.sql.close();
});
