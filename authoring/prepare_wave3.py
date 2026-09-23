"""Second screened pass: environmental, office, marketing and pharmacy leads."""
import json,re,runpy
from pathlib import Path

M=runpy.run_path(str(Path(__file__).with_name('prepare_wave2.py')))
ADS=M['ADS'];OUT=M['OUT'];NOC_URL=M['NOC_URL'];TEER=M['TEER'];label=M['label']
PICKS=[
 ('50333890','Consider',90,44,'Marketing & campaign coordination','Marketing/business degree preferred; previous marketing work and driver licence preferred, not required','BA Marketing Management|WordPress sites for two clients|PPC/CPA campaign work|Written source review','Pay is $40–45k; confirm whether onsite duties require travel despite licence being preferred.','Recent-graduate marketing role: website updates, social content, campaigns, event support and performance reports.','website content and campaign reports','11202'),
 ('50174883','Consider',88,43,'Marketing & campaign coordination','One-to-three years relevant work; strong recent graduates encouraged; marketing degree or equivalent','BA Marketing Management|Two business-client WordPress sites|Outlier AI output and factual-claim review|PPC/CPA projects','Hybrid Markham but four office days; confirm the exact client-project experience screen.','Client briefs, campaign coordination and quality checks for AI errors, unsupported claims and inaccurate details.','reviewing campaign deliverables and translating client briefs','11202'),
 ('50178030','Verify first',62,95,'ESG, sustainability & environment','Related master’s degree; one to under two years relevant work; energy and waste knowledge','MSc Climate Change: Environment, Science & Policy|St Helena policy dissertation|Scientific-content review','Direct experience in renewable fuels and industrial technical assessment is not documented; travel may be required.','Research energy and recycling policy, prepare reports and advise on environmental matters.','energy policy research and written recommendations','41400'),
 ('50324395','Consider',82,30,'Office & operations','College/university preferred; Office and database skills; new graduates welcome','BA Marketing Management|Client website briefs|Tesco customer care and stock|Outlier written corrections','QuickBooks not established; pay $22 hourly, below preference.','Support sales and marketing orders, artwork proofs, shipment tracking and invoices.','supplier orders, artwork checks and client communication','13100'),
 ('50253677','Consider',74,27,'Office & operations','Office coordination experience an asset; records, events and admin organization','BA and MSc|Client project coordination|Outlier documentation|Retail customer service','Confirm actual Toronto office address and commute before submitting.','Coordinate invoice and purchase-order records, events, calendars and onboarding logistics.','records, purchasing paperwork and team coordination','13100'),
 ('50333411','Verify first',67,26,'Office & operations','Customer service and MS Office; working knowledge of QuickBooks','Tesco customer enquiries and stock|BA Marketing Management|Written documentation at Outlier','QuickBooks is named as a required working skill and is not established.','Customer orders and enquiries, stock entries, reception and document handling.','customer orders and stock record accuracy','13100'),
 ('50298237','Verify first',76,25,'Pharmacy support','Pharmacy assistant experience an asset; Healthwatch proficiency listed; retail service','Tesco customers, cash/card payments and stock|Outlier source and error checks','Dispensary work and Healthwatch not established; ask if training is provided before applying.','Customer prescription pick-up, stock, patient data and supervised dispensing support.','patient service, inventory and accurate information checks','33103'),
 ('50338955','Verify first',70,24,'Pharmacy support','Pharmacy experience and terminology preferred; customer service and accuracy','Tesco customer service, payment and stock|Outlier information checks','No prior dispensing, Fillware or blister-pack experience; training needs confirmation.','Pharmacy customer service, prescription records, billing and stock.','customer enquiries, stock and prescription record checks','33103'),
 ('50292462','Verify first',72,22,'Pharmacy support','Canadian pharmacy experience preferred; training offered for right candidate','Tesco retail customer service and stock|Outlier written accuracy checks','Schedule 15–37.5 hours weekly; medical terminology and pharmacy software new.','Assist pharmacists, blister packing, stock and patient/customer enquiries.','customer enquiries and stock accuracy','33103'),
 ('50197999','Verify first',66,21,'Pharmacy support','Previous pharmacy experience preferred; Kroll familiarity preferred','Tesco customer and stock work|Outlier source checks and corrections','Part-time Saturday plus weekdays; Junction commute and Kroll training need confirming.','Patient greeting, pick-up, pharmacy stock and administrative records.','stock control and customer records','33103'),
 ('50183228','Verify first',64,23,'Healthcare administration','BA and two years administrative/front desk work preferred','BA and MSc|Tesco front-facing customer service|Outlier documentation','Two years professional front desk is preferred and not documented; Bloor West commute.','Patient greeting, appointment support and clinic administration.','patient enquiries and careful appointment records','13112'),
 ('50326454','Verify first',55,18,'Insurance sales','LLQP licence or willingness to obtain within three months; client prospecting','BA Marketing Management|Tesco customer service|Client website briefs','Licence training/reimbursement, employment status, guaranteed base pay and CEC treatment must be checked; advertised range may depend on commissions.','Build client relationships, explain insurance products and meet regulatory requirements.','prospect research and customer communication','63100'),
]
EXCLUDE={
 '50343649':'Soils engineering and technical soil, air and water monitoring are core requirements; MSc policy work does not establish them.',
 '50343321':'Environmental project manager requires multi-year Phase I/II site assessment and remediation leadership.',
 '50298446':'Senior sustainable-finance advisor with substantial finance and climate programme responsibility.',
 '50265851':'Same Englobe Proposal Administrator already tracked as a prior vacancy; partner mirror is not a new application.',
 '50217386':'Advert states an application deadline of 13 September, earlier than Job Bank mirror expiry.',
 '50171099':'Advert states an application deadline of 8 September, earlier than Job Bank mirror expiry.',
 '50306150':'Two years in a cardiology/specialist office required.',
 '50308024':'One year pharmacy work required for Saturday assistant.',
 '50268925':'Two years pharmacy assistant experience and assistant licence/certificate required.',
 '50275102':'One year pharmacy assistant experience and Italian required.',
 '50241856':'Two years Ontario pharmacy and Fillware experience required.',
 '50208796':'One to under seven months pharmacy experience listed; no dispensary work established.',
 '50338884':'Cantonese required.',
 '50341594':'The partner classified a commission HVAC salesperson as a technical HVAC role; salary is commission-only.',
 '50248734':'Driver licence, North America travel and passport/TN eligibility required.',
 '50292276':'One year B2B and consultative sales required in HVAC/trades.',
 '50333386':'Full-cycle HR, payroll and employee relations responsibilities with prior HR skill requested.',
 '50329611':'Regular travel and office-supervision experience requested.',
 '49603513':'Own transportation listed, and core office supervision not evidenced.',
 '50250552':'Similar Experior commission-based training route already captured; avoid duplicate leads.',
 '50248864':'Job Bank insurance agent tag actually describes senior Salesforce sales/account executive work.',
 '50329351':'Senior insurance advisor requires licence and insurance product expertise plus regional travel.',
 '50188938':'RIBO licence required.',
}
OVERRIDE={
 '50333890':('https://ca.indeed.com/viewjob?jk=802cad8ed650bb95','Marketing Analyst'),
 '50174883':('https://ca.indeed.com/viewjob?jk=3023d9795310997f','Account Executive'),
}

rows=[]
for id,decision,fit,career,category,requirements,evidence,gap,excerpt,focus,noc in PICKS:
 a=ADS[id];employer,location,pay=label(a)
 if id=='50174883':employer='Ad-Wise Agency'
 if id=='50253677':employer='Everison International Group Inc.'
 title=a['text'].split('\n',1)[0].split(' - ',1)[0]
 direct='This job was posted directly by the employer' in a['summary']
 m=re.search(r'Advertised until\n(\d{4}-\d{2}-\d{2})',a['text']);deadline=m.group(1) if m else None
 money=re.findall(r'\$([\d,]+(?:\.\d+)?)',pay)
 floor=None
 if money:
  n=float(money[0].replace(',',''));floor=None if 'hourly' in pay else int(n)
 url, title=OVERRIDE.get(id,(a['url'],title))
 source_urls=list(dict.fromkeys([url,a['url']]+([NOC_URL[noc]] if noc in NOC_URL else [])))
 rows.append(dict(employer=employer,title=title,location=location+', ON',url=url,requisition='Job Bank '+id,salary=pay,salaryMinAnnual=floor,schedule='See advert',deadline=deadline,checkedDate='2026-09-23',sourceType='Employer advert via Indeed' if id in OVERRIDE else 'Job Bank employer direct' if direct else 'Job Bank partner mirror',verification='Advert available / form unverified' if direct or id in OVERRIDE else 'Partner advert / original form unverified',category=category,essentialRequirements=requirements.split('; '),fitEvidence=evidence.split('|'),gaps=[gap],decision=decision,fitScore=fit,careerScore=career,noc=noc,teer=TEER[noc],nocConfidence='Tentative',nocReason=f'Advert duties provisionally align with NOC {noc}; verify the actual assigned duties and employer classification before relying on TEER.',sourceExcerpt=excerpt,sourceUrls=source_urls,applicationFocus=focus))
ex=[]
for id,reason in EXCLUDE.items():
 a=ADS[id];employer,location,pay=label(a)
 ex.append(dict(employer=employer,title=a['text'].split('\n',1)[0].split(' - ',1)[0],url=a['url'],location=location+', ON',exclusionReason=reason,checkedDate='2026-09-23'))
(OUT/'wave3.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
(OUT/'wave3-exclusions.json').write_text(json.dumps(ex,ensure_ascii=False,indent=2)+'\n')
print('wave3 included',len(rows),'excluded',len(ex))
