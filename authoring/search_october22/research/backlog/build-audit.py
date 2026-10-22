import collections
import datetime
import json
from pathlib import Path

ROOT = Path('/workspace/career-search-2026-10-22')
SITE = ROOT / 'site'
RESEARCH = ROOT / 'research/backlog'
rows = json.loads((ROOT / 'missing-documents.json').read_text())
aliases = {r['uid']: r['targets'] for r in json.loads((ROOT / 'backlog-packet-matches.json').read_text())}

# These are individual determinations, not a score cutoff or batch-size rule.
# An unsupported mandatory qualification means a hold, not an assertion that
# Daniel could never acquire or demonstrate the qualification.
decisions = {}
def set_decision(record_id, disposition, reason, paths=(), **extras):
    decisions[record_id] = dict(disposition=disposition, reason=reason,
                               primary_evidence_paths=list(paths), **extras)

set_decision('SFR26-004', 'closed_or_expired',
    'Recorded deadline was 2026-10-15. MPI also explicitly prohibits AI writing or substantial revision of application materials; retain the unaided-writing restriction and prepare no documents.',
    additional_hold='employer_requires_unaided_writing', deadline='2026-10-15')
set_decision('S22-024', 'out_of_scope',
    'Retained advertised base C$43,000–45,000 is below the current strictly-above-C$50,000 rule. No current viable pair is required.')
set_decision('SFR26-005', 'source_unresolved',
    'Primary page remains an expression of interest and explicitly says there may be no current opening. Ontario employee eligibility, actual vacancy, hours and guaranteed base above C$50,000 are not established. OSINT/security experience is also unconfirmed.',
    ['research/backlog/fetch2-09.md'], current_primary_check=True,
    vacancy_state='evergreen_expression_of_interest_not_confirmed_vacancy')
set_decision('S22-147', 'out_of_scope',
    'Restaurant shift-supervisor work is outside the current full-time career-role search. Excluded service employment cannot be reused to meet the supervisory requirement.')
set_decision('S22-146', 'out_of_scope',
    'Coffee-store shift-supervisor work is outside the current career-role search. Excluded service employment cannot be used in a new packet.')
set_decision('O05-002', 'closed_or_expired',
    'Recorded deadline was 2026-10-14. The advert also required three to five years in research/grant administration, which the retained profile does not establish.', deadline='2026-10-14')
set_decision('O05-003', 'blocked',
    'Required paid-growth marketing experience, campaign ownership, media budgets, ROAS/CPA reporting and UGC production are not established. Do not manufacture professional campaign experience from academic marketing or client web work.')
set_decision('O05-004', 'blocked',
    'Required professional SaaS/customer-support tenure is not substantiated by permitted candidate evidence. Retain the actual qualification gap; no current viable packet pair is established.')
set_decision('O05-005', 'blocked',
    'Recruiting/ATS experience is not established and Ontario eligibility remains unresolved in an advert describing Canada East Coast. Neither qualification nor location has been cleared.')
set_decision('O06-003', 'closed_or_expired',
    'Recorded deadline was 2026-10-13. Transportation operations, municipal payment procedures, MFIPPA and records-management knowledge remain unsupported. Preserve possible earlier Research Analyst 3 identity rather than inviting a duplicate application.', deadline='2026-10-13')
set_decision('O06-004', 'blocked',
    'Primary advert is live to 2026-10-30 23:59 ET, but the required maximum-100-word statement must be written without AI. The required three work samples are not selected. The February 2029 permit expiry now supports the through-September-2027 authorization requirement at month precision. This application asks for a resume, three samples and an unaided statement, not a cover-letter pair.',
    ['research/backlog/fetch2-02.md'], current_primary_check=True, deadline='2026-10-30T23:59:00-04:00',
    additional_hold='unaided_statement_and_three_candidate_samples', resume_assistance_permitted=True,
    packet_pair_required=False, posting_url='https://www.theglobeandmail.com/canada/article-how-to-apply-for-the-globe-and-mails-2027-summer-jobs-program/')
set_decision('O06-005', 'source_unresolved',
    'Built In explicitly reports removal on 2026-09-28, while a later social reshare and LinkedIn retain the description. Exact primary Oracle requisition 9576 and its full description were recovered by read-only public API. However, the current employer Associate Consultant search returned four other roles and not this requisition. Detail data has no posting dates and sets ApplyWhenNotPostedFlag true. That is not proof of a currently posted vacancy or tested application acceptance. Retain source-unresolved, despite a good early-career research fit, until current availability is established.',
    ['research/backlog/fetch2-01.md', 'research/backlog/fetch4-02.md', 'research/backlog/fetch4-03.md', 'research/backlog/ipsos-primary-api.md', 'research/backlog/ipsos-api-0.json', 'research/backlog/ipsos-api-exact-search.json', 'research/backlog/ipsos-availability.json'], current_primary_check=True,
    posting_url='https://ecqf.fa.em2.oraclecloud.com/hcmUI/CandidateExperience/en/sites/IpsosCareers/job/9576/')
set_decision('O06-023', 'closed_or_expired',
    'Recorded deadline was 2026-10-15. The older budget/advanced-Sheets questions do not justify preparing an expired application.', deadline='2026-10-15')
set_decision('O06-024', 'closed_or_expired',
    'Recorded board deadline was 2026-10-09; current employer acceptance is not established. Direct executive/board support experience was also unconfirmed.', deadline='2026-10-09', deadline_source='retained_board_listing')
set_decision('O06-025', 'closed_or_expired',
    'Recorded board deadline was 2026-10-11; current employer acceptance is not established. Retain professional nonprofit/project-software experience gaps.', deadline='2026-10-11', deadline_source='retained_board_listing')
set_decision('O06-026', 'source_unresolved',
    'Pay, hours/shifts, training, current employer acceptance and actual equipment duties are unverified. No confirmed full-time employee career role above C$50,000 is established from the retained production-operator record.')
set_decision('O06-027', 'blocked',
    'Required project-administration tenure and EDMS/SharePoint knowledge are not established; retained source describes an older July posting without a verified current vacancy.')
set_decision('O06-028', 'out_of_scope',
    'Advert is explicitly a part-time contract, outside the current full-time employee scope. Do not prepare a current-career packet based on this record.')
set_decision('O06-029', 'closed_or_expired',
    'Recorded deadline was 2026-10-08. Outbound sales/prospecting scope was also unresolved against the no-sales preference.', deadline='2026-10-08')
set_decision('O06-030', 'closed_or_expired',
    'Recorded deadline was 2026-10-16; the role is also an independent contract outside the employee-career preference, and its application used questions rather than a CV pair.', deadline='2026-10-16', additional_hold='independent_contract_outside_employee_scope')
set_decision('O06-031', 'blocked',
    'Compensation fundamentals, payroll/HR experience, pay modelling and the specific Excel work required are not established. Academic analysis and scientific text review must not be presented as professional compensation experience.')
set_decision('O10-030', 'blocked',
    'Two stated experience gates remain unsupported: one-plus year marketing/PR account/client management and one-plus year sales/customer service. Client project duration and responsibilities are unconfirmed; excluded retail/hospitality work must not fill either gap.')
set_decision('O10-031', 'blocked',
    'The one-to-two-year agency/client-coordination requirement and event logistics, vendor negotiation and budget/invoice duties are not established. Preserve the four-onsite-day/event-availability questions.')
set_decision('O10-032', 'closed_or_expired',
    'Retained PHO cutoff was 2026-10-20 at 23:59 before the October 21 closing date. Graduate/student eligibility and SharePoint were unconfirmed, but this is now an expired record.', deadline='2026-10-20T23:59:00', deadline_timezone='not preserved in retained record')
set_decision('O10-033', 'current_viable_needs_pair',
    'Current employer page explicitly states an existing Toronto vacancy, while also accepting current/future opportunities. Business degree accepted; forecasting/merchandising/marketing experience is an asset. Confirmed Excel PivotTables and VLOOKUP provide concrete intermediate-function evidence without claiming blanket advanced Excel. Typical hiring range is C$53,000–70,000. Queue an honest transferable packet; preserve the evergreen wording and verify exact employment hours at the application stage.',
    ['research/backlog/fetch2-04.md'], current_primary_check=True, advertised_base_cad=[53000,70000],
    packet_required=True, packet_owner='parent_assigned_author', application_hold='confirm exact hours and role-specific Excel expectations', priority='current_backlog')
set_decision('O10-034', 'blocked',
    'Current full-time Toronto primary advert pays C$64,000–75,000 but requires experience in a software-implementation role, configuring applications, concurrent short projects and risk/issue management. Client WordPress work does not establish concurrent software-implementation ownership. Retain those specific gaps.',
    ['research/backlog/fetch1-10.md'], current_primary_check=True, advertised_base_cad=[64000,75000])
set_decision('O10-035', 'blocked',
    'Current primary advert is full time in Toronto and C$52,000–62,000. The broad one-to-two-year post-university work requirement is plausible, but sound purchasing-principles/retail-math knowledge is unconfirmed. Personal Alibaba/Taobao sourcing cannot be represented as buying/procurement employment.',
    ['research/backlog/fetch2-05.md'], current_primary_check=True, advertised_base_cad=[52000,62000])
set_decision('O10-036', 'closed_or_expired',
    'Current exact employer route no longer exposes the advert and returns a missing-page response. Treat the vacancy as unavailable at this route, not as a rejected application. The retained essential HR-law knowledge gap also remains.',
    ['research/backlog/fetch2-06.md'], current_primary_check=True, vacancy_state='exact_route_unavailable')
set_decision('O10-037', 'blocked',
    'Primary advert is current to October 24, full-time Toronto hybrid at C$51,500–57,300. It explicitly requests demonstrable sales reporting, auditing, validation and data-analysis experience. Paid AI review substantiates validation, but sales reporting/auditing remains unestablished; do not force a packet by implying that experience.',
    ['research/backlog/fetch2-07.md'], current_primary_check=True, deadline='2026-10-24', advertised_base_cad=[51500,57300])
set_decision('O10-038', 'current_viable_needs_pair',
    'Primary advert is current to October 26, full time and includes Toronto. English fulltext has no French gate despite the bilingual/French URL. Technical-role experience is required; review/manipulation of large files is preferred. Prepare a truthful transferable stretch using actual WordPress/client work, scientific quality review and confirmed Excel functions. Do not assert large-file benefits administration or advanced Office. Retain technical-role equivalence and Toronto-specific pay confirmation as explicit application holds: C$52,650–87,750 is referenced to Montreal.',
    ['research/backlog/fetch2-08.md'], current_primary_check=True, deadline='2026-10-26',
    advertised_base_cad=[52650,87750], salary_reference_location='Montreal; Toronto range unconfirmed',
    packet_required=True, packet_owner='parent_assigned_author', application_hold='technical-role equivalence and Toronto base above C$50,000', priority='transferable_stretch')
set_decision('O10-039', 'closed_or_expired',
    'Retained deadline was 2026-10-14. The campus/student eligibility question does not justify generating an expired packet.', deadline='2026-10-14')
set_decision('O10-040', 'closed_or_expired',
    'Retained deadline was 2026-10-11. The campus/student eligibility question remains recorded separately; no current packet is required.', deadline='2026-10-11')
set_decision('O10-041', 'out_of_scope',
    'Retained C$17–18.50/hour is below the strictly-above-C$50,000 annual base requirement at ordinary full-time hours. Skills fit alone does not clear the salary rule.')
set_decision('O10-042', 'out_of_scope',
    'Employer-direct retained pay is C$18–19/hour for 32 hours/week, well below the current annual base requirement. Advertised-until October 24 does not make it a current viable career target.')
set_decision('O16-017', 'closed_or_expired',
    'Exact BDC R-8332 primary advert now says the page does not exist. Preserve as unavailable at the existing route and retain the unestablished two-year client/admin, enterprise-system and finance/onboarding gaps. No packet or application status change.',
    ['research/backlog/fetch1-04.md'], current_primary_check=True, vacancy_state='exact_route_unavailable', verification_owner='draft_backlog_core')
set_decision('O16-018', 'out_of_scope',
    'Recovered official York position PDF explicitly states Part-Time (up to 24hrs). This resolves the prior hours hold against the current full-time employee criterion; no pair is required.',
    ['research/backlog/york-law-library-primary.md'], current_primary_check=True,
    posting_url='https://www.yorku.ca/jobsum/955037_Law_Library_Clerk_.pdf')
set_decision('O16-019', 'blocked',
    'Draft-backlog-core verified the official position PDF (HTTP 200). It requires two recent years in specified records/document matching/data work plus admissions terminology and large records-system knowledge. The candidate evidence does not substantiate those requirements. Do not create a packet implying admissions/enterprise-systems experience.',
    ['research/backlog-core/'], current_primary_check=True, verification_owner='draft_backlog_core',
    posting_url='https://www.yorku.ca/jobsum/956962_Graduate_Admissions_Assistant.pdf')
set_decision('REVIEW-review-1', 'current_viable_needs_pair',
    'Live primary advert: temporary full-time up to one year, C$31.01–38.12/hour, Ontario residence/legal work eligibility. Related undergraduate/graduate degree OR one-to-three years equivalent experience; health-research experience is preferred. The MSc supplies social-research evidence for an honest transferable application. Do not claim clinical experience, REB administration or participant-consent duties already performed. Deadline October 23 at 11:59 PM; advert does not state timezone.',
    ['research/backlog/fetch1-01.md'], current_primary_check=True, deadline='2026-10-23T23:59:00', deadline_timezone='not stated',
    advertised_hourly_cad=[31.01,38.12], packet_required=True, packet_owner='draft_backlog_core',
    application_hold='related-field interpretation and any form-specific unknown facts', priority='urgent_current')
set_decision('REVIEW-review-o20-advanis', 'current_viable_needs_pair',
    'Draft-backlog-core confirmed that the current careers page still links the analyst PDF and market-research application route. The PDF hash matches the retained October 20 primary source: immediate vacancy, employee-choice home working, C$52,000–63,000. Prepare an honest held packet from MSc research, SPSS/NVivo and quality review; full-time hours, Ontario arrangement and the required visualization depth remain application checks.',
    ['research/backlog-core/'], current_primary_check=True, advertised_base_cad=[52000,63000],
    packet_required=True, packet_owner='draft_backlog_core', verification_owner='draft_backlog_core',
    application_hold='full-time hours, Ontario home-working and visualization depth', priority='current_backlog')

core_drafts = json.loads((ROOT / 'drafts/backlog-core.json').read_text())
core_by_uid = {r['uid']: r for r in core_drafts['roles'] + core_drafts['blocked']}

items = []
for row in rows:
    uid = row['uid']
    prior = {k: row.get(k) for k in ['done_marked_at', 'kind', 'initial_stage', 'prior_stage', 'decision', 'availability', 'source_status', 'checked_date', 'checked', 'deadline', 'gap', 'next_action', 'initial_record'] if row.get(k) is not None}
    item = {
        'uid': uid, 'id': row.get('id'), 'employer': row.get('employer'),
        'title': row.get('title') or row.get('exact_title'), 'url': row.get('url'),
        'requisition': row.get('requisition') or row.get('requisition_id'),
        'audit_date': '2026-10-22', 'prior_state_preserved': prior,
        'original_record_path': 'missing-documents.json',
        'original_source_files': row.get('source_files', [row.get('source_file')] if row.get('source_file') else []),
        'packet_required': False, 'current_primary_check': False,
        'submission_action': 'none; do not change application or sent history',
    }
    if row.get('initial_stage') == 'Submitted' or row.get('initial_record', {}).get('stage') == 'Submitted':
        item.update(disposition='previously_applied',
                    reason='Historical submission is explicitly recorded for 2026-08-12. Preserve the recorded receipt/view evidence; missing retained PDFs do not authorize recreating or resubmitting a historical application.',
                    document_action='retain submitted history; no duplicate packet/application',
                    submitted_date=row.get('initial_record', {}).get('submitted_date'),
                    primary_evidence_paths=[])
    elif uid in aliases:
        item.update(disposition='existing_packet',
                    reason='An exact vacancy URL/requisition match has an existing complete resume/letter pair on another tracked record. Preserve this archived alias; do not generate a duplicate.',
                    existing_packet_aliases=aliases[uid],
                    document_action='reuse canonical record if ever needed; preserve archived alias',
                    primary_evidence_paths=[])
    elif row.get('done_marked_at'):
        original_reason = row.get('gap') or row.get('status_reason') or row.get('next_action') or 'Explicit done/archive marker retained.'
        item.update(disposition='archived',
                    reason='Explicit historical done/archive marker is preserved. User requested current and viable roles only. Retained individual reason: ' + original_reason,
                    historical_availability=row.get('availability'),
                    document_action='account separately; no archive-reference packet',
                    primary_evidence_paths=[],
                    evidence_limit='This is a preserved historical disposition, not a new claim that the employer vacancy is currently closed.')
    else:
        decision = decisions.get(row.get('id'))
        assert decision, f'Unclassified nonarchived row {uid} {row.get("id")}'
        item.update(decision)
        item['document_action'] = 'prepare truthful role-specific pair; retain application holds' if item['packet_required'] else 'no pair; preserve stated disposition and exact evidence gap'
    if uid in core_by_uid:
        item['primary_evidence_paths'] = list(dict.fromkeys(
            [p for p in item['primary_evidence_paths'] if not p.endswith('/')]
            + core_by_uid[uid].get('source_paths', [])))
        item['coordinating_review_path'] = 'drafts/backlog-core.json'
        if uid in {r['uid'] for r in core_drafts['roles']}:
            item['document_progress'] = 'role-specific prose prepared by draft_backlog_core; final PDFs and QA owned by parent'
        if uid == 'ee076f51a52ca6740c2a':
            item['application_screening_state'] = 'incomplete; another agent recorded anonymous role selection during inspection, with no candidate details, upload or submission reported; preserve deviation evidence'
    if uid == 'f849ce2282c9a07c6f0c':
        item['related_sent_record'] = {
            'uid': '59062c030d62f0080dc5', 'sent_date': '2026-10-18',
            'source': 'site/authoring/email-applications-20261018/sent-ledger.json',
            'reason': 'Same employer/title already has a sent application; original historical source identity is not silently merged.',
            'do_not_resend': True,
        }
    items.append(item)

assert len(items) == 247
assert len({r['uid'] for r in items}) == 247
assert len(decisions) == len([r for r in rows if not r.get('done_marked_at')]) == 39
for item in items:
    for target in item.get('existing_packet_aliases', []):
        for key in ['resume_path', 'letter_path']:
            assert (SITE / 'dist' / target[key]).is_file(), target[key]
    for path in item.get('primary_evidence_paths', []):
        assert (ROOT / path).exists(), path

result = {
    'schema_version': 1,
    'generated_at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'task': 'Exhaustive audit of 247 tracked records lacking a complete resume/cover-letter pair',
    'user_scope': 'Complete current and viable roles; account for archived/blocked roles separately',
    'candidate_profile': 'site/authoring/candidate-profile/versions/2026-10-19.1.json',
    'scope_limits': [
        'The 99 reviewed discovery leads are owned by the separate review_discovery_backlog agent, not duplicated in this file.',
        'Archived/done state is preserved rather than automatically reopening historical applications.',
        'Qualification gaps are evidence holds; no invented experience, licence, language proficiency, professional tenure or software expertise.',
        'A reachable advert is not a tested application form. No employer action or submission was performed by this audit.',
        'No dashboard source, application state or PDFs were edited by this audit.',
        'Prepared/queued packets do not change sent, submitted, acknowledged or interviewed status.',
    ],
    'summary': dict(collections.Counter(i['disposition'] for i in items)),
    'original_done_archive_count': 208,
    'nonarchived_reviewed_count': 39,
    'primary_evidence_check_count': sum(i['current_primary_check'] for i in items),
    'priority_packet_shortlist': [i for i in items if i['packet_required']],
    'separate_unaided_materials_holds': [i['uid'] for i in items if i.get('additional_hold') in ['employer_requires_unaided_writing', 'unaided_statement_and_three_candidate_samples']],
    'items': items,
}
(ROOT / 'backlog-audit.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({'summary': result['summary'], 'packet_shortlist': [{'uid':i['uid'],'title':i['title'],'employer':i['employer']} for i in result['priority_packet_shortlist']]},ensure_ascii=False))
