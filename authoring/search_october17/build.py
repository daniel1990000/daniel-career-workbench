from pathlib import Path
import json,re
root=Path(__file__).resolve().parents[2];out=root/'dist';a=Path(__file__).parent
inputs=[a/'consultancy-input.json',a/'direct-batch01-input.json']
if (a/'direct-batch02-input.json').exists():inputs.append(a/'direct-batch02-input.json')
rows=[r for p in inputs for r in json.loads(p.read_text())['rows']]
for n,r in enumerate(rows,1):
 r['rank']=n;r['action_rank']=n
 r['noc']=None;r['teer']=None;r['noc_confidence']='Not yet classified'
 r['scope_decision']='hold';r['scope_reason']='NOC/TEER and Canadian employee terms are pending review. '+('User-selected WSP stretch; documents are available while qualification gaps remain visible.' if r.get('user_requested') else 'Prepared documents do not clear the stated experience or software gaps.')
 r['cec_hold']=True;r['cec_note']=r['teer_note']
 r['assets']=r.get('preferred','');r['evidence']=r['reason']
 r['source_status']='Official advert live; final form unverified'
 r['posting_note']='New to the dashboard; advert posted '+str(r.get('posted') or 'date unconfirmed')+'.'
 r['eligibility_detail']=r.get('eligibility') or r.get('fit_classification') or r['priority']
 r['eligibility']=r['priority']
 r['client_pair_folder']=str(Path(r['resume_path']).parent)
 r['pair_files']=[r[k] for k in ['resume_path','letter_path','resume_docx_path','letter_docx_path','notes_path']]
 r['salary_floor']=int(re.search(r'CAD ([\d,]+)',r['pay']).group(1).replace(',','')) if re.search(r'CAD ([\d,]+)',r['pay']) and not re.search(r'/hour|hourly|/hr',r['pay']) else None
 if r['salary_floor']:r['salary_basis']='Advertised annual salary floor; variable pay excluded.'
 for p in r['pair_files']:assert (out/p).is_file(),p
# Independently reviewed follow-up: preserve the original nine records verbatim.
followup=json.loads((a/'intuitionlabs-input.json').read_text())['rows']
for r in followup:
 r['rank']=len(rows)+1;r['action_rank']=r['rank']
 assert r['noc'] is None and r['teer'] is None and r['scope_decision']=='hold'
 assert r['initial_stage']=='Prepared - review conditions'
 for p in r['pair_files']:assert (out/p).is_file(),p
 rows.append(r)
assert len({r['uid'] for r in rows})==len(rows)
audit={r['uid']:{'state':'advert_live','checked_at':r['checked_at'],'checked_date':r['checked'],'evidence_url':r['url'],'method':'official_employer_full_advert','reason':'Official employer advert retrieved. Final submission form was not tested; read the qualification and employment gaps.'} for r in rows}
data={'meta':{'checked':'2026-10-17','role_count':len(rows),'pairs':len(rows),'fully_cleared_matches':0,'submitted':False,'scope':'Career roles; conditional applications and user-selected stretches. NOC/TEER remains unclassified.'},'rows':rows,'audit':audit}
(a/'records.json').write_text(json.dumps(data,ensure_ascii=False,indent=2))
(out/'search-october17-data.js').write_text('window.OCTOBER17_BATCH='+json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')+';\n')
print('Prepared',len(rows),'dashboard records; no application outcomes set.')
