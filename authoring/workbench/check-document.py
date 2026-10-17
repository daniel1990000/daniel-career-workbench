"""Check exact PDF bytes with the v15 template. Automated checks do not certify review."""
import argparse
import hashlib
import importlib.util
import json
import re
from pathlib import Path
import fitz


HERE = Path(__file__).resolve().parent


def module(name, file):
    spec = importlib.util.spec_from_file_location(name, file)
    value = importlib.util.module_from_spec(spec)
    import sys
    sys.modules[name] = value
    spec.loader.exec_module(value)
    return value


pdf_tool = module('career_verify_pdf', HERE / 'vendor/ai-job-search/verify_pdf.py')
layout_tool = module('career_verify_layout', HERE / 'vendor/ai-job-search/verify_layout.py')
review_tool = module('career_review', HERE / 'verify-artifact.py')
EXCLUDED = re.compile(r"\b(?:KFC|Tesco|Cineplex|XOYO|Wetherspoons|Superdrug|Tim Hortons|Wendy['’]?s|retail experience|customer.service background|stock replenishment|till handling|barback)\b", re.I)


def check(pdf, expected_pages, required=(), receipt=None):
    pdf = Path(pdf)
    text, pages, extractor = pdf_tool.extract_text_layer(pdf)
    failures, warnings = [], []
    if pages != expected_pages:
        failures.append(f'Expected {expected_pages} pages, found {pages}.')
    if len(pdf_tool.normalize_text(text)) < 80:
        failures.append('Text extraction is empty or too short for a completed application document.')
    for phrase in required:
        if pdf_tool.normalize_text(phrase) not in pdf_tool.normalize_text(text):
            failures.append('Required content missing: ' + phrase)
    matches = sorted(set(EXCLUDED.findall(text)))
    if matches:
        failures.append('Review excluded candidate-history terms: ' + ', '.join(matches))
    # Raw date extraction warnings retain the actual characters; no automatic rewrite.
    for line, dash in pdf_tool.find_non_ascii_date_ranges(text):
        warnings.append('Check this date in the employer parser (U+' + f'{ord(dash):04X}' + '): ' + line)
    with fitz.open(pdf) as doc:
        for page_no, page in enumerate(doc, 1):
            for word in page.get_text('words'):
                x0, y0, x1, y1, value, *_ = word
                if x0 < -0.5 or y0 < -0.5 or x1 > page.rect.width + 0.5 or y1 > page.rect.height + 0.5:
                    failures.append(f'Page {page_no}: text outside page boundaries: {value}')
                if y1 > page.rect.height - 28 and not value.isdigit():
                    failures.append(f'Page {page_no}: text enters the calibrated 28pt bottom safety margin: {value}')
    try:
        bbox_pages = layout_tool.parse_pdf(pdf)
        warnings.extend(layout_tool.find_orphans(bbox_pages))
    except RuntimeError as error:
        warnings.append('Bounding-box extraction unavailable: ' + str(error))
    review = None
    if receipt is not None:
        try:
            review = review_tool.verify(pdf, receipt)
        except ValueError as error:
            failures.append(str(error))
    return {'schema': 1, 'pdf': str(pdf), 'sha256': hashlib.sha256(pdf.read_bytes()).hexdigest(),
            'pageCount': pages, 'expectedPageCount': expected_pages, 'extractor': extractor,
            'automatedChecks': 'passed' if not failures else 'failed', 'failures': failures,
            'warnings': warnings, 'independentReview': review or 'missing',
            'deliveryReady': not failures and review is not None,
            'limits': ['v15 template retained; no moderncv geometry or two-page default.',
                       'Whitespace fill thresholds are not acceptance rules.',
                       'Factual support, dates across documents and exact form answers require independent review.',
                       'The receipt validator checks binding and page coverage, not whether inspection occurred.']}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pdf')
    parser.add_argument('--pages', type=int, required=True)
    parser.add_argument('--contains', action='append', default=[])
    parser.add_argument('--receipt')
    parser.add_argument('--out')
    parser.add_argument('--checks-only', action='store_true')
    args = parser.parse_args()
    result = check(args.pdf, args.pages, args.contains, json.loads(Path(args.receipt).read_text()) if args.receipt else None)
    output = json.dumps(result, indent=2) + '\n'
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(output)
    print(output)
    raise SystemExit(0 if result['automatedChecks'] == 'passed' and (args.checks_only or result['deliveryReady']) else 1)
