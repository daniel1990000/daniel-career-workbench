"""Read-only, bounded employer advert capture; no submission or source-limit bypass."""
import concurrent.futures,datetime,hashlib,json,pathlib,requests
A=pathlib.Path('authoring/search_october20'); (A/'sources').mkdir(exist_ok=True)
items={
'advanis':'https://advanis.net/wp-content/uploads/2022/10/Advanis-Analyst-Job-Posting-2026.pdf',
'advanis-careers':'https://www.advanis.net/careers/',
'datasciences':'https://datasciences.ca/jobs/research-analyst/',
'utoronto50550':'https://jobs.utoronto.ca/job/Toronto-Lab-Coordinator-(term)-ON/607060717/',
'ltri2193':'https://contact2.mshri.on.ca/hr/DEFAULT.ASP?job=2193&page=jobDetail',
}
for company,ids in {'Klick1':['744000155995530','744000155833978'],'UniversityHealthNetwork':['744000155833486','744000155795589','744000154485139','744000154462139','744000153816606','744000151706509','744000145586588'],'Torstar':['744000144782150'],'TurnerTownsend':['744000155547329'],'AECOM2':['744000148319219']}.items():
 for id in ids:items[company+'-'+id]=f'https://api.smartrecruiters.com/v1/companies/{company}/postings/{id}'
def capture(pair):
 key,url=pair; record={'id':key,'url':url,'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat()}
 try:
  r=requests.get(url,timeout=25);record.update(status=r.status_code,finalUrl=r.url)
  if r.status_code==200:
   ext='.pdf' if r.headers.get('Content-Type','').startswith('application/pdf') else '.json' if 'api.smartrecruiters' in url else '.html'
   f=A/'sources'/(key+ext);f.write_bytes(r.content);record.update(file=str(f),sha256=hashlib.sha256(r.content).hexdigest())
  else:record['limit']='Unresolved HTTP response; no bypass attempted.'
 except Exception as e:record['error']=str(e)
 return record
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:rows=list(ex.map(capture,items.items()))
 (A/'source-manifest.json').write_text(json.dumps(rows,indent=2)+'\n');print(json.dumps([{k:v for k,v in r.items() if k in ['id','status','error']} for r in rows],indent=2))
