"""Public-page acquisition only. Records do not imply eligibility or availability."""
import json,re,html,hashlib,datetime,urllib.request,urllib.error,gzip,concurrent.futures,time
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urljoin
A=Path(__file__).parent;RAW=Path('work/more-jobs-o18/targeted');RAW.mkdir(parents=True,exist_ok=True);(A/'targeted-sources').mkdir(exist_ok=True)
class Text(HTMLParser):
 def __init__(self):super().__init__();self.parts=[];self.skip=0
 def handle_starttag(self,t,a):
  if t in ['script','style','noscript']:self.skip+=1
  if t in ['p','li','div','h1','h2','h3','h4','br','tr','section']:self.parts.append('\n')
 def handle_endtag(self,t):
  if t in ['script','style','noscript']and self.skip:self.skip-=1
  if t in ['p','li','div','h1','h2','h3','h4','tr','section']:self.parts.append('\n')
 def handle_data(self,s):
  if not self.skip:self.parts.append(s)
def clean(s):
 p=Text();p.feed(s);return '\n'.join(re.sub(r'\s+',' ',x).strip()for x in ''.join(p.parts).splitlines()if x.strip())
def fetch(row):
 ident=row['id'];dest=A/'targeted-sources'/f'{ident}.json'
 if dest.exists():return json.loads(dest.read_text())
 url=row['url'];r={**row,'capturedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'reader':'pending','reviewed':False}
 try:
  req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0','Accept-Language':'en-CA,en;q=0.9'})
  with urllib.request.urlopen(req,timeout=35)as response:
   raw=response.read();s=raw.decode('utf-8','replace');r.update(httpStatus=response.status,finalUrl=response.url)
  text=clean(s);r.update(fullText=text,fullTextSha256=hashlib.sha256(text.encode()).hexdigest(),rawSha256=hashlib.sha256(raw).hexdigest(),rawPath=str(RAW/f'{ident}.html.gz'),bodyChars=len(text),pageTitle=html.unescape(re.search(r'<title[^>]*>(.*?)</title>',s,re.S|re.I).group(1))if re.search(r'<title[^>]*>(.*?)</title>',s,re.S|re.I)else'')
  (RAW/f'{ident}.html.gz').write_bytes(gzip.compress(raw,mtime=0));r['links']=[{'url':urljoin(url,u),'text':clean(t)}for u,t in re.findall(r'<a\b[^>]*href=[\"\']([^\"\']+)[\"\'][^>]*>(.*?)</a>',s,re.S|re.I)]
  blocks=re.findall(r'<script[^>]*type=[\"\']application/ld\+json[\"\'][^>]*>(.*?)</script>',s,re.S|re.I);r['structuredData']=[]
  for b in blocks:
   try:r['structuredData'].append(json.loads(html.unescape(b)))
   except Exception:pass
 except Exception as e:r.update(httpStatus=getattr(e,'code',None),error=str(e),fullText='')
 dest.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');return r
if __name__=='__main__':
 targets=[{'id':'nature-project-analyst','employer':"Nature's Ledger",'title':'Project Analyst','url':'https://naturesledger.com/nl_careers/project-analyst/'},{'id':'iwh-research-analyst','employer':'Institute for Work & Health','title':'Research Analyst','url':'https://www.iwh.on.ca/opportunities/jobs/research-analyst-0'},{'id':'toronto-research-analyst-66085','employer':'City of Toronto','title':'Research Analyst1','url':'https://jobs.toronto.ca/jobsatcity/job/Toronto-RESEARCH-ANALYST-1-ON-M5V-0C4/606912017/'},{'id':'canacre-junior-gis','employer':'Canacre','title':'Junior GIS Analyst','url':'https://canacre.applytojob.com/apply/H4bXVt5UBR/Junior-GIS-Analyst'},{'id':'canacre-board','url':'https://canacre.applytojob.com/apply'},{'id':'jmir-board','url':'https://join-our-team.applytojobs.ca/'},{'id':'environics-project-manager','employer':'Environics Research','title':'Project Manager - Market Research','url':'https://environics.ca/about/careers/project-manager-market-research/'}]
 targets +=[{'id':f'utoronto-staff-{n}','url':f'https://jobs.utoronto.ca/go/Staff-Opportunities/2607517/?q=&sortColumn=referencedate&sortDirection=desc&startrow={n}'}for n in [0,25,50,75,100,125,150,175,200]]
 with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:rows=list(pool.map(fetch,targets))
 jobs={}
 for r in rows:
  if not r['id'].startswith('utoronto-staff'):continue
  for link in r.get('links',[]):
   if re.match(r'https://jobs.utoronto.ca/job/',link['url']):jobs[link['url']]=link['text']
 (A/'utoronto-index.json').write_text(json.dumps(jobs,indent=2)+'\n')
 print(json.dumps({'pages':len(rows),'successes':sum(r.get('httpStatus')==200 for r in rows),'utorontoLinks':len(jobs),'errors':[{k:r.get(k)for k in ['id','httpStatus','error']}for r in rows if r.get('httpStatus')!=200]},indent=2))
