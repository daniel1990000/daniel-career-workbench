import copy,hashlib,json,re,zipfile
from pathlib import Path
import fitz
from september19_more_content import JOBS
from september17_content import CONTACT,EDUCATION,COMMON_NOTES,outlier,tesco,websites,dissertation,entry
from short_cover_letters import SHORT
import build_september17 as layout
ROOT=Path(__file__).resolve().parents[1];DIST=ROOT/'dist';BATCH=DIST/'batch_2026-09-19';QA=ROOT/'authoring/qa_september19_more';QA.mkdir(exist_ok=True)
source=(ROOT/'authoring/build_september17.py').read_text().split('def load_data():')[0].replace("'17 September 2026'","'19 September 2026'")
exec(compile(source,str(ROOT/'authoring/build_september17.py'),'exec'),layout.__dict__)
D=json.loads((DIST/'data.js').read_text().split('=',1)[1].rstrip(';\n'));P=json.loads((DIST/'pr-data.js').read_text().split('=',1)[1].rstrip(';\n'))
old=[j for k in ['jobs','history','held','completed','imports','additions'] for j in D.get(k,[])]
prior15=[j for j in D['weekend'] if int(j['id'])<=176]
assert len(prior15)==15
allold=old+prior15+P['jobs'];norm=lambda s:re.sub(r'[^a-z0-9]','',s.lower())
oldkeys={(norm(j.get('employer','')),norm(j.get('title',''))) for j in allold};oldlinks={(j.get('url') or '').split('?')[0].rstrip('/') for j in allold}
report=[]
def render_and_check(j,which):
 for key in which:
  (layout.cover_letter if key=='letter_path' else layout.resume)(DIST/j[key],j)
  doc=fitz.open(DIST/j[key]);assert len(doc)==1
  text=doc[0].get_text();assert CONTACT['email'] in text and CONTACT['phone'] in text and '\ufffd' not in text
  for b in doc[0].get_text('dict')['blocks']:
   for ln in b.get('lines',[]):
    for s in ln['spans']:
     x0,y0,x1,y1=s['bbox'];assert x0>=35 and x1<=577 and y0>=27 and y1<=760,(j['id'],s)
  doc[0].get_pixmap(matrix=fitz.Matrix(1.25,1.25)).save(QA/(j['id']+'_'+key+'.png'))
  (QA/(j['id']+'_'+key+'.txt')).write_text(text)
 words=len(' '.join(j['letter']['paragraphs']).split());assert 95<=words<=150,(j['id'],words)
 report.append(dict(id=j['id'],employer=j['employer'],cover_words=words,checked=list(which)))
def pack(j):
 folder=DIST/Path(j['resume_path']).parent
 (folder/'editable_content.json').write_text(json.dumps(dict(contact=CONTACT,education=EDUCATION,resume=j['resume'],cover_letter=j['letter']),ensure_ascii=False,indent=2)+'\n')
 with zipfile.ZipFile(DIST/j['packet_zip_path'],'w',zipfile.ZIP_DEFLATED) as z:
  for key in ['resume_path','letter_path']+(['application_combined_path'] if j.get('application_combined_path') else []):z.write(DIST/j[key],Path(j[key]).name)
for j in prior15:
 folder=DIST/Path(j['resume_path']).parent;content=json.loads((folder/'editable_content.json').read_text())
 j['resume']=content['resume'];j['letter']=dict(greeting='Dear hiring team,',paragraphs=SHORT[j['id']],closing='Thanks for your time,')
 render_and_check(j,['letter_path']);pack(j);j.pop('resume');j.pop('letter')
for number,j in enumerate(copy.deepcopy(JOBS),177):
 assert (norm(j['employer']),norm(j['title'])) not in oldkeys
 assert j['url'].split('?')[0].rstrip('/') not in oldlinks
 theme=j.pop('theme');summary=j.pop('summary');paragraphs=j.pop('letter')
 j.update(id=str(number),batch_number=number,uid=hashlib.sha256((j['employer']+'|'+j['url']).encode()).hexdigest()[:20],kind='weekend',cohort='19 September further additions',checked='2026-09-19',initial_stage='Prepared',packet=True,fit_score=sum(j['score_parts']),excluded_sales=False)
 j.setdefault('source_type','Individual employer advert on LinkedIn' if 'linkedin.com' in j['url'] else 'Individual advert on Jobs.ca')
 j.setdefault('source_status','Advert readable / later application screens unverified')
 j.setdefault('form_note','Individual advert read on 19 September and an Apply entry point was displayed. Later application screens are unverified; use Closed if unavailable.')
 j['priority']='Start here' if j['fit_score']>=78 else 'Next' if j['fit_score']>=70 else 'Selective'
 j['score_reason']=f"Requirements {j['score_parts'][0]}/40; evidence {j['score_parts'][1]}/30; tools {j['score_parts'][2]}/20; practical fit {j['score_parts'][3]}/10. Read the specific gap before investing time."
 j['teer_note']='Not classified in this search. A coordinator or analyst title does not establish TEER or PR eligibility; the actual duties and employment arrangement need checking.'
 exp=[outlier(['Review scientific and policy-related AI content against supporting sources; identify unsupported claims and citation errors.','Record findings and explain corrections to project leads across concurrent assignments.']),tesco()]
 if theme=='research':projects=[dissertation(),entry('Survey data analysis','Academic coursework','',['Used SPSS for crosstabulations, Chi-Square tests and hypothesis testing; presented quantitative findings.'])]
 elif theme=='marketing':projects=[websites(),entry('Survey data analysis','Academic coursework','',['Analysed survey responses using SPSS, including crosstabulations and Chi-Square tests.'])]
 else:projects=[websites(),dissertation()]
 label='Environmental Policy & Research Graduate' if theme in ['research','energy'] else 'Marketing & Research Graduate' if theme in ['marketing','editorial'] else 'Business Operations & Client Support'
 skills=[('Research and review','Source verification; issue documentation; stakeholder interviews; NVivo; academic SPSS analysis.'),('Tools and communication','Word, Excel and PowerPoint; WordPress; client briefs and revisions; customer enquiries.')]
 j['resume']=dict(label=label,summary=summary,experience=exp,projects=projects,education=['msc','ba'] if theme in ['research','energy'] else ['ba','msc'],skills=skills)
 j['letter']=dict(greeting='Dear hiring team,',paragraphs=paragraphs,closing='Thanks for your time,')
 j['folder']=str(number)+'_'+re.sub(r'[^A-Za-z0-9]+','_',j['employer']+'_'+j['title']).strip('_')[:105]
 folder=BATCH/j['folder'];folder.mkdir(exist_ok=True)
 for key,name in [('resume_path','Daniel_Spurr_resume.pdf'),('letter_path','Daniel_Spurr_cover_letter.pdf'),('notes_path','PRIVATE_PREPARATION_NOTES.md'),('packet_zip_path','Daniel_Spurr_application_pair.zip')]:j[key]=str((folder/name).relative_to(DIST))
 j['document_version']='2026-09-19 | '+j['id']+' | short cover'
 render_and_check(j,['resume_path','letter_path'])
 if j['employer']=='Equal Routes':
  j['application_combined_path']=str((folder/'Daniel_Spurr_combined_application.pdf').relative_to(DIST));doc=fitz.open()
  for key in ['letter_path','resume_path']:
   with fitz.open(DIST/j[key]) as src:doc.insert_pdf(src)
  doc.save(DIST/j['application_combined_path']);assert len(doc)==2
  j['missing_attachment']='Attach your MSc dissertation separately as the requested research sample. The combined PDF contains the letter and CV only.'
 notes=['# '+j['id']+' | '+j['employer']+' | '+j['title'],'Checked 19 September 2026. Prepared, not submitted.',j['url'],j['pay'],j['mode'],j['requirements'],j['gap'],j['score_reason'],j['form_note'],j.get('application_note',''),j['teer_note']]
 if j['employer']=='Equal Routes':notes+=['Research sample: use your actual MSc dissertation, https://sciencedaniel.ca/wp-content/uploads/2025/04/PGTDissertation_CC_DanielSpurr.pdf . It is not embedded in this pack. Confirm the sample is primarily your own work as requested by the employer.']
 (DIST/j['notes_path']).write_text('\n\n'.join(notes+COMMON_NOTES)+'\n')
 pack(j);j.pop('resume');j.pop('letter');prior15.append(j)
D['weekend']=prior15;D['meta']['weekend_count']=len(prior15);D['meta']['pair_count']=len([j for j in old+prior15 if j.get('packet') and j.get('batch_number')]);D['meta']['done_baseline_note']='Older unresolved roles moved to Done on 19 September at user request; saved Applied and Closed statuses take precedence.'
(DIST/'data.js').write_text('window.CAREER_DATA='+json.dumps(D,ensure_ascii=False,separators=(',',':'))+';\n')
(ROOT/'authoring/published_september19_more.json').write_text(json.dumps(D,ensure_ascii=False,indent=2)+'\n')
(ROOT/'authoring/september19_more_jobs.json').write_text(json.dumps(prior15[15:],ensure_ascii=False,indent=2)+'\n')
(ROOT/'authoring/qa_september19_more/report.json').write_text(json.dumps(report,indent=2)+'\n')
manifest=['# Weekend applications: 19 September 2026','',f'{len(prior15)} numbered application pairs: the original 15 plus 10 further roles. All 25 cover letters are now brief, around 100-150 words.','', 'Individual adverts were read on 19 September. The existence of a readable advert does not confirm every later application screen. Email instructions are provided where specified. No applications have been sent.','', 'The score is documented fit, not a percentage chance of being hired. Start with the higher scores and read the gaps. No TEER or PR outcome is assumed.','', '| Folder | Employer | Role | Score | Source |','|---|---|---|---|---|']
for j in prior15:manifest.append(f"| {j['id']} | {j['employer']} | {j['title']} | {j['fit_score']} | [Advert]({j['url']}) |")
manifest+=['','Folders 177-186 are the 10 further additions. Folders 162-176 preserve the original 15; their letters were shortened.','For Equal Routes, upload/email the combined CV-and-letter PDF and attach your dissertation research sample separately.','Canadian Cancer Society also requests salary expectations. Supply your own in the application; none has been guessed.','Upload only employer-facing PDFs. Private notes and editable JSON stay with you.','Older dashboard roles are Done unless already marked Applied or Closed. Done is not evidence of submission.']
(BATCH/'README.md').write_text('\n'.join(manifest)+'\n')
with zipfile.ZipFile(DIST/'Daniel_Spurr_Applications_2026-09-19.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in sorted(BATCH.rglob('*')):
  if p.is_file():z.write(p,p.relative_to(BATCH))
with zipfile.ZipFile(DIST/'Daniel_Spurr_10_More_Applications_2026-09-19.zip','w',zipfile.ZIP_DEFLATED) as z:
 for j in prior15[15:]:
  for p in sorted((BATCH/j['folder']).iterdir()):
   if p.is_file():z.write(p,p.relative_to(BATCH))
 z.write(BATCH/'README.md','README.md')
print(json.dumps({'new':10,'weekend_total':len(prior15),'letters_shortened':15,'cover_words_min':min(r['cover_words'] for r in report),'cover_words_max':max(r['cover_words'] for r in report),'all_prepared_pairs':D['meta']['pair_count']}))
