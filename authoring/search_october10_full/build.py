from pathlib import Path
import json,re,types,sys,html,csv,zipfile,copy,hashlib
import fitz
P=Path(__file__).resolve().parent;ROOT=P.parents[1];DIST=ROOT/'dist';BATCH=DIST/'batch_2026-10-10';QA=P/'qa';BATCH.mkdir(exist_ok=True);QA.mkdir(exist_ok=True)
sys.path.insert(0,str(ROOT/'authoring'))
from application_guard import validate_application
layout=types.ModuleType('current_layout');layout.__file__=str(ROOT/'authoring/build_september17.py')
exec(compile(Path(layout.__file__).read_text().split('def load_data():')[0].replace("'17 September 2026'","'10 October 2026'"),layout.__file__,'exec'),layout.__dict__)
layout.CONTACT.update(location='Toronto, ON',email='danielspurr60@gmail.com')
def ent(org,role,date,bullets):return dict(org=org,role=role,date=date,bullets=bullets)
projects={
 'web':ent('Business website projects','Freelance client work','',[
  'Built WordPress websites for two businesses, working from client briefs through content revisions and launch.',
  'Managed PPC/CPA campaign work and communicated with clients about requirements and content revisions.']),
 'msc':ent('Blue Belt governance in St Helena',"MSc dissertation | King's College London",'2024',[
  'Conducted stakeholder interviews, analysed policy documents and coded qualitative evidence in NVivo for a 9,850-word dissertation.',
  'Compared stakeholder perspectives and documentary evidence to examine governance and the use of scientific advice.']),
 'sourcing':ent('Supplier pricing & terms','Personal sourcing | Alibaba and Taobao','',[
  'Discussed pricing and terms directly with overseas suppliers for personal purchases, including communication through WeChat.']),
 'survey':ent('Survey analysis & research methods',"MSc coursework | King's College London",'2024',[
  'Used SPSS for survey tables, cross-tabulations and chi-square tests, with attention to sampling and interpretation.']),
 'sahel':ent('Sahel Futures | sahelfutures.org','Founder and Editor | Independent research project','2026 - present',[
  'Research and publish source-led analysis of governance and resource politics in West Africa on a WordPress site.',
  'Review claims and citations, explain evidence limits and revise material for clear public communication.']),
 'ai':ent('Applied AI web and game project','Independent project | sciencedaniel.ca/play','',[
  'Direct AI-assisted development, debugging and iteration of a playable web game; preparing a mobile release.',
  'Check outputs and functionality as the project changes, documenting issues and refining the experience through repeated review.']),
 'gis':ent('Forest disturbance & spatial suitability','Academic geospatial projects','2024',[
  'Used Google Earth Engine with Sentinel-2 composites, NDVI and NBR/dNBR for forest-disturbance analysis in Ukraine.',
  'Produced QGIS map output and completed weighted spatial suitability work for Virunga.'])
}
skills={
 'marketing':[['Content','WordPress; research writing; editing; client briefs and revisions; PPC/CPA knowledge.'],['Tools','PowerPoint; WordPress; academic SPSS; source and citation checks.']],
 'operations':[['Work','Information checking; documented corrections; written feedback; client communication.'],['Tools','PowerPoint; WordPress; academic SPSS survey analysis.']],
 'digital':[['Quality','Criteria-based content evaluation; source checks; written corrections; project debugging.'],['Projects','WordPress; AI-assisted web development; briefs, revisions and iterative review.']],
 'research':[['Methods','Stakeholder interviews; NVivo; SPSS; evidence synthesis; research reporting.'],['Tools','PowerPoint; source and citation checks.']],
 'environment':[['Research','Environmental policy; NVivo; SPSS; source review and evidence synthesis.'],['Geospatial','Academic QGIS; Google Earth Engine; Sentinel-2; NDVI and NBR/dNBR.']]
}
def readjs(f):return json.loads(f.read_text().split('=',1)[1].strip().rstrip(';'))
def writejs(f,n,d):f.write_text('window.'+n+'='+json.dumps(d,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')+';\n')
D=readjs(DIST/'data.js');baseline={k:copy.deepcopy(v)for k,v in D.items()if k not in ['meta','october10','october10_audit']}
rows=json.load(open(P/'curated.json')) if (P/'curated.json').exists() else json.load(open(P/'manual_curated.json'))
seen=set()
for i,r in enumerate(rows,1):
 assert r['url']not in seen,('duplicate',r['url']);seen.add(r['url']);r=copy.deepcopy(r);rows[i-1]=r
 r.update(uid=hashlib.sha256((r['employer']+'|'+r['url']).encode()).hexdigest()[:20],id=f'O10-{i:03}',kind='october10',cohort='10 October · full new search',checked='2026-10-10',batch_number=2400+i,new_vacancy=True,packet=bool(r.get('profile')),action_rank=i,score_reason='Relative effort score against documented evidence, not a hiring probability. New to the dashboard does not mean newly posted.',application_note='No application submitted. Confirm the exact vacancy, worksite and all stated conditions before sending.',initial_stage='Prepared - review conditions'if r.get('profile')else'Lead - verify first',source_type=r.get('source_type','Full advert reviewed'),teer_note='TEER/NOC and CEC eligibility are unconfirmed; title alone is insufficient.')
 r['priority_score']=round(.6*r['fit_score']+.25*r['career_score']+.15*r['practical_score']);r['decision']=r['eligibility'];r['source_urls']=[r['url']]
 folder=BATCH/r['id'];folder.mkdir(exist_ok=True)
 if r['packet']:
  r['resume']=dict(label=r['label'],summary=r['summary'],projects=[copy.deepcopy(projects[x])for x in r['projects']],skills=copy.deepcopy(r.get('skills',skills[r['profile']])),education=['ba','msc']if r['profile']in ['marketing','operations']else['msc','ba'],experience=[ent('Outlier.AI','Tier 3 Earth Science Specialist / Senior Reviewer | Freelance','Nov 2024 - present',r.get('outlier_bullets',[
   'Review scientific and policy AI outputs against source evidence and project criteria; identify factual errors, inconsistent data and unsupported citations.',
   'Document findings and explain corrections to project leads while following changing specifications across concurrent assignments.']))])
  r['letter']=dict(greeting='Hi '+r.get('greeting_team',r['employer'])+' team,',paragraphs=r.pop('letter_draft'),closing='Thanks for your time,');r['document_version']='10 October 2026 | v15';r['letter_words']=len(' '.join(r['letter']['paragraphs']).split());assert 100<=r['letter_words']<=200,(r['key'],r['letter_words'])
  validate_application(r,'resume');validate_application(r,'cover_letter');bottom=layout.resume(folder/'Daniel_Spurr_resume.pdf',r);layout.cover_letter(folder/'Daniel_Spurr_cover_letter.pdf',r)
  (folder/'cover_letter.txt').write_text('\n\n'.join([r['letter']['greeting'],*r['letter']['paragraphs'],r['letter']['closing'],'Daniel Spurr'])+'\n');(folder/'editable_content.json').write_text(json.dumps({k:r[k]for k in ['id','employer','title','resume','letter']},indent=2,ensure_ascii=False))
  for name in ['resume','cover_letter']:
   f=folder/f'Daniel_Spurr_{name}.pdf';doc=fitz.open(f);assert len(doc)==1,(r['key'],name,len(doc));txt=doc[0].get_text();assert'Toronto, ON'in txt and'danielspurr60@gmail.com'in txt;assert not re.search(r'\b(Tesco|KFC|Cineplex|XOYO|Wetherspoons|Superdrug|Tim Hortons|Wendy.s|Brands Hatch)\b',txt,re.I)
   for b in doc[0].get_text('blocks'):assert b[0]>=30 and b[2]<=582 and b[3]<760,(r['key'],b)
   r['resume_path'if name=='resume'else'letter_path']=str(f.relative_to(DIST));doc[0].get_pixmap(matrix=fitz.Matrix(1.25,1.25)).save(QA/f'{r["id"]}_{name}.png')
  with zipfile.ZipFile(folder/'Daniel_Spurr_application_pair.zip','w',zipfile.ZIP_DEFLATED)as z:
   for f in folder.glob('*.pdf'):z.write(f,f.name)
  r['packet_zip_path']=str((folder/'Daniel_Spurr_application_pair.zip').relative_to(DIST));print(r['id'],r['key'],r['letter_words'],'words, bottom',round(bottom))
 else:r.pop('letter_draft',None)
 parts=[('Decision',r['priority']+' · '+r['eligibility']),('Dates',r['posting_note']+' '+r['deadline_note']),('Pay / schedule',r['pay']+' · '+r['mode']),('Work',r['duties']),('Requirements',r['requirements']),('Relevant evidence',r['evidence']),('Check first',r['gap']),('Next action',r['next_action'])]
 body=''.join('<h2>'+html.escape(k)+'</h2><p>'+html.escape(v)+'</p>'for k,v in parts)
 (folder/'preparation_notes.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>'+html.escape(r['title'])+'</title><style>body{max-width:760px;margin:3rem auto;padding:0 1rem;font:17px/1.6 system-ui;color:#24362f}h1{line-height:1.15}h2{font-size:1.1rem}a{overflow-wrap:anywhere}</style><a href="../../index.html?view=october10">Back to search</a><h1>'+html.escape(r['title'])+'</h1><p>'+html.escape(r['employer'])+'</p>'+body+'<p><a href="'+html.escape(r['url'],quote=True)+'">Source advert</a></p><p>Private preparation notes, not employer attachments. No application submitted. TEER/CEC eligibility has not been established.</p></html>');r['notes_path']=str((folder/'preparation_notes.html').relative_to(DIST));r.pop('profile',None)
D['october10']=rows;D['meta'].update(last_updated='2026-10-10',october10_count=len(rows),october10_pairs=sum(bool(r['packet'])for r in rows));assert baseline=={k:v for k,v in D.items()if k not in ['meta','october10','october10_audit']};writejs(DIST/'data.js','CAREER_DATA',D)
updates={'checked_date':'2026-10-10','records':{r['uid']:dict(state=r['state'],reason=r.get('vacancy_reason',r['posting_note']+' Final submission has not been tested.'),checked_date='2026-10-10',evidence_url=r['url'],method='manual_full_ad_review')for r in rows}};writejs(DIST/'search-october10-data.js','OCTOBER10_AUDIT',updates)
(P/'selected.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False))
fields=['id','employer','title','priority','eligibility','pay','mode','posted_date','deadline','posting_note','deadline_note','gap','next_action','url','resume_path','letter_path']
with (BATCH/'manifest.csv').open('w',newline='')as f:w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rows)
print('Total cohort',len(rows),'pairs',sum(bool(r['packet'])for r in rows))
