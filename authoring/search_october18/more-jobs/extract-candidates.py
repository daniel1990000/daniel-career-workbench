#!/usr/bin/env python3
import json,glob,os,re,html,hashlib,datetime,collections
from pathlib import Path
BASE=Path('authoring/search_october18/more-jobs'); RAW=Path('work/more-jobs-o18'); RAW.mkdir(parents=True,exist_ok=True)
SCAN=Path('authoring/career-ops/runs/2026-10-18T00-43-29-548Z'); BOARDS=json.load(open(SCAN/'boards.json'))
# Candidate families allowed for preliminary career discovery; deliberately broad but excludes clearly frontline/sales/clinical/engineering roles.
TITLE=re.compile(r'(analyst|research|environment|climate|sustainab|GIS|geospatial|remote sensing|policy|data|market|editor|writer|content|communications|coordinator|associate|scientist|program|project|insight|evaluation|monitoring|impact|reporting|knowledge|planning|economist|marketing|people|human resources|administrative|strategy|compliance|governance|risk|procurement|engagement|public affairs|regulatory|operations|grant|development|education|quality|talent|learning|partnership|research|intelligence)',re.I)
EXCLUDE=re.compile(r'(sales|account executive|business development|recruiter|nurse|nursing|clinical|physician|technician|technologist|installer|customer support|customer service|store|retail|warehouse|driver|cook|server|barista|intern|internship|summer student|sdr|cold call|director|vice president|chief|head of|principal|staff engineer|software engineer|manager|\bsr\.?\b|senior|team lead|legal counsel|field service|mechanic|sales associate|account manager)',re.I)
GEO=re.compile(r'(Toronto|GTA|Greater Toronto|Ontario|Brampton|Oakville|Burlington|Milton|Whitby|Oshawa|Ajax|Pickering|Aurora|Newmarket|Halton|Durham|York|Peel|Canada.{0,30}remote|remote.{0,30}Canada)',re.I)

def clean(s):
 s=s or ''
 for _ in range(6):
  d=html.unescape(s)
  if d==s:break
  s=d
 # convert common block tags before strip
 s=re.sub(r'</(p|li|h[1-6]|div|tr|br)>','\n',s,flags=re.I); s=re.sub(r'<br\s*/?>','\n',s,flags=re.I);s=re.sub(r'<[^>]+>',' ',s)
 return re.sub(r'[ \t\xa0]+',' ',s).strip()
def hashv(s):return hashlib.sha256(s.encode('utf-8')).hexdigest()
def reqid(url):
 m=re.search(r'_([A-Za-z0-9-]+)(?:/apply)?(?:\?|$)',url or '')
 return m.group(1) if m else None
# Latest run raw response mapping for full direct bodies.
rawfiles=list(SCAN.glob('*.json')); workday={}; posted={};
for p in rawfiles:
 try:d=json.load(open(p))
 except:continue
 if isinstance(d,dict) and isinstance(d.get('jobPostingInfo'),dict):
  info=d['jobPostingInfo']; rid=str(info.get('jobReqId') or '')
  if rid:workday[rid]=(d,p)
 if isinstance(d,dict):
  jobs=d.get('jobs')
  if isinstance(jobs,list):
   for j in jobs:
    if isinstance(j,dict):
     u=j.get('absolute_url') or j.get('hostedUrl') or j.get('url')
     if u and (j.get('description') or j.get('content') or j.get('jobDescription')):posted[u]=(j,p)
# Main scanner candidate rows
candidates=[]
for b in BOARDS:
 for j in b.get('jobs',[]):
  title=(j.get('title') or '').strip();loc=(j.get('location') or '').strip();url=j.get('url')
  if not url or not title or not GEO.search(loc) or not TITLE.search(title) or EXCLUDE.search(title):continue
  provider=b['provider']; rawobj=None;rawpath=None;body='';capture=''; depth=''
  if provider=='workday':
   rid=reqid(url)
   item=workday.get(rid)
   if item:
    rawobj,rawpath=item;info=rawobj['jobPostingInfo'];body=info.get('jobDescription') or '';capture='workday_job_detail_response'; depth='complete_employer_API_advert'
  if not body and url in posted:
   rawobj,rawpath=posted[url];body=rawobj.get('description') or rawobj.get('content') or rawobj.get('jobDescription') or '';capture='provider_board_job_payload';depth='complete_employer_API_advert'
  if not body:body=j.get('description') or '';capture='normalized_board_capture';depth='source_description_needs_completeness_check'
  bodyplain=clean(body)
  if provider=='lever' and rawobj and rawobj.get('lists'):
   parts=[rawobj.get('descriptionPlain') or rawobj.get('description') or '',rawobj.get('openingPlain') or rawobj.get('opening') or '']
   for z in rawobj.get('lists') or []:
    if z.get('text'):parts.append(z['text'])
    if z.get('content'):parts.append(z['content'])
   parts.append(rawobj.get('additionalPlain') or rawobj.get('additional') or '')
   body='\n\n'.join(parts);bodyplain=clean(body);depth='complete_employer_API_advert'
  # Keep listing-only candidates for direct public-ad retrieval; do not count them complete until source text is recovered.
  if len(bodyplain)==4000 or (not re.search(r'(qualif|requirement|experience|education|what you.ll bring|who you are|must have|preferred)',bodyplain,re.I)):depth='source_description_needs_completeness_check'
  if provider=='smartrecruiters':depth='detail_fetch_needed'
  if provider=='workday' and not rawobj:depth='detail_fetch_needed'
  # Explicit exclude contingent/student/part-time from text; keep term/employee status unresolved for later extraction when missing.
  if re.search(r'\b(internship|intern\s+position|part[- ]time|seasonal|volunteer)\b',bodyplain,re.I):continue
  candidates.append({'provider':provider,'board':b['board']['name'],'dashboardSource':'current_2026-10-18_scan','capturedAt':b.get('checked_at'),'title':title,'employer':j.get('company') or b['board']['name'],'location':loc,'url':url,'sourceRequisitionId':j.get('requisitionId') or reqid(url) or (rawobj or {}).get('id'),'sourceCaptureType':capture,'captureDepth':depth,'fullText':bodyplain,'bodyChars':len(bodyplain),'bodySha256':hashv(bodyplain),'sourceResponsePath':str(rawpath) if rawpath else str(SCAN/'boards.json'),'sourceRawRecord':rawobj,'sourceRawFileSha256':hashlib.sha256(rawpath.read_bytes()).hexdigest() if rawpath else None,'statusEvidence':'listing-current-in-public-feed','salary':j.get('salary'),'postedAt':j.get('postedAt')})
# Previously fetched wider 281 feeds; retained as known prior-source candidates, not claimed newly fetched now.
for fp in glob.glob('work/search-oct18/expanded-boards/*.json'):
 try:d=json.load(open(fp))
 except:continue
 for j in d.get('jobs',[]):
  title=(j.get('title') or '').strip();loc=(j.get('location') or '').strip();url=j.get('url')
  if not url or not title or not GEO.search(loc) or not TITLE.search(title) or EXCLUDE.search(title):continue
  rawobj=None;parts=[]
  if d['provider']=='lever':
   rawobj=next((z for r in d.get('requests',[]) for z in (r.get('response') or []) if z.get('hostedUrl')==url),None)
   if rawobj:
    parts=[rawobj.get('descriptionPlain') or '',rawobj.get('openingPlain') or '']
    for z in rawobj.get('lists') or []:parts.extend([z.get('text') or '',z.get('content') or ''])
    parts.append(rawobj.get('additionalPlain') or rawobj.get('additional') or '')
  body='\n\n'.join(x for x in parts if x) if parts else (j.get('description') or '')
  plain=clean(body)
  if (plain and len(plain)<700) or re.search(r'\b(internship|intern\s+position|part[- ]time|seasonal|volunteer)\b',plain,re.I):continue
  depth='complete_employer_API_advert' if len(plain)!=4000 and re.search(r'(qualif|requirement|experience|education|what you.ll bring|who you are|must have|preferred)',plain,re.I) else 'source_description_needs_completeness_check'
  candidates.append({'provider':d['provider'],'board':d['board']['name'],'dashboardSource':'prior_2026-10-18_wider281_board_capture','capturedAt':d.get('checked_at'),'title':title,'employer':j.get('company') or d['board']['name'],'location':loc,'url':url,'sourceRequisitionId':(rawobj or {}).get('id') or reqid(url),'sourceCaptureType':'prior_281_public_board_API_capture','captureDepth':depth,'fullText':plain,'bodyChars':len(plain),'bodySha256':hashv(plain),'sourceResponsePath':fp,'sourceRawRecord':rawobj,'sourceRawFileSha256':hashlib.sha256(Path(fp).read_bytes()).hexdigest(),'statusEvidence':'listing-current-in-public-feed-at-capture','salary':j.get('salary'),'postedAt':j.get('postedAt')})
# Retain candidate index before canonical dashboard dedup; Node identity pass will exclude known IDs.
path=RAW/'candidate-pool.jsonl';path.write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in candidates))
print(json.dumps({'candidatePool':len(candidates),'currentScan':sum(x['dashboardSource']=='current_2026-10-18_scan' for x in candidates),'prior281':sum(x['dashboardSource'].startswith('prior_') for x in candidates),'depths':dict(collections.Counter(x['captureDepth'] for x in candidates)),'boards':len(set(x['board'] for x in candidates))},indent=2))
