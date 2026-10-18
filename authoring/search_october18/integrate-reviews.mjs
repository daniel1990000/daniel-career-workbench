/** Append new dated reviews and explicitly track the previously found Buying lead. */
import fs from 'node:fs';import {createHash} from 'node:crypto';import {promote} from '../workbench/promote.mjs';import {identity} from '../career-ops/core.mjs';
const hash=file=>createHash('sha256').update(fs.readFileSync(file)).digest('hex');
const file='authoring/career-ops/review-evidence.json',ledger=JSON.parse(fs.readFileSync(file)),reviews=JSON.parse(fs.readFileSync('authoring/search_october18/review.json')).ranked;
ledger.source_hashes['authoring/search_october18/review.json']=hash('authoring/search_october18/review.json');
for(const r of reviews){
 ledger.source_hashes[r.source]=hash(r.source);
 const id='review-o18-'+r.id.toLowerCase();
 if(ledger.records.some(x=>x.id===id))continue;
 ledger.records.push({id,title:r.title,employer:r.employer,requisition:r.requisition,urls:[r.url],checked_at:r.checkedAt,decision:r.decision,advert:'complete_primary',availability:'posting_returned_at_capture',requirements:'partially_supported',occupation:'not_assessed',terms:'full_time_advertised',form:'unverified',holds:[r.biggestGap,'Final employer form/parser, exact prior applications and monitored contact details remain unresolved.','Printed permit conditions, Canadian employee/payroll terms and actual-duty NOC/CEC require separate checks.'],note:r.reason,evidence:[r.source,'authoring/search_october18/review.json'],structured_reference:'authoring/search_october18/review.json'});
}
fs.writeFileSync(file,JSON.stringify(ledger,null,2)+'\n');
const promotion=promote('review-o18-o18-003');
const ranks=reviews.map(r=>({uid:r.uid,key:identity(r.url),fitRank:r.rank,decision:r.decision,reason:r.reason,gap:r.biggestGap,reviewId:'review-o18-'+r.id.toLowerCase(),checkedAt:r.checkedAt,source:{reference:r.source,sha256:hash(r.source)}}));
const extras=[{uid:'1258009d35e4143b03f4',url:'https://dentsuaegis.wd3.myworkdayjobs.com/DAN_GLOBAL/job/Toronto/Coordinator--Planning_R1131685',fitRank:2,decision:'Verify first',reason:'Existing independently reviewed application; Marketing BA, client campaign work and confirmed Excel are relevant.',gap:'Strong-to-advanced Office breadth, role-specific coordination, current form/history and actual employee/permit/NOC checks remain unresolved.',checkedAt:'2026-10-17T23:40:10.172368+00:00',source:'authoring/application-pilot-20261017/dentsu-planning-current.json'},{uid:'f6a232c2ec20cfdc8eda',url:'https://jobs.dayforcehcm.com/en-US/wch/CANDIDATEPORTAL/jobs/3826',fitRank:5,decision:'Verify first',reason:'Research interviews, SPSS and source checking match an advertised related-degree entry route; current retained assessment remains held.',gap:'Printed health-services permit condition, final questionnaire, role-specific research examples and actual NOC/employee terms remain unresolved. Last source observation is dated17October.',checkedAt:'2026-10-17T23:35:53.167249+00:00',source:'authoring/application-pilot-20261017/wch-current-advert.json'}];
for(const r of extras)ranks.push({uid:r.uid,key:identity(r.url),fitRank:r.fitRank,decision:r.decision,reason:r.reason,gap:r.gap,reviewId:'retained-20261017',checkedAt:r.checkedAt,source:{reference:r.source,sha256:hash(r.source)}});
fs.writeFileSync('authoring/workbench/rankings.json',JSON.stringify({schema:1,policy:'Explicit evidence-fit priority, then career preference/terms/location/deadline. Holds remain independent; no hiring probabilities.',records:ranks.sort((a,b)=>a.fitRank-b.fitRank)},null,2)+'\n');
console.log(JSON.stringify({promotion,datedReviewsAdded:reviews.length,ranked:8}));
