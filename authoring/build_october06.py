"""Fresh search, 6 October 2026. Add records without resetting earlier identities."""
from pathlib import Path
import csv, hashlib, html, io, json, re, sys, types, zipfile
import fitz

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'dist'
WORK = ROOT / 'authoring/search_october06'
BATCH = DIST / 'batch_2026-10-06'
DATE = '2026-10-06'
sys.path.insert(0, str(ROOT / 'authoring'))
layout = types.ModuleType('october_layout')
layout.__file__ = str(ROOT / 'authoring/build_september17.py')
exec(compile(Path(layout.__file__).read_text().split('def load_data():')[0].replace("'17 September 2026'", "'6 October 2026'"), layout.__file__, 'exec'), layout.__dict__)
layout.CONTACT['location'] = 'Toronto, ON'

def entry(org, role, date, bullets):
    return dict(org=org, role=role, date=date, bullets=bullets)

def outlier(bullets):
    return entry('Outlier.AI', 'Tier 3 Earth Science Specialist / Senior Reviewer | Freelance', 'Nov 2024 - present', bullets)

unity_portal = 'https://css-ezjf9k52wb5ac52e-prd.tam.ca1.inforcloudsuite.com/hcm/CandidateSelfService/controller.servlet?JobPost=2&JobReq={req}&_saveKeys=true&context.dataarea=hcm&context.session.key.HROrganization=1&context.session.key.JobBoard=EXTERNAL&context.session.key.noheader=true&webappname=CandidateSelfService'

rows = [
    dict(key='unity1', employer='Unity Health Toronto / St. Michael’s Hospital', title='Research Assistant I, Knowledge Translation Wellness Hub', requisition='17178',
         url='https://ca.indeed.com/viewjob?jk=ef50bcd8edf89331', application_url=unity_portal.format(req='17178'),
         source_urls=['https://ca.indeed.com/viewjob?jk=ef50bcd8edf89331','https://www.jobs.ca/st-michael-s-hospital/jobs/research-assistant-i-knowledge-translation-wellness-hub-toronto-on-ffa855d352e2'],
         location='Toronto, ON · St. Michael’s Hospital', mode='On-site; full-time temporary', pay='CAD $27.13–$33.91/hour',
         lane='Research & evaluation', priority='Next', eligibility='Consider', fit_score=74, career_score=75, practical_score=80, action_rank=0,
         deadline='2026-10-26', deadline_note='Jobs.ca lists 26 October; employer deadline not independently confirmed. Do not assume the whole period remains available.',
         posting_note='Employer posting date unconfirmed. A reproduced advert says 25 September; Jobs.ca added it on 28 September. Found here 6 October.',
         duties='Research-team administration, study records, literature searches, interviews, survey data and quality checks. Advert describes a 60% administration / 40% research split.',
         requirements='Degree or relevant experience/equivalent education; basic spreadsheet and database skills; organisation and communication. Advert also asks for progressively responsible clerical experience. TCPS CORE 2 and GCP training can be completed shortly after hire.',
         evidence='MSc stakeholder interviews and NVivo analysis; SPSS survey coursework; paid Outlier source validation and documented review findings; freelance client communication.',
         gap='Hospital clerical work, participant consent and REB submissions are not established. Check site travel without a driving licence and confirm the exact opening in the employer portal.',
         next_action='Open employer job 17178, confirm it is accepting applications and the site-travel arrangements, then review and use the tailored documents.',
         source_status='Full advert available; employer form unverified', state='unverified',
         vacancy_reason='Matching full adverts are readable on Indeed and Jobs.ca. The employer portal returned a session shell without the vacancy text, so current acceptance and deadline remain unconfirmed.'),
    dict(key='unity2', employer='Unity Health Toronto / St. Michael’s Hospital', title='Research Assistant II, Dept of Medicine Research', requisition='16902',
         url='https://ca.indeed.com/viewjob?jk=a72007bf77702018', application_url=unity_portal.format(req='16902'),
         source_urls=['https://ca.indeed.com/viewjob?jk=a72007bf77702018','https://www.jobs.ca/st-michael-s-hospital/jobs/research-assistant-ii-dept-of-medicine-research-toronto-on-e051aa1016b6'],
         location='Toronto, ON · St. Michael’s Hospital', mode='On-site; full-time permanent advertised', pay='CAD $32.51–$40.64/hour',
         lane='Research & evaluation', priority='Selective', eligibility='Verify first', fit_score=64, career_score=75, practical_score=80, action_rank=1,
         deadline='2026-10-22', deadline_note='22 October comes from Jobs.ca; confirm in the employer portal.',
         posting_note='Employer posting date unconfirmed. Jobs.ca added the advert on 24 September; this is new to this dashboard, not a verified October posting.',
         duties='Support osteoarthritis research: collect and check qualitative/quantitative data, maintain study records, search literature and help prepare reports; coordinate participants and study administration.',
         requirements='Undergraduate degree plus one year of relevant experience, or equivalent specialised education and experience. Scientific/medical terminology and research ethics knowledge matter. Statistical and qualitative tools are assets; several research certificates may be completed after hire.',
         evidence='MSc research design, stakeholder interviews, NVivo coding and SPSS analysis; scientific AI-output review and source checking at Outlier.',
         gap='An adjacent-methods application, not established clinical research experience. Medical terminology, clinical documentation and participant-facing procedures need review; employer acceptance of the education/experience equivalency is not assured.',
         next_action='Confirm job 16902, its essential medical/ethics knowledge and travel requirements before using the conditional draft pair. Put role 17178 first.',
         source_status='Full advert available; employer form unverified', state='unverified',
         vacancy_reason='Matching adverts remain readable on Indeed and Jobs.ca. Exact vacancy content and final acceptance could not be confirmed in the employer portal.'),
    dict(key='city', employer='City of Toronto', title='Research Analyst 3 · Transportation Services', requisition='59677',
         url='https://jobs.toronto.ca/jobsatcity/job/Toronto-RESEARCH-ANALYST-3-ON-M5V-3C6/606409817/',
         location='Toronto · City Hall and 433 Eastern Avenue', mode='Permanent; 35 hours/week; 3 office days', pay='CAD $36.35–$39.69/hour',
         lane='Policy & environmental research', priority='Verify first', eligibility='Verify first', fit_score=60, career_score=90, practical_score=95, action_rank=2,
         posted_date='2026-09-28', deadline='2026-10-13', deadline_note='Employer posting period ends 13 October.',
         posting_note='Employer-confirmed posting: 28 September–13 October. New URL and requisition 59677; check any earlier same-title submission before applying.',
         duties='Research and data summaries for transportation policy; information requests, records, meeting coordination and administrative support across four units.',
         requirements='Relevant post-secondary education, research and analysis, considerable written-documentation and MS Office experience. Also requires transportation/planning knowledge, financial/payment procedures, MFIPPA and records-management familiarity.',
         evidence='MSc policy/governance research, mixed-methods analysis and report writing; paid evidence review at Outlier; business education.',
         gap='Transportation operations, municipal payment procedures, MFIPPA and records-management knowledge are not confirmed. The older Research Analyst 3 record has another URL and no recovered requisition; do not assume a second submission is appropriate.',
         next_action='Check the listed municipal/transport knowledge and compare requisition 59677 with any earlier application. Resolve these gates before preparing a full packet.',
         source_status='Employer advert visible; final form not tested', state='advert_live',
         vacancy_reason='Exact employer advert identifies requisition 59677, a 28 September–13 October posting period and an Apply now route. Final submission form not tested.'),
    dict(key='globe', employer='The Globe and Mail', title='2027 Summer Jobs Program (Editorial)', requisition='Summer2027',
         url='https://ca.linkedin.com/jobs/view/2027-summer-jobs-program-editorial-at-the-globe-and-mail-4472119429',
         source_urls=['https://ca.linkedin.com/jobs/view/2027-summer-jobs-program-editorial-at-the-globe-and-mail-4472119429','https://prideatwork.ca/careers/2027-summer-jobs-program-editorial/'],
         location='Toronto, ON', mode='13-week paid contract · June–September 2027', pay='CAD $1,233.72/week',
         lane='Editorial & research communications', priority='Verify first', eligibility='Verify first', fit_score=60, career_score=80, practical_score=55, action_rank=3,
         deadline='2026-10-30', deadline_note='Employer-authored advert: 30 October, 11:59 p.m. ET.',
         posting_note='Employer posting date unconfirmed; a local jobs index recorded it on 30 September. It recruits now for summer 2027, not immediate income.',
         duties='Eleven newsroom contracts across reporting, editing, programming, visuals and data. Apply separately for each chosen role.',
         requirements='Prior journalism can include an independent publication. Three linked work samples, a resume and a maximum-100-word personal statement written without AI. Work authorisation must cover September 2027.',
         evidence='Sahel Futures supplies an independent research-publication route; Outlier supplies source checking and editorial judgement. The relevant samples need review for authorship, factual accuracy and suitability.',
         gap='No three samples selected or approved for this submission; independent AI-assisted publication is not equivalent to newsroom employment. Work authorisation through September 2027 has not been confirmed.',
         next_action='Choose one newsroom stream, confirm 2027 work eligibility and select three defensible samples. Write the 100-word statement yourself. Application address in the advert: summerjobs2027@globeandmail.com. Nothing has been emailed.',
         source_status='Employer-authored adverts available; email route not tested', state='advert_live',
         vacancy_reason='The employer-authored LinkedIn and Pride at Work adverts state a 30 October deadline and an application email. This is an advert check, not confirmation that a submission has been received.'),
    dict(key='ipsos', employer='Ipsos', title='Associate Consultant, Strategy 3', requisition='',
         url='https://builtin.com/job/associate-consultant-strategy-3/11282386',
         source_urls=['https://builtin.com/job/associate-consultant-strategy-3/11282386','https://www.simplyhired.ca/job/GyRaOdcPXumyXOaRCnAc8tfFvRqIAsbZ9xaoJIlLATssGdXsN26BeA'],
         location='Toronto, ON', mode='Hybrid advertised', pay='CAD $60,000–$65,000/year',
         lane='Market research & strategy', priority='Verify first', eligibility='Verify first', fit_score=80, career_score=80, practical_score=85, action_rank=4,
         posting_note='No verified current posting date or deadline. Built In marks the advert removed on 28 September despite newer-looking search snippets.',
         duties='Secondary research, survey/interview evidence, strategic recommendations, presentations and project coordination for consulting engagements.',
         requirements='Relevant bachelor degree and 0–2 years; academic projects count as assets. Strong analysis, writing, PowerPoint, Excel and organisation.',
         evidence='Marketing BA plus SPSS and NVivo research, source checking and concise written analysis. Stronger evidence alignment than many senior market-research adverts.',
         gap='Availability is unresolved. A removal notice conflicts with circulating listings; the Toronto vacancy was not returned by the public Ipsos search used in this check.',
         next_action='Only proceed if the exact Toronto Strategy3 vacancy appears on the employer careers site with a working application route. No packet prepared for an unverified opening.',
         source_status='Conflicting availability; do not treat as open', state='unverified',
         vacancy_reason='Built In explicitly records removal on 28 September; other sites retain the description. No current exact employer application route was verified.'),
]

resumes = {
 'unity1': dict(label='Research Support & Evidence Review',
  summary='Research MSc graduate and paid AI evaluator with experience in stakeholder interviews, survey analysis and source checking. At Outlier, review scientific material, document corrections and communicate findings across assignments with different deadlines.',
  experience=[outlier([
   'Review scientific and policy AI outputs against source evidence and project criteria; identify factual errors, inconsistent data and unsupported citations.',
   'Record review findings and explain corrections to project leads while following changing specifications across concurrent assignments.'])],
  projects=[entry('Stakeholder interviews & survey analysis', "MSc research | King's College London", '2024', [
   'Conducted stakeholder interviews and analysed evidence in NVivo for a 9,850-word dissertation on Blue Belt governance in St Helena.',
   'Used SPSS for survey tables, charts, cross-tabulations and chi-square tests; assessed sampling, methods and data-quality limitations.']),
   entry('Business website projects', 'Freelance client work', '', [
    'Built WordPress websites for two businesses, working from client briefs through revisions and launch; communicated with clients about content and changes.'])],
  education=['msc','ba'], skills=[['Research','Literature and policy review; interviews; SPSS; NVivo; source verification.'],['Tools','Excel; Word; PowerPoint; WordPress; clear written review notes.']]),
 'unity2': dict(label='Qualitative & Quantitative Research',
  summary='MSc graduate with stakeholder-interview research, NVivo coding and SPSS survey analysis. Paid scientific AI evaluation at Outlier since 2024, reviewing evidence, checking data consistency and explaining corrections to project leads.',
  experience=[outlier([
   'Evaluate scientific and policy outputs against source material and detailed criteria, checking factual accuracy, data consistency and citations.',
   'Document errors and recommended corrections; manage concurrent reviews with different specifications and deadlines.'])],
  projects=[entry('Blue Belt governance in St Helena', "MSc dissertation | King's College London", '2024', [
   'Conducted stakeholder interviews, analysed policy documents and coded qualitative evidence in NVivo for a 9,850-word dissertation.',
   'Brought interview evidence and policy sources together to examine governance and the relationship between scientific advice and decision-making.']),
   entry('Survey analysis & research methods', "MSc coursework | King's College London", '2024', [
    'Analysed survey data in SPSS using demographic tables, cross-tabulations and chi-square tests; assessed sampling and methodological limitations.'])],
  education=['msc','ba'], skills=[['Methods','Qualitative interviews; NVivo; SPSS; evidence synthesis; research reporting.'],['Tools','Excel; Word; PowerPoint; source and citation checks.']]),
}

letters = {
 'unity1': dict(greeting='Hi Knowledge Translation team,', paragraphs=[
  "I'm applying for the Research Assistant I role in the Knowledge Translation Wellness Hub. My MSc combined stakeholder interviews, policy-document research and survey analysis. For my dissertation, I conducted interviews about Blue Belt governance in St Helena and coded the evidence in NVivo. In separate coursework, I used SPSS for cross-tabulations and chi-square tests and assessed the limits of the data.",
  "At Outlier, I review scientific and policy AI outputs against source evidence, record errors and explain corrections to project leads. That work has made careful documentation and clear feedback part of my daily practice. I'd bring those habits to your study records, literature searches and research-team support. I also bring experience working through client briefs and revisions on two business websites, alongside Word, Excel and PowerPoint skills."], closing='Thanks for your time,'),
 'unity2': dict(greeting='Hi Medicine Research team,', paragraphs=[
  "I'm applying for the Research Assistant II role supporting the Toronto Clinical Osteoarthritis Research Program. I bring an MSc with qualitative and quantitative research, alongside paid scientific AI evaluation at Outlier. My dissertation involved stakeholder interviews, policy-document analysis and NVivo coding. I also used SPSS for survey tables, cross-tabulations and chi-square tests, with attention to sampling and interpretation.",
  "At Outlier, I check scientific outputs against their sources, identify inconsistent data and unsupported citations, and document corrections for project leads. I would bring that attention to evidence and records to your research team. Your role's combination of data collection, literature searches and report preparation is the work I want to develop further. I can contribute research-methods experience, clear writing and a careful approach to following study procedures."], closing='Thanks for your time,'),
}

def read_js(path):
    return json.loads(path.read_text().split('=', 1)[1].strip().rstrip(';'))

def write_js(path, name, obj):
    path.write_text('window.' + name + '=' + json.dumps(obj, ensure_ascii=False, separators=(',', ':')) + ';\n')

d = read_js(DIST/'data.js')
baseline = {k:v for k,v in d.items() if k not in ['meta','october06','october06_audit']}
BATCH.mkdir(exist_ok=True)
qa = WORK/'qa'; qa.mkdir(exist_ok=True)
for i, row in enumerate(rows, 1):
    row.update(uid=hashlib.sha256((row['employer']+'|'+(row['requisition'] or row['url'])).encode()).hexdigest()[:20],
               id=f'O06-{i:03}', kind='october06', cohort='6 October · fresh search', checked=DATE, batch_number=2100+i,
               new_vacancy=True, packet=row['key'] in resumes, decision=row['eligibility'], score_reason='Relative effort score against documented evidence, not a hiring probability. New to this dashboard does not mean newly posted.',
               application_note='No application submitted. Check the exact opening and personal eligibility before sending.',
               initial_stage='Prepared - check conditions' if row['key'] in resumes else 'Lead - verify first')
    row['priority_score']=round(.6*row['fit_score']+.25*row['career_score']+.15*row['practical_score'])
    row['source_urls']=row.get('source_urls',[row['url']])
    folder=BATCH/row['id'];folder.mkdir(exist_ok=True)
    if row['packet']:
        row['resume']=resumes[row['key']]; row['letter']=letters[row['key']]
        row['document_version']='6 October 2026 | v15 evidence rules | conditional draft'
        row['letter_words']=len(' '.join(row['letter']['paragraphs']).split())
        assert 100<=row['letter_words']<=200
        bottom=layout.resume(folder/'Daniel_Spurr_resume.pdf',row)
        layout.cover_letter(folder/'Daniel_Spurr_cover_letter.pdf',row)
        (folder/'cover_letter.txt').write_text('\n\n'.join([row['letter']['greeting'],*row['letter']['paragraphs'],row['letter']['closing'],'Daniel Spurr'])+'\n')
        (folder/'editable_content.json').write_text(json.dumps({k:row[k]for k in ['id','employer','title','resume','letter']},indent=2,ensure_ascii=False))
        for name in ['resume','cover_letter']:
            p=folder/f'Daniel_Spurr_{name}.pdf';doc=fitz.open(p);assert len(doc)==1
            text=doc[0].get_text()
            assert 'Toronto, ON'in text and 'danielspurr60@gmail.com'in text
            assert not re.search(r'\b(Tesco|KFC|Cineplex|XOYO|Wetherspoons|Superdrug|Tim Hortons|Markham|Nature)\b',text,re.I)
            for block in doc[0].get_text('blocks'):assert block[0]>=30 and block[2]<=582 and block[3]<760,block
            doc[0].get_pixmap(matrix=fitz.Matrix(1.3,1.3)).save(qa/f'{row["id"]}_{name}.png')
            row['resume_path' if name=='resume'else 'letter_path']=str(p.relative_to(DIST))
        with zipfile.ZipFile(folder/'Daniel_Spurr_application_pair.zip','w',zipfile.ZIP_DEFLATED)as z:
            for p in folder.glob('*.pdf'):z.write(p,p.name)
        row['packet_zip_path']=str((folder/'Daniel_Spurr_application_pair.zip').relative_to(DIST))
        print(row['id'], 'pair', row['letter_words'], 'words; resume bottom',round(bottom))
    note_parts=[('Decision',row['priority']+' · '+row['source_status']),('Dates',row['posting_note']),('Deadline',row.get('deadline_note','Not confirmed')),('Evidence',row['evidence']),('Gap',row['gap']),('Next action',row['next_action'])]
    body=''.join('<h2>'+html.escape(k)+'</h2><p>'+html.escape(v)+'</p>'for k,v in note_parts)
    sources=''.join('<li><a href="'+html.escape(u,quote=True)+'">'+html.escape(u)+'</a></li>'for u in row['source_urls'])
    (folder/'preparation_notes.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>'+html.escape(row['title'])+'</title><style>body{max-width:760px;margin:3rem auto;padding:0 1.2rem;font:17px/1.6 system-ui;color:#24362f}h1{line-height:1.15}h2{font-size:1.1rem;margin-top:1.6rem}a{overflow-wrap:anywhere;color:#24505c}</style><a href="../../index.html?view=october06">Back to fresh search</a><h1>'+html.escape(row['title'])+'</h1><p>'+html.escape(row['employer'])+' · Checked 6 October 2026</p>'+body+'<h2>Sources</h2><ul>'+sources+'</ul><p>Private preparation notes. Do not upload this file to an employer. No application submitted.</p></html>')
    row['notes_path']=str((folder/'preparation_notes.html').relative_to(DIST))

# Screening decisions are evidence for effort allocation, not additional suitable jobs.
audit_input=[
 ('CAMH','Research Analyst - Slaight Centre Research','Deprioritize','Requires clinical/neuroimaging or rTMS experience and comfort with acute psychiatric patients. Scientific AI review and an MSc do not establish this. Employer API requisition 1931 read.','https://iaemup.fa.ocs.oraclecloud.com/hcmUI/CandidateExperience/en/sites/CX_1/job/1931'),
 ('CAMH','Research Analyst - Cundill Centre Research','Deprioritize','Relevant mixed-methods duties, but advert also lists mental-health system, youth/community clinical experience and participant procedures that are not established.','https://ca.indeed.com/viewjob?jk=109a9c340620a76a'),
 ('CAMH','Communications Coordinator - Public Affairs','Deprioritize','Requires 3–5 years of corporate communications or equivalent. That level of professional delivery is not established by the current evidence.','https://ca.indeed.com/viewjob?jk=1ce4734a035338ae'),
 ('Sunnybrook','Research Analyst 2026-18941','Deprioritize','Employer advert requires strong R and Python plus Linux and longitudinal research-data work. These core skills are not established.','https://sunnybrook.talcura.com/Cands/Job.aspx?JobId=15845'),
 ('Sunnybrook','Research Assistant 2026-18949','Deprioritize','Ongoing/completed health-related degree required; candidate degrees are marketing and climate policy. Casual position at $18.247–$20.013/hour.','https://sunnybrook.talcura.com/Cands/Job.aspx?JobId=15853'),
 ('Holland Bloorview','Research Assistant RES-26-00022','Deprioritize','Health-related undergraduate degree and two years of similar research experience required. Employer says opened 25 August, despite newer aggregator dates.','https://www.appone.com/MainInfoReq.asp?R_ID=7206343'),
 ('Holland Bloorview','Research Coordinator RES-26-00027','Deprioritize','Requires nursing, midwifery and/or obstetric/neonatal clinical experience.','https://www.appone.com/MainInfoReq.asp?R_ID=7215394'),
 ('City of Toronto','Energy Management Analyst 67420','Deprioritize','Posted 1 October; degree aligns, but building energy conservation/demand management, utility invoicing and energy/emissions datasets are core experience gaps.','https://jobs.toronto.ca/jobsatcity/job/TORONTO-ENERGY-MANAGEMENT-ANALYST-ON-M/606611117/'),
 ('Canadian Science Policy Centre','Coordinator, Parliamentary and Legislative Affairs','Deprioritize','Requires five years of relevant professional experience and explicitly requires having worked in a federal/provincial legislature.','https://sciencepolicy.ca/work-opportunities-with-cspc/coordinator-parliamentary-and-legislative-affairs/'),
 ('University of Toronto','Research Officer (PT, Term) 50439','Deprioritize','Requires five years of linguistics/literary/cultural research, a relevant specialised masters and successful grant applications.','https://jobs.utoronto.ca/job/Toronto-Research-Officer-(PT,-Term)-ON/606737317/'),
 ('University of Toronto','Communications Coordinator 50436','Deprioritize','Posted 5 October, but requires four years of digital communications/content marketing experience. That professional tenure is not established.','https://jobs.utoronto.ca/job/Toronto-Communications-Coordinator-ON/606723717/'),
 ('CERC NEST / University of Toronto','Research Assistant','Deprioritize','Excellent subject/method overlap but current enrolment in a U of T masters programme is essential. Daniel is not recorded as enrolled.','https://ca.linkedin.com/jobs/view/research-assistant-4470014327'),
 ('Arup','Graduate Transport Planner/Town Planning & Policy (Available 2027)','Deprioritize','Requires a related planning/engineering/geospatial undergraduate degree and transport-industry experience, plus no future sponsorship need. Climate MSc and academic GIS do not settle those gates.','https://jobs.arup.com/jobs/graduate-transport-planner-town-planning-policy-available-2027-35032'),
 ('Kinectrics','Graduate Trainee Program (Assistant Analyst)','Deprioritize','A four-year engineering education is mandatory. The MSc does not replace this requirement.','https://careers.kinectrics.com/job/Toronto-Graduate-Trainee-Program-%28Assistant-Analyst%29-Onta/606286417/'),
 ('Cushman & Wakefield','Research Analyst R337889','Deprioritize','Good research/GIS-adjacent duties but employer requires a valid driving licence.','https://careers.cushmanwakefield.com/en/jobs/r337889/research-analyst/'),
 ('IPAC','Program and Events Coordinator','Deprioritize','Requires 2–3 years in a similar programme/events delivery role; candidate professional experience does not establish this. Employer deadline 30 October overrides CharityVillage expiry 30 November.','https://www.ipac.ca/Public/JobPostings/Program_Events_Coordinator.aspx'),
 ('BMO','Research Coordinator - Global Markets','Deprioritize','Mainly institutional-equities operations/events support; requires 3–5 years of relevant professional support experience.','https://bmo.wd3.myworkdayjobs.com/External/job/Toronto-ON-CAN/Research-Coordinator---Global-Markets_R260026600'),
 ('Evergreen','Coordinator, Facilities & Tenant Relations · 278','Optional','Employer confirms posted 5 October, closes 19 October; $53–58k. Facilities-operations experience is a target qualification, but not established. Keep as a lower-fit income option, not a climate-research match; no packet prepared.','https://jobs.dayforcehcm.com/en-US/evergreen/CANDIDATEPORTAL/jobs/1997'),
 ('Evergreen','Sales Coordinator · 277','Deprioritize','Employer confirms posted 1 October, closes 19 October. Includes prospect lists, business-development campaigns and sales-pipeline support; outside current research priorities and sales preference.','https://jobs.dayforcehcm.com/en-US/evergreen/CANDIDATEPORTAL/jobs/1989'),
 ('MDPI','Assistant Editor','Verify first','Current advert reproduced with mandatory peer-reviewed publication experience. No verified authored journal publication established; HLE contribution is not treated as Nature authorship.','https://careers.ca.mdpi.com/jobs/2549273-assistant-editor'),
 ('Trans Canada Trail','Coordinator, GIS (contract)','Archive','Employer deadline was 4 October. Do not treat the still-readable advert as a current early-window vacancy.','https://tctrail.ca/coordinator-gis-contract/'),
 ('Onterris','Junior GIS Analyst','Verify first','Conflicting location/expiry signals and required ArcGIS/Field Maps/Survey123 proficiency not established. A recent index crawl does not establish an October posting.','https://ca.linkedin.com/jobs/view/junior-gis-analyst-at-onterris-4466880410'),
 ('Canada Life','Experience Research Analyst','Archive','Listing records expiry on 23 September; supplier-side research tenure also required.','https://www.jobs.ca/the-canada-life-assurance-company/jobs/experience-research-analyst-toronto-on-d502557309f5'),
 ('JMIR Publications','Editorial Assistant','Already recorded','Same employer application 49142 is already in the recovered dashboard. Not a new vacancy.','https://join-our-team.applytojobs.ca/editorial/49142'),
 ('Canadian Centre for Food & Ecology','Project Coordinator','Already recorded','GoodWork posting 76717 already has a prepared record. No duplicate new packet.','https://www.goodwork.ca/jobs/program-manager-and-coordinator-jobs-local-food-and-food-security-programs-76717'),
 ('Environics','Project Manager, Market Research','Already recorded','Same careers URL already recorded.','https://environics.ca/about/careers/project-manager-market-research/'),
 ('MD Analytics','Market Research Associate','Already recorded','Same Toronto/GTA opening already prepared; not a new October role.','https://mdanalytics.bamboohr.com/careers/87'),
 ('Exiger','Associate, Research & Delivery (English)','Already recorded','Employer Greenhouse API returns the same posting 5837028004 as the older English Speaking title. Changed copy/update date is not a new vacancy.','https://www.exiger.com/careers/?gh_jid=5837028004'),
 ('Colliers','Research Analyst / Senior Research Analyst','Already recorded','Same Toronto Office-team role already has a prepared, conditional record.','https://ca.linkedin.com/jobs/view/research-analyst-senior-research-analyst-at-colliers-4468323673'),
 ('Wildlife Conservation Society Canada','Advancement Coordinator','Already recorded','Same GoodWork vacancy already recorded.','https://www.goodwork.ca/jobs/non-profit-and-charity-administration-fundraising-76596'),
 ('Leadership Connect','Data Operations Analyst','Already recorded','Manual employer/title check matches the prepared LinkedIn record. Career Ops only detected URL-level novelty; do not submit twice.','https://jobs.lever.co/leadershipconnect/c2339b0d-646a-47aa-9df0-178f0cf55199'),
 ('Heart & Stroke','Coordinator, Research Programs (Core / Strategic)','Already recorded','Already added on 5 October. Search-engine freshness does not make it new.','https://heartandstroke.applytojob.com/apply/DHpGQW7xH8/Coordinator-Research-Programs-Core--Strategic-2-Open-Positions'),
]
audit=[dict(ref=f'O06-S{i:03}',employer=e,title=t,decision=dec,reason=why,url=url,checked=DATE)for i,(e,t,dec,why,url)in enumerate(audit_input,1)]
d['october06']=rows; d['october06_audit']=audit
d['meta'].update(last_updated=DATE,october06_count=len(rows),october06_pairs=2,october06_screening_decisions=len(audit))
assert baseline=={k:v for k,v in d.items() if k not in ['meta','october06','october06_audit']}
write_js(DIST/'data.js','CAREER_DATA',d)

# A separate dated overlay preserves the 5 October audit snapshot and download.
updates={'checked_date':DATE,'records':{r['uid']:dict(state=r['state'],reason=r['vacancy_reason'],checked_date=DATE,evidence_url=r['url'],method='manual_fresh_search')for r in rows}}
write_js(DIST/'search-october06-data.js','OCTOBER06_AUDIT',updates)
(WORK/'selected.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False))
(WORK/'screening.json').write_text(json.dumps(audit,indent=2,ensure_ascii=False))

fields=['id','employer','title','requisition','priority','source_status','posting_note','deadline','deadline_note','gap','next_action','url','application_url','resume_path','letter_path']
with (BATCH/'manifest.csv').open('w',newline='')as f:
    w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rows)
with (BATCH/'screening.csv').open('w',newline='')as f:
    w=csv.DictWriter(f,fieldnames=['ref','employer','title','decision','reason','url','checked']);w.writeheader();w.writerows(audit)

coverage='''Fresh search · 6 October 2026

Five new review records: two conditional Unity Health document pairs and three leads to verify (City of Toronto, The Globe and Mail, Ipsos). These are not five confirmed eligible vacancies. No application submitted.

The fresh Career Ops run retrieved 800 postings from 22 Greenhouse/Lever boards, producing 13 title/location candidates. It separately checked 74 earlier records: 64 conclusive, 10 inconclusive. Those are coverage/check counts, not 800 individually reviewed suitable jobs. Manual employer/title checking caught Leadership Connect as already recorded. No scanner candidate was automatically promoted.

The wider search covered Toronto/GTA and remote-Canada environmental, climate/GIS/policy, market-research and editorial/research-support sources. The included screening.csv records 32 specific exclusion, duplicate and lower-priority decisions. The five new records are in manifest.csv. Source dates and unresolved gates appear in each record; aggregator refresh/crawl dates are not employer posting dates.

City of Toronto 59677 is a different exact advert from the old same-title dashboard URL. The old requisition could not be recovered, so compare any earlier submission before applying. Existing records, files and application-state keys remain unchanged.

Start with Unity Health 17178, but confirm the job in the employer portal. Both Unity Health pairs are conditional drafts; exact employer availability, deadlines and travel were not confirmed. Role 16902 also needs medical/ethics knowledge and experience-equivalency review. Academic methods and scientific AI review are described accurately; no clinical employment, consent or REB experience is invented.

The Globe recruits for summer 2027 and needs three work samples plus a statement written by the applicant without AI. No such statement was generated. Confirm work authorisation through September 2027.

The new PDFs use the existing Newsreader/Libre Franklin template, Toronto header and v15 evidence rules. Private preparation notes are not employer attachments. No broad promise of CEC eligibility, employment outcome or hiring probability is made.
'''
(BATCH/'README.txt').write_text(coverage)
with zipfile.ZipFile(DIST/'Daniel_Spurr_Fresh_Search_2026-10-06.zip','w',zipfile.ZIP_DEFLATED)as z:
    for p in sorted(BATCH.rglob('*')):
        if p.is_file():z.write(p,str(p.relative_to(BATCH)))
print('Saved',len(rows),'new review records, 2 conditional PDF pairs,',len(audit),'screening decisions.')
