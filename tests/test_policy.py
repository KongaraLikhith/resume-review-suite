"""Fictional cases for the review and feedback boundaries."""
import runpy
import unittest

from test_quality import AUDIT, LINE, codes, sample, score


def frontend():
    data = sample()
    row = data['requirements'][0]
    evidence = {k: row.pop(k) for k in ('section', 'status', 'location', 'claim_ids', 'evidence')}
    data['jd_text'] = 'Required skills\nAngular or React'
    row.update(jd_quote='Angular or React', jd_location='Required skills',
               alternatives=[dict(status='not demonstrated'), evidence])
    data['terms'] = [dict(id='ui', any_of=[False, True])]
    return data


class Policy(unittest.TestCase):
    def test_either_branch_is_enough(self):
        data = frontend()
        for i in (1, 0):
            result = score(data)
            self.assertEqual(result['choices']['ui'], i)
            self.assertEqual((result['jd'], result['ats']), (100, 100))
            self.assertEqual(result['issues'], [])
            data['requirements'][0]['alternatives'].reverse()
            data['terms'][0]['any_of'].reverse()

    def test_or_evidence_is_not_pooled(self):
        data = frontend()
        a, b = data['requirements'][0]['alternatives']
        a.update(status='strong', evidence=b.pop('evidence'))
        self.assertEqual(score(data)['jd'], 0)

    def test_invalid_options(self):
        data = frontend()
        data['terms'][0]['any_of'] = [False, 'false']
        with self.assertRaises(ValueError):
            score(data)
        data = frontend()
        data['requirements'][0]['alternatives'][0]['group'] = 'preferred'
        with self.assertRaises(ValueError):
            score(data)

    def test_untraceable_requirement(self):
        data = frontend()
        data['requirements'][0]['jd_quote'] = 'Microservices'
        with self.assertRaisesRegex(ValueError, 'quotation'):
            score(data)

    def test_deductions_reconcile(self):
        data = frontend()
        data['jd_text'] += '\nMicroservices\nPreferred skills\nSQL'
        for name, group in [('Microservices', 'technical'), ('SQL', 'preferred')]:
            data['requirements'].append(dict(id=name, group=group, status='not demonstrated',
                                            jd_quote=name, jd_location='Skills'))
            data['terms'].append(dict(id=name, present=False))
        data['parse'][1] = False
        result = score(data)
        for name in ('ats', 'jd'):
            rows = result['breakdown'][name]
            self.assertAlmostEqual(sum(r['lost'] for r in rows), 100-result[name])
            self.assertAlmostEqual(sum(r['earned'] for r in rows), result[name])
        self.assertIn('required_evidence_gap', codes(result))
        self.assertEqual(result['breakdown']['jd'][1]['jd_quote'], 'Microservices')

    def test_unknown_parse(self):
        data = frontend()
        data['parse'][3] = None
        self.assertIsNone(score(data)['breakdown']['ats'])
        self.assertIsNone(score(data)['ats'])

    def test_repetition_advisory(self):
        data = frontend()
        data['resume_text'] = '\n'.join([LINE, 'Built a cache for tax lookups.',
                                         'Built release checks for broken URLs.',
                                         'Built dashboards showing service response times.'])
        result = score(data)
        self.assertEqual(codes(result), {'repeated_opening'})
        self.assertEqual(result['gate'], 'MANUAL CHECKS REQUIRED')

    def test_private_note_in_candidate_output(self):
        module = runpy.run_path(str(AUDIT / 'scripts/feedback.py'))
        record = dict(role='Developer', changes=[], score_note='Recruiter-only note for Case B')
        with self.assertRaisesRegex(ValueError, 'private review'):
            list(module['paragraphs'](record))

    def test_shared_instructions(self):
        rules = (AUDIT / 'references/quality.md').read_text()
        for phrase in ('Ignore account memory', 'No default page or bullet limits',
                       'Never downgrade solely', 'independent deployment',
                       'Unknown parsing means ATS unavailable'):
            self.assertIn(phrase, rules)
