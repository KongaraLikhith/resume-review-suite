import json
from pathlib import Path
import re
import runpy
import tempfile
import unittest
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from docx import Document

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / 'skills'
AUDIT = SKILLS / 'resume-submission-audit'
TRACK = SKILLS / 'candidate-submission-tracker'
tracker = runpy.run_path(str(TRACK / 'scripts/tracker.py'))
score = runpy.run_path(str(AUDIT / 'scripts/score.py'))['calculate']
compare = runpy.run_path(str(AUDIT / 'scripts/revalidate.py'))['compare']
feedback = runpy.run_path(str(AUDIT / 'scripts/feedback.py'))['build']


def example(ref):
    text = (AUDIT / 'references' / (ref + '.md')).read_text()
    return json.loads(text.split('```json')[1].split('```')[0])


class Review(unittest.TestCase):
    def test_skill_integrity(self):
        skills = sorted(SKILLS.glob('*/SKILL.md'))
        self.assertEqual(len(skills), 5)
        for file in skills:
            text = file.read_text()
            self.assertIn('name: ' + file.parent.name + '\n', text)
            for ref in re.findall(r'(?:references|scripts|assets)/[\w.-]+\.(?:md|py|xlsx)', text):
                self.assertTrue((file.parent / ref).is_file(), ref)
        scripts = list(SKILLS.glob('*/scripts/score.py'))
        self.assertEqual(len(scripts), 3)
        self.assertEqual(len(set(f.read_bytes() for f in scripts)), 1)

    def test_layout_boundary(self):
        for f in SKILLS.rglob('*'):
            if f.is_file():
                self.assertNotIn(f.suffix.lower(), ['.docx','.pdf','.doc','.rtf','.odt','.zip'])
                self.assertNotIn(f.name, ['build_docx.py','input.md'])
        self.assertEqual(list(SKILLS.rglob('*.xlsx')), [TRACK / 'assets/Submission_Tracker.xlsx'])

    def test_skill_only(self):
        d = example('validation')
        self.assertEqual(score(d)['ats'], 100)
        self.assertEqual(score(d)['jd'], 0)
        d['parse'][0] = None
        self.assertIsNone(score(d)['ats'])

    def test_revalidate(self):
        d = example('revalidation')
        before, after = d['previous'], d['current']
        self.assertEqual(compare(before, after)['scores']['fit']['delta'], 14)
        before['version'] = 'V3'
        self.assertEqual(compare(after, before)['counts'], {'reopened': 1})
        after['jd'] = 'J2'
        self.assertIsNone(compare(before, after)['scores']['fit']['delta'])
        after['case'] = 'C2'
        with self.assertRaises(ValueError):
            compare(before, after)

    def test_docx_matches_chat(self):
        d = example('management')
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'feedback.docx'
            chat = feedback(d, path)
            self.assertEqual(chat, '\n\n'.join(p.text for p in Document(path).paragraphs))
            for item in ['90/100', '76/100', d['score_note']]:
                self.assertIn(item, chat)
            with self.assertRaises(ValueError):
                feedback(dict(d, manager='Internal only'), Path(tmp) / 'other.docx')


class Tracking(unittest.TestCase):
    def setUp(self):
        data = {k: 'Sample' for k in tracker['REQUIRED']}
        data.update({'Submission ID': 'S1', 'Last Updated': '2026-01-01',
                     'Submission Date': '2026-01-01', 'Current Status': 'Submitted',
                     'Email': 'example@example.org', 'Phone Number': '+1 202 555 0100',
                     'Years of Experience': '7+'})
        self.req = dict(confirmed=True, fields=data, action='add', existing=[])

    def test_unconfirmed(self):
        for value in (False, None, 1, 'yes'):
            with self.assertRaises(ValueError):
                tracker['plan'](dict(self.req, confirmed=value))

    def test_missing_contact_or_wrong_columns(self):
        for key, value in [('Email',''),('Phone Number',''),('Resume Version','V1'),('ATS Score','90'),('JD Match Score','80'),('Comments','=1+1')]:
            with self.assertRaises(ValueError):
                tracker['plan'](dict(self.req, fields={**self.req['fields'], key:value}))

    def test_duplicate_across_vendors(self):
        first = tracker['plan'](self.req)
        self.assertEqual(first['Years of Experience'], '7+')
        self.req['existing'] = [first]
        self.req['fields'].update({'Submission ID':'S2', 'Vendor Name':'Another vendor'})
        with self.assertRaises(ValueError):
            tracker['plan'](self.req)

    def test_placement(self):
        first = tracker['plan'](self.req)
        update = {'Submission ID':'S1', 'Current Status':'Placed','Last Updated':'2026-02-01'}
        req = dict(self.req, fields=update, existing=[first], action='update')
        with self.assertRaises(ValueError):
            tracker['plan'](req)
        update['Placement Date'] = '2026-02-01'
        result = tracker['plan'](req)
        self.assertIn('Submitted', result['Comments'])
        self.assertIn('Placed', result['Comments'])
        self.assertEqual(result['Next Follow-up Date'], '')

    def test_blank_workbook(self):
        with ZipFile(TRACK / 'assets/Submission_Tracker.xlsx') as book:
            def xml(part):
                return ET.fromstring(book.read('xl/' + part + '.xml'))
            names = [s.get('name') for s in xml('workbook').findall('.//{*}sheet')]
            self.assertEqual(names, ['Submission Tracker', 'Dashboard'])
            first = xml('worksheets/sheet1')
            self.assertFalse(first.findall('.//{*}f'))
            self.assertTrue(xml('worksheets/sheet2').findall('.//{*}f'))
            self.assertEqual([e.get('name') for e in xml('tables/table1').findall('.//{*}tableColumn')], tracker['FIELDS'])
            self.assertEqual(len(tracker['FIELDS']), 24)
            for row in first.findall('.//{*}row'):
                if int(row.get('r')) > 6:
                    self.assertFalse(row.findall('.//{*}v') or row.findall('.//{*}is'))
            rules = [el.text.strip('"').split(',') for el in first.findall('.//{*}formula1')]
            self.assertIn(tracker['STAGES'], rules)
            self.assertFalse(any('externalLink' in f or 'vbaProject' in f for f in book.namelist()))
