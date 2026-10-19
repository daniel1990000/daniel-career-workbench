/** Field-preservation audit against retained role records, separate from writer-generated wording. */
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),crypto=require('node:crypto');
const root=path.resolve(__dirname,'../..'),W=require('../../dist/workbench-core.js'),T=require('../../dist/tracking.js');
const at=process.argv.indexOf('--out'),out=path.resolve(at<0?'ops/benchmark-20261017/quality.json':process.argv[at+1]);
const window={},html=fs.readFileSync(root+'/dist/workbench.html','utf8'),sources=[];
for(const [,name]of html.matchAll(/<script defer src="([^"]+)"/g)){
 if(['tracking.js','pr-tracking.js','workbench-core.js','workbench.js','cloud-sync.js'].includes(name))continue;
 const bytes=fs.readFileSync(root+'/dist/'+name);sources.push({path:'dist/'+name,sha256:crypto.createHash('sha256').update(bytes).digest('hex')});vm.runInNewContext(bytes.toString(),{window},{timeout:3000});
}
const jobs=W.rows(window.CAREER_DATA,window.CAREER_SCOPE),scope=window.CAREER_SCOPE,ids=new Set([...scope.active_uids,...scope.hold_uids]);
const selected=jobs.filter(j=>ids.has(j.uid));
const packet=W.packet(selected.map(job=>({job,task:'Retained quality audit',gap:job.gap})),{asOf:'2026-10-17'});
const checks=[];
for(const job of selected){
 const c=packet.cases.find(c=>c.uid===job.uid),fields={identity:[c?.employer===job.employer&&c?.title===job.title,'Exact employer and role'],vacancy_url:[c?.url===job.url,'Exact source URL'],requirements:[c?.requirements===(job.requirements||null),'Essential requirements retained verbatim'],duties:[c?.duties===(job.duties||null),'Duties retained verbatim'],candidate_summary:[c?.candidateEvidenceSummary===(job.evidence||job.summary||null),'Saved candidate evidence is unchanged'],gap:[c?.gap===(job.gap||null),'Largest saved gap retained'],location:[!job.location||c?.location===job.location,'Work location retained'],employment:[!job.employment||c?.employment===job.employment,'Employee/contract terms retained'],mode:[!job.mode||c?.mode===job.mode,'Onsite/remote arrangement retained'],cec_limit:[!job.cec_note||c?.scope?.cecNote===job.cec_note,'Saved CEC limits retained'],form_limit:[!job.form_note||c?.formNote===job.form_note,'Final-form limits retained'],source_status:[!job.source_status||c?.sourceStatus===job.source_status,'Source certainty retained'],hold:[!scope.hold_uids.includes(job.uid)||c?.scope?.hold===true,'Existing hold retained'],source_date:[c?.checked===W.sourceDate(job),'Saved observation date retained'],documents:[c?.documents.resume===(job.resume_path||null)&&c?.documents.cover===(job.letter_path||null),'Exact document paths retained']};
 for(const [criterion,[passed,meaning]]of Object.entries(fields))checks.push({uid:job.uid,employer:job.employer,title:job.title,criterion,meaning,passed});
}
const failures=checks.filter(c=>!c.passed),byCriterion={};for(const c of checks){byCriterion[c.criterion]??={passed:0,total:0};byCriterion[c.criterion].total++;if(c.passed)byCriterion[c.criterion].passed++;}
const result={schema:1,recordedAt:new Date().toISOString(),scope:'Exact field preservation against retained career records; not an independent factual audit or a hiring-quality score.',cases:selected.length,checks:checks.length,passed:checks.length-failures.length,failed:failures.length,allPassed:failures.length===0,byCriterion,failures,sources,codeSha256:crypto.createHash('sha256').update(fs.readFileSync(root+'/dist/workbench-core.js')).digest('hex'),limits:['Retained records are not fresh employer observations.','Candidate evidence summaries still require inspection of original v15-approved examples.','No new application was generated or visually approved.']};
fs.mkdirSync(path.dirname(out),{recursive:true});fs.writeFileSync(out,JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify({out,cases:result.cases,checks:result.checks,passed:result.passed,failed:result.failed,byCriterion},null,2));if(failures.length)process.exitCode=1;
