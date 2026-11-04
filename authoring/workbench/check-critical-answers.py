"""Check declared critical work answers against bound candidate facts and selected bytes.
This is a local preparation check, not an ATS/backend or submission interlock.
"""
import datetime
import hashlib
import json
from pathlib import Path
import re

AUTH = re.compile(r'\b(eligib\w*|authori[sz]\w*|sponsor\w*|work\s+permit|work\s+visa|right\s+to\s+work|permission|permitt\w*|allow\w*)\b', re.I)
WORK = re.compile(r'\b(work|employment|canada|country|sponsor\w*|permit|visa)\b', re.I)
CAN_WORK = re.compile(r'\b(can|may|could|will|are|do)\s+you\b.*\bwork\b.*\bcanad(a|ian)\b', re.I)
SIMPLE_CURRENT = re.compile(r'\b(legally\s+)?(eligible|authori[sz]ed)\s+to\s+work\s+(?:for\s+any\s+employer\s+)?in\s+canada\b', re.I)
COMPOUND = re.compile(r'\b(sponsor\w*|permit|visa|permanent\w*|indefinit\w*|citizen\w*|residen\w*|without|restriction\w*|unrestricted|not|ever|and|or|if|unless|only|provided)\b', re.I)


def bound(binding):
    if not isinstance(binding, dict) or not binding.get('path'):
        raise ValueError('Critical answers need a bound source')
    path = Path(binding['path'])
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != binding.get('sha256'):
        raise ValueError('Critical-answer source bytes changed: ' + str(path))
    return data


def choice(text):
    normalized = ' '.join(text.lower().split())
    safe_yes = {'yes', 'yes, with a work permit', 'yes, i possess a temporary work permit', 'yes - for any employer in canada',
                'yes - any employer', 'yes/oui', 'yes, i am eligible to work in canada.'}
    if normalized in safe_yes:
        return 'yes'
    if normalized == 'no':
        return 'no'
    raise ValueError('Automatic critical check requires an exact Yes or No or a supported affirmative label; qualified text needs separate review')


def needs_check(question):
    return bool((AUTH.search(question) and WORK.search(question)) or CAN_WORK.search(question))


def simple_current(question):
    return bool(SIMPLE_CURRENT.search(question) and not COMPOUND.search(question))


def foreign_context(question):
    return bool(re.search(r'\b(united states|united kingdom|USA|UK)\b', question, re.I)
                or re.search(r'\bUS\b|\bU\.S\.', question))


def verify(selection, *, today=None):
    if selection.get('criticalFactsRequired') is not True:
        return {'status': 'legacy-not-requested', 'checkedAnswers': 0}
    today = today or datetime.datetime.now(datetime.timezone.utc).date()
    checks = selection.get('criticalAnswerChecks')
    if not isinstance(checks, list):
        raise ValueError('New critical-facts selections need an explicit criticalAnswerChecks list')
    form_items = [item for item in selection['items'] if item.get('kind') == 'form-answer']
    canonical_paths = [str(Path(item['path']).resolve()) for item in form_items]
    if len(set(canonical_paths)) != len(canonical_paths):
        raise ValueError('Critical review requires a unique answer file for each selected question')
    answers = {item['path']: item for item in form_items}
    expected_paths = {path for path, item in answers.items() if needs_check(item.get('employerRequest', {}).get('question', ''))}
    seen = set()
    results = []
    for check in checks:
        path = check.get('answerPath')
        if path not in answers or path in seen:
            raise ValueError('Critical answer must identify one unique selected form-answer')
        seen.add(path)
        item = answers[path]
        if check.get('answerSHA256') != item.get('sha256'):
            raise ValueError('Critical answer binding differs from selected bytes')
        raw_answer = bound(item).decode('utf-8').strip()
        question = item['employerRequest']['question']
        kind = check.get('kind')
        answer = raw_answer if kind == 'source_specific' else choice(raw_answer)
        profile = json.loads(bound(check.get('candidateProfile')).decode('utf-8'))
        facts = {fact['id']: fact for fact in profile.get('facts', [])}
        def fact(name):
            value = facts.get(name)
            if not value or value.get('status') not in ('confirmed', 'user-confirmed', 'user-saved'):
                raise ValueError('Unconfirmed candidate fact: ' + name)
            return value.get('value')
        def valid_open_permit():
            if fact('workPermitType') != 'open':
                raise ValueError('Current automatic rule requires confirmed open permit facts')
            expiry = datetime.date.fromisoformat(fact('workPermitExpiryDate'))
            if expiry < today:
                raise ValueError('Current work authorization needs review: permit expiry has passed')
        if simple_current(question) and kind != 'current_canada_work_eligibility':
            raise ValueError('Plain current Canadian eligibility cannot use another question kind')
        if kind == 'current_canada_work_eligibility':
            if not simple_current(question):
                raise ValueError('Compound or differently worded eligibility question needs source-specific review')
            valid_open_permit()
            if 'any employer' in (question + ' ' + raw_answer).lower() and fact('workPermitWorkRestrictions') != 'none':
                raise ValueError('Any-employer answer needs confirmed absence of printed work restrictions')
            expected = 'yes'
        elif kind == 'current_canada_work_permit_required':
            if not re.search(r'\b(require|need)\w*\b', question, re.I) or not re.search(r'work\s+permit|\bvisa\b', question, re.I) or re.search(r'\b(sponsor\w*|future|permanent\w*|indefinit\w*|without|not|employer|company|organi[sz]ation|obtain\w*|arrang\w*|support\w*)\b', question, re.I):
                raise ValueError('Permit requirement must stay separate from sponsorship and permanent status')
            if check.get('country') != 'Canada' or foreign_context(question):
                raise ValueError('Current permit rule needs explicit reviewed country Canada')
            valid_open_permit()
            expected = 'yes'
        elif kind == 'employer_sponsorship':
            if check.get('country') != 'Canada' or foreign_context(question):
                raise ValueError('Saved sponsorship answer needs reviewed Canadian country context')
            if not re.search(r'\bsponsor\w*\b', question, re.I) or not re.search(r'\b(require|need)\w*\b', question, re.I) or re.search(r'\b(without|not)\b', question, re.I):
                raise ValueError('Sponsorship rule needs an affirmative sponsorship question')
            if str(fact('futureSponsorship')).lower() != 'no':
                raise ValueError('No supported sponsorship answer for this rule')
            expected = 'no'
        elif kind == 'source_specific':
            if check.get('scopeResolved') is not True:
                raise ValueError('Unresolved critical-question scope must stay on hold')
            evidence = check.get('candidateEvidence')
            source = bound(evidence).decode('utf-8')
            quote = evidence.get('quote')
            if not isinstance(quote, str) or not quote.strip() or quote not in source:
                raise ValueError('Source-specific critical answer needs an exact candidate-evidence quote')
            expected = check.get('expectedAnswer')
            if expected is None and check.get('expectedChoice') in ('yes', 'no'):
                # Legacy binary spelling within this new review structure.
                answer = choice(raw_answer)
                expected = check['expectedChoice']
            if not isinstance(expected, str) or not expected.strip() or not check.get('reviewReason'):
                raise ValueError('Source-specific critical answer needs an exact reviewed answer and reason')
            if check.get('candidateFactId'):
                fact_value = str(fact(check['candidateFactId'])).strip()
                if fact_value.lower() != expected.strip().lower():
                    raise ValueError('Reviewed answer conflicts with the selected explicit candidate fact')
            if re.search(r'\bongoing\b', question, re.I):
                resolution = check.get('scopeResolution', {})
                if resolution.get('kind') not in ('candidate_answer_to_exact_question', 'candidate_standing_answer', 'employer_definition'):
                    raise ValueError('Undefined ongoing authorization cannot be inferred from permit expiry')
                resolution_text = bound(resolution).decode('utf-8')
                quote = resolution.get('quote')
                if not isinstance(quote, str) or not quote.strip() or quote not in resolution_text:
                    raise ValueError('Ongoing authorization needs bound exact clarification evidence')
                if choice(raw_answer) == 'yes':
                    valid_open_permit()
        else:
            raise ValueError('Unknown critical-answer kind')
        if answer != expected:
            raise ValueError('Critical answer conflicts with bound candidate facts: ' + question)
        results.append({'path': path, 'kind': kind, 'choice': answer, 'status': 'passed'})
    if expected_paths - seen:
        raise ValueError('Work-authorization questions missing critical-answer review: ' + ', '.join(sorted(expected_paths - seen)))
    return {'status': 'passed', 'checkedAnswers': len(results), 'answers': results,
            'limits': 'Checks declared meaning, selected bytes and bound facts. Human review must verify question polarity, country and source applicability. It cannot read ATS-stored answers or prevent employer rejection.'}
