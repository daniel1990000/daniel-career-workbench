"""Build the fresh weekend batch without changing any existing tracking identity."""
import copy,hashlib,json,re,zipfile,sys
from pathlib import Path
import fitz
from september19_jobs import JOBS
from september17_content import outlier,tesco,websites,dissertation,entry,CONTACT,EDUCATION,COMMON_NOTES
import build_september17 as layout
ROOT=Path(__file__).resolve().parents[1];DIST=ROOT/'dist';BATCH=DIST/'batch_2026-09-19';QA=ROOT/'authoring/qa_september19';BATCH.mkdir(exist_ok=True);QA.mkdir(exist_ok=True)
# Reuse the selected template renderer; update only its date literal.
source=(ROOT/'authoring/build_september17.py').read_text().split('def load_data():')[0].replace("'17 September 2026'","'19 September 2026'")
exec(compile(source,str(ROOT/'authoring/build_september17.py'),'exec'),layout.__dict__)
D=json.loads((DIST/'data.js').read_text().split('=',1)[1].rstrip(';\n'))
P=json.loads((DIST/'pr-data.js').read_text().split('=',1)[1].rstrip(';\n'))
old=[j for k in ['jobs','history','held','completed','imports','additions'] for j in D.get(k,[])]
norm=lambda s:re.sub(r'[^a-z0-9]+',' ',s.lower()).strip()
oldkeys={(norm(j.get('employer','')),norm(j.get('title',''))) for j in old+P['jobs']}
oldlinks={(j.get('url') or '').split('?')[0].rstrip('/') for j in old+P['jobs']}
# Each role has a distinct opening and a duty-specific application paragraph.
COPY={
'Ipsos':('My Marketing Management BA and MSc research training are relevant to your Brand Health Tracking analyst role. I have used SPSS to analyse survey responses, including crosstabulations and Chi-Square tests.', 'I would bring that approach to checking survey specifications and interpreting brand-tracking results. My quantitative work so far is academic, and I would be ready to demonstrate my spreadsheet skills during your selection process.'),
'McLean & Company':('I am applying for the Learning Solutions Coordinator role. I have managed client website projects and now work remotely on scientific-content review, where I keep track of assignments with different specifications and deadlines.', 'For your online learning programmes, I would use those habits to keep registrations and participant information organised, follow up on scheduling changes and document issues clearly. I would need training in your learning platform and live-session procedures.'),
'RBC':('I am applying for the Service Associate, Operations role supporting entitlements and tax reporting. My current work involves checking information against sources, recording errors and explaining what needs to change.', 'I would bring that checking process to learning dividend processing and ledger reconciliation. My quantitative experience includes SPSS coursework, and I have handled customer enquiries and payments at Tesco. I would be entering securities operations as a learner.'),
'Notified':('I review scientific content at Outlier and run Sahel Futures, an independent research project. I am applying for the Proofreader role because checking wording and maintaining consistency are central to the work I already do.', 'At Notified, I would concentrate on the accuracy and formatting of each release and on resolving client queries clearly. I understand the role centres on client-supplied text. Newswire distribution and the regulatory filing systems would be new to me.'),
'Toppan Merrill':('I am applying for the Document Specialist position. At Outlier I review written scientific content, check supporting sources and explain errors in feedback. I also prepared a 9,850-word MSc dissertation.', 'I would bring that reviewing discipline to checking document consistency and resolving production queries. I use Word, and would be ready to demonstrate my formatting skills and learn your production platform. My background is research and content review rather than specialist document production.'),
'Doane Grant Thornton':('I am applying for the Proposal Assistant role. My background combines a Marketing Management BA, client website content and current scientific-content review work at Outlier.', 'Your proposal library and submission work need accurate source material and consistent presentation. I would use my research experience to find relevant information, check drafts and maintain clear records of revisions. I would be learning the firm’s bid procedures and proposal systems.'),
'Mercer / Marsh':('I am applying for the Administrative Coordinator role in Mercer’s Pension Administration team, reference R_362761. My work includes written review, client communication and preparing research documents.', 'I would bring that experience to updating Word and PDF materials, keeping department records consistent and following up on enquiries. Pension administration would be new to me, and I would approach unfamiliar documents through the team’s procedures and review process.'),
'WELLSTAR / DoctorCare':('I am applying for the Medical Billing Specialist role at DoctorCare. My experience includes customer service, freelance client work and reviewing scientific information for accuracy at Outlier.', 'I would use that checking discipline when learning to investigate billing discrepancies and explain their resolution to a practice. I have not worked with OHIP or EMRs, so your training and the opportunity to learn from experienced colleagues matter to my application.'),
'Robertson & Company / Prime Hires':('I am applying for the Operations Officer I contract in Markham. I have a Marketing Management BA and an MSc, and my current freelance work involves validating information and documenting errors.', 'I would bring those habits to checking transactions, keeping records accurate and escalating exceptions within the client’s procedures. I use Excel and Outlook, and would need to learn the bank’s reconciliation process and its use of Copilot. I am based in Markham.'),
'Leads.io':('I have built WordPress websites for two businesses and managed PPC/CPA campaign work. I am applying for the Client Operations Specialist position to build on that client and campaign experience.', 'Taking a website from the brief through content and launch required me to understand the client’s needs and discuss changes. At Leads.io I would use that experience to coordinate campaign setup, check information before launch and keep client requests clear for the internal team.'),
'Osler, Hoskin & Harcourt':('I am applying for the Coordinator, Learning & Development position through the equivalent education and experience route. I have an MSc, a Marketing Management BA and freelance client project experience.', 'I would use my experience organising research and client work to support registrations, session materials and follow-up. I have not administered CPD accreditation or a learning programme, so I would need to learn those processes from the team.'),
'CAMH':('My MSc dissertation involved stakeholder interviews and qualitative coding in NVivo. I am applying for the Research Analyst position in the McCain Centre because that experience is directly relevant to qualitative study support.', 'I combined the interviews with policy-document analysis and wrote a 9,850-word dissertation on Blue Belt governance in St Helena. I would bring those methods to organising research material and supporting analysis at CAMH. REB submissions and clinical research administration would be new responsibilities for me.'),
'Public Health Ontario':('I am applying for the Program Coordinator position supporting antimicrobial-resistance research. My MSc combined policy-document analysis, stakeholder interviews and qualitative analysis in NVivo.', 'I would bring experience organising source material and preparing a substantial written study to research administration and programme reporting. My background is environmental policy rather than public health; I have not administered transfer-payment agreements and would need training in those procedures.'),
'Edelman':('My Marketing Management BA, PPC/CPA campaign work and academic SPSS analysis are relevant to the Marketing Analyst opening. I am seeking a role where I can develop that experience into regular campaign measurement.', 'I have worked with two business website clients and used quantitative methods in coursework. At Edelman I would bring that combination to checking campaign inputs and explaining findings. My experience does not yet cover the full range of media platforms in your advert, and I would be ready to discuss that scope directly.')}
for idx,j in enumerate(JOBS,162):
 assert (norm(j['employer']),norm(j['title'])) not in oldkeys
 assert j['url'].split('?')[0] not in oldlinks,j['title']
 assert sum(j['score_parts'])==j['fit_score']
 j.update(id=str(idx),batch_number=idx,uid=hashlib.sha256((j['employer']+'|'+j['url']).encode()).hexdigest()[:20],kind='weekend',cohort='19 September additions',checked='2026-09-19',initial_stage='Prepared',packet=True,source_status='Advert available / form unverified',source_type='Individual employer posting on LinkedIn',form_note='The full individual advert was read on 19 September and displays Apply. Later application screens have not been verified. Use Closed if the vacancy has since disappeared.',priority='Start here' if j['fit_score']>=78 else 'Next' if j['fit_score']>=70 else 'Selective',teer_note='Not classified in this search. Do not assume PR eligibility from this title; check actual duties and current programme requirements.')
 if j['employer']=='WELLSTAR / DoctorCare':
  j.update(application_url='https://wellhealthtechnologiescorp.applytojob.com/apply/Pp9U6j12qQ/Medical-Billing-Specialist-DoctorCare',source_status='Employer advert and application form available',source_type='Employer JazzHR posting, corroborated on LinkedIn',form_note='Employer page and visible application fields inspected on 19 September. Work-authorisation and salary questions require your own answers. Nothing submitted.')
 if j['employer']=='RBC' and j['title']=='Operations Associate':
  opening='I am applying for the Operations Associate role. Since November 2024, my freelance work at Outlier has involved reviewing scientific content, checking supporting sources and recording errors for project leads.'
  bridge='I would bring that review process to learning your operational controls and investigating exceptions. My experience is in technology-enabled content work rather than banking, so I am applying through the related-industry route in your advert. I also have a Marketing Management BA and an MSc.'
 else:opening,bridge=COPY[j['employer']]
 isresearch=j['employer'] in ['Ipsos','CAMH','Public Health Ontario','Edelman']
 iseditor=j['employer'] in ['Notified','Toppan Merrill','Doane Grant Thornton']
 exp=[outlier(['Review scientific and policy-related AI content against supporting sources; identify unsupported claims and citation errors.','Document findings and explain corrections to project leads across concurrent assignments.']),tesco()]
 if isresearch:
  projects=[dissertation(),entry('Survey data analysis','Academic coursework','', ['Used SPSS for crosstabulations, Chi-Square tests and hypothesis testing; presented quantitative findings.'])]
 elif iseditor:
  projects=[entry('Sahel Futures','Founder and Editor | Independent research project','2026 - present',['Research and write source-led articles on Sahel governance and resource politics; maintain linked evidence and record the limits of each argument.']),dissertation()]
 else:projects=[websites(),dissertation()]
 summary={'Ipsos':'Marketing Management graduate with MSc research training and academic SPSS survey analysis. Combines quantitative coursework with interview research and paid source-review work. Seeking to support brand-tracking data checks and reporting.',
 'CAMH':'MSc graduate with stakeholder-interview research, qualitative coding in NVivo and academic SPSS analysis. Wrote a 9,850-word governance dissertation and now reviews scientific content. Seeking qualitative research support work in the McCain Centre.',
 'Edelman':'Marketing Management graduate with PPC/CPA campaign work for business clients and academic SPSS analysis. Current work involves checking scientific information and documenting errors. Seeking to develop campaign measurement and reporting experience.',
 'Public Health Ontario':'MSc graduate with policy research, stakeholder interviews and NVivo analysis. Experience organising research evidence and producing a substantial written dissertation. Seeking research programme support work.',
 'Notified':'Research and editorial graduate with paid scientific-content review and an independent research project. Checks sources, wording and the limits of written claims. Customer-service experience supports a move into client-facing proofreading.',
 'Toppan Merrill':'MSc and Marketing Management graduate with written-content review, document preparation and customer-service experience. Uses Word and checks sources and written claims in freelance review work. Seeking a document-production support role.',
 'Doane Grant Thornton':'Marketing Management graduate with client website work and scientific-content review. Researches sources, checks drafts and explains revisions in writing. Seeking proposal-document and content-library support work.'}.get(j['employer'],f"Marketing Management graduate with an MSc, freelance client projects and customer-service experience. Current review work involves checking information and recording errors. Seeking a {j['title'].lower()} role.")
 skills=[('Methods','Source verification; written review; qualitative interviews and NVivo; academic SPSS analysis.'),('Tools and service','Word, Excel and PowerPoint; WordPress; client briefs; customer enquiries.')]
 j['resume']=dict(label='Research & Analysis Graduate' if isresearch else 'Research, Editorial & Document Support' if iseditor else 'Business Operations & Client Support',summary=summary,experience=exp,projects=projects,education=['msc','ba'] if isresearch or iseditor else ['ba','msc'],skills=skills)
 if j['employer']=='Edelman':j['resume']['projects']=[websites(),projects[1]]
 if j['employer'] in ['CAMH','Public Health Ontario']:
  middle='At Outlier, I check scientific content against source material and explain errors in written feedback. That work requires me to distinguish supported findings from claims that need more evidence. I also used SPSS in academic survey analysis.'
 elif j['employer'] in ['Notified','Toppan Merrill','Doane Grant Thornton']:
  middle='For my MSc, I combined stakeholder interviews with policy-document analysis and wrote a 9,850-word dissertation. At Outlier, I check claims against their sources and explain errors in written feedback. My customer-service work at Tesco involved answering queries and handling payments.'
 elif j['employer']=='Leads.io':
  middle='My current Outlier work adds a different kind of quality check: I assess scientific claims against their sources and explain errors in writing. I handle assignments with different requirements and keep the reasoning behind a correction clear.'
 else:
  middle='In my MSc dissertation, I organised stakeholder interviews and policy material, coded the interviews in NVivo and produced a 9,850-word study. At Outlier, I explain errors in written feedback. Those tasks required me to keep supporting information organised and make the reasoning behind a conclusion clear.'
 j['letter']=dict(greeting='Dear hiring team,',paragraphs=[opening,middle,bridge],closing='Thanks for your time,')
 j['score_reason']=f"Requirements {j['score_parts'][0]}/40; relevant evidence {j['score_parts'][1]}/30; tools {j['score_parts'][2]}/20; practical fit {j['score_parts'][3]}/10. {j['gap']}"
 j['folder']=str(idx)+'_'+re.sub(r'[^A-Za-z0-9]+','_',j['employer']+'_'+j['title']).strip('_')[:105]
 folder=BATCH/j['folder'];folder.mkdir(exist_ok=True)
 j['resume_path']=str((folder/'Daniel_Spurr_resume.pdf').relative_to(DIST));j['letter_path']=str((folder/'Daniel_Spurr_cover_letter.pdf').relative_to(DIST));j['notes_path']=str((folder/'PRIVATE_PREPARATION_NOTES.md').relative_to(DIST));j['packet_zip_path']=str((folder/'Daniel_Spurr_application_pair.zip').relative_to(DIST))
 j['document_version']='2026-09-19 | '+j['id']
 bottoms=[layout.resume(DIST/j['resume_path'],j),layout.cover_letter(DIST/j['letter_path'],j)]
 (folder/'editable_content.json').write_text(json.dumps({'contact':CONTACT,'education':EDUCATION,'resume':j['resume'],'cover_letter':j['letter']},ensure_ascii=False,indent=2)+'\n')
 (DIST/j['notes_path']).write_text('\n\n'.join(['# '+j['id']+' | '+j['employer']+' | '+j['title'],'Checked 19 September 2026. Prepared, not submitted.',j['url'],j.get('application_url',''),j['pay'],j['mode'],j['gap'],j['score_reason'],j['form_note'],j['teer_note']]+COMMON_NOTES)+'\n')
 with zipfile.ZipFile(DIST/j['packet_zip_path'],'w',zipfile.ZIP_DEFLATED) as z:
  for key in ['resume_path','letter_path']:z.write(DIST/j[key],Path(j[key]).name)
 for key in ['resume_path','letter_path']:
  doc=fitz.open(DIST/j[key]);assert len(doc)==1
  txt=doc[0].get_text();assert CONTACT['email'] in txt and CONTACT['phone'] in txt and '\ufffd' not in txt
  for b in doc[0].get_text('dict')['blocks']:
   for ln in b.get('lines',[]):
    for s in ln['spans']:
     x0,y0,x1,y1=s['bbox'];assert x0>=35 and x1<=577 and y0>=27 and y1<=760,(idx,s)
  doc[0].get_pixmap(matrix=fitz.Matrix(1.25,1.25)).save(QA/(j['id']+'_'+Path(key).stem+'.png'))
  (QA/(j['id']+'_'+key+'.txt')).write_text(txt)
 j.pop('resume');j.pop('letter')
# Old scores explicitly remain dated category estimates; never manufacture fresh checks.
scoremap={'Start here':75,'Next':65,'Selective':45,'Verify first':35,'Deprioritize':20,'Archive':0}
sales=re.compile(r'\b(?:sales development|business development|account executive|sales representative|new business associate|SDR|BDR)\b',re.I)
for j in old:
 j['excluded_sales']=bool(sales.search(j.get('title','')) or j.get('route')=='sales' or re.search(r'cold.call|outbound prospect|sales quota',j.get('duties',''),re.I))
 j['fit_score']=0 if j['excluded_sales'] else scoremap.get(j.get('priority'),30)
 j['score_reason']='Set aside because the role involves sales or prospecting.' if j['excluded_sales'] else 'Dated category estimate from the previous screening ('+str(j.get('priority','unrated'))+'). Not an individual reassessment or a current vacancy check. Read the original requirements and gaps.'
for j in P['jobs']:
 j['excluded_sales']=bool(sales.search(j.get('title','')) or re.search(r'cold.call|outbound prospect|sales quota',j.get('duties',''),re.I))
 j['fit_score']=0 if j['excluded_sales'] else {'Start here':75,'Check conditions':50,'Experience gap':25,'Licence required':10}.get(j.get('fit'),30)
 j['score_reason']='Previous screening category estimate ('+j.get('fit','unrated')+'). The advert was last checked 13 September; this is not a fresh eligibility assessment.'
D['weekend']=JOBS;D['meta']['last_updated']='2026-09-19';D['meta']['weekend_count']=len(JOBS)
D['meta']['pair_count']=len([j for j in old+JOBS if j.get('batch_number') and j.get('packet')])
(DIST/'data.js').write_text('window.CAREER_DATA='+json.dumps(D,ensure_ascii=False,separators=(',',':'))+';\n')
(DIST/'pr-data.js').write_text('window.PR_DATA='+json.dumps(P,ensure_ascii=False,separators=(',',':'))+';\n')
(ROOT/'authoring/september19_jobs.json').write_text(json.dumps(JOBS,ensure_ascii=False,indent=2)+'\n')
(ROOT/'authoring/published_september19.json').write_text(json.dumps(D,ensure_ascii=False,indent=2)+'\n')
manifest=['# Weekend applications: 19 September 2026','',f'{len(JOBS)} new roles with numbered resume and cover-letter pairs. No SDR or cold-calling roles.','', 'Availability: individual adverts were readable and displayed an Apply entry point on 19 September. DoctorCare also had an employer application form visible. Other application forms remain unverified. Check before investing time in long answers.','', 'Scores rank documented fit, not hiring probability. Lower-ranked roles contain material experience gaps. No PR eligibility is promised. Hourly annual equivalents are comparison figures; actual pay depends on paid hours and contract duration.','', '| Folder | Employer | Role | Score | Source |','|---|---|---|---|---|']
for j in JOBS:manifest.append(f"| {j['id']} | {j['employer']} | {j['title']} | {j['fit_score']} | [Advert]({j['url']}) |")
manifest+=['','Upload only the two PDFs. Private notes and editable JSON are for your preparation.','Your old application records are preserved. A Closed action corrects a false Applied tick without deleting earlier timestamps from backups.']
(BATCH/'README.md').write_text('\n'.join(manifest)+'\n')
with zipfile.ZipFile(DIST/'Daniel_Spurr_Applications_2026-09-19.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in sorted(BATCH.rglob('*')):
  if p.is_file():z.write(p,p.relative_to(BATCH))
print(json.dumps({'new_pairs':len(JOBS),'old_roles':len(old),'sales_set_aside':sum(j['excluded_sales'] for j in old),'all_pairs':D['meta']['pair_count']}))
