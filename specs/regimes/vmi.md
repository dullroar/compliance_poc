---
gist: "Read me when: you change the VMI evaluator, its tests, its response templates or its prompt."
regime: vmi
prefix: VMI
title: Voluntary monitoring information (Regulation B)
revision: 5
---

# Voluntary monitoring information (Regulation B) - regime specification

## Scope

The evaluator reviews the collection of monitoring information for one credit application and one applicant. It decides:

- whether the creditor must request the information;
- whether each item was requested and a declination was noted;
- whether the creditor noted ethnicity, race and sex after a declination;
- whether the applicant got the disclosure;
- whether a claimed substitute monitoring program needs review;
- whether a collection that is not required was permitted;
- whether the creditor made the disclosure that a self-test needs;
- whether marital status used only the permitted terms;
- whether the information stayed out of the credit decision and apart from underwriting.

The facts come from the case. The evaluator does not read documents. A fact that is not recorded is never compliance.

The internal `compliance_mcp.vmi.current.review_inquiry_context` separately checks dated D23 policy evidence for each applicant. It accepts request and refusal status, channel, presence, source identity, lawful-basis review and offered terms. It rejects fields containing monitoring answers. An access log alone is not evidence that an inquiry occurred. A missing co-applicant, unknown channel or disputed permission requires review. This policy-only result does not decide legal coverage or disclose any applicant's protected responses. The D23 policy review runs separately from the legacy evaluation path. D23 begins on 2027-03-03; earlier events do not inherit that policy.

Results of one record:

- A failed VMI-PROHIBITED, VMI-INQUIRY-LIMIT or VMI-SELF-TEST-DISCLOSURE gives the classification "Prohibited Information Request". The creditor collected what it must not collect. The result is Non-Compliant, except where suite convention S-1 applies.
- Another failed regulatory rule gives the classification "VMI Collection Deficiency". The result is Non-Compliant, except where suite convention S-1 applies.
- A record where only VMI-USE or VMI-FIREWALL fails gives the classification "Policy Exception", the status Determined and the result Potential Issue (suite convention S-3). These two rules are institution policy (mark S). A failed regulatory rule in the same record has priority.
- When VMI-COVERAGE is `unable_to_determine` and a rule is `not_satisfied`, the classification and the status of suite convention S-1 have priority: the result is Potential Issue and the status is Unable To Determine.
- Without a `not_satisfied` rule, one `unable_to_determine` or `review_required` rule makes the record a potential issue.
- These rules also apply when collection is not required.
- A claimed substitute program gives the determination status "Review Required" when no rule is `not_satisfied`.
- A permitted collection with no other tested duty gives the result "Not Applicable", not "Compliant". No duty was tested, so the record does not show compliance (VMI-F15).

The pinned sources are 12 CFR 1002.13 and 12 CFR 1002.5 in `compliance_mcp/vmi/pack/sources/`.

The limit of one to four units is in the quoted regulation text. The pack file `thresholds.yaml` repeats it. It is not an institution policy requirement.

## Out of scope

- Whether unlawful discrimination occurred.
- The report of the data under Regulation C (the HMDA evaluator). The pinned sources do not hold 12 CFR part 1003.
- Requests about color, religion and other persons than the applicant (12 CFR 1002.5(b)). The evaluator decides ethnicity, race and sex of the applicant.
- Terms that are neutral as to sex on an application form (12 CFR 1002.5(b)(2)). A review of the form decides this, not one loan file.
- The rule that the applicant is asked but not required to answer (12 CFR 1002.13(b)). It is a property of the form, like the optional title. A review of the form decides it.
- The categories of the form for ethnicity and race (12 CFR 1002.13(a)(1)(i)). Either set is permitted for each application. A review of the form decides it.
- Information requests about a spouse, income from alimony, childbearing and immigration status (12 CFR 1002.5(c), (d)(2), (d)(3) and (e)).
- Funds pricing, loan servicing and the general ledger.
- Duties of the pinned sections that the evaluator does not decide. The issue file `specs/regimes/issues/vmi.md` lists them.

## Requirements

### VMI-COVERAGE

Must the creditor request monitoring information?

The creditor must request it when all of these facts are true: the applicant is a natural person (`applicant_natural_person`), the application is primarily for the purchase or refinancing of a dwelling, the applicant occupies or will occupy the dwelling as a principal residence, the dwelling secures the credit, and the dwelling has one to four units.

A dwelling is a residential structure of one to four units. It includes an individual condominium or cooperative unit and a mobile or other manufactured home.

Comments 13(a)-3 and 13(a)-5 limit the purchase or refinancing:

- An application only for temporary financing to construct a dwelling is not covered. An application for both a temporary construction loan and a permanent mortgage loan that takes effect on completion is covered.
- A credit secured by the principal residence but made primarily for another purpose (for example home improvement or debt consolidation) is not covered. An open-end home equity line is not covered unless it is readily apparent to the creditor, when the application is taken, that the primary purpose of the line is the purchase or refinancing of a principal dwelling. The fact `primarily_purchase_or_refinance` records this purpose.

- `applies`: all of the facts are recorded as true, and the number of units is four or fewer.
- `does_not_apply`: one of the facts is recorded as false, including `applicant_natural_person`, or the dwelling has more than four units.
- `unable_to_determine`: no fact is recorded as false, and one fact or more is not recorded. This includes `applicant_natural_person` not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1002-13-2026-10-07
    cite: "12 CFR 1002.13(a)(1)"
    quote: "A creditor that receives an application for credit primarily for the purchase or refinancing of a dwelling occupied or to be occupied by the applicant as a principal residence, where the extension of credit will be secured by the dwelling, shall request as part of the application the following information regarding the applicant(s):"
  - source: ecfr-12-cfr-1002-13-2026-10-07
    cite: "12 CFR 1002.13(a)(2), dwelling"
    quote: "Dwelling means a residential structure that contains one to four units, whether or not that structure is attached to real property."
  - source: ecfr-12-cfr-1002-13-2026-10-07
    cite: "12 CFR 1002.13(a)(2), included units"
    quote: "The term includes, but is not limited to, an individual condominium or cooperative unit and a mobile or other manufactured home."
  - source: ecfr-12-cfr-1002-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1002, comment 13(a)-1"
    quote: "Section 1002.13 applies only to applications from natural persons."
  - source: ecfr-12-cfr-1002-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1002, comment 13(a)-3"
    quote: "An application for temporary financing to construct a dwelling is not subject to § 1002.13. But an application for both a temporary loan to finance construction of a dwelling and a permanent mortgage loan to take effect upon the completion of construction is subject to § 1002.13."
  - source: ecfr-12-cfr-1002-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1002, comment 13(a)-5"
    quote: "An application for an open-end home equity line of credit is not subject to this section unless it is readily apparent to the creditor when the application is taken that the primary purpose of the line is for the purchase or refinancing of a principal dwelling."
outcomes: [applies, does_not_apply, unable_to_determine]
los: [MI-1]
```

### VMI-REQUEST

Is there a record of the request? This rule applies only when collection is required and the case records no monitoring information.

- `unable_to_determine`: the case has no record of the request.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1002-13-2026-10-07
    cite: "12 CFR 1002.13(a)(1)"
    quote: "A creditor that receives an application for credit primarily for the purchase or refinancing of a dwelling occupied or to be occupied by the applicant as a principal residence, where the extension of credit will be secured by the dwelling, shall request as part of the application the following information regarding the applicant(s):"
outcomes: [unable_to_determine]
```

### VMI-REQUEST-*

Was the item requested, and was a declination noted? There is one rule for each item: ethnicity, race, sex, marital status and age. This rule applies when collection is required and the case has a monitoring record.

- `satisfied`: the item was requested, and the applicant provided it. Or the applicant declined, and the declination is noted on the form.
- `not_satisfied`: the item was not requested, or the applicant declined and the declination is not noted.
- `satisfied` (channel): the item is blank, the channel is `mail` or `online`, and the case records that the form asked for the item. An application through an electronic medium without video is treated as received by mail. The creditor need not make a special request for an item that the applicant left blank on the returned form.
- `unable_to_determine`: the request is not recorded; or neither an answer nor a declination is recorded; or the note of a declination is not recorded; or the case records both an answer and a declination for the item. The channel rule above has priority for a blank item. A blank item in a telephone application, a face-to-face application, a video application (`online_video`) or an application with no recorded channel keeps this outcome.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1002-13-2026-10-07
    cite: "12 CFR 1002.13(a)(1)"
    quote: "A creditor that receives an application for credit primarily for the purchase or refinancing of a dwelling occupied or to be occupied by the applicant as a principal residence, where the extension of credit will be secured by the dwelling, shall request as part of the application the following information regarding the applicant(s):"
  - source: ecfr-12-cfr-1002-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1002, comment 13(b)-3.ii"
    quote: "A creditor that accepts an application by mail need not make a special request for the monitoring information if the applicant has failed to provide it on the application form returned to the creditor."
  - source: ecfr-12-cfr-1002-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1002, comment 13(b)-4.ii"
    quote: "If an applicant applies through an electronic medium without video capability, the creditor treats the application as if it were received by mail."
  - source: ecfr-12-cfr-1002-13-2026-10-07
    cite: "12 CFR 1002.13(a)(1)(i) to (iv)"
    quote: "(i) Ethnicity and race using either: (A) For ethnicity, the aggregate categories Hispanic or Latino and not Hispanic or Latino; and, for race, the aggregate categories American Indian or Alaska Native, Asian, Black or African American, Native Hawaiian or Other Pacific Islander, and White; or (B) The categories and subcategories for the collection of ethnicity and race set forth in appendix B to 12 CFR part 1003. (ii) Sex; (iii) Marital status, using the categories married, unmarried, and separated; and (iv) Age."
  - source: ecfr-12-cfr-1002-13-2026-10-07
    cite: "12 CFR 1002.13(b)"
    quote: "The applicant(s) shall be asked but not required to supply the requested information. If the applicant(s) chooses not to provide the information or any part of it, that fact shall be noted on the form."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### VMI-OBSERVATION-*

After a declination, did the creditor note the item by visual observation or surname? There is one rule for each of ethnicity, race and sex. This rule applies when collection is required, the item was requested and the applicant declined.

- `satisfied`: the item is noted by visual observation or surname.
- `not_satisfied`: the item is not noted, and the application was taken face to face. A video application (channel `online_video`) counts as face to face.
- `review_required`: the item is not noted, and the case records a channel that is not face to face (`telephone`, `mail` or `online`). The text says "to the extent possible". A reviewer judges whether a note by observation or surname was possible.
- `unable_to_determine`: the note is not recorded. Or the item is not noted and the channel is not recorded. The missing fact is `application_channel`, because the record does not show that the application was not face to face.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1002-13-2026-10-07
    cite: "12 CFR 1002.13(b)"
    quote: "The creditor shall then also note on the form, to the extent possible, the ethnicity, race, and sex of the applicant(s) on the basis of visual observation or surname."
  - source: ecfr-12-cfr-1002-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1002, comment 13(b)-4.i"
    quote: "If a creditor takes an application through an electronic medium that allows the creditor to see the applicant, the creditor must treat the application as taken in person."
outcomes: [satisfied, not_satisfied, review_required, unable_to_determine]
```

### VMI-MARITAL-TERMS

Did the marital status question use only the terms married, unmarried and separated? This rule applies when the case records that marital status was requested, and one of these is true: collection is required; the case records that the application is not for individual unsecured credit; or the application is individual unsecured credit and the case records `community_property` as true. An answer from the applicant is not necessary for this rule.

The text states the three terms for other credit only. For individual unsecured credit under the community property exception, the rule uses the same terms. This is the more restrictive reading, and it is the reading of ECOA-MARITAL-INQUIRY. The definition of marital status in 12 CFR 1002.2(u) names the same three states.

When `community_property` is false or not recorded for individual unsecured credit, this rule does not run. VMI-PROHIBITED gives the result (`not_satisfied` or `unable_to_determine`), so the record is never a pass.

- `satisfied`: the case records that only the permitted terms were used.
- `not_satisfied`: the case records that other terms were used.
- `unable_to_determine`: the terms are not recorded.

A form may explain that the category unmarried includes single, divorced and widowed persons. That explanation does not make the terms invalid. A case with the explanation and the three terms is `satisfied`.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1002-13-2026-10-07
    cite: "12 CFR 1002.13(a)(1)(iii)"
    quote: "Marital status, using the categories married, unmarried, and separated; and"
  - source: ecfr-12-cfr-1002-5-2026-10-07
    cite: "12 CFR 1002.5(d)(1), terms"
    quote: "If an application is for other than individual unsecured credit, a creditor may inquire about the applicant's marital status, but shall use only the terms married, unmarried, and separated."
  - source: ecfr-12-cfr-1002-5-2026-10-07
    cite: "12 CFR 1002.5(d)(1), unmarried"
    quote: "A creditor may explain that the category unmarried includes single, divorced, and widowed persons."
  - source: ecfr-12-cfr-1002-2-2026-12-10
    cite: "12 CFR 1002.2(u)"
    quote: "Marital status means the state of being unmarried, married, or separated, as defined by applicable state law."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### VMI-DISCLOSURE

Was the applicant told why the information is requested? The creditor must say that the Federal Government requests it to monitor compliance with the statutes against discrimination. The creditor must also say that, after a declination, it must note ethnicity, race and sex by visual observation or surname. This rule applies when collection is required and the case has a monitoring record.

- `satisfied`: the case records that the disclosure was given.
- `not_satisfied`: the case records that it was not given.
- `unable_to_determine`: the disclosure is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1002-13-2026-10-07
    cite: "12 CFR 1002.13(c)"
    quote: "The creditor shall inform the applicant(s) that the information regarding ethnicity, race, sex, marital status, and age is being requested by the Federal Government for the purpose of monitoring compliance with Federal statutes that prohibit creditors from discriminating against applicants on those bases. The creditor shall also inform the applicant(s) that if the applicant(s) chooses not to provide the information, the creditor is required to note the ethnicity, race and sex on the basis of visual observation or surname."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### VMI-SUBSTITUTE

Is a substitute monitoring program claimed? This rule applies when collection is required and the case claims a substitute program. It replaces the rules for the request, the declination, the observation and the disclosure. It does not replace the institution policy rules.

- `review_required`: a program is claimed. A reviewer confirms that an agency with enforcement authority under section 704 of the Act requires it.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1002-13-2026-10-07
    cite: "12 CFR 1002.13(d)"
    quote: "A monitoring program required by an agency charged with administrative enforcement under section 704 of the Act may be substituted for the requirements contained in paragraphs (a), (b), and (c) of this section."
outcomes: [review_required]
```

### VMI-REQUEST-EXCEPTION

Does the case claim an exception to the duty to request? This rule applies when collection is required and the case claims that the application is a refinancing by the same creditor (`same_creditor_refinancing`) or that it came through an unaffiliated loan-shopping service (`loan_shopping_service`). It replaces the rules for the request, the declination, the observation and the disclosure. It does not replace the institution policy rules.

- `review_required`: one claim or both are recorded as true. A reviewer confirms that the earlier transaction of the same creditor held the monitoring information, or that the loan-shopping service is unaffiliated.
- No outcome: neither claim is recorded as true. The other rules apply.

A claim that is false or not recorded does not change the other rules.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1002-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1002, comment 13(a)-6"
    quote: "A creditor that receives an application to refinance an existing extension of credit made by that creditor for the purchase of the applicant's dwelling may request the monitoring information again but is not required to do so if it was obtained in the earlier transaction."
  - source: ecfr-12-cfr-1002-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1002, comment 13(b)-5"
    quote: "When a creditor receives an application through an unaffiliated loan-shopping service, it does not have to request the monitoring information for purposes of the ECOA or subpart A of this Regulation B."
outcomes: [review_required]
```

### VMI-WRITTEN-APPLICATION

Did the creditor take a written application? This rule applies when collection is required. The creditor may record on paper or by computer the information that the applicant gives orally.

- `satisfied`: the case records `written_application` as true.
- `not_satisfied`: the case records `written_application` as false.
- `unable_to_determine`: `written_application` is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1002-4-2026-12-10
    cite: "12 CFR 1002.4(c)"
    quote: "A creditor shall take written applications for the dwelling-related types of credit covered by § 1002.13(a)."
  - source: ecfr-12-cfr-1002-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1002, comment 13(b)-2"
    quote: "A creditor can satisfy this requirement by recording on paper or by means of computer the information that the applicant provides orally and that the creditor normally considers in a credit decision."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### VMI-CO-APPLICANT

Does the case hold the items of the first co-applicant? This rule applies when collection is required and the case records `co_applicant_present` as true. The creditor may, but need not, collect from a second or additional co-applicant. So the first co-applicant is in the duty.

- `unable_to_determine`: `co_applicant_present` is true, and the case does not yet hold the items of the first co-applicant. The missing fact is the monitoring record of the co-applicant.
- No outcome: `co_applicant_present` is false or not recorded as true, or the case holds the items of the co-applicant and the rules above decide them.

A record of one applicant does not show compliance for a joint application.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1002-13-2026-10-07
    cite: "12 CFR 1002.13(b)"
    quote: "If there is more than one co-applicant, a creditor is permitted, but is not required, to collect the information set forth in paragraph (a) of this section from a second or additional co-applicant."
  - source: ecfr-12-cfr-1002-13-2026-10-07
    cite: "12 CFR 1002.13(a)(1)"
    quote: "A creditor that receives an application for credit primarily for the purchase or refinancing of a dwelling occupied or to be occupied by the applicant as a principal residence, where the extension of credit will be secured by the dwelling, shall request as part of the application the following information regarding the applicant(s):"
outcomes: [unable_to_determine]
```

### VMI-PERMITTED

Is the collection permitted although 12 CFR 1002.13 does not require it? This rule applies when collection is not required and the case records that the loan is reportable under Regulation C.

- `applies`: the loan is reportable. A creditor may obtain information that a regulation requires. The evaluator takes the reportability as a fact and does not decide it.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1002-5-2026-10-07
    cite: "12 CFR 1002.5(a)(2)"
    quote: "In addition, a creditor may obtain information required by a regulation, order, or agreement issued by, or entered into with, a court or an enforcement agency (including the Attorney General of the United States or a similar state official) to monitor or enforce compliance with the Act, this part, or other Federal or state statutes or regulations."
outcomes: [applies]
```

### VMI-PROHIBITED

Did the creditor request marital status where it must not? This rule applies when collection is not required, the case records that marital status was requested, and the application is individual unsecured credit or the case does not record whether it is. A dwelling that secures the credit shows that the credit is not unsecured. When the case also records that the application is for individual unsecured credit, the two facts contradict each other, and the recorded fact `individual_unsecured` has priority. This is the more restrictive reading. The dwelling answers the question only when that fact is not recorded. The contradiction does not send the case to a reviewer.

- `not_satisfied`: the application is individual unsecured credit, and the case records `community_property` as false.
- `unable_to_determine`: the case does not record whether the application is individual unsecured credit. Or the application is individual unsecured credit and the case does not record `community_property`. The missing fact is `community_property`. An unrecorded fact is not a violation, because the exception is part of the rule.
- No outcome: the application is individual unsecured credit and the case records `community_property` as true. The creditor may ask, and VMI-MARITAL-TERMS tests the terms.

Probe P1: individual unsecured credit, marital status requested, `community_property` false. VMI-PROHIBITED is `not_satisfied`.

Probe P1b: the same case with `community_property` true. VMI-PROHIBITED gives no outcome.

Probe P1c: the same case with `community_property` not recorded. VMI-PROHIBITED is `unable_to_determine` and the missing fact is `community_property`.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1002-5-2026-10-07
    cite: "12 CFR 1002.5(d)(1)"
    quote: "If an applicant applies for individual unsecured credit, a creditor shall not inquire about the applicant's marital status unless the applicant resides in a community property state or is relying on property located in such a state as a basis for repayment of the credit requested."
outcomes: [not_satisfied, unable_to_determine]
```

### VMI-INQUIRY-LIMIT

Did the creditor request ethnicity, race or sex without a permission? This rule applies when collection is not required, the case records that one of these items was requested, and VMI-PERMITTED does not apply. The evaluator reads ethnicity as part of national origin.

A request for a title (Ms., Miss, Mr. or Mrs.) is not a request that this rule tests. The text permits it when the application form says that it is optional. That is a property of the form, which the institution reviews one time for all applications, and not a fact of one loan file.

The other permissions are: a self-test, a special purpose credit program, a requirement of a court or an enforcement agency, and a collection that 12 CFR 1002.5(a)(4) permits.

- `not_satisfied`: the case records that the loan is not reportable under Regulation C, and it records no other permission.
- `review_required`: the case records one of the other permissions. A reviewer confirms the conditions of that permission:
  - Self-test (12 CFR 1002.5(b)(1)): the inquiry is for a self-test that meets 12 CFR 1002.15, and the creditor gave the four statements of 12 CFR 1002.5(b)(1)(i) to (iv) when it requested the information. For the self-test, the reviewer confirms 12 CFR 1002.15(b)(1): the program, practice or study is designed and used specifically to determine the extent or effectiveness of the creditor's compliance with the Act or part 1002, and it creates data that the loan and application files cannot give.
  - Special purpose credit program (12 CFR 1002.5(a)(3)): the information serves to determine eligibility for a program under 12 CFR 1002.8(b), (c) and (d).
  - Court or agency requirement (12 CFR 1002.5(a)(2)): a regulation, order or agreement of a court or an enforcement agency requires the information.
  - Other permissible collection (12 CFR 1002.5(a)(4)): the facts of the creditor meet the conditions of the paragraph. The issue "VMI-PERMITTED excluded transactions" is deferred.
- `unable_to_determine`: the case does not record whether the loan is reportable, and it records no other permission.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1002-5-2026-10-07
    cite: "12 CFR 1002.5(b)"
    quote: "A creditor shall not inquire about the race, color, religion, national origin, or sex of an applicant or any other person in connection with a credit transaction, except as provided in paragraphs (b)(1) and (b)(2) of this section."
  - source: ecfr-12-cfr-1002-5-2026-10-07
    cite: "12 CFR 1002.5(a)(2)"
    quote: "In addition, a creditor may obtain information required by a regulation, order, or agreement issued by, or entered into with, a court or an enforcement agency (including the Attorney General of the United States or a similar state official) to monitor or enforce compliance with the Act, this part, or other Federal or state statutes or regulations."
  - source: ecfr-12-cfr-1002-5-2026-10-07
    cite: "12 CFR 1002.5(b)(1)"
    quote: "A creditor may inquire about the race, color, religion, national origin, or sex of an applicant or any other person in connection with a credit transaction for the purpose of conducting a self-test that meets the requirements of § 1002.15."
  - source: ecfr-12-cfr-1002-5-2026-10-07
    cite: "12 CFR 1002.5(a)(3)"
    quote: "A creditor may obtain information that is otherwise restricted to determine eligibility for a special purpose credit program, as provided in § 1002.8(b), (c), and (d)."
  - source: ecfr-12-cfr-1002-5-2026-10-07
    cite: "12 CFR 1002.5(a)(4)"
    quote: "Notwithstanding paragraph (b) of this section, a creditor may collect information under the following circumstances provided that the creditor collects the information in compliance with § 1002.107(a)(18) and (19) and accompanying commentary, or appendix B to 12 CFR part 1003, as applicable:"
  - source: ecfr-12-cfr-1002-15-2026-12-10
    cite: "12 CFR 1002.15(b)(1)"
    quote: "A self-test is any program, practice, or study that: (i) Is designed and used specifically to determine the extent or effectiveness of a creditor's compliance with the Act or this part; and (ii) Creates data or factual information that is not available and cannot be derived from loan or application files or other records related to credit transactions."
  - source: ecfr-12-cfr-1002-5-2026-10-07
    cite: "12 CFR 1002.5(a)(1)"
    quote: "Except as provided in paragraphs (b) through (d) of this section, a creditor may request any information in connection with a credit transaction."
outcomes: [not_satisfied, review_required, unable_to_determine]
```

### VMI-SELF-TEST-DISCLOSURE

Did the creditor make the disclosure that a self-test needs? This rule applies when VMI-INQUIRY-LIMIT applies and the case records `inquiry_permissions.self_test` as true. The creditor must make the four statements of 12 CFR 1002.5(b)(1)(i) to (iv) orally or in writing, at the time it requests the information. VMI-INQUIRY-LIMIT still gives `review_required` for the claimed self-test.

- `satisfied`: the case records `inquiry_permissions.self_test_disclosure_given` as true.
- `not_satisfied`: the case records `inquiry_permissions.self_test_disclosure_given` as false.
- `unable_to_determine`: `inquiry_permissions.self_test_disclosure_given` is not recorded. The missing fact is `inquiry_permissions.self_test_disclosure_given`.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1002-5-2026-10-07
    cite: "12 CFR 1002.5(b)(1)"
    quote: "A creditor that makes such an inquiry shall disclose orally or in writing, at the time the information is requested, that: (i) The applicant will not be required to provide the information; (ii) The creditor is requesting the information to monitor its compliance with the Federal Equal Credit Opportunity Act; (iii) Federal law prohibits the creditor from discriminating on the basis of this information, or on the basis of an applicant's decision not to furnish the information; and (iv) If applicable, certain information will be collected based on visual observation or surname if not provided by the applicant or other person."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### VMI-USE

Did the monitoring information stay out of the credit decision? This rule is institution policy of the demonstration. It applies when collection is required, when collection is permitted, or when the case records that an item was requested.

- `satisfied`: the case records that the information was not used in underwriting.
- `not_satisfied`: the case records that it was used.
- `unable_to_determine`: the use is not recorded.

```yaml
basis: institution_policy
mark: S
authority:
  - source: pack-vmi-thresholds
    cite: "VMI pack policy: non-use of monitoring information"
    quote: "Firewall and non-use controls are institution policy."
outcomes: [satisfied, not_satisfied, unable_to_determine]
los: [MI-2]
```

### VMI-FIREWALL

Is the monitoring information kept apart from underwriting? This rule is institution policy of the demonstration. The three controls are: restricted access for underwriting, no access for decision makers, and a log of access. It applies in the same cases as VMI-USE.

- `satisfied`: the case records all three controls as in place.
- `not_satisfied`: the case records that one control or more is not in place.
- `unable_to_determine`: no control is recorded as not in place, and one control or more is not recorded.

```yaml
basis: institution_policy
mark: S
authority:
  - source: pack-vmi-thresholds
    cite: "VMI pack policy: firewall for monitoring information"
    quote: "Firewall and non-use controls are institution policy."
outcomes: [satisfied, not_satisfied, unable_to_determine]
los: [MI-2]
```
