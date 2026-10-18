from pathlib import Path
import json,re,hashlib,collections,urllib.parse,datetime
from lxml import html
P=Path(__file__).parent;R=P.parents[1];old=json.loads((P.parent/'email-applications-20261018/email-route-inventory.json').read_text());rows=old['vacancies'];live={};apis={};rendered={}
for p in (P/'captures').glob('*.json'):
 d=json.loads(p.read_text());d['path']=str(p.relative_to(R));live[d['url']]=d
for p in (P/'ats-captures').glob('*.json'):
 d=json.loads(p.read_text())
 for u in d['vacancyURLs']:
  data=d.get('data',{});body='';title='';closed=False
  if '.myworkdayjobs' in d['apiUrl']:
   j=data.get('jobPostingInfo',{});body=j.get('jobDescription','');title=j.get('title','');closed=j.get('canApply') is False
  elif 'ashbyhq' in d['apiUrl']:
   ident=urllib.parse.urlparse(u).path.rstrip('/').split('/')[-1];j=next((j for j in data.get('jobs',[]) if j.get('id')==ident),{});body=j.get('descriptionHtml') or j.get('descriptionPlain','');title=j.get('title','')
  elif 'smartrecruiters' in d['apiUrl']:
   body='\n'.join(v.get('text','') for v in data.get('jobAd',{}).get('sections',{}).values() if isinstance(v,dict));title=data.get('name','')
  if body:apis[u]={'text':html.fromstring('<div>'+body+'</div>').text_content(),'title':title,'source':str(p.relative_to(R)),'canApplyFalse':closed}
for p in P.glob('rendered-recovery-*.json'):
 v=json.loads(p.read_text()).get('value',{})
 for c in v.get('content',[]):
  if c.get('type')!='text':continue
  try:j=json.loads(c['text'])
  except:continue
  for d in j.get('results',[]):d['source']=str(p.relative_to(R));rendered[d['url']]=d
E=re.compile(r'[\w.+%-]+@[\w.-]+\.[a-zA-Z]{2,}')
out=[];routes=[]
for r in rows:
 u=r['url'];d=live[u];text=d.get('text','');source=d['path'];basis='live_html';api=apis.get(u);rr=rendered.get(u)
 if api and len(api['text'])>500:text=api['text'];source=api['source'];basis='live_public_api'
 elif rr and len(rr.get('text',''))>len(text):text=rr['text'];source=rr['source'];basis='rendered_live_page'
 # JSON-LD description is a source body even when a rendered shell has no text.
 if len(text)<1500:
  def descriptions(v):
   if isinstance(v,dict):
    if v.get('@type')=='JobPosting' and isinstance(v.get('description'),str):yield v['description']
    for z in v.values():yield from descriptions(z)
   elif isinstance(v,list):
    for z in v:yield from descriptions(z)
  des=list(descriptions(d.get('jobJsonLd',[])))
  if des and len(max(des,key=len))>len(text):text=html.fromstring('<div>'+max(des,key=len)+'</div>').text_content();basis='live_job_jsonld'
 pref=text[:1400].lower();closed=bool(re.search(r'this job has expired|this position.{0,50}no longer accepting|posting #?\d+ seems to be closed|job (?:is )?no longer available|position has been filled',pref)) or bool(api and api['canApplyFalse'])
 maintenance='system maintenance' in pref or d['fetchState']=='host_unavailable'
 contacts=[]
 for m in E.finditer(text):contacts.append({'email':m.group(),'context':text[max(0,m.start()-350):m.end()+350],'kind':'visible_text'})
 for a in d.get('mailtoLinks',[]):
  e=urllib.parse.unquote(a[7:].split('?')[0])
  if E.fullmatch(e):contacts.append({'email':e,'context':str([v for v in d.get('outboundLinks',[]) if v['url']==a])[:1000],'kind':'mailto_link'})
 substantial=len(text)>=1500 and not maintenance
 if closed:state='closed_notice'
 elif maintenance:state='maintenance_unresolved'
 elif substantial:state='body_scanned_contact_candidates' if contacts else 'body_scanned_no_literal_email_detected'
 elif d.get('status') in [404,410]:state='not_found_or_gone'
 elif r['sourceCaptureReferences']:state='retained_body_only_current_unresolved'
 else:state='source_unresolved'
 out.append({'url':u,'uid':r.get('uid'),'employer':r['employer'],'title':r['title'],'state':state,'source':source,'sourceBasis':basis,'textCharacters':len(text),'htmlFetchState':d['fetchState'],'htmlStatus':d.get('status'),'previousExactBody':bool(r['sourceCaptureReferences']),'previousSourceReferences':r['sourceCaptureReferences'],'contactCount':len(contacts),'scope':'Automated source/contact coverage. No full human requirement review inferred.'})
 if contacts:routes.append({'url':u,'uid':r.get('uid'),'employer':r['employer'],'title':r['title'],'source':source,'state':state,'contacts':contacts})
summary={'generatedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'exactURLRecords':len(out),'states':dict(collections.Counter(x['state'] for x in out)),'initialCaptureGap':1110,'initialGapNowBodyOrClosure':sum(not x['previousExactBody'] and x['state'] in ['body_scanned_contact_candidates','body_scanned_no_literal_email_detected','closed_notice','not_found_or_gone'] for x in out),'livePublicAPIBodies':len(apis),'renderedRecoveryResults':len(rendered),'newEmailsSent':3,'previousSweepEmailsSent':3,'priorKCISeparate':1,'limitations':['A state for every URL is not full manual review of every vacancy.','A no-literal-email text result is not proof that no application email exists; mailto links also scanned and public obfuscation reviewed separately.','Rate-limited hosts were paused; no circumvention or access denials bypassed.','404/410 indicates unavailable at checked URL, not proof every employer alias is closed.','Job Bank maintenance and blocked/unreadable sources remain explicit unresolved records.','No dashboard deployment; source records only.']}
(P/'coverage.json').write_text(json.dumps({'summary':summary,'records':out},ensure_ascii=False,indent=2)+'\n');(P/'current-contact-candidates.json').write_text(json.dumps(routes,ensure_ascii=False,indent=2)+'\n');print(json.dumps(summary,indent=2))
