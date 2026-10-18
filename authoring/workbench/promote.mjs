/** Explicit retained-review promotion; no fetch, documents or browser outcomes. */
import fs from 'node:fs';import path from 'node:path';import vm from 'node:vm';import {createHash} from 'node:crypto';import {fileURLToPath} from 'node:url';import {readDashboard,identity} from '../career-ops/core.mjs';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../..'),hash=b=>createHash('sha256').update(b).digest('hex');
export function promote(reviewId,{base=root,write=true}={}){
 const ledger=JSON.parse(fs.readFileSync(path.join(base,'authoring/career-ops/review-evidence.json'))),review=ledger.records.find(r=>r.id===reviewId);
 if(!review||review.advert!=='complete_primary')throw Error('Select a reviewed complete primary advert; unresolved source access stays held.');
 for(const[file,sha]of Object.entries(ledger.source_hashes||{}))if(hash(fs.readFileSync(path.join(base,file)))!==sha)throw Error('Review evidence changed: '+file);
 const {rows}=readDashboard(path.join(base,'dist')),key=identity(review.urls[0]);
 const exact=rows.filter(j=>[j.url,j.application_url].filter(Boolean).some(u=>identity(u)===key));
 if(exact.length)return {state:'existing',uids:exact.map(j=>j.uid),key};
 const aliases=ledger.aliases.filter(a=>a.urls.some(u=>identity(u)===key)&&a.uids.length);
 if(aliases.length)return {state:'reconcile_alias_or_repost',uids:[...new Set(aliases.flatMap(a=>a.uids))],key};
 const reviewFile=review.structured_reference||'authoring/search_october17_live/review.json';
 if(path.isAbsolute(reviewFile)||reviewFile.split(/[\\/]/).includes('..'))throw Error('Invalid structured review reference.');
 if(review.structured_reference&&(!ledger.source_hashes?.[reviewFile]||!review.evidence?.includes(reviewFile)))throw Error('Structured review must be bound in the review evidence ledger.');
 const published=JSON.parse(fs.readFileSync(path.join(base,reviewFile))),r=[...(published.ranked||[]),...(published.held||[])].find(r=>identity(r.url)===key);
 if(!r||!r.required||!r.source)throw Error('A complete structured review and original source are required.');
 if(path.isAbsolute(r.source)||r.source.split(/[\\/]/).includes('..'))throw Error('Invalid retained source reference.');
 const sourceReference=fs.existsSync(path.join(base,r.source))?r.source:path.join(path.dirname(reviewFile),r.source);
 if(review.structured_reference&&!ledger.source_hashes?.[sourceReference])throw Error('Original source must be bound in the review evidence ledger.');
 const sourceBytes=fs.readFileSync(path.join(base,sourceReference)),source=JSON.parse(sourceBytes),uid=hash(key).slice(0,20);
 if(source.httpStatus!==200||identity(source.vacancyUrl||source.url)!==key)throw Error('Original primary source binding failed.');
 const file=path.join(base,'authoring/workbench/promoted-leads.json');const registry=fs.existsSync(file)?JSON.parse(fs.readFileSync(file)):{schema:1,records:[]};
 const previous=registry.records.find(j=>j.uid===uid);if(previous)return {state:'existing',uids:[uid],key};
 const job={uid,id:'REVIEW-'+reviewId,kind:'reviewed',employer:r.employer,title:r.title,requisition:r.requisition,url:r.url,application_url:r.url,source_urls:[r.url],location:r.location,employment:r.terms,pay:r.pay,requirements:r.required,duties:r.duties||'Read the retained complete primary advert; the structured review does not replace its duties.',gap:r.biggestGap||r.reason,form_note:r.form,checked:review.checked_at,checked_at:source.checkedAt,source_status:'Retained complete employer advert; availability and final form require a current check.',source_type:'primary employer advert',source_reference:sourceReference,source_sha256:hash(sourceBytes),review_id:review.id,packet:false,initial_stage:'Previously found',scope_decision:'hold',scope_reason:'Review the related-degree interpretation, current application form, employee/NOC conditions and prior-submission history.',cec_hold:true,cec_note:r.immigration||'No final NOC/CEC assessment.',scope_rank:r.rank||999,deadline_utc:review.deadline_utc||null,history_note:r.history,vacancy_audit:{state:'unverified',checked_date:review.checked_at,checked_at:source.checkedAt,reason:'Retained full advert only; refresh the employer route before applying.',evidence_url:r.url}};
 registry.records.push(job);if(write){fs.writeFileSync(file,JSON.stringify(registry,null,2)+'\n');writeOverlay(base,registry);}
 return {state:'promoted_as_held_lead',uids:[uid],key,source:r.source,sourceSha256:job.source_sha256,observedAt:source.checkedAt};
}
export function writeOverlay(base,registry){
 const data=JSON.stringify(registry.records).replace(/</g,'\\u003c');
 fs.writeFileSync(path.join(base,'dist/reviewed-leads-data.js'),'(()=>{const rows='+data+';window.CAREER_REVIEWED_LEADS=rows;if(!window.CAREER_DATA||!window.CAREER_SCOPE)return;window.CAREER_DATA.reviewed=rows;for(const j of rows){if(!window.CAREER_SCOPE.hold_uids.includes(j.uid))window.CAREER_SCOPE.hold_uids.push(j.uid);window.CAREER_SCOPE.annotations[j.uid]={scope_decision:j.scope_decision,scope_reason:j.scope_reason,cec_hold:j.cec_hold,cec_note:j.cec_note,scope_rank:j.scope_rank};}})();\n');
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){const i=process.argv.indexOf('--review');if(i<0)throw Error('Use --review EXACT_REVIEW_ID.');console.log(JSON.stringify(promote(process.argv[i+1]),null,2));}
