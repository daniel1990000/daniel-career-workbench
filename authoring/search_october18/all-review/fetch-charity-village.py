import json,time,re,hashlib,datetime,urllib.request,urllib.error,html
from pathlib import Path
from html.parser import HTMLParser
OUT=Path('authoring/search_october18/all-review');RAW=Path('work/all-review-o18/retrieval/charityvillage');RAW.mkdir(parents=True,exist_ok=True)
corpus=[json.loads(x) for x in open(OUT/'corpus.ndjson')]
existing={int(p.stem) for p in RAW.glob('*.json') if p.stem.isdigit()}
rows=[x for x in corpus if x['dashboardSource']=='CharityVillage' and x['retrievalStatus']=='pending' and x['index'] not in existing]
class T(HTMLParser):
 def __init__(self):super().__init__();self.parts=[]
 def handle_starttag(self,t,a):
  if t in ('p','li','br','h1','h2','h3','h4','div'):self.parts.append('\n')
 def handle_data(self,d):self.parts.append(d)
def clean(s):
 for _ in range(3):s=html.unescape(s or '')
 p=T();p.feed(s);return re.sub(r'\n\s+','\n',re.sub(r'[ \t\r\xa0]+',' ','\n'.join(p.parts))).strip()
def sha(x):return hashlib.sha256(x.encode()).hexdigest()
rows.sort(key=lambda x:x['index']);done=[];errors=[]
for i,r in enumerate(rows):
 url=r['url'];capPath=RAW/f"{r['index']:04d}.json"
 try:
  req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 (compatible; DanielCareerSearch/1.0)','Accept':'text/html,application/xhtml+xml'})
  with urllib.request.urlopen(req,timeout=30) as resp:body=resp.read();status=resp.status;final=resp.geturl()
  raw=body.decode('utf-8','replace');m=re.search(r'<script id="__NEXT_DATA__" type="application/json">(.*?)</script>',raw,re.S)
  if not m:raise ValueError('CharityVillage page missing __NEXT_DATA__ source record')
  j=json.loads(m.group(1))['props']['pageProps']['data']['jobByPath']['content'];text=clean(j.get('description',''))
  cap={'index':r['index'],'identity':r['identity'],'title':r['title'],'employer':r['employer'],'url':url,'requestUrl':url,'httpStatus':status,'finalUrl':final,'capturedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'provider':'charityvillage','rawResponse':raw,'fullText':text,'bodyChars':len(text),'bodySha256':sha(text),'rawResponseSha256':hashlib.sha256(body).hexdigest(),'sourceRef':str(capPath),'originalEmployerUrl':j.get('file') or j.get('applicationLink') or None,'employmentType':[x.get('label') for x in j.get('employmentType',[])],'published':j.get('published'),'expiration':j.get('expiration'),'salaryRange':j.get('salaryRangeFree'),'location':j.get('location'),'remoteOptions':[x.get('label') for x in j.get('remoteOptions',[])], 'jobId':j.get('id')}
  tmp=capPath.with_suffix('.json.tmp');tmp.write_text(json.dumps(cap,ensure_ascii=False));tmp.replace(capPath)
  done.append({'index':r['index'],'identity':r['identity'],'bodyChars':len(text),'path':str(capPath),'sha256':cap['bodySha256'],'checkedAt':cap['capturedAt']})
 except Exception as e:
  errors.append({'index':r['index'],'identity':r['identity'],'url':url,'status':getattr(e,'code',None),'error':str(e),'attemptedAt':datetime.datetime.now(datetime.timezone.utc).isoformat()})
 if (i+1)%5==0: (OUT/'charity-fetch-progress.json').write_text(json.dumps({'updatedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'attempted':i+1,'completed':len(done),'errors':len(errors),'nextWaitSeconds':10 if i<len(rows)-1 else 0},indent=2))
 if i<len(rows)-1:time.sleep(10)
manifest={'updatedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'requested':len(rows),'completed':len(done),'errors':len(errors),'robotsCrawlDelaySeconds':10,'captures':done,'errorRows':errors}
p=OUT/'charity-fetch-manifest.json';tmp=p.with_suffix('.json.tmp');tmp.write_text(json.dumps(manifest,indent=2));tmp.replace(p)
print(json.dumps({'requested':len(rows),'completed':len(done),'errors':len(errors)},indent=2))
