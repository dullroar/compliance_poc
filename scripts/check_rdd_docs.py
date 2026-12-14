#!/usr/bin/env python3
# Run me when: checking the release's business directory and setup links.
"""Validate the local release directory against its pinned editorial source."""
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = 'plans/rdd-review/reference/regimes.md'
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


def main():
    try:
        check(ROOT)
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1
    print('Release directory and local guide links verified')
    return 0


if __name__ == '__main__':
    sys.exit(main())
