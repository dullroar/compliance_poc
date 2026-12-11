# The regime specification method

Read this file before you write a regime specification, an evaluator, an evaluator test or a response template.

It has four parts: the format of a regime specification, the rules of the two checkers, how a decision record carries its authorities, and what the author measured on 2026-12-09.

## 1. The format of `specs/regimes/<key>.md`

One file for each regime. The file has YAML front matter, three required sections and one requirement for each rule.

````markdown
---
gist: "Read me when: you change the ECOA evaluator, its tests, its response templates or its prompt."
regime: ecoa
prefix: ECOA
title: Equal Credit Opportunity Act (Regulation B)
revision: 1
---

# Equal Credit Opportunity Act (Regulation B) - regime specification

## Scope

What the evaluator decides, for which loans, from which facts of the case. Name the pinned sources.

## Out of scope

What the evaluator does not decide. Funds pricing, loan servicing and the general ledger are always out of scope.

## Requirements

### ECOA-MARITAL-INQUIRY

One or two sentences in plain words: the condition, and what each outcome means.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1002-5-2026-10-07
    cite: "12 CFR 1002.5(d)(1)"
    quote: "the exact words of the pinned text, 30 to 1500 characters"
outcomes: [satisfied, not_satisfied, unable_to_determine]
los: [AR-06]
```
````

Rules of the format:

- **The ID is the rule ID** that the evaluator gives to `compliance_common.decision.rule`. It starts with the `prefix` of the regime. It can have `*` parts, as in the template catalog: `YBS-PERSON-*-PRODUCER` is the requirement of `YBS-PERSON-YOUNG-PRODUCER`, `YBS-PERSON-SMALL-PRODUCER` and so on. When two requirements match a rule ID, the one with fewer `*` parts wins.
- **basis** is `regulatory` or `institution_policy`. It is the `basis` argument of `rule(...)`.
- **mark** says how the requirement was verified:
  - `V` (regulatory only): each authority has a quote, and the checker found the quote in the pinned source.
  - `P` (institution policy): a value or a method that the institution sets. The authority is a policy file of the pack.
  - `S` (institution policy): a value that was made up for the demonstration. Use it when no real institution set the value.
- **authority** is a list. `source` is the `id` of a source in `compliance_mcp/<key>/pack/manifest.yaml`. `cite` is the exact citation, to the paragraph. For a regulatory authority, `cite` starts with the `citation` of the source, and `quote` is required.
- **quote**: copy the words from the pinned file. Do not shorten with "...". Do not correct the text. White space does not matter. Quote the sentence that states the duty, the condition or the definition that the rule tests. If the rule needs two paragraphs, write two authorities.
- **outcomes** lists each outcome word that the rule can give. A test must produce each one.
- **los** (optional) names the IDs of the loan origination specification for the same rule, from the step file. It is a pointer for the reader. Do not copy text from that specification.
- No other field is allowed.

What you must not write:

- A regulatory requirement with no quote. If the pinned files do not hold the text, the rule does not go into the specification. Write the gap in `specs/regimes/issues/<key>.md`.
- A number of a regulation (a threshold, a number of days) only in the prose. The quote must hold it, or it is a pack value with its own requirement and the mark P or S.
- A requirement about funds pricing, loan servicing or the general ledger.

## 2. The issue file `specs/regimes/issues/<key>.md`

One file for each regime, with `gist` front matter. Each entry is a heading `## <rule ID or short name>`, then a line that starts with `Kind:` (gap, contradiction, error, unclear), a line that starts with `Status:` (open, applied, rejected, deferred), and then what the regulation text says, what the code does, and what the specification now says. A specification step writes the entries. A code step sets `Status: applied` when the code follows the specification. No entry is deleted.

In stage `spec`, the trace accepts a rule ID that the code emits and the specification does not have, only if the issue file names that rule ID. That is how a specification step removes or renames a rule: on purpose and on the record.

## 3. The two checkers

`python3 scripts/check_regime_spec.py KEY` checks one specification: the format, the marks, the sources and each quote. It reads the pinned file, compares its sha256 with the pack manifest and looks for the quote in the normalized text (`compliance_common.text.normalize`). `--export KEY` writes `compliance_mcp/KEY/pack/authorities.yaml`. `--current KEY` fails when that file is not equal to a new export.

`python3 scripts/trace_spec.py KEY` runs the evaluator tests of the regime (`tests/test_<key>_evaluator.py`, or the modules in the front matter field `tests:`) with the variable `COMPLIANCE_RULE_TRACE` set. Then each call of `rule(...)` writes its rule ID, outcome and basis to a file. The trace compares that file, the evaluator code and the template catalog with the specification:

| Check | Stage `spec` | Stage `code` (default) |
| --- | --- | --- |
| Each rule ID that the tests produce belongs to a requirement | yes, or the issue file names it | yes |
| The basis and the outcome that the tests produce are those of the requirement | no | yes |
| Each outcome of each requirement is produced by a test | no | yes |
| Each rule ID text in `compliance_mcp/<key>/*.py` belongs to a requirement | no | yes |
| Each rule entry of the template catalog belongs to a requirement, with its basis | no | yes (not with `--no-catalog`) |
| The `cite` of a catalog entry is the citations of the requirement, joined with "; " | no | yes (not with `--no-catalog`) |
| Each requirement has a catalog entry | no | yes (not with `--no-catalog`) |
| `pack/authorities.yaml` is equal to the export | no | yes |

`python3 scripts/trace_spec.py --matrix` writes `docs/traceability.md`.

## 4. How a decision record carries its authorities

- `compliance_mcp/<key>/pack/authorities.yaml` is generated from the specification. It is listed under `files:` in the pack manifest, so its hash is in each record and a changed quote changes the decision ID.
- `compliance_common.authority.table(key)` reads that file and returns its `rules` mapping. It returns `{}` when the file does not exist.
- `compliance_common.authority.attach(record, table)` gives each rule result a field `authority` (the list of authority IDs of its requirement) and gives the record a field `authorities` (each authority that a rule of the record names, one time, in the order of first use). `tests/test_regime_method.py` (`AuthorityRecordTests`) fixes this behavior.
- The evaluator calls `attach` before the decision ID is made, so the authorities are part of the sealed record.
- The model does not get the full pinned text. It reads `authorities` in the record. A citation that the record does not have is a grounding violation.

## 5. The recipe for one regime

1. **Sources.** The pinned files are in `compliance_mcp/<key>/pack/sources/`, and the pack manifest lists each with its sha256. Read them. For a new regime, `plans/reg-driven-regimes/reference/regimes.yaml` gives the title, the scope and what is out of scope.
2. **Specification step.** Write `specs/regimes/<key>.md`. For an existing regime, start from the rule IDs that the evaluator emits and the entries of the template catalog, read the regulation text for each, and write what the text says. Where the code and the text differ, the specification follows the text and the issue file gets an entry. Gate: `check_regime_spec.py KEY`, and for an existing regime `trace_spec.py KEY --stage spec`.
3. **Code step.** Make the evaluator, its tests and (for an existing regime) the template catalog follow the specification. Add a test for each outcome that no test produces. Run `check_regime_spec.py --export KEY`, list `authorities: authorities.yaml` under `files:` in the manifest, and repair the tests that hold a hash. Gate: `trace_spec.py KEY`.
4. **Agent step** (new regime). Write the template catalog file, the prompt body (you are the builder: follow `builders/agent_builder.md`) and the sample case. Gate: `trace_spec.py KEY` with the catalog, and `builders.build verify-prompts`.

## 6. What the author measured on 2026-12-09

- Both checkers and the 17 protected tests ran in a scratch copy of the repository, with a small reference version of the rule trace and of `compliance_common/authority.py`. All 17 tests passed.
- With that reference version in place (each record gets `authorities` and each rule result gets `authority`), and with the source folders of the ten new regimes present, the full offline suite of the repository passed: 707 tests, 8 live tests skipped. So the new fields break no test of today, and no test holds a decision ID.
- A pilot specification of the YBS regime with nine requirements passed `check_regime_spec.py` and `trace_spec.py --stage spec`. Stage `code` then found real work: four outcomes that no test produces, catalog citations that differ from the specification, and a basis that differs between the code (`regulatory`) and the catalog (`institution policy`) for `YBS-PERSON-*-PRODUCER`.
- The regulatory source of the YBS pack is a summary that a reviewer wrote, not the text of 12 CFR 614.4165. The checker refuses a Markdown file as a regulatory source. Step `a03-sources` fetches the section, and step `a05-ybs-source` makes it the source of the pack.
- `plan_tool.py fetch-sources` fetched all 60 sources of `regimes.yaml` in a scratch copy: 57 sections from the eCFR (titles 12 and 32, as issued on 2026-12-07) and 3 sections of the United States Code from govinfo.gov (2024 edition). They are 568 KB together. The pages of uscode.house.gov returned 404 to a script and are not used.
- The numbers of entries (rules and missing-fact fields) in the template catalog on that date: HMDA 105, VMI 23, ECOA 22, FZD 22, HVCRE 18, YBS 15, TRID 13, auditor 11, HPML 9. HMDA has two specification steps for that reason.
