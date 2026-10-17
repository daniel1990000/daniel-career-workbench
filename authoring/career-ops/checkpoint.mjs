import fs from 'node:fs';
import path from 'node:path';
import {createHash} from 'node:crypto';

export const hash=value=>createHash('sha256').update(typeof value==='string'||Buffer.isBuffer(value)?value:JSON.stringify(value)).digest('hex');
export function atomicJSON(file,value){
  fs.mkdirSync(path.dirname(file),{recursive:true});
  const temporary=file+'.tmp';
  fs.writeFileSync(temporary,JSON.stringify(value,null,2)+'\n');
  fs.renameSync(temporary,file);
}
/** Read-only source requests may be repeated on explicit resume after interruption.
 * Only fully persisted results are reused; no external write is replayed here.
 */
export function openCheckpoint(directory,inputs,{resume=false}={}){
  const file=path.join(directory,'checkpoint.json'),binding=hash(inputs);
  let state,manifest;
  const resultDir=path.join(directory,'checkpoint-results');
  if(resume){
    state=JSON.parse(fs.readFileSync(file,'utf8'));
    if(![1,2].includes(state.schema)||state.binding!==binding||hash(state.inputs)!==binding)throw Error('Resume inputs changed. Keep this run and start a new one; do not overwrite its checkpoint.');
    if(state.schema===2){
      manifest=state;state={...manifest,boards:{},checks:{}};
      // An atomic result can outlive a crash before manifest publication. Recover it
      // only after checking its full input binding, name and exact content hash.
      for(const name of fs.readdirSync(resultDir)){
        if(name.endsWith('.tmp'))continue;
        if(!/^[a-f0-9]{64}\.json$/.test(name))throw Error('Incompatible checkpoint result file.');
        const row=JSON.parse(fs.readFileSync(path.join(resultDir,name),'utf8'));
        if(!['boards','checks'].includes(row.kind)||typeof row.key!=='string'||row.binding!==binding||hash(row.value)!==row.sha256||name!==hash(row.kind+':'+row.key)+'.json')throw Error('Retained availability hash changed or incompatible checkpoint result.');
        const expected=manifest[row.kind]?.[row.key];
        if(expected&&(expected.file!==name||expected.sha256!==row.sha256))throw Error('Retained availability hash changed; manifest conflicts with result.');
        state[row.kind][row.key]=row.value;
      }
      for(const kind of ['boards','checks'])for(const key of Object.keys(manifest[kind]||{}))if(!Object.hasOwn(state[kind],key))throw Error('Missing retained checkpoint result.');
    }
  }else{
    if(fs.existsSync(file))throw Error('This run already has a checkpoint. Resume it explicitly.');
    state={schema:2,binding,inputs,createdAt:new Date().toISOString(),boards:{},checks:{},complete:false};
    manifest={...state,boards:{},checks:{}};
    fs.mkdirSync(resultDir,{recursive:true});atomicJSON(file,manifest);
  }
  const saved={boards:new Map(),checks:new Map()};
  for(const kind of ['boards','checks'])for(const [key,value]of Object.entries(state[kind]))saved[kind].set(key,value);
  return {state,file,save(){
    // Retain schema-1 compatibility for already opened historical runs.
    if(state.schema===1){atomicJSON(file,state);return;}
    for(const kind of ['boards','checks'])for(const [key,value]of Object.entries(state[kind])){
      if(saved[kind].get(key)===value&&manifest[kind][key])continue;
      const sha256=hash(value),name=hash(kind+':'+key)+'.json',target=path.join(resultDir,name);
      const entry={binding,kind,key,value,sha256};
      if(fs.existsSync(target)){const prior=JSON.parse(fs.readFileSync(target));if(prior.sha256!==sha256||hash(prior.value)!==sha256)throw Error('Completed checkpoint results are immutable.');}
      else atomicJSON(target,entry);
      manifest[kind][key]={file:name,sha256};saved[kind].set(key,value);
    }
    manifest={...state,boards:manifest.boards,checks:manifest.checks};atomicJSON(file,manifest);
  }};
}
export function acquireLock(directory){
  const file=path.join(directory,'.refresh.lock');
  try{fs.mkdirSync(file);}catch(error){if(error.code==='EEXIST')throw Error('Another refresh or an interrupted owner lock exists. Inspect .refresh.lock/owner.json and the process before removing a stale lock.');throw error;}
  atomicJSON(path.join(file,'owner.json'),{pid:process.pid,startedAt:new Date().toISOString(),host:process.env.HOSTNAME||null});
  return ()=>{fs.rmSync(file,{recursive:true});};
}
export async function settledBatch(items,callback){
  const settled=await Promise.allSettled(items.map(callback));
  const failed=settled.find(r=>r.status==='rejected');
  if(failed)throw failed.reason;
  return settled.map(r=>r.value);
}
