"""Public remote feed search. Canada/timezone/title filters are source gates, not fit judgments."""
import json,datetime,hashlib,time,re,urllib.request,urllib.parse,urllib.error,gzip,sys
from pathlib import Path
A=Path(__file__).parent;RAW=Path('work/more-jobs-o18/remote-extra-feeds');RAW.mkdir(parents=True,exist_ok=True)
# API documentation retained separately; this is an owner-private personal dashboard.
queries=[('analytics',10),('business intelligence',5),('reporting',5),('market research',5),('editorial',4),('proofreader',3),('technical writer',5),('research analyst',5),('operations analyst',5)]
keep=re.compile(r'analyst|analytics|reporting|intelligence|research|policy|environment|climate|sustain|\bgis\b|geospatial|editor|writ|content|insight|knowledge|survey|evaluation|business analyst|program.*(?:analyst|coordinator)|project coordinator|communications|publishing|information.*analyst',re.I)
exclude=re.compile(r'software|engineer|scientist|physician|nurs|therapist|accountant|underwrit|financial analyst|tax analyst|security analyst|cyber|network|sales development|business development|customer service|customer support|call cent|recruiter|talent acquisition|mortgage|payroll|technician|technologist|art director|video editor',re.I)
requests=[];jobs={};failures=[];cut=[]
for query,pages in queries:
 for page in range(1,pages+1):
  params={'q':query,'country':'CA','employment_type':'Full Time','page':page,'sort':'recent'};url='https://himalayas.app/jobs/api/search?'+urllib.parse.urlencode(params);p=RAW/f'himalayas-{query}-{page:02}.json.gz';at=datetime.datetime.now(datetime.timezone.utc).isoformat()
  try:
   if p.exists():raw=gzip.decompress(p.read_bytes());capture='reused saved current-turn source'
   else:
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=35)as response:raw=response.read()
    p.write_bytes(gzip.compress(raw,mtime=0));capture='fresh public API';time.sleep(1.1)
   payload=json.loads(raw);rows=payload.get('jobs',[]);requests.append({'query':query,'page':page,'url':url,'capturedAt':at,'capture':capture,'httpStatus':200,'rows':len(rows),'rawSha256':hashlib.sha256(raw).hexdigest(),'rawPath':str(p)})
   if not rows:break
   for row in rows:
    if not keep.search(row.get('title',''))or exclude.search(row.get('title','')):continue
    countries=row.get('locationRestrictions')or[];zones=row.get('timezoneRestrictions')or[]
    if countries and 'Canada'not in countries:cut.append({'guid':row['guid'],'reason':'No explicit Canada in geographic restriction'});continue
    if zones and not(-5 in zones):cut.append({'guid':row['guid'],'reason':'Ontario standard UTC-5 absent from timezone restriction'});continue
    if row.get('employmentType')!='Full Time':continue
    if row.get('expiryDate')and row['expiryDate']<time.time():cut.append({'guid':row['guid'],'reason':'Explicit feed expiry passed'});continue
    jobs.setdefault(row['guid'],{**row,'provider':'Himalayas','providerUrl':row['guid'],'sourceApi':url,'capturedAt':at,'rawSourcePath':str(p),'rawSourceSha256':hashlib.sha256(raw).hexdigest(),'sourceCredit':'Himalayas public remote-jobs API; employer availability/payroll and Ontario exclusions require independent checks.'})
  except Exception as e:
   failures.append({'url':url,'at':at,'error':str(e),'status':getattr(e,'code',None)})
   if getattr(e,'code',None)in [403,429]:break
  (A/'remote-extra-feed-progress.json').write_text(json.dumps({'at':at,'requests':len(requests),'uniqueCandidates':len(jobs),'failures':failures},indent=2)+'\n')
  (A/'remote-extra-feed-candidates.json').write_text(json.dumps(list(jobs.values()),ensure_ascii=False,indent=2)+'\n')
 (A/'remote-extra-feed-request-manifest.json').write_text(json.dumps({'requests':requests,'failures':failures,'excludedGeoOrExpired':cut,'limit':'Keyword/page caps; API-country labels do not override employer restrictions or establish an employee relationship.'},indent=2)+'\n')
 print(json.dumps({'queryCompleted':query,'requests':len(requests),'candidateCount':len(jobs),'failures':len(failures)}),flush=True)
print('DONE',len(jobs),flush=True)
