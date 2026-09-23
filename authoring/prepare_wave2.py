"""Turn individually screened Job Bank pages into a reviewable incremental batch."""
import json,re,html
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
RESEARCH=ROOT.parent/'research'
OUT=ROOT/'authoring/research_september22'
ADS={a['url'].rsplit('/',1)[-1]:a for name in ('wave2_ads','wave3_ads') if (RESEARCH/(name+'.json')).exists() for a in json.loads((RESEARCH/(name+'.json')).read_text())}
D=json.loads((ROOT/'dist/data.js').read_text().split('=',1)[1].rstrip(';\n'))
NOC_URL={str(j.get('noc')):j['teer_source'] for j in D['expansion'] if j.get('teer_source')}
TEER={'11202':1,'13110':3,'13101':3,'62010':2,'62020':2,'13201':3,'33103':3,'13100':3,'13112':3,'63100':3,'12201':2,'22221':2,'41402':1,'41400':1,'11201':1}

# id, decision, fit, career, category, requirements, fit evidence, gap, advert tasks, application focus, NOC
PICKS=[
 ('49590614','Consider',77,92,'ESG, sustainability & environment','BA or equivalent; marketing communications and campaign work; experience an asset','BA Marketing Management|WordPress client websites and PPC/CPA campaign work|MSc climate policy','Last advertised day is 23 September; check the live form before drafting.','Marketing strategy, promotional events, written material and research for an energy-focused business.','promotional research and written materials for energy customers','11202'),
 ('50302217','Verify first',68,41,'Marketing & campaign coordination','One-to-two-year college credential; 7 months to under one year related experience','BA Marketing Management|Two client website projects|PPC/CPA campaign work','The employer may require directly employed marketing coordination; confirm that client projects count.','Plan publicity and information events, communications and written materials.','website and promotional content for a manufacturing business','11202'),
 ('50343640','Verify first',66,43,'Marketing & campaign coordination','College credential; one to under two years experience','BA Marketing Management|WordPress and PPC/CPA client projects|Source review and written corrections','The advert spans policy, business-development and media work beyond documented client projects.','Develop and evaluate communications, web content, briefs and marketing strategies.','written web materials and campaign coordination','11202'),
 ('50318072','Verify first',56,37,'Marketing & campaign coordination','Marketing/business degree; proficiency in web development and Adobe creative tools','BA Marketing Management|WordPress client sites and PPC/CPA campaigns|Written research and review','Adobe Creative Suite, Webflow and video editing are requested; do not claim those tools without evidence.','Trade shows, webinars, marketing materials, email campaigns and social reporting.','trade show material and content updates','11202'),
 ('50225894','Verify first',63,36,'Marketing & campaign coordination','One-to-two years social/digital or brand marketing; shift and weekend availability','BA Marketing Management|PPC/CPA client projects|WordPress site work','Part-time, variable shifts; verify the required social account ownership and Photoshop.','Support social content, PR, SEO/SEM, events and performance reports for the hotel.','website content and paid campaign coordination','11202'),
 ('50261902','Consider',76,28,'Office administration','High school; computer, word processing and spreadsheet skills; one year MS Office','BA and MSc|Client communication and written briefs|Tesco customer enquiries|Outlier documentation','Pay is $18–19 hourly, below preference; verify Markham-to-Thornhill commute.','Monitor customer email/SMS, upload documents and handle data entry and team enquiries.','inbox triage and accurate customer records','13110'),
 ('50260709','Verify first',55,26,'Office administration','One-to-three years administrative or office support, preferably legal or financial','BA and MSc|Outlier source checks and written corrections|Client project documentation','One-to-three years of professional office administration is requested and not established.','Manage calendars, records, correspondence and confidential office tasks.','accurate records and administrative project support','13110'),
 ('50284234','Verify first',57,24,'Office administration','One-to-two years related admin experience; advanced Excel functions; Sage and QuickBooks assets','BA Marketing Management|Retail stock and customer tasks|WordPress client project records','Advanced Excel and Sage/QuickBooks not established; location M9L 2S1 may be a difficult commute.','Maintain purchasing, sales and logistics data, office records and shipment administration.','purchasing and logistics record checks','13110'),
 ('50301889','Consider',75,30,'Property administration','High school; MS Office; property or tenancy experience an asset','Customer enquiries and stock work at Tesco|Outlier records and corrections|BA and MSc','Learn tenancy processes and Yardi; confirm the site schedule and Scarborough commute.','Rent records, tenant enquiries, maintenance work orders and vacancy administration.','tenant enquiries and maintenance records','13101'),
 ('50260271','Verify first',59,30,'Property administration','Organised communication, reporting, records and conflict resolution; no years listed','Tesco customer service|Written research and records|Client communication','Board reporting, property financials and contractor oversight are substantial new duties.','Support a property manager with resident enquiries, letters, invoices and board reports.','resident communications and work-order records','13101'),
 ('50128982','Consider',79,22,'Retail supervision','High school or equivalent; experience an asset','Tesco customer service, payments and stock replenishment|BA Marketing Management','Supervisor title; no formal team management established. Check expectations before applying.','Merchandise ordering, schedules, sales reports and inventory at an auto-glass retailer.','stock, customer enquiries and retail reports','62010'),
 ('50167934','Consider',75,22,'Retail supervision','High school; retail experience an asset; rotating shifts','Tesco customer service, cash and card payments, stock replenishment|KFC team service','Closes 23 September; confirm listing live and availability for night/on-call shifts.','Cashier supervision, merchandise returns, customer requests and stock.','cashier support and shop-floor stock','62010'),
 ('50078101','Verify first',55,23,'Retail supervision','College; seven months to under one year; staff assignment and payroll','BA Marketing Management|Tesco retail customer service and stock','Formal supervisory and payroll experience not documented; unusually high posted wage needs form check.','Staff scheduling, returns, inventory, sales reports and payroll oversight.','stock control and customer service','62010'),
 ('50222269','Verify first',52,22,'Retail supervision','High school; seven months to under one year relevant experience','Tesco retail service, payments and stock|Outlier accurate records','Formal supervision not documented; verify whether pharmacy retail supervision requires dispensary knowledge.','Supervise store staff, schedules, inventory and customer issues.','retail stock and customer enquiries','62010'),
 ('49777496','Consider',82,26,'Food service supervision','High school; employer states no experience and will train','Two years KFC restaurant team work|Tesco customer enquiries, payments and stock','Supervisor training and exact Markham site duties must be confirmed.','Coordinate service staff, stock, schedules and quality control; training offered.','food service routines and training','62020'),
 ('50262057','Verify first',67,23,'Food service supervision','High school or equivalent; seven months to under one year food experience','Two years KFC team service|Tesco customer service and stock','The direct advert omits specific tasks; confirm site and supervision duties, and unusually high posted wage.','Food service supervisor listing with shift, evening and weekend work.','food service and customer handling','62020'),
 ('49985755','Verify first',70,23,'Food service supervision','High school; one to under seven months food service experience','Two years KFC team service|Tesco cash, customer service and stock','No formal staff supervision established; ask about training and North York shifts.','Staff scheduling, food service quality, stock and customer complaints.','food service and stock records','62020'),
 ('50252483','Verify first',54,27,'Logistics','Trades credential or equivalent experience; one to under two years related work','Tesco stock replenishment and customer enquiries|Client coordination and accurate source records','Equivalent qualification and production logistics experience require employer confirmation.','Coordinate customer orders, warehouse work, stock, work logs and reports.','order records and warehouse coordination','13201'),
]

EXCLUDE={
 '50334258':'Requires three to five years marketing experience; no basis to treat client projects as equivalent.',
 '50338908':'Requires three years digital marketing and Adobe tools.',
 '50315087':'Mandarin required.',
 '50262508':'Requires two to five years marketing plus paid Meta campaign ownership.',
 '50271918':'Solo marketing lead requires live Google, Meta and TikTok paid accounts from day one.',
 '50267519':'Condominium precursor licensing course and three years office experience desired; stronger property routes available.',
 '50248885':'Bilingual customer success outreach role; additional language requirement unverified.',
 '50332984':'English and Mandarin required.',
 '50299347':'Cantonese required.',
 '50331163':'Valid driver licence required.',
 '50321549':'Minimum three years executive administrative support.',
 '50195186':'OMVIC licence and additional language required.',
 '50193202':'G licence and vehicle; two to five years construction administration.',
 '50271223':'One to three years HR administration requested.',
 '50312313':'Previous HR work required.',
 '50146585':'Five years recruitment experience.',
 '50218991':'Senior HR business partner, with HR generalist experience; actual site is Waterloo.',
 '50319809':'Senior HR business partner, with HR generalist experience; actual site is Barrie/Waterloo.',
 '50257167':'Automotive/collision experience and a valid G licence required.',
 '50256844':'Valid driver licence and own transportation required.',
 '50278511':'One to three years hospitality supervision, four years hospitality, and Smart Serve required.',
 '50214483':'Partner mirror has no duties or requirements; retail employer page must be checked before TEER claim.',
 '50334923':'Partner mirror has no supervisory duties; listed quick-service team member may be TEER 5.',
}

def label(a):
 s=a['summary']
 m=re.search(r'(?:September|August|July|June|May) \d{1,2}, 2026 (.*?) Location (.*?) \(ON\) Salary (.*?)(?: [^ ]+ Job number)',s)
 if not m:raise ValueError('Could not parse advert identity: '+a['url']+' '+s)
 return m.groups()

rows=[]
for id,decision,fit,career,category,requirements,evidence,gap,excerpt,focus,noc in PICKS:
 a=ADS[id];employer,location,pay=label(a);title=a['text'].split('\n',1)[0].split(' - ',1)[0]
 # Preserve the original capitalization but strip web-page descriptors.
 if id=='49777496':employer='Imperfect Fresh Eats North York'
 direct='This job was posted directly by the employer' in a['summary']
 m=re.search(r'Advertised until\n(\d{4}-\d{2}-\d{2})',a['text']);deadline=m.group(1) if m else None
 salary_floor=None
 money=re.findall(r'\$([\d,]+(?:\.\d+)?)',pay)
 if money:
  n=float(money[0].replace(',',''))
  salary_floor=None if 'hourly' in pay else int(n)
 row=dict(employer=employer,title=title,location=location+', ON',url=a['url'],requisition='Job Bank '+id,salary=pay,salaryMinAnnual=salary_floor,schedule='See advert',deadline=deadline,checkedDate='2026-09-23',sourceType='Job Bank employer direct' if direct else 'Job Bank partner mirror',verification='Advert available / form unverified' if direct else 'Partner advert / original form unverified',category=category,essentialRequirements=requirements.split('; '),fitEvidence=evidence.split('|'),gaps=[gap],decision=decision,fitScore=fit,careerScore=career,noc=noc,teer=TEER[noc],nocConfidence='High' if direct and noc in ('62010','62020','13201') else 'Tentative',nocReason=f'Advert duties provisionally align with NOC {noc}; verify the actual assigned duties and employer classification before relying on TEER.',sourceExcerpt=excerpt,sourceUrls=[a['url']]+([NOC_URL[noc]] if noc in NOC_URL else []),applicationFocus=focus)
 rows.append(row)
ex=[]
for id,reason in EXCLUDE.items():
 a=ADS[id];employer,location,pay=label(a)
 ex.append(dict(employer=employer,title=a['text'].split('\n',1)[0].split(' - ',1)[0],url=a['url'],location=location+', ON',exclusionReason=reason,checkedDate='2026-09-23'))
(OUT/'wave2.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
(OUT/'wave2-exclusions.json').write_text(json.dumps(ex,ensure_ascii=False,indent=2)+'\n')
print('wave2 included',len(rows),'excluded',len(ex))
