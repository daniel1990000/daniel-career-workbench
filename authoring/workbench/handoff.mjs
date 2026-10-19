import fs from 'node:fs';
import {loadJobs} from './preparation.mjs';
import path from 'node:path';
import vm from 'node:vm';
import {createHash} from 'node:crypto';
import {createRequire} from 'node:module';
import {fileURLToPath} from 'node:url';
const require=createRequire(import.meta.url),root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../..');
const W=require(path.join(root,'dist/workbench-core.js')),T=require(path.join(root,'dist/tracking.js'));
const html=fs.readFileSync(path.join(root,'dist/workbench.html'),'utf8');
const window={},sources=[];
for(const [,name]of html.matchAll(/<script defer src="([^"]+)"/g)){
  if(['tracking.js','pr-tracking.js','workbench-core.js','workbench.js','cloud-sync.js'].includes(name))continue;
  const bytes=fs.readFileSync(path.join(root,'dist',name));
  vm.runInNewContext(bytes.toString(),{window},{timeout:3000});
  sources.push({path:'dist/'+name,sha256:createHash('sha256').update(bytes).digest('hex')});
}
const args=process.argv.slice(2),value=flag=>{const i=args.indexOf(flag);return i<0?null:args[i+1];};
const jobs=loadJobs(),uid=value('--uid'),asOf=value('--as-of')||W.today();
let items;
if(uid){const job=jobs.find(j=>j.uid===uid);if(!job)throw Error('Unknown vacancy UID');items=[{job,task:'Review this exact vacancy',issues:[],gap:job.gap}];}
else{const plan=W.plan(jobs,window.CAREER_SCOPE,{},T,{asOf});items=plan.actions.slice(0,5);}
const result=W.packet(items,{asOf,scanMeta:window.CAREER_OPS_DATA?.meta});
result.applicationHistory='Browser application records were not supplied. Check the current dashboard before treating any role as unsubmitted.';
result.sourceFiles=sources;
for(const name of ['CURRENT.md','authoring/candidate-profile/index.json','AGENTS.md','authoring/current_preferences.md','authoring/Daniel_Spurr_Project_Instructions_v15.md'])result.sourceFiles.push({path:name,sha256:createHash('sha256').update(fs.readFileSync(path.join(root,name))).digest('hex')});
result.packetHash=createHash('sha256').update(JSON.stringify(result)).digest('hex');
const out=value('--out');if(out){fs.mkdirSync(path.dirname(path.resolve(out)),{recursive:true});fs.writeFileSync(out,JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify({out,cases:result.cases.length,packetHash:result.packetHash}));}else process.stdout.write(JSON.stringify(result,null,2)+'\n');
