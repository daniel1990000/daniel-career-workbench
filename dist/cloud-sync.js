/** Private sync preserves original localStorage keys; IndexedDB holds recoverable bases/outbox. */
(()=>{'use strict';const C=window.CareerSyncCore,keys=Object.values(C.KEYS);let database,meta,suppress=false,running=false,timer,conflicts=[],lastRemote,stopped=false;
const read=()=>Object.fromEntries(keys.map(k=>[k,localStorage.getItem(k)]));
function idb(key,value,write=false){return new Promise((resolve,reject)=>{const tx=database.transaction('state',write?'readwrite':'readonly'),store=tx.objectStore('state'),request=write?store.put(value,key):store.get(key);tx.oncomplete=()=>resolve(request.result);tx.onerror=()=>reject(tx.error);tx.onabort=()=>reject(tx.error||Error('Recovery storage could not be saved.'));});}
const persist=()=>idb('meta',meta,true);
function state(text,problem=false){const e=document.getElementById('career-sync-text');if(e){e.textContent=text;e.setAttribute('data-problem',String(problem));}}
function jobs(){const groups=['jobs','history','held','completed','imports','additions','weekend','blue','expansion','september26','october05','october06','october10','october13','october16','october17','reviewed'];return [...new Map(groups.flatMap(k=>window.CAREER_DATA?.[k]||[]).map(j=>[j.uid,j])).values()];}
function validate(raw){return C.validate(raw,{tracker:window.CareerTracker,legacy:window.PRTracker,preparation:window.CareerPreparation,settings:window.CareerApplicationSettings,jobs:jobs()});}
async function api(method,body){const response=await fetch('/api/career/sync',{method,headers:body?{'Content-Type':'application/json'}:{},...(body?{body}:{}),cache:'no-store'});let data;try{data=await response.json();}catch{throw Error('Private sync is unavailable; changes remain on this device.');}if(!response.ok){const error=Error(data.error||'Private sync could not complete.');error.status=response.status;throw error;}return data;}
function remoteMap(snapshot){return Object.fromEntries(snapshot.records.filter(r=>!r.deleted).map(r=>[C.key(r.kind,r.id),JSON.parse(r.data)]));}
async function apply(map,before){const next=C.assemble(map);validate(next);if(C.equal(C.flatten(before),map))return;
 await idb('last-apply-backup',{at:new Date().toISOString(),before,after:next},true);if(!C.equal(validate(read()),validate(before)))throw Error('New local edits arrived while syncing; retrying with them retained.');
 suppress=true;try{for(const key of keys)if(next[key]!==before[key])next[key]===null?localStorage.removeItem(key):localStorage.setItem(key,next[key]);}catch(error){for(const key of keys)try{before[key]===null?localStorage.removeItem(key):localStorage.setItem(key,before[key]);}catch{}throw Error('Local restore did not complete. A recovery backup is retained in this browser.');}finally{suppress=false;}
 for(const key of keys)window.dispatchEvent(new StorageEvent('storage',{key,oldValue:before[key],newValue:localStorage.getItem(key),storageArea:localStorage}));
}
function download(value,name){const a=document.createElement('a'),url=URL.createObjectURL(new Blob([JSON.stringify(value,null,2)],{type:'application/json'}));a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);}
function showConflicts(items,remote){conflicts=items;lastRemote=remote;const panel=document.getElementById('career-sync-conflicts');panel.replaceChildren();panel.hidden=false;
 const title=document.createElement('h2');title.textContent='Choose which saved changes to keep';panel.append(title);
 const note=document.createElement('p');note.textContent='Both versions are retained. Other device records are not overwritten until you resolve these differences.';panel.append(note);
 for(const item of items){const[kind,id]=JSON.parse(item.key),row=document.createElement('div'),label=document.createElement('p');label.textContent=kind+' · '+(jobs().find(j=>j.uid===id)?.title||id);row.append(label);
 for(const[which,label]of [['local','Keep this device'],['remote','Use saved online']]){const button=document.createElement('button');button.textContent=label;button.onclick=async()=>{try{const current=validate(read());if(!C.equal(current[item.key],item.local))throw Error('This device changed again. Sync to review the latest versions.');const chosen=which==='local'?item.local:item.remote;if(chosen===undefined)delete current[item.key];else current[item.key]=chosen;await apply(current,read());meta.base[item.key]=item.remote;if(item.remote===undefined)delete meta.base[item.key];await persist();conflicts=conflicts.filter(c=>c.key!==item.key);if(!conflicts.length){panel.hidden=true;schedule();}else showConflicts(conflicts,lastRemote);}catch(error){state(error.message,true);}};row.append(button);}panel.append(row);}
 state('Needs attention · conflicting edits retained',true);
}
function schedule(){if(stopped)return;state(navigator.onLine?'Pending sync · saved on this device':'Offline · saved on this device');clearTimeout(timer);timer=setTimeout(run,350);}
async function cycle(){meta=await idb('meta')||{schema:1,base:{},revision:0};let snapshot=await api('GET');if(meta.userId&&meta.userId!==snapshot.userId)throw Error('This browser has records for another sign-in. Export a backup before switching accounts.');meta.userId=snapshot.userId;
 if(!await idb('migration-backup'))await idb('migration-backup',{at:new Date().toISOString(),raw:read(),userId:meta.userId},true);
 if(meta.pendingBody){try{const result=await api('POST',meta.pendingBody);meta.base=meta.pendingAfter;meta.revision=result.revision;delete meta.pendingBody;delete meta.pendingAfter;await persist();snapshot=await api('GET');}catch(error){if(error.status!==409)throw error;delete meta.pendingBody;delete meta.pendingAfter;await persist();snapshot=await api('GET');}}
 for(let n=0;n<80;n++){
  const raw=read(),local=validate(raw),remote=remoteMap(snapshot);validate(C.assemble(remote));const result=C.merge(meta.base||{},local,remote);
  if(result.conflicts.length){showConflicts(result.conflicts,remote);return;}
  await apply(result.merged,raw);meta.base=remote;meta.revision=snapshot.revision;await persist();
  const order={application:0,legacy:1,settings:2,preparation:3,request:4,operation:5};const changes=C.changes(remote,validate(read())).sort((a,b)=>(a.deleted?6-order[a.kind]:order[a.kind])-(b.deleted?6-order[b.kind]:order[b.kind]));
  if(!changes.length){state('Saved online · '+new Date().toLocaleTimeString([],{hour:'2-digit',minute:'2-digit'}));document.getElementById('career-sync-conflicts').hidden=true;return;}
  const part=changes.slice(0,16),after={...remote};for(const change of part){const key=C.key(change.kind,change.id);if(change.deleted)delete after[key];else after[key]=change.data;}
  meta.pendingBody=JSON.stringify({schema:1,operationId:crypto.randomUUID(),baseRevision:snapshot.revision,changes:part});meta.pendingAfter=after;await persist();
  try{const result=await api('POST',meta.pendingBody);meta.base=after;meta.revision=result.revision;delete meta.pendingBody;delete meta.pendingAfter;await persist();}catch(error){if(error.status!==409)throw error;delete meta.pendingBody;delete meta.pendingAfter;await persist();}snapshot=await api('GET');
 }
 schedule();
}
async function run(){if(running||stopped||!database)return;running=true;try{if(navigator.locks)await navigator.locks.request('career-private-sync',cycle);else await cycle();}catch(error){state((navigator.onLine?'Needs attention · ':'Offline · ')+error.message,true);}finally{running=false;}}
async function start(){const aside=document.createElement('aside');aside.id='career-sync';aside.setAttribute('aria-label','Private save status');aside.innerHTML='<span id="career-sync-text" role="status" aria-live="polite">Saved on this device · connecting private sync…</span> <button id="career-sync-now">Sync now</button> <button id="career-sync-backup">Download sync recovery backup</button><section id="career-sync-conflicts" hidden></section>';document.body.prepend(aside);
 document.getElementById('career-sync-now').onclick=()=>{conflicts=[];run();};document.getElementById('career-sync-backup').onclick=async()=>{const migration=database?await idb('migration-backup'):null,lastApply=database?await idb('last-apply-backup'):null;download({format:'daniel-career-sync-recovery',schema:1,exportedAt:new Date().toISOString(),currentRaw:read(),migration,lastApply,conflicts},'Daniel_sync_recovery.json');};
 const request=indexedDB.open('career-private-sync-v1',1);request.onupgradeneeded=()=>request.result.createObjectStore('state');request.onerror=()=>state('Saved on this device · recovery storage is unavailable.',true);request.onsuccess=()=>{database=request.result;run();};
 const set=Storage.prototype.setItem,remove=Storage.prototype.removeItem;Storage.prototype.setItem=function(key,value){set.call(this,key,value);if(this===localStorage&&keys.includes(key)&&!suppress)schedule();};Storage.prototype.removeItem=function(key){remove.call(this,key);if(this===localStorage&&keys.includes(key)&&!suppress)schedule();};
 window.addEventListener('storage',event=>{if(keys.includes(event.key))schedule();});window.addEventListener('online',schedule);window.addEventListener('focus',()=>{if(!conflicts.length)run();});setInterval(()=>{if(document.visibilityState==='visible'&&!conflicts.length)run();},15000);
 window.CareerPrivateSync={sync:run,recovery:async()=>({migration:await idb('migration-backup'),lastApply:await idb('last-apply-backup')})};
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start,{once:true});else start();})();
