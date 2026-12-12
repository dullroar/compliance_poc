---
gist: "Read me when: you change the YBS evaluator to follow its specification, or you review the gaps and open questions of the YBS regime."
---

# YBS regime specification issues

An entry with the status `open` is a change that the code step must make. An entry with the status `deferred` is a duty or a question that this plan does not add to the evaluator.

## YBS catalog citations and basis

Kind: error
Status: applied

- Text: see each requirement. 12 CFR 614.4165 supplies no age, experience or sales limit and no attribution rule.
- Code: each catalog entry cites "Institution YBS policy (12 CFR 614.4165)". The entry `YBS-PERSON-*-PRODUCER` has the basis "institution policy", but the evaluator gives `regulatory`.
- Specification: the producer rule is regulatory and cites 12 CFR 614.4165(b)(1)(i) and (d). All other rules are institution policy and cite the policy files. Each catalog `cite` is the citations of its requirement, joined with "; ".

## YBS catalog field texts

Kind: error
Status: applied

- Text: the pinned file holds no age, experience or sales limit.
- Code: the `why` texts of the catalog fields for the date of birth, the years of farming and the sales say "the Farm Credit limit".
- Specification: the limits are institution policy. The texts must not present them as Farm Credit or FCA limits.

## YBS-PERSON-YOUNG-DOB

Kind: error
Status: applied

- Text: institution policy. The pinned files hold no text about the date of birth.
- Code: a date of birth after the evaluation date gives a negative age, and the person is eligible as Young.
- Specification: such a date cannot give an age. The outcome is `unable_to_determine`.

## YBS-ENTITY-*-ATTRIBUTION documentation not recorded

Kind: contradiction
Status: applied

- Text: the policy file requires review when the attribution documentation is absent or insufficient.
- Code: an organization or a trust with no `attribution_documented` fact gets categories from its persons, as if the documentation were sufficient.
- Specification: absence of a fact is never compliance. The categories are derived only when the case records the documentation as sufficient. Else the outcome is `review_required`.
- Effect on the code step: the fixtures that expect derived categories must record `attribution_documented: true`. This entry says that the old outcome for a case with no such fact was wrong. The file `sample_ybs_case.json` has an entity with no such fact. It is not in `touches` of the code step, and its entity then gets "Review Required".

## YBS-PERSON-*-PRODUCER meaning of producer

Kind: unclear
Status: open

- Text: the program is for "farmers, ranchers, and producers or harvesters of aquatic products" (12 CFR 614.4165(b)(1)(i)). The pinned 12 CFR 613.3000(a)(1) defines a bona fide farmer or rancher as "a person owning agricultural land or engaged in the production of agricultural products". Paragraph (a)(4) defines a producer or harvester of aquatic products. Section 613.3000(a) applies "for purposes of this subpart". Only FCA FAQ question 9 links it to the YBS coding.
- Code: one fact, `is_agricultural_producer`, with no description (finding YBS-F06).
- Specification: the producer fact means a bona fide farmer or rancher of 12 CFR 613.3000(a)(1), or a producer or harvester of aquatic products of 12 CFR 613.3000(a)(4). A person who owns agricultural land and does not produce is a farmer. A fact that is not recorded gives `unable_to_determine`. 12 CFR 613.3000 is a pinned source of the pack (`ecfr-12-cfr-613-3000-2026-12-10`).
- Decision: decided by the plan author for the owner on 2026-12-11; counsel must confirm (owner question 5). It replaces the earlier text of this entry: "A reviewer confirms that an aquatic producer or harvester is recorded as a producer."
- Basis:
  - FCA YBS FAQ, question 9, pinned: `https://www.fca.gov/bank-oversight/guidance-faqs/young-beginning-and-small-farmers-and-ranchers`.
  - The same page, question 5: "If the minor is a bona fide farmer as defined in [section] 613.3000(a)(1)".
  - FCA Bookletter BL-040 (revised), 2023-12-29, example 5 (not pinned): `https://ww3.fca.gov/readingrm/Handbook/FCA%20Bookletters/BL-040%20REVISED.pdf`.
  - 12 CFR 613.3000, pinned: `https://www.ecfr.gov/current/title-12/section-613.3000`.
- Confidence: high.
- For counsel: confirm the link from 12 CFR 613.3000(a), which says "For purposes of this subpart", to 12 CFR 614.4165. FCA guidance makes the link. The regulation text does not.
- Step s03 (specification revision 3): the requirement YBS-PERSON-*-PRODUCER states the meaning of the fact and quotes 12 CFR 613.3000(a)(1) and (a)(4). The Scope names FCA FAQ questions 5 and 9 as the link, and the outcome lines say "farmer, rancher, or producer or harvester of aquatic products". The name of the fact `is_agricultural_producer` does not change. The status stays `open` until the code step changes the messages, the schema description and the catalog.

## YBS entity producer status

Kind: unclear
Status: open

- Text: the pinned 12 CFR 614.4165 does not say how an entity is a farmer, rancher or producer. FCA FAQ question 4 says that an entity that is not closely held does not qualify, and that a closely held entity is Young or Beginning through an owner with a material ownership interest.
- Code: the evaluator ignores `is_agricultural_producer` on an entity. An entity qualifies through its persons only, and each of them must qualify.
- Specification: an entity still qualifies through its owners for Young and Beginning, with the rule of the entry "YBS entity attribution rule (FAQ question 4)". Small uses the gross cash farm income of the entity when only the entity signs the note.
- Decision: the earlier decision (orchestrator, owner direction 2026-12-10) was: "An entity qualifies through its attributed persons only, and each of them must qualify." The new decision of the entry "YBS entity attribution rule (FAQ question 4)" reverses the part "each of them must qualify".

## YBS entity attribution rule (FAQ question 4)

Kind: contradiction
Status: open

- Text: FCA FAQ question 4, pinned, "should be used by institutions beginning Jan. 1, 2026": "A loan to a publicly held entity or other entity that is not closely held will not qualify for YBS coding." And: "If at least one of the entity owners has a material ownership interest and meets the definition for young or beginning". And: "If only the entity is signed on the note, use only the entity's GCFI."
- Code: `entity_policy.yaml` has `entity_category_rule: all_attributable_people_must_qualify`. Probe P3 (audit): an LLC with a 99 percent owner who is Young and Beginning and a 1 percent owner who is not gives `not_eligible` for both categories. Probe P10: an entity with its own sales of 5000000 and one small owner gives Small (finding YBS-F05).
- Specification: institution policy (mark P). An entity recorded as not closely held is `not_eligible`. A closely held entity is Young or Beginning when one owner with a recorded material ownership interest qualifies, and Small by its own gross cash farm income. A fact that is not recorded gives `unable_to_determine`.
- Decision: decided by the plan author for the owner on 2026-12-11; counsel must confirm (owner question 2). This reverses the decision of 2026-12-10 that all attributed persons must qualify.
- Basis:
  - FCA YBS FAQ, questions 1 and 4, pinned: `https://www.fca.gov/bank-oversight/guidance-faqs/young-beginning-and-small-farmers-and-ranchers`.
  - The same FAQ as a PDF dated 2025-08-21: `https://www.fca.gov/template-fca/bank/YBS_FAQs_Final.pdf`.
- Confidence: medium.
- Fixtures that change: `tests/fixtures/ybs/representative_loan_cases.json` (`joint-operating-llc-renewal`), `tests/fixtures/ybs/scenarios.json` (`ownership-control-divergence`) and each fixture of an entity with mixed owners.
- For counsel: the institution defines "closely held" and "material ownership interest". The FAQ leaves both to its policy. Confirm also the use of the FAQ rule for a loan made before 2026-01-01. The FAQ applies from 2026-01-01.
- Step s04 (specification revision 3): the new requirement YBS-ENTITY-*-CLOSELY-HELD (mark P) quotes FAQ question 4 and uses the new fact `closely_held`. YBS-ENTITY-*-ATTRIBUTION (mark P) uses one owner with `material_ownership_interest: true` for Young and Beginning, and the own income of the entity for Small (finding YBS-F15: the clause "an attributed person needs review" is removed). The institution records `closely_held` and `material_ownership_interest` by its own criteria. The policy file has `entity_category_rule: one_owner_with_material_interest_qualifies`. The pinned policy file uses the term "controlling person" only (finding YBS-F10). The status stays `open` until the later steps change the messages, the catalog and the prompt.

## YBS entity kind not recorded

Kind: unclear
Status: open

- Text: institution policy. The policy has special handling for trusts, successors and reorganizations. FCA FAQ question 4 requires a closely held entity.
- Code: an entity with no `entity_kind` fact is an organization. An entity with no `closely_held` fact does not exist in the schema.
- Specification: an entity with no recorded entity kind gets `review_required` from YBS-ENTITY-*-ATTRIBUTION, before the trust and succession rules. An entity with no recorded closely held fact gets `unable_to_determine` from YBS-ENTITY-*-CLOSELY-HELD, after the review rules and before the derived categories. It is never compliance. The entity kind is required.
- Decision: decided by the plan author for the owner on 2026-12-11; counsel must confirm. It replaces the earlier text "A trust or a successor that the case does not mark does not get the special rules."
- For counsel: the institution defines "closely held" and "material ownership interest". Decide if an entity with no recorded kind needs a review by a person. The plan gives `review_required` for the kind, because the kind decides which special rules apply.
- Step s04 (specification revision 3): the order of the entity rules in the Scope and the requirement YBS-ENTITY-*-CLOSELY-HELD state these outcomes. The code step in this step adds the facts `entity_kind` (required), `closely_held` and `material_ownership_interest` to the input schema and to the fixtures. The status stays `open` until the catalog and message steps are done.

## YBS entity mixed outcomes

Kind: unclear
Status: open

- Text: the policy file says that all attributable people must qualify. It does not say what to do when one person does not qualify and another person is not determined. FCA FAQ question 4 replaces "all must qualify" with "at least one of the entity owners".
- Code: the outcome is `unable_to_determine`.
- Specification: for Young and Beginning, one qualifying owner with a recorded material ownership interest gives `eligible`, even when another owner is not determined. When no owner qualifies and one owner is not determined, the outcome is `unable_to_determine`. A fact that is not recorded is never compliance.
- Decision: decided by the plan author for the owner on 2026-12-11; counsel must confirm. It reverses the earlier reading that all owners must qualify.
- For counsel: confirm the result when one owner qualifies and another owner has no recorded ownership interest.
- Step s04 (specification revision 3): YBS-ENTITY-*-ATTRIBUTION states the outcome of each case. An owner whose ownership interest is not recorded does not make the entity `eligible`. Such an owner, or an owner who is not determined, gives `unable_to_determine` when no other owner qualifies and the owner can decide the category. An owner with `material_ownership_interest: false` never decides it.

## YBS different results for requested subjects

Kind: gap
Status: open

- Text: the pinned policy files hold no rule for joint borrowers. FCA FAQ question 7, pinned: "A loan in which any of the primary obligors are bona fide farmers who meet the definition of young or beginning". Question 3: "the loan should not be coded small if the aggregated GCFI of all borrowers exceeds $350,000". Question 1: "Only the person(s) or entity(s) primarily obligated by signature on the promissory note should be considered for YBS coding."
- Code: when the requested subjects have different classifications, the record is "Review Required". No rule result names the reason (finding YBS-F07, probe P4).
- Specification: institution policy (mark P). The record classifies the loan from its primary obligors (`primary_obligor_ids`). The loan is Young or Beginning when one primary obligor qualifies. The loan is Small when the combined gross cash farm income of all primary obligors is less than the limit. A guarantor does not count. No recorded primary obligor gives `unable_to_determine`.
- Decision: decided by the plan author for the owner on 2026-12-11; counsel must confirm (owner question 6). The entry was deferred before.
- Basis:
  - FCA YBS FAQ, questions 1, 3 and 7, pinned: `https://www.fca.gov/bank-oversight/guidance-faqs/young-beginning-and-small-farmers-and-ranchers`.
- Confidence: high.
- For counsel: confirm the result for a combined income of exactly 350000 USD. The plan gives not Small, because question 3 says "under $350,000" and also "exceeds $350,000". Confirm also the use of the FAQ rule for a loan made before 2026-01-01.
- Fixtures that change: each fixture of a joint loan, and the YBS case of `sample_loan.json` (changed by the parent plan).
- Step s05 (specification revision 3): the new requirement YBS-CASE-*-OBLIGORS (mark P) quotes FAQ questions 1, 3 and 7 and the new policy key `primary_obligor_rule`. The new fact `primary_obligor_ids` replaces `determination_subject_ids`. It has no default. A fact that is not recorded gives `unable_to_determine`. The Scope states that the classification of the record comes from the three outcomes of this requirement, so each "Review Required" has a rule ID (findings YBS-F07 and YBS-F15). The status stays `open` until the later steps change the messages, the catalog and the prompt.
- Sum at the limit: a combined income of exactly 350000 gives `not_eligible` for Small, as the entry above says. FAQ question 2 says "under $350,000" and question 3 says "exceeds $350,000"; the pinned text does not decide the exact limit for a sum. Counsel decides.
- The FAQ does not say how to code Small when no primary obligor is a farmer. The plan gives `not_eligible`, the stricter reading.

## YBS-PERSON-YOUNG limit and operator

Kind: error
Status: open

- Text: FCA Bookletter BL-040 (revised), 2023-12-29 (not pinned; PDF `https://ww3.fca.gov/readingrm/Handbook/FCA%20Bookletters/BL-040%20REVISED.pdf`): "who is 35 years old or younger as of the date the loan is originally made". The pinned FAQ page does not repeat the age limit.
- Code: `young_age_limit: 35` with `young_operator: lt`. Probe P1: date of birth 1991-06-01 and evaluation date 2026-06-01 (age 35) gives `not_eligible`. Probe P1b (age 35 and 364 days) gives the same result (finding YBS-F02).
- Specification: the operator is `lte`. A person is Young until the 36th birthday.
- Decision: decided by the plan author for the owner on 2026-12-11; counsel must confirm. It reverses the decision of 2026-12-10 that the demonstration values apply.
- Fixtures that change: `young-at-2026-boundary` of `tests/fixtures/ybs/scenarios.json` expects `eligible`. A new case one day after the 36th birthday expects `not_eligible`.
- For counsel: the age limit rests on the bookletter, which is not pinned.
- Step s02 (specification revision 3): the specification quotes the record `ybs-fca-2024` (`young_operator: lte`). The code step changes the evaluator and the fixtures. The status stays `open` until then.

## YBS-PERSON-SMALL limit, operator and measure

Kind: error
Status: open

- Text: FCA YBS FAQ, question 8, pinned: "A small farmer is defined as normally generating less than $350,000 in annual gross cash farm income (GCFI) from agricultural or aquatic products." BL-040 (revised) says that the new limit starts on 2024-01-01 (not pinned).
- Code: the record `ybs-policy-2024` has 250000 and the record `ybs-policy-2026` has 400000, both with `lte`, on gross agricultural sales. Probe P2b (sales 300000 in 2025) gives `not_eligible`. Probe P2d (375000 in 2026) and probe P2c (350000 in 2026) give `eligible` (finding YBS-F03).
- Specification: the measure is the normal annual gross cash farm income. The limit is 350000 with the operator `lt`, from 2024-01-01. A date or an income that is not recorded gives `unable_to_determine`. A date before 2024-01-01 gives `unable_to_determine`.
- Decision: decided by the plan author for the owner on 2026-12-11; counsel must confirm. It reverses the decision of 2026-12-10 that the demonstration values apply.
- Fixtures that change: each boundary case of `tests/fixtures/ybs/scenarios.json`. New cases at 349999 (`eligible`) and 350000 (`not_eligible`).
- For counsel: the word "normally" in the FAQ question 8 is not tested by one year of income. Decide what the institution records.
- Step s02 (specification revision 3): the requirement YBS-PERSON-SMALL-SALES is now YBS-PERSON-SMALL-INCOME, with the fact `annual_gross_cash_farm_income` and one authority (finding YBS-F08). The pinned FAQ question 8 supports the limit and the measure. The definition of gross cash farm income (crop and livestock sales, government payments, receipts from custom work, and other farm-related income) is in BL-040, footnote 2, which is not pinned. The status stays `open` until the code step.

## YBS measurement date

Kind: gap
Status: open

- Text: BL-040 (revised) says that the date at which YBS status is determined changes from "as of the loan transaction date" to "as of the date the loan is originally made" (not pinned). FCA FAQ question 10, pinned, defines the origination date.
- Code: the age is calculated to `evaluation_date`, and the threshold record is chosen by `evaluation_date`. The schema has no fact for the date the loan is made. Probe M3: date of birth 1989-05-15, loan made 2024-05-01 (age 34), evaluation date 2024-06-01 gives `not_eligible` (finding YBS-F04).
- Specification: the measurement date is the date the loan is originally made. It is a new fact, `loan_origination_date`. A date that is not recorded gives `unable_to_determine` for Young and Beginning. The threshold record is the one effective on that date.
- Decision: decided by the plan author for the owner on 2026-12-11; counsel must confirm. It reverses the decision of 2026-12-10 that the evaluation date is the measurement date.
- Fixtures that change: a case where the two dates give different ages, and a case with the date not recorded.
- For counsel: no threshold record exists before 2024-01-01. The plan gives `unable_to_determine` for such a loan.
- Step s02 (specification revision 3): the Scope names `loan_origination_date` with the meaning of FAQ question 10. YBS-PERSON-YOUNG-DOB, YBS-PERSON-BEGINNING-EXPERIENCE and YBS-PERSON-SMALL-INCOME give `unable_to_determine` when the date is not recorded or is before 2024-01-01. The status stays `open` until the code step.

## YBS definitions of young, beginning and small

Kind: gap
Status: open

- Text: 12 CFR 614.4165 uses the three words and does not define them in the pinned file. FCA guidance defines them: Bookletter BL-040 (revised), 2023-12-29, and the FCA YBS FAQ (PDF dated 2025-08-21). The FAQ page is pinned as `fca-ybs-faq`. The bookletter is a PDF and is not pinned.
- Code: the thresholds of `thresholds.yaml` are demonstration values (finding YBS-F01).
- Specification: the institution adopts the FCA definitions as its policy (mark P). Young is 35 years old or younger and Beginning is 10 years or less of experience, each on the date the loan is originally made. Small is normal annual gross cash farm income less than 350000 USD, from 2024-01-01. The entries "YBS-PERSON-YOUNG limit and operator", "YBS-PERSON-SMALL limit, operator and measure" and "YBS measurement date" give the detail.
- Decision: decided by the plan author for the owner on 2026-12-11; counsel must confirm. This reverses the decision of 2026-12-10 (orchestrator, owner direction): "the institution policy of the pack sets the limits, as demonstration values, and the evaluation date is the measurement date. No FCA guidance is relied upon."
- Basis:
  - FCA Bookletter BL-040 (revised), 2023-12-29, `https://ww3.fca.gov/readingrm/Handbook/FCA%20Bookletters/BL-040%20REVISED.pdf`. It is a PDF and is not pinned. The sha256 is in the audit report. Archive copy: `https://web.archive.org/web/20251105234942id_/https://ww3.fca.gov/readingrm/Handbook/FCA%20Bookletters/BL-040%20REVISED.pdf`.
  - FCA YBS FAQ page, pinned: `https://www.fca.gov/bank-oversight/guidance-faqs/young-beginning-and-small-farmers-and-ranchers` (PDF dated 2025-08-21: `https://www.fca.gov/template-fca/bank/YBS_FAQs_Final.pdf`).
  - Preamble of the final rule (88 FR 89280): `https://www.govinfo.gov/content/pkg/FR-2023-12-27/html/2023-27929.htm`.
  - Farm Credit Council: `https://farmcredit.com/news/farm-credit-continues-delivering-on-mission-to-support-young-beginning-and-small-farmers/`.
- Confidence: high.
- For counsel: confirm that the institution adopts BL-040 as its policy. Decide the definition for a loan made before 2024-01-01. The plan gives "Unable To Determine", because no fetched text holds the earlier definition in full.

## YBS compliance result "Compliant"

Kind: unclear
Status: open

- Text: 12 CFR 614.4165 (pinned, all of it) puts duties on the bank and on the board of the association. It has no duty for one loan or one borrower.
- Code: `_compliance_result` in `rules.py` gives "Not Applicable" for "Not Eligible", "Potential Issue" for "Review Required" and "Compliant" for each other determined classification. The specification does not name this mapping (finding YBS-F07, probe P2d).
- Specification: the section "Scope" states the mapping. "Compliant" means that the classification was determined from recorded facts. It is not a finding that the association met 12 CFR 614.4165.
- Decision: decided by the plan author for the owner on 2026-12-11; counsel must confirm (owner question 3). The owner accepted the default: keep "Compliant". The alternative is "Not Applicable" for each determined classification.
- For counsel: decide if "Compliant" is the right word for a classification result.
- Step s03 (specification revision 3): the Scope states the mapping and the meaning of "Compliant". The status stays `open` until the code step adds the tests that assert `compliance_result`.

## YBS classification label "Not Eligible"

Kind: unclear
Status: open

- Text: 12 CFR 614.4165 does not use the word "eligible". In 12 CFR 613.3000(b) "eligible" means eligible to borrow.
- Code: the classification "Not Eligible" is in `decision-record.schema.json`. It means that the subject is in none of the three categories (finding YBS-F10, probe P1c).
- Specification: keep the label. The section "Scope" says that "Not Eligible" means "in none of the three categories" and not eligibility to borrow. The trust rule uses one term, the role "controlling person" of the schema, in place of "beneficial control".
- Decision: decided by the plan author for the owner on 2026-12-11; counsel must confirm (owner question 4). The owner accepted the default: keep "Not Eligible". The alternative is a new label such as "Not YBS", which changes the decision record schema, the adapter and the tests.
- For counsel: decide if a reader can mistake the label for a decision about the right to borrow.
- Step s03 (specification revision 3): the Scope states the meaning of "Not Eligible". The status stays `open` until the code step changes the term "beneficial control" in the pack and in the rule message.

## YBS program duties

Kind: gap
Status: deferred

- Text: the association establishes a program with qualitative factors and annual quantitative goals, includes it in its business plan and gets it reviewed by its funding bank. The bank reports to the FCA each year (12 CFR 614.4165(b), (c) and (d)).
- Code: no rule. These duties are not facts of one loan file.
- Specification: no requirement.

## YBS covered credit and territory

Kind: gap
Status: deferred

- Text: "credit" and "services" are loans, participation interests, leases and related services under title I or II of the Act (12 CFR 614.4165(a)). The program serves YBS farmers and ranchers in the territory of the association (12 CFR 614.4165(d)).
- Code: no fact and no rule for the title of the loan or for the territory.
- Specification: no requirement. A classification does not show that the loan counts for the program.
- Class 2 answer: the text of 12 CFR 614.4165(a) limits credit to loans and participation interests under title I or II of the Act. The case file holds the title in `elig_case`, and the regime `terr` holds the territory. The YBS review does not test either of them. The scope note says so (finding YBS-F12, step `s03-scope-and-terms`). The owner decides later if a cross-regime check in `auditor` is needed. The status stays `deferred`.
- Step s03 (specification revision 3): the Scope says that the review does not test program credit or the territory, that a classification is not a finding on the program duties, and that the definitions follow BL-040 and the FCA FAQ as institution policy. The code step changes the `scope_note` of `regime.yaml`.

## Citations in code-written wording with no authority

Kind: unclear
Status: applied

- Decision needed: the owner of the specification must add the authority to the requirement, with a quote from a pinned source, or change the wording.
- Text: the record holds no authority for the paragraph that the wording cites. This entry makes no claim about the paragraph.
- Code: a scope note cites 12 CFR 614.4165. The `authority_source` field of `compliance_mcp/ybs/adapter.py` cites it also.
- Specification: no change.
- Decision (step r04): the scope note now cites no paragraph.
