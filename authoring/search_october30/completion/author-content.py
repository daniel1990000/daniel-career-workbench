# Parent-authored evidence selection and employer-specific writing for the completion pass.
# No unconfirmed dates, platforms, metrics, licence, language or service-history claims.
configs=json.loads((A/'completion/approved.json').read_text())
hooks={
'M148-1':('web','keeping company website content, campaign materials and marketing reporting organised'),
'M120-1':('analysis','supporting brand plans through consumer research, agency briefs and careful campaign reporting'),
'M001-1':('ops', 'keeping client briefs, production details and project timelines aligned'),
'M002-1':('ops', 'coordinating client requests, media workstreams and delivery reporting'),
'M025-1':('analysis', 'coordinating channel plans and evaluating marketing activity against business goals'),
'M028-1':('analysis', 'bringing campaign information, trade marketing plans and performance reporting together'),
'M036-1':('analysis', 'using consumer and campaign information to support shopper marketing programmes'),
'M060-1':('content', 'turning a content library into clear campaign copy and coordinated digital publishing'),
'M065-1':('analysis', 'turning brand and category information into clear analysis and coordinated marketing activity'),
'M083-2':('analysis', 'supporting brand plans through campaign coordination and useful market analysis'),
'M083-3':('analysis', 'bringing together consumer research, marketing content and brand project information'),
'M083-4':('analysis', 'connecting market research, campaign material and product launch coordination'),
'M094-1':('ppc', 'coordinating account-based campaigns and clear marketing support for sales teams'),
'M133-1':('ops', 'coordinating brand materials, agency requests and campaign information for CYBEX'),
'M143-1':('analysis', 'turning consumer and campaign information into useful brand reporting for Mountain Dew and 7UP'),
'M207-3':('content', 'planning clear brand content and using performance information to improve communications'),
'M268-1':('ppc', 'supporting programmatic out-of-home campaigns through setup checks, pacing and performance reports'),
'M278-1':('content', 'creating clear brand content, coordinating publication and learning from audience response'),
'M443-1':('research', 'researching and checking accurate proposal responses on corporate governance and ESG services'),
'M508-1':('policy', 'bringing sustainability information, impact reporting and stakeholder communications together'),

'M008-1':('ppc','turning a client’s marketing goals into campaign recommendations and clear follow-up'),
'M009-1':('ops','setting up client campaigns, checking information and keeping delivery on track'),
'M018-1':('ppc','connecting paid campaigns, client communication and business website updates'),
'M034-1':('content','planning digital content that helps readers understand the hotel’s offers and experiences'),
'M044-1':('research','gathering evidence and coordinating clear, accurate proposal content'),
'M064-12':('ops','coordinating marketing content, event materials and project follow-up'),
'M071-1':('web','maintaining accurate product content and checking it before publication'),
'M079-1':('content','researching and drafting enterprise content, then carrying feedback through to publication'),
'M085-1':('content','coordinating brand communications, materials and stakeholder feedback'),
'M086-1':('web','improving e-commerce content and coordinating digital marketing work'),
'M088-1':('research','turning survey findings and market information into clear recommendations'),
'M095-2':('ops','carrying campaign briefs through content revisions, website updates and launch'),
'M100-1':('research','researching transactions and turning checked information into useful client-development material'),
'M102-1':('ops','coordinating marketing materials and keeping project information accurate'),
'M105-1':('ppc','coordinating campaigns and clear communications for the chamber’s business community'),
'M112-1':('climatecontent','explaining energy products through clear brand and digital content'),
'M113-1':('content','preparing accurate content and coordinating marketing projects for Assurance Services'),
'M118-1':('ops','keeping sales and marketing requests, materials and project follow-up organised'),
'M129-1':('ppc','coordinating customer communications and learning from campaign performance'),
'M130-1':('web','keeping dealer-facing web content, campaign materials and communications consistent'),
'M130-2':('ops','coordinating channel marketing materials, calendars and reporting'),
'M132-1':('ops','coordinating brand materials and following marketing requests through to delivery'),
'M140-1':('technical','turning technical product information into clear content and customer-facing presentations'),
'M141-1':('analysis','checking client materials and improving the consistency of reporting workflows'),
'M145-1':('web','supporting campaigns through website maintenance, content checks and performance reporting'),
'M146-1':('technical','preparing clear product and campaign material for an industrial-tools business'),
'M150-1':('ops','coordinating practical marketing content and the information needed to support sales'),
'M153-1':('technical','turning product and customer information into useful marketing support'),
'M166-1':('ops','coordinating review-collection campaigns and keeping communication and reporting accurate'),
'M167-1':('technical','turning product research into clear positioning and sales-enablement content'),
'M168-1':('web','building and checking web pages that support marketing campaigns'),
'M168-2':('ppc','supporting growth campaigns through clear execution, analysis and follow-up'),
'M172-1':('policy','bringing research and stakeholder information together for plans, proposals and project delivery'),
'M194-1':('web','maintaining digital content and coordinating changes across web stakeholders'),
'M197-1':('analysis','examining website information and customer-experience data to identify useful improvements'),
'M206-1':('content','planning source-led content and adapting it for readers and search discovery'),
'M214-1':('ops','carrying creative briefs, revisions and delivery requirements through a project'),
'M220-1':('content','coordinating email briefs, content checks, approvals and campaign calendars'),
'M239-1':('web','keeping e-commerce content and digital assets accurate while tracking performance'),
'M240-2':('ppc','combining website content, paid campaign support and clear marketing communication'),
'M240-4':('ppc','connecting paid-search campaigns with useful landing pages and client communication'),
'M242-1':('ops','coordinating advertising materials, feedback and production deadlines'),
'M242-2':('ppc','coordinating advertising content and checking campaign information'),
'M244-1':('web','keeping digital merchandising content and promotional updates consistent'),
'M257-1':('ppc','checking campaign records and using data to support reliable media delivery'),
'M262-1':('analysis','turning digital performance information into clear reporting and follow-up'),
'M263-4':('ppc','supporting media plans with campaign research, spreadsheets and quality checks'),
'M271-1':('content','coordinating social content and turning research into clear communications'),
'M275-1':('content','preparing digital content and keeping media requests and revisions organised'),
'M282-1':('ppc','coordinating digital customer communications and checking campaign performance'),
'M284-1':('web','publishing accurate website content and coordinating email production'),
'M286-1':('ppc','preparing website content and supporting digital marketing campaigns'),
'M287-1':('ppc','combining content, website updates and campaign support in a digital marketing role'),
'M289-1':('web','translating digital marketing requests into checked content and coordinated delivery'),
'M291-1':('web','connecting website content with search visibility and campaign performance'),
'M307-1':('web','keeping product content and digital merchandising information accurate across campaigns'),
'M311-1':('ppc','coordinating integrated media content, research and campaign support'),
'M326-1':('analysis','checking media data and explaining research findings clearly'),
'M328-1':('research','turning research findings into clear, practical audience insights'),
'M341-1':('ppc','connecting website content, campaign execution and clear reporting'),
'M348-1':('climatecontent','turning technical and regulatory information into accessible digital communications'),
'M350-1':('content','coordinating internal communications, content and event-related follow-up'),
'M351-1':('content','preparing clear employee communications and coordinating content and event details'),
'M358-1':('content','researching and checking communications before they reach readers'),
'M364-1':('ops','keeping partnership communications, deliverables and campaign details organised'),
'M377-1':('analysis','turning consumer and category information into clear reporting for colleagues'),
'M383-1':('ops','coordinating customer communications and following programme work through to delivery'),
'M389-1':('research','researching client and market information for proposals and business-development communications'),
'M395-1':('ppc','checking media investment information and keeping campaign records organised'),
'M412-1':('policy','coordinating sustainability research, documentation and building-performance information'),
'M419-1':('research','keeping bid documents, compliance checks and submission deadlines organised'),
'M479-1':('analysis','checking project information and turning reporting requirements into clear follow-up'),
'M564-2':('analysis','connecting brand research, campaign coordination and performance reporting'),
'M565-2':('ops','connecting partner information, process improvement and coordinated project delivery'),
'M574-1':('web','bringing together product content, e-commerce reporting and partner coordination'),
'M579-2':('content','preparing clear B2B content and supporting digital marketing projects'),
'M579-3':('climatecontent','communicating environmental technology through clear content and coordinated marketing'),
'M020-1':('ppc','supporting client campaigns through accurate briefs, reporting and quality checks'),
'M033-1':('content','coordinating B2B software content, website updates and digital campaigns'),
'M035-1':('analysis','turning marketing research and project requirements into clear client recommendations'),
'M045-1':('analysis','analysing commercial information and presenting findings that support revenue-growth decisions'),
'M053-1':('analysis','bringing marketing information together into clear reporting and useful insights'),
'M056-1':('content','turning product and audience research into useful digital content'),
'M074-1':('ops','checking marketing requirements and coordinating digital product and campaign workflows'),
'M092-1':('web','checking website content and coordinating e-commerce campaigns across teams'),
'M093-1':('ppc','connecting digital retail campaigns, product-page content and spreadsheet analysis'),
'M110-1':('content','coordinating film-related content, creator communications and campaign materials'),
'M111-1':('content','turning programme information into clear public-facing content across channels'),
'M138-1':('content','coordinating web content, communications and special-project details'),
'M192-1':('web','connecting website content with search visibility and campaign performance'),
'M196-1':('content','making service information clear through digital content and social communications'),
'M203-1':('content','turning research and technical information into clear digital marketing copy'),
'M205-1':('ppc','coordinating digital media activity and checking campaign delivery and reporting'),
'M211-1':('content','developing clear copy around an audience, a brief and constructive feedback'),
'M237-1':('web','improving web content and coordinating changes that support a clearer visitor experience'),
'M248-1':('web','connecting marketplace content, campaign coordination and performance reporting'),
'M274-1':('ops','keeping growth projects, campaign inputs and operational follow-up consistent'),
'M280-1':('ppc','coordinating digital media activity and checking investment and campaign records'),
'M293-1':('ppc','supporting media planning with research, spreadsheets and checks against campaign briefs'),
'M339-1':('ops','keeping campaign information, audience records and marketing workflows organised'),
'M342-1':('ppc','supporting digital campaigns with careful execution, checks and performance reporting'),
'M353-1':('content','turning research and organisational information into clear public-affairs content'),
'M362-1':('content','preparing clear donor communications and coordinating content through review'),
'M403-1':('policy','researching government programme criteria and turning client information into clear funding applications'),
'M410-1':('policy','coordinating research, documentation and stakeholder information for energy programmes'),
'M423-1':('policy','researching sustainability information and explaining findings and evidence limits clearly'),
'M435-1':('policy','checking regulatory documents and maintaining accurate records and follow-up'),
'M452-1':('analysis','checking sustainability information and turning data into clear reporting'),
'M067-1':('ops','coordinating written content, partner communications and accurate campaign information'),
'M443-1':('research','turning technical and business information into clear, carefully checked proposal responses'),
}
existing_units={r['reviewUnit']for r in roles}
for q in configs:
 if q['id']in existing_units:continue
 if q['id']not in hooks:raise ValueError('Parent-authored employer hook missing '+q['id'])
 lane,duty=hooks[q['id']];employer=q.get('actualEmployer')or q['employer'];title=q.get('actualTitle')or q['title']
 summary='Marketing Management graduate with over three years of website experience, prior PPC/CPA work and two years of AI evaluation. Combines business-client briefs and content revisions with source checking and Excel PivotTables/VLOOKUP.'
 subtitle='Marketing Projects & Client Delivery';projects=[copy.deepcopy(client),copy.deepcopy(spss)];skills=[['Reporting','Excel PivotTables and VLOOKUP; PowerPoint presentations; source and numerical-consistency checks.'],['Digital','WordPress; client briefs and content revisions; prior PPC/CPA campaign management.']]
 middle='I have over three years of website experience and built WordPress websites for two business clients, working from briefs through content revisions and launch. I have also managed PPC/CPA campaigns. That work gives me a practical foundation for gathering requirements, checking material and following revisions through to delivery.'
 last='At Outlier, I checked scientific and policy AI outputs against source evidence, reviewed citations and numerical consistency, and explained corrections to project leads. I now evaluate AI responses and revise text at DataAnnotation. I also use Excel PivotTables, VLOOKUP and PowerPoint, and would bring those checking and reporting skills to your team.'
 if lane in ['content','climatecontent']:
  subtitle='Content, Research & Digital Publishing';projects=[copy.deepcopy(sahel),copy.deepcopy(client)]
  summary='Marketing Management BA and climate-policy MSc graduate with over three years of website experience and two years of AI work. Combines WordPress client delivery, source-led editorial work and prior PPC/CPA campaign experience.'
  middle='I run Sahel Futures, an independent, AI-assisted research project on resource politics and governance in West Africa. I check supporting sources, edit the analysis and state evidence limits. At Outlier, I reviewed scientific and policy AI outputs and explained corrections. That experience gives me a clear process for researching, drafting and checking content.'
  last='I also have over three years of website experience and built WordPress websites for two business clients, from briefs through revisions and launch. My prior PPC/CPA work and Marketing Management BA help me connect content with its intended audience. I would bring that combination to your digital publishing work.'
 if lane=='ppc':
  subtitle='Digital Campaigns & Data Review';summary='Marketing Management graduate with prior PPC/CPA campaign management, over three years of website experience and two years of AI evaluation. Uses Excel PivotTables and VLOOKUP and checks written and numerical information against project criteria.'
  middle='I have managed PPC/CPA campaigns and have over three years of website experience. For two business clients, I built WordPress websites and worked through briefs, revisions and launch. I would bring that experience following campaign and content requirements to the coordination and checking work in this role.'
 if lane=='web':
  subtitle='Web Content & Digital Marketing';summary='Marketing Management graduate with over three years of website experience, prior PPC/CPA campaign work and paid AI evaluation. Delivers WordPress content through client briefs and revisions and checks information before publication.'
  projects=[copy.deepcopy(client),copy.deepcopy(sahel)]
 if lane in ['analysis','research']:
  subtitle='Research, Analysis & Project Reporting';summary='Marketing Management BA and climate-policy MSc graduate with academic survey analysis, stakeholder interviews and paid scientific AI review. Uses Excel PivotTables, VLOOKUP and PowerPoint and documents discrepancies against source evidence and project criteria.'
  projects=[copy.deepcopy(spss),copy.deepcopy(diss)]
  middle='During my MSc, I analysed a public-perceptions survey in IBM SPSS, using demographic tables, cross-tabulations and Pearson Chi-Square tests, and assessed the survey design. For my dissertation, I conducted stakeholder interviews and analysed the material in NVivo. I can bring that care with research methods and data quality to your team’s work.'
  last='At Outlier, I checked scientific and policy AI outputs against sources, reviewed numerical consistency and explained corrections to project leads. I also use Excel PivotTables, VLOOKUP and PowerPoint. My freelance website projects gave me further experience working through client briefs, revisions and delivery requirements.'
  skills=[['Research','IBM SPSS survey analysis; cross-tabulations and Chi-Square tests; NVivo interview analysis.'],['Reporting','Excel PivotTables and VLOOKUP; PowerPoint; source and data-consistency checks.']]
 if lane=='technical':
  subtitle='Technical Content & Marketing Research';summary='Marketing Management BA and climate-policy MSc graduate with paid scientific-content review and over three years of website experience. Combines source checking, stakeholder research and WordPress client delivery for clear technical communications.'
  projects=[copy.deepcopy(client),copy.deepcopy(diss)]
  middle='At Outlier, I reviewed scientific and policy AI outputs, checked citations and numerical consistency, and explained corrections to project leads. My MSc dissertation also involved stakeholder interviews and NVivo analysis. I would use that research and checking process when working with subject-matter input and preparing technical content.'
  last='I have over three years of website experience and built WordPress websites for two business clients, from briefs through content revisions and launch. I also bring prior PPC/CPA work, a Marketing Management BA and experience with Excel PivotTables, VLOOKUP and PowerPoint. Those skills would support content coordination and reporting.'
 if lane=='policy':
  subtitle='Policy Research & Project Coordination';summary='Climate-policy MSc and Marketing Management BA graduate with stakeholder interview research, academic survey analysis and paid scientific AI review. Synthesises source evidence, checks written analysis and communicates research limits.'
  projects=[copy.deepcopy(diss),copy.deepcopy(sahel)]
  middle='For my MSc dissertation, I studied St Helena’s Blue Belt conservation governance. I conducted semi-structured stakeholder interviews and analysed the material in NVivo for a 9,850-word dissertation. That work gave me experience examining policy, synthesising different perspectives and explaining research findings and their limits.'
  last='At Outlier, I reviewed scientific and policy AI outputs, checked citations and numerical consistency, and explained corrections to project leads. Through Sahel Futures, my independent, AI-assisted research project, I also examine governance and resource politics. I would bring that evidence-checking process to research, documentation and project support.'
  skills=[['Research','Stakeholder interviews; NVivo qualitative analysis; SPSS survey analysis.'],['Reporting','Source and citation checks; Excel PivotTables and VLOOKUP; PowerPoint.']]
 if q['id']=='M403-1':title='Funding Analyst (BDO GrantMatch)';intro='I’m applying for an English-language Funding Analyst opening with BDO GrantMatch. The research and business writing in the role fit my climate-policy MSc, marketing education and paid source-review experience.'
 else:intro=f"I’m applying for {title} at {employer.rstrip('.')}. The work {duty} fits my research, digital content and client-project experience."
 if q['id']=='M067-1':
  last='At Outlier, I checked scientific and policy AI outputs against sources, reviewed numerical consistency and explained corrections to project leads. I also use Excel PivotTables, VLOOKUP and PowerPoint. I would bring that checking process to campaign reports, partner communications and the organisation of marketing information at TP-Link.'
 requisition=q.get('requisition')or q.get('actualRequisition')or q['id']
 notes=[q['decision']+'. '+q['reason'],'Specific platforms, professional sector tenure, campaign budgets and results are not claimed where unconfirmed.','Application route: '+q.get('actualApplicationURL',q['sourceURL'])]
 if q.get('applicationGate'):notes.append(q['applicationGate'])
 add({'id':q['packetId'],'reviewUnit':q['id'],'employer':employer,'title':title,'requisition':str(requisition),'url':q.get('actualApplicationURL')or q['sourceURL'],'subtitle':subtitle,'summary':summary,'projects':projects,'skills':skills,'cover_paragraphs':[intro,middle,last],'private_notes':notes,'decision':q['decision'],'review_reason':q['reason'],'source_capture':str(Path('/workspace/career-batch-20261030')/q['sourcePath'])if q.get('sourcePath')else '', 'source_review':q,'score':78 if q['decision']=='Pursue' else 65,'projects_label':'Research'if lane in ['analysis','research','policy']else'Projects'})
