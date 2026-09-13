import json,pathlib,re,html,hashlib,sys,unicodedata,io
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
import fitz

SITE=pathlib.Path(__file__).resolve().parents[1]
WORK=SITE/'authoring'
DIST=SITE/'dist'; PACK=DIST/'batch_2026-09-13'; PACK.mkdir(exist_ok=True)
DATE='2026-09-13'
FONT=DIST/'assets/fonts'
for name,file in [('Libre','LibreFranklin.ttf'),('LibreBold','LibreFranklin-Bold.ttf'),('News','Newsreader.ttf'),('NewsItalic','Newsreader-Italic.ttf')]:
    pdfmetrics.registerFont(TTFont(name,str(FONT/file)))
pdfmetrics.registerFontFamily('Libre',normal='Libre',bold='LibreBold',italic='Libre',boldItalic='LibreBold')
pdfmetrics.registerFontFamily('News',normal='News',bold='News',italic='NewsItalic',boldItalic='NewsItalic')

M=43.2; RIGHT=568.8; MAIN=138; WIDTH=RIGHT-MAIN
INK='#22251f'; MUTED='#62665e'; TEAL='#24505c'; RULE='#d9dcd4'
STYLE={
 'body':ParagraphStyle('body',fontName='Libre',fontSize=10.25,leading=13.6,textColor=INK),
 'summary':ParagraphStyle('summary',fontName='News',fontSize=12.2,leading=15.6,textColor=INK),
 'role':ParagraphStyle('role',fontName='NewsItalic',fontSize=11.5,leading=14.5,textColor=MUTED),
 'head':ParagraphStyle('head',fontName='LibreBold',fontSize=10.8,leading=14.2,textColor=INK),
 'skills':ParagraphStyle('skills',fontName='Libre',fontSize=9.65,leading=13.3,textColor=INK),
 'cover':ParagraphStyle('cover',fontName='Libre',fontSize=11,leading=16.2,textColor=INK),
 'subject':ParagraphStyle('subject',fontName='News',fontSize=15,leading=18.5,textColor=INK),
}

ROUTES={
 'climate':dict(label='Climate Research & Policy',strength='policy research, evidence review and clear writing',summary='Climate-policy MSc and marketing graduate with experience in scientific review, stakeholder interviews and environmental research.',skills='NVivo; policy-document analysis; source and citation checks; QGIS and Google Earth Engine (academic); Word, Excel and PowerPoint.'),
 'research':dict(label='Research & Analysis',strength='structured research, analysis and source checking',summary='MSc graduate with qualitative and quantitative research training, freelance scientific review experience and a Marketing Management BA.',skills='NVivo; SPSS cross-tabulations and chi-square tests (academic); research documentation; source verification; Word, Excel and PowerPoint.'),
 'content':dict(label='Research & Editorial Support',strength='editorial judgement, source checks and organized content',summary='Scientific reviewer and marketing graduate with experience checking evidence, preparing web content and maintaining an independent research project.',skills='Scientific source and citation review; proofreading; WordPress; content organization; Word, Excel and PowerPoint; NVivo (academic).'),
 'marketing':dict(label='Marketing & Communications',strength='clear content, audience research and project coordination',summary='Marketing Management graduate with WordPress and PPC/CPA project experience for two business clients, alongside scientific review and policy research.',skills='WordPress; PPC/CPA campaign work; content planning and editing; audience research; Word, Excel, PowerPoint and SharePoint.'),
 'admin':dict(label='Operations & Project Support',strength='accurate records, written communication and task coordination',summary='Research and marketing graduate with freelance quality-review experience, business website projects and regular use of Microsoft Office.',skills='Document preparation and review; structured research records; source checking; Word, Excel, PowerPoint and SharePoint; WordPress.'),
 'finance':dict(label='Research & Operations Support',strength='careful information handling, analysis and clear documentation',summary='Research and marketing graduate with experience reviewing scientific information, analyzing academic survey data and serving customers.',skills='Information and numerical consistency checks; Excel, Word and PowerPoint; SPSS survey analysis (academic); source verification; customer communication.'),
 'support':dict(label='Client Services & Support',strength='customer communication, careful follow-up and information quality',summary='Customer-service background supported by business website projects and freelance scientific review. Marketing BA and climate-policy MSc graduate.',skills='Customer enquiries and clear explanations; record keeping; Word, Excel and PowerPoint; WordPress; issue documentation and source checks.'),
 'sales':dict(label='Business Development Support',strength='business research, client communication and marketing knowledge',summary='Marketing graduate with customer-service experience, two business website projects and PPC/CPA campaign work. Research background supports careful prospect preparation.',skills='Business and audience research; WordPress; PPC/CPA campaign work; client-brief interpretation; written communication; Word, Excel and PowerPoint.'),
}

def esc(s):return html.escape(str(s),quote=False)
def slug(s,limit):
    s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode()
    return re.sub(r'[^A-Za-z0-9]+','_',s).strip('_')[:limit].rstrip('_')

def main_focus(j):
    if j.get('focus'):return j['focus'].rstrip('.')
    # Short, job-specific focus phrases keep both the letter and resume natural.
    custom={
     'ylabs_research':'climate and sexual and reproductive health research',
     'vosyn_investor':'investor research and sustainability information',
     'vosyn_sustainability':'sustainability research and strategy support',
     'vosyn_esg_content':'clear, evidence-based sustainability content',
     'vosyn_esg_general':'ESG research and reporting support',
     'vosyn_community':'community research and sustainability engagement',
     'vosyn_research':'partner research and organized business information',
     'vosyn_comms':'corporate communications and researched content',
     'vosyn_content':'content development and brand planning',
     'vosyn_operations':'documented workflows and operational coordination',
     'vosyn_productresearch':'user research and the interpretation of findings',
     'vosyn_esg_sdg':'SDG research and sustainability progress reporting',
     'vosyn_project':'project tracking and clear progress communication',
     'ci_digital':'digital campaign coordination and clear briefs',
     'mgi_marketing':'website content and digital campaign support',
     'rs_bedding':'promotional content and market research',
     'foresight_marketing':'pre-construction marketing materials and sales coordination',
     'isaac_marketing':'marketing asset organization, website content and industry research',
     'technion_marketing':'digital and donor communications',
     'amnesty_campaigns':'Write for Rights campaign resources and coordination',
     'golime_customer':'customer enquiries and home-energy service coordination',
     'prometric_customer':'test-taker enquiries and accurate registration records',
     'telmax_support':'customer questions and first-line internet support',
     'waste_bdr':'business prospecting for waste and recycling services',
     'bluej_bdr':'prospect research for tax-research software',
     'yeti_inside':'key-account service and accurate order coordination',
     'paramount_support':'overnight payment support and clear issue records',
     'grouphealth_customer':'member enquiries and accurate benefits information',
     'condor_comms':'client communication and digital content coordination',
     'plan_comms':'staff communications and internal-event coordination',
     'strategycorp_comms':'media research and public-affairs communications',
     'telus_admin':'clinic administration and clear customer communication',
     'cordane_admin':'document organization and administrative coordination',
     'fidelity_admin':'administrative requests and well-prepared information',
     'dentsu_account':'creative project coordination and client communication',
     'punch_account':'media research and public-relations account support',
     'arag_account':'partner communication and accurate account records',
     'shirley_recruiter':'candidate research in environmental, health and safety recruitment',
     'teksystems_recruiter':'candidate research and recruitment coordination',
     'gallea_sdr':'prospect research and conversations about AI website tools',
     'owner_sdr':'small-business conversations and software lead development',
     'motive_sdr':'business research and sales-opportunity qualification',
     'illumin_bdr':'advertising prospect research and lead development',
     'speer_bdr':'prospect research and technology-service conversations',
     'sps_sdr':'business prospecting and qualified meeting coordination',
     'kensington_content':'accurate travel-product content and CMS publishing',
     'roam_customer':'customer enquiries, bookings and service coordination',
     'magiccircle_production':'production administration and organized creative assets',
     'spin_consumer':'consumer-support coordination and clear service information',
     'womens_research':'study documentation, interview evidence and research support',
     'dig_bdr':'prospect research for market-insight and innovation consulting',
    }
    return custom.get(j['key'],'research, communication and organized project support')

def resume_content(j):
    route=j['route'];r=ROUTES[route];focus=main_focus(j)
    summary=r['summary']+' Seeking to contribute to '+focus+'.'
    # Selected facts change with the role. No employer tool or qualification is inferred from an advert.
    review={
      'climate':['Review earth-science and policy-related AI content against sources, citations and project specifications.','Flag unsupported claims, record review feedback and communicate issues to project leads across concurrent assignments.'],
      'research':['Check scientific claims, citations and numerical statements against source material and project criteria.','Keep review notes and explain findings to project leads while handling assignments with different specifications.'],
      'content':['Review scientific AI content for factual accuracy, citation support and compliance with project instructions.','Identify unsupported claims and unclear wording; provide documented feedback to support revisions.'],
      'marketing':['Review scientific and policy-related content for clarity, accuracy and support from cited sources.','Follow project-specific instructions, document revisions and communicate quality issues to project leads.'],
      'admin':['Maintain review notes while checking information against sources and project-specific requirements.','Coordinate concurrent freelance assignments, flag inconsistencies and communicate issues to project leads.'],
      'finance':['Review scientific claims and numerical statements for consistency with supporting source material.','Document discrepancies and follow project-specific criteria when assessing the quality of information.'],
      'support':['Check information carefully, record issues clearly and communicate feedback to project leads.','Work to project-specific instructions across concurrent assignments requiring independent attention and judgement.'],
      'sales':['Research supporting sources, assess claims and communicate concise review findings to project leads.','Manage concurrent freelance assignments with different requirements and keep clear records of issues and feedback.'],
    }
    exp=[dict(org='Outlier',date='Nov 2024–present',role='Tier 3 Earth Science Specialist / Senior Reviewer · Freelance',bullets=review[route])]
    if route in ['support','sales','finance']:
        exp.append(dict(org='Tesco',date='2017–2019',role='Customer service / checkout work',bullets=['Handled checkout service, customer queries and stock-related tasks in a busy retail environment.']))
    else:
        exp.append(dict(org='Sahel Futures',date='Jul 2026–present',role='Founder and editor · Independent AI-assisted research project',bullets=['Develop and edit source-based material on West African governance and resource politics, checking citations and making research limits clear.']))
    if route in ['climate','research']:
        projects=[dict(org='Marine-protection governance',date='MSc research',role='Dissertation · King’s College London',bullets=['Completed a 9,850-word study of the UK Blue Belt Programme in St Helena, combining stakeholder interviews, policy-document analysis and NVivo.'])]
        if route=='research':
            projects.append(dict(org='Survey analysis',date='Academic project',role='',bullets=['Used SPSS to examine UK climate-attitude survey data through demographic cross-tabulations, Pearson chi-square tests and charts, with sampling limits stated.']))
        elif j.get('prior_id') in ['PAST-045','PAST-060'] or j['key']=='researchAd7':
            projects.append(dict(org='GIS and remote sensing',date='Academic projects',role='',bullets=['Used QGIS and Google Earth Engine for Sentinel-2 vegetation-change analysis in Ukraine; completed a multicriteria conservation analysis for Virunga.']))
        else:
            projects.append(dict(org='Survey analysis',date='Academic project',role='',bullets=['Used SPSS to examine UK climate-attitude survey data through demographic cross-tabulations, Pearson chi-square tests and charts, with sampling limits stated.']))
    elif route=='content':
        projects=[dict(org='Independent business websites',date='',role='WordPress content and delivery',bullets=['Built websites for two established business clients, working from the brief through design, content preparation and launch.']),dict(org='MSc dissertation',date='2024',role='',bullets=['Produced a 9,850-word governance study using stakeholder interviews, policy documents and NVivo, connecting evidence with a clearly bounded argument.'])]
    else:
        projects=[dict(org='Independent business projects',date='',role='WordPress websites and digital marketing',bullets=['Built WordPress websites for two established business clients, from interpreting the brief through design, content and launch.','Worked on PPC/CPA campaigns alongside website delivery, applying marketing study to business needs.'])]
        if route in ['admin','finance']:
            projects.append(dict(org='MSc research',date='2024',role='',bullets=['Organized interview and policy-document evidence in NVivo; used SPSS in a separate academic survey-analysis project.']))
    skills=r['skills']
    if route=='climate' and j.get('prior_id') not in ['PAST-045','PAST-060'] and j['key']!='researchAd7':skills='NVivo; policy-document analysis; SPSS survey analysis (academic); source and citation checks; Word, Excel and PowerPoint.'
    return dict(label=r['label'],summary=summary,experience=exp,projects=projects,skills=skills)

def letter_content(j):
    route=j['route'];focus=main_focus(j);title=j['title'];employer=j['employer']
    if route=='climate':
        paras=[f'I’m applying for the {title} role. My MSc in Climate Change: Environment, Science & Policy at King’s College London provides a research foundation for {focus}.',
          'For my 9,850-word dissertation, I examined implementation of the UK Blue Belt Programme in St Helena. I combined interviews with government and marine-research stakeholders, policy-document analysis and NVivo to compare perspectives and build an evidence-based argument. The project required clear records and care about what the evidence could support.',
          'At Outlier, I work as a freelance Tier 3 Earth Science Specialist and Senior Reviewer, checking scientific claims and citations against project requirements. I document concerns and explain them to project leads. I would bring these research and communication habits to your team, while learning the role’s specific systems and standards.']
    elif route=='research':
        paras=[f'I’m applying for the {title} position. I would like to bring structured research, careful analysis and clear documentation to {focus}. My background combines a climate-policy MSc with a Marketing Management BA.',
          'My MSc dissertation examined marine-protection governance in St Helena through stakeholder interviews, policy documents and NVivo. In a separate academic project, I used SPSS for demographic cross-tabulations, Pearson chi-square tests and charts from UK climate-attitude survey data, stating the limits of the analysis.',
          'I also review scientific AI content at Outlier, checking claims and sources against project specifications and documenting issues for project leads. These experiences have given me concrete practice in organizing evidence and explaining findings. I would welcome a conversation about how I could support your research work and learn its subject-specific processes.']
    elif route=='content':
        paras=[f'I’m applying for the {title} role. My work combines scientific review and web content, with particular attention to clear instructions and reliable sources. I’m interested in contributing to {focus}.',
          'At Outlier, I work as a freelance Tier 3 Earth Science Specialist and Senior Reviewer. I check scientific claims, citation support and compliance with project specifications, then document issues for project leads. I also run Sahel Futures as an independent, AI-assisted research project, where I develop and edit source-based material on governance and resource politics.',
          'I have built WordPress websites for two established business clients, working from their briefs through content preparation and launch. My MSc dissertation added experience handling a substantial research document and explaining evidence carefully. I would bring that combination of content care and organization to your team.']
    elif route=='marketing':
        paras=[f'I’m applying for the {title} role. My Marketing Management BA and independent business projects provide a practical starting point for {focus}.',
          'I have built WordPress websites for two established business clients, working from the brief through design, content and launch, and have worked on PPC/CPA campaigns. These projects required me to connect the business’s needs with clear content and a finished website. My climate-policy MSc also developed my ability to research unfamiliar subjects and organize evidence.',
          'At Outlier, I review scientific and policy-related AI content against sources and project requirements. I check clarity, document problems and communicate feedback to project leads. I would bring this combination of marketing knowledge, client-project work and careful review to your team, with a willingness to learn its tools and workflows.']
    elif route in ['admin','finance']:
        paras=[f'I’m applying for the {title} position. The work on {focus} calls for habits I use in freelance review and research: following instructions, organizing information and communicating issues clearly.',
          'At Outlier, I check scientific claims, citations and numerical statements against source material and project requirements. I maintain review notes and explain discrepancies to project leads while handling concurrent assignments. My MSc research also required organized interview records, policy-document analysis and careful presentation of findings.',
          'Alongside this work, I have delivered WordPress websites for two established business clients from the initial brief through content and launch. I use Word, Excel and PowerPoint, and bring a Marketing Management BA as well as my MSc. I would welcome the opportunity to support your team’s day-to-day work and learn its specific processes.']
    elif route=='support':
        paras=[f'I’m applying for the {title} role. I would like to bring customer-service experience, clear communication and careful information handling to {focus}.',
          'At Tesco from 2017 to 2019, I handled checkout service, customer questions and stock-related tasks. I have also built WordPress websites for two established business clients, working from their briefs through content and launch. These experiences gave me practice understanding a request and explaining information in a useful way.',
          'In my freelance work at Outlier, I check scientific content against sources and project instructions, document issues and communicate feedback to project leads. I use Word, Excel and PowerPoint and am comfortable learning through detailed instructions. I would bring patience and attention to detail to your team while learning the product and support systems.']
    else:
        paras=[f'I’m applying for the {title} role. My Marketing Management BA, customer-service background and business website projects give me a foundation for {focus}.',
          'I have built WordPress websites for two established business clients, working from their briefs through design, content and launch, and have worked on PPC/CPA campaigns. This experience helps me think about a business’s audience, the questions its customers ask and how to explain an offer clearly. My earlier Tesco work added direct customer-service experience.',
          'At Outlier, I research supporting sources, evaluate scientific claims and communicate concise review findings to project leads. I would bring that preparation and attention to detail to prospect research and follow-up. I’m interested in developing practical sales skills through feedback, consistent work and learning your team’s approach.']
    if j['key']=='new_harper_intern':
        paras=[
         'I’m applying for the trade marketing internship at Harlequin. I want to learn how a book’s positioning becomes a campaign, from audience and influencer research to the practical coordination of assets and advance copies.',
         'My Marketing Management BA is supported by WordPress and PPC/CPA work for two established business clients. I have taken websites from the brief through content and launch. At Outlier, I review scientific material against sources and project instructions, which gives me practice checking details and explaining revisions clearly.',
         'For your reading prompt, my suggested choice is The Sixth Extinction by Elizabeth Kolbert, in narrative nonfiction. I am drawn to the way this kind of writing makes complex environmental evidence accessible through reporting. During the internship, I would like to learn how publishing teams translate that relationship between subject, author and reader into effective trade marketing, and how they judge a campaign’s response.'
        ]
    if j.get('prior_id')=='PAST-100':
        paras[0]='I’m applying for the Editorial Assistant position. I am interested in the coordination that keeps peer review moving: accurate manuscript checks, clear follow-up and reliable records for editors, authors and reviewers.'
        paras[2]='My MSc dissertation required organized stakeholder-interview records, policy-document analysis and careful handling of a substantial research document. I also use Word and have built WordPress sites for two business clients. I would bring attention to instructions and clear communication to editorial administration, while learning your manuscript and support systems.'
    # Every letter is complete, with no placeholders for missing personal facts.
    full='\n\n'.join([f'Hi {employer} team,',*paras,'Kind regards,\nDaniel Spurr'])
    words=len(re.findall(r"\b[\w’'-]+\b",full));assert 100<=words<=200,(j['key'],words)
    assert '—' not in full,j['key']
    return dict(greeting=f'Hi {employer} team,',paragraphs=paras,closing='Kind regards,',name='Daniel Spurr',text=full,word_count=words)

def draw_text(c,x,y,text,font,size,color=INK,align='left'):
    c.setFillColor(color);t=c.beginText();t.setFont(font,size);t.setCharSpace(0)
    if align=='right':x-=pdfmetrics.stringWidth(text,font,size)
    t.setTextOrigin(x,y);t.textLine(text);c.drawText(t)
def para(c,text,x,y,width=WIDTH,style='body'):
    p=Paragraph(esc(text),STYLE[style]);w,h=p.wrap(width,1000);p.drawOn(c,x,y-h);return y-h
def label(c,text,y):
    c.setFillColor(TEAL);t=c.beginText(M,y-9);t.setFont('LibreBold',7.7);t.setCharSpace(.8);t.textLine(text.upper());t.setCharSpace(0);c.drawText(t)
def header(c,label_text):
    draw_text(c,M,734,'Daniel Spurr','News',33)
    t=c.beginText(M,712);t.setFont('LibreBold',8);t.setFillColor(TEAL);t.setCharSpace(1.1);t.textLine(label_text.upper());t.setCharSpace(0);c.drawText(t)
    for i,t in enumerate(['sciencedaniel.ca','danielspurr60@gmail.com','(437) 432-1860','Toronto, ON']):draw_text(c,RIGHT,749-i*12.5,t,'Libre',9.1,MUTED,'right')
    c.linkURL('https://sciencedaniel.ca',(RIGHT-115,745,RIGHT,758),relative=0)
    c.setStrokeColor(INK);c.setLineWidth(1.8);c.line(M,693,RIGHT,693)
def footer(c,kind):
    c.setStrokeColor(RULE);c.setLineWidth(.5);c.line(M,57,RIGHT,57)
    draw_text(c,M,42,'sciencedaniel.ca','Libre',8.2,TEAL)
    draw_text(c,RIGHT,42,kind,'Libre',8.0,MUTED,'right')
def entry(c,e,y):
    date=e.get('date','');space=pdfmetrics.stringWidth(date,'Libre',8.5)+18 if date else 0
    top=y;y=para(c,e['org'],MAIN,y,WIDTH-space,'head')
    if date:draw_text(c,RIGHT,top-10,date,'Libre',8.5,MUTED,'right')
    if e.get('role'):y=para(c,e['role'],MAIN,y-1,style='role')
    y-=4
    for b in e['bullets']:
        draw_text(c,MAIN,y-10,'•','Libre',9,TEAL)
        y=para(c,b,MAIN+11,y,WIDTH-11)-3
    return y
def resume_pdf(path,j,content):
    c=canvas.Canvas(str(path),pagesize=(612,792),pageCompression=1)
    c.setTitle('Daniel Spurr | '+j['employer']+' | '+j['title']+' | Resume');c.setAuthor('Daniel Spurr')
    header(c,content['label']);y=675
    label(c,'Profile',y);y=para(c,content['summary'],MAIN,y,style='summary')-17
    label(c,'Experience',y)
    for i,e in enumerate(content['experience']):y=entry(c,e,y)-(8 if i<len(content['experience'])-1 else 0)
    y-=13;label(c,'Projects',y)
    for i,e in enumerate(content['projects']):y=entry(c,e,y)-(7 if i<len(content['projects'])-1 else 0)
    y-=13;label(c,'Education',y)
    draw_text(c,MAIN,y-10,'King’s College London','LibreBold',10.5)
    draw_text(c,RIGHT,y-10,'Completed 2024 · Award Jan 2025','Libre',8.0,MUTED,'right');y-=16
    y=para(c,'MSc Climate Change: Environment, Science & Policy · Merit',MAIN,y,style='role')-9
    draw_text(c,MAIN,y-10,'University of Greenwich','LibreBold',10.5)
    draw_text(c,RIGHT,y-10,'2023','Libre',8.5,MUTED,'right');y-=16
    y=para(c,'BA (Hons) Marketing Management · 2:1',MAIN,y,style='role')
    y=para(c,'Exchange study: Hochschule München, Germany',MAIN,y-1,style='skills')-16
    label(c,'Skills',y);y=para(c,content['skills'],MAIN,y,style='skills')
    if y<77:raise ValueError(('RESUME OVERFLOW',j['key'],y))
    footer(c,'Resume');c.showPage();c.save();return round(y,2)
def letter_pdf(path,j,content):
    c=canvas.Canvas(str(path),pagesize=(612,792),pageCompression=1)
    c.setTitle('Daniel Spurr | '+j['employer']+' | '+j['title']+' | Cover letter');c.setAuthor('Daniel Spurr')
    header(c,'Application');draw_text(c,RIGHT,670,'13 September 2026','Libre',9,MUTED,'right')
    label(c,'Application',644);y=para(c,j['title'],MAIN,645,style='subject')
    y=para(c,j['employer'],MAIN,y-6,style='role')-24
    y=para(c,content['greeting'],MAIN,y,style='cover')-14
    for p in content['paragraphs']:y=para(c,p,MAIN,y,style='cover')-14
    y=para(c,content['closing'],MAIN,y-2,style='cover')-5
    y=para(c,content['name'],MAIN,y,style='subject')
    if y<77:raise ValueError(('LETTER OVERFLOW',j['key'],y))
    footer(c,'Cover letter');c.showPage();c.save();return round(y,2)

def extra_notes(j):
    key=j['key'];old=j.get('prior_id');parts=[]
    if key.startswith('vosyn_'):
        parts.append('AI tools / models / plans answer: name only the products, model names and subscription tiers you actually use. A safe structure is: “I use [actual tool and plan] for [actual task], then check important claims against original sources.” This personal answer remains yours to complete; it is not in the resume or letter.')
        parts.append('There are multiple distinct Vosyn internships in this batch. Start with the best-fitting two or three rather than sending identical applications across every department. Confirm the paid rate, 520-hour placement, dates and any account-only questions.')
    if key=='new_harper_intern':
        parts.append('PERSONAL CHOICE ASSUMPTION: The letter proposes The Sixth Extinction / Elizabeth Kolbert / narrative nonfiction for the reading prompt. This is a suggested selection at your request, not a verified favourite or a claim that you have read it. Confirm or replace that paragraph before uploading. The publishing-interest and learning-goal paragraphs are complete. A combined two-page application PDF is included.')
    if key=='mkt_wealthsimple':
        parts.append('VIDEO SCRIPT DRAFT (record this yourself and adjust it to your own voice):\n\nHi, I’m Daniel Spurr. I studied Marketing Management at the University of Greenwich and completed an MSc in Climate Change at King’s College London. I’m interested in marketing work that starts with understanding a person’s question and turns that into clear, useful communication.\n\nFor two business clients, I worked on WordPress websites from the brief through design, content and launch, alongside PPC/CPA campaign work. I would use one of those projects to explain the audience, the business goal, the decisions I made and what I would improve. I would distinguish the work I did from any results that I cannot document.\n\nAt Outlier, I review scientific material against sources and project requirements. That work has made checking the evidence a routine part of how I assess content. I would like to bring that habit, my marketing background and a willingness to learn to the rotational programme.\n\nChoose one real client project and add its name or an anonymized description, your specific contribution and any measured results you can substantiate. The video itself has not been created or submitted. Confirm the recent-graduate definition and full work authorization for the January 2027 start and 12-month term.')
    if old=='PAST-071':
        parts.append('CULTURE-IMPACT ANSWER DRAFT: At Outlier, my contribution is to make review feedback concrete and usable. When I identify a scientific claim or citation problem, I explain the issue against the source and the project’s requirements, so the discussion has something specific to work from. I am proud of bringing care and clarity to that process while managing different assignments. I would bring the same approach to a research team: keep useful records, ask when evidence is unclear and share concerns early. This describes an actual review practice; it does not claim a measured change in team culture. Add a specific incident you can personally verify if you have one. Optional video can be omitted. Add your actual LinkedIn URL if requested; none has been invented.')
    if old=='PAST-139':
        parts.append('WHY SALES DRAFT: I want to develop work that combines understanding a business, communicating clearly and following through on a conversation. My marketing degree and website/PPC work give me a starting point in audiences and business needs. I am looking to build practical prospecting skills through training and feedback.\n\nWHY OKTA DRAFT: Identity is a product area where the business problem needs to be explained clearly. I would be interested in learning how Okta helps organizations manage access and then using careful account research to prepare relevant conversations. My experience checking evidence and documenting findings at Outlier would support that preparation.')
    if old in ['PAST-155','PAST-156','PAST-158']:
        parts.append('AI-ASSISTANCE DISCLOSURE DRAFT: I used AI assistance to help organize and edit my application materials. I am responsible for checking the final content and ensuring that it accurately describes my own experience.\n\nConfirm your current and future work-authorization answer; no permanent residence or indefinite authorization has been assumed.')
    if old in ['PAST-035','PAST-066'] or key=='research_18012':parts.append('Any required writing samples or reference contacts must be genuine. A resume/cover pair is included; a missing sample or reference requirement is not silently marked complete.')
    return '\n\n'.join(parts)

def build(start,limit):
    jobs=json.loads((WORK/'packet_jobs.json').read_text());reports=[]
    for j in jobs[start:start+limit]:
        folder=PACK/j['folder'];content=json.loads((folder/'editable_content.json').read_text())
        y1=resume_pdf(folder/'Daniel_Spurr_resume.pdf',j,content['resume']);y2=letter_pdf(folder/'Daniel_Spurr_cover_letter.pdf',j,content['cover_letter'])
        if j.get('application_combined_path') or j.get('combined') or j['key']=='new_harper_intern':
            combo=fitz.open()
            for name in j.get('combined_order',['Daniel_Spurr_resume.pdf','Daniel_Spurr_cover_letter.pdf']):
                d=fitz.open(folder/name);combo.insert_pdf(d);d.close()
            combo.save(folder/'Daniel_Spurr_application.pdf');combo.close()
        reports.append({'id':j['id'],'key':j['key'],'resume_bottom':y1,'cover_bottom':y2,'cover_words':content['cover_letter']['word_count']})
    (WORK/f'pdf_layout_{start:03d}.json').write_text(json.dumps(reports,indent=2));print('Wrote pairs',start+1,'through',min(start+limit,len(jobs)),'lowest resume bottom:',min(r['resume_bottom'] for r in reports))

if __name__=='__main__':
    build(int(sys.argv[1]),int(sys.argv[2]))
