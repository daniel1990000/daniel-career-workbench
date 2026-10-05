"""Remove excluded employment from downloadable applications; fully rewrite CMI."""
from pathlib import Path
import json,re,copy,sys,types,zipfile,shutil,hashlib,collections
import fitz
ROOT=Path(__file__).resolve().parents[1];DIST=ROOT/'dist';WORK=ROOT.parent;QA=ROOT/'authoring/qa_oct05_cleanup';QA.mkdir(exist_ok=True)
sys.path.insert(0,str(ROOT/'authoring'))
ns={'__file__':str(ROOT/'authoring/build_september17.py')}
code=Path(ns['__file__']).read_text().split('def load_data():')[0].replace("'17 September 2026'","'5 October 2026'")
exec(compile(code,'layout','exec'),ns);ns['CONTACT']['location']='Toronto, ON'
BAD=re.compile(r'\b(?:Tesco|KFC|Cineplex|XOYO|Wetherspoons|Superdrug|Tim Hortons|Wendy.s|Brands Hatch)\b',re.I)
PAST=re.compile(r'(?:retail (?:experience|background|payments|stock|shifts|service)|(?:food.service|restaurant|hospitality|customer.service|customer-facing|service|stock.handling) (?:experience|background|work)|cash.?and.?card|cash/card|stock replenishment|checkout|barback|bartend)',re.I)
ANON=re.compile(r'customer.service|customer-facing|shop.floor|retail|food.service|busy service team|service background|restaurant experience|stock.related service|stock replenished|service experience|service shifts',re.I)
def norm(s):return str(s).replace('—','-').replace('–','-').replace('‑','-').replace('Markham-based','Toronto-based').replace('based in Markham','based in Toronto').replace('live in Markham','live in Toronto')
def entry(org,role,date,bullets):return dict(org=org,role=role,date=date,bullets=bullets)
OUTLIER=entry('Outlier.AI','Tier 3 Earth Science Specialist / Senior Reviewer | Freelance','Nov 2024 - present',[
'Evaluate scientific and policy AI outputs against source evidence and project criteria; identify factual errors, inconsistent data and unsupported citations.',
'Explain corrections to project leads and document findings across concurrent assignments with different specifications and deadlines.'])
WEB=entry('Business website projects','Freelance client work','',[
'Built WordPress websites for two established businesses, from client briefs through content, revisions and launch; managed PPC/CPA campaign work.'])
RESEARCH=entry('Blue Belt governance in St Helena',"MSc dissertation | King's College London",'2024',[
'Conducted stakeholder interviews, analysed policy documents and coded evidence in NVivo for a 9,850-word dissertation.'])
AI=entry('AI-assisted application development','Independent projects','2026',[
'Use AI workflows to develop and iterate web applications, including a playable browser game at sciencedaniel.ca/play; preparing its mobile-store release.'])
CMI_R=dict(label='Business Operations & AI Evaluation',summary='Marketing Management BA and climate-change MSc graduate with paid AI evaluation and senior review experience since 2024. Delivered business website projects and use AI workflows to develop applications. Seeking to apply analytical judgement and project ownership in metal-recycling operations.',experience=[copy.deepcopy(OUTLIER)],projects=[
entry('Business websites & applied AI','Freelance client work and independent projects','',[
'Built WordPress websites for two businesses, working through client requirements and revisions to launch; managed PPC/CPA campaign work.',
'Develop and iterate applications with AI tools, including a playable browser game at sciencedaniel.ca/play. Direct feature changes and review the resulting behaviour.']),
entry('Product sourcing','Personal / commercial project','',[
'Sourced products through Alibaba and Taobao and negotiated pricing and terms with suppliers through WeChat.']),
entry('Research & data analysis',"MSc coursework and dissertation | King's College London",'2024',[
'Analysed survey data in SPSS using cross-tabulations, chi-square tests and charts. Conducted stakeholder interviews and analysed evidence in NVivo.'])],education=['ba','msc'],skills=[['Analysis','Evidence validation; issue documentation; SPSS; NVivo; research reporting.'],['Business & tools','Client briefs and revisions; supplier communication; Excel; PowerPoint; WordPress; applied AI workflows.']])
CMI_R['projects']=CMI_R['projects'][:2]
CMI_R['skills'][0][1]='Evidence validation; issue documentation; SPSS survey analysis; NVivo stakeholder research.'
CMI_R['experience'][0]['bullets'].append('Contributed question creation and peer review to Humanity’s Last Exam, an expert-level AI evaluation benchmark.')
CMI_L=dict(greeting='Hi CMI team,',paragraphs=[
"I'm applying for your Operations Leadership Trainee programme. I have a Marketing Management BA, an MSc in Climate Change and paid experience evaluating AI outputs at Outlier. Your programme combines hands-on recycling operations with projects to improve productivity and reduce waste. I want to learn that work on the plant floor and build towards operational leadership.",
"As a Tier 3 specialist and senior reviewer at Outlier, I investigate errors against source evidence, document findings and explain corrections across projects with different requirements. I've also delivered WordPress websites for two businesses, negotiated terms with suppliers for a product-sourcing project, and used AI workflows to develop a playable browser game. I bring experience taking ownership of project work and testing whether the result meets the brief. My business education and environmental MSc give me a useful starting point for learning how CMI coordinates production, logistics and improvement projects."],closing='Thanks for your time,')
data_path=DIST/'data.js';D=json.loads(data_path.read_text().split('=',1)[1].rstrip(';\n'))
rows=[j for v in D.values() if isinstance(v,list) for j in v if isinstance(j,dict)]
byfolder={}
for j in rows:
 if j.get('resume_path'):byfolder.setdefault(str(Path(j['resume_path']).parent),[]).append(j)
def sentences(s):return re.split(r'(?<=[.!?])\s+(?=[A-ZI])',s)
def scrub(s):
 s=norm(s)
 s=re.sub(r'\bcustomer-service background\b','client-project background',s,flags=re.I)
 kept=[x for x in sentences(s) if not BAD.search(x) and not PAST.search(x) and (not ANON.search(x) or bool(re.match(r"I[’']m applying|I am applying",x)))]
 s=' '.join(kept)
 for a,b in [('research and service work','research and client work'),('research and customer-facing work','research and client work'),('research and customer-facing experience','research and client-project experience'),('my service background','my project experience'),('those service skills','those project skills')]:s=s.replace(a,b)
 s=re.sub(r'\b(?:earlier|previous) (?:retail|service|restaurant|hospitality)\b.*?(?:\.|$)','',s,flags=re.I)
 return re.sub(r'\s+',' ',s).replace('..','.').strip()
def clean_resume(r,j):
 r=copy.deepcopy(r)
 r['experience']=[e for e in r.get('experience',[]) if not BAD.search(e.get('org','')+' '+e.get('role',''))]
 for e in r['experience']:
  e['bullets']=[scrub(b) for b in e.get('bullets',[]) if scrub(b)]
  for k in ['org','role','date']:e[k]=norm(e.get(k,''))
 # Preserve specialist evidence already in the role, strengthen thin AI entries.
 idx=next((i for i,e in enumerate(r['experience']) if 'outlier' in e['org'].lower()),None)
 if idx is None:r['experience'].insert(0,copy.deepcopy(OUTLIER))
 elif len(r['experience'][idx].get('bullets',[]))<2 or sum(len(x) for x in r['experience'][idx]['bullets'])<200:r['experience'][idx]=copy.deepcopy(OUTLIER)
 r['projects']=[e for e in r.get('projects',[]) if not BAD.search(e.get('org','')+' '+e.get('role',''))]
 for e in r['projects']:
  e['bullets']=[scrub(b) for b in e.get('bullets',[]) if scrub(b)]
  for k in ['org','role','date']:e[k]=norm(e.get(k,''))
 if not r['projects']:r['projects']=[copy.deepcopy(WEB)]
 label=r.get('label','Business Projects & AI Evaluation')
 if re.search('Retail|Food Service|Restaurant Service|Stock Handling|Customer Service',label,re.I):label='Business Projects & AI Evaluation'
 r['label']=label
 old=r.get('summary','');s=scrub(old)
 if BAD.search(old) or PAST.search(old) or ANON.search(old) or len(s)<100:
  # Retain the role-specific objective, when present, while replacing excluded evidence.
  objective=' '.join(x for x in sentences(norm(old)) if re.match(r'(Seeking|Interested in)',x) and not BAD.search(x) and not PAST.search(x))
  s='Marketing Management and MSc graduate with paid AI evaluation and senior review experience at Outlier since 2024. Delivered websites for two business clients and documented research findings.'+(' '+objective if objective else '')
 r['summary']=s
 sk=r.get('skills',[])
 if isinstance(sk,str):sk=[['Skills',sk]]
 cleaned=[]
 for pair in sk:
  if not isinstance(pair,list) or len(pair)!=2:continue
  lab,val=pair
  bits=[b.strip() for b in re.split(r';',val) if not BAD.search(b) and not PAST.search(b) and not ANON.search(b) and not re.search('customer (queries|enquiries)|stock|cash|payments|handovers',b,re.I)]
  if bits:cleaned.append([lab,'; '.join(bits)])
 if not cleaned:cleaned=[['Methods','Evidence review; issue documentation; client communication.'],['Tools','Word; Excel; PowerPoint; WordPress.']]
 r['skills']=cleaned;r.setdefault('education',['msc','ba'])
 return r

def clean_letter(l,j):
 l=copy.deepcopy(l);paras=[scrub(p) for p in l.get('paragraphs',[])];paras=[p for p in paras if p]
 text=' '.join(paras)
 # References whose antecedent was only the removed service work must go too.
 paras=[re.sub(r'(?:The pharmacy assistant work calls for the same care with customers and details\.|Those experiences would help me communicate reliably and keep service details accurate\.|That work taught me to explain things clearly and make accurate written notes\.)','',p).strip() for p in paras]
 text=' '.join(paras)
 if 'Outlier' not in text:
  paras.append('At Outlier, I evaluate scientific AI outputs against source evidence and project criteria, then document findings and explain corrections across concurrent assignments.')
 if len(' '.join(paras).split())<90:
  paras.append('I have also built WordPress websites for two businesses, from client briefs through revisions and launch. I hold a Marketing Management BA and an MSc, and can discuss the project decisions and research methods I used.')
 # Keep actual role/employer identifiable after deleting a mixed service-work sentence.
 if not paras or not any('applying' in p.lower() or 'opening' in p.lower() or 'vacancy' in p.lower() for p in paras[:1]):paras.insert(0,f"I'm applying for the {norm(j['title'])} role at {norm(j['employer'])}.")
 # Merge short paragraphs without changing the surviving role-specific text.
 while len(paras)>3:
  ix=min(range(len(paras)-1),key=lambda i:len(paras[i])+len(paras[i+1]));paras[ix:ix+2]=[paras[ix]+' '+paras[ix+1]]
 l['paragraphs']=paras;l['greeting']=l.get('greeting','Hi,');l['closing']=l.get('closing','Thanks for your time,')
 return {k:l[k] for k in ['greeting','paragraphs','closing']}

def extract(folder):
 p=folder/'editable_content.json';obj=json.loads(p.read_text()) if p.exists() else {}
 candidates=byfolder.get(str(folder.relative_to(DIST)),[])
 job=copy.deepcopy(candidates[-1]) if candidates else copy.deepcopy(obj.get('job',{}))
 job.setdefault('id',folder.name.split('_')[0]);job.setdefault('employer',obj.get('employer'));job.setdefault('title',obj.get('title'))
 r=obj.get('resume',job.get('resume'));l=obj.get('letter',obj.get('cover_letter',job.get('letter')))
 if not job.get('employer') or not job.get('title') or not r or not l:raise ValueError(('Missing source',str(folder),job.get('employer'),job.get('title')))
 return job,r,l

if __name__=='__main__':
 affected=json.loads((WORK/'affected_pdf_folders.json').read_text())
 changes={};reports=[]
 for rel in affected:
  folder=DIST/rel;j,r,l=extract(folder)
  if j['id']=='S22-151':r,l=copy.deepcopy(CMI_R),copy.deepcopy(CMI_L)
  else:r,l=clean_resume(r,j),clean_letter(l,j)
  j.update(resume=r,letter=l);j['title']=norm(j['title'])
  body=json.dumps({'resume':r,'letter':l},ensure_ascii=False);assert not BAD.search(body.replace(j['employer'],'')),(rel,'remaining employer')
  # Keep all evidence readable; reduce repetitions only when needed.
  try:bottom=ns['resume'](folder/'Daniel_Spurr_resume.pdf',j)
  except ValueError:
   for e in r['projects']:
    if len(e.get('bullets',[]))>1:e['bullets']=e['bullets'][:1]
   bottom=ns['resume'](folder/'Daniel_Spurr_resume.pdf',j)
  ns['cover_letter'](folder/'Daniel_Spurr_cover_letter.pdf',j)
  payload=dict(employer=j['employer'],title=j['title'],resume=r,letter=l)
  (folder/'editable_content.json').write_text(json.dumps(payload,indent=2,ensure_ascii=False))
  (folder/'cover_letter.txt').write_text('\n\n'.join([l['greeting'],*l['paragraphs'],l['closing'],'Daniel Spurr'])+'\n')
  with zipfile.ZipFile(folder/'Daniel_Spurr_application_pair.zip','w',zipfile.ZIP_DEFLATED) as z:
   for name in ['Daniel_Spurr_resume.pdf','Daniel_Spurr_cover_letter.pdf']:z.write(folder/name,name)
  for kind in ['resume','cover_letter']:
   doc=fitz.open(folder/f'Daniel_Spurr_{kind}.pdf');assert len(doc)==1,(rel,kind)
   txt=doc[0].get_text();assert not BAD.search(txt.replace(j['employer'],'')),(rel,kind)
   for b in doc[0].get_text('blocks'):assert b[0]>=30 and b[2]<=582 and b[3]<=760,(rel,kind,b[:4])
   if j['id']=='S22-151' or len(reports)%30==0:doc[0].get_pixmap(matrix=fitz.Matrix(1.2,1.2)).save(QA/f'{len(reports):03}_{j["id"]}_{kind}.png')
  changes[rel]=payload;reports.append(dict(folder=rel,id=j['id'],employer=j['employer'],title=j['title'],resume_bottom=bottom,letter_words=len(' '.join(l['paragraphs']).split())))
  if len(reports)%50==0:print('Revised',len(reports),flush=True)
 (QA/'revisions.json').write_text(json.dumps(reports,indent=2));(QA/'changed_content.json').write_text(json.dumps(changes,ensure_ascii=False))
 print('Document pairs revised:',len(reports),flush=True)
