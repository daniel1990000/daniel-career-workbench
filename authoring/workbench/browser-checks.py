"""Isolated browser journeys. Never opens or imports the owner's browser profile."""
import functools
import hashlib
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import tempfile
import threading
import unittest
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT / 'work/qa/browser.json'
RESULTS = []

class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

class Journeys(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(QuietHandler, directory=str(ROOT / 'dist')))
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True); cls.thread.start()
        cls.origin = f'http://127.0.0.1:{cls.server.server_port}'
        cls.playwright = sync_playwright().start()
        options = {'headless': True, 'args': ['--no-sandbox']}
        if os.environ.get('CAREER_BROWSER_EXECUTABLE'):
            options['executable_path'] = os.environ['CAREER_BROWSER_EXECUTABLE']
        cls.browser = cls.playwright.chromium.launch(**options)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close(); cls.playwright.stop(); cls.server.shutdown(); cls.server.server_close(); cls.thread.join()

    def setUp(self):
        self.context = self.browser.new_context(accept_downloads=True)
        self.page = self.context.new_page(); self.errors = []
        self.page.on('pageerror', lambda error: self.errors.append(str(error)))

    def tearDown(self):
        RESULTS.append({'test': self.id(), 'scriptErrors': self.errors})
        self.context.close()

    def visit(self, path):
        response = self.page.goto(self.origin + path)
        self.assertEqual(response.status, 200)

    def test_application_tracking_backup_restore_and_download(self):
        self.visit('/index.html?view=pending')
        expect(self.page.locator('.to-apply-row').first).to_be_visible()
        first = self.page.locator('input[data-applied]').first
        uid = first.get_attribute('data-applied'); self.assertTrue(uid)
        self.page.locator('input[data-applied="' + uid + '"]').click()
        self.assertTrue(self.page.evaluate('(uid)=>JSON.parse(localStorage.getItem("daniel-career-search-records-v1"))[uid].applied', uid))
        self.page.locator('.tracker-settings summary').click()
        with self.page.expect_download() as pending:
            self.page.locator('#backup').click()
        backup = json.loads(Path(pending.value.path()).read_text())
        self.assertTrue(backup['records'][uid]['applied'])
        with self.browser.new_context() as restored:
            page = restored.new_page(); page.goto(self.origin + '/index.html')
            page.locator('#import-file').set_input_files({'name': 'fixture-backup.json', 'mimeType': 'application/json', 'buffer': json.dumps(backup).encode()})
            page.wait_for_function('(uid)=>JSON.parse(localStorage.getItem("daniel-career-search-records-v1")||"{}")[uid]?.applied', arg=uid)
        self.page.locator('#search').fill('no-such-fixture-99999')
        expect(self.page.locator('#results')).to_contain_text('No matching jobs')
        self.page.locator('#search').fill('')
        document = self.page.locator('#results a[href$=".pdf"]').first
        expect(document).to_be_visible()
        response = self.context.request.get(self.origin + '/' + document.get_attribute('href').lstrip('/'))
        self.assertEqual(response.status, 200); self.assertTrue(response.body().startswith(b'%PDF'))
        self.assertEqual(self.errors, [])

    def test_current_queue_mobile_and_expiry(self):
        from datetime import datetime
        self.page.clock.install(time=datetime.fromisoformat('2026-11-28T10:00:00+00:00'))
        self.page.set_viewport_size({'width': 390, 'height': 844})
        self.visit('/index.html')
        expect(self.page.get_by_role('heading', name='Apply next')).to_be_visible()
        expect(self.page.locator('.current-card').first).to_contain_text('Interhome Construction')
        research = self.page.locator('.current-card').filter(has_text='Wellesley Institute')
        expect(research.get_by_role('link', name='Combined PDF')).to_have_attribute('download', 'SPURR Daniel JrResearcher.pdf')
        intake = self.page.locator('.current-card').filter(has_text='JVS Toronto')
        expect(intake.get_by_role('link', name='Combined PDF')).to_be_visible()
        expect(self.page.locator('.current-card').filter(has_text='eDecree')).to_contain_text('Experience an asset')
        expect(self.page.locator('.current-card').filter(has_text='People Corporation')).to_contain_text('February start')
        expect(self.page.locator('.current-card').filter(has_text='Kennedy House')).to_be_visible()
        expect(self.page.locator('.current-card').filter(has_text='Sales Dynamics')).to_be_visible()
        expect(self.page.locator('.current-card').filter(has_text='ClearBlue Markets')).to_have_count(0)
        job = self.page.locator('.current-card').filter(has_text='ForYou')
        expect(job).to_be_hidden()
        self.page.locator('.current-secondary[data-group="markham"] > summary').click()
        expect(job).to_be_visible()
        expect(self.page.locator('.current-card').filter(has_text='Writer/Editor, Correspondence')).to_be_visible()
        self.assertLessEqual(self.page.evaluate('document.documentElement.scrollWidth'), 391)
        self.assertTrue(self.page.evaluate("""() => {
          const vacancy = {deadline: '2026-11-27'};
          const audit = window.VacancyAudit;
          return !audit.expired(vacancy, new Date('2026-11-28T04:59:00Z'))
            && audit.expired(vacancy, new Date('2026-11-28T05:01:00Z'))
            && !audit.expired({deadline: '2026-11-27', vacancy_audit: {deadline: '2026-12-08'}});
        }"""))
        pdf = job.get_by_role('link', name='Resume')
        response = self.context.request.get(self.origin + '/' + pdf.get_attribute('href'))
        self.assertEqual(response.status, 200)
        self.assertTrue(response.body().startswith(b'%PDF'))
        uid = job.get_attribute('data-current-job')
        job.get_by_role('checkbox').click()
        expect(job).to_have_count(0)
        self.page.locator('.main-nav [data-view="applied"]').click()
        expect(self.page.locator(f'[data-applied="{uid}"]')).to_be_checked()
        self.page.locator('#search').fill('Junior Analyst, Clean Fuel Regulations')
        expect(self.page.locator('[data-applied="6209a362dd751e805a89"]')).to_be_checked()
        self.assertEqual(self.errors, [])

    def test_october30_documents_and_preserved_treow_history(self):
        self.visit('/index.html')
        self.page.get_by_text('Tools & earlier batches', exact=True).click()
        expect(self.page.get_by_role('link', name='30 October master list')).to_be_visible()
        self.page.evaluate("localStorage.setItem('daniel-career-search-records-v1',JSON.stringify({'f41ccc0d6640a4ddae0c':{applied:true,submitted_date:'2026-10-06',document_version:'historical sent version'}}))")
        self.page.reload()
        before = self.page.evaluate("localStorage.getItem('daniel-career-search-records-v1')")
        self.page.locator('.main-nav [data-view="applied"]').click()
        self.page.locator('#search').fill('TreowGroup')
        self.page.locator('[data-open="f41ccc0d6640a4ddae0c"]').first.click()
        expect(self.page.locator('#search')).to_have_value('TreowGroup')
        expect(self.page.locator('#detail a', has_text='Open resume').first).to_have_attribute('href', 'linkedin-october30/O30-TREOW/Daniel_Spurr_resume.pdf')
        self.assertEqual(self.page.evaluate("localStorage.getItem('daniel-career-search-records-v1')"), before)
        self.visit('/linkedin-october30/index.html')
        self.assertEqual(self.page.locator('article').count(), 4)
        for a in self.page.locator('article a[href$=".pdf"]').all():
            response = self.context.request.get(self.origin + '/linkedin-october30/' + a.get_attribute('href'))
            self.assertEqual(response.status, 200)
            self.assertTrue(response.body().startswith(b'%PDF'))
        self.page.set_viewport_size({'width': 390, 'height': 844})
        self.assertLessEqual(self.page.evaluate('document.documentElement.scrollWidth'), 391)
        self.page.screenshot(path=str(ROOT / 'work/qa/linkedin-october30-mobile.png'), full_page=True)
        self.assertEqual(self.errors, [])

    def test_master_list_review_downloads_filters_and_email_activity(self):
        self.visit('/master-list-october30.html')
        self.assertEqual(self.page.locator('article.packet').count(), 165)
        self.assertEqual(self.page.locator('details.review-row').count(), 715)
        self.page.locator('#query').fill('WWF')
        self.assertEqual(self.page.locator('details.review-row:visible').count(), 1)
        self.page.locator('#query').fill('')
        self.page.locator('#decision').select_option(label='Source unavailable')
        self.assertEqual(self.page.locator('details.review-row:visible').count(), 13)
        for a in self.page.locator('article.packet a[href$=".pdf"]').all():
            response = self.context.request.get(self.origin + '/' + a.get_attribute('href'))
            self.assertEqual(response.status, 200)
            self.assertTrue(response.body().startswith(b'%PDF'))
        self.page.set_viewport_size({'width': 390, 'height': 844})
        self.assertLessEqual(self.page.evaluate('document.documentElement.scrollWidth'), 391)
        self.page.screenshot(path=str(ROOT / 'work/qa/master-list-october30-mobile.png'), full_page=False)
        self.assertEqual(self.errors, [])

    def test_preparation_request_result_stale_replay_and_backup(self):
        self.visit('/prepare.html')
        expect(self.page.locator('#prep-request')).to_be_enabled()
        with self.page.expect_download() as pending:
            self.page.locator('#prep-request').click()
        packet = json.loads(Path(pending.value.path()).read_text())
        self.assertTrue(packet['candidateProfile']['version'])
        self.assertFalse(any(f['id'] in ['email', 'phone'] for f in packet['candidateProfile']['facts']))
        record = packet['preparation']; record['revision'] += 1; record['nextAction'] = 'Synthetic browser-check result; no application action.'
        result = {'schema': 1, 'kind': 'daniel-career-preparation-result', 'requestId': packet['requestId'], 'requestHash': packet['requestHash'], 'uid': packet['uid'], 'baseRevision': packet['baseRevision'], 'preparation': record}
        upload = {'name': 'fixture-result.json', 'mimeType': 'application/json', 'buffer': json.dumps(result).encode()}
        self.page.locator('#prep-result-file').set_input_files(upload)
        expect(self.page.locator('#prep-message')).to_contain_text('Validated preparation imported')
        before = self.page.evaluate('localStorage.getItem("daniel-career-preparation-v1")')
        self.page.locator('#prep-result-file').set_input_files(upload)
        expect(self.page.locator('#prep-error')).to_contain_text('Stale or conflicting')
        self.assertEqual(self.page.evaluate('localStorage.getItem("daniel-career-preparation-v1")'), before)
        with self.page.expect_download() as pending:
            self.page.locator('#prep-backup').click()
        backup = json.loads(Path(pending.value.path()).read_text())
        self.assertEqual(backup['preparation']['records'][packet['uid']]['revision'], record['revision'])
        self.assertEqual(self.errors, [])

    def test_profile_conflicts_mobile_and_current_guidance(self):
        self.visit('/application-settings.html')
        expect(self.page.locator('#profile-version')).to_contain_text('Sourced version')
        self.assertEqual(self.page.locator('#setting-workPermitExpiryMonth').input_value(), '2029-02')
        self.page.locator('#setting-workPermitExpiryMonth').fill('2028-02')
        self.page.locator('#setting-workPermitExpiryDate').fill('2028-02-23')
        self.page.locator('#settings-form button[type="submit"]').click()
        expect(self.page.locator('#profile-differences')).to_contain_text('Work permit expiry month')
        expect(self.page.locator('#setup-holds')).to_contain_text('Reconcile')
        self.page.reload()
        self.assertEqual(self.page.locator('#setting-workPermitExpiryMonth').input_value(), '2028-02')
        self.page.set_viewport_size({'width': 390, 'height': 844})
        expect(self.page.locator('#profile-questions-title')).to_be_visible()
        self.assertLessEqual(self.page.evaluate('document.documentElement.scrollWidth'), 391)
        self.page.locator('#profile-questions').screenshot(path=str(ROOT / 'work/qa/profile-mobile.png'))
        self.visit('/index.html')
        self.assertIn('February 2029', self.page.locator('[data-candidate-guidance]').text_content())
        self.assertIn('2029-02-23', self.page.locator('[data-candidate-guidance]').text_content())
        self.assertNotIn('February 2028', self.page.locator('[data-candidate-guidance]').text_content())
        self.assertEqual(self.errors, [])

if __name__ == '__main__':
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(Journeys)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    REPORT.write_text(json.dumps({'schema': 1, 'passed': result.wasSuccessful(), 'tests': result.testsRun, 'failures': len(result.failures), 'errors': len(result.errors), 'journeys': RESULTS, 'scope': 'Fresh isolated browser contexts against local committed assets. Actual owner records, real SSO, PDF factual review and employer actions are not exercised.'}, indent=2) + '\n')
    raise SystemExit(0 if result.wasSuccessful() else 1)
