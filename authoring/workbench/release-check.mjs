/** One release gate: tests, browser journeys, dependency audit, exact-commit archive. */
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {spawnSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import {sourceState,verifyReport,hash} from './release-tools.mjs';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../..');
const args=process.argv.slice(2),value=flag=>{const i=args.indexOf(flag);return i<0?null:args[i+1];};
if(value('--verify')){console.log(JSON.stringify(verifyReport(JSON.parse(fs.readFileSync(value('--verify'))),root),null,2));}
else{
 const output=path.resolve(value('--out')||'work/release-check/report.json'),logs=path.join(path.dirname(output),'logs');fs.mkdirSync(logs,{recursive:true});
 const report={schema:1,status:'running',startedAt:new Date().toISOString(),source:null,checks:[]};
 const run=(name,command)=>{
  console.log('Checking '+name+'…');const startedAt=new Date().toISOString(),attempts=[];let result,content;
  for(let attempt=1;attempt<=3;attempt++){
   result=spawnSync(command[0],command.slice(1),{cwd:root,encoding:'utf8',maxBuffer:20*1024*1024});content=(result.stdout||'')+(result.stderr||'')+(result.error?String(result.error):'');
   const log=path.join(logs,name+'-attempt-'+attempt+'.log');fs.writeFileSync(log,content);attempts.push({attempt,exitCode:result.status??1,log,logSHA256:hash(content)});
   const transientAudit=['runtime-dependencies','dependencies'].includes(name)&&result.status!==0&&/npm warn audit (429|502|503|504)|\b(EAI_AGAIN|ECONNRESET|ETIMEDOUT)\b/.test(result.stderr||'');
   if(!transientAudit||attempt===3)break;
   console.log('Retrying '+name+' after transient audit connection failure (attempt '+attempt+').');
   Atomics.wait(new Int32Array(new SharedArrayBuffer(4)),0,0,attempt*2000);
  }
  const log=path.join(logs,name+'.log');fs.writeFileSync(log,content);
  report.checks.push({name,command,startedAt,finishedAt:new Date().toISOString(),exitCode:result.status??1,log,logSHA256:hash(content),attempts});
  if(result.status!==0)throw Error(name+' failed; see '+log);
  return result.stdout;
 };
 try{
  report.source=sourceState(root);
  run('startup',['npm','run','startup']);
  run('tests',['npm','test']);
  run('browser',['npm','run','test:browser']);
  if(fs.existsSync(path.join(root,'runtime/package.json'))){run('hosting-build',['npm','run','hosting:build']);run('storage',['npm','run','test:storage']);run('runtime-security',['npm','--prefix','runtime','test']);run('runtime-dependencies',['npm','audit','--prefix','runtime','--audit-level=high','--json']);}
  run('dependencies',['npm','audit','--audit-level=high','--json']);
  run('links',['node','authoring/workbench/site-links.mjs']);
  const archive=path.resolve(value('--archive')||path.join(os.tmpdir(),'career-'+report.source.commit+'.tar.gz'));
  report.package=JSON.parse(run('package',['python',(JSON.parse(fs.readFileSync(path.join(root,'.openai/hosting.json'))).static?'authoring/workbench/package-site.py':'authoring/workbench/package-runtime.py'),'--out',archive]));
  const after=sourceState(root);if(after.commit!==report.source.commit||after.fingerprint!==report.source.fingerprint)throw Error('Source changed while checks were running.');
  report.status='passed';
 }catch(error){report.status='failed';report.error=error.message;process.exitCode=1;}
 report.finishedAt=new Date().toISOString();fs.writeFileSync(output,JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify({status:report.status,commit:report.source?.commit||null,report:output,...(report.error?{error:report.error}:{})}));
}
