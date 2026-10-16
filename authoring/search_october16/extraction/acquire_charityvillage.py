import os, re, json, time, html, urllib.request, urllib.parse, concurrent.futures
from html.parser import HTMLParser
from datetime import date
ROOT=os.path.dirname(__file__); RAW=os.path.join(ROOT,'charityvillage_html'); os.makedirs(RAW,exist_ok=True)
HEAD={'User-Agent':'Mozilla/5.0 (compatible; research-role-capture/1.0)'}
def get(url):
 try:
  req=urllib.request.Request(url,headers=HEAD)
  with urllib.request.urlopen(req,timeout=30) as r:return r.read().decode('utf-8','replace'),r.status,r.geturl()
 except Exception as e:return '',0,str(e)
# Public listing categories. Listing pages establish date, location and employment-type context.
paths=[]
for p in range(1,17): paths.append(f'https://www.charityvillage.com/jobs/full-time/toronto?page={p}')
for cat in ['research','communications','policy-government-relations','project-management','marketing','data-analytics','environmental','education-training']:
 paths.append(f'https://www.charityvillage.com/jobs/{cat}/toronto')
paths += ['https://www.charityvillage.com/jobs/research','https://www.charityvillage.com/jobs/communications','https://www.charityvillage.com/jobs/full-time/ontario','https://www.charityvillage.com/jobs/full-time/remote']
class Links(HTMLParser):
 def __init__(self): super().__init__();self.links=[]
 def handle_starttag(self,t,a):
  if t=='a':
   d=dict(a);u=d.get('href','')
   if re.match(r'^/job/[^/?#]+-\d+',u):self.links.append('https://www.charityvillage.com'+u.split('?')[0])
# load old vacancy ids/employer+title from selected and dashboard data strings
old=[]
def walk(o):
 if isinstance(o,dict):
  if o.get('employer') and o.get('title'):old.append((str(o['employer']).strip().lower(),str(o['title']).strip().lower()))
  for v in o.values():walk(v)
 elif isinstance(o,list):
  for v in o:walk(v)
for p in ['/workspace/sites/career/authoring/search_october13/selected.json','/workspace/sites/career/authoring/search_october10_full/curated.json']:
 try:walk(json.load(open(p)))
 except Exception:pass
for fn in ['/workspace/sites/career/dist/data.js','/workspace/sites/career/dist/pr-data.js','/workspace/sites/career/dist/search-october10-data.js','/workspace/sites/career/dist/search-october13-data.js']:
 try:
  src=open(fn).read(); payload=json.loads(src[src.find('=')+1:src.rfind(';')]); walk(payload)
 except Exception:pass
old=set(old)
# acquire listing pages with bounded concurrency
pages={}
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
 for url,res in zip(paths,ex.map(get,paths)):
  pages[url]=res
allurls=set()
for u,(s,code,final) in pages.items():
 if not s:continue
 p=Links();p.feed(s);allurls.update(p.links)
# Fetch all unique adverts, keeping full HTML and JSON-LD extracted description.
def advert(url):
 s,code,final=get(url)
 if not s:return {'url':url,'http_status':code,'error':final}
 j={}
 for sm in re.finditer(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>',s,re.S|re.I):
  try:
   candidate=json.loads(sm.group(1))
   if isinstance(candidate,dict) and candidate.get('@type')=='JobPosting':j=candidate;break
  except Exception:pass
 slug=url.rsplit('/',1)[-1]
 fn=re.sub(r'[^a-zA-Z0-9_-]+','_',slug)+'.html'
 open(os.path.join(RAW,fn),'w').write(s)
 desc=html.unescape(j.get('description',''))
 desc=re.sub(r'<br\s*/?>','\n',desc,flags=re.I);desc=re.sub(r'</p\s*>','\n\n',desc,flags=re.I);desc=re.sub(r'<[^>]+>',' ',desc);desc=html.unescape(desc);desc=re.sub(r'[ \t\xa0]+',' ',desc);desc=re.sub(r'\n\s*\n\s*\n+','\n\n',desc).strip()
 org=j.get('hiringOrganization') or {}; location=j.get('jobLocation') or []
 if isinstance(location,dict):location=[location]
 locs=[]
 for x in location:
  a=x.get('address',{}) if isinstance(x,dict) else {}
  locs.append(', '.join(str(a.get(k,'')) for k in ['addressLocality','addressRegion','addressCountry'] if a.get(k)))
 return {'url':final,'http_status':code,'title':j.get('title'),'employer':org.get('name'),'employment_type':j.get('employmentType'),'date_posted':j.get('datePosted'),'valid_through':j.get('validThrough'),'location':locs,'salary':j.get('baseSalary'),'description':desc,'html_path':'charityvillage_html/'+fn,'job_id':j.get('identifier',{}).get('value') if isinstance(j.get('identifier'),dict) else j.get('identifier'),'schema':j}
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
 ads=list(ex.map(advert,sorted(allurls)))
# retain machine-screened leads broad enough for human review. Status is explicitly not a final eligibility decision.
kw=re.compile(r'research|analyst|data|policy|climate|environment|GIS|geospatial|evaluation|survey|insight|market|communications|editor|content|marketing|project coordinator|project officer|program coordinator|operations|knowledge mobil|writer|public engagement|digital',re.I)
fulltime=re.compile(r'full.?time|FULL_TIME',re.I)
locpat=re.compile(r'toronto|ontario|canada|remote|hybrid|markham|vaughan|mississauga|brampton|scarborough|north york|richmond hill|gta',re.I)
leads=[];dupes=[];excluded=[]
for a in ads:
 if not a.get('title') or not a.get('description'):continue
 text=' '.join([a.get('title',''),a.get('description','')]); emp=html.unescape((a.get('employer') or '').strip()); title=html.unescape(a.get('title','').strip()); a['title']=title;a['employer']=emp
 if not kw.search(text) or not fulltime.search(str(a.get('employment_type',''))):continue
 loc='; '.join(a.get('location') or [])
 if not locpat.search(loc) and not re.search(r'Canada|Toronto|Ontario',text[:500],re.I):continue
 # skip remote jobs explicitly elsewhere in Canada (province-specific listing allowed only Ontario / Toronto / Canada-wide)
 if re.search(r'\b(?:Vancouver|Calgary|Montreal|Quebec City|Winnipeg|Edmonton|Halifax|Ottawa)\b',loc,re.I) and not re.search(r'Canada|remote',loc,re.I):
  excluded.append({'employer':emp,'title':title,'url':a['url'],'reason':'Location outside requested Ontario/Canada-remote scope'});continue
 key=(emp.lower(),title.lower())
 if key in old:dupes.append({'employer':emp,'title':title,'url':a['url'],'reason':'Employer/title matches prior dashboard/application record'});continue
 a['fit_keyword_screen']='research/data/policy/climate/environment/communications/editorial/marketing/project/operations family; full-time schema; local fit review required'
 a['source']='CharityVillage'
 leads.append(a)
# dedup same vacancy IDs / employer-title
uniq={}
for a in leads:uniq.setdefault((a['employer'].lower(),a['title'].lower()),a)
leads=list(uniq.values())
for a in leads:
 a['status_review']='Open as of checked date only if valid_through >= 2026-10-16; inspect employer route to confirm.'
 a['deadline_status']='not stated' if not a.get('valid_through') else ('future' if str(a['valid_through'])[:10]>='2026-10-16' else 'expired by checked date')
 a['core_duties_excerpt']=a.get('description','')[:1800]
 a['essential_requirements_excerpt']='Full complete requirements are in description; not yet independently coded.'
 a['application_route']='Employer link or Apply control on source advert; direct URL not consistently exposed in JSON-LD.'
 a['requisition_or_job_id']=a.get('job_id')
# all captures raw, machine screen summaries
json.dump({'checked_date':'2026-10-16','source':'CharityVillage','listing_urls':paths,'listing_capture_status':{u:{'http_status':x[1],'final_url':x[2],'bytes':len(x[0])} for u,x in pages.items()},'listing_link_count':len(allurls),'full_ad_capture_count':sum(bool(a.get('description')) for a in ads),'new_nonduplicate_leads':leads,'duplicates':dupes,'out_of_scope':excluded,'all_captured_metadata':ads},open(os.path.join(ROOT,'charityvillage_extraction.json'),'w'),ensure_ascii=False,indent=2)
print('listing pages',len(paths),'unique advert URLs',len(allurls),'full captures',sum(bool(a.get('description')) for a in ads),'leads',len(leads),'duplicates',len(dupes),'out of scope',len(excluded))
