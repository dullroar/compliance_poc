#!/usr/bin/env python3
# Run me when: checking the release's business directory and setup links.
"""Validate the local release directory against its pinned editorial source."""
import re
import json
from hashlib import sha256
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = 'plans/archive/rdd-review/reference/regimes.md'
DIRECTORY = 'docs/rdd-directory.md'
LINK = re.compile(r'\[([^\]]+)\]\(([^)]+)\)')
HEADING = re.compile(r'^## (.+)$', re.MULTILINE)


def check(root):
    reference = (root / REFERENCE).read_text(encoding='utf-8')
    directory = (root / DIRECTORY).read_text(encoding='utf-8')
    expected = HEADING.findall(reference)
    actual = HEADING.findall(directory)
    if len(expected) != 19 or len(set(expected)) != 19:
        raise ValueError('editorial source must contain 18 regimes and the auditor')
    if actual != expected:
        raise ValueError('directory headings differ from the editorial source')
    for index, name in enumerate(expected):
        source_section = reference.split('## ' + name + '\n', 1)[1].split('\n## ', 1)[0]
        section = directory.split('## ' + name + '\n', 1)[1].split('\n## ', 1)[0]
        first = source_section.strip().splitlines()[0]
        expansion = first.split(' · ', 1)[0]
        match = LINK.search(first)
        if not match or expansion not in section or match.group(2) not in [url for _, url in LINK.findall(section)]:
            raise ValueError(f'{name}: missing expansion or primary authority link')
        if len(section.strip().splitlines()) < 2:
            raise ValueError(f'{name}: missing description')
    for path in ('README.md', 'GETTING_STARTED.md', DIRECTORY):
        text = (root / path).read_text(encoding='utf-8')
        for label, target in LINK.findall(text):
            parsed = urlsplit(target)
            if not label.strip() or not target.strip():
                raise ValueError(f'{path}: empty link')
            if not parsed.scheme and not parsed.netloc and parsed.path:
                destination = (root / path).parent / unquote(parsed.path)
                if not destination.exists():
                    raise ValueError(f'{path}: missing local target {target}')
    readme = (root / 'README.md').read_text(encoding='utf-8')
    for target in (DIRECTORY, 'GETTING_STARTED.md', 'docs/suite.md'):
        if target not in [url for _, url in LINK.findall(readme)]:
            raise ValueError(f'README.md: missing link to {target}')


def check_release_artifacts(root):
    """Check the sealed directory, README headings and executive targets."""
    lock = json.loads((root / 'suite.lock.json').read_bytes())
    manifest_raw = (root / 'suite_data/manifest.json').read_bytes()
    if sha256(manifest_raw).hexdigest() != lock['manifest_sha256']:
        raise ValueError('release manifest digest mismatch')
    manifest = json.loads(manifest_raw)
    entries = [item for item in manifest['core']['files'] if item['path'] == 'contracts/directory.json']
    raw = (root / 'suite_data/contracts/directory.json').read_bytes()
    if len(entries) != 1 or len(raw) != entries[0]['bytes'] or sha256(raw).hexdigest() != entries[0]['sha256']:
        raise ValueError('release directory digest mismatch')
    directory = json.loads(raw)
    rows = directory['domains']
    if len(rows) != 18 or len({row['key'] for row in rows}) != 18:
        raise ValueError('release directory must have 18 unique domains')
    readme = (root / 'README.md').read_text(encoding='utf-8')
    for row in rows:
        heading = f"### {row['heading']}\n"
        if readme.count(heading) != 1:
            raise ValueError(f"README.md: missing or duplicate {row['heading']} heading")
        section = readme.split(heading, 1)[1].split('\n### ', 1)[0]
        if row['name'] not in section or row['authority_url'] not in [url for _, url in LINK.findall(section)]:
            raise ValueError(f"README.md: expansion or link mismatch for {row['heading']}")
    if '### TILA / Reg Z\n' not in readme or '### AUD\n' not in readme:
        raise ValueError('README.md: missing umbrella or auditor')
    aud = readme.split('### AUD\n', 1)[1].split('\n### ', 1)[0]
    if directory['auditor']['policy_url'] not in [url for _, url in LINK.findall(aud)]:
        raise ValueError('README.md: missing auditor policy link')
    for target in ('https://github.com/dullroar/reg-driven-los-poc/blob/main/docs/executive-overview.md',
                   'https://github.com/dullroar/reg-driven-los-poc/blob/main/docs/executive-briefing.pptx'):
        if target not in [url for _, url in LINK.findall(readme)]:
            raise ValueError('README.md: missing direct executive artifact link')
    if 'links are pending' in readme:
        raise ValueError('README.md: the executive artifacts are published, so their links are not pending')


def main():
    try:
        check(ROOT)
        check_release_artifacts(ROOT)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(error, file=sys.stderr)
        return 1
    print('Release directory and local guide links verified')
    return 0


if __name__ == '__main__':
    sys.exit(main())
