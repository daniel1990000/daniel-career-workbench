"""Retain source originals and assemble the dated parent review."""
from pathlib import Path
import json,hashlib,shutil
ROOT=Path(__file__).resolve().parents[2];A=Path(__file__).parent;BASE=ROOT.parent
def read(p):return json.loads(Path(p).read_text())
def write(p,d):Path(p).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
for name in ['research','drafts']:
    shutil.copytree(BASE/name,A/name,dirs_exist_ok=True)
for name in ['backlog-audit.json','discovery-backlog-audit.json','existing-jobs.json','missing-documents.json','viable-leads.json','live-synced-records.json']:
    shutil.copy2(BASE/name,A/name)
roles=read(A/'content.json')['roles']
source_map={}
for r in roles:
    for original in r['source_paths']:
        p=Path(original)
        if not p.is_absolute():p=BASE/p
        if p.is_relative_to(ROOT):dest=p
        else:dest=A/p.relative_to(BASE)
        assert dest.is_file(),str(dest)
        source_map[original]={'reference':str(dest.relative_to(ROOT)),'sha256':sha(dest),'bytes':dest.stat().st_size}
write(A/'source-map.json',source_map)
# Priority components: evidence /60, current career lane /25, practical terms /15.
cfg={
'O22-HRAI':([42,25,8],'Verify first','Environmental stewardship','Mississauga, near Pearson','C$50,000–55,000; offer must exceed C$50,000','Hybrid: four office days, Friday remote','Dedicated program administration, commute and salary above the strict floor need confirmation. Possible repost of a historically closed listing.','drafts/sustainability-sources/hrai.txt','complete_board',None),
'O22-EPIC':([33,25,13],'Verify first','Sustainability & ESG','Downtown Toronto','C$65,000–75,000','In person; employment hours/terms require final confirmation','Power BI, ESG frameworks and green-building certification knowledge remain material gaps.','research/epic-current.pdf','complete_primary',None),
'O22-ENERGY-ADVANTAGE':([35,25,4],'Verify first','Sustainability & energy','Location/remote eligibility not stated','Not advertised','Employment terms not stated in current careers advert','Confirm Canadian/Ontario work location, employee hours and pay. Sustainability/energy experience and reporting-framework requirements remain open.','drafts/sustainability-sources/energyadvantage.txt','complete_primary',None),
'O22-CANADAPOST':([20,25,7],'Deprioritize','ESG investing','Toronto','Not advertised','Permanent, full-time, English essential','Advert says no previous work experience but also calls for prior carbon-accounting/GRESB experience. Core investment/carbon requirements and pay are unresolved; reference packet only.','research/canadapost-esg.txt','complete_primary','2026-10-27'),
'O22-AVISO':([30,25,12],'Verify first','Responsible investment research','Toronto','C$65,000–75,000','Temporary six-month employee contract','Three years of research experience, company ESG evaluation and finance knowledge need substantiation; academic work is not automatically professional tenure.','research/aviso-official.json','complete_primary',None),
'O22-UTH':([37,25,5],'Verify first','Climate communications','Toronto','Not advertised','Full-time, six-month contract; in person','Two years of relevant communications, event delivery, design/email tools and pay need confirmation. WordPress client work is supported.','research/raw/uth-climatehealth.txt','complete_primary',None),
'O22-PINA':([34,24,12],'Verify first','Policy project support','Toronto','C$65,000–75,000','Full-time, one-year contract','Three years of formal project/event coordination and university administration are not established.','research/raw/pina.raw','complete_primary','2026-10-30'),
'O22-CKO':([43,24,5],'Verify first','Policy & regulatory research','Toronto','Not advertised','Permanent full-time; work pattern needs confirmation','Pay and employer form remain unverified. Health-regulatory experience is an asset; the advert body gives no hard years minimum. Submit a combined cover letter and résumé when applying.','research/raw/fresh4-nonprofit.json','complete_board',None),
'backlog-wch-823':([45,23,13],'Consider','Research support','Toronto','C$31.01–38.12/hour','Temporary full-time, up to one year; exact weekly hours not stated','Related-degree interpretation, health-sector/permit conditions, hours and final questionnaire remain checks. No clinical employment or REB administration is claimed.','research/backlog/fetch1-01.md','complete_primary','2026-10-23'),
'backlog-advanis-analyst':([44,23,10],'Verify first','Market & social research','Ontario work-from-home option requires screening confirmation','C$52,000–63,000 in current careers-linked PDF','Current careers PDF offers employee choice of home working; exact full-time hours not stated','Visualization/software depth, full-time hours and later screening remain unverified. An inspection created an anonymous survey session without candidate details or submission.','research/backlog-core/advanis-current.txt','complete_primary',None),
'O22-CTC':([47,19,11],'Consider','Business analysis','Toronto','Typical C$53,000–70,000; broader band to C$88,000','Existing vacancy; full-time hours, term and work arrangement need confirmation','Concrete PivotTables/VLOOKUP supports intermediate Excel. Forecasting experience is an asset. Confirm employee terms and the actual screening questions.','research/backlog/fetch2-04.md','complete_primary',None),
'O22-MANULIFE':([31,18,10],'Verify first','Technical client operations','Toronto among advertised locations','C$52,650–87,750 is Montreal reference; Toronto range unconfirmed','Full-time hybrid','Technical-role equivalency, Toronto pay and language-screening mismatch remain unresolved. Do not claim benefits-system or large-file manipulation experience.','research/backlog/fetch2-08.md','complete_primary','2026-10-26'),
'O22-POSTMEDIA':([34,21,10],'Verify first','Editorial','Virtual / London, Ontario; Toronto remote permission unconfirmed','C$1,514.94/week union starting rate','Permanent full-time; starts 11 a.m. or 1 p.m.; occasional weekends','Newsroom leadership, London audience knowledge, libel/defamation standards and Toronto remote eligibility are gaps. Advert permits demonstrated ability to learn.','research/discovery-backlog/postmedia-primary-20261022.txt','complete_primary',None),
'O22-UHN-ABODE':([38,22,13],'Verify first','Research support','Toronto','C$28.18–35.23/hour; 37.5 hours/week','Temporary full-time, approximately 18 months','Health-related diploma/equivalent and three to six months related experience need interpretation. GCP knowledge and patient-facing work-permit conditions require confirmation. Clinical experience, REDCap and EPIC are preferred/assets, not claimed.','research/fresh-secondary-evidence/130-current.txt','complete_primary','2026-11-04')
}
records=[]
for r in roles:
    components,decision,lane,location,pay,terms,gap,source,depth,deadline=cfg[r['id']]
    refs=[v['reference'] for k,v in source_map.items() if k in r['source_paths']]
    records.append({'id':r['id'],'uid':r['uid'],'employer':r['employer'],'title':r['title'],'requisition':r.get('requisition'),'url':r['url'],'components':dict(zip(['Evidence fit / 60','Career fit / 25','Practical fit / 15'],components)),'score':sum(components),'decision':decision,'lane':lane,'location':location,'pay':pay,'terms':terms,'biggestGap':gap,'reason':r['summary'],'source':'authoring/search_october22/'+source,'sourceDepth':depth,'evidence':refs,'required':' '.join(x['requirement'] for x in r['requirements_map']),'requirementsMap':r['requirements_map'],'deadlineDay':deadline,'deadlineTimeNote':'23:59 stated; timezone not stated in current source' if r['id']=='backlog-wch-823' else None,'history':r.get('history_note','Existing tracked identity; preserve actual application history.' if r['uid'] in {x['uid'] for x in read(A/'existing-jobs.json')} else 'No exact tracked identity; possible cross-board aliases and prior owner applications require reconciliation.'),'relatedHistoricalUID':r.get('related_historical_uid'),'nextAction':'Review the completed packet and resolve the specific requirements/terms before using the employer application route.','documentState':'Independent factual and every-page visual review passed; no application submitted.'})
fresh=[]
for name in ['environment','sustainability','climate','esg','policy','research_nonprofit']:
    for r in read(A/'research'/(name+'.json')):fresh.append({**r,'searchLane':name,'sourceRecord':'authoring/search_october22/research/'+name+'.json'})
scan=read(ROOT/'dist/career-ops-report.json')
review={'schema':1,'checkedAt':scan['meta']['checked_at'],'scope':'Current and viable roles; archived and blocked roles accounted for separately. Toronto/GTA or Ontario-compatible remote, full-time employee, annual base above C$50,000. Environmental, sustainability, climate, ESG and policy first.','candidateProfile':'2026-10-19.1','method':'Subjective application priority: evidence fit /60, current career-lane fit /25, practical fit /15. Scores do not clear requirements and are not hiring probabilities.','records':records,'freshSearchRecords':fresh,'scanner':scan['meta'],'limits':['Posting occurrences are discovery counts, not distinct eligible jobs.','Employer application outcomes and historical browser records are preserved. The seven synced records are only the available owner-server snapshot.','Prepared documents do not clear qualification, pay, location, employment or application-form holds.','No employer messages or completed applications were sent. Advanis inspection created an anonymous session without candidate details; retained deviation is in the evidence audit.']}
write(A/'review.json',review)
print(json.dumps({'packets':len(records),'freshSearchRecords':len(fresh),'sourceReferences':len(source_map),'scan':scan['meta']['postings']}))
