import importlib.util
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location('writing', Path(__file__).with_name('check-writing.py'))
writing = importlib.util.module_from_spec(spec)
spec.loader.exec_module(writing)


class WritingChecks(unittest.TestCase):
    def letter(self, body='Please find my resume attached.'):
        return 'Hi team,\n\n' + body + '\n\n' + writing.CLOSING

    def test_selected_closing_and_layout_whitespace(self):
        self.assertEqual(writing.check(self.letter(), 'cover-letter')['status'], 'passed')
        wrapped = self.letter().replace('interested in', 'interested\nin')
        self.assertEqual(writing.check(wrapped, 'cover-letter')['status'], 'passed')
        for text in (self.letter().replace('Daniel', 'Daniel Spurr'), self.letter() + '\nThanks',
                     self.letter().replace('I’m', 'I am')):
            self.assertIn('required-closing-missing-or-changed', writing.check(text, 'email')['failures'])

    def test_accents_and_unicode_normalization(self):
        for word in ('résumé', 'resumé', 're\u0301sume\u0301', 'RÉSUMÉS'):
            self.assertIn('use-plain-resume', writing.check(self.letter(word), 'email')['failures'])
        self.assertEqual(writing.check(self.letter('resume'), 'email')['failures'], [])

    def test_individual_boilerplate_topics(self):
        for phrase in ('My work permit is valid.', 'No sponsorship required.',
                       'I am authorized to work in Canada.', 'My salary expectation is CAD75,000.',
                       'I am available immediately.', 'I can start immediately.'):
            self.assertTrue(writing.check(self.letter(phrase), 'cover-letter')['failures'])

    def test_required_answer_exception_is_exact_and_source_bound(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / 'advert.txt'
            source.write_text('State your salary expectation in your cover letter.')
            answer = 'My salary expectation is CAD55,000.'
            exception = {'text': answer, 'source': str(source), 'question': source.read_text()}
            self.assertEqual(writing.check(self.letter(answer), 'cover-letter', [exception])['failures'], [])
            # An exception cannot clear a second occurrence or another topic.
            self.assertTrue(writing.check(self.letter(answer + ' ' + answer), 'cover-letter', [exception])['failures'])
            exception['question'] = 'A question the employer did not ask'
            with self.assertRaises(ValueError):
                writing.check(self.letter(answer), 'cover-letter', [exception])

    def test_historical_and_source_text_are_not_rewritten_or_certified(self):
        for kind in ('historical', 'source'):
            self.assertEqual(writing.check('résumé — sponsorship', kind)['status'], 'not-applicable')

    def test_form_answers_keep_required_content_without_letter_ending(self):
        self.assertEqual(writing.check('My work permit expires in the confirmed month.', 'form-answer')['failures'], [])
        self.assertIn('use-plain-resume', writing.check('résumé', 'form-answer')['failures'])

    def test_length_is_advisory_and_empty_is_failure(self):
        result = writing.check(self.letter(), 'email')
        self.assertEqual(result['status'], 'passed')
        self.assertTrue(result['warnings'])
        self.assertIn('empty-text', writing.check('', 'form-answer')['failures'])
        self.assertIn('remove-em-dash', writing.check(self.letter('Evidence — example'), 'cover-letter')['failures'])


if __name__ == '__main__':
    unittest.main()
