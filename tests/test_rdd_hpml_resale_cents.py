"""Pin exact cent boundaries through verified HPML dispatch and native results."""

import ast
from decimal import Decimal, localcontext
from pathlib import Path
import unittest

from compliance_common import review, review_wire as wire
from compliance_mcp.hpml.rules import _two_needed
from scripts.check_rdd_coverage import digest
from tests import test_review_dispatch as fixture


CENT_PRECISION_GUARD = "332393d2c93ef50f277f374e115758512d6716fa8f6f393ae2f0e95f3c761dc9"


class HPMLResaleCents(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixture = fixture.DispatchTests()
        cls.fixture.setUpClass()

    def _dispatch(self, bought, paid, price, *, documents=True, as_of="2026-12-14T18:00:00Z"):
        anchor = "ref-released-apor"
        request = self.fixture.request(
            consumer_purpose=True, closed_end=True, secured_by_principal_dwelling=True,
            lien_position="first", units=1, principal_obligation=250000,
            apr=Decimal("9"), apor=Decimal("7.370"),
            amortization_type="fixed", apor_term_years=30, rate_set_date="2026-10-07",
            apor_reference={"table_date": "2026-10-07", "product": "ref-apor-fixed-30-year", "source": anchor},
            second_appraisal={
                "finances_acquisition": True, "seller_acquisition_date": bought,
                "consumer_agreement_date": "2026-10-07",
                "seller_acquisition_price": paid, "consumer_agreement_price": price,
                "prior_sale_source_documents": documents,
            },
        )
        request["as_of"] = as_of
        for evidence in request["evidence"]:
            if evidence["domain"] == "hpml" and evidence["field"].startswith("/apor_reference/"):
                evidence["source_ref"] = anchor
        request["input_digest"] = wire.input_digest(request)
        return self.fixture.domain(review.dispatch(wire.canonical(request)), "hpml")

    def test_exact_equal_and_one_cent_above_each_boundary(self):
        for day, paid, equal, more in (
            ("2026-09-01", "200000.10", "220000.11", "220000.12"),
            ("2026-05-15", "200000.05", "240000.06", "240000.07"),
        ):
            for price, expectation in ((equal, "does_not_apply"), (more, "unable_to_determine")):
                with self.subTest(day=day, price=price):
                    native = self._dispatch(day, Decimal(paid), Decimal(price))
                    self.assertEqual(native["state"], "evaluated")
                    rules = {rule["rule_id"]: rule["outcome"] for rule in native["decision"]["rule_results"]}
                    self.assertEqual(rules["HPML-SPREAD"], "applies")
                    self.assertEqual(rules["HPML-APPRAISAL-SECOND"], expectation)
                    facts = {f["field"]: f["value"] for f in native["decision"]["facts_used"]}
                    self.assertEqual(facts["second_appraisal"]["seller_acquisition_price"], Decimal(paid))
                    self.assertEqual(facts["second_appraisal"]["consumer_agreement_price"], Decimal(price))

    def test_no_subcent_prices_or_unproved_document_and_chronology(self):
        tree = ast.parse(Path(review.__file__).read_text())
        guards = [digest(ast.dump(node, include_attributes=False)) for node in ast.walk(tree)
                  if isinstance(node, ast.Compare)]
        self.assertEqual(guards.count(CENT_PRECISION_GUARD), 1)
        fractional = self._dispatch("2026-09-01", Decimal("200000.10"), Decimal("220000.111"))
        self.assertEqual(fractional["reason"], "fractional_path_unproved")
        for day, documents in (("2026-09-01", False), ("2026-10-08", True)):
            with self.subTest(day=day, documents=documents):
                native = self._dispatch(day, Decimal("200000.10"), Decimal("220000.11"), documents=documents)
                rules = {rule["rule_id"]: rule["outcome"] for rule in native["decision"]["rule_results"]}
                self.assertEqual(rules["HPML-APPRAISAL-SECOND"], "unable_to_determine")

    def test_native_comparison_does_not_depend_on_decimal_context(self):
        second = {
            "finances_acquisition": True, "seller_acquisition_date": "2026-09-01",
            "consumer_agreement_date": "2026-10-07", "prior_sale_source_documents": True,
            "seller_acquisition_price": Decimal("200000.10"),
            "consumer_agreement_price": Decimal("220000.12"),
        }
        with localcontext() as context:
            context.prec = 4
            self.assertIs(_two_needed(second, {}), True)
            second["consumer_agreement_price"] = Decimal("220000.11")
            self.assertIs(_two_needed(second, {}), False)
