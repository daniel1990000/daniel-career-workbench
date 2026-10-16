import os,re,json,html,urllib.request,concurrent.futures,hashlib
from html.parser import HTMLParser
ROOT=os.path.dirname(__file__); RAW=os.path.join(ROOT,'goodwork_html');os.makedirs(RAW,exist_ok=True)
H={'User-Agent':'Mozilla/5.0 (compatible; research-role-capture/1.0)'}
def get(u):
 try:
  q=urllib.request.Request(u,headers=H);r=urllib.request.urlopen(q,timeout=25);return r.read().decode('utf-8','replace'),r.status,r.geturl()
 except Exception as e:return '',0,str(e)
class Text(HTMLParser):
 def __init__(self):super().__init__();self.parts=[]
 def handle_data(self,d):
  if d.strip(): self.parts.append(d.strip())
listurls=['https://www.goodwork.ca/jobs.php?prov=ON','https://www.goodwork.ca/jobs.php?flags=anywhere&level=paid','https://www.goodwork.ca/jobs.php?city=gta%2Ctoronto%2Cmississauga%2Coakville%2Cburlington%2Cmarkham%2Crichmond+hill%2Cvaughan%2Cnewmarket%2Cpickering%2Cwhitby%2Cajax%2Cbrampton%2Cetobicoke%2Cscarborough&prov=on','https://www.goodwork.ca/jobs.php?level=junior&prov=on','https://www.goodwork.ca/jobs.php?level=mid&prov=on','https://www.goodwork.ca/jobs.php?keyword=research&prov=on','https://www.goodwork.ca/jobs.php?keyword=gis&prov=on','https://www.goodwork.ca/jobs.php?keyword=policy&prov=on','https://www.goodwork.ca/jobs.php?keyword=data&prov=on','https://www.goodwork.ca/jobs.php?keyword=climate&prov=on','https://www.goodwork.ca/jobs.php?position=communic%2Cjournalis%2Cwrit%2Cedit%2Cpublish%2Cpublication%2Cresearch%2Cmarketing&level=paid&prov=on']
# Save listing HTML and collect posting paths from pages; public index claims included postings are accepting applications.
index_records=[]; direct=set()
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
 for u,(s,code,final) in zip(listurls,ex.map(get,listurls)):
  if s:
   fn='index_'+hashlib.sha1(final.encode()).hexdigest()[:10]+'.html';open(os.path.join(RAW,fn),'w').write(s)
   index_records.append({'url':final,'status':code,'bytes':len(s),'html_path':'goodwork_html/'+fn})
   for x in re.findall(r'href=["\']([^"\']+)',s,re.I):
    if x.startswith('/jobs/') and re.search(r'-\d{4,}$',x.split('?')[0]):direct.add('https://www.goodwork.ca'+x.split('?')[0])
# Include pages found during direct source inspection where index sometimes tags a job with non-numeric slug.
direct.add('https://www.goodwork.ca/jobs/lead-energy-research-analysis-jobs-76318')
class Parser(HTMLParser):
 def __init__(self):super().__init__();self.parts=[]
 def handle_data(self,d):
  d=d.strip()
  if d:self.parts.append(d)
def capture(u):
 s,code,final=get(u)
 if not s:return {'url':u,'status':code,'error':final}
 p=Parser();p.feed(s);t='\n'.join(p.parts)
 fn=re.sub(r'[^A-Za-z0-9_-]+','_',u.rsplit('/',1)[-1])+'_'+hashlib.sha1(u.encode()).hexdigest()[:8]+'.html';open(os.path.join(RAW,fn),'w').write(s)
 def field(labels):
  for k in labels:
   m=re.search(r'(?im)^'+re.escape(k)+r':\s*(.+)$',t)
   if m:return m.group(1).strip()
  return None
 title=field(['Position Title','Position','Job Title','Job Title:','Title'])
 # Many GoodWork adverts place title and employer under more than one label.
 employer=field(['Company','Organization','Organisation','Employer'])
 location=field(['Location','Position Location'])
 emp_type=field(['Position Type','Position type','Terms','Type'])
 exp=field(['Experience Level','Experience'])
 salary=field(['Salary Band','Salary','Pay Range','Compensation'])
 idm=re.search(r'ID:\s*(\d+)',t)
 posted=re.search(r'Date posted:\s*([^\n]+)',t,re.I)
 statusm=re.search(r'Current status:\s*([^\n]+)',t,re.I)
 deadline=None
 for pat in [r'Last day to apply:\s*([^\n]+)',r'Application Deadline:\s*([^\n]+)',r'Closing Date:\s*([^\n]+)',r'Deadline:\s*([^\n]+)']:
  m=re.search(pat,t,re.I)
  if m:deadline=m.group(1).strip();break
 # Find application instructions and emails; full ad text remains authoritative capture.
 app_sections=[]
 for h in ['How to Apply','Application Process','To Apply','Apply']:
  ix=t.lower().find(h.lower())
  if ix>=0:app_sections.append(t[ix:min(len(t),ix+3000)]);break
 emails=list(dict.fromkeys(re.findall(r'[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}',t,re.I)))
 return {'source':'GoodWork','url':final,'http_status':code,'title':html.unescape(title) if title else None,'employer':html.unescape(employer) if employer else None,'location':location,'employment':emp_type,'experience_level':exp,'salary':salary,'deadline':deadline,'date_posted':posted.group(1).strip() if posted else None,'current_status':statusm.group(1).strip() if statusm else None,'source_job_id':idm.group(1) if idm else re.search(r'(\d+)$',u).group(1) if re.search(r'(\d+)$',u) else None,'application_route':' / '.join(app_sections) or 'No application instructions heading captured; see full text','application_emails':emails,'full_advert_text':t,'description':t,'html_path':'goodwork_html/'+fn}
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex: ads=list(ex.map(capture,sorted(direct)))
# Existing exact company/title pairs from the current dashboard + both established batches.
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
  x=open(fn).read();walk(json.loads(x[x.find('=')+1:x.rfind(';')]))
 except:pass
cv=json.load(open(os.path.join(ROOT,'charityvillage_extraction.json')))
for a in cv['new_nonduplicate_leads']+cv['duplicates']:
 old.add((a.get('employer','').strip().lower(),a.get('title','').strip().lower()))
kw=re.compile(r'research|analyst|data|policy|climate|environment|GIS|geospatial|evaluation|survey|insight|market|communications|editor|content|marketing|project|operations|knowledge|program|writer|coordinator|AI|digital',re.I)
locpat=re.compile(r'toronto|ontario|\bON\b|GTA|Canada|Remote|Markham|Mississauga|Vaughan|Richmond Hill',re.I)
leads=[];dupes=[];holds=[]
for a in ads:
 if not a.get('title') or not a.get('full_advert_text'):continue
 t=a['full_advert_text']; title=a['title'];emp=a.get('employer') or ''
 if not kw.search(title) or not re.search(r'full.?time',t,re.I):continue
 if a.get('location') and not locpat.search(a['location']) and not re.search(r'Canada|Remote|Toronto|Ontario',t[:1200],re.I):continue
 key=(emp.strip().lower(),title.strip().lower())
 if key in old:dupes.append({**a,'duplicate_reason':'Employer/title match to existing dashboard/application record or CharityVillage capture'});continue
 # machine review category: suitable route may still contain gating skills; identify before counting as quality.
 senior=bool(re.search(r'\b(senior|manager|director|executive|chief|head|lead|vice president)\b',title,re.I))
 a['screening_category']='seniority/experience hold' if senior else 'candidate for full advert eligibility review'
 a['screening_note']='Full advert captured. Confirm job remains open, experience/education requirements, location/work arrangement, licence/certification, work eligibility, and application instructions before qualifying.'
 a['quality_counted']=not senior
 (holds if senior else leads).append(a)
json.dump({'checked_date':'2026-10-16','source':'GoodWork / RCEN','listing_pages':listurls,'listing_captures':index_records,'unique_posting_pages':len(direct),'full_ad_capture_count':sum(bool(a.get('full_advert_text')) for a in ads),'new_nonduplicate_candidate_count':len(leads),'new_candidates':leads,'seniority_holds':holds,'duplicates':dupes,'all_captured_metadata':ads},open(os.path.join(ROOT,'goodwork_extraction.json'),'w'),ensure_ascii=False,indent=2)
print('listing pages',len(index_records),'unique posting urls',len(direct),'full captures',sum(bool(a.get('full_advert_text')) for a in ads),'candidate',len(leads),'seniority holds',len(holds),'dupes',len(dupes))
for a in leads+holds:print(a.get('employer'),'|',a.get('title'),'|',a.get('location'),'|',a['url'])
