"""Produce 103 truthful, role-specific application pairs in Daniel's supplied design."""
import copy, csv, hashlib, html, json, os, re, shutil, subprocess, sys, zipfile
from collections import Counter
from pathlib import Path
import fitz

ROOT=Path(__file__).resolve().parents[1]
DIST=ROOT/'dist'
BATCH=DIST/'batch_2026-09-26'
QA=ROOT/'authoring/qa_september26'
BATCH.mkdir(exist_ok=True);QA.mkdir(exist_ok=True)
JOBS=json.loads((ROOT/'authoring/september26_selection.json').read_text())
keep_folders={j['folder'] for j in JOBS}
for p in BATCH.iterdir():
    if p.is_dir() and p.name.startswith('S26-') and p.name not in keep_folders:shutil.rmtree(p)

# Reuse the supplied design, not old application text. No old data updater runs.
ns={'__file__':str(ROOT/'authoring/build_september17.py')}
layout=(ROOT/'authoring/build_september17.py').read_text().split('def load_data():')[0]
layout=layout.replace("'17 September 2026'","'26 September 2026'")
exec(compile(layout,'september26_layout','exec'),ns)
from september17_content import entry, outlier, tesco, kfc, websites, dissertation

def research_entry():
    return entry('Sahel Futures','Founder & Editor | Independent research publication','2026 - present',[
        'Research and write source-led analysis of resource politics in West Africa; publish through WordPress.'])

def sourcing():
    return entry('Chinese product sourcing','Personal / commercial project','',[
        'Sourced products through Alibaba and Taobao; negotiated pricing and terms with suppliers through WeChat.'])

def survey():
    return entry('Climate-attitudes survey analysis','Academic project | SPSS','',[
        'Examined demographic patterns using cross-tabulations, Pearson chi-square tests and charts.'])

OUTLIER=[
    'Check scientific AI content against sources, data and citations, identifying unsupported claims and errors.',
    'Explain corrections in written feedback and follow different specifications across concurrent assignments.'
]
LABEL={
'ai':'AI Evaluation & Scientific Review','marketing':'Marketing Research & Digital Content',
'impact':'Social Impact Research & Communications','procurement':'Supplier Research & Business Support',
'research':'Research & Operations Support','writing':'Research, Writing & Editorial Review',
'hr':'People Administration & Communication','technicalmarketing':'Digital Campaigns & Data Analysis',
'medicaladmin':'Research Administration & Document Support','admin':'Office Administration & Client Support',
'support':'Client Support & Digital Projects','staging':'Digital Tools & Stock Handling',
'foodimpact':'Food Service & Sustainability','executive':'Research & Executive Support',
'foodsupervisor':'Food Service & Team Support','foodmanager':'Restaurant Service & Business Study',
'retailsupervisor':'Retail Service & Stock Replenishment','retailmanager':'Retail Operations & Business Study',
'officesupervisor':'Document Review & Operations Support','logistics':'Stock Handling & Project Support'
}

def resume_for(j):
    r=j['route'];focus=j['focus']
    common={'label':LABEL[r],'education':['msc','ba'],'skills':[
        ['Tools','Word, Excel and PowerPoint; WordPress.'],
        ['Working methods','Source checking; clear written feedback; client communication.']]}
    if r in ['ai','writing','impact','research']:
        common.update(summary={
            'ai':'Earth-science specialist and senior reviewer working on freelance AI evaluation since November 2024. Checks factual claims, data and citations and explains corrections in writing. MSc graduate seeking to apply this experience to generalist AI annotation and evaluation.',
            'writing':f'Marketing and climate-policy graduate with source-led writing, AI content review and business website projects. Seeking the {j["title"]} role, with a focus on {focus}.',
            'impact':'Climate-policy MSc and Marketing Management graduate with stakeholder-interview research, source-led writing and business website projects. Seeking to support social-impact partnerships through careful research, clear reporting and practical coordination.',
            'research':'MSc and Marketing Management graduate with experience investigating sources, analysing academic data and documenting findings. Seeking to apply this research discipline to operational problems and practical process improvements.'}[r],
            experience=[outlier(OUTLIER),research_entry()],
            projects=[dissertation()],skills=[
                ['Research','Source verification; policy-document analysis; stakeholder interviews; NVivo.'],
                ['Tools','Word, Excel, PowerPoint and WordPress; academic SPSS.']])
        if r=='writing':common['projects']=[websites(['Built WordPress websites for two businesses, covering client briefs, content, design and launch.'])]
        if r=='ai':common['skills']=[['Evaluation','Factual accuracy; citation checks; written corrections; task-specific review criteria.'],['Research tools','Word, Excel, WordPress; academic NVivo and SPSS.']]
    elif r in ['marketing','technicalmarketing']:
        common.update(summary=f'Marketing Management graduate with WordPress websites and PPC/CPA project work for business clients. Academic research includes survey analysis in SPSS. Seeking the {j["title"]} role, focused on {focus}.',
            experience=[outlier(OUTLIER)],projects=[websites(),survey()],education=['ba','msc'],
            skills=[['Marketing','Client briefs; website content; PPC/CPA campaign work; WordPress.'],['Analysis','Academic SPSS; cross-tabulations and charts; source verification; Excel.']])
    elif r=='procurement':
        common.update(summary=f'Marketing Management graduate with personal/commercial product sourcing through Alibaba and Taobao and supplier negotiation through WeChat. Customer-service and source-review experience support careful communication and checking information. Seeking to contribute to {focus}.',
            experience=[outlier(OUTLIER),tesco()],projects=[sourcing()],education=['ba','msc'],
            skills=[['Supplier work','Product sourcing; comparing information; pricing and terms discussions.'],['Tools and communication','Alibaba, Taobao and WeChat; WordPress; Word, Excel and PowerPoint.']])
    elif r in ['foodsupervisor','foodmanager','foodimpact','retailsupervisor','retailmanager']:
        retail=r.startswith('retail');lead='supervisory' if r.endswith('supervisor') else 'management'
        common.update(summary=f'KFC food-service and Tesco customer-service experience, with a BA in Marketing Management and an MSc. Seeking a first {lead} role focused on {focus}. Brings practical service experience and careful written review from current freelance work.',
            experience=[outlier([OUTLIER[1]]),kfc(),tesco()],projects=[sourcing()],education=['ba','msc'],
            skills=[['Service','Customer enquiries; cash and card payments; stock replenishment.'],['Tools and training','Word, Excel and PowerPoint; Smart Serve completed.']])
        if r=='foodimpact':
            common.update(summary='Food-service experience at KFC, customer service at Tesco and an MSc in Climate Change. Seeking a first restaurant-management role connecting colleague dining with feedback and food-waste reduction. Smart Serve completed; brings research and clear written communication.',
                projects=[dissertation()],education=['msc','ba'])
        if retail:common['experience']=[outlier([OUTLIER[1]]),tesco(),kfc()]
    elif r in ['support','staging']:
        common.update(summary=f'Marketing and MSc graduate with WordPress projects for two business clients, customer service and source-based problem investigation. Seeking the {j["title"]} role, focused on {focus}.',experience=[outlier(OUTLIER),tesco()],
            projects=[websites(['Took two business websites from client brief through WordPress design, content and launch.'])],
            skills=[['Digital work','WordPress; client briefs; documenting issues; explaining written corrections.'],['Practical experience','Customer queries; stock replenishment; cash/card payments; Word and Excel.']])
    else:
        noun={'hr':'people-administration','medicaladmin':'research-administration','admin':'office-administration','executive':'executive-support','officesupervisor':'office-supervision','logistics':'logistics-support'}[r]
        common.update(summary=f'MSc and Marketing Management graduate with source research, document review and customer-service experience. Handles concurrent freelance assignments with distinct requirements. Seeking a {noun} role focused on {focus}.',
            experience=[outlier(OUTLIER),tesco()],projects=[dissertation() if r in ['medicaladmin','executive','hr'] else websites(['Delivered WordPress projects for two business clients, from initial brief through content and launch.'])])
        if r=='logistics':common['projects']=[sourcing()]
        if r in ['admin','hr','officesupervisor']:common['education']=['ba','msc']
    return common

def generic_letter(j):
    r=j['route'];title=j['title'];employer=j['employer'];focus=j['focus']
    start=f"I'm applying for the {title} role at {employer}."
    if r=='admin':
        paras=[start+f' The work on {focus} connects with my experience checking information, writing clearly and responding to customers. I have a Marketing Management BA and an MSc, and I am based in Markham.',
            'At Outlier, I review scientific content against supporting sources and explain corrections in writing while working across different specifications. I have also taken WordPress projects for two business clients from brief to launch. Earlier work at Tesco involved customer queries, payments and stock replenishment. I would bring that attention to detail and practical communication to your office, while learning the systems and procedures specific to the role.']
    elif r=='executive':
        paras=[start+f' Your work on {focus} is where I would bring my strongest skills: finding reliable information, checking details and producing clear written material.',
            'For my MSc dissertation at King’s College London, I completed a 9,850-word governance study using stakeholder interviews, policy documents and NVivo analysis. At Outlier, I now review scientific content and document corrections across assignments with different requirements. I also hold a Marketing Management BA and have completed websites for two business clients. My background is in research and client work; I am looking to apply those skills in executive support and learn your team’s working procedures.']
    elif r in ['marketing','technicalmarketing']:
        paras=[start+f' I have a Marketing Management BA and practical WordPress and PPC/CPA experience with two business clients. That gives me a useful starting point for {focus}.',
            'I took the websites from client brief through design, content and launch. My MSc also involved survey analysis in SPSS, including cross-tabulations and charts, so I can discuss both the creative and analytical parts of my work. At Outlier, I check source material and explain errors in writing. I would bring that checking discipline to campaign information and reporting, and can explain the precise scope of my website and campaign projects at interview.']
    elif r=='procurement':
        paras=[start+f' The emphasis on {focus} connects with my product-sourcing project and business education. I sourced products through Alibaba and Taobao and negotiated pricing and terms with suppliers through WeChat.',
            'That was personal/commercial sourcing rather than a salaried procurement position. It gave me practical experience comparing information and discussing terms with suppliers. I also hold a Marketing Management BA, have customer-service experience at Tesco and review scientific information at Outlier, where I check claims and explain corrections. I would bring careful supplier communication and information handling to the role, while learning your purchasing systems and formal approval processes.']
    elif r in ['foodsupervisor','foodmanager','foodimpact']:
        level='supervisory' if r=='foodsupervisor' else 'management'
        paras=[start+f' I worked in food service at KFC in Dartford from 2020 to 2022 and am looking to move into my first {level} role. Your emphasis on {focus} is the part of the position I would be keen to develop.',
            'At Tesco, I handled customer questions, cash and card payments and stock replenishment. My current freelance work at Outlier requires careful checking and clear written feedback across different assignments. I also have a Marketing Management BA and have completed Smart Serve. I would bring practical customer-service experience, organised communication and a willingness to learn your operating procedures, with a clear understanding that formal staff supervision would be a new responsibility.']
    elif r in ['retailsupervisor','retailmanager']:
        level='supervisory' if r=='retailsupervisor' else 'management'
        paras=[start+f' I have customer-service experience at Tesco in Rochester, where I handled queries, processed payments and replenished stock. I am seeking a first {level} position with a focus on {focus}.',
            'I also worked in KFC food service and completed a BA in Marketing Management. In my current freelance role at Outlier, I check information and explain corrections clearly, often across assignments with different specifications. Those experiences would help me communicate reliably and keep service details accurate. Formal staff management would be a new responsibility, and I would welcome the chance to discuss how my service background could fit your team’s training and expectations.']
    elif r in ['support','staging']:
        paras=[start+f' My background combines WordPress website projects for two businesses, customer service and detailed source review. I would like to apply those skills to {focus}.',
            'The website work covered the client brief, content, design and launch. At Outlier, I investigate claims against source material and explain corrections clearly. Earlier Tesco work involved answering customer questions, handling payments and replenishing stock. I hold a Marketing Management BA and an MSc, and am comfortable learning digital tools. My technical experience comes from those projects rather than an enterprise helpdesk, so I would be pleased to discuss the training and practical skills expected at entry.']
    elif r=='hr':
        paras=[start+f' The focus on {focus} suits my strengths in careful review and clear communication. I have a Marketing Management BA, an MSc and customer-service experience at Tesco and KFC.',
            'At Outlier, I check information against source material and give written feedback while keeping different project requirements in view. My dissertation involved stakeholder interviews and organising qualitative evidence in NVivo. Those experiences would support accurate documents and considerate communication with applicants and colleagues. I am moving into people administration from research and service work, and would bring an organised approach while learning your recruitment systems and employment procedures.']
    elif r=='officesupervisor':
        paras=[start+f' I have a Marketing Management BA and experience reviewing information and explaining corrections at Outlier. I am interested in applying that background to {focus}.',
            'My freelance assignments require me to follow different specifications and communicate findings clearly. I have also completed WordPress projects for two business clients and worked in customer service at Tesco. These experiences have taught me to understand a brief, check details and respond usefully to questions. This would be my first formal supervisory position, so I would welcome a discussion about the team’s expectations and how my review and client-work experience could support its daily work.']
    elif r=='logistics':
        paras=[start+f' The work on {focus} interests me as a route from business study and stock-related service work into logistics support. I hold a Marketing Management BA and an MSc.',
            'At Tesco, I replenished stock, processed payments and answered customer queries. I have also sourced products through Alibaba and Taobao and discussed prices and terms with suppliers through WeChat. My current Outlier work involves checking source information and documenting corrections across concurrent assignments. I would bring careful communication and a habit of checking details to the role. My background does not yet include construction logistics systems, and I would welcome a discussion of the practical experience and training you expect.']
    else:raise ValueError(r)
    return {'greeting':'Hi,','paragraphs':paras,'closing':'Thanks for your time,'}

SPECIAL={
'Cohere':[
    "I'm applying for the Data Annotation Specialist, Generalist role. Since November 2024, I have worked with Outlier as a freelance Tier 3 Earth Science Specialist and Senior Reviewer, checking AI content against sources, data and citations and explaining corrections in writing.",
    'That work requires me to follow task-specific criteria, distinguish supported claims from plausible mistakes and adapt across concurrent assignments. My MSc at King’s College London also involved policy-document research, interviews and qualitative analysis. I would bring that combination of careful reading and consistent written judgement to Cohere’s annotation work. I am based in Markham and can discuss the contractor schedule and the kinds of evaluation tasks I have handled.'
],
'Range':[
    "I'm applying for the Social Impact Coordinator role. My MSc in Climate Change and Marketing Management BA give me a relevant combination of research and communication skills for your partnership research and impact-reporting work.",
    'For my dissertation, I examined Blue Belt governance in St Helena through stakeholder interviews, policy documents and NVivo analysis. I now publish independent, source-led research through Sahel Futures and review scientific content at Outlier, where I check claims and explain corrections. I have also built websites for two business clients. I would bring careful research, clear writing and practical digital experience to the team, while learning the grant-administration and partnership processes specific to the role.'
],
'Clipboard':[
    "I'm applying for the Operations Strategy Associate role. The opportunity to investigate operational problems suits how I work: establish what the evidence says, identify the weak points and explain a practical conclusion.",
    'At Outlier, I check scientific claims against sources and document corrections across assignments with different requirements. My MSc research combined stakeholder interviews, policy documents and NVivo analysis; other academic work used SPSS to examine survey data. I also have a Marketing Management BA and have delivered WordPress projects for two business clients. I would bring that research discipline and experience working from a brief to your operations team, while learning the specific processes and measures used in the assigned area.'
],
'Open Farm':[
    "I'm applying for the People Operations Coordinator role. Your combination of employee records, onboarding and internal communication offers a useful entry point for my background in careful review, customer service and business study.",
    'I hold a Marketing Management BA and an MSc. At Outlier, I review scientific information and communicate corrections clearly while following different project specifications. Earlier work at Tesco and KFC taught me to answer questions and work with colleagues in busy service environments. I have also completed WordPress projects for two businesses, from brief to launch. I would bring an organised approach to people administration and a willingness to learn your HR systems, benefits processes and office routines.'
],
'Flipp':[
    "I'm applying for the Digital Campaign/Performance Marketing Specialist role. I have a Marketing Management BA and practical PPC/CPA campaign experience alongside WordPress projects for two business clients. Your focus on campaign setup, pacing and reporting is a clear next step for that work.",
    'I took the websites from client brief through design, content and launch. My MSc added academic data analysis in SPSS, including cross-tabulations, statistical tests and charts. At Outlier, I check factual claims and document corrections, which reinforces the care I would bring to campaign information and performance reports. I can walk through the exact scope of my campaign projects and discuss how that practical experience fits your team’s requirements.'
],
'StackAdapt':[
    "I'm applying for the Technical Operations Specialist role. I have PPC/CPA campaign experience for business clients, a Marketing Management BA and an MSc involving academic data analysis. I am interested in using that combination to investigate campaign issues and improve operational workflows.",
    'At Outlier, I assess scientific AI content, check supporting evidence and explain corrections. I have also built WordPress websites from client brief to launch and used SPSS for survey analysis. Those projects give me a foundation in working with digital tools and checking information carefully. I would be entering this role from campaign projects and research, with SQL and production ad-operations systems as areas to develop, and would welcome the opportunity to discuss your technical expectations.'
],
'Affirm':[
    "I'm applying for the Copywriter II role. My background includes business website content, independent research writing and scientific AI review. I am interested in making product information clear and useful across the web and customer communications.",
    'I have built WordPress websites for two business clients, covering the brief, content and launch, and hold a Marketing Management BA. At Outlier, I check claims and explain corrections in writing; through Sahel Futures, I research and publish source-led analysis. I would bring careful editing and a strong concern for accuracy to your content team. My direct experience is strongest in web and research writing, and I would welcome a conversation about the product-writing portfolio and review-process experience you need.'
],
'Torstar':[
    "I'm applying for the Public Relations Coordinator role. The mix of background research, briefing materials and media-coverage reporting connects with my Marketing Management BA and my current source-led writing and review work.",
    'At Outlier, I assess scientific content against supporting evidence and explain corrections clearly. Through Sahel Futures, I research and publish independent analysis of resource politics in West Africa. My MSc dissertation also involved stakeholder interviews and policy-document research, and I have completed websites for two business clients. I would bring careful research, concise writing and practical digital experience to your communications team. I can discuss relevant writing examples and the additional PR formats and media tools I would need to develop.'
],
'University Health Network':[
    "I'm applying for the Administrative Assistant I role in the Ajmera Transplant Centre Diabetes Research Program. My MSc research and current document-review work give me relevant experience for careful records, clear communication and work with detailed requirements.",
    'My dissertation at King’s College London combined stakeholder interviews, policy documents and NVivo analysis. At Outlier, I check scientific information against sources and explain corrections while handling concurrent assignments. I also have a Marketing Management BA and customer-service experience at Tesco. I would bring an organised approach to study-visit administration and written materials. I would need training in your clinical systems and sample-shipping procedures, and would be pleased to discuss how my research and service background fits the team.'
],
'Fairmont Royal York':[
    "I'm applying for the Assistant Manager, Colleague Restaurant role. I have food-service experience from KFC and an MSc in Climate Change, so your combination of colleague dining, feedback and food-waste reduction particularly interests me.",
    'At Tesco, I handled customer queries, payments and stock replenishment. I have also completed Smart Serve and hold a Marketing Management BA. My research and current Outlier review work require me to check evidence and communicate findings clearly, which I would bring to understanding colleague feedback and tracking improvement work. This would be my first restaurant-management position. I would welcome a discussion about how my service experience and environmental study could support the team, and the leadership training you would expect.'
],
'Extendicare / SGP':[
    "I'm applying for the Procurement Coordinator role. Your combination of supplier information, member support and digital catalogue work fits several parts of my background: a Marketing Management BA, customer service and WordPress projects for two business clients.",
    'I have also sourced products through Alibaba and Taobao and negotiated pricing and terms through WeChat as a personal/commercial project. At Outlier, I check scientific information and explain corrections in writing, which would support careful handling of supplier and product records. My website work covered the client brief, content and launch. I would bring that mix of communication, sourcing and digital experience to SGP while learning your formal procurement processes and business systems.'
],
'Levata Canada':[
    "I'm applying for the Staging Technician role in Markham. My background includes Tesco stock replenishment and customer service, WordPress projects for two businesses, and detailed information review at Outlier. I would like to apply those skills to accurate kitting, device preparation and records.",
    'At Tesco, I also handled customer queries and payments. My current freelance review work requires me to follow specific instructions, check details and explain errors clearly. I have a Marketing Management BA and an MSc and have learned several digital tools through project work. NetSuite and production device imaging would be new to me, so I would welcome a discussion about the practical training and entry-level skills you expect for this role.'
]
}

def evidence_for(j):
    r=j['route']
    if r=='procurement':return 'BA Marketing Management; personal/commercial Alibaba/Taobao sourcing and WeChat supplier negotiation; WordPress business projects; Tesco customer service; Outlier review.'
    if r in ['foodsupervisor','foodmanager','foodimpact']:return 'KFC Team Member, 2020–2022; Tesco customer queries, payments and stock replenishment; BA Marketing Management; Smart Serve; Outlier written review. No prior team-management claim.'
    if r.startswith('retail'):return 'Tesco Customer Assistant, 2017–2019; KFC service; BA Marketing Management; Outlier written review. No prior retail-management claim.'
    if r in ['marketing','technicalmarketing','writing']:return 'BA Marketing Management; two WordPress business websites and PPC/CPA work; academic SPSS; Outlier source and citation checks; Sahel Futures independent writing where included.'
    if r in ['ai','research','impact']:return 'Outlier freelance AI review since November 2024; MSc dissertation using interviews, policy documents and NVivo; Sahel Futures independent research writing.'
    return 'Outlier source review and written corrections; BA Marketing Management; MSc research; Tesco customer service; two business website projects. No specialist systems or management tenure invented.'

def notes(j):
    return f'''# {j['id']} · {j['employer']} · {j['title']}

Prepared 26 September 2026. **Private preparation notes: do not attach to an employer application.**

Decision: **{j['priority']}**. Priority {j['priority_score']}/100; hiring fit {j['fit_score']}/100. These are relative judgements, not offer probabilities.

## Source and timing

{j['url']}

Requisition: {j.get('requisition') or j['source_record']}. Deadline: {j.get('deadline') or 'Not stated; recheck live advert'}.

{j['source_status']}

## Job and practical terms

{j['duties']}

{j['requirements']}

{j['location']} · {j['mode']}. {j['pay']}

{j.get('salary_basis','Base pay and currency as stated. Annual equivalents are comparisons, not guaranteed earnings.')}

{j.get('transport_note','Check exact attendance and transit from Markham.')}

## Why this lead / gaps

{j['evidence']}

{j['gap']}

{j['teer_note']}

## Before submitting

{j['application_note']}

Use the resume and cover PDF only after checking the advert and its requirements. Answer screening questions using actual experience, current permit conditions and expiry dates. The forms have not been completed and nothing has been submitted.

The employer-facing documents use the supplied contact details and omit Cineplex, disputed XOYO dates and unverified publication credit. Project work is labelled as project work. No staff-management, trade certification, driving licence, clinical training or enterprise-system proficiency has been invented.
'''

qa=[]
for n,j in enumerate(JOBS):
    if n in [50,100]:
        subprocess.run([os.environ['CODEX_PRIMARY_RUNTIME_NODE'],'/root/.codex/skills/builtins/pdf/container_tools/mark_artifact_operation_started.mjs','--operation-kind','create','--expected-output-count',str(min(100,2*(len(JOBS)-n))),'--output-format','pdf'],check=True)
    j['resume']=resume_for(j)
    j['letter']={'greeting':'Hi,','paragraphs':SPECIAL[j['employer']],'closing':'Thanks for your time,'} if j['employer'] in SPECIAL else generic_letter(j)
    j['evidence']=evidence_for(j)
    j['gap']=j['gap'].strip()
    # Keep the substantive letters concise, without shrinking typography.
    words=len(re.findall(r"\b[\w’'-]+\b",' '.join(j['letter']['paragraphs'])))
    assert 100<=words<=160,(j['id'],words)
    j['letter_words']=words
    folder=BATCH/j['folder'];folder.mkdir(exist_ok=True)
    rb=ns['resume'](folder/'Daniel_Spurr_resume.pdf',j)
    lb=ns['cover_letter'](folder/'Daniel_Spurr_cover_letter.pdf',j)
    for k,name in [('resume_path','Daniel_Spurr_resume.pdf'),('letter_path','Daniel_Spurr_cover_letter.pdf'),('notes_path','PRIVATE_PREPARATION_NOTES.md'),('packet_zip_path','Daniel_Spurr_application_pair.zip')]:
        j[k]=f'batch_2026-09-26/{j["folder"]}/{name}'
    (folder/'PRIVATE_PREPARATION_NOTES.md').write_text(notes(j))
    with zipfile.ZipFile(folder/'Daniel_Spurr_application_pair.zip','w',zipfile.ZIP_DEFLATED) as z:
        for name in ['Daniel_Spurr_resume.pdf','Daniel_Spurr_cover_letter.pdf']:z.write(folder/name,name)
    texts=[]
    for kind in ['resume','cover_letter']:
        doc=fitz.open(folder/f'Daniel_Spurr_{kind}.pdf')
        assert len(doc)==1,(j['id'],kind,len(doc))
        txt=doc[0].get_text();assert 'Daniel Spurr' in txt and len(txt)>650
        assert not any(x in txt for x in ['Cineplex','XOYO','—'])
        # All physical text remains inside the page, including the footer margin.
        for b in doc[0].get_text('blocks'):
            assert b[0]>=40 and b[2]<=573 and b[1]>=20 and b[3]<=756,(j['id'],kind,b[:4])
        texts.append(txt)
        if n in [0,1,2,3,5,10,20,44,70,100]:
            doc[0].get_pixmap(matrix=fitz.Matrix(1.5,1.5)).save(QA/f'{j["id"]}_{kind}.png')
    qa.append({'id':j['id'],'resume_bottom':rb,'letter_bottom':lb,'letter_words':words,'resume_text_sha':hashlib.sha256(texts[0].encode()).hexdigest()})

data=json.loads((DIST/'data.js').read_text().split('=',1)[1].strip().rstrip(';'))
before={k:hashlib.sha256(json.dumps(v,sort_keys=True).encode()).hexdigest() for k,v in data.items() if isinstance(v,list) and k!='september26'}
data['september26']=JOBS
data['meta'].update(last_updated='2026-09-26',september26_count=len(JOBS),september26_pairs=len(JOBS),september26_consider=sum(j['priority']=='Consider' for j in JOBS),september26_verify=sum(j['priority']=='Verify first' for j in JOBS),september26_stretch=sum(j['priority']=='Stretch' for j in JOBS))
for k,h in before.items():assert hashlib.sha256(json.dumps(data[k],sort_keys=True).encode()).hexdigest()==h,k
(DIST/'data.js').write_text('window.CAREER_DATA = '+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';\n')
(ROOT/'authoring/september26_complete.json').write_text(json.dumps(JOBS,ensure_ascii=False,indent=2))

fields=['id','employer','title','location','mode','pay','salary_floor','salary_ceiling','deadline','priority','fit_score','career_score','priority_score','noc','teer','gap','url','resume_path','letter_path']
with (BATCH/'APPLICATION_INDEX.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(JOBS)
counts=Counter(j['priority'] for j in JOBS)
readme=f'''# Daniel Spurr · New search · 26 September 2026

103 new leads, 103 tailored one-page resumes and 103 short cover letters. Nothing submitted.

## Review order

The dashboard ranks this batch using 60% documented hiring fit, 25% career direction and 15% practical fit. Scores are comparisons, not offer probabilities.

- {counts['Consider']} closer matches marked Consider.
- {counts['Verify first']} leads with specific conditions or experience requirements to verify.
- {counts['Stretch']} selective stretches, including first supervisory and management applications.

The 103 total is a researched lead count, not a claim that 103 employers have confirmed eligibility. Many of the wider office and management options require employer acceptance of transferable experience. The full gap is shown for every role.

## Search and deduplication

Research covered direct employer/ATS catalogues, current Job Bank adverts and operations employers. The final batch contains 90 employer-posted Job Bank adverts and 13 direct employer/ATS adverts. Each has its own source link and was checked on 26 September. Requisition, URL, employer and title were compared with 1,402 recovered prior records, including earlier screening decisions. Separate Michel's Bakery Cafe floor-manager adverts have separate requisitions and locations; they are not extra copies of one advert.

One Clipboard advert is ongoing recruitment. Cohere is a part-time independent-contractor opportunity with NOC/TEER unconfirmed. Levata's TEER is tentative because the role mixes device configuration and warehouse kitting. All other NOC assessments are provisional duty or employer-code assessments, not immigration guarantees.

## Preferences used

The latest broad instruction was skilled TEER 0–3 work across sectors, with ESG first. The $60,000 preference is displayed without silently excluding every lower-paid skilled entry route. No SDR or cold-calling role is included. Store roles concern operations/supervision; verify any individual sales expectations. Driver-licence requirements, mandatory unheld credentials, mandatory French, inaccessible western FIFO hubs and duplicate records were excluded from this batch. No new unconditional FIFO route was established.

Toronto, Markham, nearby requested municipalities and Canada-eligible remote work were retained. A municipality match does not establish a workable commute: exact routes, shift times and multiple-site assignments still need confirmation.

## Pay and documents

Hourly annual equivalents use stated weekly hours and 52 weeks; biweekly hours are halved. Weekly salary is multiplied by 52. Bonus is excluded. Clipboard's USD range is not converted or placed in the CAD salary filter. Cohere's estimate uses 16 contractor hours a week and is not full-time employee pay.

Every role folder contains Daniel_Spurr_resume.pdf, Daniel_Spurr_cover_letter.pdf and private preparation notes. The main ZIP contains the PDFs and notes; each dashboard Download pair contains only the two employer-facing PDFs. Letters are {min(j['letter_words'] for j in JOBS)}–{max(j['letter_words'] for j in JOBS)} words before greeting/sign-off. Both documents use the supplied Newsreader/Libre Franklin design, selectable text and the supplied contact details.

Facts are limited to the recovered evidence: Outlier freelance review; Sahel Futures independent research; MSc and BA study; two business website clients and PPC/CPA work; personal/commercial Chinese sourcing; Tesco; KFC; Smart Serve. No managerial tenure, field/lab work, advanced software proficiency, licence or publication credit has been invented. Cineplex and disputed XOYO dates remain omitted.

The existing dashboard records and tracking identities are unchanged. New roles start Prepared. Review documents and conditions before submitting; then mark Applied yourself.
'''
(BATCH/'README.md').write_text(readme)
zip_path=DIST/'Daniel_Spurr_Applications_2026-09-26.zip'
with zipfile.ZipFile(zip_path,'w',zipfile.ZIP_DEFLATED) as z:
    for p in sorted(BATCH.rglob('*')):
        if p.is_file() and p.suffix!='.zip':z.write(p,p.relative_to(BATCH))
report={'roles':len(JOBS),'pdfs':206,'all_one_page':True,'letter_words':[min(x['letter_words'] for x in qa),max(x['letter_words'] for x in qa)],'minimum_resume_bottom':min(x['resume_bottom'] for x in qa),'preserved_arrays':before,'zip_bytes':zip_path.stat().st_size,'checks':qa}
(QA/'report.json').write_text(json.dumps(report,indent=2))
print(json.dumps({k:v for k,v in report.items() if k not in ['checks','preserved_arrays']},indent=2))
