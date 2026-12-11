---
gist: "Read me when: you want to know how the regulation audit of 2026-12-11 was done, what the severities mean, or you repeat the audit for a regime."
---

# Regime audit brief (compliance_poc, 2026-12-11)

You audit ONE compliance regime of the repository `<repository root>` against its regulation.
The regime key is in your task message (`<key>`). This is a read-only audit: change NO file in the repository,
run no git command that changes state, call no model API. Write one report file (path below) and return a short summary.

## Why

The repository is a regulation-driven demonstration for a Farm Credit agricultural credit association (ACA).
Each regime has: a specification with quotes from pinned regulation text, a deterministic evaluator that follows the
specification, a template catalog (wording for loan officers and examiners), a prompt for a narrator model, and tests.
A script already proved that each quote is in the pinned text. Nothing yet proved that the rules READ the regulation
correctly, that the specification holds each duty, or that the wording is right. That is your job. The first audience
of the product is a regulatory examiner (FCA, CFPB). An examiner will check each rule against the regulation text,
so a wrong reading, a missing duty or a loose term is a real defect. Be thorough and exact. Do not be polite to the code.

The owner will turn your findings into a plan of small steps that Sonnet-class agents implement. A regime with no
finding that needs a change gets a pull request "Passed audit against regs". So a false PASS and a false finding both
cost: report only what you verified, and say how you verified it.

## What to read (replace <key>)

1. `docs/regimes.md` and `specs/regimes/README.md` (format, marks V/P/S, "the specification leads").
2. `specs/regimes/<key>.md` (the specification) and `specs/regimes/issues/<key>.md` (known gaps and open questions).
3. Every file in `compliance_mcp/<key>/pack/sources/` (the pinned regulation text; read ALL of it, not only the quoted
   lines), plus `pack/manifest.yaml`, `pack/authorities.yaml`, `pack/input.schema.json`, and each other YAML in `pack/`
   (thresholds, values).
4. `compliance_mcp/<key>/rules.py`, `adapter.py`, `regime.yaml` (and other .py files there).
5. `compliance_common/templates/catalog/<key>.yaml` (requirement / action / refer / who / label / why wording).
6. `prompts/<key>.md` (only the body between "## Purpose" and "## Output Contract" is regime-specific).
7. `tests/test_<key>_evaluator.py` (are the expected answers right against the regulation?).
8. The `<key>_case` object of `sample_loan.json`, and the row of the regime in `docs/suite.md`.
9. Shared code only as needed: `compliance_common/decision.py`, `compliance_common/calendar.py`,
   `compliance_common/templates/examiner.py` and `loan_officer.py`.

The regime `auditor` has no regulation: its requirements are institution policy (cross-regime consistency checks).
For `auditor`, audit dimension A as "does it check each cross-regime fact that two or more regimes share" (read the
`*_case` objects of `sample_loan.json` and skim the input schemas of the other regimes to find shared facts), and
dimensions C to F as written.

## Tools you may use

- Run the checkers and tests (read-only):
  `cd <repository root> && .venv/bin/python scripts/check_regime_spec.py <key>`,
  `.venv/bin/python scripts/trace_spec.py <key>`,
  `PYTHONPATH=tests .venv/bin/python -m unittest tests.test_<key>_evaluator`.
- Probe the evaluator with your own cases to CONFIRM a suspected code defect. Put probe scripts in
  `<audit work folder>/probe/<key>/` (create it), never in the repository. Import with
  `sys.path.insert(0, "<repository root>")`; the entry point is `evaluate_<key>(case)` in
  `compliance_mcp/<key>/rules.py`. A confirmed defect needs the probe input and the output in the report.
- You may fetch public regulation text to check currency or a section that is not pinned (ecfr.gov, govinfo.gov,
  uscode.house.gov, consumerfinance.gov, fca.gov), if you have a fetch tool. Put nothing about the user or the project in a
  request. eCFR needs compression and a date not after the title's `up_to_date_as_of`. If a fetch fails, do not loop on it:
  say "not verified against current text" and go on.

## Audit dimensions

For each, the unit is a requirement of the specification (requirement ID = rule ID), or a passage of the regulation.

**A. Completeness (regulation -> specification).** Walk the pinned text paragraph by paragraph. For each duty,
prohibition, condition, exception, definition or time limit that bears on ONE loan file AT ORIGINATION for an ACA and is
inside the regime's Scope: is there a requirement that holds it, or an entry in the issue file, or a line in "Out of
scope"? Report each one that has none (a silent gap). Then the other direction of scope: which sections of the same
regulation are NOT pinned but hold duties that the Scope section implies? Label those "from knowledge, not verified
against text" unless you fetched them. Also check currency: the issue date of each pin in the manifest against
amendments you know of or can fetch; every number that is adjusted each year (thresholds, loan limits, fees) against
the year of the review dates in the tests and the sample loan.

**B. Accuracy (specification -> regulation).** For each requirement: does the quoted text, read with its surrounding
paragraphs, support the rule as written? Look for: a condition that the text does not have, or a missing one; an
exception or safe harbor in the text that the rule does not have; a wrong time rule (business day against calendar day,
"before consummation" against "after application", which definition of business day); a wrong party (applicant, borrower,
consumer, creditor, lender, covered borrower); a wrong citation (parent paragraph, wrong sub-paragraph, a cite the quote
is not from); a number that differs from the text; an outcome mapping that makes absence of a fact look like compliance;
`does_not_apply` where the text still imposes the duty; a "more restrictive reading" that is not recorded as one; mark V
on a rule that is really institution policy (should be P or S).

**C. Accuracy (code -> specification).** For each requirement and each outcome: does `rules.py` do what the
specification says? Check rule order and precedence (a recorded failure against a missing fact), the classification and
compliance-result mapping, date arithmetic, comparison operators at the boundary (< against <=), numbers hard-coded in
code against pack values, input-schema enums against what the code tests, facts the specification reads that the schema
cannot carry, facts the code reads that the specification does not name. The specification leads: where code and
specification differ and the regulation agrees with the specification, it is a code defect; where the regulation
disagrees with both, it is a specification defect first.

**D. Language.** Read each rule message in `rules.py`, each catalog entry and the prompt body as an examiner would.
Report: a term used against its regulatory definition, or two terms used for one thing (consummation / closing,
applicant / borrower / consumer / customer, APR / MAPR, appraisal / evaluation / valuation, notice / disclosure); "must"
where the text says "may" or the reverse; a sentence that states a legal conclusion the evaluator cannot make; a citation
in wording that is not an authority of that rule; a `who` or routing that sends a duty of the institution to the customer
or the reverse; the `scope_note` of `regime.yaml` against the real limits of the evaluator. Also record, as counts, facts
for the narrative-tightening work: (1) how many rule messages are one fixed sentence that restates the rule for every
outcome (so a finding's "Condition" repeats its "Requirement" and does not say what the record showed) against how many
vary with the facts; (2) the three rules with the longest `cite` lists in the catalog; (3) catalog `requirement`
sentences that explain the regulation at length where a citation would do.

**E. Tests.** A test that expects an answer the regulation text contradicts; an outcome of a requirement or a boundary
that no test exercises (trace_spec proves each outcome is produced once; it does not prove boundaries).

**F. Known issues.** For each entry of the issue file with status `deferred`: is it (1) a real open question for
counsel or the institution that should stay open, (2) answerable now from the pinned text (say the answer), or
(3) a defect or gap that should be fixed now for an examiner-first demonstration? Do not repeat an entry as a new
finding; refer to it by its heading.

## Rules of evidence

- Each finding cites the regulation passage (source file and the words) AND the repository location (`path:line`).
- Verify before you report: read the passage again, and for a code finding run a probe. Give a confidence: `confirmed`
  (probe or unambiguous text), `likely` (clear reading, no probe possible), `question` (the text is unclear: a question
  for counsel, not a defect).
- Knowledge that is not in a pinned or fetched text is labelled "from knowledge".
- No legal advice: you report where the artifacts differ from the text. Counsel decides the reading.
- Do not report style preferences. A wording finding must name the term and the passage that it conflicts with.

## Severity

- S1 wrong answer: the evaluator can give a compliance result or rule outcome that the regulation text contradicts
  (Compliant or does_not_apply where a duty is unmet or unknown, or Non-Compliant where the text permits).
- S2 gap: a duty or exception inside the Scope, at origination, with no requirement, no issue entry and no
  out-of-scope line; or a stale pin or number.
- S3 wording or citation: wrong term, wrong cite, misleading message, wrong mark, wrong routing; the outcome is right.
- S4 note: improvement, test gap, tightening fact. No defect.

## Report file

Write `<audit work folder>/<key>.md` with exactly these sections:

```
# Audit: <key> (<title>), specification revision <n>
Auditor: Claude Fable 5.2, effort high, 2026-12-11. Method: brief of 2026-12-11.
## Verdict
PASS or NEEDS WORK. One paragraph: the count of findings by severity, and the two or three that matter most.
(PASS only when there is no S1, S2 or S3 finding and no deferred issue in class 3.)
## Checks run
Each command, its result in one line.
## Coverage table
One row per paragraph of the pinned text that holds a duty in scope: paragraph | requirement ID(s) or issue heading or "out of scope" or GAP.
## Findings
### <KEY>-F01 <short title>
- Severity / dimension / confidence:
- Regulation: <cite>, source file, the words
- Repository: path:line (spec, code, catalog, prompt or test)
- What is wrong: plain statement
- Evidence: probe input and output, or the comparison
- Fix: specification change first (new or changed requirement text, quote, outcomes), then code, catalog, prompt, tests. Name the files.
(repeat; order by severity)
## Known issues review
One line per deferred entry: heading | class 1, 2 or 3 | one sentence.
## Narrative facts
The counts of dimension D: fixed against fact-specific messages, longest cite lists, long requirement sentences.
## Proposed plan steps
A numbered list of small steps (each one a Sonnet agent can do alone in one sitting): title, finding IDs covered, files touched,
the check that proves it (a test name or a checker command). Order: specification first, then evaluator and tests, then catalog, then prompt.
```

Write the report in plain short sentences. Then return to the caller, as your final message, ONLY: the verdict line, the
counts by severity, and the titles of the S1 and S2 findings (one line each). The caller reads the file for the rest.
