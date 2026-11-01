"""Append unverified saved leads using the existing CAREER_HUNT workflow; no external writes."""
import argparse
import csv
import difflib
import hashlib
import html
import json
import re
import subprocess
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
SOURCE = HERE / 'goodwork-source.json'
HUNT = BASE / 'authoring/search_october18/dashboard-data.json'


def norm(value):
    return re.sub(r'[^a-z0-9]+', ' ', html.unescape(value or '').lower()).strip()


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def reconcile(jobs, records):
    results = []
    for job in jobs:
        exact, possible = [], []
        for record in records:
            urls = [record.get('url'), record.get('application_url'), *(record.get('source_urls') or [])]
            org, employer = norm(record.get('employer')), norm(job['employer'])
            same_org = org and employer and (org == employer or min(len(org), len(employer)) > 5 and
                                             (org.startswith(employer) or employer.startswith(org)))
            title_ratio = difflib.SequenceMatcher(None, norm(record.get('title')), norm(job['role'])).ratio()
            if job['url'] not in urls and not (same_org and title_ratio > .65):
                continue
            match = {'recordId': record.get('uid') or record.get('key'), 'collection': record['_collection'],
                     'employer': record.get('employer'), 'title': record.get('title'),
                     'location': record.get('location'), 'state': record.get('state'),
                     'confirmedSubmitted': record.get('confirmedSubmitted'), 'doNotRepeat': record.get('doNotRepeat'),
                     'rationale': 'Exact source URL' if job['url'] in urls else
                     'Employer/title candidate only; no requisition equivalence inferred.'}
            (exact if job['url'] in urls else possible).append(match)
        insufficient = job['employer'] in ('Employer not supplied', 'Not a vacancy')
        state = 'matched' if exact else 'possible' if possible else 'insufficient' if insufficient else 'new'
        results.append({'sourceId': job['id'], 'employer': job['employer'], 'title': job['role'],
                        'url': job['url'], 'result': state, 'matches': exact + possible,
                        'sourceDecision': job['decision'], 'sourceReason': job['reason'],
                        'applicationReady': False, 'submittedByImport': False,
                        'rationale': 'Existing exact source observation; link without changing existing records.' if exact else
                        'Possible prior identity: hold separately for reconciliation; no duplicate job added.' if possible else
                        'Employer unspecified or non-vacancy; retain in audit only.' if insufficient else
                        'No match in supplied current history, tracked records or saved leads; unverified source lead only.'})
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--history', type=Path, required=True, help='Reconciled active application-activity.json, not stale GitHub history')
    args = parser.parse_args()
    activity_bytes = args.history.read_bytes()
    activity = json.loads(activity_bytes)['records']
    if sum(r.get('confirmedSubmitted') is True for r in activity) != 219:
        raise ValueError('Expected reconciled 219 checkpoint; review changed history before import.')
    source = json.loads(SOURCE.read_text())
    if len(source['jobs']) != 55 or len({j['id'] for j in source['jobs']}) != 55:
        raise ValueError('Expected all55 distinct source observations.')
    hunt = json.loads(HUNT.read_text())
    report = HERE / 'goodwork-import-result.json'
    if report.exists():
        raise ValueError('Import receipt already exists; inspect it instead of reimporting.')
    baseline = json.loads(json.dumps(hunt['leads']))
    code = "import {readDashboard} from './authoring/career-ops/core.mjs'; console.log(JSON.stringify(readDashboard('dist').rows));"
    tracked = json.loads(subprocess.check_output(['node', '--input-type=module', '-e', code], cwd=BASE))
    records = [{**r, '_collection': name} for name, rows in [('tracked', tracked), ('saved-leads', baseline),
                                                         ('current-application-activity', activity)] for r in rows]
    results = reconcile(source['jobs'], records)
    for job, result in zip(source['jobs'], results):
        if result['result'] != 'new':
            continue
        decision = 'Archive' if job['decision'].startswith('exclude') else 'Deprioritize' if job['decision'] == 'deprioritize' else 'Verify first'
        lead = {'key': job['url'], 'title': job['role'], 'employer': job['employer'], 'location': job['location'],
                'url': job['url'], 'pay': job['pay'], 'source': 'GoodWork research supplied by parent, 1 November 2026',
                'batch': 'goodwork-20261101', 'source_reference': str(SOURCE.relative_to(BASE)), 'source_sha256': digest(SOURCE),
                'source_observation_id': job['id'], 'checkedAt': source['checked_at_utc'], 'postedAt': job['posted'],
                'deadlineSourceText': job['deadline'], 'unreviewed': True, 'depth': 'Delegated source review; employer route and suitability not cleared',
                'historyLabel': 'No match found in reconciled retained history; not proof of no prior application',
                'review': {'decision': decision, 'priority': 999, 'reason': job['reason'],
                           'sourceDecision': job['decision'], 'reviewDepth': 'delegated_research',
                           'sourceLimit': job['verification'], 'nextAction': 'Check current employer advert, requirements and exact prior identity. For strongest-fit roles, show final resume and letter to Daniel and wait for approval before submission.'}}
        hunt['leads'].append(lead)
        result['savedLeadKey'] = lead['key']
    assert hunt['leads'][:len(baseline)] == baseline
    assert args.history.read_bytes() == activity_bytes
    hunt['meta']['leadURLs'] = len(hunt['leads'])
    hunt['meta'].setdefault('sourceImports', []).append({'id': 'goodwork-20261101', 'source': str(SOURCE.relative_to(BASE)),
        'result': str(report.relative_to(BASE)), 'observations': 55, 'newUnverifiedLeads': len(hunt['leads']) - len(baseline),
        'applicationStatesWritten': 0, 'readyApplications': 0})
    counts = {key: sum(r['result'] == key for r in results) for key in ('new', 'matched', 'possible', 'insufficient')}
    output = {'schema': 1, 'source': str(SOURCE.relative_to(BASE)), 'sourceSha256': digest(SOURCE),
              'historySha256': hashlib.sha256(activity_bytes).hexdigest(), 'historyRecords': len(activity),
              'verifiedSentUnchanged': 219, 'uncertainExcludedCheckpoint': 28,
              'baselineSavedLeads': len(baseline), 'afterSavedLeads': len(hunt['leads']), 'counts': counts,
              'applicationStatesWritten': 0, 'readyApplications': 0, 'records': results}
    HUNT.write_text(json.dumps(hunt, ensure_ascii=False, indent=2) + '\n')
    report.write_text(json.dumps(output, ensure_ascii=False, indent=2) + '\n')
    with (HERE / 'goodwork-import-result.csv').open('w') as f:
        fields = ['sourceId', 'employer', 'title', 'result', 'sourceDecision', 'matchedIds', 'rationale']
        writer = csv.DictWriter(f, fieldnames=fields, lineterminator="\n"); writer.writeheader()
        for r in results:
            writer.writerow({**{k: r[k] for k in fields if k != 'matchedIds'}, 'matchedIds': '; '.join(str(m['recordId']) for m in r['matches'])})
    print(json.dumps({'counts': counts, 'existingLeadsPreserved': len(baseline), 'afterSavedLeads': len(hunt['leads']), 'applicationStatesWritten': 0}))


if __name__ == '__main__':
    main()
