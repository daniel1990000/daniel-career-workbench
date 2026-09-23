import copy
import hashlib
import importlib.util
import inspect
import json
import re
import shutil
import sys
import zipfile
from pathlib import Path

import fitz
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
PACK = DIST / "packets"
QA = ROOT / "authoring" / "qa_sahel_futures"
QA.mkdir(exist_ok=True)
PACK.mkdir(exist_ok=True)
sys.path.insert(0, str(ROOT / "authoring"))

from september17_content import CONTACT, EDUCATION, entry, outlier, dissertation

spec = importlib.util.spec_from_file_location("layout17", ROOT / "authoring" / "build_september17.py")
layout = importlib.util.module_from_spec(spec)
spec.loader.exec_module(layout)
cover_source = inspect.getsource(layout.cover_letter).replace(
    "'17 September 2026'", "'23 September 2026'"
)
exec(compile(cover_source, str(ROOT / "authoring" / "build_september17.py"), "exec"), layout.__dict__)

def para_entry(org, role, date, bullets):
    return entry(org, role, date, bullets)

def sahel_project():
    return para_entry(
        "Sahel Futures | Independent research project",
        "Founder and Editor",
        "2026 - present",
        [
            "Research and publish independent analysis on power, conflict, resources and movement in the Sahel.",
            "Maintain a transparent source trail and research notes; edit public-facing articles for evidence, clarity and context.",
        ],
    )

def outlier_research():
    return outlier([
        "Review Earth science content against source material and project requirements; check claims, citations and numerical consistency.",
        "Record specific issues and explain corrections to project leads across assignments with changing specifications.",
    ])

def research_resume(label, summary, skills, include_client=False):
    projects = [sahel_project(), dissertation([
        "Completed a 9,850-word study of Blue Belt governance in St Helena using stakeholder interviews, policy documents and NVivo.",
    ])]
    experience = [outlier_research()]
    if include_client:
        experience.append(para_entry(
            "Business website projects", "Freelance client work", "",
            ["Built WordPress websites for two established businesses from client briefs through design, content and launch."],
        ))
    return {
        "label": label,
        "summary": summary,
        "experience": experience,
        "projects": projects,
        "education": ["msc", "ba"],
        "skills": skills,
    }

jobs = [
    {
        "key": "sahara_research_assistant_remote",
        "id": "SFR26-001",
        "employer": "The Sahara Centre",
        "title": "Research Assistant - Remote",
        "url": "https://saharacentre.org/careers/",
        "location": "Remote, worldwide",
        "mode": "Fixed term; 3 or 6 months; virtual check-ins during Lagos working hours",
        "pay": "Not posted; advert requests salary expectations. Volunteer offer included in draft; acceptance and terms unconfirmed.",
        "deadline": None,
        "source_status": "Official careers page; open until filled",
        "source_type": "Direct employer careers page",
        "lane": "Africa, migration & policy research",
        "priority": "Start here",
        "fit_score": 82,
        "career_score": 90,
        "practical_score": 75,
        "requirements": "Recent Master's degree or PhD candidacy; strong Bachelor's candidates considered. Research/writing output and basic research/source evaluation. Remote applicants worldwide.",
        "assets": "Thesis or prior research output; interest in African development and indigenous knowledge.",
        "duties": "Literature review, background research, data support, drafting, source tracking and documentation for research outputs.",
        "gap": "Good methods and writing match through the MSc dissertation and Sahel Futures. Direct African development research and indigenous-knowledge scholarship are limited; the centre asks for salary expectations, and volunteer terms are not confirmed.",
        "evidence": "Sahel Futures public research and editing; MSc stakeholder interviews, policy-document analysis and NVivo; Outlier source and citation review.",
        "noc": "41201",
        "teer": 1,
        "noc_confidence": "Tentative",
        "teer_note": "Research-assistant duties appear consistent with social science research-assistant work; employer classification and Canadian immigration eligibility are not established.",
        "form_note": "Official advert is open until filled. It asks for a CV, letter, preferred availability of three or six months, and salary expectations. This draft offers volunteer work; the Centre has not confirmed that arrangement.",
        "application_note": "Review the volunteer wording, select a realistic duration, and ask about scope, supervision, expenses, time commitment, publication credit and any stipend before sending.",
        "next_action": "Review the draft terms and availability, then use the official careers page.",
        "new_vacancy": True,
        "decision": "Consider",
        "eligibility": "Consider",
        "source_urls": ["https://saharacentre.org/careers/"],
        "resume": research_resume(
            "Sahel Research & Editorial Support",
            "Climate-policy MSc graduate and independent Sahel researcher with experience reviewing scientific sources, conducting qualitative research and editing public-facing analysis.",
            [
                ("Research", "Literature review; source and citation checking; stakeholder interviews; policy-document analysis; NVivo."),
                ("Writing and publishing", "Research synthesis; evidence-led editing; WordPress; clear public-facing writing."),
                ("Tools", "Microsoft Word, Excel and PowerPoint; SPSS academic survey analysis."),
            ],
        ),
        "letter": {
            "greeting": "Hello Sahara Centre team,",
            "paragraphs": [
                "I am applying for the remote Research Assistant role. My climate-policy MSc and independent Sahel Futures project have given me practice researching complex regional issues, tracking evidence and editing analysis for a public audience.",
                "For my MSc dissertation, I combined stakeholder interviews with policy-document analysis and NVivo coding in a 9,850-word study. At Outlier, I review Earth science content against sources, check citations and explain corrections. Sahel Futures adds current independent research and editorial work on conflict, resources and movement in the Sahel.",
                "I would value the chance to support your literature reviews, source records and research drafts. I am open to contributing on a volunteer basis if that arrangement is useful to the Centre. I understand the posting asks for salary expectations and a three- or six-month availability period, so I would welcome agreement on scope and terms before confirming a commitment.",
            ],
            "closing": "Thank you for considering my interest.",
        },
        "documents": True,
    },
    {
        "key": "mpi_associate_policy_analyst_global",
        "id": "SFR26-002",
        "employer": "Migration Policy Institute",
        "title": "Associate Policy Analyst - Global Program",
        "url": "https://www.migrationpolicy.org/about/work-with-us/careers",
        "location": "Washington, DC; worldwide remote considered",
        "mode": "Full-time",
        "pay": "$62,000-$67,000 USD starting range for U.S.-based hires; remote Canadian terms to be agreed",
        "deadline": "2026-09-30",
        "source_status": "Official careers page; applications due 5 p.m. ET, September 30, 2026",
        "source_type": "Direct employer careers page",
        "lane": "Africa, migration & policy research",
        "priority": "Stretch",
        "fit_score": 58,
        "career_score": 95,
        "practical_score": 90,
        "requirements": "Master's plus 3-5 years of direct experience or equivalent; rigorous primary/secondary research, comparative analysis and sharp policy writing. Worldwide remote considered.",
        "assets": "Migration policy, country expertise outside the U.S., especially Africa, Latin America or Europe; quantitative analysis.",
        "duties": "Empirical and comparative migration policy research, policy writing, project support and convening.",
        "gap": "Strong subject and writing direction through Sahel Futures and the MSc, but the stated 3-5 years of direct experience in migration policy is not established. The Sahel project is recent and independent; it should not be presented as years of professional migration-policy work.",
        "evidence": "Independent Sahel policy analysis; MSc climate and policy training; dissertation interviews and NVivo; ongoing scientific source review.",
        "noc": "41403",
        "teer": 1,
        "noc_confidence": "Tentative",
        "teer_note": "Policy research and analysis duties suggest social policy researchers/consultants; exact classification depends on assigned duties and employer wording.",
        "form_note": "The employer says remote work worldwide will be considered for the right candidate. A 1,000-word writing sample on an immigration policy topic is required; AI tools are permitted if disclosed.",
        "application_note": "Review the full set before sending. The writing sample is a research-backed draft with an AI-use disclosure and sources; check its claims, citations, and voice. Include the required subject line and say you found the vacancy on the Career GPT site.",
        "next_action": "Review the stretch assessment and writing sample promptly; deadline is September 30 at 5 p.m. ET.",
        "new_vacancy": True,
        "decision": "Verify first",
        "eligibility": "Verify first",
        "source_urls": ["https://www.migrationpolicy.org/about/work-with-us/careers"],
        "resume": research_resume(
            "Migration Policy & Regional Research",
            "Climate-policy MSc graduate and independent Sahel researcher. Brings source-led regional analysis, qualitative research training and experience checking scientific evidence and written claims.",
            [
                ("Policy research", "Comparative policy-document analysis; literature review; stakeholder interviews; NVivo."),
                ("Regional research", "Independent Sahel analysis on power, conflict, resources and movement; source tracking and editorial review."),
                ("Evidence review", "Scientific claim and citation checks; numerical consistency; SPSS academic survey analysis."),
            ],
        ),
        "letter": {
            "greeting": "Dear Global Program team,",
            "paragraphs": [
                "I am applying for the Associate Policy Analyst role. My MSc in climate policy and Sahel Futures research have led me to questions about how conflict, environmental change and regional policy shape movement and protection.",
                "I founded Sahel Futures as an independent research project, where I publish source-led analysis and edit material for clarity and context. My MSc dissertation combined stakeholder interviews, NVivo coding and policy-document analysis. In my current Outlier work, I review Earth science material against its sources and explain corrections to project leads.",
                "I would bring careful research practice, regional curiosity and clear writing to the Global Program’s comparative work. I recognize that the posting asks for three to five years of direct experience; my documented migration-policy experience is more limited, and Sahel Futures is recent independent work. I would welcome consideration on the strength of my research foundation and relevant writing sample.",
            ],
            "closing": "Thank you for your consideration.",
        },
        "documents": True,
    },
    {
        "key": "carleton_cipser_policy_analyst_volunteer",
        "id": "SFR26-003",
        "employer": "NC-CIPSeR, Carleton University",
        "title": "Policy Analyst - Volunteer / Applied Research",
        "url": "https://carleton.ca/cipser/opportunities/policy-analyst/",
        "location": "Ottawa, ON; remote opportunities available",
        "mode": "Volunteer/fellowship; flexible; 12-18 months recommended",
        "pay": "Unpaid volunteer / fellowship role",
        "deadline": None,
        "source_status": "Official opportunity page; rolling applications",
        "source_type": "Direct university opportunities page",
        "lane": "Policy research & knowledge mobilization",
        "priority": "Optional volunteer",
        "fit_score": 73,
        "career_score": 55,
        "practical_score": 75,
        "requirements": "Degree or equivalent in public policy, international affairs, political science, security studies or related field; strong research, analysis and writing.",
        "assets": "Canadian critical-infrastructure, national-security or emergency-management familiarity; Canadians and permanent residents receive priority.",
        "duties": "Policy research, literature review, governance and legislation analysis, threat/hazard profiles, policy briefs and research documentation.",
        "gap": "Methods and policy writing transfer from the MSc and Sahel Futures, but Canadian critical-infrastructure and emergency-management expertise is not established. The role is unpaid and recommends a 12-18 month commitment; confirm eligibility and capacity.",
        "evidence": "Independent policy-research publishing; MSc policy-document analysis and stakeholder interviews; source checking and clear written feedback.",
        "noc": None,
        "teer": None,
        "noc_confidence": "Not assessed",
        "teer_note": "Volunteer applied-research role; no employment classification assessed.",
        "form_note": "The page identifies the opportunity as volunteer/fellowship/applied research and accepts applications on a rolling basis. The portal requests a CV, references and short interest answers.",
        "application_note": "Unpaid and long-term. Canadians and permanent residents are given priority; confirm whether your current status is eligible before preparing references.",
        "next_action": "Decide whether a second unpaid commitment is practical; if so, confirm eligibility and prepare reference contacts.",
        "new_vacancy": True,
        "decision": "Consider",
        "eligibility": "Verify first",
        "source_urls": ["https://carleton.ca/cipser/opportunities/policy-analyst/"],
        "resume": research_resume(
            "Policy Research & Evidence Review",
            "Climate-policy MSc graduate and independent policy researcher with qualitative research, stakeholder interview and scientific source-review experience.",
            [
                ("Policy research", "Policy-document analysis; literature review; stakeholder interviews; NVivo."),
                ("Research communication", "Evidence-led writing; source trails; editorial review; clear findings and limitations."),
                ("Tools", "Microsoft Word, Excel and PowerPoint; SPSS academic survey analysis."),
            ],
        ),
        "letter": {
            "greeting": "Dear NC-CIPSeR team,",
            "paragraphs": [
                "I am interested in the Policy Analyst volunteer opportunity, particularly its applied research and knowledge-mobilization work. I completed an MSc in Climate Change: Environment, Science & Policy and now maintain Sahel Futures, an independent research project that publishes analysis on regional conflict, resources and governance.",
                "My dissertation examined Blue Belt governance in St Helena through stakeholder interviews, policy documents and NVivo coding. At Outlier, I check scientific information against sources and explain corrections in writing. Those experiences have taught me to document evidence and distinguish supported conclusions from unresolved questions.",
                "I would like to contribute to literature reviews, governance analysis and clear policy outputs while learning more about Canada’s critical-infrastructure and resilience frameworks. I am based in Markham and can consider remote participation. I understand this is an unpaid opportunity with a 12-to-18-month commitment recommended, and would confirm my eligibility and capacity before accepting an assignment.",
            ],
            "closing": "Thank you for considering my interest.",
        },
        "documents": True,
    },
    {
        "key": "mpi_spring_2027_young_scholars",
        "id": "SFR26-004",
        "employer": "Migration Policy Institute",
        "title": "Young Scholars Program - Spring 2027 Research Internship",
        "url": "https://www.migrationpolicy.org/about/work-with-us/internships",
        "location": "Remote worldwide or in person",
        "mode": "Four months; January-April 2027; full- or part-time",
        "pay": "$1,472 USD biweekly for full-time interns; prorated for part-time",
        "deadline": "2026-10-15",
        "source_status": "Official internship page; applications due October 15, 2026",
        "source_type": "Direct employer internship page",
        "lane": "Africa, migration & policy research",
        "priority": "Manual application",
        "fit_score": 78,
        "career_score": 88,
        "practical_score": 90,
        "requirements": "At least junior in college or a college graduate; excellent oral and written communication. Remote applicants may live and work outside the U.S.",
        "assets": "Research internships in International Migration or Refugee and Forced Displacement Initiative.",
        "duties": "Qualitative or quantitative research and policy analysis, literature summaries, paper drafts, event summaries and light administration.",
        "gap": "MSc, Sahel Futures and research methods are relevant. MPI explicitly prohibits AI tools from writing or substantially revising internship application materials; no documents are prepared here.",
        "evidence": "Graduate research training; independent Sahel writing; dissertation interviews and policy analysis; source review.",
        "noc": None,
        "teer": None,
        "noc_confidence": "Not assessed",
        "teer_note": "Student internship; employment classification not assessed.",
        "form_note": "MPI requires authentic application writing without AI authorship or substantial AI revision. Upload a CV/resume, cover letter, writing sample of up to five pages, transcripts, and complete its online form.",
        "application_note": "Choose International Migration or Refugee and Forced Displacement Initiative. Draft all submitted prose yourself. The program page lists remote international participation and a stipend.",
        "next_action": "If interested, prepare the materials yourself and submit them by October 15, 2026.",
        "new_vacancy": True,
        "decision": "Consider",
        "eligibility": "Consider",
        "source_urls": ["https://www.migrationpolicy.org/about/work-with-us/internships"],
        "documents": False,
    },
    {
        "key": "riskline_junior_analyst_expression_of_interest",
        "id": "SFR26-005",
        "employer": "Riskline",
        "title": "Expression of Interest: Junior Analyst",
        "url": "https://riskline.com/job/expression-of-interest-junior-analyst/",
        "location": "Remote; regional team location rules apply",
        "mode": "Fixed schedule aligned with local business hours; some weekends",
        "pay": "Competitive salary and commission mentioned; amount not stated",
        "deadline": None,
        "source_status": "Talent-pool expression of interest; employer says it may not be hiring",
        "source_type": "Direct employer careers page",
        "lane": "Africa, migration & policy research",
        "priority": "Verify first",
        "fit_score": 58,
        "career_score": 80,
        "practical_score": 50,
        "requirements": "Strong background in international relations, political science or security studies; polished English reporting; OSINT and social-media research; remote fixed schedule.",
        "assets": "Postgraduate degree; regional political and security knowledge; spreadsheets and databases.",
        "duties": "Monitor political and security developments and produce country and city risk reports for travel-risk clients.",
        "gap": "Sahel Futures and scientific source-review work offer relevant regional research habits, but security studies, demonstrated OSINT/social-media research and travel-risk reporting are not established. The page says there may be no current opening.",
        "evidence": "Sahel Futures regional analysis; source and citation checks at Outlier; MSc climate-policy research.",
        "noc": None,
        "teer": None,
        "noc_confidence": "Not assessed",
        "teer_note": "Talent-pool expression of interest rather than a confirmed vacancy; no employment classification assessed.",
        "form_note": "The employer describes this as an expression of interest and may not be hiring. The page lists an AMER team, but its region selector lists only Europe, Middle East and North Africa. Confirm whether a Canada-based candidate can submit for the AMER team.",
        "application_note": "No resume or cover letter prepared. Resolve the region-form mismatch and confirm weekend availability before deciding whether a talent-pool submission is worthwhile.",
        "next_action": "Check the application form's regional choices and decide whether you want to join a talent pool.",
        "new_vacancy": True,
        "decision": "Verify first",
        "eligibility": "Verify first",
        "source_urls": ["https://riskline.com/job/expression-of-interest-junior-analyst/"],
        "documents": False,
    },
]

def make_folder(job):
    folder = PACK / (job["id"].lower() + "-" + re.sub(r"[^a-z0-9]+", "-", (job["employer"] + "-" + job["title"].split(" - ")[0]).lower()).strip("-"))
    folder.mkdir(parents=True, exist_ok=True)
    return folder

def sample_body():
    return [
        "Mauritania’s response to refugees from Mali shows why protection policy should connect asylum systems to ordinary public services. Humanitarian assistance remains essential, but long displacement also places pressure on schools, clinics, water systems and local livelihoods. A durable response therefore needs to include refugees and host communities in the same planning framework while preserving individual protection rights.",
        "The scale is substantial. UNHCR’s February 2026 country factsheet reports that Hodh Chargui hosts more than 290,000 Malian refugees, including about 120,000 people in Mbera camp and more than 170,000 across over 70 villages. The country factsheet says Mauritania’s total refugee and asylum-seeker population has surpassed 300,000. These figures should be read with care: humanitarian estimates and administrative registrations describe different populations, and neither should be treated as a precise count of every person needing support.",
        "The settlement pattern matters for policy. Assistance organized around a camp alone will miss people living in surrounding villages, while a refugee-only programme can overlook the pressure that new arrivals place on services used by Mauritanian neighbours. UNHCR’s response model already emphasizes community engagement and area-based support, and Mauritania has progressively included refugees in national health, education and social-protection systems. The policy challenge is to make those commitments usable at the local level.",
        "Mauritania should strengthen a predictable, displacement-sensitive social-protection pathway in Hodh Chargui. The first step is to connect refugee registration and vulnerability assessment with the government’s existing social registry and adaptive social-protection systems. This does not mean making refugee status a condition for all assistance. It means allowing relevant agencies, under clear data safeguards, to identify households at risk, coordinate referrals and direct support to areas where both refugees and hosts face pressure.",
        "The model has a foundation. The World Bank’s Sahel Adaptive Social Protection work describes how Mauritania’s social registry, payment mechanism and safety-net programmes have been adopted by humanitarian actors to channel assistance. That experience can reduce parallel systems, but integration should be gradual. A registry is only useful when people can enter it safely, data remain current and an appeal route exists for households omitted or misclassified.",
        "A practical design would have three linked parts. First, maintain an asylum and documentation track that protects access to territory and individual case review. Second, offer a shared local-services package in high-arrival communes: primary health care, school access, water, nutrition support and livelihood referrals. Third, use temporary cash or other assistance to respond to measurable shocks, with eligibility based on transparent vulnerability criteria rather than nationality alone. Refugees may still need targeted protection services that universal programmes cannot provide.",
        "This approach needs safeguards. Participation in a social registry should not expose a person’s location or status to actors who could use the information to restrict movement or return people to danger. Agencies should collect only necessary data, explain its use, restrict access and provide a complaint channel. Registration must remain separate from asylum decisions. Local authorities and trusted community organizations should help communicate the process, but they should not be made responsible for determining refugee status.",
        "Fairness also requires looking at the needs of host communities. When clinics, classrooms and water points are under-resourced, adding people to an unchanged system can intensify competition. Funding should therefore follow population and service pressure, not only registered refugee totals. A simple local dashboard could combine verified registration data with service capacity, school attendance, clinic use, water availability and community feedback. These indicators should inform budgets, not become a new surveillance tool.",
        "Climate and mobility analysis can improve preparedness, provided policy does not collapse different causes of movement into one category. People fleeing persecution or conflict require protection under refugee law; environmental stress may shape livelihoods and movement but does not by itself determine refugee status. In the Sahel, drought, insecurity, poverty and market disruption can interact. Policy should record these factors separately and allow people to explain their own circumstances.",
        "Implementation should begin with a limited set of communes and an explicit review period. Government agencies, UNHCR, municipalities, service providers and refugee and host-community representatives could agree on a baseline, service standards and referral responsibilities. Reviews should test whether people can access services, whether host residents perceive assistance as fair, whether complaints are resolved and whether data protection works in practice. Disaggregated results should be published only where disclosure cannot identify individuals or small groups.",
        "Funding should cover recurring costs, not just start-up activities. Before each budget cycle, ministries and partners can estimate expected arrivals, identify gaps in the schools, clinics and water systems most likely to receive new demand, and set a transparent formula for allocating flexible support. Municipalities should have a small contingency mechanism for sudden arrivals, with clear reporting on how funds were used. Partners can then compare planned resources with actual service delivery and adjust. This makes refugee inclusion a public-finance question as well as a humanitarian commitment, while giving host authorities a practical way to plan for population change so local plans can respond as needs change without waiting for annual revisions.",
        "The response should also connect immediate relief to livelihoods. Where national law allows, access to documentation, skills recognition, education and decent work can reduce dependence on emergency aid and support local economies. Programme design should avoid promises that cannot be funded. Multi-year financing is essential because short grants can interrupt services just as households begin relying on them. Donors can support predictable local budgets while requiring transparent reporting on both refugee and host-community outcomes.",
        "No single registry or cash programme can solve the politics of displacement. But a linked system can make assistance more coherent, reduce repeated assessments and bring services closer to where people live. Mauritania has an opportunity to turn its open-door policy into a practical local compact: protect people seeking asylum, strengthen the services they share with host communities and make decisions through accountable institutions. The test is not whether a programme is labelled inclusive. It is whether people can obtain protection and services without surrendering privacy, dignity or the right to be heard.",
    ]

def build_sample(out):
    body = sample_body()
    text = " ".join(body)
    words = re.findall(r"\b[\w’'-]+\b", text)
    if len(words) != 1000:
        raise ValueError(f"Writing sample body must be 1,000 words; currently {len(words)}")
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("SampleTitle", parent=styles["Title"], fontName="News", fontSize=18, leading=22, textColor=colors.HexColor("#22251f"), alignment=TA_LEFT, spaceAfter=8)
    sub_style = ParagraphStyle("SampleSub", parent=styles["Normal"], fontName="Libre", fontSize=9, leading=12, textColor=colors.HexColor("#62665e"), spaceAfter=12)
    body_style = ParagraphStyle("SampleBody", parent=styles["BodyText"], fontName="Libre", fontSize=9.3, leading=13.4, textColor=colors.HexColor("#22251f"), spaceAfter=7)
    ref_style = ParagraphStyle("SampleRef", parent=body_style, fontSize=8.4, leading=11.5, leftIndent=10, firstLineIndent=-10, spaceAfter=5)
    disclosure_style = ParagraphStyle("Disclosure", parent=body_style, fontSize=8.5, leading=11, textColor=colors.HexColor("#555950"), spaceBefore=8)
    doc = SimpleDocTemplate(str(out), pagesize=letter, rightMargin=.75*inch, leftMargin=.75*inch, topMargin=.7*inch, bottomMargin=.65*inch, title="Immigration Policy Writing Sample", author="Daniel Spurr")
    story = [
        Paragraph("Making protection work beyond the camp", title_style),
        Paragraph("An inclusive social-protection pathway for refugees and host communities in Mauritania | 1,000-word policy sample", sub_style),
    ]
    story += [Paragraph(x, body_style) for x in body]
    story += [
        Spacer(1, 5),
        Paragraph("<b>AI-use disclosure:</b> AI assistance was used to draft and organize this sample. Daniel Spurr should review the facts, sources, analysis and final wording before submitting.", disclosure_style),
        Spacer(1, 6),
        Paragraph("<b>Sources</b>", styles["Heading3"]),
        Paragraph("UNHCR. 2026. “Mauritania Country Factsheet, February 2026.” https://data.unhcr.org/en/documents/details/121838", ref_style),
        Paragraph("UNHCR. “Mauritania.” Country operation overview and community-based response. https://www.unhcr.org/where-we-work/countries/mauritania", ref_style),
        Paragraph("World Bank. “Fragility and Forced Displacement: Sahel Adaptive Social Protection Program.” https://www.worldbank.org/en/programs/sahel-adaptive-social-protection-program-trust-fund/thematic-areas/fragility-and-forced-displacement", ref_style),
        Paragraph("World Bank. 2020. “Mauritania to Improve Its Social Safety Net System.” https://www.worldbank.org/en/news/press-release/2020/03/10/mauritania-to-improve-its-social-safety-net-system", ref_style),
    ]
    def footer(canvas, doc):
        canvas.saveState()
        canvas.setStrokeColor(colors.HexColor("#d9dcd4"))
        canvas.line(.75*inch, .48*inch, 7.75*inch, .48*inch)
        canvas.setFont("Libre", 8)
        canvas.setFillColor(colors.HexColor("#62665e"))
        canvas.drawString(.75*inch, .32*inch, "Draft for Daniel Spurr to review")
        canvas.drawRightString(7.75*inch, .32*inch, f"Page {doc.page}")
        canvas.restoreState()
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    return len(words)

def make_docs(job):
    folder = make_folder(job)
    job["folder"] = folder.name
    resume_path = folder / "Daniel_Spurr_resume.pdf"
    letter_path = folder / "Daniel_Spurr_cover_letter.pdf"
    bottom1 = layout.resume(resume_path, job)
    bottom2 = layout.cover_letter(letter_path, job)
    paras = job["letter"]["paragraphs"]
    words = len(" ".join(paras).split())
    if not 85 <= words <= 165:
        raise ValueError((job["id"], "cover word count", words))
    (folder / "cover_letter.txt").write_text(
        job["letter"]["greeting"] + "\n\n" + "\n\n".join(paras) + "\n\n" + job["letter"]["closing"] + "\nDaniel Spurr\n",
        encoding="utf-8",
    )
    (folder / "editable_content.json").write_text(json.dumps({
        "employer": job["employer"], "title": job["title"],
        "resume": job["resume"], "letter": job["letter"],
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    notes = [
        "# Private preparation notes", "",
        job["employer"] + " | " + job["title"], "",
        "Checked: 23 September 2026", "Source: " + job["url"], "",
        "## Fit and main gap", job["gap"], "",
        "## Before applying", job["application_note"], "",
        "## Contact details", "These follow the supplied resume template: danielspurr60@gmail.com and (437) 432-1860. Confirm the email is monitored before sending.", "",
        "## Work and availability", "No permit status, preferred duration, reference, or language beyond English has been inferred. Confirm the schedule and any screening answers yourself.", "",
    ]
    if job["key"] == "sahara_research_assistant_remote":
        notes += [
            "Volunteer arrangement is Daniel's stated preference, not an offer or term in the employer posting.",
            "The posting requests salary expectations and preferred 3- or 6-month availability. The letter proposes exploring a volunteer arrangement; confirm the actual availability, workload, expenses, supervision, authorship and any stipend before sending.",
            "Ask whether the Centre accepts a volunteer arrangement for this advertised fixed-term role. Its separate volunteer pathway may be the more appropriate route.",
        ]
    if job["key"] == "mpi_associate_policy_analyst_global":
        notes += [
            "The advert requires a 1,000-word immigration-policy sample and permits AI tools if their use is disclosed. The sample is a draft with sources and a disclosure; review it carefully before use.",
            "The 3-5 years of direct experience requirement is the central stretch. Do not describe recent independent project work as 3-5 years of professional migration policy experience.",
        ]
    if job["key"] == "carleton_cipser_policy_analyst_volunteer":
        notes += [
            "This is explicitly unpaid. The official page recommends a 12-18 month commitment and gives priority to Canadian citizens and permanent residents. Confirm eligibility and capacity before completing the form.",
            "The application form requests references. No reference names or contact details are fabricated or included.",
        ]
    (folder / "PRIVATE_PREPARATION_NOTES.md").write_text("\n".join(notes) + "\n", encoding="utf-8")
    pair = folder / "Daniel_Spurr_application_pair.zip"
    with zipfile.ZipFile(pair, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(resume_path, resume_path.name)
        z.write(letter_path, letter_path.name)
    job.update(
        packet=True,
        batch_number=401 + jobs.index(job),
        folder=folder.name,
        resume_path=str(resume_path.relative_to(DIST)),
        letter_path=str(letter_path.relative_to(DIST)),
        notes_path=str((folder / "PRIVATE_PREPARATION_NOTES.md").relative_to(DIST)),
        packet_zip_path=str(pair.relative_to(DIST)),
        document_version="23 September 2026",
        letter_words=words,
        initial_stage="Prepared - check conditions" if job["eligibility"] != "Consider" else "Prepared",
    )
    for typ, path, bottom in [
        ("resume", resume_path, bottom1), ("cover_letter", letter_path, bottom2)
    ]:
        doc = fitz.open(path)
        if len(doc) != 1:
            raise ValueError((job["id"], typ, "must be one page"))
        extracted = doc[0].get_text()
        if "Daniel Spurr" not in extracted or "danielspurr60@gmail.com" not in extracted:
            raise ValueError((job["id"], typ, "contact check failed"))
        if bottom < 43:
            raise ValueError((job["id"], typ, "bottom margin"))
        doc[0].get_pixmap(matrix=fitz.Matrix(1.5,1.5)).save(QA / (job["id"] + "_" + typ + ".png"))
        doc.close()
    return {"id":job["id"], "resume_bottom":bottom1, "letter_bottom":bottom2, "letter_words":words}

def publish_data():
    path = DIST / "data.js"
    data = json.loads(path.read_text(encoding="utf-8").split("=",1)[1].rstrip(";\n"))
    current = {j["uid"] for j in data["expansion"]}
    for idx, job in enumerate(jobs):
        uid = hashlib.sha256((job["employer"] + "|" + job["url"]).encode()).hexdigest()[:20]
        if uid in current:
            raise ValueError("Duplicate record: " + job["employer"] + " | " + job["title"])
        job["uid"] = uid
        job["kind"] = "expansion"
        job["cohort"] = "Sahel Futures-aligned search · 23 September 2026"
        job["checked"] = "2026-09-23"
        job["application_url"] = job["url"]
        job["employment"] = job["mode"]
        job["raw_research"] = {
            "employer": job["employer"], "title": job["title"], "url": job["url"],
            "checkedDate": "2026-09-23", "verification": job["source_status"],
            "decision": job["decision"], "fitScore": job["fit_score"],
            "sourceUrls": job["source_urls"], "category": job["lane"],
            "_sector": "sahel_futures",
        }
        job["priority_score"] = round(.6*job["fit_score"] + .25*job["career_score"] + .15*job["practical_score"])
        job["score_reason"] = (
            "Evidence-fit assessment based on this advert and your documented experience; this is a prioritization aid, not a probability of hiring. "
            + job["gap"]
        )
        job["excluded_sales"] = False
        job["access_blocked"] = False
        job["blue_collar"] = False
        job["transport"] = None
        job["search_rank"] = 0
        if not job.get("documents"):
            job["packet"] = False
            if job["key"] == "mpi_spring_2027_young_scholars":
                job["initial_stage"] = "Manual writing required"
            else:
                job["initial_stage"] = "Verify form conditions"
        job.pop("documents", None)
        job.pop("resume", None)
        job.pop("letter", None)
        data["expansion"].append(job)
        current.add(uid)
    data["expansion"].sort(key=lambda j:(-j.get("priority_score",0), -j.get("fit_score",0), j.get("employer","")))
    for i,j in enumerate(data["expansion"],1): j["search_rank"]=i
    data["meta"].update(
        last_updated="2026-09-23",
        expansion_count=len(data["expansion"]),
        expansion_new=sum(bool(j.get("new_vacancy")) for j in data["expansion"]),
        expansion_previous=sum(not j.get("new_vacancy") for j in data["expansion"]),
        expansion_consider=sum(j.get("eligibility")=="Consider" for j in data["expansion"]),
        expansion_pairs=sum(bool(j.get("packet")) for j in data["expansion"]),
    )
    path.write_text("window.CAREER_DATA="+json.dumps(data,ensure_ascii=False,separators=(",",":"))+";\n", encoding="utf-8")

if __name__ == "__main__":
    for job in jobs:
        if job.get("documents"):
            job["folder"] = ""
    reports = [make_docs(j) for j in jobs if j.get("documents")]
    sample_job = next(j for j in jobs if j["key"] == "mpi_associate_policy_analyst_global")
    sample_folder = make_folder(sample_job)
    sample_path = sample_folder / "Daniel_Spurr_1000_word_policy_sample.pdf"
    sample_words = build_sample(sample_path)
    sample_job["writing_sample_path"] = str(sample_path.relative_to(DIST))
    sample_job["writing_sample_words"] = sample_words
    (sample_folder / "writing_sample_source_notes.txt").write_text(
        "Draft policy sample on refugee inclusion and local social protection in Mauritania.\n"
        "Word count: 1,000 body words, excluding title, AI-use disclosure and source list.\n"
        "AI assistance was used to draft and organize this sample; review facts, analysis, sources and voice before submitting.\n",
        encoding="utf-8",
    )
    sample_doc = fitz.open(sample_path)
    if not 2 <= len(sample_doc) <= 5:
        raise ValueError(("Writing sample should render as 2-5 pages", len(sample_doc)))
    for i,page in enumerate(sample_doc):
        page.get_pixmap(matrix=fitz.Matrix(1.25,1.25)).save(QA / f"mpi_sample_{i+1}.png")
    sample_doc.close()
    publish_data()
    (ROOT / "authoring" / "sahel_futures_qa.json").write_text(json.dumps({
        "documents":reports, "mpi_policy_sample_words":sample_words,
        "mpi_policy_sample_pdf_pages":len(fitz.open(sample_path)),
    },indent=2)+"\n")
    print(json.dumps({"documents":reports,"sample_words":sample_words,"sample":str(sample_path)}))
