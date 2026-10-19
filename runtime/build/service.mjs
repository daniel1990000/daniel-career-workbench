import T from '../../dist/tracking.js';import PR from '../../dist/pr-tracking.js';import P from '../../dist/preparation-core.js';import A from '../../dist/application-settings-core.js';import C from '../../dist/sync-core.js';
import jobs from '../generated/identities.json' with {type:'json'};
export const json=(body,status=200)=>Response.json(body,{status,headers:{'Cache-Control':'private, no-store','X-Content-Type-Options':'nosniff'}});
const fail=(message,status=400)=>{throw Object.assign(new Error(message),{status});};
const hash=async bytes=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))).map(x=>x.toString(16).padStart(2,'0')).join('');
async function body(request,max=5*1024*1024){if(Number(request.headers.get('content-length'))>max)fail('Request is too large.',413);const reader=request.body?.getReader();if(!reader)return new Uint8Array();const chunks=[];let length=0;for(;;){const{done,value}=await reader.read();if(done)break;length+=value.length;if(length>max){await reader.cancel();fail('Request is too large.',413);}chunks.push(value);}const bytes=new Uint8Array(length);let i=0;for(const chunk of chunks){bytes.set(chunk,i);i+=chunk.length;}return bytes;}
function sameOrigin(request){const origin=request.headers.get('origin');if(request.headers.get('sec-fetch-site')==='cross-site'||origin&&origin!==new URL(request.url).origin)fail('Cross-site updates are not accepted.',403);}
function user(request){const id=request.headers.get('oai-authenticated-user-id');if(!id||id.length>200)fail('Sign in to sync your private records.',401);return id;}
async function rows(db,uid){return (await db.prepare('SELECT kind,id,revision,data,deleted FROM career_records WHERE user_id=?').bind(uid).all()).results;}
const mapRows=rows=>Object.fromEntries(rows.filter(r=>!r.deleted).map(r=>[C.key(r.kind,r.id),JSON.parse(r.data)]));
export async function sync(request,env){try{
 const uid=user(request),db=env.DB;if(!db)fail('Private records storage is unavailable.',503);
 await db.prepare('INSERT OR IGNORE INTO career_heads(user_id,revision) VALUES (?,0)').bind(uid).run();
 if(request.method==='GET'){if(new URL(request.url).searchParams.get('history')==='1')return json({schema:1,history:(await db.prepare('SELECT revision,kind,id,data,deleted,at FROM career_history WHERE user_id=? ORDER BY revision DESC LIMIT 100').bind(uid).all()).results});const snapshot=await db.batch([db.prepare('SELECT revision FROM career_heads WHERE user_id=?').bind(uid),db.prepare('SELECT kind,id,revision,data,deleted FROM career_records WHERE user_id=?').bind(uid)]);return json({schema:1,userId:uid,revision:snapshot[0].results[0].revision,records:snapshot[1].results});}
 if(request.method!=='POST')return json({error:'Use GET or POST.'},405);sameOrigin(request);
 const bytes=await body(request),payload=JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(bytes));
 if(payload.schema!==1||!Number.isSafeInteger(payload.baseRevision)||payload.baseRevision<0||!/^[-a-zA-Z0-9]{16,100}$/.test(payload.operationId)||!Array.isArray(payload.changes)||!payload.changes.length||payload.changes.length>16)fail('Invalid versioned sync operation.');
 const digest=await hash(bytes.buffer),old=await db.prepare('SELECT body_hash,result_revision,applied FROM career_operations WHERE user_id=? AND operation_id=?').bind(uid,payload.operationId).first();
 if(old){if(old.body_hash!==digest)fail('This operation ID belongs to different bytes.',409);return json({saved:true,replayed:true,revision:old.result_revision});}
 const current=await rows(db,uid),next=mapRows(current),seen=new Set();
 for(const change of payload.changes){if(!['application','legacy','settings','preparation','request','operation'].includes(change.kind)||typeof change.id!=='string'||change.id.length>150||['__proto__','constructor','prototype'].includes(change.id))fail('Invalid sync record.');if(change.kind==='settings'&&change.id!=='profile')fail('Unknown settings identity.');const key=C.key(change.kind,change.id);if(seen.has(key))fail('Repeated sync record.');seen.add(key);if(change.deleted===true)delete next[key];else{if(!change.data||typeof change.data!=='object'||JSON.stringify(change.data).length>1000000)fail('Invalid or oversized record.');next[key]=change.data;}}
 C.validate(C.assemble(next),{tracker:T,legacy:PR,preparation:P,settings:A,jobs});
 const at=new Date().toISOString(),rev=payload.baseRevision+1,op=payload.operationId,guard='EXISTS (SELECT 1 FROM career_operations WHERE user_id=? AND operation_id=? AND body_hash=? AND applied=0)';
 const batch=[db.prepare('INSERT OR IGNORE INTO career_operations(user_id,operation_id,body_hash,base_revision,result_revision,applied,at) SELECT ?,?,?,?,?,0,? WHERE (SELECT revision FROM career_heads WHERE user_id=?)=?').bind(uid,op,digest,payload.baseRevision,rev,at,uid,payload.baseRevision)];
 for(const change of payload.changes){const data=change.deleted?null:JSON.stringify(change.data),deleted=change.deleted?1:0;
 batch.push(db.prepare('INSERT INTO career_records(user_id,kind,id,revision,data,deleted,updated_at) SELECT ?,?,?,?,?,?,? WHERE '+guard+' ON CONFLICT(user_id,kind,id) DO UPDATE SET revision=excluded.revision,data=excluded.data,deleted=excluded.deleted,updated_at=excluded.updated_at').bind(uid,change.kind,change.id,rev,data,deleted,at,uid,op,digest));
 batch.push(db.prepare('INSERT INTO career_history(user_id,revision,kind,id,data,deleted,at) SELECT ?,?,?,?,?,?,? WHERE '+guard).bind(uid,rev,change.kind,change.id,data,deleted,at,uid,op,digest));}
 batch.push(db.prepare('UPDATE career_heads SET revision=? WHERE user_id=? AND '+guard).bind(rev,uid,uid,op,digest));
 batch.push(db.prepare('UPDATE career_operations SET applied=1 WHERE user_id=? AND operation_id=? AND body_hash=? AND applied=0').bind(uid,op,digest));
 await db.batch(batch);const result=await db.prepare('SELECT result_revision,applied FROM career_operations WHERE user_id=? AND operation_id=?').bind(uid,op).first();if(!result?.applied)fail('Records changed on another device. Pull the latest revision and reconcile.',409);
 return json({saved:true,revision:result.result_revision});
}catch(error){return json({error:error.message},error.status||400);}}
export async function assetAPI(request,env,manifest){try{sameOrigin(request);if(!env.BUCKET)fail('Document storage is unavailable.',503);const url=new URL(request.url),byHash=new Map(manifest.objects.map(o=>[o.sha256,o]));
 if(url.pathname==='/api/career/assets/status'&&request.method==='POST'){const{keys}=JSON.parse(new TextDecoder().decode(await body(request,10000)));if(!Array.isArray(keys)||keys.length>32||keys.some(k=>!byHash.has(k)))fail('Unknown document set.');const result=[];for(let i=0;i<keys.length;i+=8)result.push(...await Promise.all(keys.slice(i,i+8).map(async key=>{const object=await env.BUCKET.head('career/'+key),expected=byHash.get(key);return {key,present:!!object&&object.size===expected.bytes&&object.customMetadata?.sha256===key};})));return json({objects:result});}
 const key=url.pathname.split('/').at(-1),expected=byHash.get(key);if(request.method!=='PUT'||!expected)fail('Unknown document.',404);
 const previous=await env.BUCKET.head('career/'+key);if(previous?.size===expected.bytes&&previous.customMetadata?.sha256===key){await request.body?.cancel();return json({saved:true,replayed:true,sha256:key});}
 const bytes=await body(request,expected.bytes);if(bytes.byteLength!==expected.bytes||await hash(bytes.buffer)!==key)fail('Document does not match its exact source bytes.');
 await env.BUCKET.put('career/'+key,bytes,{sha256:key,customMetadata:{sha256:key},httpMetadata:{contentType:manifest.entries['/'+expected.path].mime}});const stored=await env.BUCKET.head('career/'+key);if(stored?.size!==expected.bytes||stored.customMetadata?.sha256!==key)fail('Stored document verification failed.',502);
 return json({saved:true,sha256:key,bytes:expected.bytes});
}catch(error){return json({error:error.message},error.status||400);}}
