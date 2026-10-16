from pathlib import Path
import requests,json,re,html,concurrent.futures,urllib.parse
from bs4 import BeautifulSoup
P=Path(__file__).parent;D=P/'full-ads';D.mkdir(exist_ok=True)
def clean(t):return BeautifulSoup(html.unescape(str(t)),'html.parser').get_text('\n',strip=True)
def get(j):
 u=j['url'];key=re.sub('[^a-zA-Z0-9]','_',u)[-150:];f=D/(key+'.json')
 if f.exists():return json.loads(f.read_text())
 r=dict(j)
 try:
  if 'lever.co' in u:
   a=urllib.parse.urlparse(u);b=a.path.split('/');api='https://api.lever.co/v0/postings/'+b[1]+'/'+b[2];data=requests.get(api,timeout=30).json();t=data.get('description','')+'\n'+'\n'.join(x.get('text','')+'\n'+x.get('content','')for x in data.get('lists',[]))+'\n'+data.get('additional','');r['detail']=data;r['api']=api
  elif 'greenhouse.io' in u:
   a=urllib.parse.urlparse(u);b=a.path.split('/');api='https://boards-api.greenhouse.io/v1/boards/'+b[1]+'/jobs/'+b[-1]+'?questions=true';data=requests.get(api,timeout=30).json();t=data.get('content','');r['detail']=data;r['api']=api
  elif 'smartrecruiters.com' in u:
   b=urllib.parse.urlparse(u).path.split('/');api='https://api.smartrecruiters.com/v1/companies/'+b[1]+'/postings/'+re.match(r'\d+',b[2])[0];data=requests.get(api,timeout=30).json();t='\n'.join(v.get('title','')+'\n'+v.get('text','')for v in data.get('jobAd',{}).get('sections',{}).values());r['detail']=data;r['api']=api
  elif 'myworkdayjobs.com' in u:
   a=urllib.parse.urlparse(u);bits=[x for x in a.path.split('/')if x];bits=bits[1:]if re.match(r'^[a-z]{2}-[A-Z]{2}$',bits[0])else bits;tenant=a.hostname.split('.')[0];api='https://'+a.hostname+'/wday/cxs/'+tenant+'/'+bits[0]+'/'+'/'.join(bits[1:]);data=requests.get(api,timeout=30).json();t=data.get('jobPostingInfo',{}).get('jobDescription','');r['detail']=data.get('jobPostingInfo',data);r['api']=api
  else:
   t=j.get('description','')
   if len(t)<1000:
    x=requests.get(u,timeout=30);x.raise_for_status();r['raw_html']=x.text;t=BeautifulSoup(x.text,'html.parser').get_text('\n',strip=True)
  r['full_text']=clean(t);r['full_ad_available']=len(r['full_text'])>250
 except Exception as e:r['fetch_error']=str(e)
 f.write_text(json.dumps(r,indent=2,ensure_ascii=False));return r
if __name__=='__main__':
 import sys
 src=Path(sys.argv[1]);out=Path(sys.argv[2]);rows=json.loads(src.read_text());rows=rows.get('leads',[])if isinstance(rows,dict)else rows
 results=list(concurrent.futures.ThreadPoolExecutor(6).map(get,rows));out.write_text(json.dumps(results,indent=2,ensure_ascii=False));print('Retrieved',len(results),sum(bool(r.get('full_ad_available'))for r in results))
