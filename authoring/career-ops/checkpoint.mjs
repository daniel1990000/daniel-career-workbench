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
  let state;
  if(resume){
    state=JSON.parse(fs.readFileSync(file,'utf8'));
    if(state.schema!==1||state.binding!==binding)throw Error('Resume inputs changed. Keep this run and start a new one; do not overwrite its checkpoint.');
  }else{
    if(fs.existsSync(file))throw Error('This run already has a checkpoint. Resume it explicitly.');
    state={schema:1,binding,inputs,createdAt:new Date().toISOString(),boards:{},checks:{},complete:false};
    atomicJSON(file,state);
  }
  return {state,file,save(){atomicJSON(file,state);}};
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
