from pathlib import Path
import json,re,hashlib,types,sys,html,csv,zipfile,copy
import fitz
P=Path(__file__).resolve().parent;ROOT=P.parents[1];DIST=ROOT/'dist';BATCH=DIST/'batch_2026-10-06';QA=P/'qa';QA.mkdir(exist_ok=True)
sys.path.insert(0,str(ROOT/'authoring'))
layout=types.ModuleType('current_layout');layout.__file__=str(ROOT/'authoring/build_september17.py');exec(compile(Path(layout.__file__).read_text().split('def load_data():')[0].replace("'17 September 2026'","'6 October 2026'"),layout.__file__,'exec'),layout.__dict__);layout.CONTACT['location']='Toronto, ON'
from application_guard import validate_application
def readjs(f):return json.loads(f.read_text().split('=',1)[1].strip().rstrip(';'))
def writejs(f,n,d):f.write_text('window.'+n+'='+json.dumps(d,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')+';\n')
def ent(org,role,date,bullets):return dict(org=org,role=role,date=date,bullets=bullets)
web=ent('Business website projects','Freelance client work','',[
 'Built WordPress websites for two businesses, working from client briefs through content revisions and launch.',
 'Communicated with clients about requirements and changes; applied marketing and website-content knowledge to the work.'])
msc=ent('Blue Belt governance in St Helena',"MSc dissertation | King's College London",'2024',[
 'Conducted stakeholder interviews, analysed policy documents and coded qualitative evidence in NVivo for a 9,850-word dissertation.',
 'Compared stakeholder perspectives and documentary evidence to examine governance and the use of scientific advice.'])
survey=ent('Survey analysis & research methods',"MSc coursework | King's College London",'2024',[
 'Used SPSS for survey tables, cross-tabulations and chi-square tests, with attention to sampling and interpretation.'])
sahel=ent('Sahel Futures','Independent research publication | Founder / Editor','Jul 2026 - present',[
 'Develop AI-assisted research and editorial work on governance, resources and political developments in West Africa.',
 'Research source material and review claims, structure and wording for publication.'])
ai=ent('Applied AI project','Independent game development','',[
 'Building an AI-assisted game at sciencedaniel.ca/play and preparing a mobile launch; use iterative development and review to improve the project.'])
profiles={
 'research':dict(label='Research Methods & Evidence Review',summary='Research MSc graduate with stakeholder interviews, NVivo analysis and SPSS survey coursework. Paid scientific AI evaluation and senior review at Outlier since 2024, checking sources and data consistency and documenting corrections.',projects=[msc,survey],skills=[['Methods','Stakeholder interviews; NVivo; SPSS; evidence synthesis; research reporting.'],['Tools','Excel; Word; PowerPoint; source and citation checks.']]),
 'environment':dict(label='Environmental Research & Data Quality',summary='MSc in Climate Change: Environment, Science and Policy, with a business degree and paid scientific AI review. Experience analysing qualitative and survey evidence, checking sources and explaining findings in clear written work.',projects=[msc,survey],skills=[['Analysis','Policy research; SPSS; NVivo; data-quality review; evidence synthesis.'],['Tools','Excel; Word; PowerPoint; academic QGIS and Google Earth Engine.']]),
 'marketing':dict(label='Marketing, Content & Quality Review',summary='Marketing Management graduate with two business website projects and independent research/editorial work. Paid scientific AI review at Outlier, checking accuracy, documenting changes and working to detailed specifications.',projects=[web,sahel],skills=[['Marketing','WordPress; content development; PPC/CPA knowledge; client briefs and revisions.'],['Analysis','Excel; Word; PowerPoint; SPSS survey analysis; source verification.']]),
 'operations':dict(label='Business, Research & Project Support',summary='Business graduate and research MSc with paid scientific AI review and practical client website projects. Experience checking information, documenting corrections, communicating with clients and managing concurrent assignments.',projects=[web,survey],skills=[['Work','Information quality; written feedback; research; client communication; documentation.'],['Tools','Excel; Word; PowerPoint; WordPress; SPSS.']]),
 'digital':dict(label='Digital Projects & Information Quality',summary='Business graduate with practical WordPress client projects and paid scientific AI evaluation. Experience clarifying requirements, working through revisions and checking information carefully against sources and project criteria.',projects=[web,ai],skills=[['Digital','WordPress; applied AI tools; client briefs; website content and revisions.'],['Information','Excel; Word; PowerPoint; source checking; clear written feedback.']])}
D=readjs(DIST/'data.js');baseline={k:copy.deepcopy(v)for k,v in D.items()if k not in ['meta','october06','october06_audit']};old=[r for r in D['october06']if int(r['id'].split('-')[1])<=5];rows=json.load(open(P/'curated.json'))
for i,r in enumerate(rows,6):
 r.update(uid=hashlib.sha256((r['employer']+'|'+r['url']).encode()).hexdigest()[:20],id=f'O06-{i:03}',kind='october06',cohort='6 October · expanded search',checked='2026-10-06',batch_number=2100+i,new_vacancy=True,packet=bool(r['profile']),action_rank=i,score_reason='Relative effort score against documented evidence, not a hiring probability. New to the dashboard is separate from employer posting freshness.',application_note='No application submitted. Review the exact advert, eligibility and any stated conditions before sending.',initial_stage='Prepared - review conditions'if r['profile']else'Lead - verify first',source_type='Full advert reviewed in expanded search')
 if r['key']in ['hitachi','global','metergy','uhn-digital','extend-hr','paarizaat','across']:r['eligibility']='Verify first';r['priority']='Conditional'
 if r['key']in ['uhn-clerical','rise']:r['priority']='Optional income'
 if r['key']=='michener':r['posted_date']='2026-09-28';r['posting_note']='Employer ATS release date: 28 September 2026. Closing 14 October. New to this dashboard.'
 if r['key']=='metergy':r['pay']='CAD $60,000–$75,000/year';r['posting_note']='Employer API lists the original creation date as 20 May 2026. Active advert retrieved 6 October; this is newly discovered here, not a fresh October posting.'
 if r['key']=='clio-onboard':r['deadline']='2026-10-08';r['deadline_note']='Workday API endDate is 9 October; use 8 October as the conservative local application target and confirm in the form.'
 r['priority_score']=round(.6*r['fit_score']+.25*r['career_score']+.15*r['practical_score']);r['decision']=r['eligibility'];r['source_urls']=[r['url']]
 folder=BATCH/r['id'];folder.mkdir(exist_ok=True)
 if r['packet']:
  profile=copy.deepcopy(profiles[r['profile']]);profile['experience']=[ent('Outlier.AI','Tier 3 Earth Science Specialist / Senior Reviewer | Freelance','Nov 2024 - present',[
    'Review scientific and policy AI outputs against source evidence and project criteria; identify factual errors, inconsistent data and unsupported citations.',
    'Document review findings and explain corrections to project leads while following changing specifications across concurrent assignments.'])];profile['education']=['msc','ba']
  r['resume']=profile;r['letter']=dict(greeting='Hi '+r['employer'].split(' · ')[0]+' team,',paragraphs=r.pop('letter_draft'),closing='Thanks for your time,');r['document_version']='6 October 2026 | v15 | expanded search';r['letter_words']=len(' '.join(r['letter']['paragraphs']).split());assert 100<=r['letter_words']<=200,(r['key'],r['letter_words'])
  validate_application(r,'resume');validate_application(r,'cover_letter');bottom=layout.resume(folder/'Daniel_Spurr_resume.pdf',r);layout.cover_letter(folder/'Daniel_Spurr_cover_letter.pdf',r)
  (folder/'cover_letter.txt').write_text('\n\n'.join([r['letter']['greeting'],*r['letter']['paragraphs'],r['letter']['closing'],'Daniel Spurr'])+'\n');(folder/'editable_content.json').write_text(json.dumps({k:r[k]for k in ['id','employer','title','resume','letter']},indent=2,ensure_ascii=False))
  for name in ['resume','cover_letter']:
   f=folder/f'Daniel_Spurr_{name}.pdf';doc=fitz.open(f);assert len(doc)==1,(r['key'],name,len(doc));txt=doc[0].get_text();assert'Toronto, ON'in txt and'danielspurr60@gmail.com'in txt;assert not re.search(r'\b(Tesco|KFC|Cineplex|XOYO|Wetherspoons|Superdrug|Tim Hortons|Nature)\b',txt,re.I)
   for b in doc[0].get_text('blocks'):assert b[0]>=30 and b[2]<=582 and b[3]<760,(r['key'],b)
   r['resume_path'if name=='resume'else'letter_path']=str(f.relative_to(DIST));doc[0].get_pixmap(matrix=fitz.Matrix(1.25,1.25)).save(QA/f'{r["id"]}_{name}.png')
  with zipfile.ZipFile(folder/'Daniel_Spurr_application_pair.zip','w',zipfile.ZIP_DEFLATED)as z:
   for f in folder.glob('*.pdf'):z.write(f,f.name)
  r['packet_zip_path']=str((folder/'Daniel_Spurr_application_pair.zip').relative_to(DIST));print(r['id'],r['key'],r['letter_words'],'words, bottom',round(bottom))
 else:r.pop('letter_draft',None)
 parts=[('Decision',r['priority']+' · '+r['eligibility']),('Dates',r['posting_note']+' '+r['deadline_note']),('Pay / schedule',r['pay']+' · '+r['mode']),('Work',r['duties']),('Requirements',r['requirements']),('Relevant evidence',r['evidence']),('Check first',r['gap']),('Next action',r['next_action'])]
 body=''.join('<h2>'+html.escape(k)+'</h2><p>'+html.escape(v)+'</p>'for k,v in parts)
 (folder/'preparation_notes.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>'+html.escape(r['title'])+'</title><style>body{max-width:760px;margin:3rem auto;padding:0 1rem;font:17px/1.6 system-ui;color:#24362f}h1{line-height:1.15}h2{font-size:1.1rem}a{overflow-wrap:anywhere}</style><a href="../../index.html?view=october06">Back to search</a><h1>'+html.escape(r['title'])+'</h1><p>'+html.escape(r['employer'])+'</p>'+body+'<p><a href="'+html.escape(r['url'],quote=True)+'">Source advert</a></p><p>Private preparation notes, not employer attachments. No application submitted. TEER/CEC eligibility has not been established for this role.</p></html>');r['notes_path']=str((folder/'preparation_notes.html').relative_to(DIST));r.pop('profile',None)
priority=['michener','treow','klick-media','hitachi','bmo-client','clio-onboard','city-audit','aviva','metergy','unity1','global','tandt','uhn-digital','isaac-ops','extend-hr','paarizaat','across','unity2','rise','uhn-clerical']
allrows=old+rows
for r in allrows:r['action_rank']=priority.index(r['key'])if r['key']in priority else 100+allrows.index(r)
D['october06']=allrows;D['meta'].update(last_updated='2026-10-06',october06_count=len(allrows),october06_pairs=sum(bool(r['packet'])for r in allrows),october06_expanded_added=len(rows));assert baseline=={k:v for k,v in D.items()if k not in ['meta','october06','october06_audit']};writejs(DIST/'data.js','CAREER_DATA',D)
updates={'checked_date':'2026-10-06','records':{r['uid']:dict(state=r['state'],reason=r['vacancy_reason'],checked_date='2026-10-06',evidence_url=r['url'],method='manual_full_ad_review')for r in allrows}};writejs(DIST/'search-october06-data.js','OCTOBER06_AUDIT',updates)
(P/'selected.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False))
fields=['id','employer','title','priority','eligibility','pay','mode','posted_date','deadline','posting_note','deadline_note','gap','next_action','url','resume_path','letter_path']
with (BATCH/'manifest.csv').open('w',newline='')as f:w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(allrows)
print('Total cohort',len(allrows),'pairs',sum(bool(r['packet'])for r in allrows),'new extension',len(rows))
