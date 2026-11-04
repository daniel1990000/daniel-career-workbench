"""Read-only preflight of exact selected application bytes. Does not send or certify consent."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import fitz


def module(name, filename):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(filename))
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


writing = module('writing', 'check-writing.py')
artifact = module('artifact', 'verify-artifact.py')
critical = module('critical_answers', 'check-critical-answers.py')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def required_text(obj, key):
    if not isinstance(obj.get(key), str) or not obj[key].strip():
        raise ValueError('Missing ' + key)
    return obj[key]


def bound_file(item):
    path = Path(required_text(item, 'path'))
    data = path.read_bytes()
    if digest(data) != item.get('sha256'):
        raise ValueError('Selected bytes changed: ' + str(path))
    return path, data


def inspect(selection):
    for key in ('uid', 'employer', 'requisition', 'destination', 'channel'):
        required_text(selection, key)
    if selection['channel'] not in ('email', 'portal'):
        raise ValueError('Unknown channel')
    if type(selection.get('strongFit')) is not bool or type(selection.get('requiresOwnerApproval')) is not bool:
        raise ValueError('Explicit fit classification and current owner-approval requirement required')
    items = selection.get('items')
    if not isinstance(items, list) or not items:
        raise ValueError('No selected artifacts')
    results = []
    for item in items:
        path, data = bound_file(item)
        kind = item.get('kind')
        if kind not in ('email', 'inline-cover', 'resume', 'cover-letter', 'combined-packet', 'form-answer', 'preserved-sample'):
            raise ValueError('Only new selected application items may be checked')
        if kind in ('resume', 'cover-letter', 'combined-packet', 'preserved-sample'):
            with fitz.open(path) as document:
                text = '\n'.join(page.get_text() for page in document)
                if kind == 'resume' and len(document) != 1:
                    raise ValueError('Selected resume must be one page')
                if kind == 'combined-packet':
                    resume_pages, cover_pages = item.get('resumePages'), item.get('coverPages')
                    if not isinstance(resume_pages, list) or len(resume_pages) != 1 or not isinstance(cover_pages, list) or not cover_pages:
                        raise ValueError('Combined packet needs explicit one-page resume and cover pages')
                    pages = resume_pages + cover_pages
                    if any(type(n) is not int for n in pages) or sorted(pages) != list(range(1, len(document)+1)):
                        raise ValueError('Combined page roles must cover every page exactly once')
                    resume_text = document[resume_pages[0]-1].get_text()
                    resume_check = writing.check(resume_text, 'form-answer')
                    if resume_check['status'] != 'passed' or writing.ROUTINE.search(resume_text):
                        raise ValueError('Combined resume text fails writing checks')
                    text = '\n'.join(document[n-1].get_text() for n in cover_pages)
            receipt = json.loads(Path(required_text(item, 'reviewReceipt')).read_text())
            artifact.verify(path, receipt)
            if receipt['uid'] != selection['uid']:
                raise ValueError('Artifact review belongs to another vacancy')
            if kind == 'preserved-sample':
                original, _ = bound_file(item.get('preservedSource', {}))
                source_pages = item.get('sourcePages')
                with fitz.open(original) as source_doc, fitz.open(path) as sample_doc:
                    if not isinstance(source_pages, list) or len(source_pages) != len(sample_doc) or any(type(n) is not int or n < 1 or n > len(source_doc) for n in source_pages):
                        raise ValueError('Preserved sample needs one valid source page per selected page')
                    for page, number in zip(sample_doc, source_pages):
                        prior = source_doc[number - 1]
                        if page.rect != prior.rect or page.get_text() != prior.get_text() or page.get_pixmap().samples != prior.get_pixmap().samples:
                            raise ValueError('Preserved sample differs from the bound source page')
                # Preserve original work, citations and disclosures. New prose must use a writing-checked kind.
                results.append({'kind': kind, 'path': str(path), 'sha256': digest(data), 'warnings': ['Original source pages preserved; new-prose writing rules not applied.']})
                continue
            if kind in ('resume', 'combined-packet') and receipt.get('substantiveResumeStatus') != 'passed':
                raise ValueError('Resume completeness/balance review missing')
            if kind == 'combined-packet' and (receipt.get('resumePages') != item['resumePages'] or receipt.get('coverPages') != item['coverPages']):
                raise ValueError('Combined page roles do not match independent review')
        else:
            text = data.decode('utf-8')
        exceptions = item.get('exceptions', [])
        for exception in exceptions:
            bound_file({'path': exception.get('source'), 'sha256': exception.get('sourceSHA256')})
        # Resume has no letter closing, but unsolicited terms are still prohibited.
        check_kind = 'form-answer' if kind == 'resume' else 'cover-letter' if kind in ('inline-cover', 'combined-packet') else kind
        result = writing.check(text, check_kind, exceptions)
        if kind == 'resume' and writing.ROUTINE.search(text):
            raise ValueError('Routine eligibility/pay/start text in resume')
        if kind == 'form-answer':
            request = item.get('employerRequest', {})
            source, raw = bound_file(request)
            if required_text(request, 'question') not in raw.decode('utf-8'):
                raise ValueError('Form question missing from bound employer source')
        if result['status'] != 'passed':
            raise ValueError(str(path) + ': ' + '; '.join(result['failures']))
        results.append({'kind': kind, 'path': str(path), 'sha256': digest(data), 'warnings': result['warnings']})
    kinds = [r['kind'] for r in results]
    if kinds.count('resume') + kinds.count('combined-packet') != 1 or (selection['channel'] == 'email' and kinds.count('email') != 1):
        raise ValueError('Exactly one resume and, for email, one email body required')
    if selection['strongFit'] and not any(k in kinds for k in ('cover-letter', 'inline-cover', 'combined-packet')):
        raise ValueError('Strongest-fit selection needs the cover Daniel will review')
    critical_result = critical.verify(selection)
    # Bind review to destination, role, classification, all selected bytes AND exception/source settings.
    packet_hash = digest(json.dumps(selection, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode())
    return {'status': 'content-checked-review-required', 'packetSHA256': packet_hash, 'items': results, 'criticalAnswers': critical_result}


def preflight(selection, manual_review, owner_approval=None):
    result = inspect(selection)
    if manual_review.get('packetSHA256') != result['packetSHA256']:
        raise ValueError('Manual review does not bind this exact selection')
    required_text(manual_review, 'reviewer')
    required_text(manual_review, 'evidenceRef')
    for field in ('selectedPayloadMatches', 'roleEvidenceChecked', 'employerRequestsChecked', 'resumeCompleteBalanced', 'allRenderedPagesReviewed'):
        if manual_review.get(field) is not True:
            raise ValueError('Manual review missing: ' + field)
    if selection.get('criticalFactsRequired') is True and manual_review.get('criticalAnswersReviewed') is not True:
        raise ValueError('Independent critical-answer review missing')
    if selection['requiresOwnerApproval']:
        if not isinstance(owner_approval, dict) or owner_approval.get('packetSHA256') != result['packetSHA256'] or owner_approval.get('approved') is not True:
            raise ValueError('Daniel approval of this explicitly held exact packet required')
        required_text(owner_approval, 'userMessageRef')
    result['status'] = 'preflight-passed'
    result['limits'] = 'Validates supplied review/approval bindings, not authenticity or judgment. No send authority, browser interlock, hold clearance or post-submit proof. Recheck actual composer/form selection immediately before any separately authorized action.'
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('selection', type=Path)
    parser.add_argument('--review', type=Path)
    parser.add_argument('--owner-approval', type=Path)
    parser.add_argument('--require-critical-answers', action='store_true', help='Required mode for new applications; legacy selections remain unchanged')
    args = parser.parse_args()
    try:
        selection = json.loads(args.selection.read_text())
        if args.require_critical_answers and selection.get('criticalFactsRequired') is not True:
            raise ValueError('New applications require criticalFactsRequired=true and criticalAnswerChecks')
        result = preflight(selection, json.loads(args.review.read_text()), json.loads(args.owner_approval.read_text()) if args.owner_approval else None) if args.review else inspect(selection)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result['status'] == 'preflight-passed' else 2
    except (ValueError, OSError, KeyError, TypeError) as error:
        parser.error(str(error))


if __name__ == '__main__':
    raise SystemExit(main())
