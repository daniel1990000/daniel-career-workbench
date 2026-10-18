"""Normalize retained public feed originals for parent review; makes no fit decisions."""
import json,gzip,hashlib,re,datetime,importlib.util
from pathlib import Path
A=Path(__file__).parent;sp=importlib.util.spec_from_file_location('targeted',A/'targeted-fetch.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
keep=re.compile(r'data|information|analyst|analytics|reporting|intelligence|research|policy|environment|climate|sustain|\bgis\b|geospatial|editor|writ|content|insight|knowledge|survey|evaluation|program.*coordinator|project coordinator|communications|publishing',re.I)
exclude=re.compile(r'software|engineer|scientist|physician|nurs|therapist|accountant|underwrit|(?:financial|investment|credit|tax|mortgage|fraud|treasury|payroll|actuari).*(?:analyst|specialist)|(?:analyst|specialist).*(?:financial|investment|credit|tax|mortgage|fraud|treasury|payroll|actuari)|security|cyber|threat intelligence|network|sales development|business development|customer service|customer support|call cent|recruiter|talent acquisition|technician|technologist|art director|video editor|lawyer',re.I)
requests={}
for manifest in A.glob('remote-*-request-manifest.json'):
 for r in json.loads(manifest.read_text()).get('requests',[]):requests[r['rawPath']]=r
jobs={}
for directory in ['remote-feeds','remote-global-feeds','remote-extra-feeds','remote-entry-feeds','remote-deeper-feeds','remote-final-feeds']:
 for p in sorted(Path('work/more-jobs-o18',directory).glob('*.json.gz')):
  raw=gzip.decompress(p.read_bytes());payload=json.loads(raw);at=requests.get(str(p),{}).get('capturedAt')or datetime.datetime.fromtimestamp(p.stat().st_mtime,datetime.timezone.utc).isoformat()
  for row in payload.get('jobs',[]):
   if not keep.search(row['title'])or exclude.search(row['title']):continue
   if row.get('employmentType')!='Full Time':continue
   countries=row.get('locationRestrictions')or[];zones=row.get('timezoneRestrictions')or[]
   if countries and 'Canada'not in countries or zones and -5 not in zones:continue
   if row.get('expiryDate',10**12)<datetime.datetime.now(datetime.timezone.utc).timestamp():continue
   if row['guid']in jobs:continue
   text=m.clean(row['description']);jobs[row['guid']]={'title':row['title'],'employer':row['companyName'],'url':row['guid'],'provider':'Himalayas','location':'Canada remote (feed); Ontario terms unverified'if countries else'Worldwide remote (feed); Ontario terms unverified','source':'Himalayas public remote-jobs feed','sourceKind':'third_party_full_advert','fullText':text,'fullTextSha256':hashlib.sha256(text.encode()).hexdigest(),'captureDepth':'complete_feed_advert','capturedAt':at,'rawSourcePath':str(p),'rawSourceSha256':hashlib.sha256(raw).hexdigest(),'originalFeedRecord':row,'terms':row['employmentType'],'scopeFlags':{'independentContractorMention':bool(re.search('independent contractor|freelance|1099|self-employed|contractor position',text,re.I)),'possibleUSOnly':bool(re.search(r'(?:must|only|exclusively).{0,80}(?:located|based|resident|reside).{0,50}(?:United States|U\.S\.|USA)',text,re.I)),'OntarioExclusionMention':bool(re.search(r'(?:exclud|except|not available|not open).{0,70}Ontario',text,re.I))},'applicationState':'Unknown; source checkout cannot inspect user browser outcomes.'}
(A/'remote-normalized-candidates.json').write_text(json.dumps(list(jobs.values()),ensure_ascii=False,indent=2)+'\n');print(json.dumps({'normalized':len(jobs),'withContractorFlag':sum(x['scopeFlags']['independentContractorMention']for x in jobs.values()),'canadaExplicit':sum(bool(x['originalFeedRecord']['locationRestrictions'])for x in jobs.values())},indent=2))
