import concurrent.futures,datetime,hashlib,json,re,urllib.request
from html.parser import HTMLParser
from pathlib import Path
root=Path('work/search-oct18/govjobsgta');root.mkdir(parents=True,exist_ok=True)
cats=['administration-clerical--administrative-support','administration-clerical--records-information-management','communications-marketing','data-analytics-gis','environment-sustainability','education-research--research-staff-postdoctoral','education-research--academic-advising-student-services','education-research--admissions-registrar-records','human-resources--recruitment-talent','human-resources--learning-development','finance-procurement--procurement-purchasing','legal-clerk--council-committee-support','project-management']
class Links(HTMLParser):
 def __init__(self):super().__init__();self.h=0;self.cur=None;self.rows=[]
 def handle_starttag(self,t,a):
  if t=='h3':self.h+=1
  elif t=='a' and self.h:self.cur={'url':dict(a).get('href',''),'text':''}
 def handle_data(self,d):
  if self.cur is not None:self.cur['text']+=d
 def handle_endtag(self,t):
  if t=='a' and self.cur is not None:
   self.rows.append(self.cur);self.cur=None
  elif t=='h3' and self.h:self.h-=1
urls=[f'https://govjobsgta.com/categories/{c}?page={p}' for c in cats for p in range(1,5)]
headers={'User-Agent':'Mozilla/5.0 (compatible; DanielCareerSearch/1.0)'}
def fetch(url):
 out={'url':url,'capturedAt':datetime.datetime.now(datetime.timezone.utc).isoformat()}
 try:
  with urllib.request.urlopen(urllib.request.Request(url,headers=headers),timeout=25) as r:b=r.read();out.update(httpStatus=r.status,finalUrl=r.geturl())
  out['bytes']=len(b);out['sha256']=hashlib.sha256(b).hexdigest();slug=re.search(r'/categories/(.+)',url).group(1).replace('?page=','-');p=root/(slug+'.html');p.write_bytes(b);out['path']=str(p)
  parser=Links();parser.feed(b.decode('utf8','replace'));out['links']=[]
  seen=set()
  for x in parser.rows:
   u=x['url'];t=' '.join(x['text'].split())
   if '/jobs/' in u and t and u not in seen:
    seen.add(u);out['links'].append({'title':t,'url':u if u.startswith('http') else 'https://govjobsgta.com'+u})
 except Exception as e:out['error']=str(e)
 return out
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex: results=list(ex.map(fetch,urls))
(root/'listings.json').write_text(json.dumps({'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'maxConcurrentRequests':4,'categories':cats,'pages':results},indent=2,ensure_ascii=False))
print(json.dumps({'categories':len(cats),'pages':len(results),'success':sum(bool(x.get('httpStatus')==200) for x in results),'errors':sum(bool(x.get('error')) for x in results),'listingOccurrences':sum(len(x.get('links',[])) for x in results),'uniqueUrls':len(set(i['url'] for x in results for i in x.get('links',[])))},indent=2))
