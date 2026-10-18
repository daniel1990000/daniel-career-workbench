"""Validate retained review/source bindings and emit the additional ranked lead set."""
import json,re,html,hashlib,datetime,sys,collections
from pathlib import Path
A=Path(__file__).parent;root=A.parents[2]
read=lambda name:json.loads((A/name).read_text());sha=lambda b:hashlib.sha256(b).hexdigest();norm=lambda s:re.sub(r'\s+',' ',html.unescape(s)).casefold().strip()
rows=read('review-inventory.json');parent=read('parent-decisions.json');bulk=read('bulk-preliminary-decisions.json');decisions={**bulk,**parent}
assert len(rows)==len({r['key']for r in rows})==507
assert set(decisions)=={r['id']for r in rows},'Every captured candidate needs an individual disposition'
candidate= json.loads((A.parent/'all-review/reviews.json').read_text())
for path,digest in candidate['candidateSourceHashes'].items():assert sha(Path(path).read_bytes())==digest,('Changed candidate evidence',path)
primary={r['reviewId']:r for r in read('primary-checks/primary-checks.json')['roles']}
primary_manifest=read('primary-checks/source-manifest.json')
import gzip
for c in primary_manifest['captures']:
 b=(A/'primary-checks'/c['file']).read_bytes();assert sha(b)==c['fileSha256'];assert sha(gzip.decompress(b))==c['decodedSha256']
# These are known pools, cross-board aliases or alternative versions; no new-vacancy claim.
exclude={70:'Employer expressly says there is no existing vacancy.',168:'Possible alias of prior saved Stripe market-intelligence lead.',211:'GitLab expression-of-interest pool, not a current vacancy.',242:'GitLab expression-of-interest pool, not a current vacancy.',274:'Source explicitly seeks an experienced Product Analyst in Europe.',279:'Possible alias of the already saved Leadership Connect data-operations lead.',281:'Possible alternate Pairs/Paires Venture Content Analyst version of MJ-R0107.',310:'Employer expressly says there is no existing vacancy.',354:'Possible alias of prior saved Affirm Quantitative Analyst II lead.',483:'Possible alternate Human Data Manager version of MJ-R0450.'}
preferred=[286,506,8,95,100,464,450,123,312,9,107,302,161,127,145,138,143,225,227,244,248,250]
leads=[];ledger=[]
for r in rows:
 d=dict(decisions[r['id']]);n=int(r['id'][4:]);assert sha(r['fullText'].encode())==r['fullTextSha256'],r['id']
 assert all(norm(q)in norm(r['fullText'])for q in d.get('sourceQuotes',[])),('Unbound quote',r['id'])
 for f in ['decision','reason','biggestGap','evidenceMatch','nextAction']:assert d.get(f),(r['id'],f)
 assert d['decision']in ['Consider','Verify first','Deprioritize','Optional','Archive']
 if n in exclude:d.update(include=False,decision='Archive',reason=exclude[n],biggestGap=exclude[n])
 # A retained complete feed body does not prove that a human read every line or that the employer confirms it.
 full=n in [8,9,95,100,499,506]
 d.update(reviewDepth='full_advert'if full else'limited_source',sourceLimit=None if full else'Individual screening of retained duties/qualification passages. Full current employer advert, employee status and Ontario terms need confirmation; a complete provider capture alone does not establish those facts.',sourceSha256=r['fullTextSha256'],sourceRef='authoring/search_october18/more-jobs/review-inventory.json#'+r['id'],sourceCapturedAt=r['capturedAt'],applicationState='unknown; user browser history not supplied',sourceReader=d.get('reviewer','/root'),reviewer='/root',chiefReview='Parent inspected individual screening decisions and evidence/gap anchors. Current employer verification is recorded separately, not inferred from provider metadata.')
 if d['reason'].startswith(r['title']+' calls for '):d['reason']=d['biggestGap']
 if r['id'] in primary:
  d['primaryVerification']=primary[r['id']];d['independentReviewer']='/root/independent_review'
 ledger.append({'id':r['id'],'sourceUrl':r['url'],**d})
 if not d.get('include',True):continue
 assert d.get('sourceQuotes'),('Included lead needs evidence anchor',r['id'])
 priority=preferred.index(n)+1 if n in preferred else 100+n
 d['priority']=priority
 lead=dict(key=r['key'],title=r['title'],employer=r['employer'],location=r['location'],url=r['url'],source=r['source'],provider=r['provider'],checkedAt=r['capturedAt'],history='additional_source_link',historyLabel='Additional source link; all-time vacancy novelty and prior submission are unknown',depth='Complete advert reviewed; employer and candidate holds remain'if full else'Individual source screening; current employer checks remain',unreviewed=False,review=d)
 if r['id'] in primary:
  lead['employerUrl']=primary[r['id']]['primaryRoute']['url'];terms=primary[r['id']]['nativeTerms'];lead['location']=terms.get('location',terms.get('workArrangement',r['location']))
  if n==100:lead['location']='Canada / Ontario; ongoing remote arrangement unconfirmed'
  if n==95:lead['location']='Fully remote; Ontario explicitly accepted'
 leads.append(lead)
order={'Consider':0,'Verify first':1,'Deprioritize':2,'Optional':3,'Archive':4};leads.sort(key=lambda r:(order[r['review']['decision']],r['review']['priority']))
summary=dict(addedLeads=len(leads),capturedCandidates=len(rows),excludedCandidates=len(rows)-len(leads),fullAdvertReviewed=sum(r['review']['reviewDepth']=='full_advert'for r in leads),sourceLimited=sum(r['review']['reviewDepth']!='full_advert'for r in leads),byDecision=dict(collections.Counter(r['review']['decision']for r in leads)),sources=dict(collections.Counter(r['provider']for r in leads)),newApplicationsSubmitted=0,limits='Additional ranked source links, not hundreds of confirmed qualified vacancies or unique hiring seats. Feed country/full-time labels can conflict with employer adverts. Source-limited and specialist stretch roles stay held; blocked sources were not bypassed. No applications or employer messages sent.')
output=dict(schema=1,summary=summary,candidateSourceHashes=candidate['candidateSourceHashes'],leads=leads)
for name,obj in [('reviewed-leads.json',output),('all-candidate-decisions.json',{'schema':1,'records':ledger,'summary':summary})]:
 s=json.dumps(obj,ensure_ascii=False,indent=2)+'\n';p=A/name
 if '--check'in sys.argv:assert p.read_text()==s,('Stale compiled output',name)
 else:p.write_text(s)
print(json.dumps(summary,indent=2))
