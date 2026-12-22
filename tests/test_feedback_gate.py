"""Synthetic candidate feedback. Rejected suggestions must never create a Word file."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from docx import Document
from test_suite import example, feedback


class FeedbackGate(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / 'candidate.docx'
        self.data = example('management')

    def reject(self, pattern):
        with self.assertRaisesRegex(ValueError, pattern):
            feedback(self.data, self.path)
        self.assertFalse(self.path.exists())

    def change(self, suggestion, basis='defect', anchor='Summary repeats the last role'):
        self.data['changes'] = [dict(type='Optional', section='Summary', action='Review wording.',
                                     reason='Check this passage.', suggestion=suggestion,
                                     basis=basis, anchor=anchor)]

    def test_optional_advice(self):
        for suggestion, kind in [
                ('Cut the summary to 4 or 5 bullets.', 'length'),
                ('Condense to a two-page resume.', 'length'),
                ('Add your education.', 'education'),
                ('Move contact details into plain paragraphs.', 'layout'),
                ('Drop Senior because your titles lack it.', 'seniority'),
                ('Change past runtime versions because support ended.', 'lifecycle')]:
            with self.subTest(suggestion=suggestion):
                self.change(suggestion)
                self.reject(kind)

    def test_no_bypass_in_next_step_or_note(self):
        for key in ('next', 'strength', 'score_note', 'adoption_note'):
            self.data = example('management')
            self.data[key] = 'Limit the resume to two pages.'
            self.reject('length')

    def test_limit_must_match(self):
        self.data['instructions'] = 'Maximum two pages.'
        self.change('Use 3 pages.', 'limit', self.data['instructions'])
        self.reject('length')
        self.change('Use 2 pages.', 'limit', self.data['instructions'])
        self.assertIn('Use 2 pages.', feedback(self.data, self.path))

    def test_defect_or_source_required(self):
        self.data['changes'][0]['anchor'] = 'Unrelated requirement'
        self.reject('quotation')
        self.data['changes'][0].pop('basis')
        self.reject('source')

    def test_parse_evidence(self):
        self.change('Move contact details into plain paragraphs.', 'parse',
                    'The contact line is in a table')
        self.reject('layout')
        self.data['changes'][0]['anchor'] = 'Email omitted from extracted header text'
        self.assertIn('Move contact', feedback(self.data, self.path))

    def test_degree_required_by_jd(self):
        self.data['jd_text'] = 'Degree required.'
        self.change('Confirm your degree.', 'jd', self.data['jd_text'])
        self.assertIn('Confirm your degree', feedback(self.data, self.path))

    def test_reject_missing_adoption(self):
        self.data.pop('adoption')
        self.reject('verification')

    def test_reject_rounded_mismatch(self):
        self.data['fit'] = 88.6
        self.data['losses']['fit'] = [dict(lost=6.8, reason='service gap'),
                                      dict(lost=4.5, reason='team evidence')]
        self.reject('Unreconciled')

    def test_balanced_display_and_parity(self):
        self.data['fit'] = 88.62
        self.data['losses']['fit'] = [dict(lost=6.84, reason='service gap'),
                                      dict(lost=4.54, reason='team evidence')]
        chat = feedback(self.data, self.path)
        self.assertIn('88.6/100', chat)
        self.assertIn('11.4 points. 6.9 for service gap • 4.5 for team evidence', chat)
        self.assertEqual(chat, '\n\n'.join(p.text for p in Document(self.path).paragraphs))
        self.assertNotIn(self.data['jd_text'], chat)

    def test_unknown_and_perfect(self):
        self.data.update(ats=None, fit=100, losses={'fit': []},
                         unavailable={'ats': 'Extraction could not be checked.'})
        chat = feedback(self.data, self.path)
        self.assertIn('Extraction could not be checked.', chat)
        self.assertIn('JD match has no deductions', chat)

    def test_reject_free_text_score(self):
        self.data['score_note'] = 'ATS lost 3 points.'
        self.reject('ledger')
