(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.CareerCandidateProfile=api;})(typeof window!=='undefined'?window:this,function(){
 'use strict';
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),unique=values=>[...new Set(values)];
 function differences(settings,profile){return profile.facts.filter(f=>f.setting).flatMap(f=>{const [group,key]=f.setting.split('.'),value=settings?.[group]?.[key];return value!==undefined&&!same(value,f.value)?[{factId:f.id,setting:f.setting,label:f.label,savedValue:value,retainedValue:f.value,status:'browser edit; reconcile before reuse',sourceIds:f.sourceIds}]:[];});}
 function unknowns(settings,profile){return profile.unknowns.filter(item=>{if(!item.setting)return true;const [group,key]=item.setting.split('.');return !settings?.[group]?.[key];});}
 function obsolete(text,change){return typeof text==='string'&&(change.staleText||[]).some(value=>text.toLowerCase().includes(value.toLowerCase()));}
 function impacts(record,profile){
  if(!record)return [];
  return profile.supersessions.flatMap(change=>{
   const factId=change.factId||({UHNimmunizationfuturecommitment:'uhnImmunizationCompliance'}[change.field]||change.field),fact=profile.facts.find(f=>f.id===factId);
   if(!fact)return [];
   const currentEvidence=e=>e.verification==='supported'&&(fact.currentClaims||[]).includes(e.claim)&&e.sourceIds.some(id=>{const s=record.sources.find(s=>s.id===id);return fact.sourceIds.some(sourceId=>{const original=profile.sources.find(x=>x.id===sourceId);return s?.reference===original.reference&&s?.sha256===original.sha256;});});
   const evidenceIds=(record.evidence||[]).filter(e=>!currentEvidence(e)&&obsolete(e.claim,change)).map(e=>e.id),uses=ids=>(ids||[]).some(id=>evidenceIds.includes(id));
   const requirementIds=(record.requirements||[]).filter(r=>uses(r.evidenceIds)).map(r=>r.id);
   const documentIds=(record.documents||[]).filter(d=>d.claims.some(c=>uses(c.evidenceIds)||obsolete(c.text,change))).map(d=>d.id);
   const answerIds=(record.formAnswers||[]).filter(a=>a.claims.some(c=>uses(c.evidenceIds)||obsolete(c.text,change))||obsolete(a.answer,change)||change.factId==='workPermitExpiryMonth'&&/permit|expir|authoriz/i.test(a.question)&&/2028(?:[-/]02)?/.test(a.answer)).map(a=>a.id);
   const exampleIds=(record.examples||[]).filter(e=>uses(e.evidenceIds)||obsolete([e.situation,e.task,e.action,e.result].join(' '),change)).map(e=>e.id);
   const gateCategories=(record.gates||[]).filter(g=>obsolete(g.reason,change)).map(g=>g.category);
   const replacementEvidenceIds=(record.evidence||[]).filter(currentEvidence).map(e=>e.id),historicalDocumentIds=documentIds.filter(id=>(record.documents||[]).some(d=>d.supersedes===id)),activeDocumentIds=documentIds.filter(id=>!historicalDocumentIds.includes(id)),activeExampleIds=exampleIds.filter(id=>record.examples.find(e=>e.id===id)?.status==='supported');
   const needsReconciliation=!!(evidenceIds.length&&!replacementEvidenceIds.length||requirementIds.length||activeDocumentIds.length||answerIds.length||activeExampleIds.length||gateCategories.length);
   return evidenceIds.length||requirementIds.length||documentIds.length||answerIds.length||exampleIds.length||gateCategories.length?[{changeId:change.id,factId:change.factId,reason:change.reason,evidenceIds,requirementIds,documentIds,answerIds,exampleIds,gateCategories,replacementEvidenceIds,historicalDocumentIds,needsReconciliation}]:[];
  });
 }
 function holds(record,profile){return unique(impacts(record,profile).filter(i=>i.needsReconciliation).map(i=>'Current candidate fact needs reconciliation: '+i.reason));}
 function context(profile,settings=null){return {version:profile.version,reference:profile.reference,sha256:profile.sha256,sources:profile.sources,facts:profile.facts.filter(f=>!['name','email','phone','portfolio','contactConfirmed'].includes(f.id)),unknowns:unknowns(settings||profile.defaults,profile),supersessions:profile.supersessions,...(settings?{browserDifferences:differences(settings,profile)}:{})};}
 return {differences,unknowns,impacts,holds,context};
});
