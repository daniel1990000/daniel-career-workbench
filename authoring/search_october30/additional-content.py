# Parent-authored role-specific additions after the user's experience clarification.
# Exact dates/platforms remain unstated where the user did not supply them.
reassessment=json.loads((A/'experience-reassessment.json').read_text())
checks={x['id']:x for x in reassessment['decisions']}
kohl=next(r for r in roles if r['id']=='O30-KOHL')
kohl['summary']='Marketing Management graduate with over three years of website experience, prior PPC/CPA campaign work and two years of AI evaluation. Uses Excel PivotTables and VLOOKUP; delivers WordPress content through business-client briefs, revisions and launch.'
kohl['cover_paragraphs'][1]='I have over three years of website experience and have built WordPress websites for two business clients, working from briefs through content revisions and launch. I have also managed PPC/CPA campaigns. I can bring that client-delivery experience to website updates and marketing materials. I use Excel PivotTables and VLOOKUP, and analysed a public-perceptions survey in SPSS during my MSc, including cross-tabulations and checks on the data.'
kohl['private_notes']=['Consider after the user confirmed over3years website experience, prior PPC/CPA and2years AI work. Degree and Excel match. Related experience supports an application; no invented dates, named platforms, pharmacy tenure or design-tool proficiency. French is highly valued, not mandatory.','C$55–65k. Concord. Corporate page says3office days; CATS says4. Confirm schedule before accepting. Explicit application email recruitment@kohlandfrisch.com, subject Marketing Coordinator.']
# id, unit, subtitle, relevant employer duty, evidence route, optional requisition
configs=[
('ARMSTRONG','M041-1','Marketing Projects & Coordination','keeping trade-show plans, materials and follow-ups organised','client',''),
('FEATHERY','M043-1','Marketing Projects & Client Delivery','coordinating conference preparation, marketing materials and follow-up','client',''),
('MCASPHALT','M056-2','Content, Science & Digital Publishing','turning technical subjects into clear web and marketing content','content',''),
('AMAZON','M131-1','Marketing Coordination & Client Projects','coordinating campaign materials and checking information across a theatrical marketing project','client','10582349'),
('ROGERS','M185-1','Digital Content & Website Delivery','developing clear digital content and carrying it through revisions and publishing','content',''),
('CHEIL','M211-4','Copywriting & Digital Content','writing and refining digital copy around a clear audience and brief','content',''),
('NORTHLAND','M276-1','Climate Research & Digital Communications','communicating energy topics through accurate digital content','climatecontent',''),
('WALMART','M319-1','Digital Campaigns & Data Review','supporting campaign setup, reporting and the resolution of incomplete or inconsistent information','ppc','R-2551420-1'),
('QUINCE','M368-1','Web Content & Client Delivery','checking and publishing site content through a consistent web workflow','web',''),
('AURORA','M496-1','Project Research & Data Review','turning project information into clear reporting and documented follow-up','analysis',''),
('COLLIERS','M061-1','Marketing Research & Coordination','coordinating regional marketing content and gathering information from project teams','client',''),
('FITZROVIA','M064-7','Marketing Content & Coordination','preparing content and keeping marketing work moving from brief to delivery','client',''),
('WELLNESS','M090-1','AI Review & Web Operations','checking web content and maintaining clear requirements for AI-assisted marketing operations','aiweb',''),
('RATIONAL','M109-1','Digital Marketing & Communications','preparing clear marketing content and reviewing digital campaign information','ppc','16310'),
('PAMA','M139-1','Marketing Research & Digital Content','connecting public-facing content, audience research and campaign coordination','content',''),
('INDIGO','M253-1','Web Publishing & AI Content Review','checking e-commerce content and reviewing AI-generated material before publication','aiweb',''),
('DAC','M275-2','Paid Campaigns & Spreadsheet Review','supporting paid-search campaigns and checking campaign data','ppc',''),
('INGRAM','M317-1','Digital Marketing & Client Projects','coordinating digital campaigns and checking content and reporting inputs','ppc',''),
('MOONSHOT','M340-1','Digital Campaigns & Evidence Review','supporting digital campaigns with careful research and checks on content and data','ppc',''),
('WWF','M520-1','Marine Conservation & Policy Research','synthesising research and stakeholder perspectives for marine conservation and shipping policy','marine','592871'),
('LATER','M171-1','Digital Campaign & Client Coordination','carrying client requirements through campaign preparation, revisions and follow-up','client',''),
('ALAYN','M057-1','Marketing Content & Research','developing clear digital content and coordinating work around a campaign brief','content',''),
('DANDURAND','M063-1','Brand Coordination & Data Review','keeping brand information, marketing materials and project follow-up consistent','client',''),
('CANON','M304-1','Marketing Coordination & Reporting','supporting loyalty-program communications and checking partner information','client',''),
('FANDUEL','M122-1','Brand Content & Project Delivery','coordinating creative briefs, content revisions and launch materials','content','7815507'),
]
for tag,unit,subtitle,duty,lane,req in configs:
 q=checks[unit];pid='O30-'+tag
 projects=[copy.deepcopy(client),copy.deepcopy(spss)]
 summary='Marketing Management graduate with over three years of website experience, prior PPC/CPA work and two years of AI evaluation. Combines business-client briefs and content revisions with source checking and Excel PivotTables/VLOOKUP.'
 middle='I have over three years of website experience and built WordPress websites for two business clients, working from briefs through content revisions and launch. I have also managed PPC/CPA campaigns. That work gives me a practical foundation for gathering requirements, checking material and following revisions through to delivery.'
 last='At Outlier, I checked scientific and policy AI outputs against source evidence, reviewed citations and numerical consistency, and explained corrections to project leads. I now evaluate AI responses and revise text at DataAnnotation. I also use Excel PivotTables, VLOOKUP and PowerPoint, and would bring those checking and reporting skills to your team.'
 if lane in ['content','climatecontent']:
  projects=[copy.deepcopy(sahel),copy.deepcopy(client)]
  summary='Marketing Management BA and climate-policy MSc graduate with over three years of website experience and two years of AI work. Combines WordPress client delivery, source-led editorial work and prior PPC/CPA campaign experience.'
  middle='I run Sahel Futures, an independent, AI-assisted research project on resource politics and governance in West Africa. I check supporting sources, edit the analysis and state evidence limits. At Outlier, I reviewed scientific and policy AI outputs and explained corrections. That experience gives me a clear process for researching, drafting and checking content.'
  last='I also have over three years of website experience and built WordPress websites for two business clients, from briefs through revisions and launch. My prior PPC/CPA work and Marketing Management BA help me connect content with its intended audience. I would bring that combination to your digital publishing work.'
 if lane=='climatecontent':projects=[copy.deepcopy(client),copy.deepcopy(diss),copy.deepcopy(sahel)]
 if lane=='ppc':
  summary='Marketing Management graduate with prior PPC/CPA campaign management, over three years of website experience and two years of AI evaluation. Uses Excel PivotTables and VLOOKUP and checks written and numerical information against project criteria.'
  middle='I have managed PPC/CPA campaigns and have over three years of website experience. For two business clients, I built WordPress websites and worked through briefs, revisions and launch. I would bring that experience following campaign and content requirements to the coordination and checking work in this role.'
 if lane in ['aiweb','web']:
  summary='Marketing Management graduate with over three years of website experience and two years of AI evaluation. Delivers WordPress content through client briefs and revisions, checks source accuracy and uses Excel PivotTables and VLOOKUP.'
  projects=[copy.deepcopy(client),copy.deepcopy(sahel)]
 if lane=='analysis':
  summary='Business and climate-policy graduate with paid scientific AI review, academic survey analysis and freelance website-project delivery. Uses Excel PivotTables, VLOOKUP and PowerPoint and documents discrepancies against source evidence and project criteria.'
  projects=[copy.deepcopy(spss),copy.deepcopy(client)]
 if lane=='marine':
  summary='Climate-policy MSc and Marketing Management BA graduate with academic marine-governance research, stakeholder interviews and paid scientific AI review. Synthesises source evidence, checks written analysis and communicates research limits.'
  projects=[copy.deepcopy(diss),copy.deepcopy(spss),copy.deepcopy(sahel)]
  middle='For my MSc dissertation, I studied St Helena’s Blue Belt conservation governance. I conducted semi-structured stakeholder interviews and analysed the material in NVivo for a 9,850-word dissertation. That work gave me direct experience examining marine policy, synthesising different perspectives and explaining the limits of a research finding.'
  last='At Outlier, I reviewed scientific and policy AI outputs, checked citations and numerical consistency, and explained corrections to project leads. Through Sahel Futures, my independent research project, I also examine governance and resource politics. I would bring that evidence-checking process to research briefs and conservation-policy support at WWF-Canada.'
 notes=[q['reason'],'Employer criteria: '+'; '.join(q['mandatoryCriteria']),'Assets: '+'; '.join(q['assetsOrPreferences']),q['payLocationEmployment'],'Current employer application route and prior history must be checked before submitting. Specific tool/sector experience is not asserted where unsupported.']
 r={'id':pid,'reviewUnit':unit,'employer':q['employer'],'title':q['title'],'requisition':req or ('review-'+unit),'url':q['sourceUrl'],'subtitle':subtitle,'summary':summary,'projects':projects,'cover_paragraphs':[f"I’m applying for {q['title']} at {q['employer'].rstrip('.')}. The work {duty} connects with my research, digital content and client-project experience.",middle,last],'private_notes':notes,'decision':q['decision'],'review_reason':q['reason'],'source_capture':q['sourcePath'],'terms':q['payLocationEmployment'],'score':83 if tag=='WWF' else 78 if tag=='WALMART' else 70 if tag in ['WELLNESS','LATER','FANDUEL','MCASPHALT','MOONSHOT']else 64}
 if lane=='marine':r['skills']=[['Research','Stakeholder interviews; NVivo qualitative analysis; SPSS survey analysis.'],['Reporting','Source and citation checks; Excel PivotTables and VLOOKUP; PowerPoint.']]
 if tag=='ALAYN':r['greeting']='Dear Syed Gulzar Naqvi,'
 add(r)
