/** Validate immutable profile versions against retained original source bytes. */
import fs from 'node:fs';
import path from 'node:path';
import {createHash} from 'node:crypto';
import {fileURLToPath} from 'node:url';
import {execFileSync} from 'node:child_process';
export const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../..');
export const sha256=value=>createHash('sha256').update(value).digest('hex');
const relative=value=>typeof value==='string'&&!path.isAbsolute(value)&&!value.split(/[\\/]/).includes('..');
export function loadProfile(base=root){
 const indexPath='authoring/candidate-profile/index.json',index=JSON.parse(fs.readFileSync(path.join(base,indexPath)));
 if(index.schema!==1||!Array.isArray(index.versions)||new Set(index.versions.map(v=>v.id)).size!==index.versions.length)throw Error('Invalid candidate profile index.');
 if(fs.existsSync(path.join(base,'.git')))for(const ref of ['HEAD','HEAD^']){
  let old;try{old=JSON.parse(execFileSync('git',['show',ref+':'+indexPath],{cwd:base,encoding:'utf8',stdio:['ignore','pipe','ignore']}));}catch{continue;}
  for(const entry of old.versions||[])if(!index.versions.some(v=>JSON.stringify(v)===JSON.stringify(entry)))throw Error('Profile history cannot remove or replace a committed version: '+entry.id);
 }
 if(index.current!==index.versions.at(-1)?.id)throw Error('Current profile must select the latest appended version.');
 let current,previous;
 for(const version of index.versions){
  if(!relative(version.reference))throw Error('Invalid profile version path.');
  const bytes=fs.readFileSync(path.join(base,version.reference));
  if(sha256(bytes)!==version.sha256)throw Error('Profile version changed; append a new version: '+version.id);
  if(fs.existsSync(path.join(base,'.git'))){
   const additions=execFileSync('git',['log','--all','--diff-filter=A','--format=%H','--',version.reference],{cwd:base,encoding:'utf8'}).trim().split('\n').filter(Boolean);
   if(additions.length){const frozen=execFileSync('git',['show',additions.at(-1)+':'+version.reference],{cwd:base});if(sha256(frozen)!==version.sha256)throw Error('Previously committed profile versions are immutable: '+version.id);}
  }
  const profile=JSON.parse(bytes);
  if(profile.schema!==1||profile.version!==version.id||!Array.isArray(profile.facts)||!Array.isArray(profile.sources)||!Array.isArray(profile.unknowns)||!Array.isArray(profile.supersessions))throw Error('Invalid candidate profile version.');
  const sources=new Map();
  for(const source of profile.sources){
   if(sources.has(source.id)||!relative(source.reference))throw Error('Invalid candidate source identity.');
   const original=fs.readFileSync(path.join(base,source.reference));
   if(sha256(original)!==source.sha256)throw Error('Original profile source changed: '+source.reference);
   sources.set(source.id,source);
  }
  const ids=new Set();
  for(const fact of profile.facts){
   if(ids.has(fact.id)||!fact.sourceIds?.length||fact.sourceIds.some(id=>!sources.has(id)))throw Error('Candidate fact needs unique identity and original sources.');
   ids.add(fact.id);
   if(fact.binding){
    const source=sources.get(fact.binding.sourceId);if(!source||!fact.sourceIds.includes(source.id)||!Array.isArray(fact.binding.path))throw Error('Invalid fact source selector.');
    let value=JSON.parse(fs.readFileSync(path.join(base,source.reference),'utf8'));
    for(const key of fact.binding.path)value=key==='$json'?JSON.parse(value):value?.[key];
    if(JSON.stringify(value)!==JSON.stringify(fact.value))throw Error('Candidate fact differs from original source: '+fact.id);
   }
   if(fact.setting){const [group,key]=fact.setting.split('.');if(!['profile','rules'].includes(group)||JSON.stringify(profile.defaults[group]?.[key])!==JSON.stringify(fact.value))throw Error('Candidate default differs from sourced fact: '+fact.id);}
  }
  for(const [group,values]of Object.entries({profile:profile.defaults.profile,rules:profile.defaults.rules}))for(const key of Object.keys(values))if(!profile.facts.some(f=>f.setting===group+'.'+key))throw Error('Unsourced candidate default: '+group+'.'+key);
  for(const missing of profile.unknowns)if(!missing.id||!missing.question||!missing.when||!missing.sourceIds?.length||missing.sourceIds.some(id=>!sources.has(id)))throw Error('Missing-information item needs its scope and sources.');
  for(const change of profile.supersessions){
   const legacy=typeof change.field==='string'&&sources.has(change.sourceId)&&Object.hasOwn(change,'previous')&&Object.hasOwn(change,'current')&&profile.facts.some(f=>f.id===({UHNimmunizationfuturecommitment:'uhnImmunizationCompliance'}[change.field]||change.field)&&JSON.stringify(f.value)===JSON.stringify(change.current));
   if(!legacy&&(!ids.has(change.factId)||!sources.has(change.originalSourceId)||!Array.isArray(change.staleText)||!change.staleText.length))throw Error('Invalid candidate fact correction.');
  }
  if(previous)for(const fact of profile.facts){const old=previous.facts.find(f=>f.id===fact.id);if(old&&JSON.stringify(old.value)!==JSON.stringify(fact.value)&&!profile.supersessions.some(c=>(c.factId===fact.id&&JSON.stringify(c.oldValue)===JSON.stringify(old.value)&&JSON.stringify(c.newValue)===JSON.stringify(fact.value))||(c.field===fact.id&&JSON.stringify(c.current)===JSON.stringify(fact.value)&&sources.has(c.sourceId))))throw Error('Changed candidate fact needs an explicit dependency correction: '+fact.id);}
  if(version.id===index.current)current={...profile,reference:version.reference,sha256:version.sha256,indexSha256:sha256(fs.readFileSync(path.join(base,indexPath)))};
  previous=profile;
 }
 if(!current)throw Error('Current candidate profile version is missing.');
 return current;
}
export function writeProfile({check=false,base=root}={}){
 const profile=loadProfile(base);
 const output='(function(root,data){if(typeof module===\'object\'&&module.exports)module.exports=data;else root.CAREER_CANDIDATE_PROFILE=data;})(typeof window!==\'undefined\'?window:this,'+JSON.stringify(profile).replace(/</g,'\\u003c')+');\n';
 const target=path.join(base,'dist/candidate-profile-data.js');
 if(check){if(!fs.existsSync(target)||fs.readFileSync(target,'utf8')!==output)throw Error('Current candidate profile is stale. Run npm run profile:build.');}
 else fs.writeFileSync(target,output);
 const month=new Intl.DateTimeFormat('en-CA',{month:'long',year:'numeric',timeZone:'UTC'}).format(new Date(profile.defaults.profile.workPermitExpiryMonth+'-01T12:00:00Z'));
 const guidance='<!-- current-profile-guidance:start --><p data-candidate-guidance><strong>Permit expiry: '+month+'.</strong> Exact expiry: '+(profile.defaults.profile.workPermitExpiryDate||'see profile')+'. See the current profile for confirmed conditions. Check the time needed for qualifying work and any immigration pathway against current official requirements. <a href="application-settings.html#profile-questions">Current profile and missing details</a>.</p><!-- current-profile-guidance:end -->';
 const summary='<!-- current-profile-summary:start --><p class="wb-small" id="current-profile-summary">Current sourced profile '+profile.version+'. Open work permit, expiry month '+month+'; immediate availability. Annual CAD base '+(profile.defaults.rules.minimumExclusive?'above ':'at least ')+profile.defaults.rules.minimumBaseCAD.toLocaleString('en-CA')+'. Preferred '+profile.defaults.rules.preferredBaseFromCAD.toLocaleString('en-CA')+'–'+profile.defaults.rules.preferredBaseTargetCAD.toLocaleString('en-CA')+'+, with no upper cap. Saved browser edits are retained; differences need reconciliation before reuse.</p><!-- current-profile-summary:end -->';
 for(const [file,pattern,replacement]of [['dist/index.html',/<!-- current-profile-guidance:start -->[\s\S]*?<!-- current-profile-guidance:end -->/,guidance],['dist/application-settings.html',/<!-- current-profile-summary:start -->[\s\S]*?<!-- current-profile-summary:end -->/,summary]]){
  const original=fs.readFileSync(path.join(base,file),'utf8');if(!pattern.test(original))throw Error('Missing current profile guidance marker: '+file);
  const rendered=original.replace(pattern,replacement);
  if(check){if(rendered!==original)throw Error('Current profile guidance is stale: '+file);}
  else fs.writeFileSync(path.join(base,file),rendered);
 }
 return {version:profile.version,facts:profile.facts.length,unknowns:profile.unknowns.length,sources:profile.sources.length};
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url))console.log(JSON.stringify(writeProfile({check:process.argv.includes('--check')})));
