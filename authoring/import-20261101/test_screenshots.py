import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
spec = importlib.util.spec_from_file_location('screenshots', HERE / 'import-screenshots.py')
screenshots = importlib.util.module_from_spec(spec)
spec.loader.exec_module(screenshots)


class ScreenshotTests(unittest.TestCase):
    def test_complete_chunks_and_provenance(self):
        source = json.loads((HERE / 'screenshots/source.json').read_text())
        rows = []
        for chunk in source['chunks']:
            path = ROOT / chunk['path']
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), chunk['sha256'])
            rows.extend(json.loads(path.read_text()))
        self.assertEqual(source['leads'], rows)
        self.assertEqual([r['id'] for r in rows], [f'SSJ-20261101-{i:03d}' for i in range(1,185)])
        self.assertEqual(len({x for r in rows for x in r['sourceIDs']}), 36)
        self.assertIsNone(source['captureDate'])
        self.assertEqual(rows[114]['employer'], 'TBWA\\Worldwide')
        self.assertIsNone(rows[144]['date'])  # Continuation note is not silently promoted to a field.
        self.assertEqual(len(source['unresolvedObservationGroups']), 18)

    def test_original_list_and_application_states_preserved(self):
        old = json.loads(subprocess.check_output(['git', 'show', '5a19ad19:authoring/search_october18/dashboard-data.json'], cwd=ROOT))
        new = json.loads((ROOT / 'authoring/search_october18/dashboard-data.json').read_text())
        self.assertEqual(new['leads'][:len(old['leads'])], old['leads'])
        added = [r for r in new['leads'][len(old['leads']):] if r.get('batch') == 'screenshots-20261101']
        self.assertEqual(len(added), 157)
        self.assertEqual(len({x['key'] for x in new['leads']}), len(new['leads']))
        for row in added:
            self.assertIsNone(row['url'])
            self.assertIsNone(row['checkedAt'])
            self.assertTrue(row['unreviewed'])
            self.assertNotIn('applied', row)
            self.assertNotIn('confirmedSubmitted', row)
            self.assertNotIn('packet', row)
        receipt = json.loads((HERE / 'screenshot-import-result.json').read_text())
        self.assertEqual(receipt['counts'], dict(new=157, matched=7, possible=20, insufficient=0))
        self.assertEqual(receipt['readyApplications'], 0)
        self.assertEqual(receipt['applicationStatesWritten'], 0)
        self.assertEqual(len(receipt['records']), 184)
        self.assertGreaterEqual(new['meta']['leadURLs'], sum(str(r.get('url') or '').startswith('https://') for r in old['leads']))
        self.assertGreaterEqual(len(new['leads']), 1470)

    def test_locations_and_similar_titles_do_not_merge_requisitions(self):
        job = dict(employer='Example', role='Research Analyst', location='Toronto, ON', jobIDs=None)
        record = dict(uid='old', employer='Example', title='Research Analyst', location='Barrie, ON', _collection='fixture')
        self.assertEqual(screenshots.matches(job, [record])[0]['match'], 'possible')
        record['location'] = {'city': 'Toronto'}  # Unsupported structured field stays unknown.
        self.assertEqual(screenshots.matches(job, [record])[0]['match'], 'possible')
        record['location'] = 'Toronto, ON'
        self.assertEqual(screenshots.matches(job, [record])[0]['match'], 'matched')
        record['title'] = 'Senior Research Analyst'
        self.assertEqual(screenshots.matches(job, [record])[0]['match'], 'possible')

    def test_conflicting_requisition_ids_never_exact_match(self):
        job = dict(employer='Example', role='Research Analyst', location='Toronto, ON', jobIDs=['NEW123'])
        record = dict(uid='old', employer='Example', title='Research Analyst', location='Toronto, ON', requisition='OLD123', _collection='fixture')
        self.assertEqual(screenshots.matches(job, [record])[0]['match'], 'possible')
        self.assertIn('Conflicting requisition', screenshots.matches(job, [record])[0]['rationale'])
        record['requisition'] = 'new123'
        self.assertEqual(screenshots.matches(job, [record])[0]['match'], 'matched')
        record['requisition'] = None
        self.assertEqual(screenshots.matches(job, [record])[0]['match'], 'matched')


if __name__ == '__main__':
    unittest.main()
