"""Capture the explicit direct-source registry once, bounded to four public requests."""
import concurrent.futures,datetime,hashlib,json,pathlib,requests,gzip
from bs4 import BeautifulSoup
from urllib.parse import urljoin,urlparse
A=pathlib.Path('authoring/search_october20')
sources=json.loads((A/'source-registry.json').read_text())['sources']
def capture(s):
 out={**s,'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat()}
 try:
  r=requests.get(s['url'],timeout=25);out.update(httpStatus=r.status_code,finalUrl=r.url)
  if r.status_code!=200:return {**out,'state':'unresolved','links':[]}
  soup=BeautifulSoup(r.content,'html.parser');links=[]
  for a in soup.select('a[href]'):
   url=urljoin(r.url,a['href']);label=a.get_text(' ',strip=True)
   if urlparse(url).scheme=='https' and any(x in (url+' '+label).lower() for x in ['job','career','recruit','employment','position','vacanc']):
    if url not in [x['url']for x in links]:links.append({'label':label,'url':url})
  for node in soup(['script','style','nav','footer','header']):node.decompose()
  key=hashlib.sha256(s['url'].encode()).hexdigest()[:16];f=A/'sources'/(key+'.html.gz');f.write_bytes(gzip.compress(r.content,mtime=0))
  return {**out,'state':'public_page_returned','sha256':hashlib.sha256(r.content).hexdigest(),'file':str(f),'text':soup.get_text(' ',strip=True),'links':links,'limits':'Public page capture only; forms, dynamic listings and role qualifications need separate checks.'}
 except Exception as e:return {**out,'state':'unresolved','error':str(e),'links':[]}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:rows=list(ex.map(capture,sources))
(A/'direct-source-results.json').write_text(json.dumps({'schema':1,'sources':rows},indent=2)+'\n')
print(json.dumps([{'name':r['name'],'state':r['state'],'links':len(r['links'])}for r in rows],indent=2))
