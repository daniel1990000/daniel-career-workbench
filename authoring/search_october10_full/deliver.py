from pathlib import Path
import json,re,urllib.parse,csv,html,collections,zipfile,shutil,hashlib
P=Path(__file__).resolve().parent;ROOT=P.parents[1];DIST=ROOT/'dist';BATCH=DIST/'batch_2026-10-10';RESEARCH=ROOT.parent/'research'
def readjs(p):return json.loads(p.read_text().split('=',1)[1].strip().rstrip(';'))
def writejs(p,n,d):p.write_text('window.'+n+'='+json.dumps(d,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')+';\n')
def key(u):
 try:
  x=urllib.parse.urlparse(u)
  if x.netloc.endswith('myworkdayjobs.com'):
   m=re.search(r'_((?:[A-Z]+[-_]?)?\d{4,})(?:-\d+)?(?:/apply)?$',x.path,re.I)
   if m:return x.netloc.lower()+':'+m[1].lower()
  q=[(k,v)for k,v in urllib.parse.parse_qsl(x.query)if not k.startswith('utm_')]
  return urllib.parse.urlunparse((x.scheme,x.netloc,x.path.rstrip('/'),'',urllib.parse.urlencode(q),''))
 except:return u
raw=json.load(open(P/'discovery.json'))['leads'];boards=json.load(open(P/'boards.json'));selected=json.load(open(P/'selected.json'));sel={key(r['url']):r for r in selected}
aud={r['index']:r for n in ['first','second','third']for r in json.load(open(RESEARCH/('audit_'+n+'.json')))}
screens=[];seen={};leads=[]
for i,r in enumerate(raw):
 k=key(r['url']);a=aud.get(i,dict(decision='exclude',reason='Title triage: licensed clinical, pharmacy, nursing or unrelated specialist role; full advert not retrieved. No qualification or document preparation.',review_depth='Title/location triage only'))
 if k in seen:a=dict(decision='duplicate',reason='Same employer ATS requisition as candidate '+str(seen[k])+'. Counted once.',review_depth='ATS identity comparison')
 else:seen[k]=i
 x=dict(index=i,employer=r['company'],title=r['title'],location=r['location'],url=r['url'],decision=a['decision'],reason=a['reason'],review_depth=a['review_depth'],checked='2026-10-10',packet_id=sel.get(k,{}).get('id',''))
 if i==337:x.update(decision='prior / possible repost',reason='QBuild Marketing Specialist already recorded as S22-292; refreshed Job Bank identifier is not proof of a new seat. No new packet.',review_depth=a['review_depth'])
 if k in sel:x.update(decision='Prepared conditional draft'if sel[k]['packet']else'Hold',reason=sel[k]['gap'])
 screens.append(x)
 if a['decision']!='duplicate':
  l=dict(r);l.update(review_status=x['decision'],review_reason=x['reason'],review_checked='2026-10-10');leads.append(l)
with (BATCH/'screening.csv').open('w',newline='')as f:w=csv.DictWriter(f,fieldnames=list(screens[0]));w.writeheader();w.writerows(screens)
(P/'screening.json').write_text(json.dumps(screens,indent=2,ensure_ascii=False))
# Keep the independent manual search blocks separate: they contain prior records,
# alternative sources and limited reads, so their row count is not a new-vacancy total.
manual=[]
for n in ['business_leads','business_rejects','operations_leads','operations_screened_out']:
 for r in json.load(open(RESEARCH/(n+'.json'))):
  manual.append(dict(block=n,employer=r.get('employer',''),title=r.get('title',''),url=r.get('url',''),decision=r.get('decision','Screened out'),reason=r.get('reason')or r.get('gaps')or r.get('gap')or r.get('requirements',''),review_depth=r.get('review_depth')or r.get('source_checked','See source evidence log'),checked='2026-10-10'))
with (BATCH/'manual_search_log.csv').open('w',newline='')as f:w=csv.DictWriter(f,fieldnames=list(manual[0]));w.writeheader();w.writerows(manual)
count=len(seen);pairs=sum(bool(r['packet'])for r in selected);responses=json.load(open(P/'candidate-details.json'));success=sum(bool(r.get('full_text'))for r in responses)
coverage=dict(date='2026-10-10',configured_feed_endpoints=len(boards),captured_catalog_items=sum(len(b['jobs'])for b in boards),distinct_captured_urls=len({key(j['url'])for b in boards for j in b['jobs']}),title_location_candidates=len(raw),candidates_after_ats_alias_dedup=count,possible_prior_repost=1,new_candidates_excluding_possible_repost=count-1,retrieval_attempts=len(responses),retrieved_responses=success,manual_log_rows=len(manual),new_cohort_records=len(selected),tailored_pairs=pairs,pdf_files=2*pairs,applications_submitted=0,limits=['Catalog items are not all new vacancies or eligible matches.','CIBC, TD and Manulife expansion feeds were capped at 500 items; AECOM main feed capped at 5,000.','One main source returned 404; UofT feed returned no items and was supplemented by manual search.','Eight advert requests failed; some Job Bank partner excerpts were incomplete. Failed/incomplete reads remain held.','Final application forms and work authorization were not tested.','Prepared documents include conditional transfers; read each gap before sending.','TEER/NOC and CEC eligibility unconfirmed; titles alone do not settle them.','Hundreds of suitable document pairs were not achieved.'])
(BATCH/'search_coverage.json').write_text(json.dumps(coverage,indent=2))
# Refresh the discovery UI with the larger capture, preserving original API check
# identities, overrides and application outcomes. Raw discovery records stay raw.
report=json.load(open(DIST/'career-ops-report.json'));report['leads']=leads;report['boards']=[{k:v for k,v in b.items()if k!='jobs'}for b in boards]
report['meta'].update(boards=len(boards),postings=coverage['captured_catalog_items'],leads=len(leads),board_errors=sum(bool(b.get('error'))for b in boards),scan_source='Fresh provider captures plus full-ad review; 10 October expanded sweep')
(DIST/'career-ops-report.json').write_text(json.dumps(report,ensure_ascii=False));writejs(DIST/'career-ops-data.js','CAREER_OPS_DATA',report)
theme='<style>body{font:16px/1.6 system-ui;max-width:1280px;margin:2rem auto;padding:0 1rem;color:#213c34;background:#f6f8f4}h1{font:38px Georgia;line-height:1.15}h2{font-size:23px}a{color:#24505c}table{border-collapse:collapse;width:100%;background:white}th,td{padding:12px;text-align:left;vertical-align:top;border-bottom:1px solid #d9dfd8}th{background:#e8eeea}small{display:block;color:#58625e}input{padding:10px;width:min(95%,650px);font:inherit}.wrap{overflow:auto}.card{background:white;padding:1rem;border:1px solid #d9dfd8;margin:1rem 0}.tag{font-weight:700}.source{overflow-wrap:anywhere}details{margin:1rem 0}</style>'
def e(x):return html.escape(str(x or ''),quote=True)
method=f'<h1>10 October · full new search</h1><p><b>{count-1} new prospects after ATS alias deduplication and a possible prior repost exclusion.</b> {len(selected)} retained leads; {pairs} tailored resume and cover pairs ({2*pairs} PDFs). No applications submitted.</p><div class="card"><p>The broad sweep captured {coverage["captured_catalog_items"]:,} catalog items from {len(boards)} feed endpoints and produced {len(raw)} title/location candidates. {len(responses)} advert retrievals were attempted; {success} returned readable text. Full criteria, preferred qualifications and deadlines were separated where available. The <a href="batch_2026-10-10/screening.csv">screening CSV</a> records review depth for every candidate.</p><p>These figures describe search coverage. They do not represent hundreds of qualified roles. The independent manual blocks add {len(manual)} evidence-log rows, including prior roles and alternate sources; they are not added to the new-vacancy total.</p><p><b>The target of hundreds of suitable document pairs was not reached.</b> Licences, required expertise, prior records, locations and closed adverts removed most prospects. Prepared documents include conditional transfers. Read the private notes and confirm experience duration, Office tools, commute and employee terms before sending.</p></div>'
links='<p><a href="index.html?view=october10">Open new dashboard batch</a> · <a href="batch_2026-10-10/manifest.csv">Application index</a> · <a href="batch_2026-10-10/manual_search_log.csv">Independent search log</a> · <a href="batch_2026-10-10/search_coverage.json">Coverage and limits</a> · <a href="Daniel_Spurr_Job_Search_2026-10-10.zip" download>Download complete new batch</a></p>'
table='<div class="wrap"><table><thead><tr><th>Candidate / employer</th><th>Decision</th><th>Reason and review depth</th><th>Source</th></tr></thead><tbody>'+''.join('<tr><td>'+e(r['index'])+' · '+e(r['title'])+'<small>'+e(r['employer'])+' · '+e(r['location'])+'</small></td><td>'+e(r['decision'])+'</td><td>'+e(r['reason'])+'<small>'+e(r['review_depth'])+'</small></td><td class="source"><a href="'+e(r['url'])+'" target="_blank" rel="noopener">Open source</a></td></tr>'for r in screens)+'</tbody></table></div>'
limits='<ul>'+''.join('<li>'+e(x)+'</li>'for x in coverage['limits'])+'</ul>'
page='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>10 October career search and screening</title>'+theme+method+links+'<h2>Coverage limits</h2>'+limits+'<h2>All candidates</h2><label>Filter this screening record<br><input id="filter" type="search" placeholder="Employer, title, requirement or decision"></label>'+table+'<script>document.getElementById("filter").addEventListener("input",e=>{let q=e.target.value.toLowerCase();document.querySelectorAll("tbody tr").forEach(r=>r.hidden=!r.textContent.toLowerCase().includes(q))});</script></html>'
(DIST/'full-search-october10.html').write_text(page)
cards=[]
for r in selected:
 docs='<a href="'+e(r['resume_path'])+'">Resume PDF</a> · <a href="'+e(r['letter_path'])+'">Cover PDF</a> · <a href="'+e(r['packet_zip_path'])+'">Pair ZIP</a>'if r['packet']else'No packet: resolve the eligibility condition first.'
 cards.append('<article class="card"><h2>'+e(r['id'])+' · '+e(r['title'])+'</h2><p>'+e(r['employer'])+' · '+e(r['location'])+'</p><p>'+docs+' · <a href="'+e(r['notes_path'])+'">Private preparation notes</a> · <a href="'+e(r['url'])+'">Source advert</a></p><p><b>'+e(r['priority'])+' · '+e(r['eligibility'])+'</b></p><p>'+e(r['gap'])+'</p></article>')
index='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Daniel Spurr new application batch</title>'+theme+method+'<p>Extract the ZIP, then open this index to use the document links. Each document pair has editable JSON and a plain-text cover. Private notes are for preparation and should not be sent to employers.</p><p><a href="full-search-october10.html">Full screening report</a> · <a href="batch_2026-10-10/manifest.csv">Application index CSV</a></p>'+''.join(cards)+'</html>'
out=ROOT.parent/'Daniel_Spurr_Job_Search_2026-10-10.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED)as z:
 z.writestr('index.html',index);z.writestr('full-search-october10.html',page)
 for f in BATCH.rglob('*'):
  if f.is_file():z.write(f,str(f.relative_to(DIST)))
 for f in (P/'sources').glob('candidate-*.json'):z.write(f,'source_captures/'+f.name)
 for n in ['business_leads.json','business_rejects.json','operations_leads.json','operations_screened_out.json','business_source_evidence.txt','operations_evidence.txt','audit_first.json','audit_second.json','audit_third.json','movable8221933_full.json']:
  f=RESEARCH/n
  if f.exists():z.write(f,'search_evidence/'+n)
 z.writestr('verification.json',json.dumps(dict(date='2026-10-10',pdf_count=58,one_page_each=True,contact_checked=True,excluded_history_checked=True,rendered_pages_inspected=True,layout_defects=0,letter_words_min=min(r['letter_words']for r in selected if r['packet']),letter_words_max=max(r['letter_words']for r in selected if r['packet'])),indent=2))
assert out.stat().st_size<50*1024*1024
with zipfile.ZipFile(out)as z:assert z.testzip()is None;assert sum(n.endswith('.pdf')for n in z.namelist())==58
shutil.copy2(out,DIST/out.name)
print(json.dumps(coverage,indent=2));print('Archive',out,'bytes',out.stat().st_size)
