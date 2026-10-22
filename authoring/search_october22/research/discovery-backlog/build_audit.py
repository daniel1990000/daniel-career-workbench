import json, pathlib, hashlib, re, datetime, collections

P = pathlib.Path('/workspace/career-search-2026-10-22')
S = P / 'site'
D = P / 'research/discovery-backlog'
leads = json.loads((P/'viable-leads.json').read_text())
jobs = {j['uid']:j for j in json.loads((P/'existing-jobs.json').read_text())}
checked = datetime.datetime.now(datetime.timezone.utc).isoformat()

# Same titles with different requisitions remain separate. Matches without an
# advertised requisition use the recorded employer/title/location and duties.
matches = {
0:('d1397f630959ac4d5296','exact employer ATS URL and requisition'),
1:('8507402f6e3016f9be79','exact Workday URL and requisition R1132954'),
2:('7ccc437b8e5c291eab50','exact CharityVillage vacancy URL'),
3:('1ac9fdec332bd3c1364f','exact Rippling vacancy UUID'),
4:('6fe26d0ebb7f5b5695ff','same employer, exact title, Toronto home-office duties; no advertised requisition in either record'),
6:('9e2a2c3d74b1fb9d5ddd','exact Lever vacancy UUID'),
8:('2d3a6f4ba905bec5e0fb','exact Ashby vacancy UUID'),
10:('d5936f0275bebd9a6550','GovJobs source resolves to employer requisition 744000154688959'),
15:('8ecad8c91db26b95c095','GovJobs source resolves to employer requisition 744000155833486'),
22:('941d7fd5ffc95f74d44d','same employer, exact title and people-intelligence research duties; no competing requisition established'),
28:('365154fefd515d585663','same employer/title, Markham location and digital-content duties; older LinkedIn record lacks employer requisition'),
30:('1bbfe1abfcff30cd7f66','same employer, PMIS coordinator title and distinctive document/workflow duties; prepared employer record requisition 1007705'),
39:('8d045c2010ce5c14e550','same employer, title and Toronto sales/content coordination duties; older Indeed record lacks employer requisition'),
43:('2d7c34758cddf466f3c5','exact CharityVillage vacancy URL'),
53:('f2354c68a14a069f5358','exact GovJobs source URL; core drafting agent owns current verification'),
57:('f6a232c2ec20cfdc8eda','same WIHV Research Assistant II role, Dayforce3826/requisition823; core drafting agent owns current verification'),
72:('0b67e9881f45c1e094da','exact CharityVillage URL and employer job ID2026-124'),
}

status = {i:'source_unresolved' for i in range(99)}
for i in matches:
    if i not in (53,57): status[i] = 'existing_pair'
status[2] = 'applied'
for i in [5,19,59,62,66]: status[i]='closed'
for i in [7,9,12,14,17,18,21,23,24,26,31,33,35,37,38,47,48,49,50,51,55,56,58,60,63,64,65,67,68,69,70,74,75,76,77,78,79,80,81,82,83,84,85,87,88,89,90,91,92,93,96,98]: status[i]='blocked'
status[27] = 'current_viable_needs_pair'

notes = {
0:'Exact employer requisition already has both files. Preserve the separate user-completed same-title LinkedIn record; do not infer a new application from a fresh advert check.',
1:'Existing reviewed pair covers this exact buying requisition. Advanced Office breadth and real media-buying workflow remain private checks.',
2:'Exact vacancy already has a pair. Parent verified the October18 email submission and a new October21 acknowledgement; preserve submission history.',
3:'Exact vacancy already has a pair. Parent records a prior attempt with receipt unresolved; do not resend or mark submitted from preparation.',
4:'The tracked Toronto entry-level Market Research Associate packet covers the same role and duties. No new requisition ID is established by the Himalayas alias; retain original source links.',
5:'Retained advert gives October19,2026 deadline. It has passed as of October22 and no extension has been established. Direct advocacy/program leadership also remains unsupported.',
6:'Existing pair matches the exact Lever posting. A new source capture does not create an unprepared vacancy.',
7:'Current employer advert still requires at least one year of BOTH quantitative and qualitative research. Recorded academic methods and paid content review do not establish that duration. Intermediate/advanced Office breadth and employee terms also remain unresolved.',
8:'Existing pair matches the exact Ashby posting. Related one-year marketing/support duration remains a private gap because client-project dates are unrecorded.',
9:'Current primary advert confirms permanent full-time, Canada and Ontario(remote) metadata, and bilingualism is non-imperative. Required masters in social sciences/humanities and1–3years research-administrative work remain unresolved; no blanket French block.',
10:'GovJobs source resolves to744000154688959, the prepared PMCF/UHN packet. One year hands-on marketing and eight-month contract continuity remain private conditions.',
11:'Current original JazzHR advert is live, full-time EST and closely matches paid review. It omits salary and Canada/Ontario employment eligibility. Full-time wording does not establish an Ontario employee contract.',
12:'Current Klick advert requires a university degree in life sciences plus1+year editing scientific information. Acceptance of the climate MSc and exact editing evidence remains unconfirmed; medical-regulatory experience is desired rather than an invented mandatory gate.',
13:'Current micro1 primary advert is live/full-time remote but lists recent graduates in specified technical/operations/economics/finance or related fields. Related-degree/new-grad acceptance, Canada employee terms and pay remain unresolved; employer explicitly says employment terms vary by region.',
14:'Current UHN traumatic-brain-injury advert requires a health-related degree/equivalent and one year related research. Neither employer field-equivalence nor documented related duration is established. Same-title tracked UHN records have DIFFERENT requisitions and are not aliases by title alone.',
15:'GovJobs primaryUrl contains744000155833486, matching the prepared Emergency Medicine pair. Preserve degree-equivalence, ED shift and clinical-work conditions.',
16:'Primary Lever advert is live, Toronto-eligible remote and full-time limited term, despite an expired local-board copy. A relevant degree can replace1–3years; clinical-research knowledge remains required. Salary range42–70k does not guarantee an offer above50k; fit and terms remain unresolved.',
17:'Current UHN palliative-care study-assistant advert requires health-related education/equivalent,3–6months related research and EPIC/EMR experience. No EMR work is established. Older same-title LinkedIn packet lacks a requisition and is only a possible alias.',
18:'Current original Workday advert is live in Mississauga with50–60k base range. It requires high computer proficiency in SAP/Excel/PowerPoint; SAP and order-management work remain unsupported. Supply-chain experience is preferred, not mandatory.',
19:'Fresh employer source explicitly states this Project Coordinator requisition has expired. Preserve the retained60–70k, Pickering graduate-role advert as history.',
20:'Retained venture-capital writing advert is relevant to editorial research, but venture-specific samples, original current vacancy, Ontario hiring and full-time employee terms remain unresolved.',
21:'Retained employer advert requires a valid unrestricted driving licence. Daniel has no full licence; do not spend document effort on this fieldwork vacancy.',
22:'An existing analyst pair covers the same people-intelligence duties. Retained feed mentions the Quebec Canadian entity; employer location eligibility remains a separate check rather than an inferred Ontario clearance.',
23:'Separate AECOM requisition from lead21, with the same mandatory unrestricted driving licence. No full licence is established.',
24:'Current primary BambooHR764 is Jersey City(remote) and requires ability to work for any U.S. employer without present or future sponsorship. The Canada-remote aggregator label is incorrect for this requisition; Canadian work authorization does not clear this gate.',
25:'Retained full Workday advert describes a Markham hybrid12-month IT infrastructure coordination contract; current fetch returns a generic careers page. Salary, live vacancy and relevant IT/PMO coordination/reconciliation evidence remain unresolved.',
26:'Current Workday advert is live and asks for experience supporting technology implementations, testing/process improvement, and knowledge of CRM platforms. Client websites and AI-assisted projects do not establish enterprise CRM/UAT delivery; Salesforce and French are preferences where stated.',
27:'Parent selected a conditional editorial-stretch packet after full current employer review. Permanent full-time, Virtual/LondonOntario(remote),1514.94weekly. Employer allows demonstrated ability to learn instead of prior daily-journalism experience. Newsroom leadership, local audience knowledge, libel/defamation standards and Toronto remote practicality remain explicit gaps; this is not cleared for submission.',
28:'Existing user-completed Quadient Content Specialist pair covers the same Markham digital-copy duties. Preserve the original completion outcome and do not submit again on a title-matched source alone.',
29:'Current Workday URL says the page does not exist. Retained advert requires at least two years related work, unestablished by dated candidate evidence. Treat as unavailable/source unresolved rather than claiming employer-confirmed closure.',
30:'An existing Stantec1007705 packet covers this PMIS/document-workflow role. Feed contains duties only; preserve the existing employer source and the one-to-two-year PMIS gap.',
31:'Retained primary advert requires1+year hands-on Meta Ads Manager and campaign execution. Candidate PPC/CPA projects do not establish platform or duration.',
32:'Retained energy/infrastructure communications duties are aligned, but current original advert, required industry/stakeholder experience, Ontario hiring, salary and employee terms remain unverified.',
33:'Retained original advert requires2–4years hands-on paid media with Meta Ads Manager and Google Ads. Those platform/duration facts are not established.',
34:'Retained WordPress work aligns with client sites, but worldwide feed coverage does not establish Ontario employment, salary, full-time employee terms or a current original vacancy.',
35:'Current AppDirect original advert is live. Partnership-space experience and practical integration/API/HTTP knowledge remain unverified; generic client websites do not establish those requirements. No fixed minimum years is invented.',
36:'Retained0–2year content role is a possible entry route. Worldwide feed coverage leaves current employer source, Ontario employment, salary and employee terms unresolved.',
37:'Retained employer advert requires working SQL and commission calculations. Candidate has confirmed Excel, but no working SQL or compensation-plan experience.',
38:'Retained employer advert asks for workforce-management/business-analysis implementation, workflow mapping and testing. Those duties are unsupported; current employer fetch supplies only title/chrome and does not establish closure. UKG itself remains an asset.',
39:'Existing Toronto Sales&Content Coordinator pair covers the same duties. The old Indeed source has no requisition; preserve source identities and confirm before reusing for any materially different advert.',
40:'Current Workday URL says the page does not exist. Banking/payments experience and commercial-risk knowledge remain unresolved; source failure alone does not prove employer closure.',
41:'Current Greenhouse5255577007 is live; existing prepared/interview record uses5184178007. Same employer/title is not sufficient to collapse the requisitions. Current advert says1–3years charitable/CSR experience is an ASSET. Preserve prior application/interview and resolve repost/alias identity before new effort.',
42:'Current original advert is live,50–60k, header RemoteCanada but body requires two local-office days and possible evenings/weekends. Local office, Ontario hybrid practicality, relevant content-work duration and product/revenue scope remain unresolved.',
43:'Exact CharityVillage vacancy already has a packet. Preserve CRM pipeline/campaign-evidence conditions.',
44:'Full compensation-analyst advert has not been recovered; compensation methods, software, required experience, actual employee terms and salary remain unverified.',
45:'Current Workday URL says the page does not exist. Retained role also requires applicable team/jurisdiction licensing, with the precise licence unresolved. No employer-confirmed closure inferred.',
46:'Fresh CharityVillage URL returns404. The retained1514-character copy lacks usable qualifications. Source unavailable, not proof of a live vacancy or employer-confirmed closure.',
47:'Frontline call-centre technical support falls outside the requested career lanes. Full advert unavailable; no invented qualification rejection.',
48:'Bookkeeping/payroll is a specialist accounting lane without candidate evidence. The retained807-character capture omits full requirements; do not claim a particular credential is mandatory without the advert.',
49:'Current WorkdayR1133388 title is Bilingual(ENG/FR)HumanResourcesCoordinator and explicitly requires professional working written French. Beginner French does not meet that requirement. Workday is an asset, not the blocker.',
50:'Optometric frontline support is outside the current career scope, with no supported optometric experience. Full requirements remain unavailable.',
51:'Fresh original CAMH1758 requires at least3years professional health communications and independently executing knowledge-mobilization projects. Candidate education/writing does not establish those duties or duration.',
52:'Region of Durham primary route remains a generic/login-gated HRMS source. Full duties, qualifications and current terms cannot be inferred from the title.',
53:'Exact tracked record belongs to draft_backlog_core. Preserve that agent final source/packet disposition rather than create a second packet. The retained advert leaves two years relevant records work and admissions knowledge unresolved.',
54:'Region of Durham primary route remains generic/login-gated. Full procurement qualifications, current vacancy and terms are unavailable.',
55:'Fresh original CAMH2015 requires psychology/neuroscience degree,1year youth/family mental-health clinical or research work, neuropsychological assessments, diagnostic interviewing and informed-consent experience. Candidate record does not establish those requirements.',
56:'Fresh original CAMH2009 requires1year child/youth clinical research and strong Access/Office skills. General academic interviews and source review do not establish clinical duration. REDCap is an asset.',
57:'Exact tracked WIHV record belongs to draft_backlog_core. Preserve that agent current employer check and final packet disposition; no duplicate draft in this audit.',
58:'Fresh original CAMH1914 requires health masters plus2years relevant experience, clinical protocol knowledge, direct participant work and developing/administering REDCap tools. These requirements remain unmet in recorded evidence.',
59:'Fresh IESO employer page explicitly states the posting is no longer active. Preserve senior-nuclear source history.',
60:'Fresh Brampton employer advert requires at least4years purchasing experience plus CPPB or SCMP certification. Neither appears in the candidate evidence.',
61:'Region of Durham primary route does not expose a full advert. Licence, survey qualifications and current terms remain unknown; do not invent them from the technician title.',
62:'Fresh original SmartRecruiters advert explicitly states the job has expired. Preserve retained60–70k Toronto communications/sales-support description as history.',
63:'Truck-mechanic apprenticeship is outside the environmental/research/project/editorial career scope; exact entry requirements remain unavailable.',
64:'Retained1–3year experienced-consultant route centres on industrial implementation, coaching and extensive client travel. Candidate research/client web work does not establish the operational-consulting evidence; no engineering-degree requirement is invented.',
65:'Industrial automation is a specialist technical lane outside the evidenced career profile. Full qualification list remains unavailable.',
66:'Current JobBank employer-posted marketing vacancy returns410Gone. No current vacancy remains at the tracked source; preserve as withdrawn/unavailable and do not generate a live packet.',
67:'Security-system installation/service is outside the evidenced career lanes. Full qualifications remain unavailable.',
68:'Electronics technician work is outside the evidenced career lanes. Full qualifications remain unavailable; no specific licence requirement is invented.',
69:'Fresh employer-posted JobBank advert requires1–2years field experience, FirstAidCertificate and own transportation. Education/curriculum-development experience and required certificate/transport are unconfirmed;65k permanent full-time alone does not clear the gates.',
70:'Fresh advert requires a drivers licence AND reliable vehicle, plus2+years community/member/program work. Daniel has no full licence;55–65k and October23deadline do not overcome that gate.',
71:'Live employer-posted CharityVillage advert: full-time contract, Toronto hybrid,50–60k, November27expiry. Body lists recruitment as an asset and no fixed experience minimum; board2–3years metadata is optional. Parent retains fit/terms hold for crossing-guard operations, travel,50lb lifting, exact contract duration and base above50k.',
72:'Exact2026-124 vacancy has both documents. Preserve health-administration/private conditions rather than regenerate.',
73:'Retained advert requires Christian faith informing the work and participation in meals/outreach/community care. Belief and willingness are unknown and must not be inferred. Priority date October12 is not a hard closing date.',
74:'Current retained/source description requires at least2years healthcare/public-health/health-education experience. Candidate academic climate research does not establish that professional domain duration; full-time8month contract otherwise within schedule scope.',
75:'Full retained advert pays44–47k, below the confirmed annual base floor above50k. This resolves the lead without a new packet; frequent school travel remains an additional practical issue.',
76:'Denture laboratory technology is outside the evidenced career lanes. Exact qualifications remain unavailable.',
77:'Retained employer advert requires a public short-form social-video portfolio and on-camera production. Supported AI/web projects do not establish those samples or skills.',
78:'Automotive service technician is outside the evidenced career lanes. Exact certification and experience criteria remain unavailable.',
79:'Automotive apprenticeship is outside the requested career lanes; no unsupported trade-entry eligibility is inferred.',
80:'Network technician duties are outside the supported profile. AI-assisted web projects do not establish network administration; exact requirements remain unavailable.',
81:'Home-automation installation is outside supported career lanes. Exact qualifications remain unavailable.',
82:'Family-law legal administration is outside the evidenced career lanes. No supported law-office practice; full qualification list remains unavailable.',
83:'Current full employer-posted advert requires2–3years in a similar program/events role. Board1–2years optional metadata does not override the body. Academic research/client websites do not establish event-delivery tenure;55–60k remote full-time otherwise matches terms.',
84:'GovJobs full TBIResearchAnalystI description requires health-related degree/equivalent and1year related research. Employer equivalence/duration remains unresolved. It resembles lead14 but has no recovered employer requisition; retain a possible alias only, not title-based identity.',
85:'Cybersecurity specialist is outside supported career lanes; full technical requirements unavailable. AI-assisted projects do not establish cybersecurity practice.',
86:'Retained Sitetracker source omits usable full qualification criteria. Specialist client delivery, original current vacancy, Ontario employee terms and salary remain unresolved.',
87:'Retained French-language pension-calculation BA work is a specialist pension lane without corresponding candidate evidence. Full qualification/language criteria remain unresolved; beginner French does not justify claiming professional French.',
88:'Retained feed describes SeniorTechnicalBusinessAnalyst work, with no usable complete qualifications. No supported enterprise technical-BA experience; do not promote from a generic analyst title.',
89:'Retained intermediate technical-BA/government-reorganization work lacks full qualifications and Ontario terms; enterprise technical delivery is unestablished.',
90:'Retained staffing BA listing lacks complete employer criteria and current terms. Candidate evidence does not establish specialist BA delivery.',
91:'Retained intermediate BI role lacks complete employer criteria. No independent SQL/PowerBI/enterprise BI delivery is established; do not infer it from academic SPSS.',
92:'Retained senior testing-analyst role lacks full criteria. AI-assisted project checking does not establish senior test-analysis delivery.',
93:'Retained full commercial sports/betting writer-editor advert requires hands-on sportsbook/pickem/prediction-market knowledge and offer/advertising rules. Those domain facts are not established; Ontario employee terms and Thu–Mon12–8schedule also remain unresolved.',
94:'Retained Alithya source is only685characters and describes OracleFusion programme coordination without qualifications or terms. Original current employer advert and Ontario employee eligibility remain unresolved.',
95:'Retained ServiceNowCPQ BA source is only736characters without usable requirements or Ontario terms. No specialist CPQ eligibility inferred.',
96:'Retained Jivpad advert requires2+years content marketing/editorial strategy/brand copy within a technology or SaaS organisation. Duration/domain work and portfolio remain unestablished; worldwide feed does not establish Ontario employee terms.',
97:'Retained NightOwl copywriting advert is adjacent to writing, but current original source, Ontario employment, salary and employee terms remain unresolved.',
98:'Retained advert says up to3years, not a3year minimum. It nevertheless requires relevant MemberExperience/CX/LoyaltySaaSimplementation work, unestablished by client websites. Ontario employee terms remain unresolved.',
}
assert len(notes)==99

current=[]
for f in sorted(D.glob('current-fetch*.json')):
    x=json.loads(f.read_text())
    for r in x.get('results',[]):
        z=dict(r); z['_file']=str(f);current.append(z)
    for r in x.get('errors',[]):
        z=dict(r); z['_file']=str(f);z['_error']=True;current.append(z)

override_urls={
11:['https://talenthackers.applytojob.com/apply/bR3bYrUIax/AI-Data-Quality-Reviewer'],
13:['https://jobs.micro1.ai/post/ed3486a0-a402-431f-9a08-32077352c3f8'],
16:['https://jobs.lever.co/alimentiv-2/88bd726a-5bc3-4ad6-8608-2c331d79772d'],
24:['https://neptuneretailsolutions.bamboohr.com/careers/764'],
27:['https://jobs.dayforcehcm.com/postmedia/candidateportal/jobs/10083'],
51:['https://iaemup.fa.ocs.oraclecloud.com/hcmUI/CandidateExperience/en/sites/CX_1/job/1758'],
55:['https://iaemup.fa.ocs.oraclecloud.com/hcmUI/CandidateExperience/en/sites/CX_1/job/2015'],
56:['https://iaemup.fa.ocs.oraclecloud.com/hcmUI/CandidateExperience/en/sites/CX_1/job/2009'],
58:['https://iaemup.fa.ocs.oraclecloud.com/hcmUI/CandidateExperience/en/sites/CX_1/job/1914'],
59:['https://careers.ieso.ca/job/Senior-Advisor%2C-Nuclear-Development/1437929300/'],
60:['https://careers.brampton.ca/job/BRAMPTON-Senior-Buyer-ON-L6Y4R2/607093017/'],
}

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
records=[]
for i,l in enumerate(leads):
    review=l.get('review',{})
    urls={l['url'],l.get('employerUrl'),review.get('primaryUrl')} | set(override_urls.get(i,[]))
    fresh=[r for r in current if r['url'] in urls]
    evidence=[]
    for k,r in enumerate(fresh):
        content=r.get('text','')
        path=D/f'{i:02d}-current-{k+1}.txt'
        path.write_text(content if not r.get('_error') else json.dumps(r,indent=2))
        evidence.append({'url':r['url'],'finalUrl':r.get('final_url'),'captureFile':r['_file'],'textFile':str(path),'textSha256':sha(path),'bodyChars':len(content),'checkedAt':'2026-10-22','sourceStatus':'retrieval_error' if r.get('_error') else 'content_retrieved','error':r.get('error'),'httpStatus':r.get('status'),'title':r.get('title')})
    if i in [0,6,8,14,19]:
        n={0:5,6:6,8:7,14:8,19:9}[i]
        p=P/'research/backlog'/f'fetch1-{n:02d}.md'
        if p.exists(): evidence.append({'url':l['url'],'textFile':str(p),'textSha256':sha(p),'bodyChars':len(p.read_text()),'checkedAt':'2026-10-22','sourceStatus':'shared_current_employer_capture','captureFile':str(P/'research/backlog/fetch1.json')})
    record={'auditIndex':i,'key':l['key'],'employer':l['employer'],'title':l['title'],'location':l.get('location'),'url':l['url'],'employerUrl':override_urls.get(i,[l.get('employerUrl') or review.get('primaryUrl') or l['url']])[0],
        'previousDecision':review.get('decision'),'disposition':status[i],'rationale':notes[i],'eligibilityCleared':False,'submissionReady':False,
        'candidateEvidence':review.get('candidateEvidenceIds',[]),'priorEvidenceMatch':review.get('evidenceMatch'),'unresolvedGate':review.get('biggestGap'),
        'reviewedAt':checked,'reviewer':'/root/review_discovery_backlog','currentEvidence':evidence,
        'retainedEvidence':{'textFile':str(D/f'{i:02d}-retained.txt'),'textSha256':sha(D/f'{i:02d}-retained.txt'),'bodyChars':len((D/f'{i:02d}-retained.txt').read_text()),'recordFile':str(D/f'{i:02d}-retained.json'),'originalSourceRef':review.get('sourceRef'),'originalSourceSha256':review.get('sourceSha256'),'originalCapturedAt':review.get('sourceCapturedAt') or l.get('checkedAt'),'priorSourceQuotes':review.get('sourceQuotes',[])},
        'packet':{'existingUid':None,'completePairExists':False,'newPairNeeded':False},
        'nextAction':{'existing_pair':'Reuse the existing record and pair after its private checks; preserve outcomes and source identities.','applied':'Preserve the existing submission and acknowledgement; no repeat application.','closed':'Keep historical evidence/outcomes and exclude from new packet completion.','blocked':'Keep the documented gate separate from the viable completion queue.','source_unresolved':'Resolve the specific original-source, identity, fit or employee-term question before marking viable.','current_viable_needs_pair':'Complete the parent-selected conditional editorial packet; keep private holds and do not mark submission-ready.'}[status[i]]}
    if i in matches:
        uid,basis=matches[i];j=jobs[uid]
        docs={}
        for name in ['resume_path','letter_path']:
            rel=j.get(name);file=S/'dist'/rel if rel else None
            docs[name]={'relativePath':rel,'absolutePath':str(file) if file else None,'exists':bool(file and file.exists())}
        complete=all(d['exists'] for d in docs.values())
        record['packet'].update({'existingUid':uid,'matchBasis':basis,'completePairExists':complete,'documents':docs,'existingStage':j.get('initial_stage'),'existingRequisition':j.get('requisition'),'existingUrl':j.get('url')})
        if record['disposition'] in ['existing_pair','applied']: assert complete,(i,uid,docs)
    if i in [14,84]:record['possibleAliases']=[{'uid':'ade68f1e544cda23281d','requisition':'744000145764695','status':'same title only; different or unconfirmed requisition; do not merge'},{'uid':'66b4146b30994adf255a','requisition':'744000146260329','status':'same title only; different or unconfirmed requisition; do not merge'}]
    if i==17:record['possibleAliases']=[{'uid':'7d992f788176859048bf','status':'same title; prior LinkedIn record has no employer requisition; not confirmed'}]
    if i==41:record['possibleAliases']=[{'uid':'d38f0b9fa0ae21c1c6e2','requisition':'5184178007','discoveryRequisition':'5255577007','status':'different requisitions; retain existing prepared/interview outcome and resolve repost identity'}]
    if i in [53,57]:record['ownerAgent']='/root/draft_backlog_core'
    if i==27:
        record['ownerAgent']='/root/draft_editorial_stretch';record['packet']['newPairNeeded']=True;record['readiness']='Conditional editorial stretch selected by parent; material gaps retained.'
    records.append(record)

counts=dict(collections.Counter(r['disposition'] for r in records))
audit={'schema':1,'checkedAt':checked,'scope':'All99 Consider/Verify-first discovery leads selected from the October18 corpus. Lower-priority789Deprioritize and110Optional leads excluded from this audit. Existing1057 tracked rows remain untouched.',
 'candidateProfile':'2026-10-19.1','scopeRules':['Current and viable roles; archived/blocked accounted separately.','Toronto/GTA or Ontario-eligible remote; full-time employee; annual CAD base above50000.','No full driving licence; beginner French; no retail/hospitality/service evidence.','No employer actions, dashboard writes or PDFs by this audit agent.'],
 'sourceInput':str(P/'viable-leads.json'),'sourceInputSha256':sha(P/'viable-leads.json'),
 'counts':counts,'recordCount':len(records),'uniqueKeys':len({r['key'] for r in records}),
 'statusDefinitions':{'existing_pair':'An identified tracked record already has both files; this does not certify eligibility or current availability.','applied':'Existing pair and parent-verified prior application; preserve no-repeat history.','closed':'Explicit employer/source expiry, passed deadline with no extension, or410Gone; exact evidence in rationale.','blocked':'Known qualification/scope gate or unsupported required experience; source limitations remain explicit.','source_unresolved':'Original source, identity, employment/location/pay, or exact practical fit remains unresolved; not cleared.','current_viable_needs_pair':'Parent-selected current conditional stretch for document preparation, with no submission clearance.'},
 'shortlist':[{'auditIndex':27,'employer':'Postmedia','title':'Multimedia Editor','requisition':'1253','employerUrl':'https://jobs.dayforcehcm.com/postmedia/candidateportal/jobs/10083','sourceFiles':[str(D/'current-fetch4.json'),str(D/'27-retained.txt')],'ownerAgent':'/root/draft_editorial_stretch','status':'conditional packet requested by parent; not submission ready'}],
 'priorityUnresolved':[{'auditIndex':i,'employer':leads[i]['employer'],'title':leads[i]['title'],'reason':notes[i],'sourceFiles':[e['textFile'] for e in records[i]['currentEvidence']]} for i in [7,9,11,12,13,16,41,42,71]],
 'records':records}
assert audit['recordCount']==audit['uniqueKeys']==99
(P/'discovery-backlog-audit.json').write_text(json.dumps(audit,indent=2,ensure_ascii=False)+'\n')
print(json.dumps({'output':str(P/'discovery-backlog-audit.json'),'counts':counts,'recordCount':len(records),'currentCaptureRecords':sum(bool(r['currentEvidence']) for r in records),'actualExistingPairs':sum(r['packet']['completePairExists'] for r in records)},indent=2))
