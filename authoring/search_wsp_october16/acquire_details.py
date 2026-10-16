import requests,json,concurrent.futures,datetime,re,hashlib
from pathlib import Path
from bs4 import BeautifulSoup
P=Path(__file__).resolve().parent;jobs=json.loads((P/'canada-catalog.json').read_text())['jobs']
# Review non-senior administrative, environmental, advisory and information roles nationwide for secondary GTA/Canada locations.
rx=r'junior|early|assistant|coordinator|climate|sustainab|engagement|policy|environmental|gis|graduate|proposal|document|administrat|analyst|consultant|planner|planning|geograph|ecologi|communicat'
selected=[j for j in jobs if re.search(rx,j['Title'],re.I) and not re.search(r'\bsenior\b|\blead\b|\bprincipal\b|\bdirector\b|\bmanager\b|\bintermediate\b|\bexperienced\b',j['Title'],re.I)]
def detail(j):
 u=f"https://emit.fa.ca3.oraclecloud.com/hcmRestApi/resources/latest/recruitingCEJobRequisitionDetails/{j['Id']}"
 try:
  r=requests.get(u,params={'onlyData':'true','expand':'all'},timeout=45);r.raise_for_status();d=r.json();text='\n'.join(BeautifulSoup(d.get(k)or'','html.parser').get_text('\n',strip=True)for k in ['ExternalDescriptionStr','ExternalResponsibilitiesStr','ExternalQualificationsStr','CorporateDescriptionStr']);return {'id':j['Id'],'url':f"https://emit.fa.ca3.oraclecloud.com/hcmUI/CandidateExperience/en/sites/CX_2001/job/{j['Id']}",'api_url':r.url,'checked_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'data':d,'text':text,'sha256':hashlib.sha256(text.encode()).hexdigest()}
 except Exception as e:return {'id':j['Id'],'error':str(e)}
rows=list(concurrent.futures.ThreadPoolExecutor(5).map(detail,selected));(P/'full-adverts.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False));print('Retrieved',len(rows),'errors',sum('error'in r for r in rows))
for r in rows:
 if 'error'in r:continue
 d=r['data'];loc=[d['PrimaryLocation']]+[x['Name']for x in d.get('secondaryLocations',[])];
 if any(re.search('Toronto|Thornhill|Mississauga|Markham|Vaughan|Richmond Hill|Etobicoke|Scarborough|Canada$|ON, Canada$',l) for l in loc):
  print(r['id'],d['Title'],'|','; '.join(loc))
  (P/(r['id']+'.txt')).write_text(r['text'])
