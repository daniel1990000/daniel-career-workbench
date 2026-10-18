/** Retained-input scanner benchmark. All source-network calls are replaced in disposable copies. */
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import {fileURLToPath} from 'node:url';
import {createHash} from 'node:crypto';
import {gunzipSync} from 'node:zlib';
import {spawnSync,execFileSync} from 'node:child_process';
import {performance} from 'node:perf_hooks';
import {scannerSemantics} from './benchmark-semantics.mjs';

const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../..');
const arg=flag=>{const i=process.argv.indexOf(flag);return i<0?null:process.argv[i+1];};
const out=path.resolve(arg('--out')||path.join(root,'ops/benchmark-20261017/results.json'));
const repeats=Number(arg('--repeats')||5),delayMs=Number(arg('--delay-ms')||25),interruptAfter=120;
if(!Number.isInteger(repeats)||repeats<3||repeats>9||!Number.isFinite(delayMs)||delayMs<0||delayMs>100)throw Error('Invalid bounded benchmark options');
const digest=bytes=>createHash('sha256').update(bytes).digest('hex');
const read=(ref,name)=>ref==='working'?fs.readFileSync(path.join(root,name)):execFileSync('git',['show',ref+':'+name],{cwd:root,maxBuffer:20e6});
const baseline='97a7c18dfdd3b9a4b53af404de6d902f7d46b70d',released='b6a8364017a65137e5910474a47836fdda57408e',v36='d5170ea3fca64870065ea93e69955360b446c4f1';
const capture='authoring/career-ops/runs/2026-10-16T01-31-53-184Z/boards.json.gz';
const captureBytes=fs.readFileSync(path.join(root,capture)),boards=gunzipSync(captureBytes);
const saved=JSON.parse(fs.readFileSync(path.join(root,'dist/career-ops-report.json')));
const sourceFiles=['data.js','pr-data.js','availability-data.js','search-october06-data.js','search-october06-overlay.js','search-october10-data.js','search-october10-overlay.js','search-october13-data.js','search-october13-overlay.js','search-october16-data.js','search-october16-overlay.js','search-october17-data.js','search-october17-overlay.js','search-october18-overlay.js'];
const temporary=fs.mkdtempSync(path.join(os.tmpdir(),'career-paired-benchmark-'));
const records=[],parity=[];
const recoveryOnly=process.argv.includes('--recovery-audit-only'),diagnostic=process.argv.includes('--diagnostic'),profile=process.argv.includes('--profile');
const reduced=scannerSemantics;
const wrapper=`import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {identity} from '../core.mjs';
export {resolveAtsApi} from './liveness-api-original.mjs';
const here=path.dirname(fileURLToPath(import.meta.url));
const fixture=JSON.parse(fs.readFileSync(path.join(here,'../fixture-checks.json')));
const map=new Map();for(const row of fixture){const key=identity(row.url),old=map.get(key);if(old&&old.result!==row.result)throw Error('Conflicting retained fixture');map.set(key,row);}
let calls=0;
export async function checkLivenessViaApi(url){
 const n=++calls;fs.appendFileSync(process.env.CAREER_BENCH_LOG,JSON.stringify({phase:'attempt',url})+'\\n');
 if(n>Number(process.env.CAREER_BENCH_FAIL_AFTER||Infinity))throw Error('Deliberate offline benchmark interruption');
 await new Promise(resolve=>setTimeout(resolve,Number(process.env.CAREER_BENCH_DELAY_MS||0)));
 const row=map.get(identity(url));const result=row?{result:row.result,reason:row.reason}:{result:'uncertain',reason:'No retained fixture for this URL; no network request made'};
 fs.appendFileSync(process.env.CAREER_BENCH_LOG,JSON.stringify({phase:'complete',url,result:result.result})+'\\n');return result;
}
`;
function fixture(arm,ref,trial){
  const dir=path.join(temporary,arm+'-'+trial),ops=path.join(dir,'authoring/career-ops');
  fs.mkdirSync(path.join(dir,'dist'),{recursive:true});fs.mkdirSync(ops,{recursive:true});
  for(const f of sourceFiles)fs.copyFileSync(path.join(root,'dist',f),path.join(dir,'dist',f));
  fs.cpSync(path.join(root,'authoring/career-ops/vendor'),path.join(ops,'vendor'),{recursive:true});
  fs.renameSync(path.join(ops,'vendor/liveness-api.mjs'),path.join(ops,'vendor/liveness-api-original.mjs'));
  fs.writeFileSync(path.join(ops,'vendor/liveness-api.mjs'),wrapper);
  for(const f of ['refresh.mjs','core.mjs','upstream.json','config.json'])fs.writeFileSync(path.join(ops,f),read(ref,'authoring/career-ops/'+f));
  // The working scanner also derives a separate review layer. Keep its exact
  // modules and evidence bindings in the disposable fixture, without live fetches.
  if(ref==='working'){
    for(const f of ['review.mjs','review-evidence.json'])fs.copyFileSync(path.join(root,'authoring/career-ops',f),path.join(ops,f));
    fs.mkdirSync(path.join(dir,'authoring/workbench'),{recursive:true});
    fs.copyFileSync(path.join(root,'authoring/workbench/packed-runtime.mjs'),path.join(dir,'authoring/workbench/packed-runtime.mjs'));
    const evidence=JSON.parse(fs.readFileSync(path.join(ops,'review-evidence.json')));
    for(const file of Object.keys(evidence.source_hashes||{})){
      const target=path.join(dir,file);fs.mkdirSync(path.dirname(target),{recursive:true});fs.copyFileSync(path.join(root,file),target);
    }
  }
  if(profile){let code=fs.readFileSync(path.join(ops,'refresh.mjs'),'utf8');for(const [needle,name]of [["const { rows, audit }",'dashboard-start'],["const resumeIndex",'dashboard-end'],["const checkpoint=",'hashing-start'],["if(checkpoint.state.complete)",'hashing-end'],["if (cacheFile) {",'capture-parse-start'],["fs.writeFileSync(path.join(runDir, 'boards.json')",'capture-parse-end'],["const tasks =",'identity-start'],["const checks =",'availability-start'],["const { leads, decisions }",'discovery-start'],["const output =",'output-start']])code=code.replace(needle,"globalThis.careerPhase?.('"+name+"');\n"+needle);fs.writeFileSync(path.join(ops,'refresh.mjs'),code);}
  if(ref!==baseline)fs.writeFileSync(path.join(ops,'checkpoint.mjs'),read(ref,'authoring/career-ops/checkpoint.mjs'));
  fs.writeFileSync(path.join(ops,'fixture-checks.json'),JSON.stringify(saved.checks));
  fs.writeFileSync(path.join(dir,'boards.json'),boards);
  fs.mkdirSync(path.join(dir,'authoring/search_october06_full'),{recursive:true});
  fs.copyFileSync(path.join(root,'authoring/search_october06_full/reviewed-decisions.json'),path.join(dir,'authoring/search_october06_full/reviewed-decisions.json'));
  fs.symlinkSync(path.join(root,'node_modules'),path.join(dir,'node_modules'),'dir');
  return dir;
}
function execute(dir,{failure=false,resume=null,delay=delayMs}={}){
  const log=path.join(dir,'calls.jsonl'),ops=path.join(dir,'authoring/career-ops');
  const args=[...(profile?['--import',path.join(root,'authoring/workbench/profile.mjs')]:[]),path.join(ops,'refresh.mjs'),'--scan-cache',path.join(dir,'boards.json')];
  if(resume)args.push('--resume',resume);
  const start=performance.now();
  const run=spawnSync(process.execPath,args,{cwd:dir,encoding:'utf8',maxBuffer:3e6,timeout:45000,env:{...process.env,CAREER_PROFILE_OUT:profile?path.join(root,'work/benchmark/profile-'+path.basename(dir)+'.json'):'',CAREER_BENCH_LOG:log,CAREER_BENCH_DELAY_MS:String(delay),CAREER_BENCH_FAIL_AFTER:failure?String(interruptAfter):'Infinity'},stdio:['ignore','pipe','pipe']});
  const elapsedMs=performance.now()-start;
  if(failure){if(run.status===0||!run.stderr.includes('Deliberate offline benchmark interruption'))throw Error('Expected deliberate interruption was not observed: '+run.stderr);}
  else if(run.status!==0)throw Error('Benchmark command failed: '+run.stderr);
  return {elapsedMs,exitCode:run.status};
}
function metrics(dir){const calls=fs.readFileSync(path.join(dir,'calls.jsonl'),'utf8').trim().split('\n').filter(Boolean).map(s=>JSON.parse(s));return {attempts:calls.filter(c=>c.phase==='attempt').length,completed:calls.filter(c=>c.phase==='complete').length};}
let expected=null;
try{
  const recoveryAudit=[];if(profile)fs.mkdirSync(path.join(root,'work/benchmark'),{recursive:true});
  for(const [arm,ref]of (profile?[]:[['v35',released],['v36',v36],['candidate','working']])){
    const dir=fixture(arm,ref,'recovery-audit');execute(dir,{delay:0});
    const ops=path.join(dir,'authoring/career-ops'),runs=path.join(ops,'runs'),resume=path.join(runs,fs.readdirSync(runs)[0]),file=path.join(resume,'checkpoint.json');
    let state=JSON.parse(fs.readFileSync(file));state.complete=false;fs.writeFileSync(file,JSON.stringify(state));
    const before=JSON.parse(fs.readFileSync(path.join(dir,'dist/career-ops-report.json')));
    execute(dir,{resume,delay:0});
    const after=JSON.parse(fs.readFileSync(path.join(dir,'dist/career-ops-report.json')));
    const datesRetained=before.checks.every((row,i)=>row.checked_at===after.checks[i].checked_at);
    state=JSON.parse(fs.readFileSync(file));state.complete=false;
    const key=Object.keys(state.checks)[0],original=state.schema===2?null:state.checks[key].rows[0].result;
    if(state.schema===2){const target=path.join(resume,'checkpoint-results',state.checks[key].file),entry=JSON.parse(fs.readFileSync(target));entry.value.rows[0].result=entry.value.rows[0].result==='expired'?'active':'expired';fs.writeFileSync(target,JSON.stringify(entry));fs.writeFileSync(file,JSON.stringify(state));}else{state.checks[key].rows[0].result=original==='expired'?'active':'expired';fs.writeFileSync(file,JSON.stringify(state));}
    let tamperRejected=false,detail=null;
    try{execute(dir,{resume,delay:0});}catch(error){tamperRejected=/Retained availability hash changed/.test(error.message);detail=error.message.split('\n').find(s=>s.includes('Retained availability hash changed'))||error.message.slice(0,200);}
    recoveryAudit.push({arm,datesRetained,tamperRejected,detail});fs.rmSync(dir,{recursive:true,force:true});
  }
  for(const scenario of recoveryOnly?[]:diagnostic?['continuous']:['continuous','interrupted'])for(let trial=0;trial<(diagnostic?1:repeats);trial++){
    const arms=[['v34',baseline],['v35',released],['v36',v36],['candidate','working']];
    if(trial%2)arms.reverse();
    for(const [arm,ref]of arms){
      const dir=fixture(arm,ref,scenario+'-'+trial);
      let elapsedMs=0,resumeMs=null,interruptedMs=null;
      if(scenario==='interrupted'){
        interruptedMs=execute(dir,{failure:true}).elapsedMs;elapsedMs+=interruptedMs;
        let resume=null;
        if(ref!==baseline){
          const ops=path.join(dir,'authoring/career-ops'),runs=path.join(ops,'runs');
          resume=path.join(runs,fs.readdirSync(runs)[0]);
          // The interrupted child exited and settled its tasks. A real killed owner
          // needs process reconciliation before this stale-lock removal.
          fs.rmSync(path.join(ops,'.refresh.lock'),{recursive:true,force:true});
        }
        resumeMs=execute(dir,{resume}).elapsedMs;elapsedMs+=resumeMs;
      }else elapsedMs=execute(dir).elapsedMs;
      const output=JSON.parse(fs.readFileSync(path.join(dir,'dist/career-ops-report.json')));
      const semantic=reduced(output);if(diagnostic){const d=path.join(root,'work/benchmark');fs.mkdirSync(d,{recursive:true});fs.writeFileSync(path.join(d,arm+'-semantic.json'),JSON.stringify(semantic,null,2));}const semanticHash=digest(JSON.stringify(semantic));
      if(expected===null)expected=semanticHash;
      parity.push({arm,scenario,trial,passed:semanticHash===expected,semanticHash});
      records.push({arm,scenario,trial,elapsedMs,resumeMs,interruptedMs,...metrics(dir),output:{records:output.meta.records,boards:output.meta.boards,postings:output.meta.postings,leads:output.meta.leads,checked:output.meta.checked,conclusive:output.meta.conclusive,uncertain:output.meta.uncertain},semanticHash});
      process.stderr.write(JSON.stringify({arm,scenario,trial,elapsedMs:Math.round(elapsedMs),...metrics(dir)})+'\n');
      fs.rmSync(dir,{recursive:true,force:true});
    }
  }
  const median=a=>{const s=a.toSorted((x,y)=>x-y);return s[Math.floor(s.length/2)];};
  const summary=[];
  for(const arm of ['v34','v35','v36','candidate'])for(const scenario of ['continuous','interrupted']){
    const group=records.filter(r=>r.arm===arm&&r.scenario===scenario),times=group.map(r=>r.elapsedMs);if(!group.length)continue;
    summary.push({arm,scenario,runs:group.length,medianMs:median(times),minMs:Math.min(...times),maxMs:Math.max(...times),attempts:group[0].attempts,completed:group[0].completed});
  }
  const result={schema:1,recordedAt:new Date().toISOString(),measurementScope:'Complete child scanner commands, including startup, input read, discovery, checks, checkpoint writes and output serialization. Fixture setup and result analysis excluded and timed separately by host.',limits:['All API results are retained fixtures, not fresh vacancy observations.','Each completed fixture API call has an explicitly injected delay; elapsed differences are not measured live network speedups.','No models, applications, messages or original live records are changed.','Timing does not measure human review, job outcomes, tokens or provider cost.','Disposable working fixtures include current review derivation and its source bindings, but not the full historical capture index; prior timing results are not updated by a recovery audit.'],source:{baseline,released,v36,candidateBase:execFileSync('git',['rev-parse','HEAD'],{cwd:root,encoding:'utf8'}).trim(),capture,captureSha256:digest(captureBytes),data:sourceFiles.map(f=>({path:'dist/'+f,sha256:digest(fs.readFileSync(path.join(root,'dist',f)))})),candidateFiles:['refresh.mjs','core.mjs','checkpoint.mjs'].map(f=>({path:'authoring/career-ops/'+f,sha256:digest(fs.readFileSync(path.join(root,'authoring/career-ops',f)))}))},protocol:{repeats,delayMs,interruptAfter,order:'Alternate v34/v35/v36/candidate ordering each trial; continuous then interrupted.',nativeNetworkRequests:0},summary,recoveryAudit,parity:{passed:parity.every(x=>x.passed),comparisons:parity.length,records:parity},records,providerTokens:null,providerCost:null};
  fs.mkdirSync(path.dirname(out),{recursive:true});fs.writeFileSync(out,JSON.stringify(result,null,2)+'\n');
  console.log(JSON.stringify({out,summary,recoveryAudit,semanticParity:result.parity},null,2));
  if(!profile&&(!result.parity.passed||!recoveryAudit.find(r=>r.arm==='candidate')?.tamperRejected||!recoveryAudit.find(r=>r.arm==='candidate')?.datesRetained))process.exitCode=1;
}finally{fs.rmSync(temporary,{recursive:true,force:true});}
