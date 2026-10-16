from pathlib import Path
import requests,json,re,concurrent.futures,bs4,urllib.parse,datetime
P=Path(__file__).parent;D=P/'govjobs';D.mkdir(exist_ok=True)
cats=['administration-clerical--administrative-support','administration-clerical--records-information-management','administration-clerical--reception-office-services','communications-marketing','data-analytics-gis','environment-sustainability','education-research--research-staff-postdoctoral','education-research--academic-advising-student-services','education-research--admissions-registrar-records','customer-service','human-resources--recruitment-talent','human-resources--learning-development','finance-procurement--procurement-purchasing','legal-clerk--council-committee-support','recreation-culture-library--library-services','recreation-culture-library--museums-arts-culture']
old=json.loads((P/'existing-records.json').read_text())
def n(s):return re.sub('[^a-z0-9]','',str(s).lower())
pairs={(n(r.get('employer')),n(r.get('title')))for r in old}
def fetch(u):
 r=requests.get(u,timeout=25);r.raise_for_status();return r.text
links={};sources=[]
def listing(p):
 c,page=p;u='https://govjobsgta.com/categories/'+c+'?page='+str(page)
 try:
  raw=fetch(u);(D/(c+'-'+str(page)+'.html')).write_text(raw);s=bs4.BeautifulSoup(raw,'html.parser');ls=[urllib.parse.urljoin(u,a['href'])for a in s.select('h3 a[href]')if '/jobs/'in a['href']];return dict(url=u,jobs=ls)
 except Exception as e:return dict(url=u,error=str(e),jobs=[])
for x in concurrent.futures.ThreadPoolExecutor(5).map(listing,[(c,p)for c in cats for p in range(1,5)]):
 sources.append(x)
 for u in x['jobs']:links[u]=True
(D/'listings.json').write_text(json.dumps(sources,indent=2));print('Unique source jobs',len(links),flush=True)
results=[]
def detail(u):
 ident=u.split('/jobs/')[1].split('/')[0];f=D/(ident+'.json')
 if f.exists():return json.loads(f.read_text())
 out=dict(discovery_url=u,checked_at=datetime.datetime.now(datetime.timezone.utc).isoformat())
 try:
  raw=fetch(u);s=bs4.BeautifulSoup(raw,'html.parser');(D/(ident+'.html')).write_text(raw);schemas=[]
  for script in s.select('script[type="application/ld+json"]'):
   try:schemas.append(json.loads(script.get_text()))
   except:pass
  schema=next((v for v in schemas if v.get('@type')=='JobPosting'),{})
  title=schema.get('title','');employer=schema.get('hiringOrganization',{}).get('name','');main=s.select_one('main')or s
  originals=[a['href']for a in main.select('a[href]')if a['href'].startswith('https://')and re.search('Original posting|Apply on',a.get_text(' ',strip=True))];url=originals[0]if originals else u
  out.update(title=title,company=employer,employer=employer,url=url,schema=schema,full_text=bs4.BeautifulSoup(schema.get('description',''),'html.parser').get_text('\n',strip=True),page_text=main.get_text('\n',strip=True),location=schema.get('jobLocation'),employment=schema.get('employmentType'),deadline=schema.get('validThrough'),posted=schema.get('datePosted'),salary=schema.get('baseSalary'),duplicate=(n(employer),n(title))in pairs,html_path=str(D/(ident+'.html')))
 except Exception as e:out['fetch_error']=str(e)
 f.write_text(json.dumps(out,indent=2,ensure_ascii=False));return out
for x in concurrent.futures.ThreadPoolExecutor(5).map(detail,links):
 results.append(x)
 if len(results)%30==0:print('full adverts',len(results),flush=True)
(D/'full-adverts.json').write_text(json.dumps(results,indent=2,ensure_ascii=False));print('Captured',len(results),'new pair',sum(not x.get('duplicate')for x in results),'complete',sum(bool(x.get('full_text'))for x in results))
