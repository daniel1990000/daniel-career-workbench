import fs from 'node:fs';import path from 'node:path';import vm from 'node:vm';import{createHash}from'node:crypto';import{fileURLToPath}from'node:url';
import{originalRuntime,buildRuntime}from'./build-runtime.mjs';import{packWindow}from'./packed-runtime.mjs';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../..'),hash=x=>createHash('sha256').update(x).digest('hex');
export function buildBrowse(base=root){
 const {window:w}=originalRuntime(base),daily=buildRuntime(base),sources={};
 for(const name of ['ranked-jobs-data.js','to-apply-matches.js','application-activity-data.js']){const bytes=fs.readFileSync(path.join(base,'dist',name));sources[name]=hash(bytes);vm.runInNewContext(bytes.toString(),{window:w});}
 const groups=['jobs','history','held','completed','imports','additions','weekend','blue','expansion','september26','october05','october06','october10','october13','october16','october17','reviewed','october22'],full=new Map();
 for(const group of groups)for(const j of w.CAREER_DATA[group]||[])full.set(j.uid,{...j,...w.CAREER_SCOPE.annotations?.[j.uid],...(daily.workflow[j.uid]?{workflow:daily.workflow[j.uid]}:{})});
 const omitted=new Set(['resume','letter','raw_research','requirements','duties','evidence','score_reason','form_note','application_note','document_note','source_urls','teer_note','notes_path','api_check']);
 const compact=j=>{const value=Object.fromEntries(Object.entries(j).filter(([key])=>!omitted.has(key)));value.browseSearch=[j.employer,j.title,j.location,j.lane,j.requirements,j.duties,j.gap,j.reason,j.pay,j.requisition,j.id,j.prior_id,j.ref,j.claude_ref,j.decision,j.existing_record,j.packet_number,j.cohort].filter(Boolean).join(' ').toLowerCase();if(j.raw_research?._sector)value.raw_research={_sector:j.raw_research._sector};return value;};
 const data={...w.CAREER_DATA};for(const group of groups)data[group]=(data[group]||[]).map(j=>compact(full.get(j.uid)));
 const outputs={},roles={},leads={},ids=[...full.keys()],audits={};
 for(const key of Object.keys(data))if(key==='audit'||key.endsWith('_audit')){audits[key]=data[key];data[key]=[];}const auditText=JSON.stringify(audits)+'\n',auditFile='browse-details/'+hash(auditText).slice(0,24)+'.json';outputs[auditFile]=auditText;
 for(let i=0;i<ids.length;i+=32){const chunk=Object.fromEntries(ids.slice(i,i+32).map(id=>[id,full.get(id)])),text=JSON.stringify(chunk)+'\n',name='browse-details/'+hash(text).slice(0,24)+'.json';outputs[name]=text;for(const id of Object.keys(chunk))roles[id]=name;}
 const hunt={...w.CAREER_HUNT,leads:w.CAREER_HUNT.leads.map(lead=>{const text=JSON.stringify(lead)+'\n',name='browse-details/lead-'+hash(text).slice(0,24)+'.json';outputs[name]=text;leads[lead.key]=name;const review=Object.fromEntries(['decision','priority','reason','biggestGap','nextAction','sourceLimit','reviewDepth'].filter(k=>lead.review&&Object.hasOwn(lead.review,k)).map(k=>[k,lead.review[k]]));return {...lead,review};})};
 const payload={VACANCY_AUDIT:{records:{}},CAREER_DATA:data,CAREER_SCOPE:w.CAREER_SCOPE,CAREER_HUNT:hunt,CAREER_BROWSE_MATCHES:w.CAREER_BROWSE_MATCHES,CAREER_APPLICATION_ACTIVITY:w.CAREER_APPLICATION_ACTIVITY,OCTOBER13_BATCH:{existing_updates:w.OCTOBER13_BATCH?.existing_updates||{},selection_order:w.OCTOBER13_BATCH?.selection_order||{}},CAREER_BROWSE_INDEX:{schema:1,roles,leads,sources,records:ids.length,auditFile}};const archiveText=JSON.stringify({...data,...audits})+'\n',archiveFile='browse-details/'+hash(archiveText).slice(0,24)+'.json';outputs[archiveFile]=archiveText;payload.CAREER_BROWSE_INDEX.archiveFile=archiveFile;
 const active=new Set([...(w.CAREER_SCOPE.active_uids||[]),...(w.CAREER_SCOPE.hold_uids||[]),...Object.keys(w.CAREER_BROWSE_MATCHES?.rankings||{}),...Object.values(w.CAREER_BROWSE_MATCHES?.byKey||{})]);
 const tracking=['uid','id','employer','title','url','application_url','requisition','initial_record','initial_stage','legacy_pr_id','done_marked_at','packet','resume_path','letter_path','kind','cohort','location','lane','checked','state','scope_decision'];
 for(const group of groups)data[group]=data[group].map(j=>active.has(j.uid)?j:{...Object.fromEntries(tracking.filter(k=>Object.hasOwn(j,k)).map(k=>[k,j[k]])),...(j.vacancy_audit?{vacancy_audit:{state:j.vacancy_audit.state,checked_at:j.vacancy_audit.checked_at,checked_date:j.vacancy_audit.checked_date}}:{})});
 outputs['browse-index.js']='(()=>{const values='+JSON.stringify(payload).replace(/</g,'\\u003c')+';for(const key of Object.keys(values))window[key]=values[key];})();\n';
 return {outputs,full,hunt:w.CAREER_HUNT,stats:{records:ids.length,leads:hunt.leads.length,indexBytes:Buffer.byteLength(outputs['browse-index.js']),detailFiles:Object.keys(outputs).length-1}};
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){
 const result=buildBrowse(),check=process.argv.includes('--check');
 for(const [name,text]of Object.entries(result.outputs)){const file=path.join(root,'dist',name);if(check){if(!fs.existsSync(file)||fs.readFileSync(file,'utf8')!==text)throw Error('Browse index/details are stale: '+name);}else{fs.mkdirSync(path.dirname(file),{recursive:true});fs.writeFileSync(file,text);}}
 if(!check){const keep=new Set(Object.keys(result.outputs));for(const name of fs.readdirSync(path.join(root,'dist/browse-details')))if(!keep.has('browse-details/'+name))fs.unlinkSync(path.join(root,'dist/browse-details',name));}
 console.log(JSON.stringify(result.stats));
}
