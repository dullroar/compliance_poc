"""Exact domain routing and HPML evidence data-path identities."""
import ast
from collections import Counter
from pathlib import Path
import unittest

from compliance_common import review
from scripts.check_rdd_coverage import digest
from tests import test_rdd_apor_field_candidates, test_rdd_dispatch_states, test_review_dispatch


class DispatchDomainPath(unittest.TestCase):
    def test_exact_identities(self):
        tree = ast.parse(Path(review.__file__).read_text())
        counts = Counter(digest(n.value) for n in ast.walk(tree) if isinstance(n, ast.Constant))
        for identity, count in {
            '64c2f3c71bd1fcadc967962f13a3e5e03ead24c400dbddb815d0235f5f2129d1': 21,  # domain
            '909ac0144b71329a5cd8b7c2ca6a15eb73bb5b2588b288a87838c3c29a424797': 6,   # case
            'edecec53ab11f560816e75a17681eb83886beace01d7fb927d99707d3d031aac': 2,   # evidence
        }.items():
            with self.subTest(identity=identity):
                self.assertEqual(counts[identity], count)

    def test_domain_scoped_apor_provenance(self):
        # The two APOR selectors separately exclude wrong-domain evidence.
        test_rdd_apor_field_candidates.AporFieldCandidates().test_source_and_field_mutations_and_missing_evidence()

    def test_ready_and_held_routing_uses_exact_case(self):
        test_rdd_dispatch_states.DispatchStates.setUpClass()
        fixture = test_rdd_dispatch_states.DispatchStates()
        fixture.test_non_ready_states_are_passed_through_in_order()
        fixture.test_native_errors_are_sanitized_on_each_dispatch_branch()
        fixture.test_ready_unsupported_default_is_unavailable()
        test_review_dispatch.DispatchTests.setUpClass()
        test_review_dispatch.DispatchTests().test_current_hpml_scoped_and_missing_proof()
