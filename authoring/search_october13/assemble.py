"""Mechanically map parent-selected roles into the private dashboard and delivery ZIP."""
from pathlib import Path
import csv,html,json,hashlib,re,shutil,zipfile
ROOT=Path(__file__).resolve().parents[2];DIST=ROOT/'dist';P=Path('/workspace/shared/ai_job_batch_2026_10_13')
SELECTED=json.loads((P/'selected_dashboard_records.json').read_text());PACKETS=json.loads((P/'initial_packets/packet_manifest.json').read_text())
CONTENT=json.loads((P/'parent_content.json').read_text());COPY={(r['employer'],r['requisition']):r for r in CONTENT['roles']}
BATCH=DIST/'batch_2026-10-13';BATCH.mkdir(exist_ok=True)
def readable(s):
 s=str(s)
 for a,b in {'RemoteCanada':'Remote Canada','Remote(ON,Greater Toronto Area)':'Remote (Ontario, Greater Toronto Area)','HubSpotAEO':'HubSpot AEO','eventlogistics':'event logistics','twoAI-use':'two AI-use','CADsalary':'CAD salary','requiredform':'required form'}.items():s=s.replace(a,b)
 s=re.sub(r',(?=[^\d\s])',', ',s);s=re.sub(r';(?=\S)','; ',s)
 # Do not alter postal codes, product names or requisition IDs.
 s=re.sub(r'(Friday|Monday|Canada|on|CAD|weekly)(?=\d)',r'\1 ',s);s=re.sub(r'(\d)(?=hours|am\b|pm\b|UTC\b)',r'\1 ',s)
 s=re.sub(r'\s+',' ',s)
 return s.strip()
def flat(v):
 if isinstance(v,list):return ' '.join(flat(x)for x in v if x)
 if isinstance(v,dict):return ' '.join(k.replace('_',' ').title()+': '+flat(x)for k,x in v.items()if x is not None)
 return readable(v or'')
def unique(parts):return ' '.join(dict.fromkeys(flat(x).strip()for x in parts if flat(x).strip()))
def pay(r):
 c=r.get('compensation',{});out=c.get('display')or r.get('pay')or r.get('salary')or'Not stated'
 parts=[out]
 if c.get('period')and'not explicitly'in str(c['period']):parts.append('Pay period is not explicitly stated.')
 if c.get('currency')and'not explicitly'in str(c['currency']):parts.append('Currency is not explicitly stated.')
 if c.get('notes'):parts.append(c['notes'])
 return unique(parts)
def requirement(r):
 v=r.get('required_paraphrase')or r.get('requirements',{}).get('required')if isinstance(r.get('requirements',{}),dict)else r.get('requirements')
 v=v or r.get('required','');s=flat(v)
 if r.get('minimum_years'):s+=' Experience threshold: '+r['minimum_years']+'.'
 return s.strip()
def assets(r):return flat(r.get('assets_paraphrase')or r.get('requirements',{}).get('preferred')if isinstance(r.get('requirements',{}),dict)else r.get('preferred',''))or flat(r.get('preferred'))
def fields(r):
 f=r.get('application_fields')
 if isinstance(f,dict):
  out=[]
  if f.get('required'):out.append('Required form fields: '+', '.join(f['required'])+'.')
  if f.get('optional'):out.append('Optional form fields: '+', '.join(f['optional'])+'.')
  if f.get('cover_letter_field')is False:out.append('No cover-letter upload field was shown. The supplied letter is an optional supporting document.')
  return ' '.join(out)
 return flat(f)
def safe_floor(r):
 c=r.get('compensation',{})
 if c.get('currency')=='CAD'and c.get('period')=='year':return c.get('base',c.get('minimum'))
 return None
def notes_page(row,r):
 parts=[('Priority and provenance',row['selection_priority']+'. '+row['discovery_provenance']),('Employment and location',row['employment']+'. '+row['location']+'. '+row['mode']),('Compensation',row['pay']),('Central work',row['duties']),('Required',row['requirements']),('Preferred',row['assets']),('Documented candidate evidence',row['evidence']),('Check first',row['gap']),('Application instructions',row['form_note']),('Vacancy source check',row['posting_note'])]
 body=''.join('<section><h2>'+html.escape(k)+'</h2><p>'+html.escape(v)+'</p></section>'for k,v in parts if v)
 links=[r.get(k)for k in ['url','application_url','employer_corroboration_url','company_source','corroborating_employer_url','full_time_source']if isinstance(r.get(k),str)and r[k].startswith('https://')]
 links=list(dict.fromkeys(links));body+='<h2>Source links</h2>'+''.join('<p><a href="'+html.escape(u,quote=True)+'">'+html.escape(u)+'</a></p>'for u in links)
 if any(k in row['evidence'].lower()for k in ['research','writing','editor']):body+='<h2>Portfolio</h2><p><a href="https://sahelfutures.org/">Sahel Futures: independent AI-assisted research and editorial work</a>. Choose a current, relevant piece that you can discuss. Do not use withdrawn articles.</p>'
 if row['employer']=='Storm Ideas':body+='<p>The employer accepts AI-assisted drafting when the result is accurate, specific and in your voice. Confirm the actual requirements on the current form. No screening task or application has been completed.</p>'
 return '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport"content="width=device-width"><title>'+html.escape(row['employer']+' | '+row['title'])+'</title><link rel="stylesheet"href="../../styles.css"><style>body{display:block;max-width:820px;margin:2rem auto;padding:0 1.25rem;background:#fff;font:16px/1.6 system-ui;color:#24362f}h1{font-size:2rem;line-height:1.15}h2{font-size:1.1rem;margin:1.5rem 0 .2rem}p{margin:.3rem 0}a{overflow-wrap:anywhere}</style><a href="../../index.html?view=october13">Back to the 13 October batch</a><h1>'+html.escape(row['title'])+'</h1><p>'+html.escape(row['employer']+' | '+row['id'])+'</p>'+body+'<p>Preparation notes for your use. Only the resume and cover PDF belong in employer attachments. Confirm current work authorization and any permit expiry when an application asks. TEER/CEC eligibility has not been assessed for this batch.</p></html>'
packet_map={(x['employer'],x['requisition']):x for x in PACKETS};rows=[];updates={};views={};audit={};allselected=[]
for i,r in enumerate(SELECTED['roles'],1):
 key=(r['packet_employer'],r['packet_requisition']);p=packet_map[key];rid=p['id'];uid=r.get('existing_uid')or hashlib.sha256((key[0]+'|'+key[1]).encode()).hexdigest()[:20]
 folder=BATCH/rid;folder.mkdir(exist_ok=True)
 for name in ['Daniel_Spurr_resume.pdf','Daniel_Spurr_cover_letter.pdf','Daniel_Spurr_application_pair.zip']:shutil.copy2(Path(p['resume_path']).parent/name,folder/name)
 priority=r['selection_priority'];strong=priority=='Strongest starting options';high=priority=='High stretch'
 gap=flat(r.get('gaps'))
 arrangement=unique([r.get('work_arrangement'),r.get('schedule_options')])or('Attendance arrangement not specified; see the listed worksite'if re.search('not specified|not stated',r['location'],re.I)else'Remote within Canada'if re.search('remote',r['location'],re.I)else'See source for attendance and hours')
 application=unique([r.get('application_notes'),fields(r),r.get('ai_policy')])
 if key[0]=='Forma.ai':application=unique([application,'No cover-letter upload field was shown. The supplied letter is an optional supporting document.'])
 if key[0]=='Super.com':application=unique([application,'The form asks for Canadian work authorization for at least 12 months. Confirm the permit expiry before answering.'])
 provenance=r['discovery_provenance'];prior='Previously screened'in provenance
 currentcheck=flat(r.get('freshness')or r.get('verification')or r.get('status')or'Current employer advert reviewed 13 October 2026.')
 state='unverified'if r['packet_employer']=='OpenTeam.AI Inc.'else'advert_live'
 row=dict(uid=uid,id=rid,employer=key[0],title=r['packet_title'],requisition=key[1],url=r['url'],application_url=r.get('application_url',r['url']),location=r['location'],employment=r['employment_type'],mode=arrangement,pay=pay(r),salary_floor=safe_floor(r),salary_basis=pay(r),lane='AI experience & digital projects',priority='Consider'if strong else'High stretch'if high else'Verify first',eligibility='Consider'if strong else'Stretch'if high else'Verify first',selection_priority=priority,reason=r.get('fit',''),duties=flat(r.get('duties_paraphrase')or r.get('duties')),requirements=requirement(r),assets=assets(r),evidence=r['parent_candidate_evidence'],gap=gap,form_note=application,application_note='No application submitted. Check the current form, listed conditions and work authorization before sending.',posting_note=currentcheck,discovery_provenance=provenance,previously_screened=prior,new_vacancy=not prior,initial_stage='Prepared - review conditions',packet=True,checked='2026-10-13',state=state,kind='october13',cohort='13 October | AI experience routes',action_rank=i,batch_number=2600+i,document_version='13 October 2026 | corrected v15 | Newsreader / Libre Franklin',teer_note='TEER/NOC and immigration eligibility are not established by this role title or this batch.',source_type='Employer advert / application route checked; see source notes',source_urls=[r['url']],resume_path=str((folder/'Daniel_Spurr_resume.pdf').relative_to(DIST)),letter_path=str((folder/'Daniel_Spurr_cover_letter.pdf').relative_to(DIST)),packet_zip_path=str((folder/'Daniel_Spurr_application_pair.zip').relative_to(DIST)),notes_path=str((folder/'preparation_notes.html').relative_to(DIST)))
 row['location']=flat(row['location']);row['employment']=flat(row['employment'])
 # Corrections to the parent's current packet source supersede an older copied
 # summary in the selection ledger. Keep PDFs, candidate-fit text and notes in sync.
 row['evidence']=COPY[key]['summary']
 if key[0]=='Felix':row.update(related_group='Felix team / shift alternatives',transport_note='Three related team and shift options. Choose the schedule that fits before applying; these are not three different employers.')
 if key[0]=='RBC':row.update(deadline='2026-10-14',deadline_note='Employer listing deadline is October 15, but explicitly accepts applications only through 11:59 PM the day before: October 14. Timezone unstated. High stretch: financial operations and AI large-dataset process experience are not established.')
 (folder/'preparation_notes.html').write_text(notes_page(row,r))
 allselected.append(row)
 if r['integration']=='existing_document_refresh':
  permitted=['packet','resume_path','letter_path','packet_zip_path','notes_path','document_version','pay','salary_floor','salary_basis','requirements','assets','evidence','gap','form_note','employment','mode','location','checked','posting_note','selection_priority','discovery_provenance']
  updates[uid]={k:row[k]for k in permitted};updates[uid]['salary_ceiling']=None;updates[uid]['document_note']='Missing packet added 13 October 2026; compensation period remains unstated. Existing identity, outcome and availability state preserved.'
  views[uid]=row
 else:
  rows.append(row);audit[uid]=dict(state=state,reason=currentcheck+' Final submission has not been tested.',checked_date='2026-10-13',checked_at=r.get('checked_at','2026-10-13T21:40:00Z'),evidence_url=r['url'],method='manual_full_ad_review')
assert len(rows)==19 and len(updates)==1 and len(allselected)==20
ranked=sorted(allselected,key=lambda r:({'Strongest starting options':0,'Conditional fit':1,'High stretch':2}[r['selection_priority']],r['action_rank']))
for rank,row in enumerate(ranked,1):row['action_rank']=rank
meta=dict(checked_date='2026-10-13',status='complete',requested_minimum=20,role_count=20,new_dashboard_records=19,existing_document_refreshes=1,new_discoveries=15,previously_screened_new_packets=4,stronger_starting_count=5,conditional_count=13,high_stretch_count=2,pairs=20,qualified_count=5,shortfall_reason='The opportunity target contains 20 full-time roles, but only five are stronger starting options; thirteen have unresolved evidence gates and two are high stretches. Prepared documents do not establish eligibility.')
batch=dict(meta=meta,rows=rows,screening=[],audit=audit,existing_updates=updates,existing_review=views,selection_order={r['uid']:r['action_rank']for r in allselected})
(DIST/'search-october13-data.js').write_text('window.OCTOBER13_BATCH='+json.dumps(batch,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')+';\n')
(ROOT/'authoring/search_october13/selected.json').write_text(json.dumps(allselected,indent=2,ensure_ascii=False))
fields=['id','employer','title','selection_priority','discovery_provenance','employment','location','mode','pay','requirements','gap','url','application_url','resume_path','letter_path']
with (BATCH/'manifest.csv').open('w',newline='')as f:w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(allselected)
intro='20 full-time opportunities: 5 stronger starting options, 13 conditional fits and 2 high stretches. This adds 19 dashboard records and refreshes the existing Mappedin packet. Four additions were previously screened, so 15 are newly discovered here. The three Felix roles are related team and shift alternatives. No applications have been submitted.'
cards=[]
for row in sorted(allselected,key=lambda r:({'Strongest starting options':0,'Conditional fit':1,'High stretch':2}[r['selection_priority']],r['action_rank'])):
 cards.append('<article id="'+row['id']+'"><h2>'+html.escape(row['id']+' | '+row['employer']+' | '+row['title'])+'</h2><p><strong>'+html.escape(row['selection_priority'])+'</strong> | '+html.escape(row['discovery_provenance'])+'</p><p>'+html.escape(row['location']+' | '+row['mode'])+'</p><p>'+html.escape(row['pay'])+'</p><p>'+html.escape(row['evidence'])+'</p><p><strong>Check first:</strong> '+html.escape(row['gap'])+'</p><p><a href="'+html.escape(row['url'],quote=True)+'">Current advert</a> | <a href="'+row['id']+'/Daniel_Spurr_resume.pdf">Resume</a> | <a href="'+row['id']+'/Daniel_Spurr_cover_letter.pdf">Cover letter</a></p></article>')
index='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport"content="width=device-width"><title>Daniel Spurr | 13 October AI experience applications</title><style>body{max-width:1000px;margin:2rem auto;padding:0 1.25rem;font:16px/1.6 system-ui;color:#24362f;background:#fafaf7}h1{font-size:2rem;line-height:1.15}h2{font-size:1.25rem}article{background:white;border:1px solid #d6ded9;border-radius:12px;padding:1.25rem;margin:1rem 0}a{color:#24505c;overflow-wrap:anywhere}</style><h1>13 October 2026 | AI experience application batch</h1><p>'+intro+'</p><p>Every folder has a tailored one-page resume and a short cover letter. Check the current form: several employers have no cover upload; those letters are supporting documents. Source checks establish a visible advert or form, not a submitted application.</p>'+''.join(cards)+'</html>'
(BATCH/'index.html').write_text(index);(DIST/'ai-search-october13.html').write_text(index.replace('href="O','href="batch_2026-10-13/O'))
readme='Daniel Spurr | AI experience application batch | 13 October 2026\n\n'+intro+'\n\nOpen index.html for the ranked role notes and source links, or manifest.csv for a sortable index. Each role folder contains Daniel_Spurr_resume.pdf and Daniel_Spurr_cover_letter.pdf. Several applications have no cover upload; the supplied letter is optional supporting material.\n\nToronto first, with Ontario-eligible Canada remote alternatives. DataAnnotation is current freelance work (March 2026 to present); Outlier is past freelance work (November 2024 to September 2026). These packets do not claim professional engineering, paid community management, finance operations or helpdesk software experience that is not established.\n\nNo application has been submitted. Check exact location, schedule, work authorization and required questions before sending. The listed pay currency and period caveats are deliberate.\n'
(BATCH/'README.txt').write_text(readme)
zpath=DIST/'Daniel_Spurr_AI_Experience_Applications_2026-10-13.zip'
with zipfile.ZipFile(zpath,'w',zipfile.ZIP_DEFLATED)as z:
 for f in ['README.txt','manifest.csv','index.html']:z.write(BATCH/f,f)
 for row in allselected:
  for name in ['Daniel_Spurr_resume.pdf','Daniel_Spurr_cover_letter.pdf']:z.write(BATCH/row['id']/name,row['id']+'/'+name)
with zipfile.ZipFile(zpath)as z:assert len([n for n in z.namelist()if n.endswith('.pdf')])==40;assert z.testzip()is None
print(json.dumps({'roles':20,'new_records':19,'existing_refreshes':1,'zip':str(zpath),'zip_bytes':zpath.stat().st_size,'batch':str(BATCH),'data':str(DIST/'search-october13-data.js')},indent=2))
