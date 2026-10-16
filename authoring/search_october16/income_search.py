"""Employer-board search for immediate-income roles; public adverts only."""
import json,re,requests,datetime,concurrent.futures,urllib.parse
from pathlib import Path
P=Path(__file__).parent;D=P/'income';D.mkdir(exist_ok=True)
configs=[('Walmart Canada','https://walmart.wd5.myworkdayjobs.com/WalmartExternal'),('Walmart Canada','https://walmart.wd504.myworkdayjobs.com/WalmartExternal'),('Loblaw Companies','https://loblaw.wd3.myworkdayjobs.com/loblaw_careers'),('Shoppers Drug Mart','https://loblaw.wd3.myworkdayjobs.com/shoppers_drug_mart_careers'),('TJX Canada','https://tjx.wd1.myworkdayjobs.com/TJX_EXTERNAL'),('Canadian Tire / SportChek / Marks','https://canadiantirecorporation.wd3.myworkdayjobs.com/Enterprise_External_Careers_Site'),('Home Depot Canada','https://homedepot.wd5.myworkdayjobs.com/CareerDepot'),('PetSmart','https://petsmart.wd5.myworkdayjobs.com/PetSmartExternal')]
queries=['Markham','Scarborough','Richmond Hill','Thornhill','North York','Toronto','Vaughan','Pickering','Ajax','Mississauga']
negative=r'\b(manager|supervisor|lead|pharmacist|pharmacy technician|optician|licensed|specialist|technician|director|advisor|driver|student|intern|stylist|mechanic|engineer|designer|analyst|accountant|nurse|beautician)\b'
def board(pair):
 company,u=pair;a=urllib.parse.urlparse(u);tenant=a.hostname.split('.')[0];site=a.path.strip('/');base='https://'+a.hostname+'/wday/cxs/'+tenant+'/'+site;out={'company':company,'url':u,'checked_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'jobs':[],'queries':[]};seen=set()
 for q in queries:
  try:
   for off in range(0,200,20):
    r=requests.post(base+'/jobs',json={'limit':20,'offset':off,'appliedFacets':{},'searchText':q},timeout=25);r.raise_for_status();data=r.json();posts=data.get('jobPostings',[]);out['queries'].append({'search':q,'offset':off,'total':data.get('total'),'returned':len(posts)})
    for x in posts:
     url=u+x['externalPath']
     if url in seen:continue
     seen.add(url)
     if re.search(negative,x['title'],re.I):continue
     out['jobs'].append({'company':company,'title':x['title'],'location':x.get('locationsText',''),'url':url,'listing':x,'provider':'workday','source_checked_at':out['checked_at']})
    if not posts or off+len(posts)>=data.get('total',0):break
  except Exception as e:
   out.setdefault('errors',[]).append(str(e))
   if not out['jobs']:break
 (D/(tenant+'-'+a.hostname.split('.')[1]+'-'+site+'.json')).write_text(json.dumps(out,indent=2));print(company,a.hostname,len(out['jobs']),out.get('errors',[])[:1],flush=True);return out
results=list(concurrent.futures.ThreadPoolExecutor(4).map(board,configs));(D/'boards.json').write_text(json.dumps(results,indent=2));jobs=[x for r in results for x in r['jobs']]
# Normalize Workday tenant+requisition, including alternate wd host aliases.
def key(x):
 u=urllib.parse.urlparse(x['url']);m=re.search(r'_([^/]+)(?:/apply)?/?$',u.path);return u.hostname.split('.')[0]+':'+(m.group(1).lower()if m else u.path.lower())
old=json.load(open(P/'existing-records.json'));ranked=json.load(open(P/'ranked_records.json'));previous={key(x)for x in old+ranked if'myworkdayjobs.com'in (x.get('url')or'')};unique={key(x):x for x in jobs if key(x)not in previous}
(P/'income-leads.json').write_text(json.dumps(list(unique.values()),indent=2));print('New unique leads',len(unique),flush=True)
