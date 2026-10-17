"""Validate a new PDF's independently supplied factual and every-page review receipt.
This checks binding and coverage; human inspection is not inferred from the receipt.
Usage: python authoring/workbench/verify-artifact.py PDF RECEIPT.json
"""
import hashlib
import json
import sys
from pathlib import Path
import fitz


def verify(pdf, receipt):
    source = Path(pdf)
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    with fitz.open(source) as document:
        pages = len(document)
    if not isinstance(receipt, dict) or pages < 1:
        raise ValueError('A nonempty PDF and review receipt are required.')
    if receipt.get('sha256') != digest or type(receipt.get('pageCount')) is not int or receipt.get('pageCount') != pages:
        raise ValueError('The receipt does not match the exact PDF bytes and page count.')
    if receipt.get('independent') is not True or receipt.get('factualStatus') != 'passed' or receipt.get('visualStatus') != 'passed':
        raise ValueError('Independent factual and visual review must both pass.')
    for key in ('uid', 'reviewer', 'author', 'receiptId', 'candidateEvidenceRef', 'vacancyEvidenceRef'):
        if not isinstance(receipt.get(key), str) or not receipt[key].strip():
            raise ValueError(f'Missing {key}.')
    if receipt['reviewer'] == receipt['author']:
        raise ValueError('The author cannot be their own independent reviewer.')
    inspected = receipt.get('pdfPagesInspected')
    if not isinstance(inspected, list) or any(type(n) is not int for n in inspected) or inspected != list(range(1, pages + 1)):
        raise ValueError('Review must cover every actual PDF page, once, in order.')
    return {'status': 'passed', 'sha256': digest, 'pageCount': pages, 'receiptId': receipt['receiptId'], 'inspectionClaim': 'Supplied by the independent reviewer; not proven by this validator.'}


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    print(json.dumps(verify(sys.argv[1], json.loads(Path(sys.argv[2]).read_text())), indent=2))
