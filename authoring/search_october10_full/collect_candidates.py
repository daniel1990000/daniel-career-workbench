from pathlib import Path
import urllib.request,urllib.parse,json,re,html,concurrent.futures
P=Path(__file__).resolve().parent;S=P/'sources'; boards=json.load(open(P/'boards.json')); leads=json.load(open(P/'discovery.json'))['leads']
def clean(s):
 for _ in range(2):s=html.unescape(s)
 s=re.sub(r'<(script|style|svg)\b[^>]*>.*?</\1>','',s,flags=re.S|re.I);s=re.sub(r'</(?:p|li|div|h[1-6])>','\n',s);s=re.sub('<[^>]+>',' ',s);return re.sub(r'[^\S\n]+',' ',s).strip()
def fetch(u):return urllib.request.urlopen(u,timeout=25).read().decode()
def get(pair):
 i,j=pair;b=next(b for b in boards if any(x['url']==j['url'] for x in b['jobs']));raw=next(x for x in b['jobs'] if x['url']==j['url']);prov=b['provider'];u=j['url'];f=S/f'candidate-{i}.json';out={**j,'index':i}
 if f.exists():
  cached=json.load(open(f));assert cached['url']==u,('Capture index changed',i,cached['url'],u)
  if 'full_text'in cached:return cached
 try:
  if prov=='smartrecruiters':
   a=u.split('/');company=a[3];jid=re.match(r'\d+',a[4])[0];data=json.loads(fetch(f'https://api.smartrecruiters.com/v1/companies/{company}/postings/{jid}'));t='\n'.join(str(v.get('text',''))for v in data['jobAd']['sections'].values());out['detail']=data
  elif prov=='workday':
   a=urllib.parse.urlparse(u);bits=a.path.split('/');site=bits[1];tenant=a.hostname.split('.')[0];data=json.loads(fetch(f'https://{a.hostname}/wday/cxs/{tenant}/{site}/'+ '/'.join(bits[2:])));t=data['jobPostingInfo']['jobDescription'];out['detail']=data['jobPostingInfo']
  elif prov=='greenhouse':
   a=urllib.parse.urlparse(u);bits=a.path.split('/');slug=bits[1];jid=bits[-1]if bits[-1].isdigit()else urllib.parse.parse_qs(a.query).get('gh_jid',[''])[0];data=json.loads(fetch(f'https://boards-api.greenhouse.io/v1/boards/{slug}/jobs/{jid}'));t=data['content'];out['detail']=data
  elif prov=='lever':
   a=u.split('/');data=json.loads(fetch(f'https://api.lever.co/v0/postings/{a[3]}/{a[4]}'));t=data.get('description','')+'\n'+'\n'.join(x.get('text','')+'\n'+x.get('content','')for x in data.get('lists',[]))+'\n'+data.get('additional','');out['detail']=data
  elif prov=='ashby':t=raw['description'];out['detail']=raw
  else:
   t=fetch(u);(S/f'candidate-{i}.html').write_text(t)
  out['full_text']=clean(t)
 except Exception as e:out['fetch_error']=str(e)
 f.write_text(json.dumps(out,indent=2));return out
# All title/location candidates are retained. Prioritise full reads of potentially transferable work.
exclude=r'\b(?:Nurse|Nursing|PSW|Pharmacy|Physio|Occupational Therapist|Medical Radiation|CT Technologist|MRI |Nuclear Medicine|Veterinary|Radiation|Personal Support|Dental|denture|nail care|refrigeration|Automotive|Phlebot|ECG |Lab Technician|Sample Management|Field Services|Software Specialist|Devops|Civil Engineering|Mechanical Engineering|Electrical Engineering|CPA |VP,|AVP|Associate Vice|Associate General|Head,|Critical Facilities|Building Operator|Maintenance Operator|Maintenance Technician|Plant Technician|Clinical Coordinator|Clinical Nurse|Clinical Research Coordinator III|Financial Planner|Mortgage Specialist|Medical Laboratory|Talent Pool|Patient Observation|TRI Bickle|Sleep & Pulmonary|Flow Cytometry|Research Technician|Social Worker|Child Care|Food Services|Casual/Contract Assistant Professor)\b'
selected=[(i,j)for i,j in enumerate(leads)if not re.search(exclude,j['title'],re.I)]
r=list(concurrent.futures.ThreadPoolExecutor(8).map(get,selected));(P/'candidate-details.json').write_text(json.dumps(r,indent=2));print('full advert attempts',len(r),'successful',sum('full_text'in x for x in r));print([(x['index'],x.get('fetch_error'))for x in r if x.get('fetch_error')])
