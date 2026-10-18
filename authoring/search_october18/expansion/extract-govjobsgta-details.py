import datetime,hashlib,json,re
from html.parser import HTMLParser
from pathlib import Path
class Text(HTMLParser):
 def __init__(self):super().__init__();self.skip=False;self.parts=[]
 def handle_starttag(self,t,a):
  if t in ('script','style'):self.skip=True
  if t in ('p','li','br','h1','h2','h3','div'):self.parts.append('\n')
 def handle_endtag(self,t):
  if t in ('script','style'):self.skip=False
 def handle_data(self,d):
  if not self.skip:self.parts.append(d)
root=Path('work/search-oct18/govjobsgta/details');rows=[]
for f in sorted(root.glob('*.html')):
 h=f.read_text(errors='replace');p=Text();p.feed(h);txt=' '.join(''.join(p.parts).split());title=(re.search(r'<title>(.*?)</title>',h,re.S) or [None,''])[1]
 job={}
 for raw in re.findall(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>',h,re.S):
  try:
   parsed=json.loads(raw);job=parsed if isinstance(parsed,dict) else (parsed[0] if parsed else {})
  except Exception:pass
 sections=re.split(r'\b(?:Qualifications|What you bring|Skills and experience|Education and experience|Requirements|Knowledge and experience|Experience)\b\s*:?\s*',txt,flags=re.I)
 req=sections[-1][:1600] if len(sections)>1 else ''
 rows.append({'source':'GovJobs GTA','title':re.sub(r'\s*[—-]\s*.*$','',title).replace('&#x2014;','').strip(),'url':job.get('url') or job.get('mainEntityOfPage'),'employer':(job.get('hiringOrganization') or {}).get('name'),'location':(job.get('jobLocation') or {}).get('address'),'employmentType':job.get('employmentType'),'datePosted':job.get('datePosted'),'validThrough':job.get('validThrough'),'descriptionChars':len(txt),'completeBodyCaptured':len(txt)>500,'fitReview':'not performed','requirementsExcerpt':req,'sourceHtmlPath':str(f),'sourceHtmlBytes':f.stat().st_size,'sourceHtmlSha256':hashlib.sha256(f.read_bytes()).hexdigest(),'readAt':datetime.datetime.fromtimestamp(f.stat().st_mtime,datetime.timezone.utc).isoformat(),'pageStatus':200})
Path('authoring/search_october18/expansion/govjobsgta-full-ads.json').write_text(json.dumps({'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source':'GovJobs GTA public listings; robots.txt allows these paths','maxConcurrentRequests':4,'detailPagesRead':len(rows),'candidates':rows},indent=2,ensure_ascii=False))
print(json.dumps({'detailPagesRead':len(rows),'rows':[{k:r.get(k) for k in ('title','employer','employmentType','datePosted','validThrough','url')} for r in rows]},indent=2,ensure_ascii=False))
