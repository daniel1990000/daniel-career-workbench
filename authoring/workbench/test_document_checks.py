import importlib.util
import tempfile
import textwrap
import unittest
from pathlib import Path
import fitz
spec = importlib.util.spec_from_file_location('career_checks', Path(__file__).with_name('check-document.py'))
checks = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checks)

class DocumentChecks(unittest.TestCase):
    def test_date_warnings_distinguish_quantities_and_formatted_dates(self):
        for value in ['Salary EUR 1500–2000 per month', '2000–5000 requests per second', 'Budget 1.5–2.0M']:
            self.assertEqual(checks.pdf_tool.find_non_ascii_date_ranges(value), [])
        for value in ['2016–2024', '03/2016–07/2024', '01.2016 – 12.2024', '2016–Present']:
            self.assertTrue(checks.pdf_tool.find_non_ascii_date_ranges(value), value)

    def pdf(self, folder, text, y=70):
        file = Path(folder) / 'fixture.pdf'
        doc = fitz.open(); page = doc.new_page(); page.insert_text((50, y), '\n'.join(textwrap.fill(line, width=65) for line in text.split('\n'))); doc.save(file); doc.close()
        return file
    def test_missing_content_wrong_count_and_excluded_history_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            pdf = self.pdf(tmp, 'Daniel Spurr\n' + 'Fixture candidate source analysis and academic work. ' * 3)
            self.assertEqual(checks.check(pdf, 1, ['Daniel Spurr'])['automatedChecks'], 'passed')
            self.assertFalse(checks.check(pdf, 1)['deliveryReady'])
            self.assertEqual(checks.check(pdf, 2)['automatedChecks'], 'failed')
            self.assertEqual(checks.check(pdf, 1, ['Missing required qualification'])['automatedChecks'], 'failed')
            pdf = self.pdf(tmp, 'Daniel Spurr\nTesco retail experience\n' + 'Fixture content. ' * 10)
            self.assertTrue(any('excluded' in x for x in checks.check(pdf, 1)['failures']))
    def test_footer_collision_fails_and_changed_pdf_invalidates_receipt(self):
        with tempfile.TemporaryDirectory() as tmp:
            pdf = self.pdf(tmp, 'Daniel Spurr\n' + 'Fixture candidate source analysis. ' * 4, y=825)
            self.assertTrue(checks.check(pdf, 1)['failures'])
            pdf = self.pdf(tmp, 'Daniel Spurr\n' + 'Fixture candidate source analysis. ' * 4)
            r = {'sha256':'0'*64,'pageCount':1,'independent':True,'factualStatus':'passed','visualStatus':'passed','uid':'a'*20,'reviewer':'independent','author':'author','receiptId':'fixture','candidateEvidenceRef':'fixture','vacancyEvidenceRef':'fixture','pdfPagesInspected':[1]}
            self.assertTrue(any('exact PDF' in x for x in checks.check(pdf, 1, receipt=r)['failures']))

if __name__ == '__main__': unittest.main()
