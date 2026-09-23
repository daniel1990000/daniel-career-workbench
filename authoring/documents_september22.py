"""Role-specific short applications in the user's supplied resume design."""
import copy,csv,hashlib,html,json,re,sys,types,zipfile,shutil
from pathlib import Path
import fitz
from september17_content import CONTACT,EDUCATION,entry,outlier,tesco,websites,dissertation,COMMON_NOTES

ROOT=Path(__file__).resolve().parents[1];DIST=ROOT/'dist';BATCH=DIST/'batch_2026-09-22';QA=ROOT/'authoring/qa_september22'
if BATCH.exists():shutil.rmtree(BATCH)
BATCH.mkdir();QA.mkdir(exist_ok=True)
layout=types.ModuleType('layout22');layout.__file__=str(ROOT/'authoring/build_september17.py')
code=(ROOT/'authoring/build_september17.py').read_text().split('def load_data():')[0].replace("'17 September 2026'","'23 September 2026'")
code=code.replace("    section(c, 'Projects', y)\n    for i, item in enumerate(r['projects']):\n        y = draw_entry(c, item, y) - (6 if i < len(r['projects'])-1 else 0)\n    y -= 17","    if r['projects']:\n        section(c, 'Projects', y)\n        for i, item in enumerate(r['projects']):\n            y = draw_entry(c, item, y) - (6 if i < len(r['projects'])-1 else 0)\n        y -= 17")
exec(compile(code,layout.__file__,'exec'),layout.__dict__)
D=json.loads((DIST/'data.js').read_text().split('=',1)[1].rstrip(';\n'))

def clean(s):return s.replace('—','-').replace('–','-').replace('\u2011','-')
def route(j):
 t=(j['title']+' '+j['lane']).lower();n=j.get('noc')
 if n=='43201' or 'correctional officer' in t:return 'safety'
 if 'pharmacy assistant' in t or n=='33103':return 'pharmacy'
 if re.search('gis|geospatial|remote sensing',t):return 'gis'
 if j['career_score']>=85:return 'environment'
 if re.search('market research|insights|research analyst|research assistant|research coordinator',t):return 'research'
 if re.search('editor|proofread|publishing|writer|document specialist',t):return 'editorial'
 if j.get('blue_collar') or n in ['62010','62020','62024','72011','92024']:return 'operations'
 if re.search('recruit|talent|human resources|people.*culture',t):return 'recruitment'
 if re.search('marketing|communications|campaign|brand|public relations|account coordinator|account assistant',t) or n=='11202':return 'marketing'
 if re.search('sales|business development|account development|acquisition',t):return 'sales'
 if re.search('claims|underwrit|insurance',t):return 'insurance'
 return 'admin'

PROFILES={
'safety':('Customer Service & Operations Applicant','Customer-facing experience at Tesco and KFC, with current freelance work that requires written specifications and accurate error records. Seeking a correctional officer training route.', 'clear communication and accurate incident records'),
'pharmacy':('Pharmacy & Customer Support','Customer-service background with retail payments and stock replenishment at Tesco. Current freelance work involves checking information and documenting errors. Seeking an entry pharmacy assistant role with training.', 'customer enquiries, stock handling and accurate records'),
'environment':('Environmental Research & Sustainability','Climate-policy MSc with stakeholder-interview research, NVivo analysis and scientific-content review. Completed a 9,850-word dissertation on Blue Belt governance in St Helena. Seeking environmental research and programme support work.', 'research and clear reporting on environmental issues'),
'gis':('GIS & Environmental Research Graduate','Climate-policy MSc with academic QGIS and Google Earth Engine work. Used Sentinel-2 imagery for vegetation-change analysis and prepared cartographic outputs. Current paid work involves scientific-content review and source verification.', 'spatial data checks and clear map outputs'),
'research':('Research & Analysis Graduate','MSc graduate with academic SPSS survey analysis, stakeholder interviews and qualitative coding in NVivo. Reviews scientific content against source evidence in freelance work. Seeking research support and analysis responsibilities.', 'research checks, analysis and written summaries'),
'editorial':('Research & Editorial Support','MSc graduate and freelance scientific-content reviewer. Checks claims and citations, explains corrections and publishes an independent research project in WordPress. Seeking editorial and document support responsibilities.', 'checking written material and managing revisions'),
'operations':('Retail & Operations Support','Customer-service background with retail payments and stock replenishment at Tesco. Current work involves following project specifications and recording errors. Seeking a role with practical operations responsibilities and training.', 'day-to-day operations and customer enquiries'),
'recruitment':('Recruitment & Administrative Support','Marketing Management graduate with customer service, client website projects and academic stakeholder interviews. Current work involves checking information and documenting corrections. Seeking recruitment and team coordination responsibilities.', 'candidate communication and accurate recruitment records'),
'marketing':('Marketing & Client Project Support','Marketing Management graduate with WordPress website projects and PPC/CPA campaign work for business clients. Academic research includes SPSS survey analysis. Seeking marketing coordination and client support responsibilities.', 'campaign coordination and client communication'),
'sales':('Business Development & Client Support','Marketing Management graduate with client website projects, customer service and scientific-content review. Experience discussing business requirements and checking source information. Seeking a move into business development.', 'prospect research and conversations with prospective customers'),
'insurance':('Research & Insurance Operations Support','Marketing Management graduate with an MSc and paid scientific-content review. Checks source material and documents errors; earlier retail work involved customer queries and payments. Seeking to learn insurance operations.', 'accurate records and clear responses to customer enquiries'),
'admin':('Business & Administrative Support','Marketing Management graduate with an MSc, freelance client projects and retail customer service. Reviews written information and records corrections in current work. Seeking administrative and team support responsibilities.', 'document preparation, record checks and team coordination')}

def content(j):
 k=route(j);label,summary,focus=PROFILES[k]; raw=j['raw_research'];focus=raw.get('applicationFocus') or focus
 experience=[outlier(['Review scientific and policy-related AI content against supporting sources; flag unsupported claims and citation errors.','Record findings and explain corrections to project leads across assignments with different specifications.'])]
 if k in ['operations','safety']:experience=[tesco(),entry('KFC | Dartford, UK','Team Member','2020 - 2022',['Worked in food service and served customers as part of the restaurant team.']),outlier(['Follow project specifications, review written material and document errors for project leads.'])]
 elif k in ['admin','recruitment','insurance','sales','pharmacy']:experience.append(tesco())
 if k=='gis':projects=[entry('Satellite vegetation-change analysis',"Academic project | King's College London",'2024',['Used Sentinel-2 median composites in Google Earth Engine to compare vegetation conditions in Halytsyniv Forest, Ukraine, for October 2021 and October 2022.','Used NDVI and NBR comparisons and prepared map outputs in QGIS.'])]
 elif k in ['environment','research']:projects=[dissertation(),entry('Survey data analysis','Academic coursework','',['Used SPSS for crosstabulations and Chi-Square tests on climate-attitude survey data; assessed survey methods and presented findings.'])]
 elif k=='editorial':projects=[entry('Sahel Futures','Founder and Editor | Independent research project','2026 - present',['Publish AI-assisted research on West African governance and resource politics; check source claims and document evidence limits.']),dissertation()]
 elif k in ['operations','pharmacy','safety']:projects=[]
 else:projects=[websites(['Built WordPress websites for two established businesses, from client brief through content and launch.','Managed PPC/CPA campaign work and discussed website changes with clients.'])]
 skills=[('Tools','Word, Excel and PowerPoint; WordPress.'),('Methods','Source verification; written feedback; client briefs and customer enquiries.')]
 if k in ['environment','research']:skills=[('Research','Qualitative interviews; NVivo; policy-document analysis; academic SPSS survey analysis.'),('Tools','Word, Excel and PowerPoint; QGIS and Google Earth Engine project work.')]
 if k=='gis':skills=[('Spatial methods','QGIS; Google Earth Engine; Sentinel-2; NDVI and NBR comparisons.'),('Research','Source verification; policy-document analysis; written reporting.')]
 if k=='operations':skills=[('Operations','Stock replenishment; customer queries; cash and card payments; written handovers and review notes.')]
 if k=='pharmacy':skills=[('Customer service','Customer enquiries; cash and card payments; stock replenishment.'),('Accuracy','Source checks; written corrections; following project specifications.')]
 if k=='safety':skills=[('Communication','Customer enquiries; written feedback; clear explanations of corrections.'),('Accuracy','Follow written specifications; document and check source information.')]
 # A short, exact role introduction. Evidence stays within the supplied factual bank.
 opening=f"I'm applying for the {clean(j['title'])} role at {clean(j['employer'])}. "
 if k=='pharmacy':opening=f"I'm applying for the {clean(j['title'])} role at the {clean(j['location'])} Shoppers Drug Mart. " if j['employer']=='Shoppers Drug Mart' else opening
 bodies={
'safety':("At Tesco and KFC, I worked directly with customers and followed team procedures during busy shifts. In my current freelance role, I check information against written specifications and document errors for project leads.","That work taught me to explain things clearly and make accurate written notes. Your recruitment process includes physical and psychological tests, a medical exam, security clearance and training. I understand that I would also need First Aid, CPR and AED certification by my first day. I am based in Markham and am interested in the Toronto East placement."),
'pharmacy':("At Tesco, I handled customer enquiries, cash and card payments, and stock replenishment. I now review content at Outlier, checking information against its sources and recording errors for project leads.","The pharmacy assistant work calls for the same care with customers and details. I would follow your procedures for prescription processing and privacy, and learn your dispensing system through training. I have not worked in a dispensary before. I am based in Markham and can discuss the posted hours. My previous retail shifts also taught me to keep stock organised while serving customers."),
'environment':("I completed an MSc in Climate Change: Environment, Science & Policy at King's College London. For my dissertation, I interviewed stakeholders and analysed policy documents about Blue Belt governance in St Helena.","I coded the interviews in NVivo and wrote a 9,850-word study. At Outlier, I now review scientific and policy-related content, check the supporting sources and explain corrections to project leads. I would use that combination of environmental study and source review to support {focus}. My portfolio includes the dissertation and GIS project work, which I can discuss at interview."),
'gis':("My MSc included practical QGIS and Google Earth Engine work. I used Sentinel-2 imagery to compare vegetation conditions in Ukraine's Halytsyniv Forest, with NDVI and NBR comparisons and map outputs in QGIS.","I can explain the image selection and the limits of the comparison. My current Outlier work also involves checking scientific information and documenting errors. I would bring those habits to {focus}. My GIS experience comes from academic and independent projects, and I can show the relevant work through sciencedaniel.ca."),
'research':("My MSc dissertation involved stakeholder interviews, policy-document analysis and qualitative coding in NVivo. I organised that material into a 9,850-word study of marine governance in St Helena.","I also used SPSS for survey crosstabulations and Chi-Square tests during my degree, alongside a Marketing Management BA. At Outlier, I now check scientific claims against their sources and explain errors in written feedback. I would use those methods to support {focus}. I can discuss my own analysis and show the relevant academic work at interview."),
'editorial':("I review scientific and policy-related content at Outlier, where I check claims against sources and explain corrections in writing. I also publish Sahel Futures, an independent research project on West African governance and resource politics.","That work involves reviewing evidence and publishing in WordPress. For my MSc, I prepared a 9,850-word dissertation from interviews and policy documents. I would bring that experience to {focus}. I can share writing and research samples through sciencedaniel.ca and discuss how I check sources, handle revisions and distinguish supported claims from uncertain ones."),
'marketing':("I have a Marketing Management BA and have built WordPress websites for two business clients, from their initial brief through content and launch. That work has also included PPC/CPA campaigns and discussions about website changes.","My MSc added research methods, including survey analysis in SPSS and stakeholder interviews. At Outlier, I now review scientific content and explain corrections in writing. I would use that combination of client work and checking information to support {focus}. I can discuss the scope of my campaign work and show examples of the websites at interview."),
'sales':("I have a Marketing Management BA and have worked with two business clients on WordPress websites, including their briefs, content and revisions. Earlier work at Tesco involved customer enquiries, payments and stock replenishment.","I now review scientific content at Outlier, where I check sources and explain errors to project leads. I would use my research and customer-facing experience for {focus}. I am seeking my first dedicated business-development role, so I would need to learn your product and sales process. I can discuss the client work I have done and the way I handle questions."),
'operations':("I worked at Tesco on customer enquiries, cash and card payments, and stock replenishment. I also worked in food service at KFC, where I served customers as part of the restaurant team.","My current freelance work at Outlier involves following project specifications and recording errors in written material. I would bring my retail experience and that habit of checking instructions to {focus}. I am based in Markham and can discuss the location, shift pattern and training with you. I can also give examples of handling customer questions and keeping shop-floor stock replenished."),
'recruitment':("My background includes customer service, freelance website projects and academic stakeholder interviews. I have a Marketing Management BA and an MSc, for which I organised interviews and analysed the material in NVivo.","For two website clients, I worked through their briefs and discussed changes from content through launch. At Outlier, I now check written information and document corrections. I would use that experience to support {focus}. I am entering recruitment from research and customer-facing work, and would need to learn your systems and procedures. I can discuss the interviews and client communication I have handled."),
'insurance':("I have a Marketing Management BA and an MSc, and currently work as a freelance scientific-content reviewer at Outlier. I check supporting sources, record errors and explain the corrections needed.","My earlier Tesco role involved customer enquiries and cash and card payments. For my dissertation, I organised interview evidence and policy documents into a 9,850-word study. I would use that checking process to support {focus}. Insurance would be a new sector for me, and I can discuss the training and any licensing requirements before starting. I am based in Markham."),
'admin':("I have a Marketing Management BA and an MSc, and my current Outlier work involves checking written information and recording corrections. I handle assignments with different specifications and explain issues to project leads.","I have also built WordPress websites for two business clients, working through their briefs and revisions. Earlier work at Tesco involved customer enquiries and payments. I would use that experience to support {focus}. I use Word, Excel and PowerPoint, and can discuss the tasks I have completed with them. I am based in Markham and can discuss your working arrangements at interview.")}
 a,b=bodies[k];paras=[opening+a,b.format(focus=focus)]
 j['resume']={'label':label,'summary':summary,'experience':experience,'projects':projects,'education':['msc','ba'] if k in ['environment','gis','research','editorial'] else ['ba','msc'],'skills':skills}
 j['letter']={'greeting':'Hi,','paragraphs':paras,'closing':'Thanks for your time,'}
 return k

report=[];manifest=[]
for j in D['expansion']:
 # Retain earlier packets for already-handled entries; prepare all new/reviewable adverts.
 if not j.get('new_vacancy') and j.get('packet') and j.get('document_version')!='22 September 2026' and (j.get('done_marked_at') or j.get('initial_stage')=='Completed (user reported)'):
  j['document_note']='Earlier application files retained. Check the recorded outcome before submitting again.'
  continue
 if j['source_status']=='Search evidence only':j['packet']=False;j['initial_stage']='Verify first';continue
 k=content(j);slug=re.sub(r'[^A-Za-z0-9]+','_',j['employer']+'_'+j['title']).strip('_')[:115]
 folder=BATCH/(j['id']+'_'+slug);folder.mkdir(exist_ok=True)
 bottom=layout.resume(folder/'Daniel_Spurr_resume.pdf',j);layout.cover_letter(folder/'Daniel_Spurr_cover_letter.pdf',j)
 words=len(' '.join(j['letter']['paragraphs']).split())
 assert 85<=words<=165,(j['title'],words)
 text='\n\n'.join([j['letter']['greeting'],*j['letter']['paragraphs'],j['letter']['closing'],'Daniel Spurr'])+'\n'
 (folder/'cover_letter.txt').write_text(text)
 (folder/'editable_content.json').write_text(json.dumps({'employer':j['employer'],'title':j['title'],'resume':j['resume'],'letter':j['letter']},ensure_ascii=False,indent=2))
 notes=['# Private application notes','',j['employer']+' | '+j['title'],'','Screening decision: '+j['eligibility'],f'Priority {j["priority_score"]}/100; hiring fit {j["fit_score"]}/100; not probability.','',j['gap'],'',j['teer_note'],'','Advert: '+j['url'],'Advert evidence checked '+j['checked']+'. Application form unverified.','',*COMMON_NOTES]
 (folder/'PRIVATE_PREPARATION_NOTES.md').write_text('\n'.join(notes)+'\n')
 with zipfile.ZipFile(folder/'Daniel_Spurr_application_pair.zip','w',zipfile.ZIP_DEFLATED) as z:
  for name in ['Daniel_Spurr_resume.pdf','Daniel_Spurr_cover_letter.pdf']:z.write(folder/name,name)
 j.update(packet=True,initial_stage='Prepared' if j['eligibility']=='Consider' else 'Prepared - check conditions',resume_path=str((folder/'Daniel_Spurr_resume.pdf').relative_to(DIST)),letter_path=str((folder/'Daniel_Spurr_cover_letter.pdf').relative_to(DIST)),notes_path=str((folder/'PRIVATE_PREPARATION_NOTES.md').relative_to(DIST)),packet_zip_path=str((folder/'Daniel_Spurr_application_pair.zip').relative_to(DIST)),document_version='22 September 2026',letter_words=words)
 for typ in ['resume','cover_letter']:
  doc=fitz.open(folder/f'Daniel_Spurr_{typ}.pdf');assert len(doc)==1
  extracted=doc[0].get_text();assert 'Daniel Spurr' in extracted and 'danielspurr60@gmail.com' in extracted
  for line in doc[0].get_text('dict')['blocks']:
   if 'lines' in line:
    x0,y0,x1,y1=line['bbox'];assert x0>=30 and x1<=582 and y1<=757,(j['title'],line['bbox'])
  if not any(x['route']==k for x in report) or j['search_rank']<=3:
   doc[0].get_pixmap(matrix=fitz.Matrix(1.4,1.4)).save(QA/(j['id']+'_'+typ+'.png'))
 report.append({'id':j['id'],'route':k,'letter_words':words,'resume_bottom':bottom})
 manifest.append(j)

lines=['# Career search: 22–23 September 2026','',f'{len(D["expansion"])} distinct reviewed vacancies: {D["meta"]["expansion_new"]} new to the recovered dashboard and {D["meta"]["expansion_previous"]} prior records.',f'{len(manifest)} new resume/letter pairs. Previous files and application outcomes are preserved.','', 'A role in Verify first is a candidate lead, not confirmed eligibility. Provisional TEER classifications require a duty check. The source advert was available when checked; later application forms remain unverified. No application has been submitted.','', 'Letters use supported experience only and remain brief. Upload only the PDFs; private notes are for your own use.','', '| Priority | Employer | Role | Decision | Hiring fit | TEER | Source |','|---|---|---|---|---|---|---|']
for j in D['expansion']:lines.append(f'| {j["priority_score"]} | {j["employer"]} | {j["title"]} | {j["eligibility"]} | {j["fit_score"]} | {j.get("teer")} ({j["noc_confidence"]}) | [Advert]({j["url"]}) |')
(BATCH/'README.md').write_text('\n'.join(lines)+'\n')
with (BATCH/'ranked_vacancies.csv').open('w',newline='',encoding='utf-8-sig') as f:
 fields=['search_rank','id','employer','title','location','pay','priority_score','fit_score','career_score','eligibility','noc','teer','noc_confidence','new_vacancy','checked','deadline','requirements','gap','url','resume_path','letter_path'];w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(D['expansion'])
D['meta'].update(expansion_pairs=len(manifest),expansion_letter_min=min(x['letter_words'] for x in report) if report else 0,expansion_letter_max=max(x['letter_words'] for x in report) if report else 0)
(DIST/'data.js').write_text('window.CAREER_DATA='+json.dumps(D,ensure_ascii=False,separators=(',',':'))+';\n')
(QA/'report.json').write_text(json.dumps(report,indent=2))
with zipfile.ZipFile(DIST/'Daniel_Spurr_Applications_2026-09-22.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in BATCH.rglob('*'):
  if p.is_file() and not p.name.endswith('_pair.zip'):z.write(p,p.relative_to(BATCH))
print(json.dumps({'vacancies':len(D['expansion']),'new_pairs':len(manifest),'letter_words':[D['meta']['expansion_letter_min'],D['meta']['expansion_letter_max']],'routes':sorted(set(x['route'] for x in report))}))
