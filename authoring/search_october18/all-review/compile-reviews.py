"""Bind individually adjudicated decisions to the conserved 679-source universe."""
import json,re,datetime,hashlib,html,collections
from pathlib import Path
A=Path(__file__).parent
def norm(s):return re.sub(r'\s+',' ',html.unescape(s)).strip()
corpus={r['index']:r for r in map(json.loads,(A/'corpus.ndjson').read_text().splitlines())}
main=json.loads((A/'main-decisions.json').read_text())
expanded={str(r['index']):r for r in json.loads((A/'expanded-review-decisions.json').read_text())}
overrides=json.loads((A/'expanded-overrides.json').read_text()) if (A/'expanded-overrides.json').exists() else {}
for k,fields in overrides.items():expanded[k]={**expanded[k],**fields}
decisions={**expanded,**main};failures=[];records=[];now=datetime.datetime.now(datetime.timezone.utc).isoformat()
for i,c in corpus.items():
 d=decisions.get(str(i))
 if not d:failures.append({'index':i,'error':'missing decision'});continue
 body=norm(c['fullText']);quotes=[]
 for anchor in d.get('quoteAnchors',d.get('sourceQuotes',[])):
  key=norm(anchor);at=body.casefold().find(key.casefold())
  if at<0:failures.append({'index':i,'error':'quote absent','anchor':anchor});continue
  if 'quoteAnchors' in d:
   lines=[norm(x) for x in c['fullText'].splitlines() if norm(x)]
   line=next((s for s in lines if key.casefold() in s.casefold()),None)
   quote=line if line and len(line)<=650 else body[max(0,at-50):min(len(body),at+max(len(key),220))]
  else:quote=body[at:at+len(key)]
  quotes.append(quote)
 limited=(d.get('reviewDepthOverride')=='limited_source' or d.get('reviewDepth')=='limited_source' or not body or len(body)<500 or 'incomplete' in c.get('captureDepth','') or d.get('sourceLimit'))
 limit=d.get('sourceLimit') or (d.get('biggestGap') if limited else None)
 if d['decision'] not in ['Consider','Verify first','Deprioritize','Optional','Archive']:failures.append({'index':i,'error':'invalid decision'})
 if not quotes and not limited:failures.append({'index':i,'error':'full-advert judgment has no exact source quotation'})
 if d['decision']=='Consider' and limited:failures.append({'index':i,'error':'source-limited record cannot be considered'})
 fields=['confirmedAliasOf','additionalEvidence','decision','reason','biggestGap','evidenceMatch','candidateEvidenceIds','nextAction']
 r={k:d.get(k) for k in fields};r.update(index=i,identity=c['identity'],reviewedAt=now,reviewer='/root',sourceReader='/root' if str(i) in main else '/root/expanded_discovery',chiefReview='Each decision and quoted gate inspected and adjudicated by /root.',reviewDepth='limited_source' if limited else 'full_advert',sourceLimit=limit,sourceQuotes=quotes,sourceSha256=hashlib.sha256(c['fullText'].encode()).hexdigest() if body else None,sourceRef=c.get('sourceRef'),sourceCapturedAt=c.get('retrievedAt') or c.get('checkedAt'),applicationState='unknown; no browser history supplied')
 # Public structured metadata supplies names/locations only; never qualification facts.
 rawPath=Path('work/all-review-o18/retrieval/govjobsgta')/f'{i:04}.json'
 if rawPath.exists():
  raw=json.loads(rawPath.read_text());r['primaryUrl']=raw.get('originalEmployerUrl')
  for block in re.findall(r'<script[^>]*type=[\"\']application/ld\+json[\"\'][^>]*>(.*?)</script>',raw.get('rawResponse',''),re.S|re.I):
   try:meta=json.loads(html.unescape(block))
   except Exception:continue
   for item in meta if isinstance(meta,list)else [meta]:
    if not isinstance(item,dict)or item.get('@type')!='JobPosting':continue
    org=item.get('hiringOrganization',{});r['resolvedEmployer']=org.get('name') if isinstance(org,dict)else None
    locations=item.get('jobLocation',[]);locations=locations if isinstance(locations,list)else [locations]
    names=[]
    for loc in locations:
     address=loc.get('address',{})if isinstance(loc,dict)else {}
     if isinstance(address,dict):names.append(', '.join(str(address.get(k))for k in ['addressLocality','addressRegion','addressCountry']if address.get(k)))
    if any(names):r['resolvedLocation']='; '.join(names)
 records.append(r)
if len(decisions)!=679:failures.append({'error':'decision count','count':len(decisions)})
if failures:
 (A/'compilation-errors.json').write_text(json.dumps(failures,indent=2)+'\n');print(json.dumps({'errors':len(failures),'details':failures[:30]},indent=2));raise SystemExit(1)
# Effort priority is subjective, with gates separate from application status.
priority={674:1,209:2,433:3,409:4,296:5,423:6,655:7,250:8,602:9,18:10,14:11,15:12,371:13,89:14,486:15,84:16,424:17,466:18,30:19,193:20,590:21,675:22,68:23,504:24,156:25}
groups={'Consider':0,'Verify first':1,'Deprioritize':2,'Optional':3,'Archive':4}
ordered=sorted(records,key=lambda r:(groups[r['decision']],priority.get(r['index'],1000+r['index'])))
for n,r in enumerate(ordered,1):r['priority']=n
summary={'reviewed':len(records),'fullAdvertReviewed':sum(r['reviewDepth']=='full_advert' for r in records),'sourceLimited':sum(r['reviewDepth']=='limited_source' for r in records),'byDecision':dict(collections.Counter(r['decision'] for r in records)),'newApplicationsSubmitted':0,'limits':'Review of saved sources, not employer acceptance, verified CEC eligibility or actual user application history.'}
out={'schema':1,'reviewedAt':now,'sourceUniverse':'Exactly 679 saved dashboard lead URLs; these are not 679 unique vacancies.','candidateSources':['authoring/current_preferences.md','authoring/Daniel_Spurr_Project_Instructions_v15.md','authoring/candidate-evidence/outlook-confirmation-20261017.json'],'candidateSourceHashes':{p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in ['authoring/current_preferences.md','authoring/Daniel_Spurr_Project_Instructions_v15.md','authoring/candidate-evidence/outlook-confirmation-20261017.json']},'summary':summary,'records':records}
(A/'reviews.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print(json.dumps(summary,indent=2))
