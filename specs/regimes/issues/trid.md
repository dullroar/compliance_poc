---
gist: "Read me when: you change the TRID evaluator to follow its specification, or you review the gaps and open questions of the TRID regime."
---

# TRID regime specification issues

An entry with the status `open` is a change that the code step must make. An entry with the status `deferred` is a duty or a question that this plan does not add to the evaluator.

The code step also adds the new facts of these entries to the input schema, the tests, the sample cases that it can change and the template catalog.

## TRID catalog citations and bases

Kind: error
Status: applied

- Text: see each requirement.
- Code: the catalog entries and the rule messages cite fewer or wider paragraphs than the requirements. For example, TRID-CD-3DAY cites 12 CFR 1026.19(f)(1)(ii), and TRID-TOLERANCE cites "12 CFR 1026.19(e)(3); refund under (f)(2)(v)".
- Specification: each catalog `cite` is the citations of its requirement, joined with "; ". The three new policy requirements have the basis `institution policy`.

## TRID-APPLICATION-WINDOW rule

Kind: gap
Status: applied

- Text: the pinned sections give no start date. The date 2015-10-03 is a value of the pack.
- Code: for an earlier application date, the evaluator records a missing fact and gives no rule result.
- Specification: TRID-APPLICATION-WINDOW gives `unable_to_determine`. Its catalog entry takes the field `application_received_date`, which TRID-SCOPE has today.

## TRID-CREDITOR-OPEN-DAYS and TRID-HOLIDAY-CALENDAR rules

Kind: gap
Status: applied

- Text: 12 CFR 1026.2(a)(6) defines a business day from the open days of the creditor, and for some paragraphs from the legal public holidays.
- Code: the evaluator uses the pack default open days and the pack calendar, and no rule result shows this. The default is only a fact entry.
- Specification: two policy requirements show the values that the evaluator used. Neither one changes the classification.
- Open question: the default (Monday to Friday) gives a later Loan Estimate deadline than a creditor that opens on Saturday. A person must confirm that the default is safe for the institution.
Decision (orchestrator, owner direction 2026-12-10): keep the Monday to Friday default as a demonstration policy value for a lender with weekday offices. A creditor that opens on Saturday supplies its open days in the case.

## TRID-SCOPE consumer purpose

Kind: error
Status: applied

- Text: 1026.19(e)(1)(i) covers consumer credit. 1026.2(a)(12) defines consumer credit by its primary purpose.
- Code: the evaluator does not test the purpose. A business loan that real property secures is covered.
- Specification: TRID-SCOPE uses a new fact for the consumer purpose. A recorded false gives `does_not_apply`. A fact that is not recorded gives `unable_to_determine`, and the evaluator then decides the other rules.

## TRID-SCOPE timeshare

Kind: error
Status: applied

- Text: for a timeshare, only the seven-business-day rule does not apply ((e)(1)(iii)(C)). The Closing Disclosure must be received no later than consummation ((f)(1)(ii)(B)). The three-day Loan Estimate rule and the good faith rules apply.
- Code: the evaluator records a missing fact `timeshare`, decides no timing rule and no tolerance rule, and gives "Review Required".
- Specification: TRID-LE-3DAY and TRID-TOLERANCE apply. TRID-LE-7DAY gives `does_not_apply`. TRID-CD-3DAY uses consummation as the limit. The code step removes the `timeshare` missing fact and its catalog field.

## TRID-CD-REVISED-3DAY for a timeshare

Kind: unclear
Status: applied

- Text: (f)(2)(ii) requires receipt "in accordance with the requirements of paragraph (f)(1)(ii)(A)", the three-day rule. (f)(1)(ii)(A) has an exception for timeshares in (f)(1)(ii)(B). The text does not say which one governs a corrected disclosure of a timeshare.
- Specification: the more restrictive reading. The three-day limit applies. A person must confirm the reading.

## TRID waiver after receipt

Kind: error
Status: applied

- Text: a consumer may waive a waiting period after the consumer receives the disclosures ((e)(1)(v) and (f)(1)(iv)). The waiver is a dated written statement that all primary consumers sign. Printed forms are prohibited.
- Code: `waiver_documented` gives `does_not_apply` even when the disclosure was received after consummation.
- Specification: a waiver counts only if the consumer received the disclosure on or before consummation. The flag records that the statement meets the text. The evaluator does not test its content.

## TRID-CD-REVISED-3DAY changes not recorded

Kind: unclear
Status: applied

- Text: (f)(2)(ii) requires a new wait when one of three changes occurs.
- Code: an absent list and an empty list are the same. Each one means that no change occurred.
- Specification: an empty list records that no change occurred. An absent list is a fact that is not recorded. TRID-CD-REVISED-3DAY then gives `satisfied` only if a corrected disclosure was received by the three-day limit, and `unable_to_determine` if not. A corrected disclosure also gets a TRID-CD-CORRECTED result.

## TRID-TOLERANCE conditions of the ten percent group

Kind: error
Status: applied

- Text: the ten percent limit applies to recording fees, and to third-party service charges that are not paid to the creditor or an affiliate and for which the consumer is permitted to shop ((e)(3)(ii)). All other limited charges have zero tolerance.
- Code: the evaluator takes the category of the case and does not test the conditions.
- Specification: new facts record that a charge is a recording fee, whether it is paid to the creditor or an affiliate, and whether the consumer is permitted to shop. A recorded adverse fact moves the charge to zero tolerance. A fact that is not recorded gives `unable_to_determine` when the zero tolerance test changes the result.

## TRID-TOLERANCE changed circumstance and the ten percent group

Kind: error
Status: applied

- Text: for ten percent charges, a changed circumstance permits a revised estimate only when it increases the total of the group by more than 10 percent ((e)(3)(iv)(A)).
- Code: the evaluator uses each documented revised amount.
- Specification: the revised amounts of that reason count only above the 10 percent increase.

## TRID-TOLERANCE corrected disclosures for a refund

Kind: error
Status: applied

- Text: (f)(2)(v) requires a refund no later than 60 days after consummation, and corrected disclosures that show the refund within the same period.
- Code: the refund alone gives `satisfied`.
- Specification: a new fact records the delivery date of the corrected disclosures. Late disclosures give `not_satisfied`. A date that is not recorded gives `unable_to_determine`.

## TRID-TOLERANCE with an empty charge list

Kind: error
Status: applied

- Text: the good faith test compares each charge with its estimate ((e)(3)(i)).
- Code: an empty `charges` list gives `satisfied`.
- Specification: an empty list gives `unable_to_determine`.

## TRID-TOLERANCE excess inside the cure period

Kind: unclear
Status: deferred

- Text: the creditor complies if it refunds the excess no later than 60 days after consummation. The text does not name the state of an excess before that day.
- Code: the rule gives `not_satisfied`. The classification is "Potential Issue" until the review date is after the cure date.
- Specification: the same as the code for an excess before day 60 with no cure on the record. A person must confirm the reading.
- Update (step `s03-business-days`, TRID-F04): the part that is not a reading is now in the specification, section "Compliance result and classification". A refund date or a corrected-disclosure date after day 60 proves that the cure period ended without a cure, so the result is "Non-Compliant". An absent `review_date` is a reported missing fact. The code step builds both.

## TRID revised Loan Estimates

Kind: gap
Status: deferred

- Text: a creditor that uses a revised estimate must provide a revised disclosure within three business days ((e)(4)(i)), must not provide a revised Loan Estimate on or after the date of the Closing Disclosure, and the consumer must receive it four business days before consummation ((e)(4)(ii)). Comment 19(e)(3)(iv)-3 makes the proof of these timing requirements part of the documentation of a revision.
- Code: not decided. The scope note of `regime.yaml` says so.
- Specification: the dates and a timing rule stay open. A documented revision resets the baseline without a test of its timing by the evaluator. This reading is less restrictive than the text. A reviewer must test the timing.
- Update (step `s03-business-days`, TRID-F14): the specification defines `revision_documented` from comment 19(e)(3)(iv)-3. The fact is true only if the record shows the original estimate, the reason, the effect on the cost, the limit of the increase and the timing of (e)(4). The case holds no date of the revised disclosure, so the evaluator takes the fact from the case and does not test the dates. A later plan adds the dates and a timing rule.

## TRID reasons for a revised estimate

Kind: gap
Status: deferred

- Text: (e)(3)(iv)(B) to (F) have conditions. For example, (D) applies only to points, lender credits and rate-dependent terms, and (F) needs a statement on the first Loan Estimate and more than 60 days to settlement.
- Code: the evaluator takes the reason of the case and does not test these conditions.
- Specification: the same as the code. The case records the reason as a fact.

## TRID charges of (e)(3)(iii)

Kind: gap
Status: open

- Text: these charges are in good faith only if they are consistent with the best information reasonably available, and some also must be bona fide. Comment 19(e)(3)(iii)-4 of Supplement I: "to be bona fide, charges must be lawful and for services that are actually performed."
- Code: the evaluator does not test the category `no_tolerance_bona_fide`. A charge of this category passes with no test, also when the case records no basis for the estimate (audit part "Known issues review", probe P9: a charge of 100 that became 900 gives `satisfied` and "Compliant").
- Specification (step `s05-good-faith`): a charge of the category `no_tolerance_bona_fide` needs two recorded facts: the estimate was consistent with the best information reasonably available to the creditor (`estimate_best_information`), and, when the charge is paid to the creditor or an affiliate, that it is bona fide (`bona_fide`). A fact that is not recorded gives `unable_to_determine`. A fact that is recorded false gives an excess for the charge, at the zero tolerance rule. The evaluator does not test the facts. The case records them. The code step builds them. Counsel confirms that a recorded false fact is an excess.

## TRID other duties

Kind: gap
Status: deferred

- Text: 1026.19(e)(1)(ii) and (vi), (e)(2), (f)(1)(v), (f)(2)(i) (inspection before consummation), (f)(2)(iii) and (iv), (f)(3), (f)(4), (f)(5) and (g) have more duties. The second sentence of 1026.19(e)(3)(iv)(D) also has a duty: a revised disclosure within three business days of the rate lock.
- Code: not decided.
- Specification: out of scope.

## TRID text that is not pinned

Kind: gap
Status: deferred

- Text: 1026.2(a)(6) points to 5 U.S.C. 6103(a) for the holidays and names some of them. 1026.19(f)(2)(ii)(A) points to 12 CFR 1026.22 for an inaccurate APR. Neither text is pinned. Supplement I to part 1026 is now pinned (plan `regaudit-trid`, step `s01-issues`).
- Code: the pack calendar lists the holidays, including Juneteenth from 2021, and does not move a Saturday holiday. The case records an inaccurate APR as a fact.
- Specification: the calendar is a policy value (TRID-HOLIDAY-CALENDAR). The APR fact comes from the case. A reviewer must confirm both.
- Update: comment 2(a)(6)-2 of Supplement I confirms the calendar reading: an observed holiday is a business day. 5 U.S.C. 6103(a) stays open and is not pinned. The inaccurate APR of 1026.22 stays a fact of the case.
- Juneteenth (TRID-F17 item 9): the pack counts it from 2021. Comment 2(a)(6)-2 names four dated holidays. A closing in progress on 2021-06-19 is an edge case of one day. Counsel decides it. The audit cites an interpretive rule (86 FR 44267) that the pack does not pin.

## TRID earlier receipt of a disclosure

Kind: unclear
Status: open

- Text: 1026.19(f)(1)(iii) says that the consumer "is considered to have received" the disclosures three business days after delivery or mailing. Comments 19(f)(1)(iii)-1 and -2 of Supplement I let the creditor rely on evidence of earlier receipt. Comment 19(f)(1)(ii)-2 gives an email example.
- Code: the receipt date is always the presumed date. The case cannot record evidence of earlier receipt (TRID-F01).
- Specification: a later step records a receipt date and a fact that the evidence is documented. A date that has no recorded evidence keeps the presumption. A fact that is not recorded keeps the present outcome. Counsel confirms the reading of the comments.
- Decision (step `s02-closing-disclosures`): the specification (revision 4) says "is considered to have received". A recorded receipt date with recorded evidence replaces the presumed date when it is earlier than the presumed date and not before the delivery date. TRID-LE-7DAY, TRID-CD-3DAY, TRID-CD-REVISED-3DAY and TRID-CD-CORRECTED cite comments 19(e)(1)(iv)-2, 19(f)(1)(ii)-2, 19(f)(1)(iii)-1 and 19(f)(1)(iii)-2. Each of these rules states its outcome for an earlier receipt with evidence and for a receipt date without evidence. The code step still has to build it.

## TRID corrected Closing Disclosures

Kind: gap
Status: open

- Text: 1026.19(f)(2)(i) and (f)(2)(ii) apply to each corrected disclosure. Comment 19(e)(4)(ii)-1.iii of Supplement I describes a corrected disclosure that needs no new waiting period. A file can have more than one corrected disclosure (TRID-F08).
- Code: the case holds one corrected Closing Disclosure and no date for a change. When a change of (f)(2)(ii) is recorded, TRID-CD-CORRECTED gives no result.
- Specification: TRID-CD-REVISED-3DAY and TRID-CD-CORRECTED judge a list of corrected Closing Disclosures. Each entry records its delivery date, its method, its receipt facts and the changes of (f)(2)(ii) that it corrects (empty for none). Each rule gives one result: the worst outcome of its entries. A later step builds the list in the schema, the code and the tests. The list takes the place of the single corrected disclosure of the case. The case does not record when a change occurred, so the evaluator cannot test that an entry followed its change. Counsel confirms the reading.

- Decision (step `e08-corrected-list`): the evaluator builds the list `corrected_closing_disclosures` with the field `changes` in each entry. The old object `revised_closing_disclosure` stays as a one-entry form that corrects each change of `cd_changes_requiring_new_waiting_period`. An entry with unrecorded changes is taken to correct each recorded change. Each rule gives the worst outcome of its entries and its message names the entry. The case still records no date for a change.

## TRID result mapping with coverage not determined

Kind: unclear
Status: open

- Text: suite convention S-1 expects "Potential Issue" with the status "Unable To Determine" for a recorded failure when coverage is not determined.
- Code: a timing failure with an unrecorded scope fact gives the classification "Review Required", the status "Review Required" and the result "Non-Compliant". The specification (section "Compliance result and classification") states this mapping, so the code follows it.
- Question for counsel and the owner: is a timing failure on a file whose coverage is not determined "Non-Compliant", or "Potential Issue"? Until the answer, the specification decides.
- Update (step `x01-conventions`, owner decision 11, suite convention S-1): the owner decided the question. Old mapping: classification "Review Required", status "Review Required", result "Non-Compliant". New mapping: classification "Unable To Determine", status "Unable To Determine", result "Potential Issue". The specification and the code now state the new mapping. Suite convention S-3 changes nothing here: the two rules with the basis `institution_policy` never give `not_satisfied`.

## TRID authority lists

Kind: error
Status: open

- Text: 1026.19(f)(1)(ii)(A) gives the limit of three business days, (f)(1)(iii) gives the receipt rule and 1026.2(a)(6) defines the business day.
- Code: TRID-CD-REVISED-3DAY and TRID-CD-CORRECTED use these paragraphs and do not cite them. The message of TRID-TOLERANCE cites the parent paragraph 1026.19(e)(3), which the prompt contract does not allow (TRID-F13).
- Specification: TRID-CD-REVISED-3DAY has the new authorities (f)(1)(ii)(A), (f)(1)(iii) and 1026.2(a)(6). TRID-CD-CORRECTED has the new authorities (f)(1)(iii) and 1026.2(a)(6). TRID-TOLERANCE no longer has the authority "12 CFR 1026.19(e)(3)". A later step changes the message to cite "1026.19(e)(3)(i) and (ii)(A)", and exports the catalog `cite` lines again.

## TRID services that were not performed

Kind: unclear
Status: open

- Text: 1026.19(e)(3)(ii)(A) compares the aggregate of charges with the aggregate "disclosed". Comment 19(e)(3)(ii)-5 of Supplement I says that the aggregate of estimated charges must reflect charges for services that are actually performed.
- Code: the baseline of the ten percent group holds the estimate of each charge, also of a service that was not performed (TRID-F02).
- Specification: a later step adds a fact that a service was performed. A service that was not performed leaves the baseline. When the fact is not recorded and the actual amount is 0, the evaluator tests both cases and gives `unable_to_determine` if the outcome changes. Counsel confirms the reading of the comment.
- Update (step `s05-good-faith`): the specification states the sentence "The disclosed total of the ten percent group holds only the estimates of services that were performed" and names the fact `service_performed`. The unrecorded case applies only to a charge with an actual amount of 0. Probe P3 (pest 500 to 0, title 1000 to 1500, `service_performed: false` for pest): the baseline is 1000, the limit is 1100, the excess is 400, and the result is `not_satisfied`. With the fact not recorded the two cases differ, and the result is `unable_to_determine`.

## TRID lender credits

Kind: unclear
Status: open

- Text: comment 19(e)(3)(i)-5 of Supplement I says that an actual total of lender credits that is less than the estimated total is an increased charge to the consumer for good faith.
- Code: the case cannot record a lender credit, because a charge amount has a minimum of 0. A reduced credit is not tested (TRID-F06).
- Specification: a later step adds the totals of lender credits. A shortfall is an excess of the zero tolerance group. When the totals are not recorded, the message says so. Counsel confirms the reading of the comment.
- Update (step `s05-good-faith`): the specification states the comparison of comments 19(e)(3)(i)-5 and -6. The case records `lender_credits` with the disclosed total, the actual total, and optionally a revised total with a reason and the fact `revision_documented`. The totals are positive amounts of credit. A documented revised total replaces the disclosed total. Probe P4 (disclosed 750, actual 500): the shortfall is 250, an excess of the zero tolerance group. When the totals are not recorded, the evaluator gives no lender credit result, and the message says that the lender credits are not tested. The rate lock rule of the revised estimate is in the issue "TRID revised estimate below the original estimate".

## TRID group facts that are not recorded

Kind: gap
Status: open

- Text: 1026.19(e)(3)(i) and (ii) give a limit to each group. The pinned text does not say what to do when the group of a charge is not known.
- Code: the evaluator tests each assignment and reports the larger excess as one number (TRID-F12 (d), probe P6).
- Specification (step `s05-good-faith`): when the group facts are not recorded and the excess differs by group, the result gives the range of the excess. The code step changes the message.

## TRID holiday default for creditor business days

Kind: unclear
Status: open

- Question: when the creditor closed dates are not recorded, does a legal public holiday inside the three creditor business days give `unable_to_determine`, or are the pack holidays closed dates by default (TRID-F03)?
- Decision: `unable_to_determine`. The evaluator computes the deadline both ways and reports the missing fact `creditor_closed_dates` when the outcome changes. The owner decision of 2026-12-10 on the weekday default stays.
- Basis: (1) https://www.ecfr.gov/api/versioner/v1/full/2026-12-01/title-12.xml?part=1026&appendix=Supplement%20I%20to%20Part%201026 - comment 2(a)(6)-1 makes the open day a fact of the creditor. (2) The same URL - comment 2(a)(6)-2 gives the holiday rule only to the listed paragraphs, and 1026.19(e)(1)(iii)(A) is not one of them. Confidence: high.
- Decided by the plan author for the owner on 2026-12-11; counsel must confirm. Counsel confirms that the institution records its closed dates for each file, or adopts a written holiday schedule that the pack can hold as a policy value.
- Update (step `s03-business-days`): TRID-CREDITOR-OPEN-DAYS names `creditor_closed_dates` and states the rule. A holiday of the pack calendar, or the weekday on which it is observed, inside the three-day count makes the evaluator compute the deadline both ways. TRID-LE-3DAY gives `unable_to_determine` when the outcome changes. The code step builds it (probes P1a and P1b).

## TRID conflicting dates and categories

Kind: unclear
Status: open

- Text: the pinned text has no rule for inputs that contradict each other. 12 CFR 1026.19(e)(3)(ii) puts a recording fee in the ten percent group. 12 CFR 1026.19(e)(1)(iii)(A) counts the Loan Estimate from the application (TRID-F17 items 2 and 3).
- Code: a Loan Estimate dated before the application gives `satisfied` for both Loan Estimate rules. A charge with `recording_fee: true` and the category `zero_tolerance` is tested at zero tolerance, with no note.
- Specification: both are conflicting evidence. TRID-LE-3DAY and TRID-LE-7DAY give `unable_to_determine` for a Loan Estimate dated before the application. TRID-TOLERANCE gives `unable_to_determine` for a recording fee with the category `zero_tolerance`. The record reports the conflict as a missing fact. The code step builds it. Counsel confirms that the stricter test must not hide the conflict.

## TRID defaults and limits that the code used

Kind: gap
Status: applied

- Text: the pinned text names no default for a fact that the case does not record (TRID-F14).
- Code: `reverse_mortgage` and `timeshare` absent mean false. The evaluator tests each assignment of unrecorded group facts for at most 12 charges.
- Specification: the section "Compliance result and classification" states both defaults and the limit of 12. Above the limit, the evaluator tests each such charge only in the ten percent group. A result `satisfied` then becomes `unable_to_determine`, and `not_satisfied` stays (the code does this today).

## TRID window date of the rules

Kind: unclear
Status: open

- Question: does the application window keep its start 2015-10-03 with the text issued 2026-10-07, or does it start on the date from which the amendments of 2017 and 2018 were mandatory (TRID-F07)? Does the date keep the mark S (TRID-F17 item 8)?
- Decision: move the start of the window to 2018-10-01. An earlier application gives `unable_to_determine`, and the message names its period. TRID-APPLICATION-WINDOW gets the basis `regulatory` and the mark V, with quotes of the comments 1(d)(5)-1 and 1(d)(5)-2 of Supplement I.
- Basis: (1) https://www.ecfr.gov/api/versioner/v1/full/2026-12-01/title-12.xml?part=1026&appendix=Supplement%20I%20to%20Part%201026 - comment 1(d)(5)-2.i: the 2017 amendments are mandatory for an application received on or after October 1, 2018. (2) The same URL - comment 1(d)(5)-2.i.B: for an earlier application, an act or omission violates part 1026 only if it violates both the present text and the text of 2017-10-09. (3) The same URL - comment 1(d)(5)-1.i: the rule applies to an application received on or after October 3, 2015. (4) https://www.govinfo.gov/content/pkg/FR-2018-05-02/html/2018-09243.htm - 83 FR 19159 has no application date: "The final rule is effective June 1, 2018." Confidence: high.
- Decided by the plan author for the owner on 2026-12-11; counsel must confirm. Counsel confirms that the institution wants no result for an application from 2015-10-03 to 2018-09-30. A result for those files needs the text of 1026.19 as in effect on 2017-10-09, which the pack does not pin.
- Update (step `s04-coverage`): the specification moves the window to 2018-10-01. TRID-APPLICATION-WINDOW has the basis `regulatory` and the mark V, with quotes of the comments 1(d)(5)-1.i and 1(d)(5)-2.i. The text names both periods. The code step changes `thresholds.yaml`, `rules.py`, the catalog and the test `test_pre_trid_applications_are_not_guessed`.

## TRID revised estimate below the original estimate

Kind: unclear
Status: open

- Question: is a documented revised estimate below the original estimate a choice of the creditor ("may use"), or does it always replace the disclosed amount (TRID-F09)?
- Decision: a choice of the creditor. A documented revised amount below the original estimate does not lower the baseline. One exception: after a rate lock (reason `interest_rate_dependent`) the revised points and lender credits replace the original amounts, also when they are lower. For the ten percent group the evaluator compares totals, not single charges. This reading replaces the reading of revision 3 ("A revised amount replaces the disclosed amount"). It reverses no owner decision.
- Basis: (1) https://www.govinfo.gov/content/pkg/FR-2017-08-11/html/2017-15764.htm - 82 FR 37656 at 37682: "the creditor is not required to use the decreased estimate for purposes of determining good faith". (2) https://www.ecfr.gov/api/versioner/v1/full/2026-12-01/title-12.xml?part=1026&appendix=Supplement%20I%20to%20Part%201026 - comment 19(e)(3)(iv)-1: "the creditor may use a revised estimate of a charge instead of the amount originally disclosed". (3) The same URL - comment 19(e)(3)(iv)(D)-1, after a rate lock: "the actual points and lender credits are compared to the revised points and lender credits". (4) https://www.consumerfinance.gov/compliance/compliance-resources/mortgage-resources/tila-respa-integrated-disclosures/tila-respa-integrated-disclosure-faqs/ - CFPB TRID FAQ, lender credits, question 10 (2020-02-26): Regulation Z does not limit the "ability to increase the amount of lender credits disclosed on the Loan Estimate". Confidence: high.
- Decided by the plan author for the owner on 2026-12-11; counsel must confirm. Counsel confirms the two parts that are the more restrictive reading where the texts do not agree: the rate lock exception (the preamble has no exception; the comment says "are compared to the revised") and the comparison of totals in the ten percent group.
- Update (step `s06-revised-estimates`): the specification states the baseline rules. Zero tolerance uses the larger of the disclosed and the revised amount. The reason `interest_rate_dependent` replaces the disclosed amount, also when lower and with or without `revision_documented`; this part is marked "more restrictive". The ten percent group compares the larger of two totals. Lender credits use the smaller of the disclosed total and a documented revised total, and a rate lock total replaces the disclosed total. A lower revised amount with no recorded reason tests both baselines, and a changed outcome gives `unable_to_determine` with the missing fact `revision_reason`. The result names each revised amount that was not used. Probe P15 gives `satisfied`, and `not_satisfied` with excess 100 for `interest_rate_dependent`. A later code step changes `rules.py`, the tests and the messages.

## TRID-SCOPE limits

Kind: gap
Status: deferred

- Text: 1026.2(a)(17) defines a creditor. 1026.2(a)(25) says that, for 1026.19(e) and (f), a security interest does not include an interest that arises solely by operation of law.
- Code: TRID-SCOPE does not decide whether the lender is a creditor or whether the lien arises solely by operation of law (TRID-F05).
- Specification: not decided. The institution decides creditor status and the lien question before it uses the result. Counsel confirms.
- Update (step `s04-coverage`, TRID-F05): the specification now tests the natural-person fact (`consumer_natural_person`) and the partial exemption of 1026.3(h) (`partial_exemption_1026_3h`, optional). The out-of-scope lines name creditor status (1026.2(a)(17)), a lien that arises solely by operation of law (1026.2(a)(25)), the other Regulation Z disclosures of a reverse mortgage or open-end credit, and comment 19(e)(1)(iii)-4. The code step builds the facts. The `trid_case` of the sample loan and the shared fixtures need the natural-person fact, or TRID-SCOPE gives `unable_to_determine`.

## TRID-SCOPE natural person and exemptions of 1026.3

Kind: gap
Status: open

- Text: 1026.2(a)(11) makes a consumer a natural person. Comment 2(a)(11)-3 counts a trust for tax or estate planning as a natural person. 1026.3(a)(1) and (a)(2) exempt credit for a business, commercial or agricultural purpose and credit to other than a natural person. 1026.3(h) is a partial exemption from 1026.19(e) and (f) unless the creditor chooses to provide those disclosures.
- Code: TRID-SCOPE tests four facts. It does not test the borrower type or 1026.3(h) (TRID-F05).
- Specification: TRID-SCOPE tests the fact `consumer_natural_person`. A recorded false gives `does_not_apply`. A fact that is not recorded gives `unable_to_determine`. The optional fact `partial_exemption_1026_3h` gives `does_not_apply` when true. The evaluator does not test the criteria of 1026.3(h): the case records the fact. The message names the fact that is false (TRID-F15 (c)). Counsel confirms that the evaluator must not guess the criteria of 1026.3(h).

## TRID electronic delivery without E-Sign consent

Kind: gap
Status: deferred

- Text: comments 19(e)(1)(iv)-2 and 19(f)(1)(iii)-2 of Supplement I: electronic delivery without E-Sign consent does not satisfy 1026.19(e)(1)(i) or (f)(1)(i) (TRID-F17 item 10).
- Code: `delivery_method: electronic` has no link to the `esign` regime.
- Specification: out of scope for this regime. The cross-regime review (plan `regaudit-auditor`, stage 2, rule `AUD-ESIGN-TRID`) builds the comparison.

## TRID notes of the audit

Kind: unclear
Status: deferred

- Timeshare (TRID-F17 item 1): comment 19(e)(1)(iii)-4 lets the Closing Disclosure take the place of the Loan Estimate for a timeshare that is consummated within three business days of the application. The evaluator gives `unable_to_determine` for a file with no Loan Estimate. Out of scope. Counsel decides.
- Reason (B) of a revised estimate (TRID-F17 item 11): comment 19(e)(3)(iv)(B)-1 speaks of an increase "beyond the applicable tolerance threshold" for reason (B). The pinned 1026.19 has the 10 percent condition only in (e)(3)(iv)(A). The code follows the pinned 1026.19. Counsel confirms.

## TRID-SCOPE classification when the purpose is not recorded

Kind: unclear
Status: applied

- Text: 1026.19(e)(1)(i) and 1026.2(a)(12) make the consumer purpose a condition of coverage.
- Code: the classification is "Review Required", not "TRID Covered". The other rules are decided as for a covered transaction.
- Specification: TRID-SCOPE gives `unable_to_determine`. It does not name the classification. The code uses the more restrictive reading, because "TRID Covered" states a coverage that the facts do not show.

## TRID loan origination pointers

Kind: gap
Status: deferred

- The step names the loan origination IDs AR-03, AR-04, DL-01 and N-08. This repository does not hold the text of those IDs.
- The specification does not have a `los` field, because a guess can give a wrong pointer. A person with that specification can add the IDs.

## Citations in code-written wording with no authority

Kind: unclear
Status: applied

- Decision needed: the owner of the specification must add the authority to the requirement, with a quote from a pinned source, or change the wording.
- Text: the record of the rule holds no authority for the paragraph that the wording cites. This entry makes no claim about the paragraph.
- Code: the code-written wording of `TRID-TOLERANCE` cites 1026.19(e)(3) and (e)(3)(ii).
- Specification: no change.
- Decision (step r04): the requirement has each cited paragraph as an authority with a verified quote.
