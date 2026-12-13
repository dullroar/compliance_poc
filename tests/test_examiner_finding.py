"""R4: one examiner line per finding (formats.md, F3): the rule ID, the citations, the outcome words, the message and the action.

Every decision record the evaluators produce on the fixture sweep is rendered. The regime heading holds the classification and the
result, so a line does not repeat them. A line over the limit of its regime is flagged, never cut.
"""
import copy
import json
import re
import statistics
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import response_fixtures as rf  # noqa: E402
from compliance_common.assemble import contradicts_result  # noqa: E402
from compliance_common.narrative import allowed_numbers  # noqa: E402
from compliance_common.templates import catalog  # noqa: E402
from compliance_common.templates import examiner  # noqa: E402
from compliance_common.templates.examiner import (GROUP_MIN, GROUP_THRESHOLD, LAR_SECTIONS, LIMITS, compress_citations, findings, over_page,  # noqa: E402
                                                  render, short_citations)

OLD_LABELS = re.compile(r"\b(Requirement|Condition|Basis|Effect):")
LINE = re.compile(r"^- (\*\*[A-Z][A-Z0-9-]+\*\*|Unable to determine, \d+ rules:)")
OUTCOME_WORDS = {"not_satisfied": "not satisfied", "unable_to_determine": "unable to determine", "review_required": "review required"}
NUMBER = re.compile(r"\d[\d,]*\.?\d*")


def words(text: str) -> int:
    return len(text.split())


def rendered():
    for domain, found in rf.records().items():
        for label, decision in found:
            yield domain, label, decision, render(decision, domain)


class LineFormTests(unittest.TestCase):
    def test_every_finding_is_one_line_in_the_form_of_f3_with_no_label_of_the_old_paragraph(self):
        count = 0
        for domain, label, _, lines in rendered():
            for p in lines:
                count += 1
                with self.subTest(domain=domain, case=label, rule=p["rule_id"]):
                    self.assertRegex(p["text"], LINE)
                    self.assertEqual(p["text"].count("\n"), 0, "one line")
                    self.assertIn("Action:", p["text"])
                    self.assertIsNone(OLD_LABELS.search(p["text"]))
                    self.assertNotIn("the facts break the rule", p["text"])
        self.assertGreater(count, 1000)

    def test_each_line_carries_the_rule_id_the_citations_the_outcome_the_message_and_an_action(self):
        for domain, label, decision, lines in rendered():
            for p in lines:
                if p["grouped"]:
                    continue
                entry = catalog.resolve_rule(p["rule_id"])
                finding = p["finding"]
                text = p["text"]
                subject = f" (subject {finding['subject_id']})" if finding.get("subject_id") else ""
                with self.subTest(domain=domain, case=label, rule=p["rule_id"]):
                    self.assertTrue(text.startswith(f"- **{p['rule_id']}**{subject} ({short_citations(entry.cite)}) {OUTCOME_WORDS[finding['outcome']]}: "))
                    self.assertIn(" ".join(finding["message"].split()).rstrip("."), text, "the message of the rule result")
                    self.assertRegex(text, r"Action: \S")

    def test_a_line_does_not_repeat_the_classification_and_result_of_the_heading(self):
        for domain, label, decision, lines in rendered():
            for p in lines:
                with self.subTest(domain=domain, case=label, rule=p["rule_id"]):
                    self.assertNotIn(f"classification {decision['final_classification']}, result", p["text"])
                    self.assertNotIn("classification and result", p["text"])

    def test_figures_are_quoted_only_from_the_record_or_the_catalog_entry(self):
        for domain, label, decision, paragraphs in rendered():
            record = json.dumps(decision, default=str)
            for p in paragraphs:
                if p["grouped"]:
                    continue                                    # the grouped lines have their own tests
                entry = catalog.resolve_rule(p["rule_id"])
                allowed = allowed_numbers(record, entry.cite, entry.text(entry.requirement), entry.text(entry.action))
                shown = p["text"].replace(p["rule_id"], "").replace(short_citations(entry.cite), "")
                with self.subTest(domain=domain, case=label, rule=p["rule_id"]):
                    for token in NUMBER.findall(shown):
                        normal = allowed_numbers(token)
                        self.assertTrue(normal <= allowed, f"{token} is not in the record or the catalog entry")

    def test_the_paragraph_never_contradicts_the_code_decided_result(self):
        for domain, label, decision, paragraphs in rendered():
            for p in paragraphs:
                with self.subTest(domain=domain, case=label, rule=p["rule_id"]):
                    self.assertIsNone(contradicts_result(decision["compliance_result"], p["text"], domain == "auditor"))

    def test_rendering_is_deterministic(self):
        for domain, found in rf.records().items():
            decision = found[-1][1]
            self.assertEqual(render(decision, domain), render(copy.deepcopy(decision), domain))


class OneLinePerFindingTests(unittest.TestCase):
    def test_lines_match_the_failing_rules_one_for_one_when_nothing_is_grouped(self):
        for domain, label, decision, lines in rendered():
            wanted = [(f.get("subject_id"), f["rule_id"], f["outcome"]) for f in findings(decision)]
            made = [(f.get("subject_id"), f["rule_id"], f["outcome"]) for p in lines for f in p["findings"]]
            with self.subTest(domain=domain, case=label):
                self.assertEqual(sorted(made, key=str), sorted(wanted, key=str), "every finding is in a line; none is omitted or repeated")
                top_level = [r for r in decision["rule_results"] if r["outcome"] in OUTCOME_WORDS]
                self.assertEqual(len(made), len(top_level), "none omitted against the record's own rule list")
                if not any(p["grouped"] for p in lines):
                    self.assertEqual(made, wanted, "an ungrouped regime has one line for each finding, in the order of the record")

    def test_a_passing_case_has_no_lines_and_not_eligible_is_not_a_finding(self):
        for domain, label, decision, lines in rendered():
            if not any(r["outcome"] in OUTCOME_WORDS for r in decision["rule_results"]):
                with self.subTest(domain=domain, case=label):
                    self.assertEqual(lines, [])
            self.assertFalse([p for p in lines for f in p["findings"] if f["outcome"] == "not_eligible"])

    def test_two_subjects_with_the_same_gap_get_two_distinct_lines(self):
        people = [{"id": "p1", "type": "person", "is_agricultural_producer": True, "years_farming": 10, "annual_gross_cash_farm_income": 1},
                  {"id": "p2", "type": "person", "is_agricultural_producer": True, "years_farming": 3, "annual_gross_cash_farm_income": 1}]
        case = {"case_id": "YBS-TEST", "evaluation_date": "2026-06-01", "loan_origination_date": "2026-06-01", "subjects": people, "primary_obligor_ids": ["p1", "p2"],
                "evidence": [{"id": "app", "type": "application"}]}
        paragraphs = render(rf.evaluate("ybs", case), "ybs")
        dob = [p for p in paragraphs if p["rule_id"] == "YBS-PERSON-YOUNG-DOB"]
        self.assertEqual([p["subject_id"] for p in dob], ["p1", "p2"])
        self.assertEqual(len({p["text"] for p in dob}), 2)


class LimitTests(unittest.TestCase):
    """`examiner_limit` of a regime is the limit of one finding line. A line over it is flagged and never cut or refused."""

    def test_the_limit_table_covers_every_regime(self):
        self.assertEqual(set(LIMITS), set(rf.DOMAINS))
        for domain in rf.DOMAINS:
            self.assertGreater(LIMITS[domain], 0)

    def test_the_flag_over_limit_says_whether_the_line_is_over_the_limit_of_its_regime(self):
        for domain, label, _, lines in rendered():
            for p in lines:
                with self.subTest(domain=domain, case=label, rule=p["rule_id"]):
                    self.assertEqual(p["words"], words(p["text"]))
                    self.assertEqual(p["over_limit"], p["words"] > LIMITS[domain])

    def test_a_long_message_is_never_cut_and_never_refused(self):
        decision = copy.deepcopy(next(d for _, d in rf.records()["hpml"] if any(r["outcome"] in OUTCOME_WORDS for r in d["rule_results"])))
        bad = next(r for r in decision["rule_results"] if r["outcome"] in OUTCOME_WORDS)
        bad["message"] = "The record shows " + " ".join(["detail"] * 300) + "."
        line = next(p for p in render(decision, "hpml") if p["rule_id"] == bad["rule_id"])
        self.assertTrue(line["over_limit"])
        self.assertEqual(line["text"].count("detail"), 300)
        self.assertRegex(line["text"], r"Action: \S")

    def test_the_page_limits_are_420_words_up_to_12_findings_and_900_words_in_each_case(self):
        self.assertEqual(GROUP_MIN, 12)
        self.assertFalse(over_page(["x " * 420], 12))
        self.assertTrue(over_page(["x " * 421], 12))
        self.assertFalse(over_page(["x " * 900], 13))
        self.assertTrue(over_page(["x " * 901], 13))
        self.assertFalse(over_page([], 0))


class CitationTests(unittest.TestCase):
    def test_the_example_of_f3_is_compressed_with_no_loss(self):
        self.assertEqual(compress_citations("12 CFR 1003.4(a)(12)(i); 12 CFR 1003.4(a)(12); 12 CFR 1003.2(b)(2)"),
                         "12 CFR 1003.4(a)(12)(i), (a)(12); 1003.2(b)(2)")

    def test_a_repeat_is_written_once_two_parts_and_a_united_states_code_citation_keep_their_titles(self):
        cite = "12 CFR 1026.36(a)(1); 12 CFR 1026.36(a)(1); 12 CFR 1026.43(c)(1); 15 U.S.C. 1639c(a)(1); 12 CFR 1003.4(a)(12); 12 CFR 1026.36(b)"
        self.assertEqual(compress_citations(cite), "12 CFR 1026.36(a)(1), (b); 1026.43(c)(1); 15 U.S.C. 1639c(a)(1); 12 CFR 1003.4(a)(12)")

    def test_a_citation_without_a_section_stays_as_it_is_and_the_title_is_written_again_after_it(self):
        cite = "12 CFR 1003.4(a)(1); 12 CFR part 1003 Appendix C; 12 CFR 1003.3(d)(5)"
        self.assertEqual(compress_citations(cite), "12 CFR 1003.4(a)(1); 12 CFR part 1003 Appendix C; 12 CFR 1003.3(d)(5)")
        self.assertEqual(compress_citations("HMDA pack thresholds: max_denial_reasons"), "HMDA pack thresholds: max_denial_reasons")

    def test_a_short_cite_is_printed_as_it_is_compressed(self):
        cite = "12 CFR 1003.4(a)(12)(i); 12 CFR 1003.4(a)(12); 12 CFR 1003.2(b)(2)"
        self.assertEqual(short_citations(cite), compress_citations(cite))

    def test_a_long_cite_prints_the_governing_section_and_the_count(self):
        cite = ("Supplement I to 12 CFR part 1026, comment 43(c)(3)-5; 12 CFR 1026.43(c)(3)(i)(A); 12 CFR 1026.43(c)(3)(ii); "
                "12 CFR 1026.43(b)(13); 12 CFR 1026.37(a)(1); 12 CFR 1026.38(b); 15 U.S.C. 1639c(a)(1)")
        self.assertGreater(len(compress_citations(cite).split()), 15)
        self.assertEqual(short_citations(cite), "12 CFR 1026.43(c)(3)(i)(A), (c)(3)(ii), (b)(13) and 4 more in the record")
        self.assertEqual(short_citations(cite, count=False, force=True), "12 CFR 1026.43(c)(3)(i)(A), (c)(3)(ii), (b)(13)")

    def test_a_cite_with_only_comments_prints_its_first_entry_and_the_count(self):
        cite = ("Supplement I to 12 CFR part 1026, comment 43(c)(3)-5; Supplement I to 12 CFR part 1026, comment 43(c)(3)-4; "
                "Supplement I to 12 CFR part 1026, comment 43(c)(3)-7")
        self.assertEqual(short_citations(cite), "Supplement I to 12 CFR part 1026, comment 43(c)(3)-5 and 2 more in the record")

    def test_a_whole_section_and_a_paragraph_of_it_are_both_kept(self):
        self.assertEqual(compress_citations("12 CFR 1026.1; 12 CFR 1026.1(a)"), "12 CFR 1026.1, (a)")

    def test_each_citation_of_the_catalog_is_kept_in_the_compressed_form(self):
        from compliance_common.narrative import _citations
        part = re.compile(r"^\d+ [A-Z][A-Za-z.]* (\d[\w.\-]*?)((?:\([A-Za-z0-9]+\))*)$")
        for domain in rf.DOMAINS:
            for entry in catalog._load()[domain]["rules"]:
                cite = entry[1]["cite"]
                short = compress_citations(cite)
                with self.subTest(domain=domain, rule=entry[1]["match"]):
                    kept = {body for _, _, body in _citations(short)}
                    self.assertLessEqual({body for _, _, body in _citations(cite) if "(" in body}, kept)       # the checker reads each paragraph
                    for original in cite.split("; "):
                        found = part.match(original)
                        if found:
                            self.assertIn(found[1], short)
                            self.assertIn(found[2], short)
                        else:
                            self.assertIn(original, short, "an entry with no section is kept as it is")


class GroupingTests(unittest.TestCase):
    """Jim's decision of 2026-11-07: above 20 findings in one HMDA result, group the LAR item findings by LAR section; never below, never silently."""

    @classmethod
    def setUpClass(cls):
        case = rf.base_case("hmda")
        case["lar"] = {}
        cls.empty = rf.evaluate("hmda", case)                      # an empty register: every applicable LAR item fails

    def trimmed(self, count):
        """The empty-register decision cut to exactly `count` findings (passing rules kept)."""
        decision = copy.deepcopy(self.empty)
        kept, seen = [], 0
        for r in decision["rule_results"]:
            if r["outcome"] in OUTCOME_WORDS:
                seen += 1
                if seen > count:
                    continue
            kept.append(r)
        decision["rule_results"] = kept
        return decision

    def test_the_threshold_is_20_and_the_sections_partition_the_38_items(self):
        self.assertEqual(GROUP_THRESHOLD, 20)
        items = sorted(n for section in LAR_SECTIONS for n in section["items"])
        self.assertEqual(items, list(range(1, 39)))
        self.assertEqual(len({section["id"] for section in LAR_SECTIONS}), len(LAR_SECTIONS))

    def test_the_empty_register_is_over_the_threshold(self):
        self.assertGreater(len(findings(self.empty)), GROUP_THRESHOLD)

    def test_at_20_findings_nothing_is_grouped_and_at_21_the_lar_items_are(self):
        at_20 = render(self.trimmed(20), "hmda")
        self.assertEqual(sum(len(p["rule_ids"]) for p in at_20), 20)
        self.assertFalse(any(p.get("section") for p in at_20))
        at_21 = render(self.trimmed(21), "hmda")
        self.assertTrue(any(p.get("section") for p in at_21))
        self.assertLess(len(at_21), 21)

    def test_every_finding_is_in_exactly_one_line_and_nothing_else_is_merged(self):
        decision = self.empty
        lines = render(decision, "hmda")
        wanted = [f["rule_id"] for f in findings(decision)]
        listed = [rule_id for p in lines for rule_id in p["rule_ids"]]
        self.assertEqual(sorted(listed), sorted(wanted), "every finding appears once, none omitted or duplicated")
        for p in lines:
            if not p["grouped"]:
                self.assertEqual(len(p["rule_ids"]), 1)
                self.assertFalse(p["rule_id"].startswith("HMDA-LAR-") and p["rule_id"] != "HMDA-LAR-ITEMS" and len(findings(decision)) > GROUP_THRESHOLD,
                                 "a LAR item finding must be grouped above the threshold")
            else:
                self.assertGreater(len(p["rule_ids"]), 1)
                if p.get("section"):
                    sections = {next(s["id"] for s in LAR_SECTIONS if int(rule_id[-2:]) in s["items"]) for rule_id in p["rule_ids"]}
                    self.assertEqual(len(sections), 1, "one line covers one section")
                for rule_id in p["rule_ids"]:
                    self.assertIn(rule_id, p["text"])

    def test_a_grouped_line_has_the_form_of_f3_with_the_outcome_words_and_an_action(self):
        grouped = [p for p in render(self.empty, "hmda") if p.get("section")]
        self.assertGreaterEqual(len(grouped), 3)
        for p in grouped:
            with self.subTest(section=p["rule_id"]):
                self.assertTrue(p["text"].startswith(f"- **{p['rule_id']}** ("))
                self.assertIsNone(OLD_LABELS.search(p["text"]))
                outcomes = {f["outcome"] for f in p["findings"]}
                self.assertTrue(all(OUTCOME_WORDS[o] in p["text"].lower() for o in outcomes))
                self.assertRegex(p["text"], r"Action: \S")

    def test_a_grouped_line_quotes_no_figure_that_the_record_or_the_section_entry_lacks(self):
        record = json.dumps(self.empty, default=str)
        for p in render(self.empty, "hmda"):
            if not p.get("section"):
                continue
            section = next(s for s in LAR_SECTIONS if s["id"] == p["section"])
            allowed = allowed_numbers(record, section["cite"], section["requirement"], section["action"])
            shown = re.sub(r"HMDA-LAR-\d\d|HMDA-LAR-SECTION-[A-Z]+", "", p["text"]).replace(compress_citations(section["cite"]), "")
            shown = shown.replace(compress_citations("; ".join(f"12 CFR 1003.4(a)({int(r[-2:])})" for r in p["rule_ids"])), "")
            for token in NUMBER.findall(shown):
                with self.subTest(section=p["section"], token=token):
                    self.assertTrue(allowed_numbers(token) <= allowed)

    def test_grouping_makes_the_report_shorter_without_dropping_a_finding(self):
        grouped_words = sum(p["words"] for p in render(self.empty, "hmda"))
        ungrouped_words = sum(len(examiner._line(f).split()) for f in findings(self.empty))      # the one-line-each text, for the size comparison only
        self.assertLess(grouped_words, ungrouped_words * 0.8)

    def test_grouping_is_deterministic(self):
        self.assertEqual(render(self.empty, "hmda"), render(copy.deepcopy(self.empty), "hmda"))


class UnableToDetermineGroupTests(unittest.TestCase):
    """Above 12 findings, the findings that only name facts that are not recorded become one line (F3)."""

    def decision(self):
        for domain, found in rf.records().items():
            for label, decision in found:
                lines = render(decision, domain)
                if any(p["rule_id"] == "UNABLE-TO-DETERMINE" for p in lines):
                    return domain, label, decision, lines
        self.fail("no record of the sweep has the group line")

    def test_the_group_line_names_each_rule_and_what_is_not_recorded(self):
        domain, label, decision, lines = self.decision()
        group = next(p for p in lines if p["rule_id"] == "UNABLE-TO-DETERMINE")
        self.assertGreater(len(findings(decision)), GROUP_MIN)
        self.assertRegex(group["text"], rf"^- Unable to determine, {len(group['rule_ids'])} rules: ")
        self.assertIn(" Not recorded: ", group["text"])
        self.assertTrue(group["text"].endswith("Action: Record these facts and run the review again."))
        self.assertTrue(all(f["outcome"] == "unable_to_determine" for f in group["findings"]))
        for rule_id in group["rule_ids"]:
            self.assertIn(rule_id, group["text"])
        self.assertGreaterEqual(len(group["rule_ids"]), 2)

    def test_no_group_line_at_12_findings_or_fewer(self):
        for domain, label, decision, lines in [(d, l, dec, render(dec, d)) for d, found in rf.records().items() for l, dec in found]:
            if len(findings(decision)) <= GROUP_MIN:
                with self.subTest(domain=domain, case=label):
                    self.assertFalse(any(p["rule_id"] == "UNABLE-TO-DETERMINE" for p in lines))


def calibration() -> dict[str, dict[str, float]]:
    """Min, median, p95 and max words per finding line of each regime, and lines per loan, on the fixture sweep (evidence for step 03)."""
    out = {}
    for domain, found in rf.records().items():
        counts, per_loan = [], []
        for _, decision in found:
            paragraphs = render(decision, domain)
            per_loan.append(len(paragraphs))
            counts += [p["words"] for p in paragraphs]
        counts.sort()
        out[domain] = {"n": len(counts), "min": counts[0], "median": statistics.median(counts), "p95": counts[int(0.95 * (len(counts) - 1))],
                       "max": counts[-1], "limit": LIMITS[domain], "findings_per_loan_max": max(per_loan),
                       "findings_per_loan_median": statistics.median(per_loan)}
    return out


if __name__ == "__main__":
    unittest.main()
