#!/usr/bin/env python3
"""Index explicit email application routes in retained public advert captures; never contacts employers."""
import json,re,html,gzip,hashlib,datetime,collections,urllib.parse,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'authoring/email-applications-20261018'
# User's current facts, read in AGENTS.md, override older dated preference text.
FACTS={'workPermitExpiry':'February 2029 (month only)','start':'immediate','salary':'annual base above CAD 50,000; preferred CAD 55,000-65,000+','French':'not fluent','fullDriversLicence':'not held','excludedCandidateHistory':'retail/frontline/general-service work'}
DASH=json.loads(Path('/tmp/email-dashboard-rows.json').read_text())
LEADS=json.loads((ROOT/'authoring/search_october18/dashboard-data.json').read_text())['leads']
HIST=json.loads((ROOT/'authoring/search_october16/existing-records.json').read_text())
REC=json.loads((ROOT/'authoring/search_october18/dashboard-data.json').read_text())

def canonical(u):
 if not isinstance(u,str) or not u.startswith(('http://','https://')):return ''
 p=urllib.parse.urlsplit(u.strip()); path=urllib.parse.unquote(p.path).rstrip('/')
 # preserve meaningful query identifiers when path is an application page; remove tracking only
 qs=urllib.parse.parse_qsl(p.query,keep_blank_values=True)
 qs=[(k,v) for k,v in qs if k.lower() not in {'ref','refid','trackingid','position','pagenum','source','utm_source','utm_medium','utm_campaign'}]
 return urllib.parse.urlunsplit((p.scheme.lower(),p.netloc.lower(),path,urllib.parse.urlencode(qs,doseq=True),''))

def normalize_record(r,collection):
 if not isinstance(r,dict):return None
 u=r.get('url') or r.get('source_url') or r.get('application_url') or ''
 return {'id':str(r.get('id') or r.get('uid') or r.get('key') or ''),'uid':r.get('uid'),'key':r.get('key'),'title':r.get('title') or r.get('name') or '', 'employer':r.get('employer') or r.get('company') or '', 'url':u,'canonicalUrl':canonical(u),'location':r.get('location') or '', 'deadline':r.get('deadline') or r.get('valid_through') or r.get('closing_date'),'status':r.get('status') or r.get('application_note') or r.get('initial_stage') or r.get('applicationState'),'history':r.get('history') or r.get('application_note') or r.get('initial_stage') or '', 'sourceCollection':collection,'sourceFile':None}
# Universe from current dashboard plus all 1019 reviewed leads and prior career-only source ledger.
universe=[]
for r in DASH: universe.append(normalize_record(r,'dist-dashboard-all-history-and-leads'))
for r in LEADS: universe.append(normalize_record(r,'oct18-reviewed-leads'))
for r in HIST: universe.append(normalize_record(r,'oct16-existing-records-ledger'))
for r in REC.get('recommendations',[]): universe.append(normalize_record(r,'oct18-recommendations'))
# retain records with a canonical vacancy URL; exact URL identity is the only automatic merge key
byurl=collections.defaultdict(list)
for r in universe:
 if r and r['canonicalUrl']:byurl[r['canonicalUrl']].append(r)
unique=[]
for url,rs in byurl.items():
 base=next((x for x in rs if x['sourceCollection']=='dist-dashboard-all-history-and-leads'),rs[0]).copy()
 base['recordReferences']=[{'id':x['id'],'uid':x['uid'],'title':x['title'],'employer':x['employer'],'sourceCollection':x['sourceCollection'],'status':x['status'],'deadline':x['deadline']} for x in rs]
 # keep alternate title/employer facts visible, without merging distinct requisitions
 base['possibleIdentityConflicts']=sorted({(x['employer'],x['title']) for x in rs if x['employer'] and x['title']})
 unique.append(base)

# Retained primary-source/ad capture locations. No network calls are made.
CAPTURE_DIRS=['authoring/search_october18','authoring/search_october17_live/sources','authoring/search_october17/sources','authoring/search_october16','authoring/search_october10_full/sources','authoring/search_october06_full/sources','authoring/search_wsp_october16','authoring/career_only_october16','authoring/wide_search_2026-09-19/adverts','authoring/extra_search_2026-09-19/adverts','authoring/typesafe_search_2026-09-19/adverts','authoring/published_september19']
EXT={'.json','.jsonl','.md','.txt','.html','.htm','.gz'}
files=set()
for d in CAPTURE_DIRS:
 p=ROOT/d
 if p.exists():
  for f in p.rglob('*'):
   if f.is_file() and (f.suffix.lower() in EXT or f.name.endswith('.json.gz')) and '__pycache__' not in f.parts:files.add(f)
EMAIL=re.compile(r'(?i)(?<![\w.+-])(?:[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}|[A-Z0-9._%+-]+\s*\(at\)\s*[A-Z0-9.-]+\.[A-Z]{2,})(?![\w.-])')

def normalize_email(value):
 return re.sub(r'\s*\(at\)\s*','@',value,flags=re.I).strip('.,;:').replace(' ','')
TEXT_KEYS={'fulltext','fulllongtext','full_advert_text','description','descriptionhtml','body','html','text','content','rawtext','advert','jobdescription'}
URL_KEYS={'url','sourceurl','source_url','finalurl','joburl','postingurl','canonicalurl'}
TITLE_KEYS={'title','jobtitle','role','positiontitle','position'}
EMP_KEYS={'employer','company','organization','organisation','client'}
DATE_KEYS={'capturedat','checkedat','sourcechecked','checked_date','retrievedat'}
DEADLINE_KEYS={'deadline','closingdate','closing_date','validthrough','applicationdeadline','expires'}

def strip_text(s):
 s=html.unescape(html.unescape(s))
 s=re.sub(r'<(script|style)\b[^>]*>.*?</\1>',' ',s,flags=re.I|re.S)
 s=re.sub(r'<[^>]+>',' ',s)
 return re.sub(r'\s+',' ',s).strip()

def route_class(text,start,end):
 left=max(0,start-260);right=min(len(text),end+260);win=text[left:right]
 # determine exact local sentence or paragraph around address for stronger boundary
 a=max(text.rfind('.',left,start),text.rfind('\n',left,start),text.rfind('>',left,start))+1
 b=min([z for z in [text.find('.',end,right),text.find('\n',end,right),text.find('<',end,right),right] if z>=0])
 sent=text[a:b]
 # Classify the address by a direct submission instruction, not merely nearby application terminology.
 direct=text[max(0,start-220):min(len(text),end+120)]
 if re.search(r'(?:submit|send|email|forward).{0,180}(?:application|resume|résumé|cover letter|CV|letter of interest).{0,120}(?:to|via email)|(?:to apply|submit application|submit applications|email your (?:resume|application)|send your (?:resume|application)).{0,100}',direct,re.I|re.S):return 'explicit_email_application',sent.strip()
 if re.search(r'accommodat|accessib|disabilit|interview.{0,30}support|selection process.{0,30}accommod',sent,re.I):return 'accommodation_only',sent.strip()
 if re.search(r'privacy|personal information|data protection|unsubscribe|privacy officer',sent,re.I):return 'privacy_only',sent.strip()
 if re.search(r'(for further information|questions? (?:about|regarding|on) (?:the )?(?:application|recruitment) process|contact.{0,45}(?:with questions|for (?:more )?information|about the role|regarding the position))',sent,re.I):return 'recruiter_or_process_contact',sent.strip()
 if re.search(r'(send|submit|email|forward|apply|application|resume|résumé|cover letter|CV\b|letter of interest|application materials)',sent,re.I):
  return 'explicit_email_application',sent.strip()
 if re.search(r'(questions|more information|inquir|contact.{0,35}(?:about|regarding|position|role|application)|recruitment process|application process)',sent,re.I):return 'recruiter_or_process_contact',sent.strip()
 if re.search(r'contact|reach|email us|call us',sent,re.I):return 'general_contact',sent.strip()
 # Look for application context in nearby sentences only, not remote footer boilerplate.
 if re.search(r'(apply|application|resume|résumé|cover letter|send your CV|submit your CV)',win,re.I) and not re.search(r'accommodat|privacy|personal information',win,re.I):return 'possible_email_application_context',win.strip()
 return 'general_or_unclear',sent.strip()

route_hits=[]; source_objects=[]; scanned=0; parsed_json=0; errors=[]
for fp in sorted(files):
 try:
  raw=fp.read_bytes()
  if len(raw)>100_000_000: errors.append({'file':str(fp.relative_to(ROOT)),'error':'Skipped file over 100 MB'});continue
  text=gzip.decompress(raw).decode('utf-8','ignore') if fp.suffix=='.gz' else raw.decode('utf-8','ignore')
  scanned+=1; source_hash=hashlib.sha256(raw).hexdigest()
  handled=False
  if fp.suffix.lower() in {'.json','.jsonl'}:
   try:
    obj=json.loads(text);parsed_json+=1;handled=True
    def walk(v,anc=None):
     anc=dict(anc or {})
     if isinstance(v,dict):
      here=dict(anc)
      for k,val in v.items():
       if isinstance(val,(str,int,float)):
        lk=k.lower()
        if lk in URL_KEYS and str(val).startswith('http'):here['url']=str(val)
        elif lk in TITLE_KEYS and len(str(val))<300:here['title']=str(val)
        elif lk in EMP_KEYS and len(str(val))<250:here['employer']=str(val)
        elif lk in DATE_KEYS:here['capturedAt']=str(val)
        elif lk in DEADLINE_KEYS:here['deadline']=str(val)
        elif lk in {'id','uid','key','requisition','requisitionid','postingid','jobid'}:here[lk]=str(val)
      for k,val in v.items():
       if isinstance(val,str) and (k.lower() in TEXT_KEYS or (len(val)>300 and EMAIL.search(val))):
        for m in EMAIL.finditer(val):
         email=normalize_email(m.group())
         cl,ctx=route_class(val,m.start(),m.end())
         route_hits.append({'sourceFile':str(fp.relative_to(ROOT)),'sourceHash':source_hash,'email':email,'routeClass':cl,'exactContext':strip_text(ctx)[:1200],'title':here.get('title',''),'employer':here.get('employer',''),'sourceUrl':here.get('url',''),'capturedAt':here.get('capturedAt'),'sourceDeadline':here.get('deadline'),'sourceField':k,'sourceBodyHash':hashlib.sha256(val.encode()).hexdigest(),'recordHint':{key:here[key] for key in ('id','uid','key','requisition','requisitionid','postingid','jobid') if key in here}})
       elif isinstance(val,(dict,list)):walk(val,here)
     elif isinstance(v,list):
      for q in v:walk(q,anc)
    walk(obj)
   except Exception:handled=False
  if not handled and EMAIL.search(text):
   for m in EMAIL.finditer(text):
    cl,ctx=route_class(text,m.start(),m.end());route_hits.append({'sourceFile':str(fp.relative_to(ROOT)),'sourceHash':source_hash,'email':normalize_email(m.group()),'routeClass':cl,'exactContext':strip_text(ctx)[:1200],'title':'','employer':'','sourceUrl':'','capturedAt':None,'sourceDeadline':None,'sourceField':'whole_file','sourceBodyHash':source_hash,'recordHint':{}})
 except Exception as e:errors.append({'file':str(fp.relative_to(ROOT)),'error':type(e).__name__+': '+str(e)[:200]})

# Exact vacancy URL association where capture has a canonical URL. Title/employer-only is possible match, never automatic.
for h in route_hits:
 cu=canonical(h.get('sourceUrl'))
 h['matchedDashboardRecords']=[{'id':r['id'],'uid':r['uid'],'title':r['title'],'employer':r['employer'],'collection':r['sourceCollection'],'deadline':r['deadline'],'status':r['status']} for r in byurl.get(cu,[])] if cu else []
# Consolidate same address/context per source URL, retaining every source capture reference.
groups={}
for h in route_hits:
 key=(canonical(h.get('sourceUrl')) or h['sourceFile']+'#'+h.get('title',''),h['email'].lower(),h['routeClass'],re.sub(r'\s+',' ',h['exactContext']).casefold())
 g=groups.setdefault(key,{'identityUrl':canonical(h.get('sourceUrl')),'title':h.get('title',''),'employer':h.get('employer',''),'email':h['email'],'routeClass':h['routeClass'],'exactContext':h['exactContext'],'sourceReferences':[],'matchedDashboardRecords':h['matchedDashboardRecords'],'sourceDeadlines':[]})
 ref={'file':h['sourceFile'],'sha256':h['sourceHash'],'bodySha256':h['sourceBodyHash'],'capturedAt':h.get('capturedAt'),'field':h.get('sourceField'),'recordHint':h.get('recordHint')}
 if ref not in g['sourceReferences']:g['sourceReferences'].append(ref)
 if h.get('sourceDeadline') and h['sourceDeadline'] not in g['sourceDeadlines']:g['sourceDeadlines'].append(h['sourceDeadline'])
route_rows=list(groups.values())

# Per-vacancy capture coverage. A capture with no email is only a negative scan of retained text, not proof no route exists.
matched_urls=set()
for h in route_hits:
 if canonical(h.get('sourceUrl')):matched_urls.add(canonical(h['sourceUrl']))
# All source records that were captured, whether or not they contained an email.
all_captures=set()
for h in route_hits:
 if canonical(h.get('sourceUrl')):all_captures.add(canonical(h['sourceUrl']))
# Source captures with no email are identified from structured capture object nodes in this pass only when url + body fields exist.
source_record_index={}
for fp in sorted(files):
 try:
  raw=fp.read_bytes(); text=gzip.decompress(raw).decode('utf-8','ignore') if fp.suffix=='.gz' else raw.decode('utf-8','ignore')
  if fp.suffix.lower() not in {'.json','.jsonl'}:continue
  obj=json.loads(text)
  def wi(v,anc=None):
   anc=dict(anc or {})
   if isinstance(v,dict):
    here=dict(anc); body=[]
    for k,val in v.items():
     if isinstance(val,str):
      lk=k.lower()
      if lk in URL_KEYS and val.startswith('http'):here['url']=val
      elif lk in TITLE_KEYS and len(val)<300:here['title']=val
      elif lk in EMP_KEYS and len(val)<250:here['employer']=val
      elif lk in DATE_KEYS:here['capturedAt']=val
      if lk in TEXT_KEYS and len(val)>150:body.append(val)
    if here.get('url') and body:
     u=canonical(here['url']); ent=source_record_index.setdefault(u,{'url':here['url'],'canonicalUrl':u,'titles':[],'employers':[],'captures':[],'bodyHashes':[],'emailsFound':False})
     if here.get('title') and here['title'] not in ent['titles']:ent['titles'].append(here['title'])
     if here.get('employer') and here['employer'] not in ent['employers']:ent['employers'].append(here['employer'])
     cref={'file':str(fp.relative_to(ROOT)),'sha256':hashlib.sha256(raw).hexdigest(),'capturedAt':here.get('capturedAt')}
     if cref not in ent['captures']:ent['captures'].append(cref)
     for b in body:
      bh=hashlib.sha256(b.encode()).hexdigest()
      if bh not in ent['bodyHashes']:ent['bodyHashes'].append(bh)
      if EMAIL.search(b):ent['emailsFound']=True
    for val in v.values():
     if isinstance(val,(dict,list)):wi(val,here)
   elif isinstance(v,list):
    for q in v:wi(q,anc)
  wi(obj)
 except:pass
# assign source coverage to universe by exact URL
for r in unique:
 src=source_record_index.get(r['canonicalUrl'])
 r['captureCoverage']='retained_full_or_substantial_source_body_found' if src else 'no_exact_url_source_body_found_in_retained_capture_set'
 r['sourceCaptureReferences']=src['captures'] if src else []
 r['captureBodyHashes']=src['bodyHashes'] if src else []
 r['emailFoundInCapturedBody']=bool(src and src['emailsFound'])
 r['emailRouteFindings']=[{'email':g['email'],'routeClass':g['routeClass'],'context':g['exactContext']} for g in route_rows if g['identityUrl']==r['canonicalUrl']]

# Source-level explicit application route candidates only; this is a routing lead, not candidate eligibility approval.
apply_rows=[g for g in route_rows if g['routeClass']=='explicit_email_application']
# Preserve history/status/deadline only from exact URL records; do not infer application submission from a prepared packet.
for g in apply_rows:
 g['exactDashboardRecords']=byurl.get(g['identityUrl'],[]) if g['identityUrl'] else []
 g['candidateSuitability']='parent_review_required'

# Provide searchable outputs. Write compact summary alongside exhaustive event/source inventory.
summary={'generatedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':{'currentDistDashboardRecords':len(DASH),'oct18ReviewedLeads':len(LEADS),'oct16HistoricalExistingRecords':len(HIST),'oct18Recommendations':len(REC.get('recommendations',[])),'uniqueVacancyURLsExact':len(unique),'identityRule':'Canonical exact URL (tracking params removed); no employer/title-only merge. Similar titles or requisitions remain separate unless exact URL matches.'},'captureScan':{'directories':CAPTURE_DIRS,'filesDiscovered':len(files),'filesScanned':scanned,'jsonFilesParsed':parsed_json,'emailOccurrencesBeforeDedup':len(route_hits),'uniqueAddressOccurrences':len(route_rows),'sourceObjectsWithUrlAndBody':len(source_record_index),'sourceUrlsWithCapturedBody':len(source_record_index),'emailApplicationRouteRows':len(apply_rows),'otherEmailRouteRows':sum(g['routeClass']!='explicit_email_application' for g in route_rows),'universeExactUrlsWithRetainedSourceBody':sum(r['captureCoverage']=='retained_full_or_substantial_source_body_found' for r in unique),'universeExactUrlsNoRetainedCapture':sum(r['captureCoverage']!='retained_full_or_substantial_source_body_found' for r in unique),'universeExactUrlsWithAnyEmailInSourceBody':sum(r['emailFoundInCapturedBody'] for r in unique),'errors':errors[:100]},'routeClassCounts':dict(collections.Counter(g['routeClass'] for g in route_rows)),'candidateEmailRouteCount':len(apply_rows),'importantLimit':'A negative result means no explicit email route was found in the retained body capture, not that none exists. Records without an exact captured full/substantial body are marked no source body; no live network checks were made. Accommodation/privacy/general contact addresses are separate and are not application routes. Source deadline/status may be historical; verify before any action.','candidateFacts':FACTS}
(OUT/'email-route-inventory.json').write_text(json.dumps({'summary':summary,'vacancies':unique,'emailRoutes':route_rows},ensure_ascii=False,indent=2)+'\n')
(OUT/'candidate-email-routes.json').write_text(json.dumps({'generatedAt':summary['generatedAt'],'routeCount':len(apply_rows),'routes':apply_rows},ensure_ascii=False,indent=2)+'\n')
(OUT/'coverage-summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(summary,ensure_ascii=False,indent=2))
print('APPLY ROUTES')
for g in apply_rows: print(g['title'],g['employer'],g['email'],g['identityUrl'],g['exactContext'][:240])
