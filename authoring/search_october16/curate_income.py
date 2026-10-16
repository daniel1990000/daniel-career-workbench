"""Parent-reviewed trainable income roles. Excludes licences, experience gates and duplicate alternatives."""
from pathlib import Path
import json,re,hashlib,datetime,collections
P=Path(__file__).parent
allrows=json.load(open(P/'income-details.json'));candidates=json.load(open(P/'income-candidates.json'))
prior=json.load(open(P/'ranked_records.json'));ids={x['uid']:x['id']for x in prior};nextid=max(int(x['id'].split('-')[1])for x in prior)+1
# Explicit parent-authored duty and application framing for each reviewed family.
families=[
 ('warehouse',r'distribution centre','pick, receive and ship goods, check order accuracy and follow warehouse safety procedures','warehouse information and order accuracy','checking order information and learning the trained material-handling procedures'),
 ('omni',r'omni', 'pick and check online orders, pack items accurately and complete labels', 'order picking and packing', 'checking product selections, quantities and labels'),
 ('overnight',r'overnight','prepare merchandise and labels for store opening and keep the backroom organized','overnight replenishment','checking labels and following the store’s replenishment procedures'),
 ('stocking',r'stocking 1','maintain shelf signs and capacity, work stock and prepare the backroom','stocking and merchandise accuracy','checking shelf information and following the store’s stock-location procedures'),
 ('unloading',r'unloader','receive and unload merchandise, organize overstock and follow safety procedures','receiving and backroom organization','keeping merchandise information consistent and learning the required equipment procedures'),
 ('carts',r'cartpusher','collect carts, assist customers with carry-outs and keep access areas safe','cart collection and store support','responding clearly to requests and learning the approved cart and safety procedures'),
 ('produce',r'produce','check produce quality and rotation, maintain prices and stock displays','produce quality and presentation','checking freshness, dates and shelf information under your food-safety procedures'),
 ('cashier',r'cashier|front end checkout','assist customers at checkout, process transactions and follow register controls','checkout and customer communication','explaining the next step clearly and learning your checkout and escalation procedures'),
 ('otc',r'over.the.counter|health and beauty','maintain shelf information and stock rotation and direct customer queries appropriately','department information and stock accuracy','checking product dates and shelf information and referring questions that need specialist advice'),
 ('fresh',r'dairy|frozen|grocery|food.*consumables','rotate products, check dates and prices and follow cold-chain and hygiene procedures','food department accuracy','checking product dates and labels and learning the department’s hygiene and temperature procedures'),
 ('foodprep',r'deli|meat|bakery','prepare and display food products, check dates and follow hygiene procedures','food preparation and department support','following preparation instructions carefully and completing the required food-safety training'),
 ('modular',r'modular','set fixtures and shelf layouts, print labels and check floor-plan information','merchandise layouts and labels','checking layout information and learning your fixture and shelf-location procedures'),
 ('maintenance',r'maintenance','follow the cleaning program and maintain safe, clean departments and equipment','store cleaning and maintenance support','following the cleaning instructions carefully and completing your equipment and safety training'),
 ('receiving',r'directs store delivery','check delivery documentation, process shipments and organize receiving records','receiving documentation','checking information carefully and learning your receiving, key-control and equipment procedures'),
 ('claims',r'claims','document damaged and returned goods and prepare return and vendor paperwork','returns documentation and accuracy','checking records and labels carefully and learning your returns and disposal procedures'),
 ('fashion',r'fashion','organize fashion merchandise, maintain displays and help customers locate products','fashion department support','explaining information clearly and learning your product-location and display procedures'),
 ('general',r'general merchandise','help customers find products and maintain organized, accurately labelled displays','sales-floor information and customer communication','clarifying a customer’s question and checking product and shelf information before responding')
]
reviewed=[];excluded=[];grouped={}
for x in candidates:
 d=x['detail'];txt=x['full_text'];t=x['title'];i=x['original_index']
 if re.search('overnight|4.?am|5.?am|11pm',t,re.I):excluded.append({'index':i,'url':x['url'],'reason':'Explicit overnight/early-start advert excluded after Daniel confirmed days, evenings and weekends; no night or pre-dawn transport is assumed.'});continue
 if(x['company']=='TJX Canada'and'No experience? No problem!'not in txt):excluded.append({'index':i,'url':x['url'],'reason':'Required experience/licence: outside the explicit no-experience retail template.'});continue
 if(d.get('startDate')or'')<'2026-09-01':excluded.append({'index':i,'url':x['url'],'reason':'Older than September 2026; held out of this fresh immediate-income batch.'});continue
 if d.get('endDate')and d['endDate']<'2026-10-16':excluded.append({'index':i,'url':x['url'],'reason':'Employer closing date has passed.'});continue
 if x['company']=='TJX Canada':
  family=('retail','', 'assist customers, support checkout and fitting rooms, and help with backroom tasks','store teamwork and customer communication','explaining information clearly and learning your checkout, fitting-room and backroom procedures')
  ma=re.search(r'Address:\n(.*?)\nLocation:',txt,re.S);address=ma.group(1).replace('\n',' ').strip()if ma else d['location']
  requirement='No experience required; employer explicitly provides training. Clear communication, teamwork, organization and adaptability. Criminal-record check for candidates aged 18+.'
 else:
  family=next((f for f in families if re.search(f[1],t,re.I)),None)
  if not family:excluded.append({'index':i,'url':x['url'],'reason':'Specialized distribution/other family not promoted; physical/transport details need separate review.'});continue
  ma=re.search(r'Primary Location[^\n]*\n(.*?)\nAre you',txt,re.S);address=ma.group(1).replace('\n',' ').strip()if ma else d['location']
  minimum=re.search(r'Minimum Qualifications[.\s]*\n(.*?)Preferred Qualifications',txt,re.S).group(1)
  assert re.search(r'Age\s*[-–]\s*(16|18) or older',minimum)
  assert not re.search(r'\b(years?|licen[cs]e|certificat|diploma|experience required)\b',minimum,re.I)
  requirement='Only listed formal minimum is age '+('18+'if'18'in minimum else'16+')+'; no prior experience or licence listed. Training in store systems and safe work procedures is needed. Check physical duties and exact shift requirements.'
 base=family[0];city=d.get('location','')+' '+x.get('location','')+' '+address
 city=next((c for c in ['Markham','Scarborough','Richmond Hill','Thornhill','North York','Vaughan','Pickering','Ajax','Mississauga','Toronto']if c.lower()in city.lower()),None)
 if not city:excluded.append({'index':i,'url':x['url'],'reason':'No verified GTA worksite.'});continue
 # A single employer/family/site is one opportunity; full/part-time and repeated requisitions are alternatives, not count inflation.
 group=(x['company'],base,re.sub(r'[^a-z0-9]','',address.lower()))
 paymatch=re.search(r'minimum rate of pay.*?\$([\d]+\.[\d]{2})',txt,re.I)
 if not paymatch:paymatch=re.search(r'rate of pay.*?\$([\d]+\.[\d]{2})',txt,re.I)
 if not paymatch:paymatch=re.search(r'Hourly range:\s*(?:CAD\s*)?\$\s*([\d]+\.[\d]{2})',txt,re.I)
 floor=float(paymatch.group(1))if paymatch else None
 full=d.get('timeType')=='Full time';currentpay=floor is not None and floor>=17.95
 choice=(currentpay,full,d.get('startDate')or'')
 data=(choice,x,family,address,requirement,city,floor)
 if group in grouped:
  old=grouped[group]
  if choice>old[0]:excluded.append({'index':old[1]['original_index'],'url':old[1]['url'],'reason':'Same employer, duty family and worksite; retained the stronger current-pay/full-time/recent alternative instead.','selected_url':x['url']});grouped[group]=data
  else:excluded.append({'index':i,'url':x['url'],'reason':'Same employer, duty family and worksite; counted once, with an alternative requisition retained in evidence.','selected_url':old[1]['url']})
 else:grouped[group]=data
items=list(grouped.values())
# Income effort order: current wage, full-time where offered, nearby worksites, then shifts and deadline.
cityrank={'Markham':0,'Scarborough':1,'Richmond Hill':2,'Thornhill':3,'North York':4,'Toronto':5,'Vaughan':6,'Pickering':7,'Ajax':8,'Mississauga':9}
def sortkey(v):
 _,x,f,address,req,city,pay=v;d=x['detail'];night=bool(re.search('overnight|4.?am|5.?am|11pm',x['title'],re.I));temp=bool(re.search('temporary|seasonal|contract',x['title'],re.I))
 return (pay is None or pay<17.95,night or f[0]=='warehouse',city=='Mississauga',d.get('timeType')!='Full time',cityrank[city],temp,d.get('endDate')or'9999',-(pay or 0),x['title'],address)
items.sort(key=sortkey)
for _,x,f,address,requirement,city,floor in items:
 d=x['detail'];req=d['jobReqId'];employer=x['company'];uid=hashlib.sha256((employer+'|'+req).encode()).hexdigest()[:20]
 rid=ids.get(uid)
 if rid is None:rid=f'O16-{nextid:03}';nextid+=1
 title=x['title'].replace('(CAN)','').strip();mode='Onsite | '+address;night=bool(re.search('overnight|4.?am|5.?am|11pm',title,re.I));temp=bool(re.search('temporary|seasonal|contract',title,re.I))
 time=d.get('timeType')or'Hours type unverified';employment=time+' | '+('Temporary/seasonal; end date to confirm'if temp else'Contract duration and guaranteed hours to confirm')
 wageconflict=floor is not None and floor<17.95
 pay='CAD $'+f'{floor:.2f}'+'/hour advertised'+(' | stale figure below current $17.95 general minimum; confirm corrected wage'if wageconflict else' starting rate; confirm offer')if floor else'Hourly pay not stated in retrieved advert; confirm before applying'
 if employer=='TJX Canada':
  pm=re.search(r'Hourly range:\s*\$\s*([\d.]+)[-–]\$?\s*([\d.]+)',x['full_text'])
  if pm and not wageconflict:pay=f'CAD ${pm.group(1)}-${pm.group(2)}/hour advertised range; offer to confirm'
 commute=('Markham worksite; check exact door-to-door route and shift times.'if city=='Markham'else city+' worksite; public-transit route and travel time from Markham are unverified. No paid transport is promised.')
 if night:commute+=' Early/overnight duty requires a specific no-driving transport plan; ordinary daytime transit cannot be assumed.'
 gap='Days/evenings/weekends, standing and lifting up to 23 kg confirmed by Daniel. Confirm exact weekly hours, start/finish times, work-permit conditions and training. '+commute
 if wageconflict:gap+=' Advert still quotes a rate below Ontario’s current general minimum: confirm the corrected rate before accepting.'
 if temp:gap+=' Seasonal/temporary work does not provide permanent-job stability.'
 if f[0]=='otc':gap+=' Learn privacy boundaries and refer clinical questions to pharmacy staff; no clinical qualification is claimed.'
 if f[0]=='warehouse':gap+=' Up to 50 lb repeated lifting and ten-hour standing/walking shifts, steel-toe boots and equipment training are explicit. Perishable work can involve +12 to -24 C; confirm full conditions and transport before applying.'
 if f[0]=='foodprep':gap+=' Food preparation, slicers/ovens and hygiene procedures require training; no prior food-service experience is presented.'
 summary=f'Business graduate with paid AI information review and freelance business website projects. Clear client communication, checking against detailed criteria and documented corrections offer relevant starting evidence for {f[3]}.'
 opening=f"I'm applying for {title} at {address}. I would bring careful checking and clear communication to the work on {f[3]}."
 specific=f'I would apply that care when {f[4]}. I would learn your systems and work procedures through the required training, ask when a detail is unclear and keep colleagues informed. I am available for days, evenings and weekends.'
 row={'uid':uid,'id':rid,'employer':employer,'title':title+' | '+city,'requisition':req,'url':x['url'],'application_url':x['url'],'source_pool':'income','source_index':x['original_index'],'route':'income','priority':'Optional income','eligibility':'Verify first','checked':'2026-10-16','checked_at':x.get('source_checked_at')or'2026-10-16T00:46:00Z','kind':'october16','cohort':'16 October | income routes','new_vacancy':True,'packet':True,'state':'advert_live','initial_stage':'Prepared - confirm hours, pay and conditions','source_type':'Full employer Workday advert and current board listing','document_version':'16 October 2026 | v15 corrected employment | Newsreader / Libre Franklin','source_urls':[x['url']]+(['https://www.ontario.ca/document/your-guide-employment-standards-act-0/minimum-wage']if wageconflict else[]),'source_text_sha256':hashlib.sha256(x['full_text'].encode()).hexdigest(),'location':city+', ON | '+address,'employment':employment,'mode':mode,'pay':pay,'lane':'Optional income | trainable store roles','duties':f[2].capitalize()+'.','requirements':requirement,'reason':'A verified employer advert with an explicit entry route and no prior sector-experience gate. Actual freelance client communication and paid checking work support a training-based application. '+('Full-time hours type is listed.'if time=='Full time'else'Part-time/variable hours need checking; this is an income option, not a cleared stable career match.'),'gap':gap,'summary':summary,'evidence':summary,'cover_open':opening,'cover_specific':specific,'posting_note':'Full employer advert retrieved 16 October. Compared job-family duties and every distinct requirement clause; checked this requisition’s actual worksite, dates, pay and time type. Repeated same-family/site postings are counted once. Final form untested.','form_note':'Apply through the external employer Workday posting. Existing employees use the internal route. Confirm current acceptance, exact hours, training and employment conditions before submitting. Give day/evening/weekend availability accurately; do not select unrestricted or overnight availability. Login-only questions and final uploads remain unverified. The letter is supporting material if no cover upload is offered.','application_note':'Prepared, not submitted. Days/evenings/weekends and standing/lifting up to 23 kg are confirmed. Do not claim overnight availability, prior sector experience or indefinite work authorization.','transport_note':commute,'teer_note':'Optional income only. No skilled NOC/TEER or CEC eligibility has been established; store-support duties may fall outside skilled-work routes.','income_family':f[0],'income_site':address,'night_or_early':night,'wage_conflict':wageconflict,'posted_date':d.get('startDate'),'income_worksite_group':'|'.join([employer,f[0],re.sub(r'[^a-z0-9]','',address.lower())])}
 if wageconflict:row.update(salary_floor=None,salary_basis='Advertised rate is stale; current pay is unverified and excluded from salary comparisons.')
 if d.get('endDate'):row['deadline']=d['endDate']
 reviewed.append(row)
(P/'income-selected.json').write_text(json.dumps(reviewed,indent=2,ensure_ascii=False));(P/'income-screening.json').write_text(json.dumps(excluded,indent=2,ensure_ascii=False))
print(json.dumps({'income_roles':len(reviewed),'full_time':sum(x['employment'].startswith('Full time')for x in reviewed),'night_early':sum(x['night_or_early']for x in reviewed),'wage_conflicts':sum(x['wage_conflict']for x in reviewed),'employers':dict(collections.Counter(x['employer']for x in reviewed)),'cities':dict(collections.Counter(x['location'].split(',')[0]for x in reviewed))},indent=2))
