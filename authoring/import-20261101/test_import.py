import importlib.util
import json
import subprocess
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
spec = importlib.util.spec_from_file_location('importer', HERE / 'import-goodwork.py')
importer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(importer)


class ImportTests(unittest.TestCase):
    def test_source_coverage_and_preserved_existing_leads(self):
        old = json.loads(subprocess.check_output(['git', 'show', '074c4e4c5fcadeb50774ac31c6aa8d015e3e32cf:authoring/search_october18/dashboard-data.json'], cwd=ROOT))
        new = json.loads((ROOT / 'authoring/search_october18/dashboard-data.json').read_text())
        result = json.loads((HERE / 'goodwork-import-result.json').read_text())
        self.assertEqual(new['leads'][:len(old['leads'])], old['leads'])
        self.assertEqual(result['counts'], dict(new=38, matched=9, possible=2, insufficient=6))
        self.assertEqual(len(result['records']), 55)
        self.assertEqual(result['applicationStatesWritten'], 0)
        self.assertEqual(result['readyApplications'], 0)
        added = [r for r in new['leads'][len(old['leads']):] if r.get('batch') == 'goodwork-20261101']
        self.assertEqual(len(added), 38)
        self.assertEqual(len({r['key'] for r in new['leads']}), len(new['leads']))
        for r in added:
            self.assertTrue(r['unreviewed'])
            self.assertNotIn('confirmedSubmitted', r)
            self.assertNotIn('applied', r)
            self.assertNotIn('packet', r)
        oago = next(r for r in added if r['source_observation_id'] == '76890')
        self.assertIn("bachelor's", oago['review']['biggestGap'])
        self.assertIn('approval', oago['review']['nextAction'])
        self.assertFalse(any(r['source_observation_id'] == '76653' for r in added))

    def test_different_requisition_or_location_is_not_an_exact_match(self):
        job = dict(id='fixture', employer='Example', role='Research Analyst', url='https://example.org/jobs/2', decision='include_verify', reason='fixture')
        record = dict(uid='old', employer='Example', title='Research Analyst', url='https://example.org/jobs/1', location='Toronto', state='uncertain', _collection='fixture')
        result = importer.reconcile([job], [record])[0]
        self.assertEqual(result['result'], 'possible')
        self.assertEqual(result['matches'][0]['state'], 'uncertain')
        self.assertFalse(result['submittedByImport'])
        record['url'] = job['url']
        self.assertEqual(importer.reconcile([job], [record])[0]['result'], 'matched')


if __name__ == '__main__':
    unittest.main()
