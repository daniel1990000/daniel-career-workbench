"""Dated public-advert/access review. No candidate data sent to external services."""
import json,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; P=ROOT/'authoring/research_september22'; R=ROOT.parent/'research'
research=json.loads((R/'fifo_access_candidates.json').read_text())
E=P/'fifo_evidence';E.mkdir(exist_ok=True)
for name in ['fifo_access_candidates.json','dexterra_catalog_fifo.json','sodexo_catalog_fifo.json','dexterra_744000146191972.json']:
 shutil.copy2(R/name,E/name)
NOC=lambda n:f'https://www23.statcan.gc.ca/imdb/p3VD.pl?CLV=5&CPV={n}&CST=01052021&CVD=1322870&Function=getVD&MLV=5&TVD=1322554'
rows=[]
for i,c in enumerate(research['candidates'][:4]):
 ontario=i<2; supervisor=i==2
 c['sourceExcerpt']='Leads dining service and helper staff, handles guest questions, trains workers and maintains food-safety records.' if supervisor else 'Prepares food using standard recipes; meal cooking is described alongside preparation, storage and kitchen sanitation.'
 route=('Markham → Toronto coach departure → North Bay → Timmins or Cochrane → employer transport to lodge. Ontario Northland lists these coach routes. Confirm the actual pickup address, connection times and any overnight stay before booking.' if i==0 else 'Markham → Toronto airport → Thunder Bay → employer transport to lodge. Porter lists Toronto–Thunder Bay flights. Airport-to-pickup transfer and rotation connections still need confirmation.' if i==1 else 'Markham → Toronto airport → Winnipeg → designated employer pickup → camp. This is a possible connection to arrange, not an employer-confirmed Ontario travel package.' if i==2 else 'Markham → Toronto airport → Edmonton → designated employer pickup → lodge. Ontario airfare and airport-to-pickup transfers are not promised.')
 cost=('Employer covers the gateway-to-site leg. Ask whether Markham qualifies for the outlying-area allowance, its amount, and whether it covers travel each rotation. Budget for the gateway journey until agreed in writing.' if ontario else 'Employer covers travel from its listed regional gateways only. Toronto flights, baggage, transfers and possible overnight stays remain your cost unless separately agreed. No fare estimate without rotation dates.')
 transport={'category':'ontario' if ontario else 'western','label':'Ontario pickup • costs to confirm' if ontario else 'Western pickup • Ontario connection unfunded','gateway':c['gateway'],'journey':route,'employer_leg':c['travel_evidence'],'costs':cost,'licence':c['licence'],'camp':'Meals and accommodation explicitly included.' if supervisor else 'Remote lodge rotation advertised; confirm accommodation, meals and any deductions before accepting.','rotation':c['rotation'],'questions':'Does the role accept Markham-based applicants travelling as passengers? What is the exact pickup address and time? Which travel costs are covered, including each return rotation? '+('Can FoodSafe be completed after selection?' if supervisor else 'Does the assigned work primarily involve cooking complete meals or food-preparation/helper duties? Confirm the duties before treating it as TEER 3.'),'links':[{'label':'Employer transport and requirements','url':c['url']}]}
 if ontario:transport['links'].append({'label':'Public route to the Ontario gateway','url':'https://www.ontarionorthland.ca/en/travel/pdf-schedules' if i==0 else 'https://www.flyporter.com/en_ca/flights-from-toronto-to-thunder-bay'})
 rows.append(dict(employer=c['employer'],title=c['title'],url=c['url'],requisition=['679139','676323','744000146191972','678617'][i],location=c['location'],schedule=c['rotation']+'; remote camp/lodge',salary=c['pay'],checkedDate='2026-09-23',sourceType='Current employer advert',verification='Advert available / form unverified',category='Remote camp & resource support',essentialRequirements=[c['requirements']],fitEvidence=['KFC Team Member, 2020–2022: food service and customer service','Tesco: customer enquiries, payments and stock','Outlier: written specifications and accurate review records'],gaps=[c['fit'],cost]+(['No professional supervisory experience established; FoodSafe completion not established.'] if supervisor else ['Cook versus helper classification remains unresolved. No professional cook or remote-camp experience claimed.']),decision='Verify first',fitScore=[74,72,66,68][i],careerScore=30,practicalScore=[58,48,22,18][i],noc='62020' if supervisor else None,teer=2 if supervisor else None,nocConfidence='Tentative' if supervisor else 'Unconfirmed',nocReason='Supervising food-service workers provisionally matches NOC 62020, TEER 2; employer classification unverified.' if supervisor else 'Possible NOC 63200, TEER 3, only if preparing and cooking meals is the central work. The advert also describes food preparation/helper duties, which can be NOC 65201, TEER 5. Held as TEER unknown pending duty confirmation; not counted as a confirmed TEER 0–3 vacancy.',sourceExcerpt=c['sourceExcerpt'],sourceUrls=[c['url'],NOC('62020' if supervisor else '63200')]+([] if supervisor else [NOC('65201')]),transport=transport,campEntry=True,blueCollar=True))
(P/'fifo.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
# Preserve the eight earlier identities and application history, while correcting access.
old=json.loads((P/'resources.json').read_text())
for j in old:
 req=j.get('requisition');j['practicalScore']=15
 if req=='744000146514619':
  j['transport']={'category':'western','label':'BC pickup • Ontario acceptance unconfirmed','gateway':'Prince George / Vanderhoof, BC','journey':'Markham → Toronto airport → BC gateway → regional transfer → SGS shuttle. Exact flight and transfer itinerary unverified. Local candidates preferred.','employer_leg':'Advert includes shuttle, accommodation and meals; no Toronto flight coverage stated.','costs':'Ontario-to-BC travel each 14/14 rotation is not promised. Do not book unless Ontario recruitment and pickup are agreed.','licence':'No driving licence listed in the reviewed advert; confirm application requirements.','camp':'Accommodation and meals stated.','rotation':'14 on /14 off','questions':'Will SGS accept a Markham-based applicant without a driving licence, arriving as a passenger? What is the exact pickup and any travel reimbursement?'}
 elif req=='744000147083988':
  j['access_blocked']=True; reason='DIDO advert recruits from Winnipeg; no passenger shuttle or Ontario access confirmed. Not a usable no-driving route from Markham.'
 elif req in ['744000150396309','744000147330538']:
  j['access_blocked']=True;reason='Lakefield is a local shift job, not FIFO. No workable car-free commute from Markham established; relocation would be needed.'
 elif req=='744000145972694':
  j['access_blocked']=True;reason='Burnaby local laboratory job, not FIFO. Requires relocation; not a camp route from Markham.'
 elif req=='744000148823519':
  j['access_blocked']=True;reason='Fort McMurray local site bus is not travel from Ontario. No Toronto FIFO package established; local accommodation and relocation unresolved.'
 elif req=='744000146745319':
  j['access_blocked']=True;reason='Advert says workers must drive to the Sudbury or Timmins depot. Without a driving licence, the stated requirement fails. Passenger exception is not confirmed.'
 else:
  j['practicalScore']=75;j['transport']={'category':'local','label':'Toronto office • not FIFO','gateway':'Toronto office near Union','journey':'Markham → Toronto Union → office. Exact door-to-door commute depends on home location and office days.','costs':'Ordinary GTA commuting; no camp or FIFO package.','licence':'No licence requirement identified in the source reviewed.','questions':'Check the live contract vacancy and hybrid attendance requirement; the earlier source was a job-board mirror.'}
 if j.get('access_blocked'):
  j['practicalScore']=0;j['transport']={'category':'blocked','label':'Not accessible under current constraints','journey':reason,'questions':'Retained for review history; excluded from actionable lists. Revisit only if the employer confirms a workable passenger route or your circumstances change.'};j['gaps']=list(dict.fromkeys([reason]+j['gaps']))
(P/'resources.json').write_text(json.dumps(old,ensure_ascii=False,indent=2))
ex=[{**c,'checkedDate':'2026-09-23'} for c in research['exclusions']]
h=research['candidates'][4];ex.append(dict(employer=h['employer'],title=h['title'],url=h['url'],checkedDate='2026-09-23',reason='Employer page now says unavailable on recheck. Earlier text also required custodial experience not established in Daniel’s record.'))
for j in old:
 if j.get('access_blocked'):ex.append(dict(employer=j['employer'],title=j['title'],url=j['url'],checkedDate='2026-09-23',reason=j['transport']['journey']))
extra=[
('Alamos Gold','Core Technician','https://ca.linkedin.com/jobs/view/core-technician-at-alamos-gold-inc-4429128655','Toronto charter exists, but Class G driving licence is mandatory.'),
('Alamos Gold','Lab Technician (Sample Preparation)','https://www.jobs.ca/alamos-gold-inc/jobs/lab-technician-sample-preparation-ontario-54f8b16c3316','Mirror describes a plausible entry laboratory route, but primary availability, camp and Toronto charter access for this specific role could not be confirmed. Do not transfer transport benefits from other Alamos adverts.'),
('Newmont','Sample Preparation Technician — Brucejack','https://www.jobs.ca/newmont-mining-corporation/jobs/sample-preparation-technician-bc-c31680821d67','Western Canada FIFO pickup only in the source reviewed; Ontario acceptance and flight funding unconfirmed. Preparation-only duties also need TEER assessment. Research lead, not confirmed accessible vacancy.'),
('Coeur Mining','Assay Lab Trainee — Rainy River','https://www.workopolis.com/jobsearch/viewjob/u83LNHEOmSxxLmVqQcX-73GuNcGf205Zx-tCDCAXDZ2sjvcTcwb_E9oqkYh9sKL1','Entry trainee route but advert expressly says camp accommodation is not provided. Residential Rainy River work, not FIFO from Markham.'),
('Coeur Mining','Mine Utility Operator — Entry Level','https://shooniyaajobconnect.com/sites/default/files/job_descriptions/7856%20-%20Mine%20Utility%20Operator%20(Entry%20Level).pdf','Requires G/G2 licence. Camp and travel are not provided.'),
('Coeur Mining','Geotechnical Technician — Open Pit Entry Level','https://shooniyaajobconnect.com/sites/default/files/job_descriptions/7970%20-%20Geotechnical%20Technician%20-%20Open%20Pit%20ENTRY%20LEVEL.pdf','Driving licence required; residential 5/2,4/3 rotation does not establish FIFO.'),
('Coeur Mining','Supply Chain Administrative Assistant','https://shooniyaajobconnect.com/sites/default/files/job_descriptions/7995%20-%20Supply%20Chain%20Admin%20Assistant.pdf','Residential 5/2,4/3 schedule; two years administration/ERP experience required. No Markham FIFO route established.'),
('Levert','Laboratory Technician — Arctic','https://ca.indeed.com/viewjob?jk=9352970931752d19','Requires Class 5 licence, related geotechnical diploma/equivalence and one year sample preparation experience.'),
('Levert','Geological Sampling Technician','https://ca.indeed.com/viewjob?jk=cb9f0ef7c22be216','Must be local to Timmins and hold Class G licence.'),
('WSP','Oil Sands Environmental Technician','https://ca.linkedin.com/jobs/view/oil-sands-environmental-technician-at-wsp-in-canada-4427790434','Reviewed listing no longer accepts applications; Alberta driving and technical experience requirements also fail.'),
('ALS','Baffinland Prep Technician','https://labrulez.com/en-us/all/job/1291','Montreal charter would be relevant, but this posting ended in October 2024. Not a current lead.')]
for employer,title,url,reason in extra:ex.append(dict(employer=employer,title=title,url=url,reason=reason,checkedDate='2026-09-23'))
(P/'fifo-exclusions.json').write_text(json.dumps(ex,ensure_ascii=False,indent=2))
(E/'README.md').write_text('''# Markham access review — 23 September 2026

599 Dexterra and 414 Sodexo current posting titles screened. These are catalog coverage counts, not 1,013 full-advert reviews or suitable vacancies. Selected relevant full adverts were inspected, alongside SGS, Alamos, Coeur/Rainy River, Newmont, Levert, Aramark, ATCO and other sources.

Four new conditional vacancy records: two Ontario pickup roles and two western alternatives. No end-to-end employer-funded Markham/Toronto FIFO role is confirmed as both qualified and accessible. Three cook/prep roles have unknown TEER pending duty confirmation. No driving licence is listed in those adverts; this is not proof no later screen exists.

Six earlier SGS records removed from actionable views because their driving/local-residence/access requirements do not meet the current brief. Existing identities, documents and user application outcomes are preserved. One BC laboratory lead remains separately labelled western access, and Toronto resource-sector work remains local.

See fifo-exclusions.json for individual outcomes and sources. No applications or employer messages sent. No Jev inference was run in this access review; scores and gates are documented local assessments.
''')
print({'new_conditional_records':len(rows),'dated_exclusions_or_holds':len(ex),'old_records_access_blocked':sum(bool(j.get('access_blocked')) for j in old)})
