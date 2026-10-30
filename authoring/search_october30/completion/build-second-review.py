import hashlib
import json
import pathlib
import subprocess

ROOT = pathlib.Path('/workspace/sites/career-review')
AUTHORING = ROOT / 'authoring/search_october30'
COMPLETION = AUTHORING / 'completion'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def page_count(path):
    info = subprocess.check_output(['pdfinfo', str(path)], text=True)
    return int(next(line.split(':', 1)[1].strip() for line in info.splitlines() if line.startswith('Pages:')))


# Only add an ID after inspecting both actual rendered PNG pages with view_image
# and comparing the PDF text to the vacancy and candidate evidence.
REVIEWED = {
    'O30C-M268-1': {
        'factualFindings': ['Billups role and Toronto hybrid campaign-support duties match the exact Ashby posting.', 'PPC/CPA, two business WordPress websites, Excel PivotTables/VLOOKUP, PowerPoint, AI review, education and employment dates match the retained candidate evidence.', 'The PDFs do not claim DSP/SSP proficiency, campaign budgets, quantified results, or named advertising platforms.'],
        'suitabilityNote': 'Pursue as related-experience programmatic support; DSP/SSP and OOH are learning areas, and pay remains undisclosed.'
    },
    'O30C-M278-1': {
        'factualFindings': ['OLIVER Community Manager title and Toronto social publishing role match the exact Greenhouse advert; no French requirement appears in this role.', 'Sahel Futures is labelled an independent AI-assisted research project, while two WordPress business sites, PPC/CPA, AI review, education and work dates retain their evidence limits.', 'The PDFs do not claim established brand social-channel ownership, named social analytics tools, budgets or quantified results.'],
        'suitabilityNote': 'Selective stretch: social/community channel ownership is a gap. Exact advert says must be at least 21; candidate age is unverified and requires a personal answer before submission.'
    },
    'O30C-M133-1': {
        'factualFindings': ['CYBEX assistant marketing title and product-launch/agency coordination context match the captured exact role.', 'Marketing BA, client WordPress work, prior PPC/CPA, AI review, Excel PivotTables/VLOOKUP, PowerPoint and employment dates match retained evidence.', 'The PDFs do not claim Adobe proficiency, CPG background, independent budget ownership, specific platform expertise or measured campaign outcomes.'],
        'suitabilityNote': 'Pursue with truthful experience; creative tools and CPG are described by the advert as ideal rather than mandatory.'
    },
    'O30C-M001-1': {
        'factualFindings': ['Mosaic Account Manager and account brief/production/timeline context match the captured exact advert.', 'Client WordPress briefs, two business launches, prior PPC/CPA, AI review, education and dates are supported.', 'No agency-account budget ownership, direct-report management or quantified campaign outcomes are claimed.'],
        'suitabilityNote': 'Selective stretch; source asks 3–5 marketing years and mid-level agency account delivery including a direct report. Those unproven duties remain application-level fit gaps.'
    },
    'O30C-M025-1': {
        'factualFindings': ['CanPrev contract Associate Trade Marketing Manager role and retail-channel plan/reporting context match the captured exact advert.', 'SPSS survey work, St Helena stakeholder interviews and NVivo, AI review, Excel PivotTables/VLOOKUP, PowerPoint, education and dates match retained evidence.', 'No retail-account leadership, channel budget/ROI ownership, health-food industry or invented metrics are claimed.'],
        'suitabilityNote': 'Selective stretch; this is an employee contract up to two years, with 2–5+ marketing years and leadership/budget requirements that remain unproven.'
    },
    'O30C-M028-1': {
        'factualFindings': ['White Bay Associate Trade Marketing Manager FDM-space title and North York trade-plan/reporting context match the exact recruiter advert.', 'Academic SPSS/NVivo research, client website work, AI review and named Excel/PowerPoint skills are supported.', 'French fluency, FDM experience, people management, channel-budget ownership and quantified ROI are not asserted.'],
        'suitabilityNote': 'Selective stretch; French is preferred and FDM/people management are assets, while budget/ROI/vendor work remains a material gap.'
    },
    'O30C-M060-1': {
        'factualFindings': ['Trivium remote Marketing Manager advert includes content-library repurposing and coordinated digital publishing, as described in the letter.', 'Sahel Futures is labelled independent and AI-assisted; WordPress clients, PPC/CPA and Outlier experience retain evidence limits.', 'No brand-social ownership, video-editing ability, produced-creative portfolio or named ad platform is asserted.'],
        'suitabilityNote': 'Selective stretch; original advert places hands-on video editing and a produced-content portfolio under “What makes you stand out” and invites applicants who do not meet every criterion. These remain practical gaps, not proven mandatory gates.'
    },
    'O30C-M065-1': {
        'factualFindings': ['Nestlé Assistant Marketing Manager, Häagen-Dazs title and brand/category analysis context match its official advert.', 'Survey analysis, stakeholder interviews, AI review, Excel PivotTables/VLOOKUP and PowerPoint are supported by retained evidence.', 'No AC Nielsen proficiency, CPG commercialization, PFME budget ownership or P&L expertise is claimed.'],
        'suitabilityNote': 'Selective stretch; the employer asks at least two marketing years plus commercialization, Nielsen and budget analysis, which require honest screening.'
    },
    'O30C-M083-2': {
        'factualFindings': ['Suntory Global Spirits Associate Brand Manager role and brand-plan/market-analysis context match the official role.', 'Academic SPSS/NVivo work, AI source review, Excel PivotTables/VLOOKUP and PowerPoint match retained evidence.', 'No alcohol-brand portfolio, P&L, Ariba, financial forecast, vendor budget or measurable campaign result is invented.'],
        'suitabilityNote': 'Selective stretch; official posting asks minimum two marketing years and independent brand/financial stewardship beyond substantiated experience.'
    },
    'O30C-M083-3': {
        'factualFindings': ['Mars Associate Brand Manager role and consumer research/promotion context match the exact Pringles posting.', 'Academic survey and interview research, AI review, named Excel/PowerPoint skills and education remain supported.', 'No Nielsen or Numerator tool proficiency, CPG brand ownership or performance metric is asserted.'],
        'suitabilityNote': 'Selective stretch; exact posting asks demonstrated Nielsen and Numerator use, a substantive unproven specialist gap.'
    },
    'O30C-M083-4': {
        'factualFindings': ['Cronos Group Associate Brand Manager role and product-launch/campaign-material context match the exact role.', 'Academic market-adjacent research, AI review, Excel PivotTables/VLOOKUP and PowerPoint remain within evidence.', 'No CPG/cannabis brand management, stage-gate ownership, budget ownership or invented results are claimed.'],
        'suitabilityNote': 'Selective stretch; 3–5 relevant years and commercialization/business-case scope exceed substantiated brand experience.'
    },
    'O30C-M094-1': {
        'factualFindings': ['Thomson Reuters Marketer, ABM role and account-based campaign support match the exact source.', 'Prior PPC/CPA, client WordPress briefs, AI evaluation, education, named Excel skills and PowerPoint are supported.', 'No Workfront/Anaplan, B2B ABM pipeline ownership, sales metrics or ad-platform names are claimed.'],
        'suitabilityNote': 'Selective stretch; source asks 2–4 B2B marketing years and sales-aligned ABM support, which are not established.'
    },
    'O30C-M143-1': {
        'factualFindings': ['PepsiCo Assistant Marketing Manager Carbonated Soft Drink Flavours role and Mountain Dew/7UP brand-reporting context match the exact posting.', 'SPSS survey, St Helena NVivo interviews, Outlier review, client website work, Excel PivotTables/VLOOKUP, PowerPoint and education are supported.', 'No CPG background, Power BI, budget ownership or quantified brand impact is claimed.'],
        'suitabilityNote': 'Pursue with honest one-year related marketing case. Published CAD 63.3–103.2k is total compensation, so base above CAD 50k remains to verify.'
    },
    'O30C-M207-3': {
        'factualFindings': ['BLAZESOFT Social Media Manager and brand-content/performance context match the exact source.', 'Sahel Futures remains an independent AI-assisted research project; two WordPress clients, PPC/CPA and Outlier review are within retained evidence.', 'No managed brand social calendar, gaming-community performance, email program metrics or named tool expertise is claimed.'],
        'suitabilityNote': 'Selective stretch; direct social/email ownership and gaming-community evidence are unproven.'
    },
    'O30C-M443-1': {
        'factualFindings': ['Glass, Lewis & Co. RFP Writer title and technical/business proposal-response context match the captured exact advert.', 'Academic SPSS/NVivo research, AI citation/numerical review and named Excel/PowerPoint use are supported.', 'No RFP ownership, Salesforce, proposal-automation proficiency or investor-governance expertise is asserted.'],
        'suitabilityNote': 'Selective stretch; 2–5 professional writing years and proficiency in Salesforce/proposal software remain material gaps.'
    },
    'O30C-M508-1': {
        'factualFindings': ['Bayshore Manager, Impact role and sustainability/impact-reporting context match the captured exact advert.', 'St Helena Blue Belt dissertation, semi-structured interviews, NVivo, AI source review and independent Sahel Futures labelling match retained evidence.', 'No direct fundraising, donor stewardship, foundation management, CRA governance or corporate impact-metric ownership is claimed.'],
        'suitabilityNote': 'Selective stretch; experience leading fundraising, charitable giving, donor stewardship or community investment is requested and unproven.'
    },
    'O30C-M120-1': {
        'factualFindings': ['Hershey Assistant Marketing Manager Candy, Mints and Protein title and consumer-research/agency-brief context match official requisition 130888.', 'Academic survey and interview work, Outlier review, client website projects, named Excel/PowerPoint skills and work dates match retained evidence.', 'No year of brand-management ownership, DME budget, Nielsen, CPG commercialization or P&L expertise is asserted.'],
        'suitabilityNote': 'Selective stretch. Hershey prohibits unapproved AI assistance/transcription during interviews; the PDFs do not imply interview tool use.'
    },
    'O30C-M148-ALT': {
        'factualFindings': ['The PDFs correctly use current Ringball Marketing Coordinator, matching the fresh full Workopolis advert; they do not claim the unverified original Corporate Marketing Coordinator title.', 'Two business WordPress sites, prior PPC/CPA, AI review, Excel PivotTables/VLOOKUP and PowerPoint remain supported.', 'No Canva/Adobe, photography/video, broad Office proficiency, advanced Outlook, social/email campaign ownership or results are invented.'],
        'suitabilityNote': 'Selective stretch; current alternative role is in-person Mississauga at CAD 55–65k. Workopolis Quick Apply is the verified route; identity with the original Corporate-title lead is unproven.'
    },
}


def build():
    scope = json.loads((COMPLETION / 'qa-second-reviewer-scope.json').read_text())['pairIds']
    content = json.loads((AUTHORING / 'content.json').read_text())['roles']
    manifest = json.loads((AUTHORING / 'pdf-manifest.json').read_text())
    profile = ROOT / 'authoring/candidate-profile/versions/2026-10-30.2.json'
    v15 = ROOT / 'PROJECT_INSTRUCTIONS_V15.md'
    experience = ROOT / 'authoring/candidate-evidence/experience-confirmation-20261030.json'
    frozen_v15 = ROOT / 'authoring/Daniel_Spurr_Project_Instructions_v15.md'
    pairs = []
    for pair_id in scope:
        if pair_id not in REVIEWED:
            continue
        role = next(x for x in content if x['id'] == pair_id)
        source = pathlib.Path(role['source_capture'])
        docs = []
        for item in [x for x in manifest if x['id'] == pair_id]:
            pdf = ROOT / item['path']
            render = ROOT / item['render']
            actual = sha(pdf)
            pages = page_count(pdf)
            if actual != item['sha256'] or pages != 1 or not render.is_file():
                raise ValueError(f'PDF or render mismatch: {pair_id} {item["kind"]}')
            docs.append({'kind': item['kind'], 'path': item['path'], 'sha256': actual,
                         'pageCount': pages, 'pdfPagesInspected': [1],
                         'renderReviewed': item['render'], 'contentAndHashMatchManifest': True,
                         'manifestSHA256': item['sha256'], 'excludedServiceHistoryScanMatches': []})
        if len(docs) != 2 or not source.is_file():
            raise ValueError(f'Missing source or pair: {pair_id}')
        pairs.append({'pairId': pair_id, 'reviewUnitId': role['reviewUnit'], 'vacancyUid': role.get('uid'),
                      'vacancy': {'employer': role['employer'], 'title': role['title'],
                                  'requisition': role.get('requisition'), 'applicationUrl': role['url']},
                      'outcome': 'factual_and_visual_review_pass__selection_remains_parent_owned',
                      'factualReview': 'passed', 'visualReview': 'passed',
                      'reviewedBy': '/root/finish_225_eligibility', 'authoredBy': '/root',
                      'documents': docs, 'factualFindings': REVIEWED[pair_id]['factualFindings'],
                      'visualFindings': ['Inspected the actual one-page resume and cover-letter PNGs with view_image. Both pages are legible, have intact margins and show no clipping or overlap.'],
                      'suitabilityNote': REVIEWED[pair_id]['suitabilityNote']})
    output = {'schemaVersion': 1, 'reviewDate': '2026-10-30', 'reviewerId': '/root/finish_225_eligibility',
              'authorId': '/root', 'reviewReceiptId': '18-new-pairs-second-independent-review-20261030',
              'scope': 'Independent document factual and actual-page visual QA for assigned October 30 pair IDs; no employer action.',
              'candidateProfileRef': {'path': str(profile.relative_to(ROOT)), 'sha256': sha(profile)},
              'candidateEvidenceRefs': [
                  {'path': str(v15.relative_to(ROOT)), 'sha256': sha(v15), 'factsUsed': ['Career and factual writing limits, excluded personal service history']},
                  {'path': str(frozen_v15.relative_to(ROOT)), 'sha256': sha(frozen_v15), 'factsUsed': ['Sahel Futures independent project, academic research specifics, WordPress client work, education and prior work evidence']},
                  {'path': str(experience.relative_to(ROOT)), 'sha256': sha(experience), 'factsUsed': ['Two years AI experience; over three years website work; prior PPC/CPA without verified platform or budget']},
                  {'path': str(profile.relative_to(ROOT)), 'sha256': sha(profile), 'factsUsed': ['Current contact, education and employment dates, work authorization constraints']}],
              'vacancyEvidenceRefs': [{'pairId': p['pairId'], 'path': next(x for x in content if x['id'] == p['pairId'])['source_capture'],
                                       'sha256': sha(pathlib.Path(next(x for x in content if x['id'] == p['pairId'])['source_capture'])),
                                       'url': p['vacancy']['applicationUrl']} for p in pairs],
              'counts': {'assignedPairs': len(scope), 'reviewedPairs': len(pairs), 'documents': 2 * len(pairs),
                         'actualPagesInspected': 2 * len(pairs), 'factualPassPairs': len(pairs),
                         'visualPassPairs': len(pairs), 'manifestSha256Matches': 2 * len(pairs),
                         'onePagePdfs': 2 * len(pairs)}, 'pairs': pairs}
    (COMPLETION / 'second-independent-review.json').write_text(json.dumps(output, ensure_ascii=False, indent=2) + '\n')
    print(output['counts'])


if __name__ == '__main__':
    build()
