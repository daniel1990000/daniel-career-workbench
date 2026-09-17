"""Evidence-based application copy for the eight roles requested on 17 September.

Standing source: Daniel_Spurr_Project_Instructions_v13, supplied by Daniel.
Dates not established in that source are omitted from optional project entries.
"""

CONTACT = {
    'name': 'Daniel Spurr', 'location': 'Markham, ON',
    'email': 'danielspurr60@gmail.com', 'phone': '(437) 432-1860',
    'website': 'sciencedaniel.ca',
}

EDUCATION = {
    'ba': {'org': 'University of Greenwich', 'date': '2023',
           'role': 'BA (Hons) Marketing Management | 2:1',
           'detail': 'Exchange study at Hochschule München, Germany.'},
    'msc': {'org': "King's College London", 'date': 'Award Jan 2025',
            'role': 'MSc Climate Change: Environment, Science & Policy | Merit',
            'detail': 'Coursework and dissertation completed in 2024.'},
}

def entry(org, role, date, bullets):
    return {'org': org, 'role': role, 'date': date, 'bullets': bullets}

def outlier(bullets):
    return entry('Outlier.AI', 'Tier 3 Earth Science Specialist / Senior Reviewer | Freelance',
                 'Nov 2024 - present', bullets)

def tesco(bullets=None):
    return entry('Tesco | Rochester, UK', 'Customer Assistant', '2017 - 2019', bullets or [
        'Handled customer queries, processed cash and card payments, and replenished stock.'])

def kfc():
    return entry('KFC | Dartford, UK', 'Team Member', '2020 - 2022', [
        'Worked in food service and served customers as part of the restaurant team.'])

def websites(bullets=None):
    return entry('Business website projects', 'Freelance client work', '', bullets or [
        'Built WordPress websites for two established businesses, from the client brief through design, content and launch.',
        'Managed PPC/CPA campaign work and communicated with clients about their websites.'])

def dissertation(bullets=None):
    return entry('Blue Belt governance in St Helena', "MSc dissertation | King's College London", '2024', bullets or [
        'Completed a 9,850-word study using stakeholder interviews, policy-document analysis and qualitative coding in NVivo.'])

COMMON_NOTES = [
    'Prepared at Daniel\'s request. No application has been submitted by this update.',
    'Contact details preserve the supplied resume template: danielspurr60@gmail.com and (437) 432-1860. The connected account uses a different email; confirm that the template address is monitored before sending.',
    'Current location is Markham. No street address, date of birth, nationality, licence claim or immigration-status promise is included in the employer-facing PDFs.',
    'Use actual work-permit dates and answer current and future sponsorship questions separately. The permit expiry has not been verified.',
    'No CRM proficiency, outbound-sales history, insurance experience, staff-management history, certification or performance metric has been invented.',
    'Freelance website work has no established start date in the source bank; it appears as project work without an invented employment period.',
    'XOYO is omitted because its employment dates conflict. Cineplex is omitted at Daniel\'s request. Unverified Nature publication credit is omitted.',
    'ATS preparation means relevant, supported terminology, standard section headings and selectable text. It is not a guarantee of screening success.',
]

JOBS = [
    {
        'key': 'owner_sdr', 'existing_uid': 'c7df221a44ea6a5be71e', 'id': '041',
        'employer': 'Owner.com', 'title': 'Sales Development Representative',
        'folder': '041_Owner_com_Sales_Development_Representative',
        'url': 'https://jobs.ashbyhq.com/owner/70ffa91f-8bee-4dd6-9797-02127030c4a7',
        'requisition': '70ffa91f-8bee-4dd6-9797-02127030c4a7',
        'location': 'Toronto, 185 Spadina Avenue', 'mode': 'On-site, five days/week',
        'pay': '$60,000 CAD base + $15,000 target commission; $75,000 OTE',
        'route': 'sales', 'lane': 'Business development & recruiting', 'priority': 'Next',
        'duties': 'Contact restaurant owners through inbound follow-up and outbound prospecting, understand their business needs and arrange sales conversations about Owner software.',
        'requirements': 'Evidence of achievement, clear communication, discipline and willingness to work to sales targets. No minimum years of sales experience stated.',
        'assets': 'Professional Spanish is strongly preferred and prioritised; restaurant or small-business experience is a plus.',
        'gap': 'Your KFC experience, marketing degree and business website work are relevant. This role includes cold calling and sales targets. Spanish is preferred; no professional Spanish proficiency is claimed.',
        'teer_note': 'Unconfirmed. Software-sales titles alone do not establish TEER 0-3; check the actual balance of technical sales and appointment-setting duties.',
        'source_status': 'Employer advert verified; later screening unverified',
        'form_note': 'The current employer Ashby advert and application entry point were inspected. Do not infer answers to later screening questions.',
        'application_note': 'Check any existing Owner application before applying again. Confirm the five-day commute and how Spanish preference affects this opening.',
        'evidence': 'KFC restaurant work; Tesco customer service; Marketing Management BA; WordPress and PPC/CPA work for two businesses; source research and documented review at Outlier.',
        'resume': {
            'label': 'Marketing & Client Communication',
            'summary': 'Marketing Management graduate with customer-service experience at KFC and Tesco, plus WordPress and PPC/CPA work for two businesses. Reviews source material and documents issues at Outlier. Seeking a Sales Development Representative role in restaurant software.',
            'experience': [outlier([
                'Research sources and check factual claims in earth-science and policy-related AI content.',
                'Explain errors in written feedback and record findings for project leads.',
                'Handle concurrent assignments with different specifications and deadlines.']), kfc(), tesco()],
            'projects': [websites()],
            'education': ['ba', 'msc'],
            'skills': [
                ('Client work', 'Customer enquiries; client briefs; website content; PPC/CPA campaigns.'),
                ('Research and tools', 'Source verification; issue documentation; WordPress; Excel, Word and PowerPoint.'),
            ],
        },
        'letter': {
            'greeting': 'Hi Owner team,',
            'paragraphs': [
                "I'm applying for the Sales Development Representative role. I have worked in KFC customer service and built WordPress websites for two business clients, so I can bring both restaurant experience and practical website knowledge to conversations with owners.",
                "My client work covered the brief, website content and launch, alongside PPC/CPA campaigns. I also have a Marketing Management BA. At Outlier, I research sources, check claims and explain errors to project leads across assignments with different requirements. I would use that preparation to understand a restaurant before contacting it and keep follow-up organised.",
                "Owner's work on restaurant websites and online ordering gives me a product I can connect to work I have done. I want to develop my prospecting and qualification skills through the team's coaching and feedback. I am based in Markham and am applying for the Toronto office role.",
            ],
            'closing': 'Thanks for your time,',
        },
        'keywords': ['Sales Development Representative', 'restaurant', 'customer', 'WordPress', 'PPC/CPA', 'research', 'prospecting', 'qualification'],
    },
    {
        'key': 'sept17_pareto', 'id': '157', 'employer': 'Pareto',
        'title': 'New Business Associate', 'folder': '157_Pareto_New_Business_Associate',
        'url': 'https://ca.linkedin.com/jobs/view/new-business-associate-pr-1540617-tor-at-pareto-usa-4468819240',
        'requisition': 'PR-1540617:TOR', 'linkedin_id': '4468819240',
        'location': 'GTA; exact office undisclosed', 'mode': 'Hybrid; client employer to confirm',
        'pay': '$60,000-$65,000 CAD base; variable pay advertised separately',
        'route': 'sales', 'lane': 'Business development & recruiting', 'priority': 'Verify first',
        'duties': 'Research prospective customers, contact decision-makers, schedule consultations and manage relationships for an unnamed technology company.',
        'requirements': 'The advert specifies a four-year bachelor\'s degree, communication skills and ability to work independently or within a team. No minimum industry-experience period stated.',
        'assets': 'The employer provides on-the-job training for graduate entrants.',
        'gap': 'Your BA, MSc and business client work support an entry-level application. Confirm the employer, office address and acceptance of your UK degree combination before a lengthy selection process.',
        'teer_note': 'Unconfirmed. The client and detailed duties are undisclosed; a graduate sales title does not establish TEER 0-3.',
        'source_status': 'Recruiter advert available / form unverified',
        'form_note': 'The recruiter advert accepts applications on an ongoing basis until filled. Later screening questions have not been inspected.',
        'application_note': 'The advert labels an additional $15,000-$20,000 as OTE despite separately listing base pay. Ask the recruiter to explain the base/commission split; no total-pay guarantee is inferred.',
        'evidence': 'Marketing Management BA and MSc; two business website clients; PPC/CPA campaign work; customer service; Outlier research and review documentation.',
        'resume': {
            'label': 'Business Research & Client Communication',
            'summary': 'Marketing Management graduate with an MSc and freelance website work for two businesses. Experience includes client briefs, PPC/CPA campaigns and customer service. Uses source research and written review in current freelance work; seeking an entry-level New Business Associate role.',
            'experience': [outlier([
                'Research supporting sources and assess the accuracy of scientific and policy-related AI content.',
                'Document errors and explain findings to project leads across concurrent assignments.']), tesco(), kfc()],
            'projects': [websites([
                'Delivered WordPress websites for two businesses, from the initial brief through design, content and launch.',
                'Communicated with clients about website work and managed PPC/CPA campaigns.'])],
            'education': ['ba', 'msc'],
            'skills': [
                ('Business', 'Client communication; marketing coursework; PPC/CPA campaigns; customer enquiries.'),
                ('Research and tools', 'Online source research; written summaries; WordPress; Excel, Word and PowerPoint.'),
            ],
        },
        'letter': {
            'greeting': 'Hi Pareto team,',
            'paragraphs': [
                "I'm applying for the New Business Associate position, reference PR-1540617:TOR. My Marketing Management BA and work with two business website clients give me relevant experience for an entry-level technology sales role.",
                "I took those websites from the client brief through design, content and launch, and managed PPC/CPA campaign work. That involved understanding the business's offer and discussing the content it needed. At Outlier, I research sources and document errors in scientific content, which requires me to learn unfamiliar subjects and explain my reasoning. I also have customer-service experience at Tesco and KFC.",
                "I would bring that research discipline to prospect preparation and use the training to develop my outreach and meeting-qualification skills. I completed my BA at Greenwich and an MSc at King's College London, and I am now based in Markham. Please consider me for your client's GTA team.",
            ],
            'closing': 'Thanks for your time,',
        },
        'keywords': ['New Business Associate', 'client', 'research', 'PPC/CPA', 'customer', 'outreach', 'technology', 'qualification'],
    },
    {
        'key': 'sept17_amazon', 'id': '158', 'employer': 'Amazon',
        'title': 'Area Manager, Early Career (2027) - Canada',
        'folder': '158_Amazon_Area_Manager_Early_Career_2027',
        'url': 'https://amazon.jobs/en/jobs/10485154/area-manager-early-career-2027-canada',
        'requisition': '10485154', 'linkedin_id': '4455936104',
        'location': 'Ajax listed; placement not guaranteed',
        'mode': '2027 intake; warehouse shifts up to 12 hours',
        'pay': '$70,200-$83,000 CAD base; other compensation may apply',
        'route': 'admin', 'lane': 'Warehouse operations & management', 'priority': 'Verify first',
        'duties': 'Lead and develop 50-100 warehouse associates, review productivity and quality, allocate staff and maintain safety and performance standards.',
        'requirements': 'Completed bachelor\'s or master\'s degree before starting; physical warehouse work including standing/walking for long shifts and lifting up to 49 lb; shift flexibility; work authorization without employer intervention.',
        'assets': 'Communication, customer service and business/management study. The programme includes leadership training.',
        'gap': 'Your degrees meet the stated education route; Tesco stock replenishment and current review work provide relevant examples. Staff supervision is new. Confirm 2027 start, Ajax/GTA placement, shift commute and permit coverage.',
        'teer_note': 'Likely within TEER 0-3 for the actual supervisory/management duties; exact NOC is provisional and depends on assigned work. Do not classify it as an ordinary warehouse associate job.',
        'source_status': 'Employer advert and Apply route available',
        'form_note': 'Amazon job 10485154 is a national early-career posting. Placement is decided after interviews using preferences and site availability.',
        'application_note': 'Apply with a GTA/Ajax preference. The employer cannot provide sponsorship now or later. Do not state unlimited work authorization. Most sites use a four-day week, but actual shifts vary.',
        'evidence': 'Marketing Management BA; MSc; Tesco stock replenishment and shop-floor work; KFC teamwork; Outlier quality review and issue escalation; business website delivery.',
        'resume': {
            'label': 'Operations & Business Management Graduate',
            'summary': 'Marketing Management graduate with an MSc, retail stock-replenishment experience and current freelance quality-review work. Handles assignments with different requirements and documents errors for project leads. Seeking warehouse operations and people-management training through Amazon\'s Area Manager programme.',
            'experience': [outlier([
                'Check AI outputs for factual accuracy, data consistency and compliance with project specifications.',
                'Flag errors, explain the issue and record findings for project leads.',
                'Organise concurrent freelance assignments around different instructions and deadlines.']),
                tesco(['Replenished stock and maintained shop-floor presentation.', 'Processed payments and responded to customer queries at the checkout and on the shop floor.']), kfc()],
            'projects': [websites([
                'Took website projects for two business clients from the brief through design, content and launch.',
                'Handled client communication and the practical tasks needed to deliver each website.'])],
            'education': ['ba', 'msc'],
            'skills': [
                ('Operations', 'Stock replenishment; customer service; work to written procedures; quality checks; issue escalation.'),
                ('Tools', 'Excel, Word and PowerPoint; WordPress; documented research and review.'),
            ],
        },
        'letter': {
            'greeting': 'Hi Amazon recruiting team,',
            'paragraphs': [
                "I'm applying for the 2027 Area Manager programme, with Ajax as my preferred placement. I have a Marketing Management BA and an MSc, alongside shop-floor experience at Tesco and customer-facing work at KFC.",
                "At Tesco, I replenished stock, maintained store presentation and handled customer queries and payments. In my current freelance work at Outlier, I check information against project specifications, record errors and explain issues to project leads. I manage my own assignments across different deadlines. I have also delivered websites for two business clients from their briefs through launch.",
                "I want to develop the people-management side of operations through Amazon's training. I would bring experience following procedures and checking work quality, while learning how to coach associates and manage a shift. I live in Markham and am seeking a GTA placement where I can build a longer-term operations career.",
            ],
            'closing': 'Thanks for your time,',
        },
        'keywords': ['Area Manager', 'warehouse', 'operations', 'quality', 'stock', 'project specifications', 'customer', 'training'],
    },
    {
        'key': 'sept17_learnformula', 'id': '159', 'employer': 'LearnFormula',
        'title': 'Recruitment Manager - New Graduate Opportunity',
        'folder': '159_LearnFormula_Instructor_Recruitment_Manager',
        'url': 'https://ca.linkedin.com/jobs/view/recruitment-manager-%E2%80%93-new-graduate-opportunity-at-learnformula-4466118153',
        'linkedin_id': '4466118153', 'requisition': '',
        'location': 'Markham', 'mode': 'In-office; Monday-Friday, 9am-5pm',
        'pay': '$50,000-$70,000 CAD salary; requires a $60,000+ offer to meet your floor',
        'route': 'content', 'lane': 'Content acquisition & publishing', 'priority': 'Start here',
        'duties': 'Find instructors and training partners, conduct outreach, organise their onboarding and coordinate course uploads, approvals and publishing.',
        'requirements': 'Research, written communication, spreadsheet organisation, persistence and confidence learning software. New graduates are encouraged; recruiting or education-industry experience is not required.',
        'assets': 'Business/marketing study and interest in AI, automation and workflow improvement.',
        'gap': 'Your research, client website delivery and independent publishing are relevant. Instructor recruitment and CRM pipeline management are new. Confirm salary of at least $60,000 and the precise Markham office address.',
        'teer_note': 'Unconfirmed. This is instructor/content-partner acquisition, not automatically HR recruitment or a TEER 0 management role. Match actual duties before relying on it for PR.',
        'source_status': 'Employer advert available / form unverified',
        'form_note': 'Employer-posted vacancy on LinkedIn. Direct applicants only; no recruitment-agency submissions.',
        'application_note': 'Target a $60,000-$70,000 salary discussion. The title does not mean the role supervises staff; it focuses on instructor and content pipelines.',
        'evidence': 'Outlier source checks and project instructions; WordPress delivery for two business clients; Sahel Futures independent publishing; MSc stakeholder interviews; Marketing Management BA.',
        'resume': {
            'label': 'Research & Content Coordination',
            'summary': 'Marketing graduate and freelance reviewer with WordPress publishing and business client experience. Built websites for two businesses and runs an independent research project. Seeking to apply online research, content coordination and written communication to instructor recruitment at LearnFormula.',
            'experience': [outlier([
                'Review factual accuracy, source support and documentation quality in AI-generated content.',
                'Keep issue records and communicate revision feedback across projects with different requirements.']),
                entry('Sahel Futures', 'Founder and Editor | Independent research project', '2026 - present', [
                    'Maintain a WordPress research project about resource politics and governance in West Africa.',
                    'Check sources, prepare content for publication and state evidence limits in published work.'])],
            'projects': [websites([
                'Built WordPress websites for two established businesses, from their briefs through content preparation and launch.',
                'Handled client communication and PPC/CPA campaign work.'])],
            'education': ['ba', 'msc'],
            'skills': [
                ('Content and research', 'Online research; source verification; WordPress publishing; written review and client communication.'),
                ('Tools', 'Excel, Word and PowerPoint; WordPress; AI-assisted research and review workflows.'),
            ],
        },
        'letter': {
            'greeting': 'Hi LearnFormula team,',
            'paragraphs': [
                "I'm applying for the Instructor Recruitment Manager opportunity in Markham. I have taken websites for two business clients from the initial brief through content and launch, and I run an independent WordPress research project, Sahel Futures.",
                "At Outlier, I review sources and content against project instructions, record issues and explain revisions to project leads. I handle concurrent assignments with different requirements. My MSc included stakeholder interviews and a substantial research document, while my Marketing Management BA and website work gave me experience interpreting a client's needs and preparing content for an audience.",
                "I would use that experience to research potential instructors, keep their conversations organised and follow course content through onboarding and publication. I use Excel and WordPress and have experience with AI-assisted research workflows. I live in Markham, so the location works for me, and I am interested in the responsibility to improve how the instructor pipeline operates.",
            ],
            'closing': 'Thanks for your time,',
        },
        'keywords': ['instructor recruitment', 'WordPress', 'content', 'research', 'Excel', 'onboarding', 'publication', 'AI'],
    },
    {
        'key': 'sept17_cooperators', 'id': '160', 'employer': 'Co-operators',
        'title': 'Claims Representative I, Auto',
        'folder': '160_Co_operators_Claims_Representative_I_Auto',
        'url': 'https://ca.linkedin.com/jobs/view/claims-representative-i-auto-at-co-operators-4465342473',
        'linkedin_id': '4465342473', 'requisition': '',
        'location': 'North York, Toronto', 'mode': 'Hybrid; two days/week in office',
        'pay': '$50,280-$83,800 CAD salary; entry offer must be confirmed at $60,000+',
        'route': 'finance', 'lane': 'Insurance claims & underwriting', 'priority': 'Start here',
        'duties': 'Investigate auto claims, interpret policy coverage, evaluate losses, negotiate settlements and communicate with claimants and other stakeholders.',
        'requirements': 'Insurance experience or experience in a related client-service field; computer skills; willingness to work towards CIP and provincial adjuster licensing.',
        'assets': 'Postsecondary insurance/risk education is an asset. French is an asset; English is required.',
        'gap': 'Customer service and source review are relevant, but direct insurance claims experience is new. Confirm entrant salary, training and licensing arrangements. Peak periods may require evenings or weekends.',
        'teer_note': 'Likely NOC 12201, TEER 2, based on investigating, evaluating and settling claims. This is a provisional duties-based assessment, not an employer or immigration determination.',
        'source_status': 'Employer advert available / form unverified',
        'form_note': 'The advert identifies the position as currently vacant and regular full-time. Background screening applies.',
        'application_note': 'Ask whether an entrant with customer-service experience can start at $60,000 or above, and how CIP/adjuster study is supported. Do not claim an insurance licence already held.',
        'evidence': 'Outlier factual/data review and written discrepancy records; Tesco and KFC customer service; MSc policy-document analysis and stakeholder interviews; Word/Excel/PowerPoint.',
        'resume': {
            'label': 'Evidence Review & Client Service',
            'summary': 'Freelance research reviewer with customer-service experience and an MSc in climate science and policy. Checks information against sources, documents discrepancies and communicates findings. Seeking to develop insurance claims-handling skills as a Claims Representative I.',
            'experience': [outlier([
                'Check AI outputs for factual accuracy and data consistency against source material and project criteria.',
                'Record discrepancies, explain the supporting evidence and escalate issues to project leads.',
                'Work across concurrent assignments with separate specifications and deadlines.']),
                tesco(['Responded to customer queries and processed cash and card payments.', 'Supported stock replenishment and store presentation.']), kfc()],
            'projects': [dissertation([
                'Analysed policy documents and stakeholder interviews for a 9,850-word study of Blue Belt governance in St Helena.',
                'Used NVivo to organise and interpret qualitative evidence.'])],
            'education': ['msc', 'ba'],
            'skills': [
                ('Review and service', 'Evidence checking; discrepancy documentation; customer enquiries; policy-document analysis (academic).'),
                ('Tools', 'Excel, Word and PowerPoint; NVivo (academic); written review records.'),
            ],
        },
        'letter': {
            'greeting': 'Hi Co-operators team,',
            'paragraphs': [
                "I'm applying for the Claims Representative I, Auto role in North York. Your opening accepts experience from a related client-service field; I have customer-service experience at Tesco and KFC alongside current work checking evidence at Outlier.",
                "At Outlier, I compare scientific claims and numerical statements with source material, document discrepancies and explain issues to project leads. I work to different project specifications and deadlines. During my MSc, I analysed policy documents and stakeholder interviews for a study of the Blue Belt Programme in St Helena. These are examples of how I organise evidence and explain a conclusion.",
                "I would bring that checking process and my customer-facing experience to learning policy coverage, investigating claims and keeping customers informed. I am prepared to work towards the relevant insurance qualifications and learn your claims systems. I live in Markham and am interested in the North York hybrid position.",
            ],
            'closing': 'Thanks for your time,',
        },
        'keywords': ['Claims Representative I', 'customer', 'evidence', 'policy', 'discrepancies', 'claims', 'Excel', 'documentation'],
    },
    {
        'key': 'shirley_recruiter', 'existing_uid': '8da0883431da98462b62', 'id': '042',
        'employer': 'Shirley Parsons', 'title': 'Recruiter',
        'folder': '042_Shirley_Parsons_Recruiter',
        'url': 'https://ca.linkedin.com/jobs/view/recruiter-at-shirley-parsons-4458687989',
        'linkedin_id': '4458687989', 'requisition': '',
        'location': 'Toronto', 'mode': 'Hybrid; confirm office address',
        'pay': '$50,000-$60,000 CAD base + commission and annual bonus',
        'route': 'sales', 'lane': 'Business development & recruiting', 'priority': 'Next',
        'duties': 'Research and recruit EHSQ professionals, develop candidate relationships and help grow client accounts.',
        'requirements': 'Zero to two years of experience. No prior recruitment experience required; communication, organisation and willingness to learn the market.',
        'assets': 'Sales, customer-service or other client-facing experience. Environmental and sustainability knowledge is relevant to the specialist market.',
        'gap': 'Your environmental MSc, stakeholder research and client service are relevant. Professional recruiting and commission targets are new. A $60,000 guaranteed base is the top of the advertised range.',
        'teer_note': 'Likely NOC 12101, TEER 2, for professional recruitment duties. Confirm the actual job duties and employment terms.',
        'source_status': 'Employer advert available / form unverified',
        'form_note': 'Employer advert explicitly offers full recruitment training. Later screening questions remain unverified.',
        'application_note': 'Check your previous application status before submitting again. Clarify base pay, realistic first-year commission and the office schedule.',
        'evidence': 'MSc climate/environmental policy knowledge; academic stakeholder interviews; source research at Outlier; two business website clients; Tesco customer service.',
        'resume': {
            'label': 'Environmental Research & Client Communication',
            'summary': 'Climate and environmental policy MSc graduate with stakeholder-interview experience, freelance research review and business client work. Seeking an entry-level Recruiter role in environment, health, safety and sustainability, with experience organising evidence and communicating with customers.',
            'experience': [outlier([
                'Research and verify environmental and earth-science content against supporting sources.',
                'Document findings and explain errors to project leads across concurrent assignments.']), tesco()],
            'projects': [dissertation([
                'Used stakeholder interviews and policy documents to investigate governance in St Helena\'s Blue Belt Programme.',
                'Organised interview evidence in NVivo and completed a 9,850-word dissertation.']), websites([
                'Built WordPress websites for two businesses, from their initial briefs through content and launch.',
                'Maintained client communication and managed PPC/CPA campaign work.'])],
            'education': ['msc', 'ba'],
            'skills': [
                ('Research and communication', 'Online source research; stakeholder interviews (academic); client briefs; customer enquiries.'),
                ('Tools and subjects', 'Excel, Word and PowerPoint; NVivo; WordPress; climate and environmental policy.'),
            ],
        },
        'letter': {
            'greeting': 'Hi Shirley Parsons team,',
            'paragraphs': [
                "I'm applying for the Recruiter role. Your focus on environmental, health, safety and sustainability professionals is relevant to my MSc in Climate Change: Environment, Science & Policy and the stakeholder research I completed at King's College London.",
                "My dissertation used interviews and policy documents to examine governance in St Helena's Blue Belt Programme. I now review environmental and earth-science content at Outlier, where I research sources and explain errors to project leads. Alongside that, I have built websites for two business clients and worked in customer service at Tesco.",
                "I want to apply that subject knowledge and client experience to candidate research and recruitment. Your structured training would give me a way to learn the recruitment process while contributing to a market I have studied. I am based in Markham and am applying for the Toronto hybrid opening.",
            ],
            'closing': 'Thanks for your time,',
        },
        'keywords': ['Recruiter', 'environmental', 'sustainability', 'research', 'client', 'stakeholder', 'recruitment', 'Excel'],
    },
    {
        'key': 'past_139', 'existing_uid': 'dae05a94c7a112167c20', 'id': '125',
        'employer': 'Okta', 'title': 'Sales Development Representative, Toronto',
        'folder': '125_Okta_Sales_Development_Representative_Toronto',
        'url': 'https://www.okta.com/company/careers/sales/sales-development-representative-toronto-7013721/',
        'requisition': '7013721', 'location': 'Toronto',
        'mode': 'On-site Monday-Thursday; initial US onboarding',
        'pay': '$92,000 CAD on-target earnings; base salary undisclosed',
        'route': 'sales', 'lane': 'Business development & recruiting', 'priority': 'Verify first',
        'duties': 'Research accounts, perform outbound outreach, qualify potential customers and coordinate opportunities with account executives for identity software.',
        'requirements': 'Bachelor\'s degree or equivalent; communication and willingness to learn sales. Six to twelve months of business experience is preferred.',
        'assets': 'Sales or CRM exposure is an asset, not an established skill in Daniel\'s record.',
        'gap': 'Your marketing degree, website client work and research are relevant. Confirm a base salary of at least $60,000, four-day office commute and US onboarding arrangements. No cybersecurity expertise or quota history is claimed.',
        'teer_note': 'Unconfirmed. A software SDR title does not establish technical-sales classification; match the actual duties before relying on TEER 0-3.',
        'source_status': 'Employer form inspected; later steps may vary',
        'form_note': 'The role-specific employer page displays application controls and resume/contact fields. Nothing has been uploaded or submitted.',
        'application_note': 'Check any previous application before submitting again. The advertised $92,000 is OTE, not base salary. Use your true work-authorisation and travel answers.',
        'evidence': 'Marketing Management BA; WordPress and PPC/CPA work for two businesses; Tesco and KFC customer service; source research and documented feedback at Outlier.',
        'resume': {
            'label': 'Business Research & Technology Communication',
            'summary': 'Marketing Management graduate with business website and PPC/CPA project experience, plus customer service at Tesco and KFC. Researches sources and explains technical content issues in freelance review work. Seeking to develop prospecting and qualification skills in software sales.',
            'experience': [outlier([
                'Research sources to verify scientific and policy-related statements in AI-generated content.',
                'Explain accuracy and documentation issues in written feedback for project leads.',
                'Follow different project specifications while handling concurrent deadlines.']), tesco(), kfc()],
            'projects': [websites([
                'Built WordPress websites for two established businesses, working from the client brief through content and launch.',
                'Managed PPC/CPA campaign work and discussed website requirements with clients.'])],
            'education': ['ba', 'msc'],
            'skills': [
                ('Business and research', 'Client communication; source verification; PPC/CPA campaigns; customer enquiries; written feedback.'),
                ('Tools', 'WordPress; Excel, Word and PowerPoint; AI-assisted research and review.'),
            ],
        },
        'letter': {
            'greeting': 'Hi Okta team,',
            'paragraphs': [
                "I'm applying for the Toronto Sales Development Representative role. I want to develop a software-sales career using my Marketing Management BA, business website work and experience researching unfamiliar subjects.",
                "I have built WordPress websites for two businesses and managed PPC/CPA campaign work. I worked from client briefs through content and launch, which required me to understand what each business wanted to communicate. At Outlier, I investigate source material and explain inaccuracies to project leads. I also have direct customer-service experience at Tesco and KFC.",
                "For Okta, I would use that preparation in account research and early conversations about identity software, then develop my qualification and outbound-outreach skills through coaching. I am used to keeping track of assignments with different instructions and deadlines. I live in Markham and am applying for the Toronto team.",
            ],
            'closing': 'Thanks for your time,',
        },
        'keywords': ['Sales Development Representative', 'software', 'account research', 'outbound', 'qualification', 'client', 'WordPress', 'PPC/CPA'],
    },
    {
        'key': 'sept17_alliedworld', 'id': '161', 'employer': 'Allied World',
        'title': 'Underwriter Trainee, North American Property Division',
        'folder': '161_Allied_World_Property_Underwriter_Trainee',
        'url': 'https://ca.linkedin.com/jobs/view/underwriter-trainee-north-american-property-division-at-allied-world-4456020334',
        'linkedin_id': '4456020334', 'requisition': '',
        'location': 'Toronto', 'mode': 'Full-time; office pattern to confirm',
        'pay': 'Salary undisclosed; confirm at least $60,000 CAD before a lengthy process',
        'route': 'finance', 'lane': 'Insurance claims & underwriting', 'priority': 'Verify first',
        'duties': 'Review property underwriting submissions, analyse risk information, enter pricing/model inputs, maintain records and assist underwriters with broker accounts.',
        'requirements': 'The advert specifies a four-year college graduate; Microsoft applications, communication, organisation, teamwork and ability to assess risk. Prior insurance experience is not listed.',
        'assets': 'Climate science, evidence evaluation and clear documentation provide relevant learning foundations without constituting insurance experience.',
        'gap': 'Your climate MSc and evidence review are relevant to training. Confirm salary, office schedule and the employer\'s acceptance of your UK BA plus MSc against its degree wording. No underwriting or catastrophe-modelling work is claimed.',
        'teer_note': 'Likely NOC 12202, TEER 2, based on property-risk assessment and underwriting duties under supervision. Confirm actual assigned duties.',
        'source_status': 'Employer advert available / form unverified',
        'form_note': 'Employer-posted LinkedIn vacancy with Apply entry point; subsequent form questions are unverified.',
        'application_note': 'Ask about salary before investing in several interview stages. State both degrees accurately; do not relabel the UK BA as a four-year degree.',
        'evidence': 'MSc climate science, GIS and research methods; academic SPSS data analysis; Outlier source and numerical consistency review; stakeholder interviews and policy-document analysis.',
        'resume': {
            'label': 'Climate Science & Risk Research Graduate',
            'summary': 'MSc graduate with academic training in climate science, GIS and research methods. Reviews scientific information for factual accuracy and data consistency at Outlier. Seeking property underwriting training that uses evidence assessment, careful documentation and quantitative research skills.',
            'experience': [outlier([
                'Check earth-science and policy-related AI content against source evidence and project criteria.',
                'Review numerical statements for consistency and document unsupported claims or data errors.',
                'Explain findings to project leads across assignments with different specifications.'])],
            'projects': [
                entry('Climate-attitude survey analysis', "MSc coursework | King's College London", '2024', [
                    'Used IBM SPSS for demographic summaries, cross-tabulations and Pearson chi-square tests.',
                    'Assessed survey methodology and documented limits in interpreting the results.']),
                entry('Satellite imagery and GIS', "Academic project | King's College London", '2024', [
                    'Compared Sentinel-2 imagery for vegetation change using Google Earth Engine, with map output in QGIS.']),
                dissertation(['Combined stakeholder interviews and policy-document analysis in a 9,850-word governance study.'])],
            'education': ['msc', 'ba'],
            'skills': [
                ('Analysis', 'Source and numerical consistency checks; research documentation; SPSS survey analysis (academic).'),
                ('Tools', 'Excel, Word and PowerPoint; NVivo, QGIS and Google Earth Engine (academic/project use).'),
            ],
        },
        'letter': {
            'greeting': 'Hi Allied World team,',
            'paragraphs': [
                "I'm applying for the Underwriter Trainee role in North American Property. I completed an MSc in Climate Change: Environment, Science & Policy at King's College London and now review scientific information at Outlier.",
                "My review work involves checking source evidence and numerical consistency, documenting discrepancies and explaining findings to project leads. During my MSc, I used SPSS to analyse survey data and completed GIS and satellite-imagery projects. I also wrote a 9,850-word dissertation using stakeholder interviews and policy documents. Across that work, I had to distinguish a supported conclusion from an assumption.",
                "I want to bring that approach to learning property underwriting: reviewing submissions, checking information for pricing and catastrophe models, and keeping account records accurate under the team's technical direction. I have a Marketing Management BA as well as the MSc and am based in Markham, within the GTA.",
            ],
            'closing': 'Thanks for your time,',
        },
        'keywords': ['Underwriter Trainee', 'property', 'risk', 'data consistency', 'pricing', 'catastrophe', 'Excel', 'documentation'],
    },
]
