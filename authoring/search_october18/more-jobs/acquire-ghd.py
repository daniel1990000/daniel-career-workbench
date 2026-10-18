import urllib.request,json,time,datetime,hashlib,os,re
from pathlib import Path
ROOT=Path('authoring/search_october18/more-jobs'); RAW=Path('work/more-jobs-o18/ghd');RAW.mkdir(parents=True,exist_ok=True)
HOST='ejov.fa.ca2.oraclecloud.com';SITE='CX';API=f'https://{HOST}/hcmRestApi/resources/latest/recruitingCEJobRequisitions';DETAIL=f'https://{HOST}/hcmRestApi/resources/latest/recruitingCEJobRequisitionDetails'
EXP='requisitionList.workLocation,requisitionList.otherWorkLocations,requisitionList.secondaryLocations,flexFieldsFacet.values,requisitionList.requisitionFlexFields';FAC='WORK_LOCATIONS;WORKPLACE_TYPES;TITLES;CATEGORIES;ORGANIZATIONS;POSTING_DATES;FLEX_FIELDS;LOCATIONS';HEAD={'Accept':'application/json','User-Agent':'Mozilla/5.0'}
def get(u):
 r=urllib.request.urlopen(urllib.request.Request(u,headers=HEAD),timeout=30);return r.read(),r.status,r.geturl()
def h(b):return hashlib.sha256(b).hexdigest()
all=[];pages=[];total=0
for off in range(0,2000,200):
 u=f'{API}?onlyData=true&expand={EXP}&finder=findReqs;siteNumber={SITE},facetsList={FAC.replace(";","%3B")},limit=200,offset={off},sortBy=POSTING_DATES_DESC'
 try:
  b,s,f=get(u);d=json.loads(b);it=d['items'][0];total=it['TotalJobsCount'];page=RAW/f'ghd-search-{off}.json';page.write_bytes(b);pages.append({'offset':off,'url':u,'status':s,'finalUrl':f,'captureAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sha256':h(b),'path':str(page),'count':len(it['requisitionList'])});all.extend(it['requisitionList']);print('PAGE',off,len(it['requisitionList']),'of',total,flush=True)
  if off+200>=total:break
 except Exception as e:print('PAGE_ERROR',off,str(e),flush=True);break
 time.sleep(.3)
GTA=('Toronto','Markham','Mississauga','Brampton','Vaughan','Pickering','Ajax','Whitby','Oshawa','Oakville','Burlington','Milton','Aurora','Newmarket')
def locs(j):
 vals=[j.get('PrimaryLocation','')]
 for k in ('workLocation','otherWorkLocations','secondaryLocations'):
  for x in j.get(k) or []:vals.extend([x.get('LocationName',''),x.get('TownOrCity',''),x.get('Name','')])
 return ' | '.join(str(v) for v in vals if v)
def geo(j):
 s=locs(j)
 return j.get('PrimaryLocationCountry') in ('CA','Canada') and any(re.search(r'\b'+re.escape(t)+r'\b',s,re.I) for t in GTA)
SEL=re.compile(r'(environmental|climate|sustainab|policy|GIS|geospatial|research|data analyst|program coordinator|project coordinator|project controls|document controller|field office administrator|proposal)',re.I)
EX=re.compile(r'(intern|student|co-op|hiring day|engineer|technician|technologist|inspector|construction|senior transportation|rail & transit lead|project manager|director|manager)',re.I)
# Relevant environmental science graduates are included only where the title explicitly accepts Environmental Engineering or Science.
cs=[];seen=set()
for j in all:
 t=j.get('Title','');l=locs(j)
 if not geo(j) or not SEL.search(t):continue
 if EX.search(t) and not re.search(r'Environmental Engineering or Science Graduate',t,re.I):continue
 if j['Id'] in seen:continue
 seen.add(j['Id']);rid=str(j['Id']);url=f'https://{HOST}/hcmUI/CandidateExperience/en/sites/{SITE}/job/{rid}'
 cs.append({'id':rid,'title':t,'primaryLocation':j.get('PrimaryLocation'),'locationsText':l,'postedDate':j.get('PostedDate'),'postingEndDate':j.get('PostingEndDate'),'workplaceType':j.get('WorkplaceType'),'workplaceTypeCode':j.get('WorkplaceTypeCode'),'jobSchedule':j.get('JobSchedule'),'jobType':j.get('JobType'),'workerType':j.get('WorkerType'),'contractType':j.get('ContractType'),'requisitionId':j.get('RequisitionId'),'sourceUrl':url,'listingRecord':j})
print('GHD_GTA_CANDIDATES',len(cs),flush=True)
for i,c in enumerate(cs,1):
 u=f'{DETAIL}?onlyData=true&expand=all&finder=ById;Id=%22{c["id"]}%22,siteNumber=%22{SITE}%22'
 try:
  b,s,f=get(u);d=json.loads(b);items=d.get('items',[])
  if not items:raise Exception('no detail returned')
  x=items[0];parts=[x.get(k) or '' for k in ('ExternalDescriptionStr','ExternalResponsibilitiesStr','ExternalQualificationsStr')];txt='\n\n'.join(v for v in parts if v).strip();p=RAW/f'ghd-detail-{c["id"]}.json';p.write_bytes(b)
  c.update({'detailUrl':u,'detailFinalUrl':f,'httpStatus':s,'retrievedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'captureStatus':'detail_captured','rawDetailPath':str(p),'rawDetailSha256':h(b),'fullText':txt,'fullTextChars':len(txt),'fullTextSha256':h(txt.encode()),'externalPostedStartDate':x.get('ExternalPostedStartDate'),'externalPostedEndDate':x.get('ExternalPostedEndDate'),'jobSchedule':x.get('JobSchedule') or c.get('jobSchedule'),'workerType':x.get('WorkerType') or c.get('workerType'),'jobType':x.get('JobType') or c.get('jobType'),'contractType':x.get('ContractType') or c.get('contractType'),'detailRecord':x})
  print('DETAIL',i,len(cs),c['id'],c['title'],len(txt),flush=True)
 except Exception as e:c.update({'captureStatus':'error','detailUrl':u,'error':str(e),'retrievedAt':datetime.datetime.now(datetime.timezone.utc).isoformat()});print('DETAIL_ERROR',c['id'],e,flush=True)
 time.sleep(.25)
with open(ROOT/'ghd-corpus.ndjson.tmp','w') as f:
 for c in cs:f.write(json.dumps(c,ensure_ascii=False)+'\n')
os.replace(ROOT/'ghd-corpus.ndjson.tmp',ROOT/'ghd-corpus.ndjson')
summary={'retrievedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source':'GHD official public Oracle Candidate Experience board from GHD careers page','publicActiveFeedCount':total,'feedRecordsCaptured':len(all),'queryPages':len(pages),'strictGtaRoleFamilyCandidates':len(cs),'fullEmployerDetailBodies':sum(c.get('captureStatus')=='detail_captured' and c.get('fullTextChars',0)>0 for c in cs),'errors':sum(c.get('captureStatus')=='error' for c in cs),'fitReview':'not performed'}
(ROOT/'ghd-summary.json').write_text(json.dumps(summary,indent=2)+'\n');print('SUMMARY',json.dumps(summary),flush=True)
