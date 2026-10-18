import urllib.request,json,time,datetime,hashlib,os,re,sys
from pathlib import Path
ROOT=Path('authoring/search_october18/more-jobs'); RAW=Path('work/more-jobs-o18/arcadis');RAW.mkdir(parents=True,exist_ok=True)
BASE='https://ebcs.fa.em2.oraclecloud.com/hcmRestApi/resources/latest/recruitingCEJobRequisitions'
EXP='requisitionList.workLocation,requisitionList.otherWorkLocations,requisitionList.secondaryLocations,flexFieldsFacet.values,requisitionList.requisitionFlexFields'
FAC='WORK_LOCATIONS;WORKPLACE_TYPES;TITLES;CATEGORIES;ORGANIZATIONS;POSTING_DATES;FLEX_FIELDS;LOCATIONS'
HEAD={'Accept':'application/json','User-Agent':'Mozilla/5.0 (compatible; CareerSearchResearch/1.0)'}
def get(url):
 req=urllib.request.Request(url,headers=HEAD)
 with urllib.request.urlopen(req,timeout=30) as r:return r.read(),r.status,r.geturl()
def h(b):return hashlib.sha256(b).hexdigest()
first_url=f'{BASE}?onlyData=true&expand={EXP}&finder=findReqs;siteNumber=CX_1,facetsList={FAC.replace(";","%3B")},limit=200,offset=0,sortBy=POSTING_DATES_DESC'
all_items=[]; raw_pages=[]; total=None
for off in range(0,1400,200):
 url=f'{BASE}?onlyData=true&expand={EXP}&finder=findReqs;siteNumber=CX_1,facetsList={FAC.replace(";","%3B")},limit=200,offset={off},sortBy=POSTING_DATES_DESC'
 try:
  b,status,final=get(url); d=json.loads(b); item=d['items'][0]; jobs=item.get('requisitionList') or []; total=item.get('TotalJobsCount',total)
  p=RAW/f'arcadis-search-{off}.json';p.write_bytes(b);raw_pages.append({'offset':off,'url':url,'finalUrl':final,'status':status,'capturedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sha256':h(b),'path':str(p),'items':len(jobs)})
  all_items.extend(jobs);print('PAGE',off,len(jobs),'of',total,flush=True)
  if not jobs or off+200>=total:break
 except Exception as e:print('PAGE_ERROR',off,str(e),flush=True);break
 time.sleep(.5)
# map GTA only from employer-provided location fields
GTA=('Toronto','Markham','Mississauga','Brampton','Vaughan','Pickering','Ajax','Whitby','Oshawa','Oakville','Burlington','Milton','Aurora','Newmarket')
def locations(j):
 vals=[j.get('PrimaryLocation','')]
 for key in ('workLocation','otherWorkLocations','secondaryLocations'):
  for x in j.get(key) or []:
   vals += [x.get('LocationName',''),x.get('TownOrCity',''),x.get('Name',''),x.get('Country',''),x.get('Region2','')]
 return ' | '.join(str(v) for v in vals if v)
def gtacity(loc):
 return any(re.search(r'\b'+re.escape(x)+r'\b',loc,re.I) for x in GTA) and re.search(r'\b(ON|Ontario|Canada)\b',loc,re.I)
TITLE=re.compile(r'(environment|climate|sustainab|GIS|geospatial|policy|research|data|analyst|market|editor|writer|content|communications|coordinator|associate|scientist|program|project|insight|evaluation|monitoring|impact|reporting|knowledge|planning|economist|marketing|strategy|compliance|governance|engagement|public affairs|regulatory|grant|development|education|quality|partnership|intelligence)',re.I)
EXCLUDE=re.compile(r'(intern|co-op|student|seasonal|sales|account executive|business development|software engineer|network analyst|IT support|clinical|nurse|medical|technician|technologist|construction inspector|field inspector|driver|cook|cleaner|labourer|vice president|chief|head of|president|commercial manager|project manager)',re.I)
# Compare actual dashboard/prior identities in JS parent-side normalization; source IDs+URLs retained here for parent.
cands=[]; seen=set()
for j in all_items:
 loc=locations(j); title=j.get('Title') or ''
 if not gtacity(loc) or not TITLE.search(title) or EXCLUDE.search(title):continue
 rid=str(j.get('Id') or '')
 if not rid or rid in seen:continue
 seen.add(rid); url=f"https://ebcs.fa.em2.oraclecloud.com/hcmUI/CandidateExperience/en/sites/CX_1/job/{rid}"
 cands.append({'id':rid,'title':title,'primaryLocation':j.get('PrimaryLocation'),'locationsText':loc,'postedDate':j.get('PostedDate'),'postingEndDate':j.get('PostingEndDate'),'workplaceType':j.get('WorkplaceType'),'workplaceTypeCode':j.get('WorkplaceTypeCode'),'jobSchedule':j.get('JobSchedule'),'jobType':j.get('JobType'),'workerType':j.get('WorkerType'),'contractType':j.get('ContractType'),'requisitionId':j.get('RequisitionId'),'category':j.get('Category'),'jobFamilyId':j.get('JobFamilyId'),'sourceUrl':url,'listingRecord':j})
print('GTA_TITLE_CANDIDATES',len(cands),flush=True)
(ROOT/'arcadis-candidate-index.json').write_text(json.dumps({'retrievedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pages':raw_pages,'globalTotal':total,'allListingsCaptured':len(all_items),'gtaCareerTitleCandidates':cands},ensure_ascii=False,indent=2)+'\n')
# Exact full descriptions from Oracle's public employer candidate experience API.
for i,c in enumerate(cands,1):
 uri='https://ebcs.fa.em2.oraclecloud.com/hcmRestApi/resources/latest/recruitingCEJobRequisitionDetails?onlyData=true&expand=all&finder=ById;Id=%22{c["id"]}%22,siteNumber=%22CX_1%22'
 try:
  b,status,final=get(uri);d=json.loads(b);items=d.get('items',[])
  if not items:raise Exception('no job detail returned')
  x=items[0]
  # Keep original API field texts, do not strip HTML/data.
  parts=[x.get(k) or '' for k in ('ExternalDescriptionStr','ExternalResponsibilitiesStr','ExternalQualificationsStr')]
  text='\n\n'.join(v for v in parts if v).strip()
  raw=RAW/f'arcadis-detail-{c["id"]}.json';raw.write_bytes(b)
  c.update({'detailUrl':uri,'detailFinalUrl':final,'httpStatus':status,'retrievedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'captureStatus':'detail_captured','rawDetailPath':str(raw),'rawDetailSha256':h(b),'fullText':text,'fullTextChars':len(text),'fullTextSha256':h(text.encode()),'externalPostedStartDate':x.get('ExternalPostedStartDate'),'externalPostedEndDate':x.get('ExternalPostedEndDate'),'jobSchedule':x.get('JobSchedule') or c['jobSchedule'],'workerType':x.get('WorkerType') or c['workerType'],'jobType':x.get('JobType') or c['jobType'],'contractType':x.get('ContractType') or c['contractType'],'detailRecord':x})
  print('DETAIL',i,len(cands),c['id'],c['title'],len(text),flush=True)
 except Exception as e:c.update({'detailUrl':uri,'captureStatus':'error','error':str(e),'retrievedAt':datetime.datetime.now(datetime.timezone.utc).isoformat()});print('DETAIL_ERROR',i,c['id'],str(e),flush=True)
 time.sleep(.25)
# Atomic durable files.
with open(ROOT/'arcadis-corpus.ndjson.tmp','w') as f:
 for c in cands:f.write(json.dumps(c,ensure_ascii=False)+'\n')
os.replace(ROOT/'arcadis-corpus.ndjson.tmp',ROOT/'arcadis-corpus.ndjson')
summary={'retrievedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'globalActiveFeedCountReported':total,'feedRecordsCaptured':len(all_items),'queryPages':len(raw_pages),'strictGtaCareerTitleRows':len(cands),'detailBodiesCaptured':sum(c.get('captureStatus')=='detail_captured' and c.get('fullTextChars',0)>0 for c in cands),'errors':sum(c.get('captureStatus')=='error' for c in cands),'source':'Arcadis employer Oracle Candidate Experience public job search/detail REST endpoints','fitReview':'not performed; parent to adjudicate full advert','historyComparison':'not yet performed; parent JS dashboard/previous-679 identity pass required'}
(ROOT/'arcadis-summary.json').write_text(json.dumps(summary,indent=2)+'\n');print('SUMMARY',json.dumps(summary),flush=True)
