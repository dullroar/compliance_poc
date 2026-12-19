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
        for folder in ('plans/archive/rdd-review/reference', 'docs'):
            (self.root / folder).mkdir(parents=True)
        self.names = [f'R{i}' for i in range(18)] + ['AUD']
        source = ''.join(f'## {n}\n\nExpansion {n} · [authority](https://example.test/{n})\n\nDescription.\n\n' for n in self.names)
        self.write('plans/archive/rdd-review/reference/regimes.md', source)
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


class ReleasedReaderCheck(unittest.TestCase):
    def setUp(self):
        import shutil
        from scripts.check_rdd_docs import ROOT
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        for name in ('README.md', 'suite.lock.json', 'suite_data/manifest.json', 'suite_data/contracts/directory.json'):
            target = self.root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, target)

    def test_sealed_directory_and_executive_links(self):
        from scripts.check_rdd_docs import check_release_artifacts
        check_release_artifacts(self.root)

    def test_wrong_authority_and_missing_deck_fail(self):
        from scripts.check_rdd_docs import check_release_artifacts
        path = self.root / 'README.md'
        original = path.read_text()
        path.write_text(original.replace('https://www.ecfr.gov/current/title-12/part-613', 'https://example.test/bad'))
        with self.assertRaisesRegex(ValueError, 'ELIG'):
            check_release_artifacts(self.root)
        path.write_text(original.replace('executive-briefing.pptx)', 'missing.pptx)'))
        with self.assertRaisesRegex(ValueError, 'executive artifact'):
            check_release_artifacts(self.root)

    def test_published_links_are_not_called_pending(self):
        from scripts.check_rdd_docs import check_release_artifacts
        path = self.root / 'README.md'
        path.write_text(path.read_text(encoding='utf-8') + '\nThese publication links are pending.\n', encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'not pending'):
            check_release_artifacts(self.root)

    def test_changed_directory_rejected(self):
        from scripts.check_rdd_docs import check_release_artifacts
        path = self.root / 'suite_data/contracts/directory.json'
        path.write_bytes(path.read_bytes() + b' ')
        with self.assertRaisesRegex(ValueError, 'directory digest'):
            check_release_artifacts(self.root)
