from pathlib import Path
import json,re,sys,zipfile,shutil,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parent))
import repair_applications_oct05 as m
D=m.D;DIST=m.DIST;QA=m.QA
changes=json.loads((QA/'changed_content.json').read_text());updated=0
CMI_E='BA Marketing Management; MSc Climate Change; paid Outlier Tier 3 AI evaluation and senior review since November 2024; business website delivery; supplier negotiation; AI-assisted application development.'
CMI_G='The advert accepts business or related degrees and states no specific graduation cutoff. Marketing Management is a related business degree; employer acceptance is unconfirmed. Confirm exact site, shifts and transit before accepting. Prior plant operations and staff supervision are not established. Trainee NOC/TEER still requires the actual duties.'
def clean_evidence(s):
 pieces=re.split(r';|\n|\|',str(s));parts=[]
 for p in pieces:
  if m.BAD.search(p) or m.ANON.search(p) or m.PAST.search(p):continue
  if p.strip():parts.append(p.strip())
 return '; '.join(parts)
for group,rows in D.items():
 if not isinstance(rows,list):continue
 for j in rows:
  if not isinstance(j,dict):continue
  rel=str(Path(j['resume_path']).parent) if j.get('resume_path') else None
  old_e=str(j.get('evidence',''))
  relevant=rel in changes or m.BAD.search(old_e)
  if not relevant:continue
  if rel in changes:
   j['resume']=changes[rel]['resume'];j['letter']=changes[rel]['letter'];j['document_version']='5 October 2026 | service-history exclusion cleanup'
   j['letter_words']=len(' '.join(j['letter']['paragraphs']).split());j['document_note']='Revised 5 October 2026: excluded service employment removed; relevant AI review and project evidence retained. Vacancy availability and original scores have not been reassessed in this cleanup.'
  e=clean_evidence(old_e)
  if 'outlier' not in e.lower():e+='; paid AI evaluation and senior review at Outlier'
  j['evidence']=e.strip('; ')
  # Remove excluded employers from candidate explanations, never requirements or vacancy facts.
  for k in ['gap','screening_note','reason']:
   if k in j and m.BAD.search(str(j[k])):
    parts=re.split(r'(?<=[.!?])\s+|;',str(j[k]));kept=[p for p in parts if not m.BAD.search(p)]
    j[k]='; '.join(kept).strip() or 'Assess eligibility using the current professional, academic and project evidence. The previous explanation relied on excluded service history.'
  if 'score_reason' in j:
   j['score_reason']='Original screening score, not recalculated during the document cleanup. Current evidence: '+j['evidence']+'. Main gap: '+str(j.get('gap','Check the current advert and essential criteria.'))
  if isinstance(j.get('raw_research'),dict):
   raw=j['raw_research']
   if 'fitEvidence' in raw:raw['fitEvidence']=[j['evidence']]
   if 'gaps' in raw:raw['gaps']=[j.get('gap','')]
  if j.get('id')=='S22-151':
   j.update(evidence=CMI_E,gap=CMI_G,document_version='5 October 2026 | CMI graduate operations rewrite',document_note='Fully rewritten for the CMI graduate operations programme on 5 October 2026. Business education, paid AI evaluation, client projects and sourcing replace excluded service history.',checked='2026-10-05',source_status='Employer LinkedIn advert readable; final application form unverified',form_note='Employer-posted advert read on 5 October 2026. No specific new-graduate date window is stated. Later application screens remain unverified.',duties='Learn plant-floor recycling operations; support operations leaders; undertake productivity and waste-reduction projects; learn people leadership and collaborate across logistics, maintenance, sales and business-process improvement.',requirements='Business Administration, Operations Management or a related degree/diploma; problem solving, communication and willingness to learn hands-on plant operations.',score_reason='Reassessed against the readable employer advert on 5 October 2026. Relevant evidence: '+CMI_E+' Main limits: '+CMI_G)
  updated+=1
  # Current private note does not repeat the excluded history.
  if j.get('notes_path') and (DIST/j['notes_path']).exists() and rel in changes:
   note='\n'.join([f"# {j.get('employer')} | {j.get('title')}",'','Private preparation notes. Do not upload to an employer.','','Documents revised: 5 October 2026.',j['document_note'],'','Relevant evidence: '+j['evidence'],'','Eligibility / practical checks: '+str(j.get('gap','')),'','Vacancy: '+str(j.get('url','')),'Source checked: '+str(j.get('checked','Not established')),str(j.get('source_status','')),'',str(j.get('application_note','')),'',str(j.get('teer_note','')),'','Application records and outcomes are unchanged.'])+'\n'
   (DIST/j['notes_path']).write_text(note)
# Verify saved status fields are unchanged.
for group,i,before in json.loads((m.WORK/'tracking_before_cleanup.json').read_text()):
 assert {k:v for k,v in D[group][i].items() if k in ['uid','id','initial_stage','initial_record','stage','status','applied','applied_at','done_marked_at']}==before,(group,i)
m.data_path.write_text('window.CAREER_DATA='+json.dumps(D,ensure_ascii=False,separators=(',',':'))+';\n')
# Include document-revision notes using the existing details pattern.
p=DIST/'app.js';s=p.read_text();old="${fact('Evidence in your documents',j.evidence)}";new=old+"${fact('Document update',j.document_note)}"
if "fact('Document update',j.document_note)" not in s:s=s.replace(old,new)
p.write_text(s)
# Copy the complete CMI pair for direct delivery.
rel=next(k for k in changes if 'S22-151_' in k);out=m.WORK/'output/Combined_Metal_Industries';out.mkdir(exist_ok=True,parents=True)
for n in ['Daniel_Spurr_resume.pdf','Daniel_Spurr_cover_letter.pdf','Daniel_Spurr_application_pair.zip'] :shutil.copy2(DIST/rel/n,out/n)
# Sync every containing ZIP. Match the full batch-relative path when available,
# otherwise the unique role folder and filename. Preserve all unrelated members.
lookup={}
for rel in changes:
 for p in (DIST/rel).iterdir():
  if p.is_file():lookup[(Path(rel).name,p.name)]=p
archive_count=0
for archive in DIST.glob('*.zip'):
 with zipfile.ZipFile(archive) as z:
  repl={}
  for n in z.namelist():
   parts=Path(n).parts
   if len(parts)>=2 and (parts[-2],parts[-1]) in lookup:repl[n]=lookup[(parts[-2],parts[-1])]
  if not repl:continue
  tmp=archive.with_suffix('.repair-tmp')
  with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED) as dest:
   for info in z.infolist():dest.writestr(info,repl[info.filename].read_bytes() if info.filename in repl else z.read(info.filename))
 tmp.replace(archive);archive_count+=1
print(json.dumps(dict(updated_records=updated,document_pairs=len(changes),batch_archives=archive_count)))
