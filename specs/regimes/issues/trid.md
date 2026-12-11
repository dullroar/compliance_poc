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
- Specification: the same as the code. A person must confirm the reading.

## TRID revised Loan Estimates

Kind: gap
Status: deferred

- Text: a creditor that uses a revised estimate must provide a revised disclosure within three business days ((e)(4)(i)), must not provide a revised Loan Estimate on or after the date of the Closing Disclosure, and the consumer must receive it four business days before consummation ((e)(4)(ii)).
- Code: not decided. The scope note of `regime.yaml` says so.
- Specification: out of scope. A documented revision resets the baseline without a test of its timing. This reading is less restrictive than the text. A reviewer must test the timing.

## TRID reasons for a revised estimate

Kind: gap
Status: deferred

- Text: (e)(3)(iv)(B) to (F) have conditions. For example, (D) applies only to points, lender credits and rate-dependent terms, and (F) needs a statement on the first Loan Estimate and more than 60 days to settlement.
- Code: the evaluator takes the reason of the case and does not test these conditions.
- Specification: the same as the code. The case records the reason as a fact.

## TRID charges of (e)(3)(iii)

Kind: gap
Status: deferred

- Text: these charges are in good faith only if they are consistent with the best information reasonably available, and some also must be bona fide.
- Code: the evaluator does not test the category `no_tolerance_bona_fide`.
- Specification: not tested. The case records the category as a fact.

## TRID other duties

Kind: gap
Status: deferred

- Text: 1026.19(e)(1)(ii) and (vi), (e)(2), (f)(2)(i) (inspection before consummation), (f)(2)(iii) and (iv), (f)(3), (f)(4), (f)(5) and (g) have more duties.
- Code: not decided.
- Specification: out of scope.

## TRID text that is not pinned

Kind: gap
Status: deferred

- Text: 1026.2(a)(6) points to 5 U.S.C. 6103(a) for the holidays and names some of them. 1026.19(f)(2)(ii)(A) points to 12 CFR 1026.22 for an inaccurate APR. Neither text is pinned. The official commentary is not pinned.
- Code: the pack calendar lists the holidays, including Juneteenth from 2021, and does not move a Saturday holiday. The case records an inaccurate APR as a fact.
- Specification: the calendar is a policy value (TRID-HOLIDAY-CALENDAR). The APR fact comes from the case. A reviewer must confirm both.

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
