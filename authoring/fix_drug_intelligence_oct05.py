from pathlib import Path
import json,sys,types,zipfile,shutil,re
import fitz
ROOT=Path(__file__).resolve().parents[1]; DIST=ROOT/'dist'
sys.path.insert(0,str(ROOT/'authoring'))
layout=types.ModuleType('layout');layout.__file__=str(ROOT/'authoring/build_september17.py')
code=Path(layout.__file__).read_text().split('def load_data():')[0].replace("'17 September 2026'","'5 October 2026'")
exec(compile(code,layout.__file__,'exec'),layout.__dict__)
layout.CONTACT['location']='Toronto, ON'
def ent(org,role,date,bullets):return dict(org=org,role=role,date=date,bullets=bullets)
r=dict(label='Research, Data Analysis & AI Evaluation',summary='AI evaluator and senior reviewer at Outlier since 2024, with a Marketing Management BA and a research MSc. Experience in survey analysis, stakeholder interviews and source validation, alongside hands-on AI-assisted product development.',experience=[ent('Outlier.AI','Tier 3 Earth Science Specialist / Senior Reviewer | Freelance','Nov 2024 - present',[
'Evaluate scientific and policy AI outputs against source evidence and project criteria; identify factual errors, inconsistent data and unsupported citations.',
'Document review findings and explain corrections to project leads across concurrent assignments with different specifications and deadlines.',
'Contributed question creation and peer review to Humanity’s Last Exam, an expert-level AI evaluation benchmark.'])],projects=[
ent('Survey analysis & stakeholder research',"MSc research | King's College London",'2024',[
'Analysed survey data in SPSS using demographic tables, charts, cross-tabulations and chi-square tests; assessed sampling and data-quality limitations.',
'Conducted stakeholder interviews and coded evidence in NVivo for a 9,850-word dissertation on Blue Belt governance in St Helena.']),
ent('Applied AI & web development','Independent projects and freelance client work','',[
'Use AI workflows to develop and iterate web applications, including a playable browser game at sciencedaniel.ca/play; preparing its mobile-store release.',
'Built WordPress websites for two businesses, working from client briefs through revisions and launch; managed PPC/CPA campaign work.'])],education=['ba','msc'],skills=[['Analysis','SPSS; NVivo; source verification; survey methods; research reporting.'],['Tools','Excel; PowerPoint; WordPress; AI-assisted research and development.']])
l=dict(greeting='Hi Drug Intelligence team,',paragraphs=[
"I'm applying for your Business Analyst role. I bring paid AI evaluation work at Outlier, a Marketing Management BA and an MSc with survey analysis and stakeholder interviews. At Outlier, I review scientific outputs against source evidence, check data consistency and explain corrections to project leads across concurrent assignments. I also contributed question creation and peer review to Humanity’s Last Exam.",
"During my MSc, I analysed survey data in SPSS with cross-tabulations and chi-square tests, and conducted stakeholder interviews for my dissertation. That experience is relevant to your work gathering interview evidence, validating datasets and presenting research findings. I use Excel and PowerPoint, and use AI workflows in my own research and development projects, including a playable browser game. I'd bring that combination of research judgement and practical technology experience to your healthcare market-research team."],closing='Thanks for your time,')
j=dict(id='195',employer='Drug Intelligence',title='Business Analyst',resume=r,letter=l)
out=ROOT.parent/'output/Drug_Intelligence';out.mkdir(parents=True,exist_ok=True)
print('resume bottom',layout.resume(out/'Daniel_Spurr_resume.pdf',j));layout.cover_letter(out/'Daniel_Spurr_cover_letter.pdf',j)
(out/'cover_letter.txt').write_text('\n\n'.join([l['greeting'],*l['paragraphs'],l['closing'],'Daniel Spurr'])+'\n')
(out/'editable_content.json').write_text(json.dumps(j,indent=2,ensure_ascii=False))
for name in ['resume','cover_letter']:
 doc=fitz.open(out/f'Daniel_Spurr_{name}.pdf');assert len(doc)==1
 txt=doc[0].get_text();assert not re.search('Tesco|Cineplex|Markham',txt,re.I)
 assert 'Outlier' in txt
 doc[0].get_pixmap(matrix=fitz.Matrix(1.5,1.5)).save(out/f'{name}.png')
 for b in doc[0].get_text('blocks'):assert b[0]>=30 and b[2]<=582 and b[3]<760,b
with zipfile.ZipFile(out/'Daniel_Spurr_application_pair.zip','w',zipfile.ZIP_DEFLATED) as z:
 for n in ['Daniel_Spurr_resume.pdf','Daniel_Spurr_cover_letter.pdf']:z.write(out/n,n)
# Replace both existing role-specific routes so bookmarked files and both dashboard cohorts agree.
for target in DIST.glob('batch_*/195_Drug_Intelligence_Business_Analyst'):
 for n in ['Daniel_Spurr_resume.pdf','Daniel_Spurr_cover_letter.pdf','cover_letter.txt','editable_content.json','Daniel_Spurr_application_pair.zip']:shutil.copy2(out/n,target/n)
# Preserve identity, history and application stage.
p=DIST/'data.js'; d=json.loads(p.read_text().split('=',1)[1].rstrip(';\n'))
for group in d.values():
 if not isinstance(group,list):continue
 for row in group:
  if row.get('id')=='195' and row.get('employer')=='Drug Intelligence':
   row.update(resume=r,letter=l,document_version='5 October 2026 | research and AI experience revision',letter_words=len(' '.join(l['paragraphs']).split()),evidence='Paid Outlier AI evaluation and senior review since November 2024; HLE question creation and peer review; SPSS survey analysis; stakeholder interviews and NVivo; Marketing BA; applied AI development.',document_note='Rewritten for healthcare market research on 5 October 2026. AI evaluation, survey analysis and interviews lead the application.',application_note='Apply through the current employer route and complete both required assessment stages yourself: https://assessment.predictiveindex.com/bo/5PWK/DI_Business_Analyst_2026 . Documents prepared; no application submitted.')
p.write_text('window.CAREER_DATA='+json.dumps(d,ensure_ascii=False,separators=(',',':'))+';\n')
# Refresh role entries embedded in downloadable batch archives without modifying other roles.
for archive in DIST.glob('*.zip'):
 with zipfile.ZipFile(archive) as z:
  names=z.namelist();matches=[n for n in names if '195_Drug_Intelligence_Business_Analyst/' in n and (out/Path(n).name).is_file() and not n.endswith('.png')]
  if not matches:continue
  temp=archive.with_suffix('.tmp')
  with zipfile.ZipFile(temp,'w',zipfile.ZIP_DEFLATED) as dest:
   for info in z.infolist():dest.writestr(info,(out/Path(info.filename).name).read_bytes() if info.filename in matches else z.read(info.filename))
 temp.replace(archive)
print('Updated role 195 PDFs, editable content, both dashboard records and containing archives.')
