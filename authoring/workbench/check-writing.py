"""Bounded checks for selected new application text; never certifies tone or facts."""
import argparse
import hashlib
import json
import re
import unicodedata
from pathlib import Path

CLOSING = "I’m really interested in the role and I’d love to hear back.\n\nKind regards,\nDaniel"
KINDS = ('email', 'cover-letter', 'form-answer', 'historical', 'source')
ROUTINE = re.compile(
    r'\b(?:work\s+(?:permit|authori[sz]ation)|(?:authori[sz]ed|eligible|right)\s+to\s+work|'
    r'sponsor(?:ship|ed|ing)?|permit\s+(?:expiry|expires|valid|until|through)|'
    r'(?:CAD|C\$)\s*\$?\s*\d[\d,.]*|advertised\s+(?:pay|salary|hourly\s+rate)|annual\s+base|'
    r'(?:salary|compensation|pay)\s+(?:expectation\w*|requirement\w*)|'
    r'(?:available|availability)\s+(?:to\s+start\s+)?immediately|immediate\s+(?:start|availability)|'
    r'(?:start|begin)\s+immediately)\b', re.I)


def normalized(text):
    return ' '.join(unicodedata.normalize('NFC', text).split())


def check(text, kind, exceptions=()):
    if kind not in KINDS:
        raise ValueError('Choose an explicit document kind.')
    if not isinstance(exceptions, (list, tuple)) or any(not isinstance(item, dict) for item in exceptions):
        raise ValueError('Exceptions must be a JSON list of objects.')
    result = {'kind': kind, 'totalWords': len(text.split()), 'failures': [], 'warnings': [],
              'limits': 'Pattern checks only; factual, role-specific, human-tone and artifact review still required.'}
    if kind in ('historical', 'source'):
        result['status'] = 'not-applicable'
        return result
    if not text.strip():
        result['failures'].append('empty-text')
    value = unicodedata.normalize('NFC', text)
    if any('é' in word.lower() for word in re.findall(r'\br[eé]sum[eé]s?\b', value, re.I)):
        result['failures'].append('use-plain-resume')
    if '—' in value:
        result['failures'].append('remove-em-dash')
    if kind in ('email', 'cover-letter'):
        if not normalized(value).endswith(normalized(CLOSING)):
            result['failures'].append('required-closing-missing-or-changed')
        # Exceptions remove one exact required answer, never a whole document or rule.
        remaining = value
        for item in exceptions:
            if not all(isinstance(item.get(k), str) and item[k].strip()
                       for k in ('text', 'source', 'question')):
                raise ValueError('Each employer-required exception needs text, source and exact question.')
            source = Path(item['source'])
            if not source.is_file() or item['question'] not in source.read_text(encoding='utf-8'):
                raise ValueError('Exception question must occur in the saved UTF-8 employer source.')
            excerpt = unicodedata.normalize('NFC', item['text'])
            if excerpt not in remaining or not ROUTINE.search(excerpt):
                raise ValueError('Exception must match an actual flagged employer-required answer.')
            remaining = remaining.replace(excerpt, '', 1)
        found = sorted(set(m.group(0) for m in ROUTINE.finditer(remaining)))
        if found:
            result['failures'].append('routine-eligibility-or-terms: ' + ', '.join(found))
        if kind == 'email':
            body = re.sub(r'^Subject:.*\n', '', value, flags=re.I).strip()
            body = re.sub(r'^(?:Hi|Hello|Dear)\b[^\n]*\n', '', body).strip()
            body = re.sub(r'Kind regards,\s*Daniel\s*$', '', body).strip()
            result['bodyWords'] = len(body.split())
            if not 75 <= result['bodyWords'] <= 100:
                result['warnings'].append('Review email length against the 75–100-word target; retain required content.')
    elif exceptions:
        raise ValueError('Form answers do not need boilerplate exceptions or a letter closing.')
    result['status'] = 'failed' if result['failures'] else 'passed'
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', type=Path, help='Exact new UTF-8 text, or text extracted from the selected PDF')
    parser.add_argument('--kind', required=True, choices=KINDS)
    parser.add_argument('--exceptions', type=Path, help='JSON list of exact employer-required answer exceptions')
    args = parser.parse_args()
    try:
        result = check(args.file.read_text(encoding='utf-8'), args.kind,
                       json.loads(args.exceptions.read_text()) if args.exceptions else [])
        result.update(file=str(args.file), sha256=hashlib.sha256(args.file.read_bytes()).hexdigest())
    except (ValueError, OSError, TypeError) as error:
        parser.error(str(error))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if result['status'] == 'failed' else 0


if __name__ == '__main__':
    raise SystemExit(main())
