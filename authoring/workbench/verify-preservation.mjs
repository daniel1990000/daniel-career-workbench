import fs from 'node:fs';
import path from 'node:path';
import {createHash} from 'node:crypto';
import {fileURLToPath} from 'node:url';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../..');
const baseline=JSON.parse(fs.readFileSync(path.join(root,'ops/career-baseline.json')));
const allowed=new Set(['dist/index.html','dist/career-ops.html']);
let unchanged=0,changed=0;
for(const [name,digest]of Object.entries(baseline.files)){
  const bytes=fs.readFileSync(path.join(root,name));
  if(createHash('sha256').update(bytes).digest('hex')===digest)unchanged++;
  else if(allowed.has(name))changed++;
  else throw Error('Unexpected original published-file change: '+name);
}
for(const name of ['dist/workbench.html','dist/workbench-core.js','dist/workbench.js','dist/workbench.css'])if(!fs.existsSync(path.join(root,name)))throw Error('Missing new application file: '+name);
const hosting=JSON.parse(fs.readFileSync(path.join(root,'.openai/hosting.json')));
if(hosting.project_id!==baseline.siteProjectId||hosting.static.directory!=='dist')throw Error('Existing Site identity or storage configuration changed.');
console.log(JSON.stringify({status:'passed',baselineVersion:baseline.siteVersion,unchangedOriginalFiles:unchanged,allowedNavigationChanges:changed,existingDataAndDocumentsUnchanged:true,browserHistory:'Not accessible from this source check; storage keys and browser behavior are covered by regression tests.'}));
