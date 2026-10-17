import hashlib
import importlib.util
import tempfile
import unittest
from pathlib import Path
import fitz

spec = importlib.util.spec_from_file_location('artifact', Path(__file__).with_name('verify-artifact.py'))
artifact = importlib.util.module_from_spec(spec)
spec.loader.exec_module(artifact)


class ArtifactTests(unittest.TestCase):
    def test_exact_independent_every_page_review(self):
        with tempfile.TemporaryDirectory() as directory:
            pdf = Path(directory) / 'fictional.pdf'
            doc = fitz.open()
            for n in range(2):
                doc.new_page().insert_text((72, 72), f'Fictional test page {n + 1}')
            doc.save(pdf)
            doc.close()
            receipt = dict(sha256=hashlib.sha256(pdf.read_bytes()).hexdigest(), pageCount=2,
                           independent=True, factualStatus='passed', visualStatus='passed', uid='fictional',
                           reviewer='reviewer', author='author', receiptId='test', candidateEvidenceRef='fictional-candidate',
                           vacancyEvidenceRef='fictional-vacancy', pdfPagesInspected=[1, 2])
            self.assertEqual(artifact.verify(pdf, receipt)['status'], 'passed')
            for change in [dict(pdfPagesInspected=[1]), dict(pdfPagesInspected=[1, 1]),
                           dict(pdfPagesInspected=[1, True]), dict(independent=False), dict(reviewer='author'),
                           dict(sha256='wrong'), dict(pageCount=3), dict(candidateEvidenceRef=''),
                           dict(factualStatus='pending'), dict(visualStatus='pending')]:
                with self.assertRaises(ValueError):
                    artifact.verify(pdf, {**receipt, **change})


if __name__ == '__main__':
    unittest.main()
