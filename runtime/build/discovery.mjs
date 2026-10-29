import baseline from '../generated/discovery-known.json' with {type:'json'};
import config from '../../authoring/career-ops/config.json' with {type:'json'};
import {identity,normalizeJob,parseAlert,boardFromURL,locationMatch,titleMatch} from './discovery-core.mjs';
import {sourceFor,nicheSources,collectSource} from './discovery-collectors.mjs';

const OWNER='danielspurr68@gmail.com';
export const response=(value,status=200)=>Response.json(value,{status,headers:{'Cache-Control':'private, no-store','X-Content-Type-Options':'nosniff'}});
const fail=(message,status=400)=>{throw Object.assign(new Error(message),{status});};
const hash=async value=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(value)))).map(v=>v.toString(16).padStart(2,'0')).join('');
const seeds=[...config.boards.map(sourceFor),...nicheSources];
export function owner(request) {
  const id=request.headers.get('oai-authenticated-user-id'),email=request.headers.get('oai-authenticated-user-email');
  if(!id||id.length>200)fail('Sign in to view your job discoveries.',401);
  if(email?.toLowerCase()!==OWNER)fail('Only the owner can access job discovery.',403);
  return id;
}
async function readBody(request) {
  if(Number(request.headers.get('content-length'))>2000000)fail('Import is too large.',413);
  const reader=request.body?.getReader();if(!reader)fail('Missing request body.');
  let length=0,parts=[];
  for(;;){const {done,value}=await reader.read();if(done)break;length+=value.length;if(length>2000000){await reader.cancel();fail('Import is too large.',413);}parts.push(value);}
  const bytes=new Uint8Array(length);let at=0;for(const part of parts){bytes.set(part,at);at+=part.length;}
  return JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(bytes));
}
function sameOrigin(request) {
  const origin=request.headers.get('origin');
  if(request.headers.get('sec-fetch-site')==='cross-site'||origin&&origin!==new URL(request.url).origin)fail('Cross-site updates are not accepted.',403);
}
const rows=async statement=>(await statement.all()).results||[];
async function sources(db,uid) {
  const extra=await rows(db.prepare('SELECT data FROM career_discovery_sources WHERE user_id=?').bind(uid)),map=new Map(seeds.map(s=>[s.id,s]));
  for(const r of extra){const s=JSON.parse(r.data);if(!map.has(s.id))map.set(s.id,s);}
  return [...map.values()];
}
const known=new Map();for(const j of baseline)for(const url of [j.url,j.application_url,...(j.urls||[])]){const k=identity(url);if(k){if(!known.has(k))known.set(k,[]);known.get(k).push(j.uid);}}
const norm=s=>String(s||'').toLowerCase().replace(/[^a-z0-9]/g,'');
const family=j=>norm(j.employer)+'|'+norm(j.title);
const baselineFamilies=new Map();for(const j of baseline){const f=family(j);if(!baselineFamilies.has(f))baselineFamilies.set(f,new Set());baselineFamilies.get(f).add(identity(j.url));}
async function importJobs(db,uid,args,jobs,channel,notes=[]) {
  if(typeof args.runId!=='string'||!/^[-a-zA-Z0-9:._]{8,150}$/.test(args.runId))fail('Supply a stable runId for retry-safe imports.');
  if(!Array.isArray(jobs)||jobs.length>100)fail('Import at most 100 jobs per batch.');
  const bodyHash=await hash(JSON.stringify({jobs,channel,notes}));
  const old=await db.prepare('SELECT body_hash,data FROM career_discovery_runs WHERE user_id=? AND id=?').bind(uid,args.runId).first();
  if(old){if(old.body_hash!==bodyHash)fail('runId was already used for different content.',409);return {...JSON.parse(old.data),replayed:true};}
  const now=new Date().toISOString(),normalized=jobs.map(j=>normalizeJob(j,now)),statements=[],seen=new Set(),batchAliases=new Map(),registered=new Set((await sources(db,uid)).map(s=>s.id)),counts={received:jobs.length,newJobs:0,duplicates:0,existingJobs:0,sourceAdditions:0};
  for(const job of normalized) {
    const aliases=[...new Set([identity(job.url),identity(job.employerUrl)].filter(Boolean))];
    const existingAliases=await rows(db.prepare('SELECT DISTINCT item_key FROM career_discovery_aliases WHERE user_id=? AND alias IN ('+aliases.map(()=>'?').join(',')+')').bind(uid,...aliases));
    const related=[...new Set([...existingAliases.map(r=>r.item_key),...aliases.map(a=>batchAliases.get(a)).filter(Boolean)])];
    if(related.length>1)fail('Conflicting vacancy aliases require review.',409);
    let key=related[0]||job.key;for(const alias of aliases)batchAliases.set(alias,key);
    const knownUIDs=[...new Set(aliases.flatMap(a=>known.get(a)||[]))];
    const previous=await db.prepare('SELECT item_key FROM career_discovery_items WHERE user_id=? AND item_key=?').bind(uid,key).first();
    if(previous||seen.has(key))counts.duplicates++;else if(knownUIDs.length)counts.existingJobs++;else counts.newJobs++;
    seen.add(key);
    const observation=await hash(JSON.stringify({key,url:job.url,employerUrl:job.employerUrl,sourceId:job.sourceId,title:job.title,employer:job.employer,location:job.location,description:job.description,evidence:job.evidence}));
    const inScope=locationMatch(job.location)&&titleMatch(job.title,config.title_filter);
    const data={...job,key,knownUIDs,inScope,scopeNote:inScope?'Title/location triage only; employee terms, pay and qualifications need review.':'Location or title is outside the current filters, or insufficiently described.'};
    statements.push(db.prepare("INSERT OR IGNORE INTO career_discovery_items(user_id,item_key,state,first_seen) VALUES (?,?,'new',?)").bind(uid,key,now));
    for(const alias of aliases)statements.push(db.prepare('INSERT OR IGNORE INTO career_discovery_aliases(user_id,alias,item_key) VALUES (?,?,?)').bind(uid,alias,key));
    statements.push(db.prepare('INSERT OR IGNORE INTO career_discovery_evidence(user_id,id,item_key,captured_at,data) VALUES (?,?,?,?,?)').bind(uid,observation,key,job.capturedAt,JSON.stringify(data)));
    for(const url of [job.employerUrl,job.url].filter(Boolean)){
      const board=boardFromURL(url,job.employer);if(!board||registered.has(board.id))continue;registered.add(board.id);counts.sourceAdditions++;
      statements.push(db.prepare('INSERT OR IGNORE INTO career_discovery_sources(user_id,id,data) VALUES (?,?,?)').bind(uid,board.id,JSON.stringify(board)));
    }
  }
  const receipt={runId:args.runId,channel,completedAt:now,...counts,notes};
  statements.push(db.prepare('INSERT INTO career_discovery_runs(user_id,id,body_hash,completed_at,data) VALUES (?,?,?,?,?)').bind(uid,args.runId,bodyHash,now,JSON.stringify(receipt)));
  try{await db.batch(statements);}catch(error){const retry=await db.prepare('SELECT body_hash,data FROM career_discovery_runs WHERE user_id=? AND id=?').bind(uid,args.runId).first();if(retry?.body_hash===bodyHash)return {...JSON.parse(retry.data),replayed:true};throw error;}
  return receipt;
}
async function list(db,uid,args={}) {
  const limit=Math.max(1,Math.min(100,Number(args.limit)||100)),offset=Math.max(0,Math.min(10000,Number(args.offset)||0));
  const items=await rows(db.prepare('SELECT i.item_key,i.state,i.first_seen,e.data,e.captured_at FROM career_discovery_items i JOIN career_discovery_evidence e ON e.user_id=i.user_id AND e.item_key=i.item_key WHERE i.user_id=? ORDER BY i.first_seen DESC,e.captured_at DESC').bind(uid));
  const groups=new Map();for(const r of items){let group=groups.get(r.item_key);const d=JSON.parse(r.data);if(!group){group={...d,state:r.state,firstSeen:r.first_seen,lastSeen:r.captured_at,sources:[],possibleRepost:false};groups.set(r.item_key,group);}if(d.evidence==='advert_body'&&group.evidence!=='advert_body')Object.assign(group,{...d,state:r.state,firstSeen:r.first_seen,lastSeen:group.lastSeen});if(!group.sources.some(s=>s.sourceId===d.sourceId))group.sources.push({source:d.source,sourceId:d.sourceId,url:d.url,capturedAt:r.captured_at});}
  const values=[...groups.values()],families=new Map();for(const d of values){const f=family(d);if(!families.has(f))families.set(f,new Set(baselineFamilies.get(f)||[]));families.get(f).add(d.key);}
  for(const d of values){d.knownUIDs=[...new Set([...(d.knownUIDs||[]),...(known.get(d.key)||[]),...(known.get(identity(d.url))||[])])];d.possibleRepost=families.get(family(d)).size>1;}
  const runs=await rows(db.prepare('SELECT data FROM career_discovery_runs WHERE user_id=? ORDER BY completed_at DESC LIMIT 30').bind(uid));
  const health=await rows(db.prepare('SELECT source_id,data FROM career_discovery_health WHERE user_id=? ORDER BY checked_at DESC').bind(uid));
  const allSources=await sources(db,uid),summary={total:values.length,pending:values.filter(j=>j.state==='new'&&!j.knownUIDs.length).length,matchedExisting:values.filter(j=>j.knownUIDs.length).length,dismissed:values.filter(j=>j.state==='dismissed').length};
  const visible=args.includeDismissed?values:values.filter(j=>j.state==='new'&&!j.knownUIDs.length);
  const yieldMap=new Map();for(const j of values.filter(j=>j.inScope&&!j.knownUIDs.length&&Date.parse(j.firstSeen)>Date.now()-7*86400000))for(const s of j.sources){if(!yieldMap.has(s.source))yieldMap.set(s.source,new Set());yieldMap.get(s.source).add(j.key);}
  return {schema:1,summary,jobs:visible.slice(offset,offset+limit),nextOffset:offset+limit<visible.length?offset+limit:null,runs:runs.map(r=>JSON.parse(r.data)),pilot:{windowDays:7,uniqueInScopeBySource:[...yieldMap].map(([source,keys])=>({source,jobs:keys.size})),note:'Sources can overlap. These are title/location leads, not qualified vacancies.'},automation:health.find(h=>h.source_id==='automation')?JSON.parse(health.find(h=>h.source_id==='automation').data):null,emailHealth:health.filter(h=>h.source_id.startsWith('email:')).map(h=>JSON.parse(h.data)),sources:allSources.map(s=>({...s,health:health.find(h=>h.source_id===s.id)?JSON.parse(health.find(h=>h.source_id===s.id).data):null})),refreshPolicy:'Daily at 09:00 America/Toronto after unattended verification. Schedule status is recorded separately from collection results.'};
}
const query='newer_than:8d -in:spam -in:trash (from:linkedin.com OR from:indeed.com OR from:jobbank.gc.ca OR from:goodwork.ca OR from:charityvillage.com OR from:workinnonprofits.ca OR from:eluta.ca)';
export async function callTool(name,args,db,uid) {
  if(name==='career_discovery_context')return {schema:1,importerVersion:'2026-10-29.2',gmailQuery:query,mailRead:'Read each matching message as full MIME. Decode text/html or text/plain; use one body, not both. Pass only id, from, subject, receivedAt and body to career_import_alerts. Do not include recipient headers, credentials or attachments. Read all pages; application receipts and marketing are excluded by the importer. Include importerVersion and message IDs in each stable runId so a parser upgrade can reprocess formerly unsupported formats without changing historical receipts.',maxEmailsPerImport:10,maxJobsPerImport:100,filters:config.title_filter,scope:'Toronto/GTA and Ontario-eligible Canada remote; full-time career employee roles; annual CAD base above 50,000, 55,000–65,000+ preferred. Unknown terms remain checks.',cost:'Free source requests and existing connected Gmail. Do not use metered browser automation or buy services.',instructions:'Read /discovery-instructions.json for the saved full run procedure. Collect sources in bounded pages using nextCursor. Read back the import receipt and discovery status. Do not submit applications, edit existing application states, or contact employers.',sources:(await sources(db,uid)).map(s=>({id:s.id,name:s.name,provider:s.provider})),baselineCount:baseline.length};
  if(name==='career_discovery_status')return list(db,uid,{limit:20,...args});
  if(name==='career_import_alerts') {
    if(!Array.isArray(args.emails)||!args.emails.length||args.emails.length>10)fail('Import 1–10 decoded alert emails.');
    const parsed=args.emails.map(parseAlert),jobs=parsed.flatMap(p=>p.jobs);
    if(jobs.length>100)fail('Split this alert batch to stay within 100 jobs.');
    const receipt=await importJobs(db,uid,args,jobs,'email',parsed.map((p,i)=>({messageId:args.emails[i].id,provider:p.provider,count:p.jobs.length,skipped:p.skipped})));
    const now=new Date().toISOString();
    for(const provider of new Set(parsed.map(p=>p.provider).filter(Boolean))){const data={name:provider+' alerts',state:'success',message:'Matching messages inspected; individual posting counts are in the import receipt.',checkedAt:now};await db.prepare('INSERT INTO career_discovery_health(user_id,source_id,checked_at,data) VALUES (?,?,?,?) ON CONFLICT(user_id,source_id) DO UPDATE SET checked_at=excluded.checked_at,data=excluded.data').bind(uid,'email:'+provider,now,JSON.stringify(data)).run();}
    return receipt;
  }
  if(name==='career_import_jobs')return importJobs(db,uid,args,args.jobs,'public-source');
  if(name==='career_discovery_schedule'){
    if(!['enabled','paused','needs_connection'].includes(args.state)||typeof args.scheduleId!=='string'||args.scheduleId.length>200||typeof args.verifiedAt!=='string'||!Number.isFinite(Date.parse(args.verifiedAt)))fail('Supply the real scheduler status, ID and verification timestamp.');
    const data={state:args.state,scheduleId:args.scheduleId,verifiedAt:args.verifiedAt,time:'09:00',timezone:'America/Toronto',message:String(args.message||'').slice(0,1000)},now=new Date().toISOString();
    await db.prepare('INSERT INTO career_discovery_health(user_id,source_id,checked_at,data) VALUES (?,?,?,?) ON CONFLICT(user_id,source_id) DO UPDATE SET checked_at=excluded.checked_at,data=excluded.data').bind(uid,'automation',now,JSON.stringify(data)).run();return {saved:true,...data};
  }
  if(name==='career_collect_sources') {
    const all=await sources(db,uid),cursor=args.cursor??0;
    if(!Number.isSafeInteger(cursor)||cursor<0||cursor>all.length)fail('Invalid source cursor.');
    const selected=all.slice(cursor,cursor+2),results=await Promise.all(selected.map(s=>collectSource(s,config.title_filter))),receipts=[];
    for(const result of results){const now=new Date().toISOString(),{jobs,...health}=result;await db.prepare('INSERT INTO career_discovery_health(user_id,source_id,checked_at,data) VALUES (?,?,?,?) ON CONFLICT(user_id,source_id) DO UPDATE SET checked_at=excluded.checked_at,data=excluded.data').bind(uid,result.sourceId,now,JSON.stringify({...health,checkedAt:now})).run();
      if(jobs.length)receipts.push(await importJobs(db,uid,{runId:'source:'+await hash(result.sourceId+JSON.stringify(jobs))},jobs,'employer-feed'));
    }
    return {results:results.map(({jobs,...r})=>({...r,matchingJobs:jobs.length})),receipts,nextCursor:cursor+2<all.length?cursor+2:null,totalSources:all.length};
  }
  if(name==='career_discovery_run_result') {
    if(!/^[-a-zA-Z0-9:._]{8,150}$/.test(args.runId||'')||!['success','partial','failed'].includes(args.state))fail('Supply runId and success, partial or failed state.');
    const data={runId:args.runId,channel:'daily-refresh',state:args.state,message:String(args.message||'').slice(0,1000),completedAt:new Date().toISOString()};
    const digest=await hash(JSON.stringify(args)),old=await db.prepare('SELECT body_hash,data FROM career_discovery_runs WHERE user_id=? AND id=?').bind(uid,args.runId).first();
    if(old){if(old.body_hash!==digest)fail('Run result already has different content.',409);return {...JSON.parse(old.data),replayed:true};}
    await db.prepare('INSERT INTO career_discovery_runs(user_id,id,body_hash,completed_at,data) VALUES (?,?,?,?,?)').bind(uid,args.runId,digest,data.completedAt,JSON.stringify(data)).run();return data;
  }
  fail('Unknown discovery tool.',404);
}
const object=properties=>({type:'object',properties,additionalProperties:false});
const runId={type:'string',description:'Stable unique batch ID, reused unchanged on retry.'};
const jobSchema=object({url:{type:'string'},title:{type:'string'},employer:{type:'string'},location:{type:'string'},description:{type:'string'},employerUrl:{type:'string'},source:{type:'string'},sourceId:{type:'string'},capturedAt:{type:'string'},evidence:{type:'string',enum:['alert_excerpt','advert_body','listing_excerpt']},pay:{type:'string'},requisition:{type:'string'}});
jobSchema.required=['url','title','source','sourceId','capturedAt','evidence'];
const emailSchema=object({id:{type:'string'},from:{type:'string'},subject:{type:'string'},receivedAt:{type:'string'},body:{type:'string'}});emailSchema.required=['id','from','subject','receivedAt','body'];
export const discoveryTools=[
  {name:'career_discovery_context',description:'Read Daniel’s saved job-discovery procedure, source registry, Gmail query and scope. Owner only. No employer actions.',inputSchema:object({})},
  {name:'career_discovery_status',description:'Read imported job leads, source health and retry-safe run receipts. Jobs are unverified leads; application history is separate.',inputSchema:object({offset:{type:'integer'},limit:{type:'integer'},includeDismissed:{type:'boolean'}})},
  {name:'career_import_alerts',description:'Import 1–10 actual decoded job-alert emails from connected Gmail. Extract individual links and retain excerpts, merge exact duplicates. Never sends or changes email.',inputSchema:{...object({runId,emails:{type:'array',items:emailSchema}}),required:['runId','emails']}},
  {name:'career_import_jobs',description:'Save actual public job observations with original source and capture time. No fabricated jobs or qualification claims. Existing application states remain unchanged.',inputSchema:{...object({runId,jobs:{type:'array',items:jobSchema}}),required:['runId','jobs']}},
  {name:'career_collect_sources',description:'Collect the next two registered public employer/job sources and save matching leads. Start cursor 0; continue returned nextCursor until null. Failures and partial results are explicit. No paid service.',inputSchema:object({cursor:{type:'integer'}})},
  {name:'career_discovery_run_result',description:'Record the factual outcome of one completed daily refresh. Use partial when access or pagination remains unresolved. Does not imply a schedule exists.',inputSchema:{...object({runId,state:{type:'string',enum:['success','partial','failed']},message:{type:'string'}}),required:['runId','state','message']}}
  ,{name:'career_discovery_schedule',description:'Record actual scheduler status after verifying source access and import/readback. Call only after reading the real scheduling result; this records status and does not create or enable a schedule.',inputSchema:{...object({state:{type:'string',enum:['enabled','paused','needs_connection']},scheduleId:{type:'string'},verifiedAt:{type:'string'},message:{type:'string'}}),required:['state','scheduleId','verifiedAt','message']}}
];
export async function discoveryAPI(request,env) {
  try{const uid=owner(request);if(!env.DB)fail('Discovery storage is unavailable.',503);const u=new URL(request.url);
    if(request.method==='GET')return response(await list(env.DB,uid,{offset:Number(u.searchParams.get('offset')),limit:Number(u.searchParams.get('limit')),includeDismissed:u.searchParams.get('all')==='1'}));
    if(request.method!=='POST')return response({error:'Use GET or POST.'},405);sameOrigin(request);const args=await readBody(request);
    if(args.action==='dismiss'||args.action==='restore'){
      if(typeof args.key!=='string'||args.key.length>2000)fail('Invalid discovery key.');
      await env.DB.prepare('UPDATE career_discovery_items SET state=? WHERE user_id=? AND item_key=?').bind(args.action==='dismiss'?'dismissed':'new',uid,args.key).run();return response({saved:true});
    }
    return response(await callTool(args.tool,args.arguments||{},env.DB,uid));
  }catch(error){return response({error:error.message},error.status||400);}
}
export async function discoveryMCP(request,env) {
  try{if(request.method!=='POST')return response({error:'Use POST.'},405);sameOrigin(request);const rpc=await readBody(request),id=rpc.id??null;
    const modern=rpc.method==='server/discover'||request.headers.get('MCP-Protocol-Version')==='2026-07-28'||rpc.params?._meta?.['io.modelcontextprotocol/protocolVersion']==='2026-07-28';
    if(modern){let name=request.headers.get('Mcp-Name');if(name?.startsWith('=?base64?')&&name.endsWith('?='))try{name=atob(name.slice(9,-2));}catch{fail('Invalid MCP name header.');}
      if(request.headers.get('MCP-Protocol-Version')!=='2026-07-28'||rpc.params?._meta?.['io.modelcontextprotocol/protocolVersion']!=='2026-07-28'||request.headers.get('Mcp-Method')!==rpc.method||(rpc.method==='tools/call'?name!==rpc.params?.name:name!==null))return response({jsonrpc:'2.0',id,error:{code:-32020,message:'MCP request headers do not match the body.'}},400);
    }
    let result;
    if(rpc.jsonrpc!=='2.0')return response({jsonrpc:'2.0',id,error:{code:-32600,message:'Invalid JSON-RPC request.'}},400);
    if(rpc.method==='server/discover')result={supportedVersions:['2026-07-28'],capabilities:{tools:{}}};
    else if(rpc.method==='initialize')result={protocolVersion:'2025-06-18',serverInfo:{name:'Daniel Career Discovery',version:'1.0.0'},capabilities:{tools:{}}};
    else if(rpc.method==='notifications/initialized')return new Response(null,{status:204});
    else if(rpc.method==='tools/list')result={tools:discoveryTools.map(t=>({...t,annotations:{readOnlyHint:['career_discovery_context','career_discovery_status'].includes(t.name),destructiveHint:false,idempotentHint:t.name!=='career_collect_sources',openWorldHint:t.name==='career_collect_sources'}}))};
    else if(rpc.method==='tools/call'){
      const uid=owner(request);
      try{const value=await callTool(rpc.params?.name,rpc.params?.arguments||{},env.DB,uid);result={content:[{type:'text',text:JSON.stringify(value)}],structuredContent:value};}catch(error){result={isError:true,content:[{type:'text',text:error.message}]};}
    }else return response({jsonrpc:'2.0',id,error:{code:-32601,message:'Method not found.'}},404);
    return response({jsonrpc:'2.0',id,result:modern?{...result,resultType:'complete',ttlMs:0,cacheScope:'private'}:result});
  }catch(error){return response({error:error.message},error.status||400);}
}
