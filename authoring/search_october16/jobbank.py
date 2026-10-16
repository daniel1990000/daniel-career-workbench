from pathlib import Path
import requests,json,re,time,urllib.parse,bs4,datetime
P=Path(__file__).parent;D=P/'jobbank';D.mkdir(exist_ok=True);S=requests.Session();old=json.loads((P/'existing-records.json').read_text());
def norm(s):return re.sub(r'[^a-z0-9]','',str(s).lower())
oldpairs={(norm(r.get('employer')),norm(r.get('title')))for r in old};oldurls={re.search(r'jobposting/(\d+)',u).group(1)for r in old for u in [r.get('url')or'',r.get('application_url')or'']if re.search(r'jobposting/(\d+)',u)}
last=0
def get(u):
 global last
 elapsed=time.time()-last
 if elapsed<5:time.sleep(5-elapsed)
 last=time.time()
 try:
  r=S.get(u,timeout=30);r.raise_for_status();return r.text
 except Exception as e:print(type(e).__name__,str(e)[:100],flush=True);return ''
keywords=['marketing coordinator','marketing assistant','communications','editor','research analyst','research assistant','project coordinator','administrative assistant','office assistant','data entry','procurement','underwriting assistant','operations coordinator','policy analyst','GIS','sustainability']
leads={}
for kw in keywords:
 for page in [1,2,3]:
  u='https://www.jobbank.gc.ca/jobsearch/jobsearch?'+urllib.parse.urlencode(dict(searchstring=kw,mid=22437,d=25,sort='D',page=page))
  raw=get(u);(D/('listing-'+norm(kw)+'-'+str(page)+'.html')).write_text(raw);s=bs4.BeautifulSoup(raw,'html.parser')
  for a in s.select('a.resultJobItem'):
   link=a.get('href','');m=re.search(r'jobposting/(\d+)',link)
   if not m:continue
   ident=m[1];title=a.select_one('.noctitle');employer=a.select_one('.business');loc=a.select_one('.location');date=a.select_one('.date');src=a.select_one('.source');salary=a.select_one('.salary')
   t=title.get_text(' ',strip=True)if title else '';emp=employer.get_text(' ',strip=True)if employer else '';location=loc.get_text(' ',strip=True).replace('Location','').strip()if loc else ''
   if not re.search(r'Toronto|North York|Scarborough|Etobicoke|Markham',location,re.I):continue
   if re.search(r'manager|director|senior|engineer|developer|nurse|clinical|sales representative|business development|sales associate|account executive|supervisor',t,re.I):continue
   dup=ident in oldurls or(norm(emp),norm(t))in oldpairs
   leads[ident]=dict(id=ident,title=t,employer=emp,location=location,date_posted=date.get_text(' ',strip=True)if date else'',source=src.get_text(' ',strip=True)if src else'',salary=salary.get_text(' ',strip=True)if salary else'',url='https://www.jobbank.gc.ca/jobsearch/jobposting/'+ident,duplicate=dup)
  (D/'discovered.json').write_text(json.dumps(list(leads.values()),indent=2));print('listing',kw,page,len(leads),flush=True)
# Prioritize employer-posted adverts and role relevance. Other adverts remain source captures, not promoted candidates.
items=sorted([x for x in leads.values()if not x['duplicate']],key=lambda x:(0 if 'Job Bank' in x['source'] else 1,0 if re.search('marketing|research|GIS|communications|policy|coordinator',x['title'],re.I)else 1))
results=[]
for x in items[:240]:
 raw=get(x['url']);(D/(x['id']+'.html')).write_text(raw);s=bs4.BeautifulSoup(raw,'html.parser');schemas=[]
 for script in s.select('script[type="application/ld+json"]'):
  try:schemas.append(json.loads(script.string or script.get_text()))
  except:pass
 main=s.select_one('main')or s;full=main.get_text('\n',strip=True)
 x.update(checked_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),full_text=full,schema=schemas,html_path=str(D/(x['id']+'.html')))
 # Keep original application links exposed in the advert for later human review.
 x['application_links']=[{'text':a.get_text(' ',strip=True),'url':urllib.parse.urljoin(x['url'],a['href'])}for a in main.select('a[href]')if re.search('apply|employer|company|website|original|postul',a.get_text(' ',strip=True),re.I)]
 results.append(x);(D/'full-adverts.json').write_text(json.dumps(results,indent=2,ensure_ascii=False));print('advert',len(results),x['employer'],x['title'],len(full),flush=True)
