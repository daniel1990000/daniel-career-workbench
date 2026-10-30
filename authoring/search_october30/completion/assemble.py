"""Append the completed item-level audit without changing historical PDFs or states."""
from pathlib import Path
import json,hashlib,collections,datetime,copy
A=Path(__file__).resolve().parent.parent;ROOT=A.parents[1];B=Path('/workspace/career-batch-20261030');C=A/'completion'
read=lambda p:json.loads(Path(p).read_text())
write=lambda p,x:Path(p).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
old=read(C/'before-review.json');rows=copy.deepcopy(old['records']);by={r['id']:r for r in rows}
evidence=C/'vacancy-evidence';evidence.mkdir(exist_ok=True)
decisions={}
def full_depth(value):
 return value.startswith('full_ad_read')or value in ['current exact full advert','targeted exact full web advert','full official advert read','current exact full advert; expired','full exact advert opened','official full text recovered via public API or website']
for name in ['eligibility-decisions.json','deprioritized-eligibility-decisions.json','remaining207-decisions.json']:
 d=read(B/'completion'/name)
 for r in d['decisions']:
  decisions[r['id']]=r
  x=by[r['id']];label={'Pursue':'Consider','Outside':'Outside scope','Blocked personal answer':'Personal step required','Blocked required personal answer':'Personal step required','Already applied':'Already applied'}.get(r['decision'],r['decision'])
  x.update(decision=label,reason=r['reason'],reviewDepth='Complete advert read' if full_depth(r.get('sourceDepth',''))else r.get('sourceDepth','Title and evidence screen'),url=r.get('sourceURL')or r.get('url')or x.get('url',''),applicationUrl=r.get('actualApplicationURL')or'',sourceReference='authoring/search_october30/completion/vacancy-evidence/'+r['id']+'.json',completionReview=True)
  sources=[]
  refs=[r.get('sourcePath'),r.get('thirdPassPath')]+r.get('sourceTrail',[])
  for ref in dict.fromkeys(p for p in refs if p):
   path=B/ref
   if path.is_file():
    target=evidence/('shared-'+hashlib.sha256(path.read_bytes()).hexdigest()[:20]+path.suffix) if path.suffix!='.jsonl' else evidence/(r['id']+'-'+path.name)
    if path.suffix in ['.jsonl']:
     blocks=[json.loads(l)for l in path.read_text().splitlines() if l.strip()];filtered=[b for b in blocks if r['id']in [u.get('id')for u in b.get('units',[])]]
     write(target,filtered)
    else:
     if not target.exists():target.write_bytes(path.read_bytes())
    sources.append({'reference':str(target.relative_to(ROOT)),'sha256':hashlib.sha256(target.read_bytes()).hexdigest()})
  write(evidence/(r['id']+'.json'),{'checkedAt':'2026-10-30','review':r,'retainedSources':sources,'sourceDepth':x['reviewDepth']})
overrides={
 'M412-1':('Already applied','Live owner D1 record UID6e134227261fd0f9a9cf is marked applied on11October2026; checked30October. Preserve original outcome and files. New packet is an additional reference version only; do not submit again.'),
 'M291-1':('Duplicate','English M192 and French Opt. rech. M291 resolve to the same Home Depot job-posting 3-169651 / requisition196866. Use M192; one packet and one application only.'),
 'M117-1':('Prior attempt unconfirmed','This Forum Ventures listing resolves to Limina Demand Generation Associate, retained UID1caab18f83d863ea0eb4. A prior Submit attempt reached CAPTCHA without receipt. Preserve the attempt and existing files; check employer status before retrying.'),
 'M060-2':('Outside scope','Full employer advert requires5+years B2B marketing and sole marketing leadership reporting to the CEO, including lead generation and long-cycle sales. This is senior delivery scope beyond the documented client projects and PPC.'),
 'M186-1':('Outside scope','Full Everist creative/content role requires independent photo and video shooting/editing and an established social creative portfolio. Those practical production skills are not established; general website/PPC experience does not demonstrate them.'),
 'M207-2':('Outside scope','Full Everist social role requires a strong portfolio showing independent photo/video production and end-to-end Instagram/TikTok brand production. That practical portfolio is not established.'),
}
for unit,(decision,reason)in overrides.items():by[unit].update(decision=decision,reason=reason)
content=read(A/'content.json');approved={r['id']:r for r in read(C/'approved.json')};previous={r['id']:r for r in read(C/'before-selected.json')};matches={r['id']:r['existing'][0]for r in read(C/'existing-identity-matches.json')}
routes=read(A/'application-routes.json');emails=read(A/'email-sent-ledger.json')['records'];portals=[read(p)for p in C.glob('*-confirmation-receipt.json')if read(p).get('confirmedSubmitted')];selected=[]
for p in content['roles']:
 if p['id']in previous:
  r=copy.deepcopy(previous[p['id']]);r['decision']=by[p['reviewUnit']]['decision']
 else:
  q=approved[p['reviewUnit']];source=evidence/(q['id']+('-alternative'if q.get('alternativeFor')else'')+'.json')
  # Preserve the exact body captured for this selected role, including primary corrections.
  original=B/q['sourcePath'];target=evidence/('shared-'+hashlib.sha256(original.read_bytes()).hexdigest()[:20]+original.suffix)
  if not target.exists():target.write_bytes(original.read_bytes())
  write(source,{'checkedAt':'2026-10-30','review':q,'retainedSources':[{'reference':str(target.relative_to(ROOT)),'sha256':hashlib.sha256(target.read_bytes()).hexdigest()}],'sourceDepth':q.get('sourceDepth','Source review')})
  match=matches.get(q['id']);score=p['score'];decision='Consider'if q['decision']=='Pursue'else 'Personal step required'if q['decision'].lower().startswith('blocked')else q['decision']
  notes=list(p['private_notes']);r={'id':p['id'],'reviewUnit':p['reviewUnit'],'uid':match['uid']if match else p['uid'],'documentDraftUID':p['uid'],'existingTracked':bool(match),'employer':p['employer'],'title':p['title'],'requisition':p['requisition'],'url':q['sourceURL'],'applicationUrl':q.get('actualApplicationURL')or q['sourceURL'],'decision':decision,'reason':q['reason'],'biggestGap':' '.join(notes),'score':score,'components':{'evidence':score-35,'career':23,'practical':12},'source':str(source.relative_to(ROOT)),'history':'Existing tracking identity retained; current personal history remains authoritative.'if match else'No exact retained vacancy URL match; current owner application history remains authoritative.','privateNotes':notes,'location':q.get('location')or'GTA / Ontario-eligible Canada remote; confirm exact office','pay':'See exact source and decision notes; annual base must exceed C$50,000.','sourceDepth':q.get('sourceDepth','Source review')}
  if not q.get('alternativeFor') and p['reviewUnit']!='M412-1':by[p['reviewUnit']].update(decision=decision,reason=q['reason'],reviewDepth='Complete advert read'if full_depth(q.get('sourceDepth',''))else q.get('sourceDepth','Source review'),sourceReference=r['source'])
  elif q.get('alternativeFor'):r.update(separateAlternative=True,alternativeFor=q['alternativeFor'])
 correction=read(C/'availability-corrections.json').get(p['reviewUnit'])
 if correction:
  r.update(correction);r['privateNotes']=[correction['reason']]+r['privateNotes'];r['biggestGap']=correction['reason'];by[p['reviewUnit']].update(decision=r['decision'],reason=r['reason'])
 r['applicationUrl']=routes.get(r['id'],{}).get('url')or r['applicationUrl']
 row=by[p['reviewUnit']]
 if not r.get('separateAlternative'):row.update(prepared=True,packetId=p['id'],applicationUrl=r['applicationUrl'],url=r['url'])
 else:row['identifiedAlternative']={'packetId':r['id'],'title':r['title'],'url':r['url'],'decision':r['decision'],'note':'Current alternate title cannot be proven the same vacancy as the supplied Corporate title.'}
 sent=next((s for s in emails if s['pairId']==p['id']),None);portal=next((s for s in portals if s['pairId']==p['id']),None)
 if p['reviewUnit']=='M412-1':r.update(decision='Already applied',applicationStatus='Already marked applied in owner record11October2026. Additional reference files only; do not repeat.')
 elif portal:r['applicationStatus']='Submitted; employer confirmation received '+portal['receivedAt']+'. Do not repeat.'
 elif sent:r['applicationStatus']='Application email sent '+sent['sentAt']+'; Gmail Sent verified. Employer acknowledgement not established. Do not resend.'
 else:r['applicationStatus']='Prepared; application not submitted. Current form and history checks remain.'
 activity=read(ROOT/'authoring/workbench/application-activity.json')
 current=next((a for a in activity['records']if a['uid']==r['uid']),None)
 if current and not current.get('confirmedSubmitted')and current.get('state')!='email_sent_receipt_unconfirmed':r['applicationStatus']=current['label']+'. '+current['detail']
 check=B/'completion/portals'/(p['reviewUnit']+'.json')
 if check.exists():
  observed=read(check);r['applicationRouteCheck']={k:observed.get(k)for k in ['checkedAt','status','finalURL','error']if k in observed}
  if not portal and not sent and not current and r['decision']not in['Already applied','Talent pool','Personal step required']:
   if observed.get('status')in[503,429]:r['applicationStatus']='Prepared; application not submitted. Public route returned HTTP'+str(observed['status'])+' during browser checks; this does not prove vacancy closure.'
   elif observed.get('error'):r['applicationStatus']='Prepared; application not submitted. Browser route failed: '+observed['error'].split('\n')[0]
   elif 'linkedin.com'in observed.get('finalURL',''):r['applicationStatus']='Prepared; application not submitted. Public LinkedIn listing checked; application access requires the employer route or signed-in job-seeker flow.'
   else:r['applicationStatus']='Prepared; public route checked. Final application access/questions remain unresolved; no submission claimed.'
 recovered=next((t for t in read(C/'route-review-merged.json')if t['reviewUnit']==p['reviewUnit']),None)
 if recovered:
  r['applicationRouteReview']=recovered
  if not portal and not sent and not current and not correction:r['applicationStatus']='Prepared; not submitted. '+str(recovered['finding'])+' Application access: '+str(recovered['fieldsAndGates'])
 if correction:r['applicationStatus']='Reference files only; no new application. '+correction['reason']
 if not r.get('separateAlternative'):row['nextAction']=r['applicationStatus']
 selected.append(r)
for x in rows:
 if x.get('duplicateOf'):x.update(decision='Duplicate',reason='Repeated supplied employer/title; use '+x['duplicateOf']+' for its substantive review.',nextAction='Use the linked original; no duplicate application.')
 elif not x.get('prepared'):
  x['nextAction']='No new application; preserve prior history.'if x['decision']in ['Duplicate','Closed','Already applied','Prior attempt unconfirmed']else 'Daniel must complete the recorded personal writing or screening step.'if x['decision']=='Personal step required'else 'Exact vacancy identity/body remains unavailable after the recorded source attempts.'if x['decision']=='Source unavailable'else 'Future-opportunity/talent pool; no current vacancy submission claimed.'if x['decision']=='Talent pool'else 'Excluded under the recorded role-specific criteria.'
followups=read(C/'followups.json')if(C/'followups.json').exists()else[]
for f in followups:
 by[f['reviewUnit']].update(decision=f['decision'],reason=f['reason'],reviewDepth='Complete advert read',url=f['url'],applicationUrl=f['applicationUrl'],sourceReference=f['source'],packetId=f['id'],prepared=True,nextAction=f['applicationStatus'])
counts=collections.Counter(r['decision']for r in rows)
assert len(rows)==715 and sum(counts.values())==715
assert not any(r['decision']in ['Verify first','Deprioritize']for r in rows),dict(counts)
old.update(checkedAt=datetime.datetime.now(datetime.timezone.utc).isoformat(),records=rows,prepared=selected,additionalPrepared=followups,scope='All594supplied bullets retained as715expanded role/employer review units. These are not715proven distinct live vacancies. Every unit has an explicit completed screen or specific source/personal/talent-pool disposition; hiring outcomes are not predicted.',limits=['Full adverts were read before preparing the selected roles; title-level senior/regulated/technical exclusions remain explicitly labelled.','Source-unavailable entries retain actual attempts and are not falsely called closed.','Current owner application history and prior unconfirmed attempts remain authoritative.','Prepared files, Gmail Sent delivery and employer-confirmed portal submissions are separate outcomes.'])
old['counts'].update(decisions=dict(counts),fullAdvertReviewUnits=sum(r['reviewDepth']=='Complete advert read'or full_depth(r['reviewDepth'])for r in rows),preparedPairs=len(selected)+len(followups),PDFs=(len(selected)+len(followups))*2,newTrackedRows=sum(not r['existingTracked']for r in selected+followups),existingIdentitiesWithNewReferencePairs=sum(r['existingTracked']for r in selected),applicationEmailsSent=len(emails),portalSubmissions=len(portals),applicationsSubmitted=len(portals),shortlistedUnits=sum(counts[k]for k in ['Consider','Selective stretch']),additionalIdentifiedAlternatives=sum(bool(r.get('separateAlternative'))for r in selected),additionalWritingSamplePDFs=2,completionReviewedUnits=len(decisions))
write(A/'review.json',old);write(A/'selected.json',selected);print(json.dumps(old['counts'],indent=2))
# Keep the downloadable audit summary tied to current receipts instead of a
# manually copied running total. Historical receipt files remain unchanged.
summary=read(C/'SUMMARY.json');activity=read(ROOT/'authoring/workbench/application-activity.json')
batch_uids={r['uid'] for r in selected+followups}
unconfirmed=[r['employer'] for r in activity['records'] if r['uid'] in batch_uids and r.get('state') in ['submission_unconfirmed','submission_attempt_unconfirmed']]
summary.update(checkedAt=old['checkedAt'],portalConfirmed=len(portals),newUnconfirmedAttempts=unconfirmed,profileVersion=read(ROOT/'authoring/candidate-profile/index.json')['current'])
batch_activity=[r for r in activity['records'] if r['uid'] in batch_uids]
summary.update(preparedIdentitiesWithRecordedOutcome=len(batch_activity),preparedApplicationOutcomes=dict(collections.Counter(r['state'] for r in batch_activity)))
write(C/'SUMMARY.json',summary)
