from pathlib import Path
import json, re, datetime
P=Path(__file__).resolve().parent
rows=[]
def add(i,employer,profile,projects,label,summary,requirements,duties,gap,cover,pay,mode,fit=70,priority='Selective',deadline=None):
 d=json.load(open(P/'sources'/f'candidate-{i}.json'));v=d.get('detail',{});v=v.get('jobPostingInfo',v)
 posted=v.get('startDate') or v.get('first_published') or v.get('releasedDate')
 if not posted and d.get('postedAt'):posted=datetime.datetime.fromtimestamp(d['postedAt']/1000,datetime.timezone.utc).isoformat()
 posted=posted[:10] if posted else None
 end=deadline or v.get('endDate')
 if end:end=end[:10]
 rows.append(dict(key='candidate-'+str(i),employer=employer,title=d['title'],requisition=v.get('jobReqId') or v.get('requisition_id'),url=d['url'],location=d['location'],mode=mode,pay=pay,deadline=end,posted_date=posted,lane={'marketing':'Marketing & communications','research':'Research & analysis','operations':'Operations & administration','digital':'Digital quality & support'}[profile],priority=priority,eligibility='Consider' if priority=='Consider' else 'Verify first',fit_score=fit,career_score=70 if priority!='Income option' else 35,practical_score=80,state='advert_live',profile=profile,projects=projects,label=label,summary=summary,requirements=requirements,duties=duties,evidence=summary,gap=gap,next_action='Review the stated conditions and exact vacancy, then use the employer application route if they are met. No submission made.',posting_note=('Employer/ATS posting date '+posted+'. ' if posted else 'Posting date not shown. ')+'Full advert checked 10 October; new to this dashboard, not necessarily newly posted.',deadline_note=('Closing date '+end+'; recheck the live form before sending.' if end else 'No fixed closing date displayed. Readable advert and available form metadata do not guarantee an unfilled seat.'),letter_draft=cover,source_capture='authoring/search_october10_full/sources/candidate-'+str(i)+'.json'))

add(0,'Passage','operations',['web','survey'],'Business Operations & Information Quality',
 'Business graduate with paid scientific evaluation experience and two client website projects. Work at Outlier involves applying detailed criteria, checking source and data consistency, and explaining corrections across concurrent assignments.',
 '1–3 years in business operations, consulting, finance or similarly demanding work; business/related degree; organization, analysis and communication.',
 'Support lending operations, check documentation, track processes and resolve operational issues with internal partners.',
 'Direct lending, credit and business-operations employment are not established. Assess whether paid review and client-project work meets the relevant-experience route. Five days at Toronto HQ required; source has an older publication timestamp.',
 ["I'm applying for the Business Operations Associate role. My BA in Marketing Management and paid review work at Outlier give me a useful combination of business education and careful information checking. Since November 2024, I have reviewed scientific and policy outputs, investigated inconsistent data and unsupported claims, and explained corrections to project leads.",
 "I have also built WordPress websites for two businesses, taking client briefs through revisions and launch. That work required clear communication and follow-through when requirements changed. I would bring those habits to document checks, process tracking and issue resolution at Passage, while learning the lending workflows specific to your team. The role's combination of practical analysis and operational ownership interests me, and I would welcome a discussion about how my experience fits your entry route."],
 'CAD $60,000–$110,000/year','Toronto HQ, five days per week',68)

add(19,'Canadian Tire Corporation','operations',['survey','web'],'Analytical Review & Process Documentation',
 'Marketing Management graduate with academic SPSS survey analysis and paid scientific evaluation work. Check data consistency, explain errors and document corrections; client website projects add business briefs and revision coordination.',
 '1–3 years in pricing, analytics or a related analytical role; Excel/PowerPoint proficiency; interest or introductory exposure to Power BI/KNIME.',
 'Review pricing inconsistencies, report trends, document exceptions and SOPs, and develop foundational dashboards and workflows.',
 'No professional pricing or merchandising analysis claimed. Confirm Excel proficiency and whether content/data review counts as related analytical experience; Power BI and KNIME are learning goals, not current skills.',
 ["I'm applying for Pricing Analyst, Governance & Insights. Your emphasis on identifying inconsistencies and making findings clear connects with my paid review work at Outlier. I check scientific and policy outputs against evidence and criteria, record errors, and explain corrections to project leads while adapting to changing requirements.",
 "I have a BA in Marketing Management and an MSc that included SPSS survey tables, cross-tabulations and chi-square tests. Those projects taught me to examine the basis of a result before presenting it. I would bring that care to pricing reports, issue documentation and cross-team handoffs, while developing the pricing knowledge and reporting tools used by your team. The advert's focus on growing foundational Power BI and KNIME capabilities is appealing as a direction for further analytical work."],
 'CAD $55,000–$65,000/year','Full-time; Toronto, work arrangement to confirm',64)

add(29,'Canadian Tire Corporation','operations',['survey','web'],'Business Analysis & Evidence Review',
 'Business graduate with academic survey analysis, paid scientific review and client website projects. Combine accurate information checking with clear written explanations and business-content knowledge.',
 'Business/Commerce/related degree; new graduates welcomed; analytical retail experience is an asset; presentation and collaboration skills.',
 'Support category managers with product-line analysis, vendor processes, assortment insights and category objectives.',
 'Evergreen advert covers current and future opportunities but explicitly states an existing vacancy. Confirm a specific Toronto seat. No category planning, vendor-process employment or professional purchasing experience claimed.',
 ["I'm applying for the Category Business Analyst opportunity. I have a BA in Marketing Management and a research MSc, and I am interested in developing business analysis experience in a buying team. My MSc coursework included SPSS survey analysis, cross-tabulations and chi-square tests, with attention to how results should be interpreted.",
 "In my paid work at Outlier, I check scientific and policy outputs for inconsistent information and unsupported claims, then explain the corrections clearly. I have also worked through briefs and content revisions for two business WordPress websites. I would bring that mix of analytical care and business communication to product-line research and category support. Your invitation to new graduates is relevant to my background, and I would welcome details of the current Toronto hiring opportunity."],
 'CAD $53,000–$88,000/year','Full-time; Toronto opportunity within evergreen requisition',79,'Consider')

add(100,'Kensington','marketing',['sahel','web'],'Research-led Web Content & Editing',
 'Marketing Management graduate and founder/editor of an independent research publication. Develop source-led WordPress content and client websites; paid scientific review adds careful claim checking and written revisions.',
 'Strong writing/editing, imagery selection, organization, digital tools and AI use; travel-product knowledge and CMS/asset experience valued; no minimum years listed.',
 'Create and maintain travel-product descriptions and imagery, improve digital content, use AI tools and coordinate content accuracy.',
 'Travel-product expertise, Cloudinary, structured asset management and SEO depth are unconfirmed. Supply live writing/website samples and confirm Toronto hybrid arrangement.',
 ["I'm applying for the Travel Product Content Specialist position. I have a BA in Marketing Management, have built WordPress websites for two businesses, and run Sahel Futures, an independent research project. My publishing work involves researching source material, writing for a public audience and revising content so the evidence and wording are clear.",
 "At Outlier, I review scientific and policy AI outputs for factual accuracy, data consistency and unsupported citations. That work has made me attentive to what a description can responsibly claim. I would apply the same care to travel-product content, while learning your destination information and asset workflows. I also use AI tools in an independent web and game project, with repeated checking and iteration. I can share examples of my writing and WordPress work for your review."],
 'CAD $45,000–$60,000/year','Hybrid; Toronto or Vancouver listed',77,'Consider')

add(108,'Maple','operations',['web','msc'],'Client Coordination & Clear Documentation',
 'Business graduate with freelance WordPress work for two clients and paid accuracy-focused review. Experience clarifying requirements, communicating revisions and explaining findings, supported by research training.',
 'At least one year client-facing experience; business/related degree; communication, organization and Google Workspace; healthcare/project tools are assets.',
 'Support health-system partners, track requests, prepare materials, coordinate onboarding and document workflows.',
 'Client-project dates do not establish a full year. Verify that duration before applying. No healthcare account management, Asana or Google Workspace proficiency is claimed.',
 ["I'm applying for Client Success Coordinator in Health System Partnerships. I have a BA in Marketing Management and have built WordPress websites for two businesses. That client work involved clarifying requirements, communicating revisions and following the work through to launch, which is relevant to keeping partners informed and requests moving.",
 "My paid review work at Outlier involves checking source evidence, identifying inconsistent information and explaining corrections to project leads. My MSc also involved stakeholder interviews and careful research documentation. I would bring those habits to partner materials, onboarding records and follow-up, while learning the healthcare processes used by your team. I am interested in the role's combination of client communication and practical coordination, and would welcome a conversation about how my project-based client experience fits your requirements."],
 'Advert pay range to confirm','Hybrid; 500 King Street West, Toronto; full-time',70)

add(109,'Maple','operations',['web','ai'],'Digital Client Communication & Problem Solving',
 'Business graduate with client website projects and paid scientific review work. Communicate requirements and corrections clearly, investigate inconsistent outputs and adapt to changing digital-project needs.',
 'Communication, customer focus, digital troubleshooting and organization; healthcare/platform knowledge assets. Flexible support coverage required.',
 'Respond to patient/platform questions, troubleshoot access, explain processes and escalate issues with accurate records.',
 'Optional income role at lower pay; TEER/CEC status unconfirmed. No clinical advice or professional service-desk experience claimed. Confirm full-time seat, schedule and remote-work eligibility.',
 ["I'm applying for a Customer Support Coordinator position. I have a BA in Marketing Management and have worked with two businesses on WordPress websites, from initial briefs through revisions and launch. I am comfortable clarifying what a client needs and explaining changes in clear written language.",
 "At Outlier, I review scientific and policy AI outputs, investigate inconsistencies and explain corrections while following detailed project requirements. I also direct an independent AI-assisted web and game project, which involves debugging and repeated checks as the product changes. I would bring that patience and attention to detail to platform questions and issue escalation, while learning Maple's support procedures. I would welcome more information about the available employment schedule and training for this role."],
 'CAD $19.35–$20.75/hour','Full-time 40–44h or part-time 25–30h; coverage 7am–10pm ET, seven days',66,'Income option')

add(117,'Sun Life','research',['msc','survey'],'Governance Research & Evidence Quality',
 'Climate-policy MSc and business graduate with paid scientific review experience. Examine evidence, identify inconsistencies and explain corrections; dissertation research combined stakeholder interviews, policy documents and NVivo analysis.',
 'Foundational risk-management knowledge; analytical, documentation and communication skills. Financial services, systems and risk/governance education/experience are assets; no mandatory years specified.',
 'Support risk reviews and controls, document issues/action plans, validate reporting and coordinate evidence with partners.',
 'Formal operational-risk frameworks and financial-services control testing are new areas. Governance research and evidence review provide a transfer route; no Archer, ServiceNow or bank-risk employment claimed.',
 ["I'm applying for Consultant, Operational Risk. My MSc research examined governance in the UK's Blue Belt programme in St Helena, combining stakeholder interviews, policy documents and NVivo analysis. That work required tracing claims to evidence and explaining how different perspectives affected governance decisions.",
 "In my paid work at Outlier since November 2024, I review scientific and policy outputs against detailed criteria, identify errors and unsupported citations, and document corrections for project leads. I also have a BA in Marketing Management. I would bring that analytical and documentation discipline to risk reviews, action tracking and evidence reporting, while developing the financial-services risk practices specific to your team. Your emphasis on foundational knowledge, careful communication and learning with guidance makes this a relevant opportunity for my move into governance support."],
 'CAD $65,000–$98,000/year','Hybrid; Toronto listed among locations',77,'Consider','2026-10-21')

add(119,'Sun Life','marketing',['sahel','web'],'Content Research, Editing & Client Briefs',
 'Marketing Management graduate with an independent WordPress research publication and two business website projects. Paid scientific evaluation adds source checking, precise written feedback and care with complex information.',
 'Excellent copywriting/content and marketing experience, simplifying complex concepts, audience awareness and project organization. 3–5 years is explicitly nice-to-have.',
 'Translate marketing briefs into clear digital/print content, coordinate reviews, develop messaging and maintain content/workback plans.',
 'Substantial multi-channel brand/advisor marketing expertise is not established. 3–5 years is preferred, not mandatory. Submit only with strong writing samples; confirm Toronto One York location rather than Waterloo.',
 ["I'm applying for Marketing Content Specialist. I have a BA in Marketing Management and run Sahel Futures, an independent research project where I turn source material on governance and resource politics into clear public-facing analysis. I have also built WordPress websites for two businesses, working from briefs through content revisions and launch.",
 "My paid work at Outlier involves reviewing complex scientific and policy outputs, checking the evidence behind them and explaining corrections. I would bring that combination of writing and careful review to your content briefs and approval process, while learning the product and advisor context. The role's emphasis on plain language and choosing the right proof points is particularly relevant to how I approach research writing. I can provide live writing and website examples for you to assess."],
 'Employer salary range in source advert','Hybrid; Toronto One York or Waterloo listed',70,'Selective','2026-10-16')

add(134,'CIBC','operations',['web','survey'],'Business Administration & Information Checking',
 'Business graduate with paid scientific evaluation and client website work. Check information accurately, document corrections and communicate requirements clearly across changing assignments and revisions.',
 'At least one year administrative experience; Office and organization; Canadian Investment Regulatory Exam/related certificates or willingness to obtain as stated.',
 'Support Wood Gundy investment advisors with client-account administration, schedules, documents and service requests.',
 'No formal office-administration employment or investment processing claimed; verify whether transferable project/review work meets one-year requirement. Required certification route permits willingness to obtain; no existing credential claimed.',
 ["I'm applying for the Administrative Assistant position with Wood Gundy. I have a BA in Marketing Management and paid review experience at Outlier since November 2024. My work involves checking information against evidence and detailed criteria, recording discrepancies and explaining corrections to project leads.",
 "I have also worked with two businesses on WordPress websites, clarifying requirements and following revisions through to launch. I would bring that accuracy and clear communication to client documentation and support for the advisor team. I am interested in learning the investment business through this role and am willing to complete the required regulatory qualification under the route described in the advert. I would welcome a discussion about how my review and client-project experience fits the administrative work at your Toronto office."],
 'CAD $49,000–$54,000/year','Onsite Monday–Friday; 200 King Street West, Toronto; 37.5h',65,'Selective','2026-10-17')

for i,level,pay in [(211,'III','CAD $47,200–$66,600/year'),(224,'II','CAD $45,700–$61,000/year')]:
 add(i,'TD','operations',['survey','web'],'Accuracy, Written Review & Operations Support',
 'Business graduate and research MSc with paid scientific review experience since 2024. Check source and data consistency, document discrepancies and communicate corrections; client projects add requirement clarification and follow-through.',
 'Undergraduate/college education preferred and/or 1+ year relevant experience; accurate processing, organization and communication; banking process knowledge needed.',
 'Process and reconcile wealth-operation records, investigate exceptions, escalate issues and support service standards.',
 'Banking/wealth operations, reconciliations and regulated systems are unconfirmed. Education and review discipline support a selective transfer; verify training and specific team requirements.',
 [f"I'm applying for Wealth Operations Officer {level}. My paid review work at Outlier involves checking scientific and policy outputs against source evidence, finding inconsistent information and documenting corrections. I work across concurrent assignments with changing specifications, so keeping details accurate and explanations clear is central to my work.",
 "I have a BA in Marketing Management and a research MSc that included SPSS survey analysis. I have also worked through client briefs and revisions for two business websites. I would bring that combination of analytical care and follow-through to processing records and investigating exceptions, while learning the wealth-operation procedures used by your team. I am based in Toronto and would welcome a discussion about the role's training and how my education and review experience fit the position."],
 pay,'Onsite Markham, 3500 Steeles Avenue East; 37.5h'if i==211 else'Office-focused; 77 Bloor Street West, Toronto; 37.5h',65)

add(231,'Manulife','operations',['web','ai'],'Digital Onboarding & Issue Documentation',
 'Business graduate with client WordPress projects and paid scientific review. Clarify requirements, check information, explain revisions and investigate issues; independent AI-assisted digital work adds iteration and debugging.',
 'Post-secondary education, strong Excel/Word, accuracy, organization, analytical problem solving and business writing. Insurance/French are preferred outside Quebec.',
 'Help advisors navigate contracting and portal registration, track barriers, coordinate resolutions and document recurring issues.',
 'Confirm strong Office proficiency before applying. No insurance contracting, advisor-platform or sales activation experience claimed. This supports existing advisors, but clarify targets and outbound-contact expectations against no-SDR preference.',
 ["I'm applying for Advisor Onboarding & Sales Activation Specialist. I have a BA in Marketing Management and have worked with two businesses on WordPress websites, clarifying their requirements and guiding revisions through to launch. That work is relevant to explaining digital processes and keeping a request moving when several details need attention.",
 "At Outlier, my paid review work involves investigating inconsistent information, checking source evidence and explaining corrections while managing concurrent assignments. My independent AI-assisted web and game project also involves debugging and iteration. I would bring those problem-solving and documentation habits to advisor onboarding, portal issues and follow-up, while learning Manulife's contracting processes. The role's focus on removing practical barriers and coordinating the right team to resolve an issue interests me."],
 'Employer salary range in source advert','Hybrid; Toronto 250 Bloor Street East or Waterloo',73,'Selective','2026-10-15')

add(269,'Klick','operations',['msc','web'],'Interview Coordination & Accurate Communication',
 'Business graduate with research stakeholder interviews, client website projects and paid accuracy-focused review. Communicate requirements and revisions clearly, document findings and adapt to concurrent assignments.',
 'Organization and communication; coordinating multiple people/tasks; calendar/video tools; academic/project examples accepted. ATS exposure asset, no minimum years.',
 'Schedule candidate interviews, communicate logistics, maintain accurate SmartRecruiters records and support hiring teams.',
 'No recruiting or SmartRecruiters employment claimed. Confirm Google Calendar/Zoom proficiency and onsite routine. Research interviews and client coordination are presented as project evidence.',
 ["I'm applying for Talent Experience Coordinator. Your focus on clear communication and accurate interview logistics connects with my research and client-project work. For my MSc dissertation, I conducted stakeholder interviews and analysed policy documents; my WordPress work for two businesses involved clarifying briefs, communicating revisions and following them through to launch.",
 "At Outlier, I review scientific and policy outputs, record errors and explain corrections to project leads while working across assignments with different requirements. I would bring that care to interview details, candidate information and follow-up with hiring teams. I am interested in learning SmartRecruiters and developing coordination experience in your People Practices team. The advert's openness to examples from academic and project work makes this a relevant entry opportunity for my background."],
 'CAD $50,000–$60,000/year','Hybrid; Toronto; newly created role',82,'Consider')

add(276,'Princess Margaret Cancer Foundation','marketing',['web','sahel'],'Marketing Content & Campaign Support',
 'Marketing Management graduate with two business WordPress projects and an independent research publication. Work from client briefs through revisions and launch; paid scientific review adds careful accuracy checks and written feedback.',
 'Marketing/communications education or transferable freelance/community skills plus one year hands-on relevant experience; writing, organization and digital tools.',
 'Support mass-marketing materials, campaign logistics, content, approvals and fundraising activities.',
 'Client-project dates and research publishing do not establish one full marketing year; verify duration. Fundraising platforms and event support new areas. Evening/weekend events and three-office-day schedule need confirmation.',
 ["I'm applying for Junior Coordinator, Mass Marketing. I have a BA in Marketing Management and have built WordPress websites for two businesses, taking their briefs through content revisions and launch. I also run Sahel Futures, an independent research project, where I prepare source-led web content and revise it for clarity.",
 "My paid work at Outlier involves checking scientific and policy outputs for accuracy, identifying unsupported claims and explaining corrections while following changing requirements. I would bring that attention to detail to campaign materials, approvals and routine coordination for the Foundation. I am interested in supporting practical communications that help fundraising work reach its audience. I would welcome a discussion about how my freelance projects and content work fit the role's hands-on experience requirement and the eight-month contract."],
 'CAD $22.50/hour; 35h/week','Hybrid three days onsite; temporary full-time eight months',72,'Selective','2026-10-25')

add(312,'Clio','operations',['web','ai'],'Partner Coordination & Digital Project Support',
 'Business graduate with client website projects and paid scientific review. Communicate requirements and revisions, document issues and adapt to concurrent assignments; independent AI-assisted web work adds practical tool use and iteration.',
 '1–2 years relevant marketing, event, partnership or operations experience; organization, writing, detail and digital tools. AI/legal exposure assets.',
 'Coordinate event and partner logistics, calendars, vendor records, materials, invoices and cross-team follow-up.',
 'No professional events, vendor-contract administration or invoice reconciliation claimed. Verify acceptance of project/review work as relevant experience; Toronto employment option and hybrid location listed.',
 ["I'm applying for Events & Partnerships Coordinator. I have a BA in Marketing Management and have worked with two businesses on WordPress projects, clarifying briefs and keeping revisions moving through to launch. I would bring that client communication and follow-through to partner requests, materials and the many details around an event.",
 "At Outlier, my paid review work involves checking information, recording discrepancies and explaining corrections across concurrent assignments. I also use AI tools in an independent web and game project, where repeated debugging and review are part of the process. I am interested in developing event and partnership coordination experience through this role, including the systems your team uses for calendars and vendor records. I would welcome the chance to discuss how my business education and project-based experience fit the Toronto opportunity."],
 'CAD $65,900–$89,100/year','Full-time; Toronto/Vancouver/Calgary; minimum two office days',66,'Selective','2026-10-22')

add(313,'Clio','digital',['web','ai'],'Digital Problem Solving & Client Communication',
 'Business graduate and recent research MSc with client WordPress projects and paid scientific evaluation. Investigate inconsistent outputs, explain corrections and direct debugging and iteration in an independent AI-assisted web project.',
 'Communication, customer focus and technical aptitude; degree/related education, prior technical support, cloud/Azure and SQL described as beneficial rather than mandatory.',
 'Triage Clio Operate support tickets, troubleshoot issues, communicate progress, escalate complex cases and identify recurring problems.',
 'Intermediate SaaS support is a substantial stretch. No Azure, SQL, professional service-desk work or SLA ownership claimed. Verify training and whether project technical/client experience is accepted.',
 ["I'm applying for Intermediate Customer Support Specialist. My WordPress projects for two businesses involved clarifying requirements, communicating revisions and resolving issues through to launch. I also direct an independent AI-assisted web and game project, where debugging and repeated checking are part of improving the product.",
 "In my paid work at Outlier, I review scientific and policy outputs against detailed criteria, investigate inconsistent information and explain corrections clearly. I have a BA in Marketing Management and an MSc awarded in January 2025. I would bring that combination of communication and methodical problem solving to initial ticket investigation and customer updates, while learning Clio Operate's platform and support procedures. Your willingness to consider different backgrounds makes the role worth exploring, and I can share my digital projects for assessment."],
 'CAD $62,100–$83,900/year','Hybrid; Toronto, minimum two office days; full-time',59,'Selective','2026-10-20')

(P/'root_curated.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False))
for r in rows:
 n=len(' '.join(r['letter_draft']).split());assert 100<=n<=150,(r['key'],n)
print('Root additional packets',len(rows))
