import fs from 'node:fs';
import path from 'node:path';
import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
export function verifyStartup(root){
 const git=(...args)=>execFileSync('git',args,{cwd:root,encoding:'utf8',stdio:['ignore','pipe','pipe']}).trim();
 const origin=git('remote','get-url','origin');
 if(!/^(https:\/\/github\.com\/|git@github\.com:)daniel1990000\/daniel-career-workbench(?:\.git)?$/.test(origin))throw Error('Wrong repository: expected daniel1990000/daniel-career-workbench. Locate/clone that repository with full history; do not edit the sales checkout.');
 const hosting=JSON.parse(fs.readFileSync(path.join(root,'.openai/hosting.json')));
 if(hosting.project_id!=='appgprj_6aa4df2a84fc819195baef27de76738c'||!(hosting.static?.directory==='dist'||hosting.d1==='DB'&&hosting.r2==='BUCKET'))throw Error('Career Site identity/configuration mismatch.');
 for(const f of ['ops/handover/CONTINUATION-20261104.txt','ops/handover/QUEUE-FOLLOW-THROUGH-20261102.txt','PROJECT_INSTRUCTIONS_V15.md','authoring/WRITING-CHECKLIST.md','authoring/SELECTED-PAYLOAD-PREFLIGHT.md','ops/handover/CONTINUATION-20261101.md','ops/handover/NEXT-CHAT-PROMPT.txt','CURRENT.md','authoring/candidate-profile/index.json','AGENTS.md','README.md','NEXT.md','ops/upstream-lock.json','authoring/current_preferences.md','authoring/Daniel_Spurr_Project_Instructions_v15.md','ops/improvements/WORKFLOW-IMPROVEMENTS.txt'])if(!fs.existsSync(path.join(root,f)))throw Error('Missing required read: '+f);
 if(git('rev-parse','--is-shallow-repository')!=='false')throw Error('Full Git history is required for preservation checks; fetch --unshallow before work.');
 return {repository:origin,checkout:root,head:git('rev-parse','HEAD'),site:hosting.project_id,requiredReads:['ops/handover/CONTINUATION-20261104.txt','ops/handover/QUEUE-FOLLOW-THROUGH-20261102.txt','PROJECT_INSTRUCTIONS_V15.md','authoring/WRITING-CHECKLIST.md','authoring/SELECTED-PAYLOAD-PREFLIGHT.md','ops/handover/CONTINUATION-20261101.md','ops/handover/NEXT-CHAT-PROMPT.txt','CURRENT.md','authoring/candidate-profile/index.json','AGENTS.md','README.md','NEXT.md','ops/upstream-lock.json','ops/handover/HANDOVER.txt'],scope:'Career-only full-time employee roles; Toronto/GTA then Ontario-eligible Canada remote.',history:'Last checkpoint: 265 verified (158 portals +107 Gmail Sent), 38 uncertain excluded. Goal: all184+55=239 source entries, credible evidence-backed matches only; screening is not submission. Read the latest November 4 continuation and reconcile its private archive. AGCO/Altus and other factual/authentication holds remain; both old Dot workers stopped. This source checkout is not the private ledger.',next:'Read the listed files, fetch/reconcile origin and sites, then check upstream metadata before edits. This command changes nothing.'};
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url))console.log(JSON.stringify(verifyStartup(process.cwd()),null,2));
