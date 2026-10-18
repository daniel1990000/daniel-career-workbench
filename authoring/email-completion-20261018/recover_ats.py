import json,re,urllib.request,urllib.parse,concurrent.futures,hashlib,datetime,collections,threading
from pathlib import Path
from lxml import html
P=Path(__file__).parent;O=P/'ats-captures';O.mkdir(exist_ok=True);D=[json.loads(p.read_text()) for p in (P/'captures').glob('*.json')];tasks={}
for d in D:
 u=urllib.parse.urlparse(d['url']);parts=u.path.strip('/').split('/');api=None
 if d.get('status')==200 and '.myworkdayjobs.com' in u.netloc and 'job' in parts:
  j=parts.index('job');site=parts[j-1];tenant=u.netloc.split('.')[0];api=f'https://{u.netloc}/wday/cxs/{tenant}/{site}/'+ '/'.join(parts[j:])
 elif d.get('status')==200 and u.netloc=='jobs.ashbyhq.com':api='https://api.ashbyhq.com/posting-api/job-board/'+parts[0]
 elif d.get('status')==200 and u.netloc=='jobs.smartrecruiters.com' and len(d.get('text',''))<1500 and len(parts)>1:api=f'https://api.smartrecruiters.com/v1/companies/{parts[0]}/postings/'+parts[1].split('-')[0]
 if api:tasks.setdefault(api,[]).append(d['url'])
locks={};guard=threading.Lock();blocked=set()
def run(item):
 api,urls=item;k=hashlib.sha256(api.encode()).hexdigest()[:20];p=O/(k+'.json')
 if p.exists():return
 host=urllib.parse.urlparse(api).netloc
 with guard:lock=locks.setdefault(host,threading.Semaphore(2))
 d={'apiUrl':api,'vacancyURLs':urls,'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat()}
 with lock:
  if host in blocked:d['error']='Host rate limited; no further requests'
  else:
   try:
    with urllib.request.urlopen(urllib.request.Request(api,headers={'Accept':'application/json','User-Agent':'Mozilla/5.0'}),timeout=20) as r:raw=r.read(8_000_000);d.update(status=r.status,data=json.loads(raw),sha256=hashlib.sha256(raw).hexdigest())
   except Exception as e:
    d['error']=str(e)
    if getattr(e,'code',None)==429:blocked.add(host)
 p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
# Interleave hosts to avoid workers waiting behind one host.
groups=collections.defaultdict(collections.deque)
for x in tasks.items():groups[urllib.parse.urlparse(x[0]).netloc].append(x)
items=[]
while any(groups.values()):
 for q in groups.values():
  if q:items.append(q.popleft())
with concurrent.futures.ThreadPoolExecutor(max_workers=20) as ex:list(ex.map(run,items))
print(json.dumps({'apiTasks':len(tasks),'vacancies':sum(len(x) for x in tasks.values())}))
