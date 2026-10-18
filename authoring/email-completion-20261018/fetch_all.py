import collections
import concurrent.futures,threading,urllib.request,urllib.error,urllib.parse,json,hashlib,re,datetime,time,gzip
from pathlib import Path
from lxml import html
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent;CAP=OUT/'captures';CAP.mkdir(exist_ok=True)
rows=json.loads((ROOT/'authoring/email-applications-20261018/email-route-inventory.json').read_text())['vacancies']
groups=collections.defaultdict(collections.deque)
for r in rows:groups[urllib.parse.urlparse(r['url']).netloc].append(r)
rows=[]
while any(groups.values()):
 for q in groups.values():
  if q:rows.append(q.popleft())
EMAIL=re.compile(r'[A-Z0-9._%+\-]+(?:@|\s*\(at\)\s*|\s*\[at\]\s*)[A-Z0-9.-]+\.[A-Z]{2,}',re.I)
locks={};guard=threading.Lock();blocked={}
for old in CAP.glob("*.json"):
 try:
  od=json.loads(old.read_text())
  if od.get("status")==429:blocked[urllib.parse.urlparse(od["url"]).netloc]="HTTP429 observed; no further requests this run"
  if "system maintenance" in od.get("text", "").lower():blocked[urllib.parse.urlparse(od["url"]).netloc]="Website explicitly unavailable for system maintenance"
 except:pass
def run(r):
 u=r['url'];key=hashlib.sha256(u.encode()).hexdigest()[:20];p=CAP/(key+'.json')
 if p.exists():
  try:return json.loads(p.read_text())
  except:pass
 host=urllib.parse.urlparse(u).netloc
 with guard:lock=locks.setdefault(host,threading.Semaphore(2))
 d={'url':u,'uid':r.get('uid'),'title':r.get('title'),'employer':r.get('employer'),'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'previousCoverage':r['captureCoverage']}
 with lock:
  if host in blocked:
   d.update(fetchState="host_unavailable" if "maintenance" in blocked[host] else "host_rate_limited",error=blocked[host]);p.write_text(json.dumps(d,indent=2));return d
  try:
   req=urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 (compatible; vacancy-check)','Accept':'text/html,application/json'})
   with urllib.request.urlopen(req,timeout=22) as resp:
    raw=resp.read(6_000_000);d.update(status=resp.status,finalUrl=resp.url,contentType=resp.headers.get('Content-Type',''),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest());s=raw.decode('utf-8','replace')
   with gzip.open(CAP/(key+'.source.gz'),'wb') as f:f.write(raw)
   h=html.fromstring(s);d['pageTitle']=' '.join(h.xpath('//title/text()'));d['jobJsonLd']=[]
   for n in h.xpath('//script[@type="application/ld+json"]'):
    try:d['jobJsonLd'].append(json.loads(n.text or ''))
    except:pass
   d['mailtoLinks']=h.xpath('//a[starts-with(@href,"mailto:")]/@href')
   d['outboundLinks']=[{'text':' '.join(a.text_content().split())[:180],'url':urllib.parse.urljoin(d['finalUrl'],a.get('href',''))} for a in h.xpath('//a[@href]') if re.search(r'apply|application|original|employer|job description',a.text_content(),re.I)][:60]
   d['rawEmailContexts']=[s[max(0,m.start()-180):m.end()+200] for m in EMAIL.finditer(s)][:80]
   for n in h.xpath('//script|//style|//noscript|//header|//footer|//nav'):n.drop_tree()
   t='\n'.join(v.strip() for v in h.text_content().splitlines() if v.strip());d['text']=t[:180000]
   d['emailContexts']=[{'email':re.sub(r'\s*[\[(]at[\])]\s*','@',m.group()),'context':t[max(0,m.start()-400):m.end()+450]} for m in EMAIL.finditer(t)]
   d['fetchState']='retrieved'
   if 'system maintenance' in t.lower() and len(t)<1500:
    d['fetchState']='maintenance';blocked[host]='Website explicitly unavailable for system maintenance'
   if re.search(r'captcha|verify you are human|access denied|just a moment',d['pageTitle'],re.I):d['fetchState']='access_blocked'
  except urllib.error.HTTPError as e:
   d.update(fetchState='http_error',status=e.code,error=str(e))
   if e.code==429:blocked[host]='HTTP429 observed; no further requests this run'
  except Exception as e:d.update(fetchState='fetch_error',error=str(e)[:400])
 p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n');return d
start=time.monotonic();results=[]
with concurrent.futures.ThreadPoolExecutor(max_workers=24) as ex:
 for d in ex.map(run,rows):
  results.append({k:v for k,v in d.items() if k not in ['text','jobJsonLd','rawEmailContexts','outboundLinks']})
  if len(results)%100==0:print(json.dumps({'completed':len(results),'total':len(rows),'seconds':round(time.monotonic()-start)}),flush=True)
(OUT/'fetch-index.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'completed':len(results),'seconds':round(time.monotonic()-start)}),flush=True)
