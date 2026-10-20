(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.CareerPriority=api;})(typeof window!=='undefined'?window:this,function(){
 'use strict';
 function key(value){try{const u=new URL(value);if(!/^https?:$/.test(u.protocol))return null;const host=u.hostname.toLowerCase().replace(/^www\./,'');let m;if(host==='jobs.smartrecruiters.com'&&(m=u.pathname.match(/^\/([^/]+)\/(\d+)/)))return 'smartrecruiters:'+m[1].toLowerCase()+':'+m[2];if(host.endsWith('.bamboohr.com')&&(m=u.pathname.match(/^\/(?:careers|jobs)\/(\d+)/)))return 'bamboohr:'+host.split('.')[0]+':'+m[1];u.searchParams.sort();return u.protocol+'//'+host+u.pathname.replace(/\/$/,'')+u.search+u.hash;}catch{return null;}}
 function reviewed(j,data){return data?.byUID?.[j.uid]||[j.hunt_lead?.key,j.browseKey,key(j.url),key(j.application_url)].map(k=>data?.byKey?.[k]).find(Boolean)||null;}
 const bands={'Consider':55,'Start here':55,'Next':45,'Verify first':35,'Hold':35,'Selective':25,'Stretch':25,'High stretch':15,'Deprioritize':15,'Optional':5,'Optional income':5,'Archive':0};
 function assess(j,data){
  const exact=reviewed(j,data);if(exact)return exact;
  const legacy=[j.priority_score,j.fit_score].find(v=>Number.isFinite(v)&&v>=0&&v<=100);
  if(legacy!==undefined)return {total:Math.round(legacy),label:'Earlier score',components:{'Saved score / 100':legacy},checkedAt:j.checked||null,reason:j.score_reason||j.reason||'Retained dated score; check the current advert.'};
  const r=j.hunt_review||j.hunt_lead?.review||j.priority_review||{},decision=j.browseDecision||r.decision||j.priority||'Verify first',category=bands[decision]??35,depth=r.reviewDepth==='full_advert'?20:r.reviewDepth==='title_only'?0:10,rationale=(r.reason||j.browseReason||j.reason)&&(r.biggestGap||r.gap||j.browseGap||j.gap)?10:0;
  return {total:decision==='Archive'?0:category+depth+rationale,label:'Triage estimate',components:{'Review decision / 70':category,'Advert review depth / 20':depth,'Reason and gap recorded / 10':rationale},checkedAt:j.hunt_lead?.checkedAt||r.checkedAt||j.checked||null,reason:'Coarse estimate from the saved qualitative review. It is not a new individual fit assessment. Jobs with the same review evidence can share a score.'};
 }
 return {key,reviewed,assess};
});
