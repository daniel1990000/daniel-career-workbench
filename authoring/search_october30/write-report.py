from pathlib import Path
import json,csv,html,zipfile,hashlib,shutil,re,tarfile
A=Path(__file__).parent;ROOT=A.parents[1];D=ROOT/'dist';B=Path('/workspace/career-batch-20261030');OUT=D/'search-october30';OUT.mkdir(exist_ok=True)
read=lambda p:json.loads(Path(p).read_text())
shutil.copyfile(ROOT/'ops/improvements/WORKFLOW-IMPROVEMENTS.txt',D/'workflow-improvements.txt')
def clean(t):
 t=re.sub(r'(?<=\d)(?=[A-Za-z])',' ',str(t));return re.sub(r'(?<=[a-z])(?=C\$)',' ',t)
def esc(t):return html.escape(clean(t),quote=True)
captures=read(B/'source-index.json')+read(B/'priority-sources.json')+[read(p)for p in (B/'remaining-sources').glob('*.json')]
selected_sources={
'O30-MCCARTHY':['careers-mccarthyca.icims.com/jobs/2649','in_iframe=1'],
'O30-KOHL':['kohlandfrisch.com/blog/careers/marketing-coordinator/'],
'O30-MOVABLE':['boards-api.greenhouse.io/v1/boards/movableink/jobs/8221933'],
'O30-IPSOS':['builtintoronto.com/job/market-research-analyst-innovation/11916704'],
'O30-KLICK':['jobs.smartrecruiters.com/Klick1/744000149408370'],
'O30-CISION':['job-boards.eu.greenhouse.io/cision/jobs/5009120101'],
'O30-DENTSU':['wday/cxs/dentsuaegis/DAN_GLOBAL/job/Toronto/Coordinator--Client-Operations_R1132113'],
'O30-MGI':['mgicorp.ca/careers/marketing-coordinator'],
'O30-CDW':['builtin.com/job/marketing-coordinator/11772817'],
'O30-PACIFIC':['linkedin.com/jobs/view/b2b-marketing-coordinator-at-pacific-smoke-international-inc-4462732665'],
}
R=A/'research';R.mkdir(exist_ok=True);mapping=[]
for pid,parts in selected_sources.items():
 matches=[c for c in captures if all(p in c['url']for p in parts)]
 if not matches:raise ValueError('Missing source '+pid)
 c=matches[0];raw=B/c['rawFile'];target=R/(pid+'.raw');shutil.copyfile(raw,target)
 mapping.append({'packetId':pid,'url':c['url'],'capturedAt':c['capturedAt'],'reference':str(target.relative_to(ROOT)),'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'sourceDepth':'Complete advert available; see individual review for source and form limits.'})
bell=read(B/'remaining-sources/50dc2f1addb74b04.json');target=R/'O30-BELL.raw';shutil.copyfile(B/bell['rawFile'],target);mapping.append({'packetId':'O30-BELL','url':bell['url'],'capturedAt':bell['capturedAt'],'reference':str(target.relative_to(ROOT)),'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'sourceDepth':'Complete employer advert'})
for r in read(A/'content.json')['roles']:
 if not r.get('source_capture'):continue
 original=Path(r['source_capture']);target=R/(r['id']+'.source'+original.suffix);shutil.copyfile(original,target)
 mapping.append({'packetId':r['id'],'url':r.get('source_review',{}).get('sourceURL',r['url']),'capturedAt':'2026-10-30','reference':str(target.relative_to(ROOT)),'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'sourceDepth':r.get('source_review',{}).get('sourceDepth','Individual source review; see identity and form limits.')})
(A/'selected-source-map.json').write_text(json.dumps(mapping,ensure_ascii=False,indent=2)+'\n')
review=read(A/'review.json');selected=review['prepared']+review.get('additionalPrepared',[])
activity_by_uid={r['uid']:r for r in read(ROOT/'authoring/workbench/application-activity.json')['records']}
progress=[]
for role in selected:
 status=activity_by_uid.get(role['uid'])
 if status:progress.append({'pairId':role['id'],'uid':role['uid'],'employer':role['employer'],'title':role['title'],'state':status['state'],'outcome':status['label'],'detail':status['detail'],'applicationURL':status.get('url')or role['applicationUrl'],'evidence':status.get('source'),'confirmedSubmitted':bool(status.get('confirmedSubmitted')),'doNotRepeat':bool(status.get('doNotRepeat'))})
with (OUT/'application_progress.csv').open('w',newline='') as f:
 fields=['pairId','employer','title','outcome','detail','applicationURL','evidence','confirmedSubmitted','doNotRepeat'];w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore',lineterminator='\n');w.writeheader()
 for row in progress:w.writerow({k:("'"+v if isinstance(v,str)and v.startswith(('=','+','-','@'))else v) for k,v in row.items()})
(OUT/'application_progress.json').write_text(json.dumps({'preparedIdentities':len(selected),'identitiesWithRecordedOutcome':len(progress),'records':progress},indent=2,ensure_ascii=False)+'\n')
for r in selected:
 folder=OUT/r['id'];notes='\n'.join(map(clean,r['privateNotes']))+'\n\nDecision: '+r['decision']+'\nReason: '+r['reason']+'\n\nApplication URL: '+r['applicationUrl']+'\n\nApplication status: '+r['applicationStatus']+'. Check history and employer questions; do not repeat a sent application.\n';(folder/'preparation_notes.txt').write_text(notes)
 with zipfile.ZipFile(folder/'Daniel_Spurr_application_pair.zip','w',zipfile.ZIP_DEFLATED)as z:
  for name in ['Daniel_Spurr_resume.pdf','Daniel_Spurr_cover_letter.pdf','editable_content.json','cover_letter.txt','preparation_notes.txt']+(['Daniel_Spurr_two_writing_samples.pdf']if r['id']=='O30-MOVABLE'else ['Daniel_Spurr_three_writing_samples.pdf']if r['id']=='O30C-M079-1'else[]):z.write(folder/name,name)
shutil.copyfile(A/'WORKFLOW.txt',OUT/'Improved_prompt_and_workflow.txt')
(OUT/'complete_review.json').write_text(json.dumps(review,ensure_ascii=False,indent=2)+'\n')
with (OUT/'complete_review.csv').open('w',newline='')as f:
 w=csv.writer(f,lineterminator="\n");w.writerow(['Original entry','Review unit','Employer','Role','Decision','Reason','Review depth','Checked','Advert URL','Application URL','Next action','Packet','Duplicate of','Possible sources'])
 for r in review['records']:
  vals=[r['parentId'],r['id'],r['employer'],r['title'],r['decision'],r['reason'],r['reviewDepth'],r['checkedAt'],r['url'],r['applicationUrl'],r['nextAction'],r.get('packetId',''),r.get('duplicateOf',''),' | '.join(s['url']for s in r.get('sourceMatches',[]))]
  w.writerow(["'"+v if isinstance(v,str)and v.startswith(('=','+','-','@'))else v for v in vals])
with zipfile.ZipFile(OUT/'Daniel_Spurr_30_October_application_packs.zip','w',zipfile.ZIP_DEFLATED)as z:
 for r in selected:
  for p in sorted((OUT/r['id']).glob('*')):z.write(p,r['id']+'/'+p.name)
 z.write(OUT/'complete_review.csv','complete_review.csv');z.write(OUT/'Improved_prompt_and_workflow.txt','Improved_prompt_and_workflow.txt')
cards=[]
for r in selected:
 p='search-october30/'+r['id']+'/'
 extra=f'<a href="{p}Daniel_Spurr_two_writing_samples.pdf">Two writing samples PDF</a>'if r['id']=='O30-MOVABLE'else f'<a href="{p}Daniel_Spurr_three_writing_samples.pdf">Three writing samples PDF</a>'if r['id']=='O30C-M079-1'else''
 cards.append(f'''<article class="packet"><div class="packet-top"><span class="decision">{esc(r['decision'])}</span><span>{esc(r['pay'])}</span></div><h3>{esc(r['title'])}</h3><p class="employer">{esc(r['employer'])} · {esc(r['location'])}</p><p>{esc(r['reason'])}</p><p><strong>{esc(r['applicationStatus'])}</strong></p><details><summary>Checks and next action</summary><p>{esc(r['biggestGap'])}</p><p>{'Existing dashboard identity retained; these are additional reference versions.' if r['existingTracked']else 'Added to the existing dashboard. Check any current personal application history before applying.'}</p></details><div class="links"><a href="{p}Daniel_Spurr_resume.pdf">Resume PDF</a><a href="{p}Daniel_Spurr_cover_letter.pdf">Cover letter PDF</a>{extra}<a href="{p}Daniel_Spurr_application_pair.zip" download>Download pair</a><a href="{html.escape(r.get('applicationUrl',r['url']),quote=True)}" target="_blank" rel="noopener">Application route ↗</a></div></article>''')
rows=[]
for r in review['records']:
 sources=''.join(f'<li><a target="_blank" rel="noopener" href="{html.escape(s["url"],quote=True)}">{esc(s["title"])}</a></li>'for s in r.get('sourceMatches',[])[:3])
 source=f'<p><a target="_blank" rel="noopener" href="{html.escape(r["url"],quote=True)}">Source examined ↗</a></p>'if r['url']else '<p>Exact application route unresolved.</p>'
 source+=f'<details><summary>Possible research matches</summary><p>These search matches need identity and advert checks.</p><ul>{sources}</ul></details>'if sources and not r.get('prepared')else''
 text=' '.join([r['parentId'],r['employer'],r['title'],r['decision'],r['reason']]).lower()
 rows.append(f'<details class="review-row" data-decision="{esc(r["decision"])}" data-search="{esc(text)}"><summary><span class="ref">{r["parentId"]}</span><span><strong>{esc(r["title"])}</strong><small>{esc(r["employer"])}</small></span><span class="decision">{esc(r["decision"])}</span></summary><div class="review-body"><p>{esc(r["reason"])}</p><p class="muted">{esc(r["reviewDepth"])} · checked 30 October 2026</p><p><strong>Next:</strong> {esc(r["nextAction"])}</p>{source}</div></details>')
counts=review['counts'];options=''.join(f'<option>{esc(k)}</option>'for k in counts['decisions'])
page=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>30 October job list review | Daniel Spurr</title><link rel="icon" href="favicon.svg"><link rel="stylesheet" href="master-list-october30.css"><script defer src="master-list-october30.js"></script></head><body><main><nav><a href="index.html">← Career dashboard</a><a href="search-reviews.html">Earlier reviews</a></nav><header><p class="eyebrow">30 October 2026</p><h1>Your supplied job list</h1><p class="intro">{counts['originalEntries']} original entries, expanded into {counts['reviewUnits']} role and employer reviews. Open a decision to see its reason and source depth. The prepared roles have tailored documents; the remaining source and qualification checks stay visible.</p><div class="stats"><span><b>{len(selected)}</b>prepared pairs</span><span><b>{counts['fullAdvertReviewUnits']}</b>full advert reviews</span><span><b>{counts['shortlistedUnits']}</b>shortlisted reviews</span><span><b>{counts['applicationEmailsSent']}</b>application emails sent</span></div><div class="downloads"><a href="search-october30/Daniel_Spurr_30_October_application_packs.zip" download>Download all application packs</a><a href="search-october30/complete_review.csv" download>Complete review CSV</a><a href="search-october30/Improved_prompt_and_workflow.txt">Improved prompt and workflow</a><a href="search-october30/Application_answers_and_outcomes.txt">Form answers and outcomes</a><a href="search-october30/application_progress.csv" download>Every application outcome CSV</a></div></header><section><h2>Prepared roles</h2><p>Each pair passed an independent factual review and visual inspection. Preparation does not clear the listed checks or establish a submission.</p><div class="packets">{''.join(cards)}</div></section><section><h2>Every entry and decision</h2><p>Title and source-limited screens are effort priorities, not predictions of rejection. An inaccessible source stays unresolved. Grouped title and employer alternatives retain their original entry reference.</p><div class="filters"><label>Search entries<input id="query" type="search" placeholder="Employer, role or original entry"></label><label>Decision<select id="decision"><option value="">All decisions</option>{options}</select></label><p id="shown" role="status">{len(rows)} reviews</p></div><div id="reviews">{''.join(rows)}</div></section><footer>{counts['applicationEmailsSent']} application emails were verified in Gmail Sent; {counts['portalSubmissions']} portal submissions have employer confirmation. Existing application records and sent files remain authoritative.</footer></main></body></html>'''
(D/'master-list-october30.html').write_text(page)
(A/'REPORT.txt').write_text('30 October2026 supplied master-list review\n\n'+json.dumps(counts,indent=2)+'\n\nEvery original entry has an itemized decision; only the labelled full-advert subset is a complete advert review. Unknown sources and qualification gates remain unresolved. Application emails sent and employer-confirmed portal submissions are counted separately above. Specific access and personal-answer blockers remain visible. Reviewed pairs include additional reference versions for ten existing tracking identities; sent files and application outcomes are preserved.\n')
# Explicit public-evidence allowlist: never archive browser sessions, cookies or email verification codes.
with tarfile.open(A/'research-evidence.tar.gz','w:gz')as archive:
 for folder in [R,A/'completion/vacancy-evidence',B/'sources',B/'remaining-sources',B/'completion/sources',B/'completion/remaining207-sources']:
  for p in sorted(folder.rglob('*')):
   if p.is_file()and p.suffix in ['.json','.raw','.txt']:
    arc=('retained/'+str(p.relative_to(A)))if p.is_relative_to(A)else('public-captures/'+str(p.relative_to(B)))
    archive.add(p,arcname=arc)
print(json.dumps({'pairs':len(selected),'reviewUnits':len(rows),'researchArchiveBytes':(A/'research-evidence.tar.gz').stat().st_size}))
# Reconcile the transparency download from exact current receipts and retained
# form-answer records. Preserve the earlier narrative as dated history.
completion=A/'completion'
receipts=[read(p) for p in completion.glob('*-confirmation-receipt.json') if read(p).get('confirmedSubmitted')]
activity=read(ROOT/'authoring/workbench/application-activity.json')['records']
batch_uids={r['uid'] for r in selected}
unconfirmed=[r for r in activity if r['uid'] in batch_uids and r.get('state') in ['submission_unconfirmed','submission_attempt_unconfirmed']]
lines=['Application form answers and outcomes — current receipt ledger', '', f"{len(receipts)} employer-confirmed portal applications; {len(read(A/'email-sent-ledger.json')['records'])} Gmail Sent-verified application emails; {len(unconfirmed)} unconfirmed portal Submit attempts. Unconfirmed attempts are not counted as submitted.", '', 'Current defaults: Toronto for Toronto roles; lowest advertised salary figure alone, or the fixed band containing it. Canadian open work permit through February 2029; no indefinite authorization claimed. Beginner French; no full driving licence; not enrolled. White, male, straight, not trans, not Indigenous, not disabled and not a veteran, as supplied. British citizenship is recovered from the saved original instructions; no other citizenship or Hispanic/Latino identity is inferred.', '', 'Recorded form answers (JSON keys preserve the exact retained answer record):']
for p in sorted(completion.glob('*-questions.json')):
 q=read(p);role=next((r for r in selected if r['id']==q.get('pairId')),None)
 if not role:continue
 lines.extend(['',role['employer']+' — '+role['title'],json.dumps(q,ensure_ascii=False,indent=2)])
lines.extend(['','Unconfirmed attempts — do not blindly repeat: '+', '.join(r['employer'] for r in unconfirmed), '', 'Earlier narrative and checkpoint totals (historical; current totals are above)', '', (completion/'form-answer-history-through32.txt').read_text()])
(OUT/'Application_answers_and_outcomes.txt').write_text('\n'.join(lines).rstrip()+'\n')
