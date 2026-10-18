"""Build the reviewed October 16 cohort; no applications or outcome mutations."""
from pathlib import Path
import copy,csv,hashlib,html,json,re,subprocess,zipfile
import fitz
from PIL import Image,ImageOps,ImageDraw

P=Path(__file__).parent
ROOT=P.parents[1]
DIST=ROOT/'dist'
OUT=DIST/'batch_2026-10-16'
QA=P/'qa'
OUT.mkdir(exist_ok=True);QA.mkdir(exist_ok=True)
bank=json.loads((P/'content_bank.json').read_text())
bank['projects']['appliedai']['bullets'][1]='Review outputs and revise project requirements; preparing a mobile release.'
rows=json.loads((P/'selected.json').read_text())
# Gates first, then evidence fit, permanent employment, practicality and urgency.
order=[('workday',29),('main',298),('main',74),('main',36),('main',35),('gov',48),('workday',28),('gov',77),('cv',110),('expanded',16),('gov',6),('main',101),('main',23),('main',347),('main',75),('main',367),('gov',154),('gov',189),('gov',138)]
lookup={(r['source_pool'],r['source_index']):r for r in rows}
rows=[lookup[k]for k in order]
initial_ids={r['uid']:f'O16-{i:03}'for i,r in enumerate(rows,1)}
income=json.loads((P/'income-selected.json').read_text())if(P/'income-selected.json').exists()else[]
income_sources=json.loads((P/'income-details.json').read_text())if income else[]
for r in rows:r['id']=initial_ids[r['uid']]
# Preserve the first published 19 identities/folders while extending the effort order.
career=[r for r in rows if r['packet']]
holds=[r for r in rows if not r['packet']]
rows=career[:7]+income[:10]+career[7:14]+income[10:]+career[14:]+holds
bank['projects']['income_web']=copy.deepcopy(bank['projects']['web'])
bank['projects']['income_web']['bullets']=[
 'Built WordPress websites for two businesses, working from client briefs through revisions and launch.',
 'Clarified clients’ requirements and explained content changes, following revisions through to launch.'
]
bank['routes']['income']={
 'subtitle':'Information Accuracy & Client Communication',
 'project_keys':['income_web'],'education_order':['ba','msc'],
 'skills':[['Work','Checking against criteria; documented corrections; business client briefs and clear revisions.'],['Tools','Excel (PivotTables, VLOOKUP); Word; PowerPoint; WordPress; learning digital systems.'],['Availability','Days, evenings and weekends; standing and lifting up to 23 kg.']]
}
short={
 'marketing':"I have a BA in Marketing Management and built WordPress websites for two businesses, from client briefs through revisions and launch, alongside PPC/CPA work. My MSc included SPSS survey analysis. I currently evaluate and revise AI responses at DataAnnotation, following scientific senior review at Outlier.",
 'editorial':"I run Sahel Futures, an independent, AI-assisted research project, reviewing sources, claims and wording for publication. My current DataAnnotation work involves AI response evaluation and text revision. Previously, I reviewed scientific and policy outputs at Outlier, checking facts and citations and explaining corrections.",
 'operations':"I have a BA in Marketing Management and built WordPress websites for two businesses, working through client requirements and revisions. I currently evaluate and revise AI responses at DataAnnotation. Previously, I reviewed scientific and policy outputs at Outlier and documented corrections across concurrent assignments.",
 'research':"My MSc research involved stakeholder interviews, policy documents and NVivo qualitative analysis. I also analysed survey responses in SPSS. I currently evaluate and revise AI responses at DataAnnotation, following scientific and policy senior-review work at Outlier, where I checked sources and documented corrections.",
 'environment':"My environmental MSc included stakeholder interviews, policy analysis and academic GIS. I currently evaluate AI responses and revise text at DataAnnotation. Previously, I reviewed scientific and policy outputs at Outlier, checking sources, data consistency and the reasoning behind claims.",
 'digital':"I built WordPress websites for two businesses, working through client briefs and revisions to launch. I also direct AI-assisted development and testing of web applications. My paid work involves current AI response evaluation at DataAnnotation and past scientific senior review at Outlier.",
 'income':"In paid freelance work, I currently evaluate and revise AI responses at DataAnnotation. Previously, I checked scientific outputs and explained corrections at Outlier. My business website projects also involved clarifying client briefs and working through revisions."
}
bank['roles']=[]
for i,r in enumerate(rows,1):
 r.update(rank=i,action_rank=i,batch_number=16000+int(r['id'].split('-')[1]))
 r['access_blocked']=not r['packet']
 if not r['packet']:r['state']='unverified';r['new_vacancy']=False
 r['document_note']='Role-specific summary and letter, v15 facts, confirmed Excel PivotTables/VLOOKUP, retained Newsreader/Libre Franklin design.'if r['packet']else'No documents: unresolved gate must be checked first.'
 if r['source_pool']=='main' and r['source_index']==74:r['employment']='Employment terms to confirm; duration not stated in retrieved advert'
 route=copy.deepcopy(bank['routes'][r['route']]);role={**r,**route}
 if r['packet']:
  role.update(greeting='Hi team,',closing='Thanks for your time.',cover_paragraphs=[r['cover_open'],short[r['route']],r['cover_specific']])
  assert 100<=len(' '.join(role['cover_paragraphs']).split())<=200,(r['id'],'cover length')
  bank['roles'].append(role)

(P/'parent_content.json').write_text(json.dumps(bank,indent=2,ensure_ascii=False))
# Reuse only the established drawing functions, never historical candidate copy.
prefix=(ROOT/'authoring/search_october13/build_packets.py').read_text().split('qa=[];manifest=[];new_index=0')[0]
prefix=prefix.replace("SOURCE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('/workspace/shared/ai_job_batch_2026_10_13/parent_content.json')",'SOURCE = Path('+repr(str((P/'parent_content.json').resolve()))+')')
prefix=prefix.replace("OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else Path('/workspace/shared/ai_job_batch_2026_10_13/initial_packets')",'OUT = Path('+repr(str(OUT.resolve()))+')')
prefix=prefix.replace("QA = Path('/workspace/shared/ai_job_batch_2026_10_13/pdf_qa')",'QA = Path('+repr(str(QA.resolve()))+')').replace('13 October 2026','16 October 2026')
ns={'__file__':str((P/'renderer.py').resolve())};exec(compile(prefix,str(P/'renderer.py'),'exec'),ns)
qa=[];manifest=[]
for r in rows:
 folder=OUT/r['id'];folder.mkdir(exist_ok=True)
 notes='\n'.join([f"{r['id']} | Rank {r['rank']} | {r['priority']}",r['employer']+' — '+r['title'],'',r['reason'],'','Check before applying: '+r['gap'],'','Work: '+r['duties'],'Required: '+r['requirements'],'Pay: '+r['pay'],'Terms: '+r['employment'],'Location: '+r['location']+' | '+r['mode'],'','Application: '+r['form_note'],r['application_note'],'','Evidence date: '+r['checked_at'],'Source text SHA-256: '+r['source_text_sha256'],*r['source_urls'],'','Private checks: current IEC work-permit expiry/conditions are unconfirmed. Never invent indefinite authorization, sponsorship answers, a driving licence, French fluency or carbon-accounting experience. Keep the established application email unless Daniel changes it. Prepared does not mean submitted.'])
 (folder/'preparation_notes.txt').write_text(notes+'\n')
 r['notes_path']=str((folder/'preparation_notes.txt').relative_to(DIST))
 if r['packet']:
  role=next(x for x in bank['roles']if x['id']==r['id']);excluded=ns['validate'](role)
  bottom=ns['resume'](folder/'Daniel_Spurr_resume.pdf',role);ns['cover'](folder/'Daniel_Spurr_cover_letter.pdf',role)
  editable={'id':r['id'],'employer':r['employer'],'title':r['title'],'instruction_version':bank['instruction_version'],'resume':{'subtitle':role['subtitle'],'summary':r['summary'],'experience':bank['employment'],'projects':[bank['projects'][k]for k in role['project_keys']],'education':[bank['education'][0 if k=='msc'else 1]for k in role['education_order']],'skills':role['skills']},'letter':{'greeting':role['greeting'],'paragraphs':role['cover_paragraphs'],'closing':role['closing']}}
  (folder/'editable_content.json').write_text(json.dumps(editable,indent=2,ensure_ascii=False))
  (folder/'cover_letter.txt').write_text('\n\n'.join([role['greeting'],*role['cover_paragraphs'],role['closing'],'Daniel Spurr'])+'\n')
  for kind in ['resume','cover_letter']:
   f=folder/f'Daniel_Spurr_{kind}.pdf'
   if r['route']=='income':
    # Lossless glyph subsetting and compressed PDF objects reduce hosting size.
    # Validate extracted content before replacing the original render.
    with fitz.open(f)as original:
     original_text=original[0].get_text();original.subset_fonts()
     compact=folder/('.'+f.name);original.save(compact,garbage=4,deflate=True,use_objstms=1)
    with fitz.open(compact)as check:assert check[0].get_text()==original_text
    compact.replace(f)
   doc=fitz.open(f);assert len(doc)==1
   txt=doc[0].get_text();assert not re.search(excluded,txt,re.I);assert '\ufffd'not in txt
   assert 'Toronto, ON'in txt and bank['contact']['email']in txt
   if kind=='resume':assert all(t in txt for t in ['DataAnnotation','March 2026 - present','Outlier.AI','November 2024 - September 2026','PivotTables','VLOOKUP'])
   for b in doc[0].get_text('blocks'):assert b[0]>=40 and b[2]<=573 and b[3]<760,(r['id'],kind,b)
   doc[0].get_pixmap(matrix=fitz.Matrix(1.3,1.3)).save(QA/f"{r['id']}_{kind}.png")
   (QA/f"{r['id']}_{kind}.txt").write_text(txt)
   qa.append({'id':r['id'],'kind':kind,'pages':len(doc),'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'fonts':sorted(set(f[3]for f in doc[0].get_fonts()))})
  # Preserve all previously published combined applications. New income adverts
  # do not request a combined file; avoid triplicating their PDFs in deployment.
  if r['route']!='income':
   combined=fitz.open()
   for name in ['Daniel_Spurr_cover_letter.pdf','Daniel_Spurr_resume.pdf']:
    with fitz.open(folder/name)as d:combined.insert_pdf(d)
   combined.save(folder/'Daniel_Spurr_combined_application.pdf');combined.close()
  else:(folder/'Daniel_Spurr_combined_application.pdf').unlink(missing_ok=True)
  if r['route']=='income':
   (folder/'Daniel_Spurr_application_pair.zip').unlink(missing_ok=True)
   r['client_pair_folder']=str(folder.relative_to(DIST))
  else:
   with zipfile.ZipFile(folder/'Daniel_Spurr_application_pair.zip','w',zipfile.ZIP_DEFLATED)as z:
    for f in folder.iterdir():
     if f.suffix in ['.pdf','.json','.txt']:z.write(f,f.name)
  for key,name in [('resume_path','Daniel_Spurr_resume.pdf'),('letter_path','Daniel_Spurr_cover_letter.pdf'),('application_combined_path','Daniel_Spurr_combined_application.pdf'),('packet_zip_path','Daniel_Spurr_application_pair.zip')]:
   if (folder/name).exists():r[key]=str((folder/name).relative_to(DIST))
  manifest.append({'id':r['id'],'rank':r['rank'],'employer':r['employer'],'title':r['title'],'priority':r['priority'],'cover_words':len(' '.join(role['cover_paragraphs']).split()),'resume_bottom':round(bottom,1)})

audit={r['uid']:{'state':r['state'],'checked_date':'2026-10-16','checked_at':r['checked_at'],'reason':r['posting_note']+' '+('Unresolved qualification/terms checks are listed separately.'if r['packet']else r['gap']),'evidence_url':r['url']}for r in rows}
meta={'status':'complete','requested_minimum':100,'role_count':len(rows),'pairs':len(manifest),'consider_count':sum(r['priority']=='Consider'for r in rows),'conditional_count':sum(r['priority']=='Verify first'for r in rows),'stretch_count':sum(r['priority']=='High stretch'for r in rows),'hold_count':sum(not r['packet']for r in rows),'income_count':len(income),'career_count':len(rows)-len(income),'income_fulltime':sum(r['employment'].startswith('Full time')for r in income),'income_wage_conflicts':sum(r['wage_conflict']for r in income),'income_early_night':sum(r['night_or_early']for r in income),'shortfall_reason':'More than 100 distinct new adverts are now recorded, including explicitly trainable income routes. They are not 100 equally strong or fully cleared matches: career-fit gaps, variable part-time hours, physical duties, travel and stale wage figures remain labelled. Do not count catalog postings or repeated same-family/store requisitions as additional matches.','scope':'Toronto/GTA and Ontario-eligible Canada remote; confirmed by Daniel on 16 October. Immediate-income urgency and all-kinds scope permit trainable retail/warehouse targets; excluded employment history is never reused.','ranking':'Qualification gates first, then current evidence, stability, location/schedule and urgency. Seven career starting options lead, followed by ten practical income options and the remaining routes; January-start, high-stretch and holds sit later. Ordinal effort ranking, never hiring probability.','main_catalog_postings':21265,'expansion_catalog_postings':6822,'income_adverts_retrieved':len(income_sources),'catalog_counts_note':'Catalog occurrences overlap; not unique vacancies or candidate matches.'}
# Public, dated full-ad evidence for the selected set is durable and downloadable.
import runpy
curation=runpy.run_path(str(P/'curate.py'))
def selected_source(r):
 return income_sources[r['source_index']]if r['source_pool']=='income'else curation['source'](r['source_pool'],r['source_index'])
evidence=[{'id':r['id'],'url':r['url'],'checked_at':r['checked_at'],'sha256':r['source_text_sha256'],'full_text':(selected_source(r).get('full_text')or selected_source(r).get('description',''))}for r in rows]
(OUT/'source_evidence.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2))
(P/'ranked_records.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
(QA/'report.json').write_text(json.dumps(qa,indent=2))
(OUT/'search_summary.json').write_text(json.dumps(meta,indent=2))
fields=['rank','id','employer','title','priority','packet','location','employment','pay','deadline','url','application_url','reason','gap','requirements','form_note','notes_path','resume_path','letter_path','application_combined_path','packet_zip_path']
with (OUT/'manifest.csv').open('w',newline='')as f:
 w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore',lineterminator='\n');w.writeheader();w.writerows(rows)
# Wider retrieved pool: expose disposition and review depth without inventing matches.
reviews={}
for name,keys in [('main_requirements.json',['candidate_records','duplicate_or_existing_alias_records','screened_out_examples']),('workday_requirements.json',['plausible_shortlist','hard_gate_exclusions']),('govjobs_requirements.json',['candidate_records','relevant_hard_or_conditional_exclusions','short_capture_incompletes'])]:
 d=json.loads((P/'extraction'/name).read_text())
 for key in keys:
  for x in d.get(key,[]):
   if x.get('url'):reviews[x['url']]={'decision':'Previously recorded'if'duplicate'in key else'Not promoted','reason':x.get('reason')or x.get('completeness_note')or x.get('evidence')or'Qualification review requires follow-up.','review_depth':'Requirement extraction; parent shortlist overrides where selected'}
selected={r['url']:r for r in rows}
if income:
 for x in json.loads((P/'income-screening.json').read_text()):reviews[x['url']]={'decision':'Not promoted','reason':x['reason'],'review_depth':'Parent requirement, date and same-family/worksite comparison'}
old=json.loads((P/'existing-records.json').read_text())
def norm(x):return re.sub(r'[^a-z0-9]','',x.lower())
oldpairs={(norm(x.get('employer','')),norm(x.get('title',''))):x.get('id')for x in old}
oldurls={u:x.get('id')for x in old for u in [x.get('url'),x.get('application_url')]if u}
pools=[('Main ATS',json.loads((P/'main-details.json').read_text())),('Expanded ATS',json.loads((P/'expanded-details.json').read_text())),('Targeted Workday',json.loads((P/'workday-details.json').read_text())),('GovJobs GTA',json.loads((P/'govjobs/full-adverts.json').read_text())),('Job Bank',json.loads((P/'jobbank/full-adverts.json').read_text())),('CharityVillage',json.loads((P/'extraction/charityvillage_extraction.json').read_text())['all_new_nonduplicate_broad_leads'])]
ledger=[];seen=set()
if income:pools.append(('Immediate-income employer boards',income_sources))
for pool,items in pools:
 for x in items:
  u=x.get('url');company=x.get('employer')or x.get('company')or''
  if not u or u in seen:continue
  seen.add(u);r=selected.get(u);decision=reviews.get(u,{})
  dup=oldurls.get(u)or oldpairs.get((norm(company),norm(x.get('title',''))))
  item={'source_pool':pool,'employer':company,'title':x.get('title',''),'url':u,'checked':'2026-10-16','shortlist_rank':r['rank']if r else'','decision':r['priority']if r else'Previously recorded'if dup else decision.get('decision','Not promoted'),'reason':r['reason']+' Check: '+r['gap']if r else'Existing dashboard record '+str(dup)+'; no repeat application.'if dup else decision.get('reason','Captured for research. Not promoted: no completed parent eligibility decision. Do not treat this as a suitable or currently accepting vacancy.'),'review_depth':'Parent full-ad review'if r else decision.get('review_depth','Retrieved source; not a completed eligibility review')}
  ledger.append(item)
ledger.sort(key=lambda x:(0 if x['shortlist_rank']else 1,x['shortlist_rank']or 9999,x['employer'].lower(),x['title'].lower()))
with(OUT/'research_ledger.csv').open('w',newline='')as f:
 w=csv.DictWriter(f,fieldnames=list(ledger[0]),lineterminator='\n');w.writeheader();w.writerows(ledger)
screening=[dict(ref=f'O16-S{i:04}',employer=x['employer'],title=x['title'],url=x['url'],decision=x['decision'],reason=x['reason']+' Review depth: '+x['review_depth']+'.',checked=x['checked'])for i,x in enumerate(ledger,1)if not x['shortlist_rank']]
batch={'meta':meta,'rows':rows,'audit':audit,'screening':screening}
packed=subprocess.run(
 ['node',str(ROOT/'authoring/workbench/pack-window-cli.mjs')],
 input=json.dumps({'OCTOBER16_BATCH':batch},ensure_ascii=False,separators=(',',':')),
 text=True,capture_output=True,check=True
).stdout
(DIST/'search-october16-data.js').write_text(packed)
e=html.escape
cards=''.join(f'''<article><p class="eyebrow">Rank {r['rank']} · {e(r['priority'])} · {r['id']}</p><h2>{e(r['title'])}</h2><p><strong>{e(r['employer'])}</strong> · {e(r['location'])}</p><p>{e(r['pay'])} · {e(r['employment'])}</p><p>{e(r['reason'])}</p><p><strong>Check:</strong> {e(r['gap'])}</p><p><a href="index.html?view=october16">Open dashboard</a> · <a href="{e(r['application_url'])}" target="_blank" rel="noopener">Application route ↗</a> · <a href="{r['notes_path']}">Preparation notes</a>{(' · <a href="'+r['packet_zip_path']+'" download>Resume + letter pack</a>')if r.get('packet_zip_path')else(' · <a href="'+r['resume_path']+'">Resume</a> · <a href="'+r['letter_path']+'">Cover letter</a>')if r['packet']else''}</p></article>'''for r in rows)
report=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>16 October ranked job search · Daniel Spurr</title><link rel="stylesheet" href="styles.css"><style>body{{display:block}}main{{max-width:1050px;margin:40px auto;padding:24px}}article{{padding:24px 0;border-bottom:1px solid #d7d5ce}}h1{{font-size:42px}}.eyebrow{{color:#24505c}}p{{max-width:85ch;line-height:1.6}}</style></head><body><main><a href="index.html?view=october16">← Career dashboard</a><p class="eyebrow">16 October 2026 · Toronto/GTA + Canada remote</p><h1>{len(rows)} new records. {len(manifest)} tailored pairs.</h1><p>{meta['career_count']} career-route records: {meta['consider_count']} closer starting options, {meta['conditional_count']} conditional fits, one high stretch and three holds. Plus {meta['income_count']} optional trainable income roles ({meta['income_fulltime']} list full-time hours). Each prepared role has a specific resume and short cover letter, editable content and private notes. Combined PDFs remain supplied for the career applications, including the role that requires one file. No applications submitted.</p><p><strong>More than 100 new adverts; eligibility and job quality still vary.</strong> {e(meta['shortfall_reason'])}</p><p><a href="Daniel_Spurr_Job_Search_2026-10-16.zip" download>Download complete new batch</a> · <a href="batch_2026-10-16/manifest.csv" download>Ranked application index</a> · <a href="batch_2026-10-16/research_ledger.csv" download>{len(ledger)}-record research ledger</a> · <a href="batch_2026-10-16/source_evidence.json" download>Selected full-ad evidence</a></p><details><summary>Coverage and limits</summary><p>The integrated scan returned 21,265 posting occurrences across 77 configured boards. Another 281 ATS endpoints were probed, returning 6,822 occurrences. These overlapping catalog totals are search coverage, not suitable new vacancies. Targeted Workday, CharityVillage, GoodWork, WorkInNonProfits, Job Bank, public-sector and web research added further evidence. A further 257 complete employer adverts were retrieved for immediate-income screening, including Walmart and TJX. Country, location, age/experience/licence requirements, employer dates, pay and time type were checked. Same employer/family/worksite postings count once, with repeated requisitions treated as alternatives. No claim is made to cover every website.</p><p>The research ledger contains {len(ledger)} unique source URLs with retrieved material. Some are duplicates, short wrappers or unreviewed prospects; every row labels its decision and review depth. Only the ranked shortlist received parent full-ad eligibility review. A readable advert is not proof the final form accepts submissions. Pay periods, permit conditions and unresolved requirements are kept visible.</p><p>Prior search history contains 928 records across the career and PR pages. Employer/title aliases were checked before adding records; KCI, MSF, Isaac, MDPI, Lyft, Leadership Connect, repeated Sailor roles and prior Klick roles were not counted again. Existing IDs, documents, application outcomes and browser storage keys are preserved. The three holds have no application documents.</p><p>Final API replay: 235 supported-record checks, 224 conclusive and 11 uncertain, including supported new records. Discovery acquisition used 1,281 requests; the replay reused that capture. Two pre-existing duplicate groups remain; no new duplicate vacancy was added. AECOM reached the 5,000-posting cap. Ada returned 404 and University of Toronto collection failed; manual research was used where accessible.</p><p>Ranking: {e(meta['ranking'])} Excel PivotTables and VLOOKUP were confirmed in this conversation. Carbon-accounting experience was not; carbon roles requiring GHG Protocol/SBTi/CDP were not promoted. Part-time, temporary and January-start opportunities remain labelled. Income routes are a response to immediate-income urgency, not a substitute claim of environmental career fit. Daniel confirmed days, evenings and weekends, standing and lifting up to 23 kg. Explicit overnight and early-start adverts were excluded; exact employer start/finish times and transit still need checking.</p><p><strong>Income conditions:</strong> {meta['income_wage_conflicts']} adverts quote a stale rate below Ontario’s $17.95 general minimum from Oct 1, 2026; each is flagged for wage correction. Explicit overnight and early-start adverts were excluded after Daniel’s availability confirmation. Repeated lifting for long warehouse shifts and cold-room conditions still require a specific check. Most income roles are part-time with unconfirmed weekly hours. <a href="https://www.ontario.ca/document/your-guide-employment-standards-act-0/minimum-wage" target="_blank" rel="noopener">Ontario minimum-wage source</a>.</p></details>{cards}</main></body></html>'''
(DIST/'full-search-october16.html').write_text(report)
with zipfile.ZipFile(DIST/'Daniel_Spurr_Job_Search_2026-10-16.zip','w',zipfile.ZIP_DEFLATED)as z:
 for f in OUT.rglob('*'):
  if f.is_file()and f.suffix!='.zip':z.write(f,str(f.relative_to(DIST)))
 z.write(DIST/'full-search-october16.html','full-search-october16.html')
thumbs=[]
for rid,kind in [('O16-001','resume'),('O16-002','resume'),('O16-020','resume'),('O16-021','cover_letter'),('O16-029','resume'),('O16-040','cover_letter')]:
 im=Image.open(QA/f'{rid}_{kind}.png').convert('RGB');im.thumbnail((306,396));tile=Image.new('RGB',(326,426),'#e7e4dd');tile.paste(im,((326-im.width)//2,20));ImageDraw.Draw(tile).text((10,410),rid+' '+kind,fill='black');thumbs.append(tile)
sheet=Image.new('RGB',(326*3,426*2),'white')
for i,im in enumerate(thumbs):sheet.paste(im,((i%3)*326,(i//3)*426))
sheet.save(QA/'contact-sheet.jpg')
print(json.dumps({'records':len(rows),'pairs':len(manifest),'pdfs_checked':len(qa),'research_urls':len(ledger),'cover_word_range':[min(x['cover_words']for x in manifest),max(x['cover_words']for x in manifest)],'meta':meta},indent=2))
