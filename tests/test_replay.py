"""Private review path exercised with synthetic evidence and reserved example URLs."""
from copy import deepcopy
import json
from pathlib import Path
import runpy
import tempfile
import unittest

from docx import Document
from test_quality import AUDIT, LINE, mod, sample

freeze, review = mod['freeze'], mod['review']
feedback = runpy.run_path(str(AUDIT / 'scripts/feedback.py'))


def fixture():
    source = sample()
    ev = source['requirements'][0]
    claim = source['claims'][0]
    claim.update(adoption_source='https://example.org/company', release_source='https://example.org/release',
                 research=dict(query='Sample Company React', finding='Fictional dated deployment',
                               result='corroborated', release_published='2020-01-01',
                               adoption_published='2022-04-01'))
    plan = dict(jd_text='Required skills\nReact or Angular\nMicroservices', criteria=[
        dict(id='ui', group='technical', required=True, terms=['React', 'Angular'],
             line=2, quote='React or Angular'),
        dict(id='services', group='technical', required=True, terms=['Microservices'],
             line=3, quote='Microservices')])
    case = dict(resume_text=LINE, layout='checked', parse=[True]*5, browsing='available',
                claims=[claim], evidence=dict(ui={k: v for k, v in ev.items()
                                                 if k not in ('id', 'primary', 'group')},
                                             services=dict(status='not demonstrated',
                                                           searched='Skills and both projects')))
    return plan, case


class Replay(unittest.TestCase):
    def setUp(self):
        self.plan, self.case = fixture()
        self.rubric = freeze(self.plan)

    def run_case(self):
        return review(self.rubric, self.case)

    def test_repeated_review(self):
        expected = self.run_case()
        self.assertEqual((expected['jd'], expected['ats']), (50, 75))
        self.assertEqual(expected['execution']['corroborated'], 1)
        for _ in range(10):
            self.assertEqual(self.run_case(), expected)
        self.plan['criteria'].reverse()
        self.assertEqual(freeze(self.plan), self.rubric)

    def test_frozen_change(self):
        self.rubric['criteria'][0]['primary'] = True
        with self.assertRaisesRegex(ValueError, 'drift'):
            self.run_case()

    def test_case_cannot_override(self):
        self.case['evidence']['ui']['weight'] = 10
        with self.assertRaisesRegex(ValueError, 'weights'):
            self.run_case()

    def test_changed_evidence(self):
        before = self.run_case()
        self.case['resume_text'] += '\nSkills: Microservices'
        after = self.run_case()
        self.assertNotEqual(before['case_id'], after['case_id'])
        self.assertEqual(before['rubric_id'], after['rubric_id'])
        self.assertEqual(after['ats'], 100)
        self.assertEqual(before['jd'], after['jd'])

    def test_bad_plan(self):
        for change in [dict(line=3), dict(weight=4), dict(terms=['React', 'react'])]:
            plan = deepcopy(self.plan)
            plan['criteria'][0].update(change)
            with self.assertRaises(ValueError):
                freeze(plan)

    def test_missing_search(self):
        del self.case['claims'][0]['research']
        with self.assertRaisesRegex(ValueError, 'research outcome'):
            self.run_case()

    def test_unavailable(self):
        self.case.update(browsing='unavailable', limitation='No web tool')
        self.assertEqual(self.run_case()['adoption'], 'unavailable')
        self.assertEqual(self.run_case()['execution']['limitation'], 'No web tool')

    def test_inconclusive(self):
        claim = self.case['claims'][0]
        claim.pop('adoption')
        claim.pop('adoption_source')
        claim['research'].update(result='inconclusive', finding='No public evidence located')
        self.assertEqual(self.run_case()['adoption'], 'unverified')

    def test_invalid_source(self):
        self.case['claims'][0]['adoption_source'] = 'undated claim'
        with self.assertRaisesRegex(ValueError, 'source URL'):
            self.run_case()

    def test_no_sections_searched(self):
        del self.case['evidence']['services']['searched']
        with self.assertRaisesRegex(ValueError, 'sections searched'):
            self.run_case()

    def test_export(self):
        result = json.loads(json.dumps(self.run_case()))
        record = dict(role='Developer', jd_text=self.plan['jd_text'],
                      changes=[dict(type='Clarify', section='Projects', basis='jd',
                                    anchor='Microservices', action='Describe a service you owned.',
                                    reason='The posting requires “Microservices”.',
                                    question='How was the service deployed?')], adoption_note='One pairing checked.',
                      explanations=dict(ats=dict(services='The required term is absent.'),
                                        fit=dict(services='Service boundaries are unclear.')))
        with self.assertRaisesRegex(ValueError, 'targeted clarification'):
            feedback['bind_review'](dict(record, changes=[]), result)
        bound = feedback['bind_review'](record, result)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'feedback.docx'
            chat = feedback['build'](bound, path)
            self.assertEqual(chat, '\n\n'.join(p.text for p in Document(path).paragraphs))
            self.assertIn('JD line 3 reads “Microservices”', chat)
            self.assertIn('Skills and both projects', chat)
            self.assertNotIn('example.org', chat)
        with self.assertRaisesRegex(ValueError, 'differs'):
            feedback['bind_review'](dict(record, fit=99), result)
        result['jd'] = 90
        with self.assertRaisesRegex(ValueError, 'changed'):
            feedback['bind_review'](record, result)
