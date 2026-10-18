import urllib.request,json,time,datetime,hashlib,os
from pathlib import Path
R=Path('authoring/search_october18/more-jobs'); raw=Path('work/more-jobs-o18/oracle-details');raw.mkdir(parents=True,exist_ok=True)
for name,host,site in [('arcadis','ebcs.fa.em2.oraclecloud.com','CX_1')]:
 cp=R/f'{name}-corpus.ndjson'; rows=[json.loads(s) for s in cp.read_text().splitlines() if s]
 for i,c in enumerate(rows,1):
  if c.get('captureStatus')=='detail_captured':continue
  u=f'https://{host}/hcmRestApi/resources/latest/recruitingCEJobRequisitionDetails?onlyData=true&expand=all&finder=ById;Id=%22{c["id"]}%22,siteNumber=%22{site}%22'
  try:
   req=urllib.request.Request(u,headers={'Accept':'application/json','User-Agent':'Mozilla/5.0'});r=urllib.request.urlopen(req,timeout=25);b=r.read();d=json.loads(b);items=d.get('items',[])
   if not items:raise Exception(f'no detail records returned status={r.status} url={r.url}')
   x=items[0]; parts=[x.get(k) or '' for k in ('ExternalDescriptionStr','ExternalResponsibilitiesStr','ExternalQualificationsStr')]; txt='\n\n'.join(z for z in parts if z).strip(); p=raw/f'{name}-{c["id"]}.json';p.write_bytes(b)
   c.update({'detailUrl':u,'detailFinalUrl':r.url,'httpStatus':r.status,'retrievedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'captureStatus':'detail_captured','rawDetailPath':str(p),'rawDetailSha256':hashlib.sha256(b).hexdigest(),'fullText':txt,'fullTextChars':len(txt),'fullTextSha256':hashlib.sha256(txt.encode()).hexdigest(),'externalPostedStartDate':x.get('ExternalPostedStartDate'),'externalPostedEndDate':x.get('ExternalPostedEndDate'),'jobSchedule':x.get('JobSchedule') or c.get('jobSchedule'),'workerType':x.get('WorkerType') or c.get('workerType'),'jobType':x.get('JobType') or c.get('jobType'),'contractType':x.get('ContractType') or c.get('contractType'),'detailRecord':x})
   print('OK',name,c['id'],c['title'],len(txt),flush=True)
  except Exception as e:c.update({'detailUrl':u,'captureStatus':'error','error':str(e),'retrievedAt':datetime.datetime.now(datetime.timezone.utc).isoformat()});print('ERR',name,c['id'],e,flush=True)
  time.sleep(.2)
 with open(cp.with_suffix('.ndjson.tmp'),'w') as f:
  for c in rows:f.write(json.dumps(c,ensure_ascii=False)+'\n')
 os.replace(cp.with_suffix('.ndjson.tmp'),cp)
