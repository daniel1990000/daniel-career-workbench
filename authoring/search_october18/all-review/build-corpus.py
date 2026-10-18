import json,re,hashlib,html,datetime
from pathlib import Path
from html.parser import HTMLParser
ROOT=Path('.')
OUT=Path('authoring/search_october18/all-review');RAW=Path('work/all-review-o18')
RAW.mkdir(parents=True,exist_ok=True)

def load(p): return json.load(open(p))
def clean_markup(s):
    s=s or ''
    for _ in range(8):
        decoded=html.unescape(s)
        if decoded==s:break
        s=decoded
    class P(HTMLParser):
        def __init__(self):super().__init__();self.skip=0;self.parts=[]
        def handle_starttag(self,t,a):
            if t in ('script','style'):self.skip+=1
            if not self.skip and t in ('p','li','h1','h2','h3','h4','br','div','tr'):self.parts.append('\n')
        def handle_endtag(self,t):
            if t in ('script','style') and self.skip:self.skip-=1
        def handle_data(self,d):
            if not self.skip:self.parts.append(d)
    p=P();p.feed(s or '');return re.sub(r'[ \t\xa0]+',' ','\n'.join(p.parts)).strip()
def sha(s):return hashlib.sha256((s or '').encode()).hexdigest()
# Exact 679-row visible dashboard order defines stable indices.
data=load('authoring/search_october18/dashboard-data.json'); leads=data['leads']
assert len(leads)==679
# Full main scanner source responses, including uncapped provider descriptions.
run='authoring/career-ops/runs/2026-10-18T00-43-29-548Z/boards.json';boards=load(run);main={}
for b in boards:
 for j in b.get('jobs',[]):
  u=j.get('url')
  if u:main[u]={**j,'_provider':b.get('provider'),'_boardName':(b.get('board') or {}).get('name')}
# Expanded ATS + WorkInNonProfits full captures.
expanded=load('authoring/search_october18/expansion/leads.json')['candidates']; ats={};winp={}
for x in expanded:
 u=x.get('url');p=x.get('sourcePath','')
 if not u:continue
 if x.get('source')=='WorkInNonProfits':winp[u]=x
 elif x.get('source')=='ATS':
  try:
   filename=p.split('#')[0]; board=load(filename)
   raw=None
   for req in board.get('requests',[]):
    resp=req.get('response'); records=resp.get('jobs',[]) if isinstance(resp,dict) else (resp if isinstance(resp,list) else [])
    raw=next((z for z in records if z.get('absolute_url')==u or z.get('url')==u or z.get('hostedUrl')==u),None)
    if raw:break
   parsed=next((z for z in board.get('jobs',[]) if z.get('url')==u),None)
   body=(raw or {}).get('content') or (raw or {}).get('description') or (parsed or {}).get('description') or ''
   if x.get('provider')=='lever' and raw:
    sections=[body]
    for section in raw.get('lists') or []:
     if section.get('text'):sections.append(section['text'])
     if section.get('content'):sections.append(section['content'])
    if raw.get('additional'):sections.append(raw['additional'])
    body='\n\n'.join(sections)
   if body:ats[u]={'body':body,'path':p,'capturedAt':x.get('capturedAt'),'provider':x.get('provider'),'sourceHash':board.get('job_sha256') or x.get('sourceDescriptionSha256'),'raw':raw}
  except Exception as e: print('ATS source parse error',u,str(e))
# WinP exact visible body extracted from captured page.
winp_raw={x['url']:x for x in load('work/search-oct18/workinnonprofits/winp-extracted.json')}
# GovJobs full advert source pages, 19 source bodies.
gov={}
for x in load('authoring/search_october18/expansion/govjobsgta-full-ads.json')['candidates']:
 u=x.get('url');p=x.get('sourceHtmlPath')
 if not u or not p:continue
 try:
  raw=Path(p).read_text(errors='replace'); m=re.search(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>',raw,re.S);body=''
  if m:
   jd=json.loads(m.group(1));body=clean_markup(jd.get('description',''))
  if body:gov[u]={'body':body,'path':p,'captureHash':x.get('sourceHtmlSha256'),'capturedAt':x.get('readAt'),'originalEmployerUrl':x.get('originalEmployerUrl')}
 except Exception as e:print('Gov parse error',u,str(e))
# CharityVillage full detail captures, exact content field.
cv={}
for x in load('authoring/search_october18/expansion/charityvillage-full-ads.json')['rows']:
 u=x.get('url');p=x.get('detailCapturePath')
 if not u or not p:continue
 try:
  raw=Path(p).read_text(errors='replace');m=re.search(r'<script id="__NEXT_DATA__" type="application/json">(.*?)</script>',raw,re.S)
  if not m:continue
  jd=json.loads(m.group(1))['props']['pageProps']['data']['jobByPath']['content'];body=clean_markup(jd.get('description',''))
  cv[u]={'body':body,'path':p,'captureHash':x.get('detailCaptureSha256'),'capturedAt':x.get('captureCheckedAt') or x.get('captureCheckedAt'),'originalEmployerUrl':jd.get('file') or jd.get('applicationLink'),'job':jd}
 except Exception as e:print('CV parse error',u,str(e))
# Incremental fetched public source captures always override lower-depth saved bodies.
manual={}
for fp in Path('work/all-review-o18/retrieval').glob('*/*.json'):
 try:
  cap=load(fp);manual[int(cap.get('index'))]=cap
 except Exception:pass
# Existing full body map from sources.
corpus=[]
for idx,row in enumerate(leads,1):
 u=row['url'];body='';source='';sourceRef='';retrieval='missing_body';retrievalStatus='pending';captureHash=None;capturedAt=row.get('checkedAt'); depth='listing_excerpt_only'
 if u in main:
  mj=main[u];body=mj.get('description') or '';source='saved_main_provider_run';sourceRef=run+'#/provider-job/'+sha(u)[:12];provider=mj.get('_provider');lever_partial=provider=='lever';greenhouse_cap=provider=='greenhouse' and len(body)>=4000;complete=bool(body) and not lever_partial and not greenhouse_cap;retrievalStatus='recovered' if complete else 'pending';depth='complete_raw_provider_description_from_saved_run' if complete else ('lever_descriptionPlain_missing_api_lists' if lever_partial else ('greenhouse_description_at_4000_char_cap_unresolved' if greenhouse_cap else 'listing_metadata_only'));captureHash=None
 elif u in ats:
  a=ats[u];body=clean_markup(a['body']);source='saved_expanded_ATS_provider_payload';sourceRef=a['path'];captureHash=a.get('sourceHash');capturedAt=a.get('capturedAt');retrievalStatus='recovered';depth='complete_provider_job_description'
 elif u in winp_raw:
  a=winp_raw[u];body=a.get('visibleText') or '';source='saved_WorkInNonProfits_full_HTML';sourceRef=a.get('rawPath');captureHash=a.get('rawSha256');capturedAt=a.get('capturedAt');retrievalStatus='recovered';depth='complete_visible_job_page_with_navigation' if body else 'missing_body'
 elif u in gov:
  a=gov[u];body=a['body'];source='saved_GovJobsGTA_detail_HTML_JSONLD';sourceRef=a['path'];captureHash=a.get('captureHash');capturedAt=a.get('capturedAt');retrievalStatus='recovered';depth='complete_advert_description'
 elif u in cv:
  a=cv[u];body=a['body'];source='saved_CharityVillage_detail_HTML_job_description';sourceRef=a['path'];captureHash=a.get('captureHash');capturedAt=a.get('capturedAt');retrievalStatus='recovered';depth='complete_advert_description'
 if idx in manual:
  cap=manual[idx];body=clean_markup(cap.get('fullText') or '');source='fetched_public_'+str(cap.get('provider') or 'source');sourceRef=cap.get('sourceRef');captureHash=cap.get('rawResponseSha256');capturedAt=cap.get('capturedAt');retrievalStatus='recovered' if body else 'pending';depth='complete_public_API_or_employer_advert' if body else 'listing_metadata_only'
  if cap.get('captureDepth')=='complete_visible_job_page_with_navigation':depth=cap['captureDepth']
 if body and depth not in ('provider_description_at_4000_char_cap_unresolved','greenhouse_description_at_4000_char_cap_unresolved','lever_descriptionPlain_missing_api_lists','listing_metadata_only'): retrieval='recovered';retrievalStatus='recovered'
 elif depth in ('provider_description_at_4000_char_cap_unresolved','greenhouse_description_at_4000_char_cap_unresolved','lever_descriptionPlain_missing_api_lists'): retrieval='pending';retrievalStatus='pending'
 elif not body: retrieval='pending';retrievalStatus='pending'
 employer=row.get('employer'); location=row.get('location'); resolvedMeta={}
 # GovJobs detail HTML's document title/description provides source-visible employer/location even when JSON-LD body is only a title.
 if idx in manual and manual[idx].get('provider')=='govjobsgta':
  rawhtml=manual[idx].get('rawResponse') or ''
  mt=re.search(r'<title[^>]*>(.*?)</title>',rawhtml,re.I|re.S)
  md=re.search(r'<meta[^>]+name=[\"\']description[\"\'][^>]+content=[\"\'](.*?)[\"\']',rawhtml,re.I|re.S)
  titlemeta=clean_markup(mt.group(1)) if mt else ''
  if ' — ' in titlemeta:
   parts=titlemeta.split(' — ',1); resolvedMeta['resolvedEmployer']=parts[1].split(' | ')[0].strip()
  if md:
   desc=html.unescape(md.group(1))
   lm=re.search(r' in ([^.]+)',desc)
   if lm:resolvedMeta['resolvedLocation']=lm.group(1).strip()
   if not resolvedMeta.get('resolvedEmployer'):
    em=re.search(r' at (.+?) in ',desc)
    if em:resolvedMeta['resolvedEmployer']=em.group(1).strip()
  if employer in (None,'Employer needs checking') and resolvedMeta.get('resolvedEmployer'):employer=resolvedMeta['resolvedEmployer']
  if location in (None,'Location needs checking') and resolvedMeta.get('resolvedLocation'):location=resolvedMeta['resolvedLocation']
 sourceerr=None
 if 'jobbank.gc.ca' in (u or '').lower():
  retrievalStatus='source_blocked_robots_policy_unavailable_503';retrieval='blocked';depth='source_blocked_robots_policy_unavailable';source='jobbank_robots_check';sourceRef='authoring/search_october18/all-review/source-errors.json#/records/0';capturedAt=None;sourceerr='https://www.jobbank.gc.ca/robots.txt returned HTTP 503 at Sun, 18 Oct 2026 01:45:00 GMT; receipt and 91-byte response are retained at authoring/search_october18/all-review/source-captures/jobbank-robots-attempt.json. Earlier follow-up attempts at 2026-10-18T01:37:32.543Z and 01:39:08.837Z failed. No posting page fetched.'
 if body and idx in manual and manual[idx].get('provider')=='govjobsgta' and len(body)<250:
  depth='limited_GovJobs_detail_title_or_listing_only';retrievalStatus='limited_source';retrieval='limited'
 corpus.append({'index':idx,'identity':row.get('key') or row.get('url'),'title':row.get('title'),'employer':employer,'location':location,'resolvedEmployer':resolvedMeta.get('resolvedEmployer'),'resolvedLocation':resolvedMeta.get('resolvedLocation'),'url':u,'dashboardSource':row.get('source'),'checkedAt':row.get('checkedAt'),'fullText':body,'captureDepth':depth if body else ('source_blocked_robots_policy_unavailable' if sourceerr else 'no_complete_body_yet'),'sourceRef':sourceRef or row.get('source'),'sourceType':source,'sha256':sha(body) if body else None,'sourceCaptureSha256':captureHash,'retrievedAt':capturedAt if body else None,'retrievalStatus':retrievalStatus,'retrievalError':sourceerr,'htmlNavigationIncluded':('navigation' in depth),'bodyChars':len(body),'dashboardUnreviewed':True})
# Supplemental primary-employer source captures for six short GovJobs entries.
direct=load('authoring/search_october18/all-review/source-captures/new-source-captures.json')['captures']
byidx={c['index']:c for c in corpus}
for idx,key in [(297,8512),(298,8515)]:
 c=byidx[idx]; cap=direct[str(key)]; c.update({'fullText':cap['fullText'],'captureDepth':'limited_employer_page_job_closed','sourceRef':cap['rawPath'],'sourceType':'direct_OMERS_public_employer_job_page','sha256':cap['bodySha256'],'sourceCaptureSha256':cap['rawSha256'],'retrievedAt':cap['capturedAt'],'retrievalStatus':'limited_source','retrievalError':'Official employer page returned HTTP 200 but displayed that the posting had been filled; no full advert body was available.','bodyChars':cap['bodyChars']})
c=byidx[274]; cap=direct['lsrca']; c.update({'fullText':cap['fullText'],'captureDepth':'complete_employer_careers_page_with_full_advert','sourceRef':cap['rawPath'],'sourceType':'direct_LSRCA_public_careers_page','sha256':cap['bodySha256'],'sourceCaptureSha256':cap['rawSha256'],'retrievedAt':cap['capturedAt'],'retrievalStatus':'recovered','retrievalError':None,'bodyChars':cap['bodyChars'],'employer':'Lake Simcoe Region Conservation Authority','location':'Newmarket, Ontario'})
# Record the public Region of Durham link outcome independently from the metadata listing.
sourceattempt=load('authoring/search_october18/all-review/source-captures/source-attempts.json')['attempts'][0]
for idx in (264,314,362):
 c=byidx[idx]; c['retrievalError']=f"Primary employer source attempt returned HTTP 403 after redirect to login-gated page at {sourceattempt['finalUrl']} (checked 2026-10-18T01:43:34Z); no bypass attempted. Capture: {sourceattempt['bodyPath']} (SHA-256 {sourceattempt['bodySha256']})."
 c['primarySourceAttempt']=sourceattempt
# retain authoritative universe and manifest
universe_text=json.dumps({'schema':1,'checkedAt':data['checkedAt'],'source':'authoring/search_october18/dashboard-data.json visible lead order','count':len(leads),'rows':[{k:v for k,v in c.items() if k not in ('fullText',)} for c in corpus]},ensure_ascii=False,indent=2)
corpus_text=''.join(json.dumps(c,ensure_ascii=False)+'\n' for c in corpus)
for fname,content in [('universe.json',universe_text),('corpus.ndjson',corpus_text)]:
 tmp=OUT/(fname+'.tmp');tmp.write_text(content);tmp.replace(OUT/fname)
counts={}
for c in corpus:counts[c['retrievalStatus']]=counts.get(c['retrievalStatus'],0)+1
manifest={'schema':1,'updatedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'universeRows':len(corpus),'retrievedCompleteBodies':sum(c['retrievalStatus']=='recovered' for c in corpus),'bodyTextAvailable':sum(bool(c['fullText']) for c in corpus),'pendingFullAdvert':sum(c['retrievalStatus']=='pending' for c in corpus),'countsByDepth':{},'sources':{'fetchedPublicCaptures':len(manual),'mainSavedBoards':len(main),'expandedATS':len(ats),'workInNonProfits':len(winp_raw),'govJobsFullAds':len(gov),'charityVillageFullAds':len(cv)},'notes':['One record per dashboard lead, stable indices exactly matching dashboard-data.leads 1..679.','Source body hashes are SHA-256 of the exact cleaned fullText; raw response hashes and capture files are retained separately where available.','Retrieval/extraction depth is separate from candidate review. Preliminary evidence suggestions exist only for indices listed in expanded-review-decisions.json; they are not final fit decisions.','Snapshot 2026-10-18T01:25 was preliminary and is superseded by this source-depth-corrected corpus.']}
for c in corpus:manifest['countsByDepth'][c['captureDepth']]=manifest['countsByDepth'].get(c['captureDepth'],0)+1
tmp=OUT/'manifest.json.tmp';tmp.write_text(json.dumps(manifest,ensure_ascii=False,indent=2));tmp.replace(OUT/'manifest.json')
print(json.dumps(manifest,indent=2))
