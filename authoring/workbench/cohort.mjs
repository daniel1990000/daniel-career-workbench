/** Retained three-case operational record. No drafting, application or employer-message action. */
import fs from 'node:fs';
import path from 'node:path';
import {performance} from 'node:perf_hooks';
import {P,loadJobs,interview,root} from './preparation.mjs';
const started=performance.now(),jobs=loadJobs(),base=path.join(root,'authoring/preparation-cohort'),now=new Date().toISOString();
const specs=[{name:'planning',uid:'1258009d35e4143b03f4',requirements:[
 ['Post-secondary Degree or Diploma in Media, Advertising, Business Administration, Marketing, or related field.','qualification','supported',['degree'],'none',null],
 ['Strong to advanced level MS Office skills: Excel (Pivot Tables, VLOOKUP’s), Outlook, PowerPoint, etc.','skill','partially supported',['excel','powerpoint'],'evidence','Outlook proficiency'],
 ['Excellent written and verbal communication skills.','skill','partially supported',['paid','clients'],'evidence','Written and verbal communication'],
 ['Ability to work with cross functional teams and multiple stakeholders.','experience','partially supported',['clients'],'experience','Cross-functional teamwork'],
 ['Aptitude for priority management where it concerns managing multiple deliverables/work streams.','experience','supported',['paid'],'none',null],
 ['Ability to organize ideas and present back information logically and sequentially.','skill','supported',['powerpoint','paid'],'none',null],
 ['Knowledge of media planning and research tools is considered a strong asset.','skill','missing',[],'learning','Media planning and research tools','preferred']
 ],hold:'Check Outlook proficiency, media-planning tools and attendance expectations. Confirm contract/authorization, NOC duties and prior submissions before drafting.'},
 {name:'account',uid:'5b86c1d33fee0d6d82c2',requirements:[
 ['Up to 1 year of relevant experience (including internships or co-op placements)','experience','unresolved',['clients'],'evidence','Relevant entry-level account support'],
 ['Strong verbal and written communication skills','skill','partially supported',['paid','clients'],'evidence','Written and verbal communication'],
 ['Highly organized with the ability to manage multiple priorities and deadlines','experience','supported',['paid'],'none',null],
 ['Detail-oriented with a proactive and solutions-focused mindset','skill','partially supported',['paid'],'evidence','Specific accuracy example'],
 ['Comfortable working both independently and collaboratively within a team','experience','partially supported',['paid','clients'],'experience','Collaborative project work'],
 ['Eager to learn, grow, and take on new challenges','skill','unresolved',[],'evidence','Learning motivation'],
 ['Adaptable in a dynamic, fast-paced environment','experience','unresolved',[],'evidence','Adaptability example'],
 ['Resourceful in finding information and solving problems','skill','supported',['paid'],'none',null],
 ['Passion for advertising, marketing, or creative industries','skill','unresolved',[],'evidence','Candidate motivation'],
 ['Proficiency in Microsoft Office (Word, Excel, PowerPoint, Outlook)','skill','partially supported',['excel','powerpoint'],'evidence','Outlook proficiency']
 ],hold:'Check Office proficiency and truthful agency-support examples. Confirm employee/NOC conditions and application history; no prior agency employment is established.'},
 {name:'wsp',uid:'6035f470f072f508ee51',requirements:[
 ['Bachelor’s or Master’s degree in environmental studies, planning, science, or a related discipline.','qualification','supported',['msc'],'none',null],
 ['4+ years of experience completing environmental assessments and navigating regulatory processes in Ontario.','experience','missing',[],'experience','Ontario environmental assessment experience'],
 ['Thorough knowledge of Ontario’s Environmental Assessment Act and/or the federal Impact Assessment Act.','skill','missing',[],'learning','Ontario EAA and federal IAA'],
 ['Proven ability to manage or support complex projects and work effectively with multidisciplinary teams.','experience','partially supported',['clients'],'experience','Multidisciplinary environmental projects'],
 ['Experience preparing proposals, scopes of work, budgets, schedules, and related project documentation.','experience','unresolved',['clients'],'experience','Environmental project proposals and budgets'],
 ['Familiarity with Ontario and federal regulators and permitting processes.','experience','missing',[],'experience','Ontario permitting processes'],
 ['Ability to work independently with minimal supervision and collaborate effectively within a team while meeting deadlines.','experience','partially supported',['paid'],'evidence','Environmental teamwork example']
 ],hold:'Retain the user-selected stretch and referral possibility. Four years of Ontario assessment/regulatory experience are not established; stop new drafting. Employee terms, NOC duties and prior submission also remain unresolved.'}];
const candidates=[
 {id:'degree',claim:'BA (Hons) Marketing Management, 2023, 2:1.',kind:'academic',sourceIds:['v15'],level:'degree',verification:'supported',confirmedAt:null},
 {id:'msc',claim:'MSc Climate Change: Environment, Science & Policy, Merit; coursework completed in 2024, award recorded January 2025.',kind:'academic',sourceIds:['v15'],level:'degree',verification:'supported',confirmedAt:null},
 {id:'excel',claim:'Daniel confirmed confident PivotTables and VLOOKUP use on 16 October 2026.',kind:'confirmed',sourceIds:['preferences'],level:'user-confirmed use; no professional-duration claim',verification:'supported',confirmedAt:null},
 {id:'powerpoint',claim:'Daniel confirmed extensive PowerPoint use across both degrees.',kind:'academic',sourceIds:['v15'],level:'academic',verification:'supported',confirmedAt:null},
 {id:'paid',claim:'Outlier freelance senior review included factual/data checks and concurrent projects with different specifications and deadlines; November 2024 to September 2026.',kind:'paid',sourceIds:['v15'],level:'paid freelance review; no staff-management claim',verification:'supported',confirmedAt:null},
 {id:'clients',claim:'Built and manages WordPress sites for two businesses, including client briefs, content and client communication.',kind:'project',sourceIds:['v15'],level:'client projects; no agency-employment or unaided-coding claim',verification:'supported',confirmedAt:null}
];
const source=async(id,kind,reference,capturedAt)=>({id,kind,reference,capturedAt,sha256:await P.digest(fs.readFileSync(path.join(root,reference),'utf8')),original:true,summary:kind==='candidate'?'Authoritative project record; retain its stated original-source limitations.':'Current official employer response; complete text retained in local authoring files.'});
const store={schema:1,records:{},requests:{}},report=[];
for(const spec of specs){
 const caseStart=performance.now(),job=jobs.find(j=>j.uid===spec.uid),receipt=JSON.parse(fs.readFileSync(path.join(base,spec.name+'-receipt.json')));
 if(receipt.httpStatus!=='200')throw Error('Current employer response unavailable: '+spec.name);
 const initial=P.empty(job,now),request=await P.request(job,initial,null,{provenance:'unknown',now});let record={...initial,revision:1,updatedAt:now,state:'held',nextAction:spec.hold,holds:[spec.hold]};
 record.sources=[await source('advert','advert','authoring/preparation-cohort/'+spec.name+'.json',receipt.capturedAt),await source('v15','candidate','authoring/Daniel_Spurr_Project_Instructions_v15.md',now),await source('preferences','candidate','authoring/current_preferences.md',now)];
 const used=new Set(spec.requirements.flatMap(r=>r[3]));record.evidence=candidates.filter(e=>used.has(e.id));
 record.requirements=spec.requirements.map(([wording,category,status,evidenceIds,gap,skill,importance='essential'],i)=>({id:'requirement-'+(i+1),wording,importance,category,status,evidenceIds,sourceId:'advert',gap,skill}));
 const advert=JSON.parse(fs.readFileSync(path.join(base,spec.name+'.json'))),raw=spec.name==='wsp'?['ExternalDescriptionStr','ExternalResponsibilitiesStr','ExternalQualificationsStr'].map(k=>advert[k]||'').join('\n'):advert.jobPostingInfo.jobDescription;
 // Require literal employer wording in the original capture after whitespace/entity folding.
 if(String(spec.name==='wsp'?advert.Id:advert.jobPostingInfo.jobReqId)!==job.requisition)throw Error('Official response requisition does not match the exact vacancy.');
 const clean=s=>s.replace(/<[^>]*>/g,' ').replace(/&nbsp;/g,' ').replace(/&amp;/g,'&').replace(/&#39;/g,"'").replace(/\s+/g,' ').trim();
 for(const q of record.requirements)if(!clean(raw).includes(clean(q.wording)))throw Error('Requirement wording is not in original advert: '+q.wording);
 record.gates=[{category:'qualifications',status:spec.name==='wsp'?'missing':'unresolved',reason:spec.name==='wsp'?'Degree is relevant; four years of Ontario assessments and regulatory experience are not established.':'Relevant education/project evidence exists; remaining essential Office/experience criteria require checks.',sourceIds:['advert','v15']},{category:'location',status:'supported',reason:'Current official advert lists Toronto, within the authorized GTA scope; attendance and commute details still require confirmation.',sourceIds:['advert']},{category:'employee terms',status:'unresolved',reason:spec.name==='wsp'?'Full-time listing does not establish Canadian employee contract terms.':'Advert states full-time and permanent; actual Canadian employee contract remains unverified.',sourceIds:['advert']},{category:'authorization',status:'unresolved',reason:'User confirmed permit expiry month February 2028; exact printed conditions and future authorization questions remain unknown.',sourceIds:['preferences']},{category:'NOC/CEC',status:'unresolved',reason:'Keep duties, NOC comparison and immigration eligibility separate. No current individual CEC determination was performed.',sourceIds:['advert','preferences']},{category:'history',status:'unresolved',reason:'User does not know current tracker status and supplied no browser export. Repeat-application check remains required.',sourceIds:[]}];
 if(spec.name==='planning'){
  const resource=JSON.parse(fs.readFileSync(path.join(base,'analytics-demo-receipt.json')));
  record.sources.push(await source('analytics-demo','resource','authoring/preparation-cohort/analytics-demo.html',resource.capturedAt));
  record.learningPlans=[{id:'intro-media-reporting',requirementIds:['requirement-7'],resourceIds:['analytics-demo'],sequence:1,targetLevel:'Introductory tool exposure only; no professional-media-planning claim',status:'planned',exercise:'Optional after mandatory checks: use the official Google Analytics demo account to compare acquisition reports, write a one-page explanation of a campaign question and record the limits of sample data. Keep the source URL from analytics-demo-receipt.json; this does not establish experience in the employer’s media-planning tools.'}];
 }
 record.effort=[{activity:'collection',seconds:Math.round(receipt.seconds),recordedAt:receipt.capturedAt,note:'Measured complete curl invocation for the current official advert.'}];
 P.validate(record,job);
 const result={schema:1,kind:'daniel-career-preparation-result',requestId:request.requestId,requestHash:request.requestHash,uid:job.uid,baseRevision:0,preparation:record};
 const returned=await P.accept({schema:1,records:{[job.uid]:initial},requests:{[request.requestId]:request}},result,job);store.records[job.uid]=returned.records[job.uid];
 const dir=path.join(base,spec.uid);fs.mkdirSync(dir,{recursive:true});for(const [name,data]of Object.entries({request,result,record,interview:await interview(await P.request(job,record,null,{provenance:'unknown',task:'interview-screen'}))}))fs.writeFileSync(path.join(dir,name+'.json'),JSON.stringify(data,null,2)+'\n');
 report.push({uid:job.uid,employer:job.employer,title:job.title,state:record.state,nextAction:record.nextAction,requirements:record.requirements.length,supported:record.requirements.filter(q=>q.status==='supported').length,heldReasons:P.blockers(record,job),currentAdvertReceipt:receipt,softwarePacketSeconds:(performance.now()-caseStart)/1000,draftingSeconds:0,newPDFs:0,independentFactualReview:'not performed; no application artifacts accepted',everyPageInspection:'not performed; no new or revised PDF',applicationHistory:'unknown',applicationsSubmitted:0,messagesSent:0});
}
fs.writeFileSync(path.join(base,'store.json'),JSON.stringify(store,null,2)+'\n');
fs.writeFileSync(path.join(root,'ops/ai-job-search-integration/cohort/cases.json'),JSON.stringify({schema:1,recordedAt:now,cases:report,softwareReplaySeconds:(performance.now()-started)/1000,measurementLimits:['Real current employer retrieval and evidence-mapping observations, not three completed applications.','Raw captures and packet round trips are retained outside dist.','Two initial collection commands failed because requests was unavailable; curl succeeded. Failed-command and manual analysis effort were not timed.','Source reading, engineering, waiting, corrections and context switching lack a complete measured envelope. Do not claim total preparation-time savings.','No provider usage receipts are available; tokens and costs remain unknown.'],providerTokens:null,providerCost:null},null,2)+'\n');
console.log(JSON.stringify({cases:report.map(({uid,state,requirements,supported})=>({uid,state,requirements,supported})),out:'authoring/preparation-cohort/store.json'}));
