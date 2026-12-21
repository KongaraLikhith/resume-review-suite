"""Fictional regression cases for the practical-evidence and wording checks."""
import json
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest

from docx import Document

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / 'skills/resume-submission-audit'
CHECKER = AUDIT / 'scripts/score.py'
mod = runpy.run_path(str(CHECKER))
score, scan = mod['calculate'], mod['scan']
LINE = 'Prevented stale results by canceling superseded requests in the React search form.'
VAGUE = [
    'React concepts', 'DATABASE CONCEPTS', 'knowledge of SQL', 'Strong knowledge of SQL',
    'Basic understanding', 'working knowledge', 'understanding of React',
    'familiar with React', 'exposure to Kafka', 'proficient in SQL',
    'hands‑on experience with React', 'Experience in React', 'worked on React',
    'Responsible for React', 'involved in React', 'React knowledge',
    'Experience with React', 'React fundamentals', 'Hands-on with React',
    'Proficiency in React', 'Good understanding of databases', 'Familiarity with Kafka',
    'Knowledge   of implementing React', 'Hands-on experience with deploying React applications',
]


def sample(line=LINE):
    row = dict(id='ui', group='technical', status='strong', primary=True,
               evidence=line, section='project', location='Project 1, bullet 1', claim_ids=['C1'])
    claim = dict(id='C1', employer='Sample Company', technology='React', start='2022-01',
                 end='2023-12', use='2023-04', release='2020-01', release_source='fixture',
                 adoption='2022-04', adoption_source='fixture', candidate_basis='work notes',
                 architecture='checked')
    return dict(requirements=[row], resume_text=line, terms=[{'present':True}], parse=[True]*5,
                claims=[claim])


def codes(result):
    return {entry['code'] for entry in result['issues']}


class Quality(unittest.TestCase):
    def test_rules_ship_identically(self):
        master = (ROOT / 'Resume-Review-Suite.md').read_text()
        self.assertIn(CHECKER.read_text(), master)
        for d in ('resume-submission-audit', 'resume-builder', 'resume-tailor'):
            folder = ROOT / 'skills' / d
            rules = (folder / 'references/quality.md').read_text()
            self.assertEqual(rules, (AUDIT / 'references/quality.md').read_text())
            self.assertIn(rules.strip(), master)
            self.assertIn('references/quality.md', (folder / 'SKILL.md').read_text())

    def test_generic_claims_cannot_be_marked_strong(self):
        for line in VAGUE:
            with self.subTest(line=line):
                result = score(sample(line))
                self.assertIn('vague_wording', codes(result))
                self.assertEqual(result['jd'], 0)
                self.assertEqual(result['ats'], 100)
                self.assertEqual(result['gate'], 'NOT READY')

    def test_specific_results(self):
        for tech, line in [('React', LINE), ('SQL', 'Prevented duplicate invoices by ranking SQL records per invoice.'),
                           ('WebSphere', 'Restored checkout by rotating WebSphere credentials and verifying database connectivity.')]:
            data = sample(line)
            data['claims'][0]['technology'] = tech
            self.assertEqual(score(data)['jd'], 100)
            self.assertEqual(score(data)['gate'], 'MANUAL CHECKS REQUIRED')

    def test_terms_in_context(self):
        for line in ['Built a knowledge base for support tickets.', 'Tested a proof-of-concept implementation.',
                     'Integrated a knowledge graph into search.', 'Professional Experience', 'Work Experience',
                     'Technical Experience', 'Project Experience', 'Experience:', 'Work History']:
            self.assertFalse(scan(line), line)

    def test_action_and_negative_language(self):
        for line in ['SQL, React, Java, infrastructure', 'Skills: React, SQL, Test, Java',
                     'Never implemented React on this project.', 'Implemented React.']:
            self.assertEqual(score(sample(line))['jd'], 0, line)

    def test_bare_verb_plus_list(self):
        for line in ['Implemented React and SQL.', 'Developed multiple React applications.',
                     'Implemented React for various projects.']:
            self.assertIn('missing_task_context', codes(score(sample(line))))

    def test_no_silent_practical_override(self):
        data = sample('React concepts')
        row = data['requirements'][0]
        row['hands_on'] = False
        self.assertEqual(score(data)['jd'], 0)
        self.assertIn('missing_jd_exception', codes(score(data)))

    def test_incorrect_or_missing_citations(self):
        for key, value in [('section','skills'), ('section','summary'), ('location',''),
                           ('claim_ids',[]), ('claim_ids',['unknown']), ('evidence',''),
                           ('evidence','Built React features for orders.')]:
            data = sample()
            data['requirements'][0][key] = value
            self.assertEqual(score(data)['jd'], 0, key)
        data = sample()
        data['claims'][0]['technology'] = 'Java'
        self.assertIn('tool_not_in_quote', codes(score(data)))

    def test_duplicated_work(self):
        copied = LINE.replace('Prevented','Avoided').replace('search form','search page')
        results = scan('\n'.join([LINE, LINE.upper(), copied, 'Prevented errors by validating API calls.']))
        self.assertEqual({r['code'] for r in results}, {'duplicate','near_duplicate','repeated_opening'})

    def test_protected_fields(self):
        data = sample()
        data['protected'] = ['Sample Company']
        self.assertIn('missing_locked_text', codes(score(data)))
        self.assertEqual(score(data)['gate'], 'NOT READY')

    def test_impossible_dates(self):
        for key, value in [('release','2025-01'),('use','2024-01'),('release','2023-06')]:
            data = sample()
            data['claims'][0][key] = value
            self.assertEqual(score(data)['jd'], 0)
            self.assertEqual(score(data)['gate'], 'NOT READY')

    def test_unrelated_existing_claim_also_checked(self):
        data = sample()
        data['claims'].append(dict(data['claims'][0], id='C2', technology='Example', release='2024-05'))
        self.assertEqual(score(data)['gate'], 'NOT READY')

    def test_late_adoption_and_internal_confirmation(self):
        data = sample()
        data['claims'][0]['adoption'] = '2025-05'
        self.assertEqual(score(data)['gate'], 'NEEDS REVIEW')
        self.assertIn('unverified_adoption', codes(score(data)))
        data['claims'][0]['internal_confirmation'] = 'Candidate confirmed project use'
        self.assertEqual(codes(score(data)), {'internal_only'})

    def test_incomplete_evidence(self):
        for field in ['release_source','candidate_basis','architecture','adoption_source','employer']:
            data = sample()
            del data['claims'][0][field]
            self.assertEqual(score(data)['gate'], 'NEEDS REVIEW', field)
        data = sample()
        data['claims'][0]['release'] = '2023-01'
        del data['claims'][0]['use']
        self.assertIn('confirm_first_use', codes(score(data)))

    def test_unknown_inputs(self):
        data = sample()
        data['parse'] = [True, True, None, True, True]
        self.assertIsNone(score(data)['ats'])
        self.assertEqual(score(data)['gate'], 'NEEDS REVIEW')
        data['claims'][0]['use'] = '2022-13'
        with self.assertRaises(ValueError):
            score(data)

    def test_docx_scan_and_score_cli(self):
        doc = Document()
        doc.sections[0].header.paragraphs[0].text = 'Knowledge of SQL'
        p = doc.add_paragraph('React con')
        p.add_run('cepts').bold = True
        doc.add_table(rows=1, cols=1).cell(0,0).text = 'Familiar with Kafka'
        doc.add_paragraph(LINE)
        with tempfile.TemporaryDirectory() as folder:
            name = Path(folder) / 'fictional.docx'
            doc.save(name)
            original = name.read_bytes()
            findings = subprocess.check_output([sys.executable, str(CHECKER), '--scan', str(name)])
            self.assertEqual(len(json.loads(findings)['issues']), 3)
            outcome = subprocess.check_output([sys.executable, str(CHECKER), '--resume', str(name)],
                                               input=json.dumps(sample()).encode())
            self.assertEqual(json.loads(outcome)['gate'], 'NEEDS REVIEW')
            self.assertEqual(name.read_bytes(), original)
