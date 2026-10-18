import urllib.request,json,time,datetime,hashlib,os,re,html
from pathlib import Path
ROOT=Path('authoring/search_october18/more-jobs');RAW=Path('work/more-jobs-o18/stantec');RAW.mkdir(parents=True,exist_ok=True)
API='https://prod-search-api.jobsyn.org/api/v1/solr/search';HEAD={'Accept':'application/json','X-Origin':'stantec.jobs','User-Agent':'Mozilla/5.0'}
GTA=['Toronto','Markham','Mississauga','Brampton','Vaughan','Pickering','Ajax','Whitby','Oshawa','Oakville','Burlington','Milton','Aurora','Newmarket']
TITLE=re.compile(r'(environment|climate|sustainab|GIS|geospatial|policy|research|data|analyst|market|editor|writer|content|communications|coordinator|associate|scientist|program|project|insight|evaluation|monitoring|impact|reporting|planning|economist|marketing|strategy|compliance|governance|engagement|public affairs|regulatory|grant|development|education|quality|partnership|intelligence|administrative|document controller)',re.I)
EX=re.compile(r'(intern|student|co-op|seasonal|civil engineer|structural engineer|electrical engineer|traffic engineer|mechanical engineer|software|network|technician|technologist|sales|account executive|business development|finance|financial|payroll|architect|geotechnical|senior database|senior hydro|senior project manager|project manager|manager|director|principal|lead)',re.I)
def get(u):
 r=urllib.request.urlopen(urllib.request.Request(u,headers=HEAD),timeout=30);return r.read(),r.status,r.geturl()
def slug(s):return re.sub(r'[^a-z0-9]+','-',(s or '').lower()).strip('-')
def hh(b):return hashlib.sha256(b).hexdigest()
all=[];pages=[]
for city in GTA:
 for pg in range(1,5):
  u=API+f'?mode=exact&page={pg}&num_items=50&location='+urllib.parse.quote(city)
  try:
   b,st,fin=get(u);d=json.loads(b);jobs=d.get('jobs',[]);total=d.get('pagination',{}).get('total',0);p=RAW/f'stantec-{slug(city)}-{pg}.json';p.write_bytes(b);pages.append({'locationQuery':city,'page':pg,'status':st,'url':u,'finalUrl':fin,'capturedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sha256':hh(b),'path':str(p),'count':len(jobs),'queryTotal':total});all+=jobs;print('PAGE',city,pg,len(jobs),total,flush=True)
   if pg*50>=total or not jobs:break
  except Exception as e:print('PAGE_ERROR',city,pg,e,flush=True);break
  time.sleep(.25)
# Collapse search repeats by requisition ID, keeping all locations as aliases.
by={}
for j in all:
 city=j.get('city_exact','');state=j.get('state_short_exact','');country=j.get('country_exact','')
 if country!='Canada' or state!='ON' or city not in GTA:continue
 title=j.get('title_exact','')
 if not TITLE.search(title) or EX.search(title):continue
 rid=str(j.get('reqid') or j.get('guid') or '')
 if not rid:continue
 if rid not in by:by[rid]={'listingRecord':j,'locations':[j.get('location_exact')],'sourcePages':[]}
 else:
  if j.get('location_exact') not in by[rid]['locations']:by[rid]['locations'].append(j.get('location_exact'))
# add original raw listing body and check direct advert page
out=[]
for rid,x in by.items():
 j=x['listingRecord'];guid=j.get('guid');loc=j.get('location_exact') or '';url=f"https://stantec.jobs/{slug(loc)}/{j.get('title_slug')}/{guid}/job/"
 text=j.get('description') or ''
 c={'id':rid,'reqid':j.get('reqid'),'guid':guid,'title':j.get('title_exact'),'employer':'Stantec','location':loc,'locations':x['locations'],'country':j.get('country_exact'),'province':j.get('state_short_exact'),'postedAt':j.get('date_new'),'dateAdded':j.get('date_added'),'dateUpdated':j.get('date_updated'),'sourceUrl':url,'sourceApiUrl':API,'capturedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source':'Stantec public Jobsyn/DirectEmployers API from official Stantec career page','captureDepth':'complete employer search API advert body','fullText':text,'fullTextChars':len(text),'fullTextSha256':hh(text.encode()),'listingRecord':j}
 try:
  b,st,fin=get(url);c.update({'advertHttpStatus':st,'advertFinalUrl':fin,'advertRawSha256':hh(b),'advertRawPath':str(RAW/f'stantec-detail-{rid}.html')});(RAW/f'stantec-detail-{rid}.html').write_bytes(b);c['activePageStatus']='employer detail page returned HTTP 200 at capture time'
 except Exception as e:c.update({'activePageStatus':'detail_error','activePageError':str(e)})
 out.append(c);print('AD',rid,c['title'],len(text),c['activePageStatus'],flush=True);time.sleep(.2)
(ROOT/'stantec-index.json').write_text(json.dumps({'capturedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'feedPages':pages,'candidateCount':len(out),'candidates':out},ensure_ascii=False,indent=2)+'\n')
with open(ROOT/'stantec-corpus.ndjson.tmp','w') as f:
 for c in out:f.write(json.dumps(c,ensure_ascii=False)+'\n')
os.replace(ROOT/'stantec-corpus.ndjson.tmp',ROOT/'stantec-corpus.ndjson')
print('COUNT',len(out),flush=True)
