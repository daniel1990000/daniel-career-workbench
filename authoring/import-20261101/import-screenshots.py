"""Add screenshot observations to the existing saved-lead list without inventing posting URLs."""
import argparse
import csv
import difflib
import hashlib
import html
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = HERE / 'screenshots/source.json'
HUNT = ROOT / 'authoring/search_october18/dashboard-data.json'


def norm(value):
    return re.sub(r'[^\w]+', ' ', html.unescape(value if isinstance(value, str) else '').casefold()).strip()


def city(value):
    return norm(re.split(r'[,(/]| — | – | - ', value if isinstance(value, str) else '')[0])


def matches(job, records):
    found = []
    for r in records:
        employer, org = norm(job['employer']), norm(r.get('employer'))
        title, prior = norm(job['role']), norm(r.get('title'))
        same_org = org and (org == employer or min(len(org), len(employer)) > 5 and
                           (org.startswith(employer) or employer.startswith(org)))
        if not same_org:
            continue
        req_match = any(str(x).casefold() == str(r.get('requisition', '')).casefold() for x in job['jobIDs'] or [])
        req_conflict = bool(job['jobIDs'] and r.get('requisition') and not req_match)
        similar = difflib.SequenceMatcher(None, title, prior).ratio() >= .72 or set(title.split()) == set(prior.split())
        if not (req_match or similar):
            continue
        locality_match = bool(city(job['location']) and city(job['location']) == city(r.get('location')))
        exact = not req_conflict and org == employer and (req_match or title == prior and locality_match)
        found.append({'recordId': r.get('uid') or r.get('key'), 'collection': r['_collection'],
                      'employer': r.get('employer'), 'title': r.get('title'), 'location': r.get('location'),
                      'requisition': r.get('requisition'), 'state': r.get('state'),
                      'confirmedSubmitted': r.get('confirmedSubmitted'), 'doNotRepeat': r.get('doNotRepeat'),
                      'match': 'matched' if exact else 'possible',
                      'rationale': 'Conflicting requisition IDs; retain separately for identity review.' if req_conflict else
                      'Exact employer/requisition' if req_match and org == employer else
                      'Exact employer/title/locality observation; screenshot lacks proof of requisition identity.' if exact else
                      'Similar employer/title or missing/different locality; hold for exact requisition reconciliation.'})
    return found


def triage(job):
    title = html.unescape(job['role'])
    if re.search(r'\bco-op\b|\bPEY\b|PhD/ABD graduates', title, re.I):
        return 'Archive', 'Title states co-op/student-placement or PhD/ABD cohort; current profile is not enrolled and has no PhD. Retain source and verify exact criteria before any reconsideration.'
    if re.search(r'\bSenior\b|\bSr\.|\bPrincipal\b|\bDirector\b|\bManager\b|\bLead\b|principale|principal', title, re.I):
        return 'Deprioritize', 'Title suggests senior/specialist leadership scope; actual duties and required years are unverified. No matching professional seniority is asserted.'
    if re.search(r'\bBilingual\b', title, re.I):
        return 'Deprioritize', 'Title explicitly says bilingual; Daniel has beginner French. Verify exact language requirements; do not claim fluency.'
    return 'Verify first', 'Screenshot only: inspect the current employer advert, actual duties, required credentials, employee terms, pay and prior requisition history before assessing fit.'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--history', required=True, type=Path)
    args = parser.parse_args()
    receipt = HERE / 'screenshot-import-result.json'
    if receipt.exists():
        raise ValueError('Existing receipt: reconcile it before any repeat import.')
    source = json.loads(SOURCE.read_text())
    rows = source['leads']
    if [j['id'] for j in rows] != [f'SSJ-20261101-{i:03d}' for i in range(1,185)]:
        raise ValueError('Require all184 consecutive source IDs.')
    for chunk in source['chunks']:
        if hashlib.sha256((ROOT / chunk['path']).read_bytes()).hexdigest() != chunk['sha256']:
            raise ValueError('Source chunk changed: ' + chunk['path'])
    source_hash = hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    activity_bytes = args.history.read_bytes()
    activity = json.loads(activity_bytes)['records']
    if sum(r.get('confirmedSubmitted') is True for r in activity) != 219:
        raise ValueError('Current history changed; reconcile the checkpoint before importing.')
    hunt = json.loads(HUNT.read_text()); before = json.loads(json.dumps(hunt['leads']))
    code = "import {readDashboard} from './authoring/career-ops/core.mjs'; console.log(JSON.stringify(readDashboard('dist').rows));"
    tracked = json.loads(subprocess.check_output(['node', '--input-type=module', '-e', code], cwd=ROOT))
    records = [{**r, '_collection': name} for name, rr in [('tracked', tracked), ('saved-leads', before),
                                                       ('current-application-activity', activity)] for r in rr]
    results = []
    for job in rows:
        matched = matches(job, records)
        state = 'matched' if any(m['match'] == 'matched' for m in matched) else 'possible' if matched else 'new'
        decision, reason = triage(job)
        result = {'sourceId': job['id'], 'employer': job['employer'], 'title': job['role'],
                  'location': job['location'], 'result': state, 'matches': matched, 'triage': decision,
                  'rationale': reason, 'applicationReady': False, 'submittedByImport': False}
        # Screenshot variants stay separate; these links are warnings, never merges.
        siblings = [x['id'] for x in rows if x['id'] != job['id'] and norm(x['employer']) == norm(job['employer']) and
                    difflib.SequenceMatcher(None, norm(x['role']), norm(job['role'])).ratio() >= .85]
        result['possibleSiblingSourceIDs'] = siblings
        if state == 'new':
            lead = {'key': 'screenshot:' + job['id'], 'source_observation_id': job['id'],
                    'title': html.unescape(job['role']), 'employer': html.unescape(job['employer']),
                    'location': job['location'], 'pay': job['pay'], 'url': None, 'employerUrl': None,
                    'requisition': job['jobIDs'][0] if job['jobIDs'] and len(job['jobIDs']) == 1 else None,
                    'source': 'User screenshot transcription; capture date unknown', 'batch': 'screenshots-20261101',
                    'source_reference': str(SOURCE.relative_to(ROOT)), 'source_sha256': source_hash,
                    'sourceLibraryIDs': job['sourceIDs'], 'sourceRelativeDates': job['date'],
                    'sourceUncertainty': job['uncertainty'], 'possibleSiblingSourceIDs': siblings,
                    'checkedAt': None, 'importedAt': '2026-11-01', 'unreviewed': True,
                    'depth': 'Screenshot listing card only; no advert or application route verified',
                    'historyLabel': 'No match in retained comparison; not proof of no prior application or a distinct requisition',
                    'review': {'decision': decision, 'priority': 999, 'reason': reason,
                               'reviewDepth': 'limited_source', 'sourceLimit': 'No posting URL captured. Relative date has no known capture-date anchor. ' + ' '.join(job['uncertainty']),
                               'biggestGap': 'Actual requirements, terms, pay and current availability are unverified.',
                               'nextAction': 'Find and read the exact employer posting, reconcile identities and check sourced candidate facts. Strongest-fit final resume/cover packets need Daniel’s manual approval before submission.'}}
            hunt['leads'].append(lead); result['savedLeadKey'] = lead['key']
        results.append(result)
    assert hunt['leads'][:len(before)] == before
    assert args.history.read_bytes() == activity_bytes
    counts = {k: sum(r['result'] == k for r in results) for k in ('new', 'matched', 'possible', 'insufficient')}
    hunt['meta']['leadRecords'] = len(hunt['leads'])
    hunt['meta']['leadURLs'] = sum(isinstance(r.get('url'), str) and r['url'].startswith('https://') for r in hunt['leads'])
    hunt['meta']['screenshotObservationsWithoutURLs'] = counts['new']
    hunt['meta']['sourceImports'].append({'id':'screenshots-20261101', 'source':str(SOURCE.relative_to(ROOT)),
        'result':str(receipt.relative_to(ROOT)), 'observations':184, 'newUnverifiedLeads':counts['new'],
        'applicationStatesWritten':0, 'readyApplications':0, 'captureDate':None})
    HUNT.write_text(json.dumps(hunt,ensure_ascii=False,indent=2)+'\n')
    output = {'schema':1, 'source':str(SOURCE.relative_to(ROOT)), 'sourceSha256':source_hash,
              'historySha256':hashlib.sha256(activity_bytes).hexdigest(), 'historyRecords':len(activity),
              'verifiedSentUnchanged':219, 'uncertainExcludedCheckpoint':28, 'baselineSavedLeads':len(before),
              'afterSavedLeads':len(hunt['leads']), 'counts':counts, 'applicationStatesWritten':0,
              'readyApplications':0, 'unresolvedFragmentGroupsExcluded':source['unresolvedObservationGroups'],
              'unresolvedTitleOnlyGroupsReported':3, 'records':results}
    receipt.write_text(json.dumps(output,ensure_ascii=False,indent=2)+'\n')
    with (HERE/'screenshot-import-result.csv').open('w') as f:
        fields=['sourceId','employer','title','location','result','triage','matchedIds','rationale']
        writer=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');writer.writeheader()
        for r in results:
            writer.writerow({**{k:r[k] for k in fields if k!='matchedIds'},'matchedIds':'; '.join(str(m['recordId']) for m in r['matches'])})
    print(json.dumps({'counts':counts,'existingSavedLeadsPreserved':len(before),'afterSavedLeads':len(hunt['leads'])}))


if __name__ == '__main__':
    main()
