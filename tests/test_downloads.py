"""Exercise both the one-file and individual workflow downloads."""
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
GUIDE = 'Resume-Review-Suite.md'
VERSION = (ROOT / 'VERSION').read_text().strip()


class Downloads(unittest.TestCase):
    def test_standalone_guide(self):
        guide = (ROOT / GUIDE).read_text()
        for section in ['Audit', 'Build', 'Tailor', 'Revalidate', 'Prepare', 'Track']:
            self.assertIn('## ' + section + '\n', guide)
        self.assertIn('Audit the resume without editing it', guide)
        self.assertIn('explicit management confirmation', guide)
        self.assertNotRegex(guide, r'(references/|scripts/|SKILL\.md|CHAT\.md)')
        columns = next(line for line in guide.splitlines() if line.startswith('Submission ID |'))
        schema = (ROOT / 'skills/candidate-submission-tracker/references/workbook.md').read_text()
        self.assertIn(columns, schema)
        self.assertEqual(len(columns.split(' | ')), 24)

    def test_download_links(self):
        for path in ['README.md', 'docs/setup.md']:
            contents = (ROOT / path).read_text()
            self.assertIn(f'/releases/download/v{VERSION}/{GUIDE}', contents)
            self.assertIn('CHAT.md', contents)
            self.assertIn(f'/releases/download/v{VERSION}/resume-review-suite-claude-v{VERSION}.zip', contents)
            for version in re.findall(r'/(?:download|tag|raw|resume-review-suite)/v([0-9.]+)', contents):
                self.assertEqual(version, VERSION)
        self.assertIn('dist/' + GUIDE, (ROOT / '.github/workflows/verify.yml').read_text())

    def test_packaged_files(self):
        with tempfile.TemporaryDirectory() as folder:
            copy = Path(folder)
            for path in (ROOT / 'MANIFEST.txt').read_text().splitlines():
                target = copy / path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes((ROOT / path).read_bytes())
            subprocess.run([sys.executable, 'scripts/package.py'], cwd=copy, check=True)
            output = copy / 'dist'
            expected = (ROOT / GUIDE).read_bytes()
            self.assertEqual((output / GUIDE).read_bytes(), expected)
            with ZipFile(output / f'resume-review-suite-v{VERSION}.zip') as suite:
                self.assertEqual(suite.read('resume-review-suite/' + GUIDE), expected)
            for skill in (ROOT / 'skills').glob('*/SKILL.md'):
                name = skill.parent.name
                with ZipFile(output / f'{name}-v{VERSION}.zip') as archive:
                    chat = archive.read(name + '/CHAT.md')
                    self.assertIn(skill.read_bytes().split(b'---', 2)[2].strip(), chat)
                    for ref in skill.parent.glob('references/*.md'):
                        self.assertIn(ref.read_bytes(), chat)
            checks = (output / 'SHA256SUMS').read_text().splitlines()
            self.assertEqual(len(checks), 9)
            with ZipFile(output / f'resume-review-suite-claude-v{VERSION}.zip') as claude:
                manifest = '.claude-plugin/plugin.json'
                meta = json.loads(claude.read(manifest))
                self.assertEqual(meta['name'], 'resume-review-suite')
                self.assertEqual(meta['version'], VERSION)
                expected = {p for p in (ROOT / 'MANIFEST.txt').read_text().splitlines()
                            if p.startswith('skills/') and not p.endswith('/agents/openai.yaml')}
                self.assertEqual(set(claude.namelist()), expected | {manifest})
                for p in expected:
                    self.assertEqual(claude.read(p), (ROOT / p).read_bytes())
                    if p.endswith('/SKILL.md'):
                        self.assertTrue(claude.read(p).startswith(b'---\nname: '))

            with ZipFile(output / f'resume-review-suite-plugin-v{VERSION}.zip') as plugin:
                files = {p for p in (ROOT / 'MANIFEST.txt').read_text().splitlines()
                         if p.startswith('skills/')} | {'plugin.json'}
                self.assertEqual(set(plugin.namelist()), files)
                self.assertEqual(len([p for p in files if p.endswith('/SKILL.md')]), 5)
                for p in files:
                    self.assertEqual(plugin.read(p), (ROOT / p).read_bytes())
                for path in files:
                    if path.endswith('/scripts/score.py'):
                        skill = path.split('/')[1]
                        with ZipFile(output / f'{skill}-v{VERSION}.zip') as z:
                            self.assertIn(plugin.read(path), z.read(skill + '/CHAT.md'))
            for line in checks:
                digest, filename = line.split('  ')
                self.assertEqual(hashlib.sha256((output / filename).read_bytes()).hexdigest(), digest)
