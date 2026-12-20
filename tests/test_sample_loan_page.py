"""The page `SAMPLE_LOAN.md` (plan sample-loan, requirements R1, R2 and R4).

R1: the page gives the facts of `sample_loan.json` and links to the narrative. R2: it shows each image of `assets/sample-loan/`
below a job role, and each image is equal to its digest in the source record. R4: it says what differs in the LOS.
Offline: the tests read files only.
"""
import hashlib
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "SAMPLE_LOAN.md"
ASSETS = ROOT / "assets" / "sample-loan"
IMAGE = re.compile(r"!\[([^\]]+)\]\(([^)\s]+)\)")
LINK = re.compile(r"(?<!!)\[[^\]]+\]\((?!https?://|#)([^)\s]+)\)")
ROLES = ("Customer Service Representative", "Loan Officer", "Credit Analyst", "Appraiser", "Compliance Specialist", "Examiner",
         "Approver", "Closer")
LOS_PAGE = "https://github.com/dullroar/reg-driven-los-poc/blob/main/SAMPLE_LOAN.md"


def money(value):
    return f"{value:,} USD"


class SampleLoanPageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = PAGE.read_text(encoding="utf-8")
        cls.loan = json.loads((ROOT / "sample_loan.json").read_text(encoding="utf-8"))

    def test_r1_the_page_links_to_the_narrative_and_the_case_file(self):
        self.assertIn("](sample_loan_narrative.md)", self.text)
        self.assertIn("](sample_loan.json)", self.text)
        self.assertIn("All data is fictional. Nothing here is legal advice.", self.text)
        for path in LINK.findall(self.text):
            self.assertTrue((ROOT / path).is_file(), path)

    def test_r1_the_facts_of_the_page_are_the_facts_of_the_case_file(self):
        loan, text = self.loan, self.text
        borrower, credit, collateral = loan["borrower_information"], loan["loan_information"], loan["collateral_information"]
        facts = [
            f"Case `{loan['case_information']['case_id']}`, loan `{credit['loan_number']}`",
            borrower["borrower_name"],
            f"{borrower['age_primary']} years old",
            f"farmed for {borrower['years_farming']} years",
            money(borrower["gross_farm_sales_prior_year"]),
            money(credit["loan_amount"]),
            f"{credit['interest_rate']} % fixed for {credit['loan_term_months']} months",
            f"annual percentage rate is {credit['apr']} %",
            f"{collateral['land_acres']} acres",
            money(collateral["as_is_appraised_value"]),
            f"Zone {collateral['flood_zone']}",
            f"Application {credit['application_date']}, decision {credit['decision_date']}, closing {credit['consummation_date']}",
            loan["institution_context"]["institution_name"],
        ]
        for fact in facts:
            with self.subTest(fact=fact):
                self.assertIn(fact, text)
        self.assertEqual(credit["lien_position"], "First")
        self.assertIn("first lien", text)
        self.assertEqual((collateral["property_county"], collateral["property_state"]), ("Shelby", "IL"))
        self.assertIn("Shelby County, Illinois", text)

    def test_r1_the_open_findings_of_the_page_are_the_rows_of_the_narrative(self):
        narrative = (ROOT / "sample_loan_narrative.md").read_text(encoding="utf-8")
        rows = [[cell.strip() for cell in line.strip("|").split("|")] for line in narrative.splitlines() if line.startswith("| ")]
        results = {row[0]: (row[2], row[3]) for row in rows if len(row) == 4 and row[0] not in ("Role", "---")}
        open_rows = {name: value for name, value in results.items() if value[0] not in ("Compliant", "Not Applicable")}
        names = {"HMDA Compliance Agent": "HMDA", "ECOA Compliance Agent": "ECOA", "VMI Compliance Agent": "VMI",
                 "Borrower Rights Compliance Agent": "Borrower Rights", "Compliance Auditor": "Auditor"}
        self.assertEqual(set(open_rows), set(names))
        for name, (result, findings) in open_rows.items():
            self.assertIn(f"| {names[name]} | {result} | {findings} |", self.text)

    def test_r2_each_image_of_the_page_is_a_file_and_each_file_is_in_the_page(self):
        linked = [path for _, path in IMAGE.findall(self.text)]
        self.assertTrue(linked)
        for path in linked:
            self.assertTrue((ROOT / path).is_file(), path)
        files = sorted(f"assets/sample-loan/{path.name}" for path in ASSETS.glob("*.png"))
        self.assertGreaterEqual(len(files), 12)
        self.assertEqual(sorted(linked), files)

    def test_r2_each_job_role_has_a_heading_with_one_image_or_more(self):
        parts = re.split(r"^### ", self.text.split("## The loan in the loan origination system", 1)[1].split("\n## ", 1)[0], flags=re.M)[1:]
        self.assertEqual(tuple(part.splitlines()[0] for part in parts), ROLES)
        for part in parts:
            self.assertTrue(IMAGE.search(part), part.splitlines()[0])

    def test_r2_each_image_is_equal_to_its_digest_and_has_its_caption_in_the_source_record(self):
        sums = dict(reversed(line.split()) for line in (ASSETS / "SHA256SUMS").read_text(encoding="utf-8").splitlines())
        self.assertEqual(sorted(sums), sorted(path.name for path in ASSETS.glob("*.png")))
        for name, digest in sums.items():
            self.assertEqual(hashlib.sha256((ASSETS / name).read_bytes()).hexdigest(), digest, name)
        source = (ASSETS / "SOURCE.md").read_text(encoding="utf-8")
        self.assertRegex(source, r"(?m)^los-commit: [0-9a-f]{40}$")
        for caption, path in IMAGE.findall(self.text):
            self.assertIn(f"| `{Path(path).name}` |", source)
            self.assertIn(f"| {caption} |", source)

    def test_r4_the_page_says_what_differs_in_the_los(self):
        self.assertIn("application `A-2026-0002`", self.text)
        self.assertIn(f"]({LOS_PAGE})", self.text)
        table = self.text.split("## What differs between the two products", 1)[1].split("\n## ", 1)[0]
        for fact in ("Dates", "Stage", "Place", "Collateral", "Annual percentage rate", "Numbers"):
            self.assertIn(f"| {fact} |", table)

    def test_the_reader_pages_link_to_the_page(self):
        self.assertIn("(SAMPLE_LOAN.md)", (ROOT / "README.md").read_text(encoding="utf-8"))
        self.assertIn("(SAMPLE_LOAN.md)", (ROOT / "GETTING_STARTED.md").read_text(encoding="utf-8"))
        self.assertIn("(../SAMPLE_LOAN.md)", (ROOT / "docs" / "README.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
