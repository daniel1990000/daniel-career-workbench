import fs from 'node:fs';
import {createHash} from 'node:crypto';
import {identity,readDashboard} from '../../career-ops/core.mjs';
const root='authoring/search_october18/more-jobs';
const rows=fs.readFileSync('work/more-jobs-o18/candidate-pool.jsonl','utf8').trim().split('\n').map(JSON.parse);
const dash=new Set(readDashboard('dist').rows.map(x=>identity(x.url)).filter(Boolean));
const old=new Set(JSON.parse(fs.readFileSync(`${root}/previous-679-identities.json`)));
const geo=/(Toronto|GTA|Greater Toronto|Brampton|Oakville|Burlington|Milton|Whitby|Oshawa|Ajax|Pickering|Aurora|Newmarket|Halton|Durham|York|Peel)/i;
const excluded=/(New York|San Francisco|Hamilton|Vancouver|Ottawa|Montreal|Calgary|Edmonton|Waterloo|Kitchener|Quebec|British Columbia)/i;
const by=new Map();
for(const x of rows){
 const id=identity(x.url); if(!id||dash.has(id)||old.has(id)||!geo.test(x.location||'')||excluded.test(x.location||'')||x.captureDepth!=='complete_employer_API_advert'||!x.fullText?.trim())continue;
 if(!by.has(id))by.set(id,{...x,identity:id,historyComparison:'not_found_in_current_dashboard_or_previous_679_bounded_set',sourceBodySha256:createHash('sha256').update(x.fullText).digest('hex'),retrievalStatus:'captured_from_public_employer_ATS_API',currentAtCapture:true,fitReview:'not_performed',sourceResponsePath:x.sourceResponsePath,sourceRawRecord:x.sourceRawRecord||null});
}
const arr=[...by.values()].sort((a,b)=>a.title.localeCompare(b.title)||a.employer.localeCompare(b.employer)||a.identity.localeCompare(b.identity));
fs.writeFileSync(`${root}/corpus.ndjson.tmp`,arr.map(x=>JSON.stringify(x)).join('\n')+'\n');fs.renameSync(`${root}/corpus.ndjson.tmp`,`${root}/corpus.ndjson`);
function lines(text){return text.split(/\n+/).map(s=>s.trim()).filter(Boolean)}
function select(body){
 const ls=lines(body), out=[];
 const cues=/(required|must|required qualifications|minimum qualifications|what you bring|what you.ll bring|qualifications|experience|education|degree|skills|knowledge|preferred|asset|duties|responsibilit|you have|you will|we are looking for|requirements)/i;
 for(let i=0;i<ls.length;i++){if(cues.test(ls[i])){for(let j=i;j<Math.min(ls.length,i+3);j++){let s=ls[j];if(s.length>420)s=s.slice(0,417)+'…';if(!out.includes(s))out.push(s)}}if(out.length>=7)break}
 return out.length?out:['No obvious qualification heading detected in body; parent should read full source.'];
}
const cards=arr.map((x,i)=>{
 const q=select(x.fullText);return `### ${i+1}. ${x.title} — ${x.employer}\n${x.location} | ${x.provider}/${x.board} | captured ${x.capturedAt||'date unavailable'} | ${x.bodyChars} chars | ${x.sourceBodySha256}\n${x.url}\nSource depth: employer API body; active in public board snapshot; candidate fit and employee/term gates unreviewed. Req ID: ${x.sourceRequisitionId||'not provided'}\n${q.map(t=>'- '+t).join('\n')}\n`;
}).join('\n');
fs.writeFileSync(`${root}/qualification-cards.md.tmp`,cards);fs.renameSync(`${root}/qualification-cards.md.tmp`,`${root}/qualification-cards.md`);
const counts={generatedAt:new Date().toISOString(),dashboardRows:readDashboard('dist').rows.length,dashboardIdentityCount:dash.size,previous679IdentityCount:old.size,sourcePoolRows:rows.length,newUniqueStrictGeoCompleteBodies:arr.length,byProvider:Object.fromEntries(Object.entries(arr.reduce((m,x)=>(m[x.provider]=(m[x.provider]||0)+1,m),{})).sort()),byCaptureSource:Object.fromEntries(Object.entries(arr.reduce((m,x)=>(m[x.dashboardSource]=(m[x.dashboardSource]||0)+1,m),{})).sort()),fitReview:'not performed; cards are source excerpts only',activeStatus:'public listing remained in captured public feed at capture time; not rechecked after capture',completeBodyDefinition:'nonempty employer API body with extracted qualification cue; no exact 4,000-char clipped bodies; exclusions from both bounded history sets and non-GTA cities applied',notIncluded:'Canada-remote leads (handled by parent); source rows with unresolved/body-only excerpts; closed/expired not independently checked'};
fs.writeFileSync(`${root}/corpus-summary.json.tmp`,JSON.stringify(counts,null,2)+'\n');fs.renameSync(`${root}/corpus-summary.json.tmp`,`${root}/corpus-summary.json`);
console.log(JSON.stringify(counts,null,2));
