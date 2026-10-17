/** Dated coverage accounting. No new collection or qualification inference. */
import fs from 'node:fs';
import path from 'node:path';
import {createHash} from 'node:crypto';
import {identity} from '../career-ops/core.mjs';
export function namespace(value){
 try{const u=new URL(value),host=u.hostname.toLowerCase(),parts=u.pathname.split('/').filter(Boolean),first=(parts[0]||'').toLowerCase();
  if(/(?:lever\.co|greenhouse\.io|ashbyhq\.com|smartrecruiters\.com)$/.test(host))return host.replace(/^boards\./,'job-boards.')+'/'+first;
  if(host.endsWith('myworkdayjobs.com'))return host+'/'+(first.match(/^[a-z]{2}-[a-z]{2}$/)?(parts[1]||'').toLowerCase():first);
  return host;
 }catch{return null;}
}
export function summarize(scan,ledger){
 const canonical=value=>identity(value),distinct=rows=>new Set(rows.map(r=>canonical(r.url))),byNamespace=new Map();
 for(const board of scan.boards){const key=namespace(board.url);if(!byNamespace.has(key))byNamespace.set(key,[]);byNamespace.get(key).push(board);}
 const sources=scan.boards.map(board=>{
  const key=namespace(board.url),ambiguous=byNamespace.get(key).length!==1,candidates=ambiguous?[]:scan.leads.filter(l=>namespace(l.url)===key),reviews=ambiguous?[]:ledger.records.filter(r=>r.urls.some(u=>namespace(u)===key)),candidateKeys=distinct(candidates),reviewKeys=new Set(reviews.filter(r=>r.advert==='complete_primary').flatMap(r=>r.urls.map(canonical))),overlap=[...candidateKeys].filter(k=>reviewKeys.has(k));
  const limits=[board.error?'Source failed: '+board.error:null,board.truncated?board.truncation_reason||'Provider response was capped.':null,ambiguous?'Multiple configured boards share a namespace; candidates and reviews are unattributed.':null,!board.count&&!board.error?'Zero observed postings does not establish no vacancies.':null,'Title/location triage requires full-advert and candidate review.'].filter(Boolean);
  return {name:board.name,url:board.url,provider:board.provider,lastAttempt:scan.meta.checked_at,lastSuccessfulCheck:board.error?null:scan.meta.checked_at,observedPostingOccurrences:board.error?null:board.count,distinctTriageCandidates:ambiguous?null:candidateKeys.size,retainedFullReviews:ambiguous?null:new Set(reviews.filter(r=>r.advert==='complete_primary').map(r=>String(r.employer).toLowerCase()+':'+(r.requisition||canonical(r.urls[0])))).size,reviewedScanCandidates:ambiguous?null:overlap.length,unresolvedReviews:reviews.filter(r=>r.holds.length||r.form!=='verified'||!['supported','verified'].includes(r.requirements)).map(r=>({id:r.id,requisition:r.requisition,checkedAt:r.checked_at,reason:[...r.holds,r.requirements,r.form].join('; ')})),qualifiedVacancies:null,reviewEffortSeconds:null,limits};
 });
 const configured=new Set(scan.boards.map(b=>namespace(b.url))),manualReviews=ledger.records.filter(r=>!r.urls.some(u=>configured.has(namespace(u)))).map(r=>({id:r.id,employer:r.employer,title:r.title,requisition:r.requisition,checkedAt:r.checked_at,fullAdvert:r.advert,holds:r.holds,form:r.form}));
 return {schema:1,kind:'daniel-career-source-yield',checkedAt:scan.meta.checked_at,reviewedAt:ledger.reviewed_at,sources,manualReviews,denominators:{configuredSources:scan.boards.length,postingOccurrences:scan.meta.postings,distinctTriageCandidates:distinct(scan.leads).size,retainedReviewRecords:ledger.records.length},limits:['Saved snapshot only; opening this report performs no search. Candidate counts describe new post-deduplication leads after excluding postings already in the dashboard; they are not the complete title/location triage universe.','Posting occurrences are not unique vacancies. Candidates and reviewed scan candidates use canonical ATS identities.','Retained full reviews can include manual leads absent from the scan; they are reported separately from reviewed scan candidates.','Source dates use the completed scan timestamp; per-source request times are not retained in this report. Qualification and actual effort remain unknown until separately evidenced. Failed sources have no inferred last-success date.']};
}
export function buildSourceYield(root){const inputs=['dist/career-ops-report.json','authoring/career-ops/review-evidence.json'],values=inputs.map(name=>fs.readFileSync(path.join(root,name)));return {...summarize(...values.map(b=>JSON.parse(b))),sourceBindings:Object.fromEntries(inputs.map((name,i)=>[name,createHash('sha256').update(values[i]).digest('hex')]))};}
