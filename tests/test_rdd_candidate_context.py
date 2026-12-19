"""Locate source contexts without mistaking a receipt for semantic review."""
import unittest
from scripts.check_rdd_coverage import digest
from scripts.rdd_candidate_context import locate


class CandidateContextTests(unittest.TestCase):
    def test_exact_locations_include_duplicate_census_occurrences(self):
        text = 'def first():\n    return "marker"\ndef second():\n    return "marker"\n'
        result = locate('example.py', text, {digest('marker'): 1}, 'python_literal')
        self.assertEqual((result[0]['added_count'], result[0]['total_count']), (1, 2))
        self.assertEqual([hit['scope'] for hit in result[0]['contexts']], ['first', 'second'])
        self.assertEqual([hit['line'] for hit in result[0]['contexts']], [2, 4])

    def test_changed_or_missing_identity_is_rejected(self):
        for text in ('x = "changed"\n', ''):
            with self.subTest(text=text), self.assertRaisesRegex(ValueError, 'missing or changed'):
                locate('example.py', text, {digest('marker'): 1}, 'python_literal')

    def test_insufficient_occurrences_are_rejected(self):
        with self.assertRaisesRegex(ValueError, 'missing or changed'):
            locate('example.py', 'x = "marker"\n', {digest('marker'): 2}, 'python_literal')
