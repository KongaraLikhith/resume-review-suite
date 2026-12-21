"""Package exactly the reviewed files named in MANIFEST.txt."""
from pathlib import Path
import hashlib
import re
import zipfile

ROOT = Path(__file__).resolve().parents[1]
VERSION = (ROOT / 'VERSION').read_text().strip()
OUT = ROOT / 'dist'


def package():
    if not re.fullmatch(r'\d+\.\d+\.\d+', VERSION):
        raise ValueError('Expected MAJOR.MINOR.PATCH')
    files = (ROOT / 'MANIFEST.txt').read_text().splitlines()
    if sorted(set(files)) != files:
        raise ValueError('Manifest must be sorted and unique')
    bundles = {}
    for path in files:
        file = ROOT / path
        if file.is_symlink() or not file.is_file() or file.resolve() != file or not file.is_relative_to(ROOT):
            raise ValueError('Unexpected path')
        data = file.read_bytes()
        if path.startswith('skills/'):
            _, name, inner = path.split('/', 2)
            bundles.setdefault(name, {})[name + '/' + inner] = data
        bundles.setdefault('resume-review-suite', {})['resume-review-suite/' + path] = data
    if len(bundles) != 6:
        raise ValueError('Expected five skills and one suite')
    OUT.mkdir(exist_ok=True)
    guide = OUT / 'Resume-Review-Suite.md'
    guide.write_bytes(bundles['resume-review-suite']['resume-review-suite/' + guide.name])
    sums = [hashlib.sha256(guide.read_bytes()).hexdigest() + '  ' + guide.name]
    for name, contents in sorted(bundles.items()):
        if name != 'resume-review-suite':
            refs = [value for path, value in contents.items() if '/references/' in path]
            prompt = contents[name + '/SKILL.md'].split(b'---', 2)[2].strip()
            contents[name + '/CHAT.md'] = b'\n\n'.join([prompt, *refs]) + b'\n'
        archive = OUT / f'{name}-v{VERSION}.zip'
        with zipfile.ZipFile(archive, 'w') as z:
            for path, value in sorted(contents.items()):
                z.writestr(zipfile.ZipInfo(path), value, compress_type=zipfile.ZIP_DEFLATED)
        with zipfile.ZipFile(archive) as z:
            if z.testzip() or set(z.namelist()) != set(contents):
                raise ValueError('Archive check failed')
        sums.append(hashlib.sha256(archive.read_bytes()).hexdigest() + '  ' + archive.name)
    (OUT / 'SHA256SUMS').write_text('\n'.join(sums) + '\n', encoding='ascii')
    print('Built and verified', len(sums), 'downloads in dist/')


if __name__ == '__main__':
    package()
