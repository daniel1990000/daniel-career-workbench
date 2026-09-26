"""Build the 26 September shortlist from inspected, cached vacancy evidence.

No employer advert is reproduced in the public data. Existing records are untouched.
"""
import json, re, sys, hashlib
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SRC=Path('/workspace/scratch/8f9a0bc80f6c/research')
sys.path.insert(0,str(SRC))
from screen import duplicate

SELECTED=list(range(0,6))+list(range(7,21))+list(range(22,26))+list(range(27,32))+[34,35,36,38,42,43,44,45,48]+list(range(50,60))+[60,64,65,66,71,73,75,78,80,81,82,83,84,85,86,87,88,89,90,91,95,96,99,101,102,104,115,117,118,119,120,121,122,131,132,133,135,136,137,138,139,140]

# Individual emphasis, paraphrased after reading the duties. This also drives the
# application letter's role-specific sentence and the resume's target statement.
FOCUS={
0:'office correspondence and orderly information handling',
1:'appointment coordination and preparation of office reports',
2:'client enquiries and accurate administrative documents',
3:'office communication and maintaining useful records',
4:'coordinating office information and supporting daily administration',
5:'appointment follow-up and keeping client information organised',
7:'office procedures and coordination of dental-practice administration',
8:'maintaining office procedures and preparing clear reports',
9:'office coordination and keeping administrative work on schedule',
10:'office supplies, reports and day-to-day administrative coordination',
11:'school administration and clear communication with families',
12:'organising office work and checking administrative reports',
13:'reviewing office procedures and assembling information for reports',
14:'office services and organising administrative priorities',
15:'audience research and developing evidence-based communications',
16:'website content and research into customer preferences',
17:'brand communications and publicity materials for restaurant audiences',
18:'market research and turning survey findings into useful reports',
19:'website content and written material for digital campaigns',
20:'online promotion and coordinating event-related communications',
22:'research, briefing material and executive correspondence',
23:'organising correspondence and preparing information for management',
24:'meeting preparation and clear written reports',
25:'coordinating information and producing executive documents',
27:'research and administrative support for a freight business',
28:'comparing supplier quotations and following delivery arrangements',
29:'supplier communication and reviewing purchase terms',
30:'sourcing industrial supplies and assessing supplier offers',
31:'supplier research and comparing purchasing terms',
34:'tracking work orders and preparing progress reports',
35:'development research and online business promotion',
36:'researching user problems and documenting practical solutions',
38:'responding to computer users and maintaining clear issue records',
42:'office coordination and preparation of administrative information',
43:'reviewing office procedures and keeping reports organised',
44:'administrative reporting and coordination of office procedures',
45:'researching communications material and writing for public audiences',
48:'consumer research and preparation of reports and website content',
50:'coordinating food service and keeping service records accurate',
51:'organising café service and responding to customer concerns',
52:'service coordination and monitoring supplies and waste',
53:'coordinating food preparation teams and checking service quality',
54:'guest concerns and clear records of supplies and service',
55:'food-service coordination and ordering information for the kitchen',
56:'service schedules and communication between kitchen and service teams',
57:'customer concerns and maintaining consistent restaurant service',
58:'food-service planning and coordination during events',
59:'café service schedules and clear kitchen supply records',
60:'restaurant service coordination and responding to guest concerns',
64:'stock availability and customer service in a grocery department',
65:'counter-service coordination and handling stock shortages',
66:'cash handling and reliable convenience-store service',
71:'stock replenishment, customer enquiries and store-team coordination',
73:'daily food-service organisation and supplier communication',
75:'restaurant workflow and keeping supplies organised',
78:'catering coordination and communication about supplies',
80:'daily restaurant service and responding to guest concerns',
81:'restaurant operations and organising stock availability',
82:'daily food-service planning and supplier communication',
83:'supporting daily restaurant operations and guest service',
84:'restaurant coordination and maintaining useful supply information',
85:'restaurant workflow and responding to customer concerns',
86:'daily service coordination and checking operational information',
87:'restaurant organisation and keeping supplies available',
88:'supporting service workflow and resolving supply shortages',
89:'guest service and assisting with restaurant operations',
90:'customer service and coordinating a small service team',
91:'restaurant organisation and communication around service',
95:'store operations and resolving customer and stock issues',
96:'convenience-store operations and organising stock availability',
99:'bakery-store coordination and responding to customer concerns',
101:'café floor coordination and keeping daily service organised',
102:'café operations and addressing customer and supply issues',
104:'supporting store operations and organising merchandise',
115:'supplier communication and resolving stock shortages',
117:'recruitment administration and careful handling of applicant information',
118:'interview coordination and clear communication with applicants',
119:'office work allocation and preparation of accurate reports',
120:'operational reporting and coordinating work priorities',
121:'organising office tasks and communicating work priorities',
122:'digital records and clear reports for operational decisions',
131:'food-service coordination and keeping accurate production records',
132:'kitchen-team coordination and preparation of service reports',
133:'food-service coordination and responding to customer concerns',
135:'banquet-service organisation and keeping supply records',
136:'service-team coordination and clear kitchen order information',
137:'office reporting and coordination of administrative priorities',
138:'office procedures and organising information for reports',
139:'reviewing office processes and coordinating meetings and reports',
140:'office coordination and assembling information for business reports',
}

EXTRA={
0:'Pay is well below the preference; the advert treats experience as an asset.',
1:'Office administration, HR paperwork and budget responsibilities need an honest discussion of transferable rather than directly held duties.',
4:'Payroll and specialist office software are not established.',
5:'This is an administrative secretary advert, not an SDR role. Bookkeeping, payroll, Sage and QuickBooks are unconfirmed; verify that there is no prospecting or sales quota.',
7:'Dental systems, medical administration and practice procedures are new.',
10:'Formal staff supervision and budgeting are not established.',
11:'Business education is relevant; school admissions work and supervision of 5–10 staff are not established. Verify that the job is administrative, without recruitment sales targets.',
12:'Supervision of 5–10 people and payroll are significant gaps.',
15:'The requested creative tools include Final Cut Pro and Adobe applications; proficiency is not established. Two years of formal marketing employment is not documented.',
16:'The advert lists Markham and Aurora. Confirm a Markham assignment, no individual sales quota and whether prior supervision of 5–10 people is essential.',
17:'Brand strategy, media spokesperson duties and staff supervision go beyond the confirmed website and campaign projects.',
18:'The academic research methods are relevant; real-estate consulting and staff management are not established.',
19:'WordPress is established; AEM, Adobe design tools, Figma, Shopify and MailChimp proficiency are not. Staff supervision is also a gap.',
20:'No professional event-production, spokesperson or staff-management history is claimed.',
22:'Childcare-sector administration and a formal executive-assistant position are not established.',
23:'Sahel research is not art-market expertise or employment with African organisations.',
24:'A formal executive-assistant position and specialist business systems are not established.',
25:'Formal executive support, meeting coordination and office systems need verification.',
27:'No freight-sector or formal executive-assistant employment is established.',
28:'The Chinese-sourcing project supports supplier comparison, but paid procurement tenure and awarding business contracts are not established.',
29:'Sourcing experience is a personal/commercial project, not a procurement job; confirm acceptance against the 1–2 year requirement.',
30:'Industrial purchasing, logistics responsibility and supervision of 5–10 staff are substantial gaps.',
31:'ERP, internal audit and professional cost analysis are not established. Mandarin and Korean are listed as assets, not claimed skills.',
34:'No construction logistics employment, warehouse coordination or materials-planning system experience is established.',
35:'The listed work is development research and marketing, but the business-development title is ambiguous. Verify that the actual role has no outbound prospecting or sales targets before applying.',
36:'No paid helpdesk tenure or incident-management software experience is established. Client website work is the closest practical evidence.',
38:'Network support, access administration and business-system troubleshooting are not established; this is a technical stretch.',
42:'Medical-office systems and formal office-coordinator experience are not established.',
45:'Communications and degree evidence fit. Verify the employer identity and actual team responsibilities; Job Bank’s green-job label is employer supplied, not verified environmental work.',
48:'WordPress and academic SPSS are established, but SAS, medical-equipment sales and formal market-research tenure are not. Confirm no sales targets; Mandarin is only an asset.',
50:'Fine-dining and Halal cuisine knowledge are not established.',
51:'First supervisory role; the advert includes responsibility for 11–15 people.',
54:'Vegetarian cuisine and establishment-specific kitchen knowledge need learning.',
55:'Kitchen management, hiring and coordination of 5–10 staff are new responsibilities.',
56:'Supervision of 16–20 staff is a substantial stretch.',
57:'Italian fine-dining knowledge is not established.',
58:'Event catering leadership and venue-specific food practices are new.',
59:'Café kitchen leadership and menu-specific knowledge are not established.',
60:'Smart Serve is confirmed. Dim sum/Cantonese cuisine knowledge and supervision of 16–20 staff are not. Mandarin and Cantonese are assets, not claimed languages.',
64:'No meat handling, butchery or Halal product expertise is claimed. Verify that specialist meat-department experience is trainable.',
73:'This would be a first management role, including responsibility for 11–15 staff.',
75:'Restaurant cost control and accounting software are not established.',
78:'No prior catering leadership or client-event contracting is established.',
83:'Assistant-manager route with a smaller team; scheduling and performance reviews would be new.',
88:'Assistant-manager route; the posted threshold is under one year, but management and food-safety accountability remain new.',
89:'Assistant-manager route; budgeting, performance reviews and scheduling are not previously held duties.',
90:'The employer is Freshly Squeezed; verify the actual operation and whether alcohol service forms part of this role.',
95:'Retail operations are relevant, but store-wide budgets and hiring responsibility are not established. Confirm the role has no personal sales target.',
96:'Fuel-site safety, payroll and store-management systems are new. Hours are stated biweekly; pay calculations use half that range per week.',
99:'The advert concerns bakery-store management, with no baking qualification listed. Confirm that practical baking is not a hidden requirement.',
101:'More than 20 direct reports is a substantial leadership gap, despite the low posted experience threshold. This is a separate Toronto location.',
102:'More than 20 direct reports is a substantial leadership gap, despite the low posted experience threshold. This is a separate North York location.',
104:'Formal retail management, payroll and hiring are not established. Confirm the assistant role’s training and any sales targets.',
115:'A lower posted experience threshold, but first-time staff management and budgeting still require employer acceptance.',
117:'Recruitment systems, Ontario employment procedures, grievance handling and dispute settlement are not established.',
118:'No formal recruitment or HR-policy experience is established.',
119:'Formal staff supervision and Adobe Suite proficiency are not established; this is a step into leadership.',
120:'Equipment troubleshooting and direct staff supervision are not established.',
121:'This is a first supervisory application; office equipment support and training staff would be new.',
122:'Auction appraisal, warehouse operations and management experience are not established; a substantial operational stretch.',
131:'Wholesale bakery production leadership is not established.',
132:'Pay is below preference; 75 hours biweekly equals 37.5 weekly for the annual equivalent.',
135:'Banquet kitchen leadership is new; the low hourly rate is below preference.',
137:'Payroll administration, conflict resolution and supervising office work are not established.',
139:'The manager title describes office administration in the advert; no prior payroll or personnel-management experience is claimed.',
140:'The advert describes administrative coordination, not financial advice. Budget responsibility and formal project coordination need verification.',
}

ROUTES={
'13110':('admin','Office & administration',59,49),
'13100':('admin','Office & administration',55,48),
'12100':('executive','Executive & project support',56,57),
'11202':('marketing','Marketing, research & communications',69,76),
'41402':('marketing','Marketing, research & communications',63,72),
'12102':('procurement','Procurement & supply chain',62,59),
'13201':('logistics','Procurement & supply chain',49,48),
'22221':('support','Technical support & operations',57,56),
'62020':('foodsupervisor','Food-service supervision',54,32),
'62010':('retailsupervisor','Store operations & supervision',52,32),
'60030':('foodmanager','Food-service management',43,33),
'60020':('retailmanager','Store operations & supervision',42,32),
'12101':('hr','People & recruitment administration',48,54),
'12010':('officesupervisor','Office & operations supervision',45,45),
}
BASEGAPS={
'admin':'Transferable research, document checking and customer communication are established; directly employed office-administration tenure is not.',
'executive':'Research and written communication transfer; prior C-suite calendar, travel and executive support are not established.',
'marketing':'Marketing degree, two business websites and PPC/CPA work are established. Confirm whether the scope and duration of those projects satisfy the experience requirement.',
'procurement':'Supplier sourcing and negotiation are established as a personal/commercial project, not salaried procurement employment.',
'logistics':'Stock replenishment and written review transfer, but they do not establish professional logistics experience.',
'support':'WordPress client projects and customer service transfer; enterprise helpdesk and systems-administration experience are not established.',
'foodsupervisor':'KFC food-service experience meets the broad sector background. This would be a first supervisory job; no scheduling, hiring, cost-control or food-handler certification is claimed.',
'foodmanager':'A substantial first-management stretch from KFC service and business study. No prior restaurant management, staff scheduling, budgets or hiring responsibility is claimed.',
'retailsupervisor':'Tesco customer assistance and stock replenishment are relevant; no prior staff supervision is claimed. Confirm that the role has no individual sales quota.',
'retailmanager':'A first-management stretch from Tesco service and stock work. Budgeting, hiring and staff performance management are not established; verify any sales expectations.',
'hr':'Careful review and communication transfer, but recruitment, HR systems and employment-policy practice are not established.',
'officesupervisor':'Written review and concurrent project work transfer; formal team supervision and office-operations management are not established.',
}

def annual(j):
    pay=j['pay'];nums=[float(x.replace(',','')) for x in re.findall(r'\$([\d,]+(?:\.\d+)?)',pay)]
    lo,hi=j.get('hours_min'),j.get('hours_max')
    if 'bi-weekly' in pay.lower() and lo:lo,hi=lo/2,hi/2
    if nums and 'hourly' in pay and lo:return round(min(nums)*lo*52),round(max(nums)*hi*52),lo,hi
    if nums and re.search(r'weekly',pay,re.I):return round(min(nums)*52),round(max(nums)*52),lo,hi
    if nums and 'annua' in pay:return round(min(nums)),round(max(nums)),lo,hi
    return None,None,lo,hi

JOBS=[]
jb=json.load(open(SRC/'jobbank_screenable.json'))
for i in SELECTED:
    s=jb[i];noc=str(s['noc']);route,lane,fit,career=ROUTES[noc]
    floor,ceiling,hlo,hhi=annual(s)
    decision='Stretch' if route in ['foodsupervisor','foodmanager','retailsupervisor','retailmanager','officesupervisor','hr','logistics'] else 'Verify first'
    if i in [0,45]:decision='Consider';fit=74 if i==45 else 70
    if i in [36,58,83,88,89,115]:fit+=7
    if i in [15,16,19,30,38,48,56,60,101,102,122]:fit-=7
    if i==35:route='marketing';lane='Marketing, research & communications'
    pay=s['pay'].replace('WEEKLY','').replace('  ',' ').strip()
    if ceiling and ceiling<60000:pay+=' · below $60k preference'
    elif floor and floor<60000:pay+=' · range starts below $60k preference'
    j={k:s.get(k) for k in ['employer','title','requisition','url','application_url','location','deadline','posted','source_type']}
    j.update(source_record=f'Job Bank {s["requisition"]}',source_status='Advert accessible; advertised end date current on 26 September. Employer identity and later application screens not independently verified.',
        pay=pay,salary_floor=floor,salary_ceiling=ceiling,hours_min=hlo,hours_max=hhi,pay_below_preference=bool(ceiling and ceiling<60000),
        salary_basis='CAD; hourly annual equivalents use the minimum and maximum hours actually advertised, including biweekly adjustment. Not guaranteed annual earnings.',
        employment=re.sub(r'\s+',' ',s.get('employment','')).strip(),mode='Hybrid' if '\nHybrid\n' in s['text'] else 'On-site',
        route=route,lane=lane,focus=FOCUS[i],duties=FOCUS[i][0].upper()+FOCUS[i][1:]+'.',
        requirements='Education: '+re.sub(r'\s+',' ',s['education'])+'. Experience: '+re.sub(r'\s+',' ',s['experience_required'])+'. English. Read the source for the complete duty and software list.',
        gap=BASEGAPS[route]+' '+EXTRA.get(i,''),fit_score=fit,career_score=career,practical_score=68 if 'Markham' in s['location'] else 57,
        priority=decision,noc=noc,teer=int(noc[1]),noc_confidence='Employer-posted code; provisional duty review',
        teer_note=f'The Job Bank advert links to NOC {noc} (TEER {noc[1]}). The listed work is consistent at a broad level; confirm the actual job duties and classification. The label is not a guarantee of immigration eligibility.',
        application_note='Review the full advert and the specific gaps before sending. Confirm the workplace, shift times and transit journey from Markham. No application submitted.',
        transport_note='Accepted search locality; exact door-to-door transit route and shift feasibility remain unverified. No driving requirement found in the inspected advert.',
        selection_index=i)
    JOBS.append(j)

def ats(file,index,**fields):
    s=json.load(open(SRC/file))[index]
    j={k:s.get(k) for k in ['employer','title','requisition','url','application_url','location','posted','source_type']}
    j.update(source_record=s['requisition'],source_status='Live employer ATS advert inspected 26 September; later application questions unverified.',
        employment='Full-time; confirm contract terms',mode='Remote' if s.get('remote') or 'Remote' in s['location'] else 'On-site; attendance to confirm',
        deadline=None,salary_floor=None,salary_ceiling=None,practical_score=80 if s.get('remote') else 66,
        noc_confidence='Provisional duty assessment',
        application_note='Review the full advert, conditions and documents, then apply. Use actual permit dates. No application submitted.',
        transport_note='Confirm required attendance and the transit journey from Markham; a city match is not a checked commute.')
    j.update(fields);JOBS.append(j)

ats('boards1_candidates.json',1,employer='Open Farm',route='hr',lane='People & recruitment administration',focus='employee records and onboarding coordination',duties='Support onboarding, people records, recruiting logistics, internal communications and office coordination.',requirements='No minimum years stated in the advert; organised administration, communication and comfort with changing priorities. Four days per week in the Toronto office.',gap='No HRIS, payroll, benefits administration or formal recruiting experience is established. Stronger entry route than HR-officer posts; pay is below preference.',priority='Consider',fit_score=76,career_score=65,noc='12101',teer=2,pay='CAD $50,000–$55,000/year · below $60k preference',salary_floor=50000,salary_ceiling=55000,mode='Toronto office, four days/week')
ats('boards1_candidates.json',6,employer='Clipboard',route='research',lane='Research & business operations',focus='investigating operational problems and explaining practical improvements',duties='Generalist operations work, including investigating problems, using evidence and improving processes; exact team placement varies.',requirements='No prior industry experience required; strong reasoning, written communication and ownership. Case-based selection. Canada included in remote locations.',gap='The advert is ongoing hiring rather than one finite vacancy. Exact assignment, employment entity and Canadian compensation terms need confirmation; no prior strategy-consulting role is claimed.',priority='Consider',fit_score=78,career_score=69,noc='11201',teer=1,pay='USD $50,000–$80,000/year in ATS · Canadian payroll and currency treatment to confirm',salary_floor=None,salary_ceiling=None,mode='Remote, Canada eligible',employment='Full-time; ongoing recruitment',practical_score=85)
ats('boards1_candidates.json',22,employer='Range',route='impact',lane='Social impact & research',focus='partner research and clear reporting on social-impact activity',duties='Support partnership research, charitable due diligence, grants administration, impact reporting and event logistics.',requirements='Related degree, strong writing and organisation; 1–3 years of charitable/nonprofit experience is an asset. Around 10% travel advertised.',gap='Grant administration, corporate giving and nonprofit employment are not established. Confirm travel logistics without a driving licence and acceptability of the research/marketing background.',priority='Consider',fit_score=77,career_score=90,noc='11202',teer=1,pay='CAD $58,000–$65,000/year · range starts below $60k preference',salary_floor=58000,salary_ceiling=65000)
ats('boards1_candidates.json',30,employer='Affirm',route='writing',lane='Marketing, research & communications',focus='clear product messaging across web, email and in-app communications',duties='Write product and campaign copy, develop reusable messaging and work with design, product and legal teams.',requirements='Two or more years in copywriting/content design; experience across email, web and product messages, UX writing and legal/compliance review.',gap='Substantial stretch: web content and AI review are established, but two years of product copywriting, email/in-app work and compliance review are not. Prepare relevant samples before investing in the process.',priority='Stretch',fit_score=49,career_score=79,noc='51111',teer=1,pay='CAD $80,000–$100,000/year',salary_floor=80000,salary_ceiling=100000,mode='Remote, Canada',practical_score=86)
ats('boards2_candidates.json',5,employer='Cohere',route='ai',lane='AI evaluation & research',focus='careful annotation and evaluation of language-model output',duties='Assess and annotate AI output against task guidance, applying careful reasoning and consistent written judgement.',requirements='At least one year of relevant AI evaluation/annotation experience; independent contractor availability around 16 hours a week.',gap='Outlier experience is directly relevant, but this is part-time contract work. NOC/TEER and immigration treatment are unconfirmed; do not treat it as a confirmed skilled employee route.',priority='Verify first',fit_score=88,career_score=68,noc=None,teer=None,pay='CAD $30/hour; about 16 hours/week · part-time contractor',salary_floor=24960,salary_ceiling=24960,employment='Independent contractor, part-time',mode='Remote, Canada',practical_score=83,teer_note='Unclassified: annotation can fall into different occupations depending on the actual specialist duties. Contractor work requires separate immigration eligibility analysis.')
ats('boards2_candidates.json',26,employer='StackAdapt',route='technicalmarketing',lane='Marketing, research & communications',focus='investigating campaign issues and using data to improve ad operations',duties='Support technical campaign operations, investigate data issues and improve workflows using queries, automation and analytical reasoning.',requirements='Analytical problem solving, comfort with technical tools and AI-assisted work; SQL knowledge or willingness to learn. Review specific coding and advertising-platform expectations.',gap='PPC/CPA and academic analysis are relevant; production SQL, APIs, app attribution and professional scripting are not established. This is a technical stretch, not an experienced ad-operations profile.',priority='Stretch',fit_score=62,career_score=76,noc='11202',teer=1,pay='CAD $76,000–$104,500/year',salary_floor=76000,salary_ceiling=104500,mode='Remote, Canada',practical_score=85)
ats('boards2_candidates.json',37,employer='Flipp',route='marketing',lane='Marketing, research & communications',focus='campaign setup, pacing and clear performance reporting',duties='Set up digital campaigns, track budgets and delivery, investigate anomalies and prepare performance reporting.',requirements='One to three years of relevant work or equivalent practical experience; campaign accuracy, analytical skills and organised execution.',gap='PPC/CPA work is relevant, but dates, platform depth and campaign scale are not documented. Confirm the practical-equivalence route; no budget or performance metric is invented.',priority='Consider',fit_score=79,career_score=80,noc='11202',teer=1,pay='CAD $60,000–$65,000/year',salary_floor=60000,salary_ceiling=65000,mode='Remote, Canada',practical_score=87)
ats('boards2_candidates.json',46,employer='AppDirect',route='support',lane='Technical support & operations',focus='understanding customer issues and documenting clear support responses',duties='Provide first-line technical product support, investigate customer issues and document or escalate cases.',requirements='One to two years of support/helpdesk work, ideally SaaS; ticketing-system familiarity. Technical web concepts and French are additional assets.',gap='Customer service and client WordPress work transfer, but ticketing systems and paid SaaS helpdesk tenure are not established. No French proficiency or API expertise is claimed.',priority='Verify first',fit_score=61,career_score=61,noc='22221',teer=2,pay='Pay not stated in inspected advert')
ats('smart_candidates.json',40,employer='University Health Network',route='medicaladmin',lane='Research & medical administration',focus='study-visit coordination and accurate research-program records',duties='Support the Diabetes Research Program through scheduling, records, office coordination and study-material shipments.',requirements='Office-administration diploma or equivalent, 1–2 years of experience and computer/Office skills. Medical terminology and healthcare experience are assets.',gap='No medical-office experience or clinical-sample shipping training is established. Confirm the education-equivalence route and required shipping training before undertaking those duties. Temporary and below pay preference.',priority='Verify first',fit_score=62,career_score=73,noc='13112',teer=3,pay='CAD $23.14–$28.92/hour; 37.5 hours/week · below $60k preference',salary_floor=45123,salary_ceiling=56394,deadline='2026-10-02',employment='Temporary full-time, approximately six months',mode='Toronto General Hospital, Monday–Friday 8 a.m.–4 p.m.')
ats('smart_candidates.json',66,employer='Torstar',route='writing',lane='Marketing, research & communications',focus='background research, briefing materials and media-coverage reporting',duties='Prepare media materials and briefings, maintain communications calendars, support events and compile coverage reports.',requirements='Relevant post-secondary education or demonstrable experience, 1–3 years of related work, a writing portfolio and media/calendar-tool familiarity.',gap='Source-led writing and marketing education transfer. Professional media databases, newsroom PR, press-release/pitch samples and campaign reporting need evidence. Include appropriate samples rather than claiming they already exist.',priority='Verify first',fit_score=72,career_score=82,noc='11202',teer=1,pay='Pay not stated in inspected advert',deadline='2026-10-02')
ats('smart_candidates.json',104,employer='Fairmont Royal York',route='foodimpact',lane='Food-service management',focus='colleague dining, feedback and food-waste reduction',duties='Coordinate the colleague restaurant, staff schedules, dining feedback and waste-reduction initiatives.',requirements='Prior POS experience, communication and organisation. Three years as an assistant restaurant manager and union experience are described as assets.',gap='Substantial leadership stretch: KFC service, Tesco payments, Smart Serve and climate study are relevant; previous restaurant management, food-safety leadership and menu engineering are not established.',priority='Stretch',fit_score=54,career_score=64,noc='60030',teer=0,pay='CAD $60,960–$73,000/year',salary_floor=60960,salary_ceiling=73000,mode='Toronto, Fairmont Royal York',application_note='The employer requires an AssessFirst questionnaire after applying. Review management expectations and shift commute before submitting.')

ops=json.load(open(SRC/'operations_new.json'))['jobs']
for s in [ops[0],ops[3]]:
    is_proc=s['requisition']=='R34592'
    j={k:s.get(k) for k in ['employer','title','requisition','url','application_url','location','deadline','posted','source_type']}
    j.update(source_record=s['requisition'] or 'Jobvite ofEIAfwV',route='procurement' if is_proc else 'staging',lane='Procurement & supply chain' if is_proc else 'Technical support & operations',
        focus='supplier information, member enquiries and digital catalogue updates' if is_proc else 'checking work instructions and preparing accurate hardware kits',
        duties='Maintain purchasing records, support suppliers and members, and update procurement websites and catalogues.' if is_proc else 'Assemble hardware kits, prepare and test devices, and maintain inventory/deployment records.',
        requirements='Related business degree and 1–3 years in procurement, administration, customer service or related business work; Microsoft 365. ERP and CMS experience are assets.' if is_proc else 'High-school qualification, basic computer skills including O365/NetSuite, ability to follow work orders and lift up to 50 lb; endpoint tools are assets.',
        gap='Customer-service tenure, business education, WordPress and personal/commercial Chinese sourcing are relevant. Professional procurement, Workday and SharePoint depth are unconfirmed; pay and hybrid days need checking.' if is_proc else 'NetSuite and practical device imaging are not established. Pay is below preference. Confirm training, physical requirements and which duties dominate the NOC classification.',
        pay='Pay not stated; verify base salary' if is_proc else 'CAD $40,000–$45,000 base + possible 5% bonus · below $60k preference',salary_floor=None if is_proc else 40000,salary_ceiling=None if is_proc else 45000,
        fit_score=82 if is_proc else 64,career_score=67 if is_proc else 48,practical_score=79 if is_proc else 75,priority='Consider' if is_proc else 'Verify first',
        noc='12102' if is_proc else '22221',teer=2,noc_confidence='Provisional duty assessment',
        teer_note='Purchasing/supplier coordination is provisionally NOC 12102, TEER 2. Confirm actual duties.' if is_proc else 'Tentative NOC 22221/TEER 2 for device configuration and testing. Warehouse/kitting duties may lead to another classification; do not rely on TEER 2 until task weighting is confirmed.',
        mode='Hybrid, Markham' if is_proc else 'On-site, Markham; Monday–Friday 9 a.m.–5 p.m.',employment='Full-time',
        source_status='Direct employer advert and apply link available on 26 September; later form screens unverified.',
        transport_note='Confirm hybrid days and the Markham transit route.' if is_proc else 'Check transit to Royal Crest Court and the planned move to 450 Hood Road in November/December 2026.',
        application_note='Review the identified gaps and employer requirements before submitting. No application submitted.')
    JOBS.append(j)

assert len(JOBS)==103
seen=set()
for j in JOBS:
    prior=duplicate(j)
    assert not prior,(j['employer'],j['title'],prior)
    assert j['url'] not in seen,j['url'];seen.add(j['url'])
    j['priority_score']=round(.60*j['fit_score']+.25*j['career_score']+.15*j['practical_score'])
JOBS.sort(key=lambda j:(-j['priority_score'],j['employer'],j['title']))
for n,j in enumerate(JOBS,1):
    j.update(id=f'S26-{n:03}',uid=hashlib.sha256(('sept26|'+j['employer']+'|'+str(j['requisition'] or j['url'])).encode()).hexdigest()[:20],
        kind='september26',cohort='26 September search',checked='2026-09-26',new_vacancy=True,initial_stage='Prepared - check conditions',
        packet=True,batch_number=1000+n,search_rank=n,eligibility=j['priority'],decision=j['priority'],excluded_sales=False,
        form_note='The advert and available application entry point were checked. No form was completed, account created or message sent.',
        score_reason='Relative assessment of documented experience, career direction and practical access. A score is not a hiring probability.',
        next_action='Review gaps and documents; verify the live opening and apply if suitable.',
        blue_collar=j['route']=='staging')
    if j.get('noc'):
        j['teer_source']='https://www23.statcan.gc.ca/imdb/p3VD.pl?CLV=5&CPV='+j['noc']+'&CST=01052021&CVD=1322870&Function=getVD&MLV=5&TVD=1322554&adm=0&dis=0'
    j.setdefault('teer_note',f'Provisional NOC {j.get("noc")} / TEER {j.get("teer")} based on the inspected duties. Actual job content, not the title alone, determines classification.')
    j['source_urls']=[j['url']]
    if j['employer']=='Cohere':j['salary_basis']='CAD $30 × 16 hours/week × 52 = $24,960 for comparison. Part-time contract hours and duration are not guaranteed; this is not full-time salary.'
    elif j['employer']=='University Health Network':j['salary_basis']='CAD hourly rate × 37.5 stated weekly hours × 52 for comparison. The actual contract is approximately six months.'
    j['folder']=j['id']+'_'+re.sub(r'[^A-Za-z0-9]+','_',j['employer']+'_'+j['title']).strip('_')[:130]

out=ROOT/'authoring/september26_selection.json'
out.write_text(json.dumps(JOBS,ensure_ascii=False,indent=2))
from collections import Counter
print(json.dumps({'selected':len(JOBS),'decisions':Counter(j['priority'] for j in JOBS),'routes':Counter(j['route'] for j in JOBS),'output':str(out)},indent=2))
