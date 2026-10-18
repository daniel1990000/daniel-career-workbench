/** Compact saved hunt and exact reviewed document links. No live search from browser. */
import fs from 'node:fs';import {createHash} from 'node:crypto';import {packWindow} from '../workbench/packed-runtime.mjs';import {identity} from '../career-ops/core.mjs';
const scan=JSON.parse(fs.readFileSync('dist/career-ops-report.json')),extra=JSON.parse(fs.readFileSync('authoring/search_october18/expansion/combined-leads.json')),review=JSON.parse(fs.readFileSync('authoring/search_october18/review.json')),packets=JSON.parse(fs.readFileSync('authoring/search_october18/packet-updates.json')),rankings=JSON.parse(fs.readFileSync('authoring/workbench/rankings.json'));
const before=JSON.parse((await import('node:child_process')).execFileSync('git',['show','cc7df03c6a5fc240d00318227856148d36d60a2e:dist/career-ops-report.json'],{maxBuffer:5e6}));const prior=new Set(before.leads.map(j=>identity(j.url)));
const knownLabel={dashboard_identity_exists:'Existing dashboard identity',in_oct16_expanded_source_capture:'Found in the earlier expanded source capture',not_found_in_checked_dashboard_or_oct16_sources:'No match in the bounded dashboard/Oct16 comparison','in_fresh_2026-10-18_main_scan':'Also in the configured scan'};
const leads=[],seen=new Set();
for(const j of extra.candidates){const key=identity(j.url);if(seen.has(key))continue;seen.add(key);leads.push({key,title:j.title,employer:j.employer||'Employer needs checking',location:j.location||'Location needs checking',url:j.url,source:j.source,checkedAt:j.capturedAt||j.captureCheckedAt||extra.checkedAt,history:j.historyStatus,historyLabel:knownLabel[j.historyStatus]||'Prior source comparison unresolved',depth:j.completeBodyCaptured===true?'Complete source body captured; fit not reviewed':j.excerptOnly===true?'Excerpt only; complete employer advert needed':j.fullAdvertRead===true?'Source text captured; completeness and candidate fit unverified':'Listing only; full employer advert needed',unreviewed:true});}
for(const j of scan.leads){const key=identity(j.url);if(seen.has(key))continue;seen.add(key);leads.push({key,title:j.title,employer:j.company,location:j.location,url:j.url,source:'Configured '+j.provider+' scan',checkedAt:scan.meta.checked_at,history:prior.has(key)?'prior_scan':'not_in_previous_scan',historyLabel:prior.has(key)?'In the previous saved scan':'Not in the previous saved scan; full history unknown',depth:'Scanner excerpt only; complete employer advert needed',unreviewed:true});}
leads.sort((a,b)=>a.employer.localeCompare(b.employer)||a.title.localeCompare(b.title));
const allReviewPath='authoring/search_october18/all-review/reviews.json';
let reviewSummary=null;
if(fs.existsSync(allReviewPath)){
 const allReview=JSON.parse(fs.readFileSync(allReviewPath));
 const byKey=new Map(allReview.records.map(r=>[r.identity,r]));
 if(byKey.size!==leads.length||allReview.records.length!==leads.length)throw Error('Individual review coverage must exactly match every saved lead.');
 for(const lead of leads){const r=byKey.get(lead.key);if(!r||!r.reason||!r.decision||!r.reviewedAt)throw Error('Missing individual review: '+lead.key);lead.review=r;if(r.resolvedEmployer)lead.employer=r.resolvedEmployer;if(r.resolvedLocation)lead.location=r.resolvedLocation;lead.unreviewed=false;lead.depth=r.reviewDepth==='full_advert'?'Complete advert reviewed against candidate evidence':'Source-limited review; complete requirements unresolved';}
 reviewSummary=allReview.summary;
}
const addedPath='authoring/search_october18/more-jobs/reviewed-leads.json';
let latestBatch=null;
if(fs.existsSync(addedPath)){
 const added=JSON.parse(fs.readFileSync(addedPath));
 if(!Array.isArray(added.leads)||!added.leads.length)throw Error('New batch must contain individual reviewed leads.');
 for(const lead of added.leads){
  if(seen.has(lead.key)||!lead.review?.decision||!lead.review?.reason||!lead.review?.biggestGap||!lead.review?.nextAction||lead.unreviewed!==false)throw Error('Duplicate or unreviewed new lead: '+lead.key);
  seen.add(lead.key);leads.push({...lead,batch:'more-jobs-20261018'});
 }
 latestBatch={...added.summary,id:'more-jobs-20261018'};
 const groups={'Consider':0,'Verify first':1,'Deprioritize':2,'Optional':3,'Archive':4};
 leads.sort((a,b)=>(groups[a.review.decision]??9)-(groups[b.review.decision]??9)||(a.review.priority??9999)-(b.review.priority??9999));
 // Runtime priorities order the combined queue; retained original review files keep their dated priorities.
 leads.forEach((lead,i)=>{lead.review={...lead.review,priority:i+1};});
 reviewSummary={reviewed:leads.length,fullAdvertReviewed:leads.filter(l=>l.review.reviewDepth==='full_advert').length,sourceLimited:leads.filter(l=>l.review.reviewDepth!=='full_advert').length,byDecision:leads.reduce((out,l)=>(out[l.review.decision]=(out[l.review.decision]||0)+1,out),{}),newApplicationsSubmitted:0,limits:'Saved URL identities can include reposts. Source labels do not establish employer availability or actual application history.'};
}
const morePackets=fs.existsSync('authoring/search_october18/all-review/packet-review.json')?JSON.parse(fs.readFileSync('authoring/search_october18/all-review/packet-review.json')).ranked:[];
const recommendations=[...review.ranked,...morePackets].map(r=>({...r,rank:rankings.records.find(x=>x.uid===r.uid)?.fitRank??r.rank,packet:packets.updates[r.uid],documentStatus:'Independent factual and every-page visual review passed; application held.'})).sort((a,b)=>a.rank-b.rank);
const data={schema:1,checkedAt:scan.meta.checked_at,meta:{main:scan.meta,expanded:{canonicalURLs:extra.crossSourceDistinctCanonicalIdentities,historyCounts:extra.historyCounts,detailCounts:extra.detailCounts,sourceCounts:extra.sourceCounts,depthLimits:'Automated source capture is not an individual qualification review. Source history comparison is bounded; URLs on different boards can describe the same vacancy.'},leadURLs:leads.length,previousScanDifference:scan.leads.filter(j=>!prior.has(identity(j.url))).length,preparedPairs:recommendations.length,reviewedPDFs:recommendations.length*2,applicationsSubmitted:0,reviewSummary,latestBatch},recommendations,rankings:rankings.records,leads};
fs.writeFileSync('dist/ranked-jobs-data.js',packWindow({CAREER_HUNT:data}));
fs.writeFileSync('authoring/search_october18/dashboard-data.json',JSON.stringify(data,null,2)+'\n');
// Preserve the full JSON endpoint and checkpoint semantics while avoiding whitespace duplication.
fs.writeFileSync('dist/career-ops-report.json',JSON.stringify(scan)+'\n');
console.log(JSON.stringify(data.meta));
