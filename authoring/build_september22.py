"""Merge researched vacancies without changing prior tracking identities."""
import copy,csv,hashlib,html,json,re,sys,zipfile,math
from pathlib import Path
from urllib.parse import urlsplit,urlunsplit,parse_qs

ROOT=Path(__file__).resolve().parents[1]; DIST=ROOT/'dist'
INPUT=(ROOT/'authoring/research_september22') if (ROOT/'authoring/research_september22').exists() else ROOT.parent/'research'; DATE='2026-09-22'; AS_OF='2026-09-23'; BATCH=DIST/f'batch_{DATE}'
BATCH.mkdir(exist_ok=True)
def readjs(name):return json.loads((DIST/name).read_text().split('=',1)[1].rstrip(';\n'))
def norm(s):return re.sub(r'[^a-z0-9]+',' ',str(s).lower()).strip()
def urlkey(u):
 try:
  p=urlsplit(u); q=parse_qs(p.query)
  # Keep query-based vacancy identifiers; strip tracking only.
  keys={k:v for k,v in q.items() if k.lower() in ['job','jobid','reqid','opportunityid','jk','gh_jid']}
  return p.netloc.lower().removeprefix('www.')+p.path.rstrip('/')+str(sorted(keys.items()))
 except:return u
D=readjs('data.js');P=readjs('pr-data.js')
for j in P['jobs']:j.pop('career_uid',None)
groups=['jobs','history','held','completed','imports','additions','weekend','blue']
old={j['uid']:j for k in groups for j in D.get(k,[])}
previous_expansion={j['uid']:j for j in D.get('expansion',[])}
previous_expansion_urls={urlkey(j['url']):j for j in previous_expansion.values() if j.get('url')}
bytitle={};byurl={}
for j in old.values():
 bytitle.setdefault((norm(j['employer']),norm(j['title'])),[]).append(j)
 for u in [j.get('url'),j.get('application_url')]+j.get('urls',[]):
  if u:byurl[urlkey(u)]=j
prtitle={}
for j in P['jobs']:prtitle.setdefault((norm(j['employer']),norm(j['title'])),[]).append(j)
prurl={urlkey(j['url']):j for j in P['jobs']}
def same_advert(a,b):
 # Store-level vacancies need an exact identifier: the same title/city is insufficient.
 ar=str(a.get('requisition') or '');br=str(b.get('requisition') or '')
 if ar and br:return ar==br
 if re.search('pharmacy assistant',a.get('title',''),re.I):return False
 return norm(a.get('location',''))==norm(b.get('location',''))

raw=[]
for name in ['environment','office_operations','research_editorial','business_sales','blue_collar','previous_audit','supplemental','category_assistants','correctional','other_routes','wave2','wave3','resources','fifo']:
 path=INPUT/(name+'.json')
 if path.exists():
  rows=json.loads(path.read_text());rows=rows.get('jobs',[]) if isinstance(rows,dict) else rows
  for j in rows:j['_sector']=name
  raw.extend(rows)
if not raw:raise SystemExit('Research is not yet ready.')
exclusions=[];merged={};decisions=[]
for name in ['environment-exclusions','business_sales-excluded','previous_exclusions','blue_collar-excluded-shoppers','wave2-exclusions','wave3-exclusions','resources-exclusions','fifo-exclusions']:
 path=INPUT/(name+'.json')
 if path.exists():
  more=json.loads(path.read_text())
  if isinstance(more,list):exclusions.extend(x for x in more if x.get('url') and x.get('employer') and x.get('title'))
for r in raw:
 r=copy.deepcopy(r)
 if not r.get('employer') or not r.get('title') or not r.get('url'):raise ValueError('Missing vacancy identity: '+str(r))
 if r.get('decision')=='Archive' or r.get('verification')=='Closed' or (r.get('deadline') and r['deadline']<AS_OF) or (r.get('teer') is not None and r['teer'] not in [0,1,2,3]):
  exclusions.append(r);continue
 proven=[m['uid'] for m in r.get('existingMatches',[]) if m.get('uid') in old and m.get('url') and urlkey(m['url'])==urlkey(old[m['uid']].get('url',''))]
 knownuid=r.get('existingUid') or r.get('priorUid') or r.get('uid')
 if r['employer']=='Allied World' and 'underwriter trainee' in r['title'].lower() and 'north american property' in r['title'].lower():knownuid='9e273aeb21eed0bad823'
 prior=old.get(knownuid) or (old[proven[0]] if len(set(proven))==1 else None) or byurl.get(urlkey(r['url']))
 if not prior:
  for candidate in bytitle.get((norm(r['employer']),norm(r['title'])),[]):
   if same_advert(r,candidate):
    prior=candidate;break
 if not prior:prior=previous_expansion.get(knownuid) or previous_expansion_urls.get(urlkey(r['url']))
 if prior and prior['uid'] in previous_expansion:prior=previous_expansion[prior['uid']]
 pr=next((j for j in P['jobs'] if r.get('existingId')==j['id'] or r.get('existingPrId')==j['id']),None) or prurl.get(urlkey(r['url']))
 if not pr:pr=next((j for j in prtitle.get((norm(r['employer']),norm(r['title'])),[]) if same_advert(r,j)),None)
 key=prior['uid'] if prior else hashlib.sha256((norm(r['employer'])+'|'+(r.get('requisition') or urlkey(r['url']))).encode()).hexdigest()[:20]
 if key in merged:
  current=merged[key]
  # An advert read beats search snippets. Never add the same vacancy twice.
  if current['verification']!='Search evidence only' and r.get('verification')=='Search evidence only':continue
  if current.get('decision')=='Consider' and r.get('decision')!='Consider':continue
 merged[key]={**r,'_prior':copy.deepcopy(prior),'_pr':copy.deepcopy(pr),'uid':key}

expansion=[]
for idx,(uid,r) in enumerate(merged.items(),1):
 prior=r.pop('_prior');pr=r.pop('_pr');j=copy.deepcopy(prior or {})
 teer=r.get('teer');noc=r.get('noc');decision=r.get('decision','Verify first')
 if r.get('verification')=='Search evidence only' or noc is None:decision='Verify first'
 fit=max(0,min(100,int(r.get('fitScore',50))));career=max(0,min(100,int(r.get('careerScore',40))))
 practical=90 if re.search('markham|remote',r.get('location',''),re.I) else 75 if re.search('toronto|north york|scarborough|richmond hill|vaughan',r.get('location',''),re.I) else 50
 practical=max(0,min(100,int(r.get('practicalScore',practical))))
 score=math.floor(.6*fit+.25*career+.15*practical+.5)
 new=prior.get('new_vacancy',False) if prior else not pr
 j.update(uid=uid,id=prior.get('id') if prior else f'S22-{idx:03}',kind=prior.get('kind','expansion') if prior else 'expansion',cohort='22–23 September search',employer=r['employer'],title=r['title'],url=r['url'],application_url=r['url'],requisition=r.get('requisition'),location=r.get('location',''),mode=r.get('schedule','See advert'),employment=r.get('schedule','See advert'),pay=r.get('salary','Not stated'),salary_floor=r.get('salaryMinAnnual'),checked=r.get('checkedDate') or DATE,deadline=r.get('deadline'),source_type=r.get('sourceType','Source not classified'),source_status=r.get('verification','Search evidence only'),duties=r.get('sourceExcerpt',''),requirements='; '.join(r.get('essentialRequirements',[])),gap='; '.join(r.get('gaps',[])) or 'No additional gap identified in the available advert. Final application screens are unverified.',evidence='; '.join(r.get('fitEvidence',[])),fit_score=fit,career_score=career,practical_score=practical,priority_score=score,priority=decision,decision=decision,eligibility=decision,noc=noc,teer=teer,noc_confidence=r.get('nocConfidence','Unconfirmed'),teer_note=r.get('nocReason','Duties need confirmation.'),new_vacancy=new,lane=r.get('category',r['_sector']),blue_collar=r['_sector']=='blue_collar',source_urls=r.get('sourceUrls',[r['url']]),raw_research=r,form_note='The listed advert evidence was checked on the date shown below. Later application screens and current acceptance are unverified.',score_reason=f'Individual evidence-fit judgement from the current advert review. Relevant evidence: {"; ".join(r.get("fitEvidence",[]))}. Main gap: {"; ".join(r.get("gaps",[])) or "Final screening remains unverified"}.',application_note='Review the live advert, duty classification and private notes. Use actual permit dates on the form. Nothing has been submitted.',next_action='Check the listed conditions, then review the documents and apply.',initial_stage=prior.get('initial_stage','Prepared') if prior else 'Prepared')
 j['transport']=r.get('transport')
 j['access_blocked']=bool(r.get('access_blocked'))
 j['blue_collar']=j['blue_collar'] or bool(r.get('blueCollar'))
 # Restore a deliberately set-aside outcome. A fresh source check is not a request to reapply.
 if pr:
  j['legacy_pr_id']=pr['id']
  if pr.get('done_marked_at') and not j.get('done_marked_at'):j['done_marked_at']=pr['done_marked_at']
  for row in P['jobs']:
   if row['id']==pr['id']:row['career_uid']=uid
 if new:j['excluded_sales']=False
 if prior and prior.get('excluded_sales'):j['excluded_sales']=True
 official=[u for u in r.get('sourceUrls',[]) if 'statcan.gc.ca' in u or 'noc.esdc' in u]
 j['teer_source']=official[0] if official else None
 j['batch_number']=prior.get('batch_number',300+idx) if prior else 300+idx
 expansion.append(j)

expansion.sort(key=lambda j:(-j['priority_score'],-j['fit_score'],j['employer']))
for i,j in enumerate(expansion,1):j['search_rank']=i
D['expansion']=expansion
exclusions=list({urlkey(x['url']):x for x in exclusions}.values())
D['meta'].update(last_updated=AS_OF,expansion_count=len(expansion),expansion_new=sum(j['new_vacancy'] for j in expansion),expansion_previous=sum(not j['new_vacancy'] for j in expansion),expansion_consider=sum(j['eligibility']=='Consider' for j in expansion),expansion_excluded=len(exclusions))
# Add dated rejected candidates to the existing screening audit without overwriting it.
for x in exclusions:
 checked=x.get('checkedDate') or DATE
 auditkey=hashlib.sha256((checked+'|'+x['url']).encode()).hexdigest()[:20]
 if not any(a.get('uid')==auditkey for a in D['audit']):D['audit'].append(dict(uid=auditkey,employer=x['employer'],title=x['title'],url=x['url'],decision='Archive',reason=x.get('exclusionReason') or x.get('reason') or '; '.join(x.get('gaps',[])) or x.get('verification','Excluded from this search'),checked=checked,kind='audit'))
(ROOT/'authoring/september22_merged.json').write_text(json.dumps(expansion,ensure_ascii=False,indent=2))
(ROOT/'authoring/september22_exclusions.json').write_text(json.dumps(exclusions,ensure_ascii=False,indent=2))
(DIST/'data.js').write_text('window.CAREER_DATA='+json.dumps(D,ensure_ascii=False,separators=(',',':'))+';\n')
(DIST/'pr-data.js').write_text('window.PR_DATA='+json.dumps(P,ensure_ascii=False,separators=(',',':'))+';\n')
print(json.dumps(D['meta'],indent=2))
