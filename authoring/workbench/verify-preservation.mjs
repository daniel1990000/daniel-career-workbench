import fs from 'node:fs';
import path from 'node:path';
import {createHash} from 'node:crypto';
import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import {verifySavedSnapshot} from '../career-ops/verify-snapshot.mjs';
import {verifyCanonicalPackedReplacement} from './historical-packed-runtime.mjs';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../..');
const baseline=JSON.parse(fs.readFileSync(path.join(root,'ops/career-baseline.json')));
const packedHistoricalFile='dist/search-october16-data.js';
const packedHistoricalKey='OCTOBER16_BATCH';
const allowed=new Set(['dist/index.html','dist/career-ops.html','dist/pr.html']);
// The career discovery renderer is intentionally revised in the authorized
// improvement pass. test-discovery.cjs covers filters, holds, escaping and fallback;
// candidate/application datasets, browser stores and documents stay immutable.
// The current-packet ZIP handler adds an exact-folder route; legacy ZIP and
// all historical asset bytes remain checked by the retained and packet tests.
// The vacancy helper applies closing dates to presentation and leaves stored outcomes intact.
const discoveryUI=new Set(['dist/career-ops.js','dist/app.js','dist/availability.js','dist/pair-zip.js','dist/direct-employer-search-october17.html']);
const savedScan=new Set(['dist/career-ops-data.js','dist/career-ops-report.json']);
let unchanged=0,changed=0,scanChanges=0,uiChanges=0,packedHistoricalChanges=0;
for(const [name,digest]of Object.entries(baseline.files)){
  const bytes=fs.readFileSync(path.join(root,name));
  if(createHash('sha256').update(bytes).digest('hex')===digest)unchanged++;
  else if(name===packedHistoricalFile){
    const legacy=execFileSync('git',['show',`${baseline.nativeSourceCommit}:${name}`],{cwd:root,encoding:'utf8',maxBuffer:4*1024*1024});
    if(createHash('sha256').update(legacy).digest('hex')!==digest)throw Error('Protected Git baseline does not match recorded digest: '+name);
    verifyCanonicalPackedReplacement(bytes.toString('utf8'),legacy,packedHistoricalKey);
    packedHistoricalChanges++;
  }
  else if(allowed.has(name))changed++;
  else if(discoveryUI.has(name))uiChanges++;
  else if(savedScan.has(name))scanChanges++;
  else throw Error('Unexpected original published-file change: '+name);
}
const savedScanVerification=scanChanges?verifySavedSnapshot(root):null;
for(const name of ['dist/workbench.html','dist/workbench-core.js','dist/workbench.js','dist/workbench.css'])if(!fs.existsSync(path.join(root,name)))throw Error('Missing new application file: '+name);
const hosting=JSON.parse(fs.readFileSync(path.join(root,'.openai/hosting.json')));
if(hosting.project_id!==baseline.siteProjectId||!(hosting.static?.directory==='dist'||hosting.d1==='DB'&&hosting.r2==='BUCKET'))throw Error('Existing Site identity or storage configuration changed.');
console.log(JSON.stringify({status:'passed',baselineVersion:baseline.siteVersion,unchangedOriginalFiles:unchanged,allowedNavigationChanges:changed,allowedSavedScanChanges:scanChanges,allowedDiscoveryUIChanges:uiChanges,losslessPackedHistoricalRuntimeChanges:packedHistoricalChanges,savedScanVerification,existingDataAndDocumentsUnchanged:true,browserHistory:'Not accessible from this source check; storage keys and browser behavior are covered by regression tests.'}));
