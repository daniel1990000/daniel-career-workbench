import requests,json,concurrent.futures,datetime
from pathlib import Path
P=Path(__file__).resolve().parent;base='https://emit.fa.ca3.oraclecloud.com/hcmRestApi/resources/latest/'
def page(offset):
 params={'onlyData':'true','expand':'requisitionList','finder':f'findReqs;siteNumber=CX_2001,locationId=300000000314850,limit=100,offset={offset}'}
 r=requests.get(base+'recruitingCEJobRequisitions',params=params,timeout=50);r.raise_for_status();return r.json()
first=page(0);total=first['items'][0]['TotalJobsCount'];pages=[first]+list(concurrent.futures.ThreadPoolExecutor(4).map(page,range(100,total,100)))
jobs={x['Id']:x for p in pages for x in p['items'][0]['requisitionList']};(P/'canada-catalog.json').write_text(json.dumps({'checked_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'total':total,'jobs':list(jobs.values())},indent=2));print('Total',total,'Unique',len(jobs))
for j in jobs.values():
 if any(w in j['Title'].lower() for w in ['junior','early','assistant','coordinator','climate','sustainab','engagement','policy','environmental','gis','graduate','proposal','document','administrat','analyst']):print(j['Id'],j['Title'],'|',j['PrimaryLocation'])
