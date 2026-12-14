"""The directory checker rejects missing and changed release evidence."""
import tempfile
import unittest
from pathlib import Path
from scripts.check_rdd_docs import check


class DirectoryCheck(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        for folder in ('plans/rdd-review/reference', 'docs'):
            (self.root / folder).mkdir(parents=True)
        self.names = [f'R{i}' for i in range(18)] + ['AUD']
        source = ''.join(f'## {n}\n\nExpansion {n} · [authority](https://example.test/{n})\n\nDescription.\n\n' for n in self.names)
        self.write('plans/rdd-review/reference/regimes.md', source)
        self.write('docs/rdd-directory.md', source)
        self.write('docs/suite.md', 'Suite')
        self.write('GETTING_STARTED.md', 'Start')
        self.write('README.md', '[directory](docs/rdd-directory.md) [setup](GETTING_STARTED.md) [suite](docs/suite.md)')

    def write(self, name, text):
        (self.root / name).write_text(text, encoding='utf-8')

    def test_complete(self):
        check(self.root)

    def test_changed_authority_is_rejected(self):
        path = self.root / 'docs/rdd-directory.md'
        path.write_text(path.read_text().replace('https://example.test/R1)', 'https://example.test/changed)'))
        with self.assertRaisesRegex(ValueError, 'R1:'):
            check(self.root)

    def test_missing_directory_entry_is_rejected(self):
        path = self.root / 'docs/rdd-directory.md'
        path.write_text(path.read_text().replace('## R1\n', '## Changed\n'))
        with self.assertRaisesRegex(ValueError, 'headings'):
            check(self.root)

    def test_broken_local_link_is_rejected(self):
        self.write('GETTING_STARTED.md', '[missing](missing.md)')
        with self.assertRaisesRegex(ValueError, 'missing local target'):
            check(self.root)
