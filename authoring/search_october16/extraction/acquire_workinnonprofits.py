import os,re,json,html,urllib.request,concurrent.futures,hashlib
from html.parser import HTMLParser
ROOT=os.path.dirname(__file__);RAW=os.path.join(ROOT,'workinnonprofits_html');os.makedirs(RAW,exist_ok=True)
HEAD={'User-Agent':'Mozilla/5.0 (compatible; research-role-capture/1.0)'}
urls=[
'https://workinnonprofits.ca/jobs/view/112804/E/analyst-strategy-and-partner-engagement',
'https://workinnonprofits.ca/jobs/view/112803/E/enterprise-solutions-analyst',
'https://workinnonprofits.ca/jobs/view/112357/E/project-coordinator-search-talent',
'https://workinnonprofits.ca/jobs/view/112611/E',
'https://workinnonprofits.ca/jobs/view/112722/E/office-coordinator',
'https://workinnonprofits.ca/jobs/view/112771/E',
'https://workinnonprofits.ca/jobs/view/112723/E/community-food-programs-coordinator',
'https://workinnonprofits.ca/jobs/view/112255/E',
'https://workinnonprofits.ca/jobs/view/112178/E/marketing-and-communications-specialist',
'https://workinnonprofits.ca/jobs/view/112548/E/manager-communications',
'https://workinnonprofits.ca/jobs/view/112793/E/event-and-sponsorship-research-coordinator',
'https://workinnonprofits.ca/jobs/view/112673/E',
'https://workinnonprofits.ca/jobs/view/112720/E',
'https://workinnonprofits.ca/jobs/view/112656/E/sales-coordinator',
'https://workinnonprofits.ca/jobs/view/112723/E/community-food-programs-coordinator',
'https://workinnonprofits.ca/jobs/view/111919/E/policy-analyst']
class P(HTMLParser):
 def __init__(self):super().__init__();self.parts=[]
 def handle_data(self,d):
  d=d.strip()
  if d:self.parts.append(d)
def get(u):
 try:r=urllib.request.urlopen(urllib.request.Request(u,headers=HEAD),timeout=25);return r.read().decode('utf-8','replace'),r.status,r.geturl()
 except Exception as e:return '',0,str(e)
def cap(u):
 s,code,final=get(u)
 if not s:return {'url':u,'http_status':code,'error':final}
 p=P();p.feed(s);t='\n'.join(p.parts)
 slug=u.rsplit('/',1)[-1];fn=re.sub(r'[^\w-]+','_',slug)+'_'+hashlib.sha1(u.encode()).hexdigest()[:8]+'.html';open(os.path.join(RAW,fn),'w').write(s)
 def between(a,b):
  i=t.lower().find(a.lower());return t[i+len(a):t.lower().find(b.lower(),i+len(a))].strip() if i>=0 and t.lower().find(b.lower(),i+len(a))>=0 else None
 # Title/employer from visible header around Job Posting and structured page heading.
 title=None;employer=None
 tm=re.search(r'<title>(.*?)</title>',s,re.I|re.S)
 if tm:title=re.sub(r'\s*\|\s*WorkInNonProfits\.ca.*$','',html.unescape(tm.group(1).strip()),flags=re.I)
 if title:
  mm=re.search(re.escape(title)+r'\n([^\n]+)\n(?:Hybrid|Remote|Onsite|Toronto|Canada|Ontario)',t,re.I)
  if mm:employer=mm.group(1).strip()
 if not title:
  m=re.search(r'(?im)^Position:\s*\n?([^\n]+)',t)
  if m:title=m.group(1).strip()
 # exact visible detail sections and metadata
 def label(k):
  m=re.search(r'(?im)^'+re.escape(k)+r':\s*\n?(.+)$',t)
  return m.group(1).strip() if m else None
 loc=label('Location')
 m=re.search(r'(?im)^(?:closes in .*?\(([^)]+)\)|Application deadline:\s*(.+)|Closing date:\s*(.+))$',t)
 deadline=None
 if m:
  for g in m.groups():
   if g:deadline=g.strip();break
 if not deadline:
  m=re.search(r'(?im)^Closing date:\s*\n+\s*(.+)$',t)
  if m:deadline=m.group(1).strip()
 if not deadline:
  m=re.search(r'(?im)^Application deadline:\s*\n+\s*(.+)$',t)
  if m:deadline=m.group(1).strip()
 # application section (often email masked as anti-spam; preserve it exactly)
 appidx=max(t.lower().find('to apply'),t.lower().find('how to apply'),t.lower().find('application process'))
 app=t[appidx:appidx+3000] if appidx>=0 else None
 emails=list(dict.fromkeys(re.findall(r'[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}',t,re.I)))
 posting={}
 for jm in re.finditer(r'<script[^>]*type=\"application/ld\+json\"[^>]*>(.*?)</script>',s,re.S|re.I):
  try:
   z=json.loads(jm.group(1))
   if isinstance(z,dict) and z.get('@type')=='JobPosting':posting=z;break
  except Exception:pass
 locs=posting.get('jobLocation') or []
 if isinstance(locs,dict):locs=[locs]
 loc_schema=[]
 for item in locs:
  addr=item.get('address',{}) if isinstance(item,dict) else {}
  loc_schema.append(', '.join(str(addr.get(k,'')) for k in ['addressLocality','addressRegion','addressCountry'] if addr.get(k)))
 status=posting.get('validThrough')
 return {'source':'WorkInNonProfits.ca','url':final,'http_status':code,'job_id':re.search(r'/view/(\d+)',u).group(1),'employer':posting.get('hiringOrganization',{}).get('name') or employer,'title':posting.get('title') or title,'location':loc or '; '.join(loc_schema),'full_advert_text':t,'description':posting.get('description'),'html_path':'workinnonprofits_html/'+fn,'employment_type':posting.get('employmentType'),'employment_text':next((x for x in p.parts if re.search(r'full.?time|part.?time|casual',x,re.I) and len(x)<120),None),'salary_text':next((x for x in p.parts if re.search(r'\$[0-9,]',x) and len(x)<150),None),'date_posted':posting.get('datePosted'),'valid_through':status,'deadline':deadline,'application_instructions':app,'application_emails':emails,'ai_recruitment_policy':[x for x in t.splitlines() if re.search(r'\bAI\b|artificial intelligence',x,re.I)],'schema':posting,'retrieval_note':'Board page and visible full description captured; identify any employer-specific application URL in the full advert text.'}
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex: ads=list(ex.map(cap,urls))
# Existing vacancy identities, including rows already captured in CharityVillage.
old=set()
def walk(o):
 if isinstance(o,dict):
  if o.get('employer') and o.get('title'):old.add((str(o['employer']).strip().lower(),str(o['title']).strip().lower()))
  for v in o.values():walk(v)
 elif isinstance(o,list):
  for v in o:walk(v)
for fn in ['/workspace/sites/career/authoring/search_october13/selected.json','/workspace/sites/career/authoring/search_october10_full/curated.json']:
 try:walk(json.load(open(fn)))
 except:pass
for fn in ['/workspace/sites/career/dist/data.js','/workspace/sites/career/dist/pr-data.js','/workspace/sites/career/dist/search-october10-data.js','/workspace/sites/career/dist/search-october13-data.js']:
 try:
  s=open(fn).read();walk(json.loads(s[s.find('=')+1:s.rfind(';')]))
 except:pass
cv=json.load(open(os.path.join(ROOT,'charityvillage_extraction.json')))
for a in cv['new_nonduplicate_leads']+cv['duplicates']:old.add((a.get('employer','').strip().lower(),a.get('title','').strip().lower()))
leads=[];holds=[];duplicates=[];closed=[]
kw=re.compile(r'research|analyst|data|policy|climate|environment|GIS|communications|editor|content|marketing|project|operations|program|coordinator|AI|digital',re.I)
for a in ads:
 if not a.get('title') or not a.get('full_advert_text'):continue
 if not kw.search(a['title']) or not re.search(r'full.?time',a['full_advert_text'],re.I):continue
 # detect deadline; interpret month+day of current 2026 year if explicit. Keep no-deadline jobs open status unresolved.
 t=a['full_advert_text'];
 if a.get('valid_through') and str(a['valid_through'])[:10]<'2026-10-16':closed.append({**a,'status':'closed by checked date'});continue
 key=((a.get('employer') or '').lower(),(a.get('title') or '').lower())
 if key in old:duplicates.append({**a,'duplicate_reason':'Employer/title matches existing dashboard/application or CharityVillage role'});continue
 a['status']='open by displayed closing date' if a.get('deadline') else 'deadline not identified; check employer form'
 a['preliminary_review']='Full advert retained for local review; confirm essential requirements, location and application route. Candidate has no full driving licence and only beginner French; check any explicit gates.'
 if re.search(r'\b(senior|manager|director|executive|chief|head|lead|vice president)\b',a['title'],re.I):a['screening_category']='seniority hold';holds.append(a)
 else:a['screening_category']='candidate for eligibility review';leads.append(a)
json.dump({'checked_date':'2026-10-16','source':'WorkInNonProfits.ca','advert_count':len(ads),'new_nonduplicate_candidate_count':len(leads),'candidate_adverts':leads,'seniority_holds':holds,'duplicates':duplicates,'closed_or_stale':closed,'all_captured':ads},open(os.path.join(ROOT,'workinnonprofits_extraction.json'),'w'),ensure_ascii=False,indent=2)
print('full advert captures',sum(bool(x.get('full_advert_text')) for x in ads),'new candidates',len(leads),'seniority holds',len(holds),'duplicates',len(duplicates),'closed',len(closed))
for a in leads+holds:print(a.get('employer'),'|',a.get('title'),'|',a.get('deadline'),'|',a['url'])
