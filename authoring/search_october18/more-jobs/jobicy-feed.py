"""Read the credited public Jobicy Canada feed with opaque cursor pagination."""
import json,urllib.request,urllib.parse,gzip,hashlib,datetime,time,re
from pathlib import Path
A=Path(__file__).parent;RAW=Path('work/more-jobs-o18/jobicy');RAW.mkdir(parents=True,exist_ok=True)
keep=re.compile(r'research|data.*analyst|analyst.*data|policy|environment|climate|sustain|\bgis\b|geospatial|editor|writ|content|insight|knowledge|survey|evaluation|business analyst|program.*(?:analyst|coordinator)|project coordinator|communications|publishing|information.*analyst',re.I)
exclude=re.compile(r'software|engineer|scientist|physician|nurs|therapist|accountant|underwrit|financial analyst|tax analyst|security analyst|cyber|network|sales development|business development|customer service|customer support|call cent|recruiter|talent acquisition|mortgage|payroll|technician|technologist|art director|video editor',re.I)
rows={};manifest=[];cursor=None
for n in range(1,26):
 params={'count':100,'geo':'canada'}
 if cursor:params['cursor']=cursor
 url='https://jobicy.com/api/v2/remote-jobs?'+urllib.parse.urlencode(params);p=RAW/f'{n:02}.json.gz';at=datetime.datetime.now(datetime.timezone.utc).isoformat()
 try:
  if p.exists():raw=gzip.decompress(p.read_bytes())
  else:
   with urllib.request.urlopen(url,timeout=35)as response:raw=response.read()
   p.write_bytes(gzip.compress(raw,mtime=0));time.sleep(1.2)
  d=json.loads(raw);jobs=d.get('jobs',[]);manifest.append({'url':url,'page':n,'rows':len(jobs),'capturedAt':at,'path':str(p),'rawSha256':hashlib.sha256(raw).hexdigest()})
  for j in jobs:
   if 'Canada'not in j.get('jobGeo','')or not any(t.lower()in ['full-time','full time']for t in j.get('jobType',[])):continue
   if not keep.search(j['jobTitle'])or exclude.search(j['jobTitle']):continue
   rows.setdefault(j['url'],{**j,'provider':'Jobicy','providerUrl':j['url'],'sourceApi':url,'capturedAt':at,'rawSourcePath':str(p),'sourceCredit':'Jobicy public remote-jobs API; employer availability and employee/Ontario terms remain to verify.'})
  cursor=d.get('nextCursor')
  (A/'jobicy-candidates.json').write_text(json.dumps(list(rows.values()),ensure_ascii=False,indent=2)+'\n')
  (A/'jobicy-manifest.json').write_text(json.dumps({'pages':manifest,'candidateCount':len(rows)},indent=2)+'\n')
  print(json.dumps({'page':n,'rows':len(jobs),'candidates':len(rows)}),flush=True)
  if not cursor or not d.get('hasMore')or not jobs:break
 except Exception as e:manifest.append({'url':url,'error':str(e),'status':getattr(e,'code',None)});(A/'jobicy-manifest.json').write_text(json.dumps({'pages':manifest,'candidateCount':len(rows)},indent=2)+'\n');print(type(e).__name__,str(e),flush=True);break
