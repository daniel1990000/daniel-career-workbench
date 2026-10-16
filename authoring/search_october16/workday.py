import json,requests,concurrent.futures,re,datetime,urllib.parse
from pathlib import Path
P=Path(__file__).parent;D=P/'workday';D.mkdir(exist_ok=True)
configs=[('RBC','https://rbc.wd3.myworkdayjobs.com/RBCGLOBAL1'),('Intact','https://intact.wd3.myworkdayjobs.com/IntactCareers'),('Definity','https://definity.wd3.myworkdayjobs.com/External'),('JLL','https://jll.wd1.myworkdayjobs.com/jllcareers'),('Cushman & Wakefield','https://cw.wd1.myworkdayjobs.com/External'),('Marsh McLennan','https://mmc.wd1.myworkdayjobs.com/MMC'),('Chubb','https://chubb.wd3.myworkdayjobs.com/External'),('QBE','https://qbe.wd3.myworkdayjobs.com/QBE_Careers'),('Travelers','https://travelers.wd5.myworkdayjobs.com/External'),('Thomson Reuters','https://thomsonreuters.wd5.myworkdayjobs.com/External_Career_Site'),('LexisNexis','https://relx.wd3.myworkdayjobs.com/LexisNexisLegal'),('Scholastic','https://scholastic.wd1.myworkdayjobs.com/External'),('Ipsos','https://ipsos.wd3.myworkdayjobs.com/Ipsos'),('Kantar','https://kantar.wd3.myworkdayjobs.com/KANTAR'),('Dentsu','https://dentsuaegis.wd3.myworkdayjobs.com/DAN_GLOBAL')]
for b in json.load(open('authoring/career-ops/october10-expansion-config.json'))['boards']:
 if 'myworkdayjobs' in b['careers_url']:configs.append((b['name'],b['careers_url']))
configs=list(dict.fromkeys(configs))
neg=r'\b(senior|sr\.?|manager|director|engineer|developer|architect|nurse|counsel|vp|principal|leader|head|pharmacist|planner|Mortgage|Advisor|insurance agent|Financial Services Representative|Mobile Mortgage|branch representative)\b'
pos=r'analyst|associate|assistant|coordinator|clerk|administrator|trainee|graduate|support|specialist|writer|editor|research|representative|operations|program|officer'
def board(pair):
 name,u=pair;a=urllib.parse.urlparse(u);tenant=a.hostname.split('.')[0];site=a.path.strip('/');base='https://'+a.hostname+'/wday/cxs/'+tenant+'/'+site;out=dict(board=dict(name=name,careers_url=u),jobs=[],queries=[],checked_at=datetime.datetime.now(datetime.timezone.utc).isoformat());seen=set()
 for text in ['Toronto','Markham','Canada Remote']:
  try:
   for offset in range(0,200,20):
    body=dict(appliedFacets={},limit=20,offset=offset,searchText=text);r=requests.post(base+'/jobs',json=body,timeout=25);r.raise_for_status();data=r.json();posts=data.get('jobPostings',[]);out['queries'].append(dict(body=body,total=data.get('total'),count=len(posts)))
    if not posts:break
    for j in posts:
     url=u+j['externalPath'];title=j['title'];loc=j.get('locationsText','')
     if url in seen:continue
     seen.add(url)
     if re.search(neg,title,re.I)or not re.search(pos,title,re.I):continue
     out['jobs'].append(dict(company=name,title=title,url=url,location=loc,provider='workday',listing=j))
    if offset+len(posts)>=data.get('total',0):break
  except Exception as e:out.setdefault('errors',[]).append(str(e))
 (D/(tenant+'-'+site+'.json')).write_text(json.dumps(out,indent=2));print(name,len(out['jobs']),out.get('errors',[])[:1],flush=True);return out
results=list(concurrent.futures.ThreadPoolExecutor(4).map(board,configs));(P/'workday-boards.json').write_text(json.dumps(results));rows=[j for b in results for j in b['jobs']];(P/'workday-leads.json').write_text(json.dumps(rows));print('candidates',len(rows))
