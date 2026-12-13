---
gist: "Read me when: you review the gaps and open questions of the borrower eligibility regime."
---

# ELIG regime specification issues

An entry with the status `open` is a change that a later step must make. An entry with the status `deferred` is a duty or a question that this plan does not add to the evaluator.

## Other financing institutions

Kind: gap
Status: deferred

- Text: 12 CFR 613.3000(b) names "Farm Credit institutions that operate under titles I or II of the Act". The pinned files say nothing about loans that an other financing institution makes and discounts with a System institution.
- Code: follows the specification.
- Specification: ELIG-COVERAGE is `unable_to_determine` and the other rules run. Open question: which pinned text applies these eligibility rules to such a loan?
Decision (orchestrator, owner direction 2026-12-10): loans of other financing institutions stay outside the claim of this regime until their rules are pinned. ELIG-COVERAGE stays `unable_to_determine`, and the other rules run for information.

## Similar-entity participations and title III

Kind: gap
Status: deferred

- Text: subparts B and C of part 613 are not pinned. The plan puts them out of scope.
- Code: follows the specification.
- Specification: a similar-entity participation gives `unable_to_determine` for ELIG-COVERAGE and no other rule. The evaluator does not claim an exemption that it cannot quote. A title III loan is `does_not_apply`, because the quoted text covers titles I and II.
Update (plan regaudit-elig, step s01-issues): the pack now pins 12 CFR 614.4050 and 12 CFR 619.9020. Subparts B and C stay out of scope. See the entry "ELIG-COVERAGE and a similar-entity participation under title III" for the decision on title III.

## Meaning of agricultural and aquatic terms

Kind: gap
Status: deferred

- Text: the pinned files do not define agricultural products, agricultural purpose, aquatic products or "regularly produces". Agricultural land is defined in 12 CFR 619.9025, which the pack now pins (`12-cfr-619-9025.xml`).
- Code: follows the specification.
- Specification: the case records these as facts. The evaluator does not decide them. Step s02-coverage quotes the definition of agricultural land (12 CFR 619.9025) as an authority of ELIG-FARMER, and the lender terms of part 619 (619.9020, 619.9060, 619.9140) for ELIG-COVERAGE.
Answered: agricultural land. The definition names land "devoted to or available for the production of crops and other products such as but not limited to fruits and timber or for the raising of livestock". The case still records the fact `owns_agricultural_land`; the lender decides which land counts, and the schema description and the catalog follow in later steps.
Still open: agricultural products, agricultural purpose, aquatic products and "regularly produces". No pinned text defines them. The case records them as facts.

## ELIG-TOTAL-AGRICULTURAL and the measure of "primarily"

Kind: unclear
Status: deferred

- Text: 12 CFR 613.3005 says "primarily an agricultural loan" and gives no measure. It also does not say if "total credit" is this loan or all credit of the borrower.
- Code: follows the specification.
- Specification: the case records the finding of the lender. A reviewer confirms how the lender makes it.

## ELIG-NONFARM-PURPOSE and the preferred part-time farmer

Kind: contradiction
Status: open

- Text: 12 CFR 613.3005 finances "agricultural needs only" for an applicant whose business is essentially other than farming. It also gives a part-time farmer who supplements off-farm income credit for family needs "in the preferred position". One applicant can be both.
- Code: follows the specification.
- Specification: the more restrictive reading. The preferred position does not permit a need that is not agricultural when the business of the applicant is essentially other than farming. A reviewer confirms this.
Decision (question 4; plan author for the owner, 2026-12-11; counsel must confirm): the preferred position of a part-time farmer covers only mortgages, other agricultural purposes and family needs. A new fact `other_credit_kinds` records the kinds (`mortgage`, `family_needs`, `other`). The preferred position satisfies ELIG-TOTAL-AGRICULTURAL only when each kind is a mortgage or family needs. ELIG-NONFARM-PURPOSE gives `review_required` for a preferred part-time farmer whose business is essentially other than farming. `review_required` replaces the earlier reading `not_satisfied`. This reverses no owner decision of 2026-12-10: that decision chose the more restrictive reading, and a review is more restrictive than a pass.
Basis:
1. https://www.govinfo.gov/content/pkg/FR-1997-01-30/html/97-2058.htm - final rule 62 FR 4429 at 4442, text of 613.3005: "shall have availability of credit for mortgages, other agricultural purposes, and family needs in the preferred position along with full-time farmers"
2. https://www.govinfo.gov/content/pkg/FR-1997-01-30/html/97-2058.htm - the same rule at 4437: 613.3005 is the section "which defines the scope of lending according to the degree of involvement in agriculture"
3. https://media.cadc.uscourts.gov/opinions/docs/1999/01/98-5020a.txt - Independent Bankers Association of America v. Farm Credit Administration, 164 F.3d 661 (D.C. Cir. 1999): the regulations "retain a prior limitation that restricts credit to farmers"
Confidence: medium.
Open for counsel: FCA Examination Bulletin FCA 2006-2 (other credit needs of farmers). The plan author did not fetch it. Counsel reads it and confirms `review_required` for this case.
Specification (step s04-financed-purpose): ELIG-TOTAL-AGRICULTURAL and ELIG-NONFARM-PURPOSE state this decision. The preferred position satisfies ELIG-TOTAL-AGRICULTURAL only when each recorded kind is `mortgage` or `family_needs`. Kinds that are not recorded give `unable_to_determine`, never a pass. ELIG-NONFARM-PURPOSE gives `review_required` for such kinds, `not_satisfied` when a kind is `other`, and `unable_to_determine` when the kinds are not recorded. The code follows in step e04-other-credit.
Later steps: s04-financed-purpose and e04-other-credit build this decision.

## Conservative and restricted credit

Kind: gap
Status: deferred

- Text: 12 CFR 613.3005 asks for full credit to full-time farmers, "conservative credit" to others and "more restricted credit" for other requirements, and credit "to the extent of creditworthiness".
- Code: follows the specification.
- Specification: no requirement on the amount of credit. The pinned files give no number, and creditworthiness is underwriting.

## ELIG-PERSON-STATUS for service businesses and rural homeowners

Kind: unclear
Status: applied

- Text: the definition of "Person" in 12 CFR 613.3000(a)(3) applies to the subpart. 12 CFR 613.3020(a) and 613.3030 say "individual", not "person".
- Code: follows the specification.
- Specification: the status rule applies only to the bases `farmer`, `aquatic` and `processing_marketing`. Open question: must a service borrower or a rural homeowner also be a citizen or a lawfully admitted foreign national?
Decision (orchestrator, owner direction 2026-12-10): no. Sections 613.3020(a) and 613.3030 say "individual", so the status condition of the definition of a person is not applied to these two categories.

## ELIG-PM-ELIGIBILITY and the word "or" after path 4

Kind: unclear
Status: applied

- Text: 12 CFR 613.3010(a)(1)-(3) end with "or". Paragraph (a)(4) ends with a period.
- Code: follows the specification.
- Specification: the five paths are alternatives. A borrower must meet one.
Decision (closed by the audit of 2026-12-11, part "Known issues review"; counsel must confirm): the five paths are alternatives. Each of paragraphs (a)(1) to (a)(5) starts with "Is". Paragraphs (a)(2) to (a)(5) each say "not eligible under paragraph (a)(1)", so the five cannot be joint conditions. No change to the specification or the code.

## Portfolio limits

Kind: gap
Status: deferred

- Text: processing and marketing loans to borrowers who supply less than 20 percent of the throughput, and rural home loans, have limits of 15 percent of outstanding loans (12 CFR 613.3010(b), 613.3030(d)).
- Code: follows the specification.
- Specification: no requirement. These are limits on the totals of institutions. One loan file does not show them.

## Reports and policies of the institution

Kind: gap
Status: deferred

- Text: the institution reports processing and marketing loans (12 CFR 613.3010(c)), and its board adopts a policy with procedures, also to encourage loans on path 4 and for portfolio limits and reports (12 CFR 613.3010(d)(2), (4), (5)).
- Code: follows the specification.
- Specification: no requirement. These are duties of the institution. The file duties of paragraphs (d)(1) and (d)(3) are requirements.

## Section 1.7(a) and section 8.0 of the Act are not pinned

Kind: gap
Status: deferred

- Text: 12 CFR 613.3020(c) names section 1.7(a) of the Act. 12 CFR 613.3030(a)(4)(i) names section 8.0.
- Code: follows the specification.
- Specification: the case records whether the lender operates under section 1.7(a). A home that relies on section 8.0 gives `review_required`.

## ELIG-RURAL-PRICE above the 75th percentile

Kind: unclear
Status: applied

- Text: a value at or below the 75th percentile is deemed moderately priced. 12 CFR 613.3030(a)(4)(ii) does not say if a higher value can be "otherwise determined" to be moderately priced.
- Code: follows the specification.
- Specification: a higher value with a recorded determination and good data is `review_required`, never `satisfied`.
Decision (question 9; plan author for the owner, 2026-12-11; counsel must confirm): yes, a lender can determine that a home above the 75th percentile is moderately priced, with documentation. ELIG-RURAL-PRICE keeps `review_required` when the lender records its determination and data from a credible, independent and recognized source, because a reviewer judges if the documentation justifies it. The question of this entry is answered. A determination that is not recorded gives `unable_to_determine`, and `not_satisfied` needs a determination that is recorded as false (audit finding ELIG-F05; step s05-rural-home builds it).
Basis:
1. https://www.govinfo.gov/content/pkg/FR-1997-01-30/html/97-2058.htm - final rule 62 FR 4429 at 4439: lenders finance rural "housing that exceeds the 75th percentile of housing values in a rural area only if they determine that the housing in question is moderately priced"
2. https://www.govinfo.gov/content/pkg/FR-1997-01-30/html/97-2058.htm - the same preamble at 4439: "The FCA expects System institutions to fully document information that justifies a decision to finance homes as moderately priced that exceed the 75th percentile"
Confidence: high.
Open for counsel: the FCA informational memorandum on moderately priced rural housing. The plan author did not fetch it. Counsel confirms that a documented determination stays a matter for review.
Specification (step s05-rural-home): above the 75th percentile, ELIG-RURAL-PRICE gives `review_required` when `lender_determined_moderately_priced` is recorded as true, `not_satisfied` when it is recorded as false, and `unable_to_determine` when it is not recorded. The specification cites 62 FR 4429 at 4439 as a second authority. The old reading gave `not_satisfied` for a determination that is not recorded.
Later steps: e06-rural-home builds the evaluator and its tests; c01-catalog adds the catalog field.

## ELIG-RURAL-ONE-HOME and a refinance

Kind: unclear
Status: applied

- Text: "No borrower shall have a loan from the Farm Credit System on more than one rural home at any one time."
- Code: follows the specification.
- Specification: the case records the number of homes after this loan. A second loan on the same home counts as one home.
Decision (closed by the audit of 2026-12-11, part "Known issues review"; counsel must confirm): the text counts homes ("on more than one rural home"), not loans. Two loans on one home are one home. No change to the specification or the code.

## ELIG-COVERAGE and a similar-entity participation under title III

Kind: unclear
Status: open

- Text: subparts B and C of part 613 are not pinned.
- Code: a recorded similar-entity participation gives `unable_to_determine` and no other rule, also when the title is III or the lender is a bank for cooperatives.
- Specification: it says `does_not_apply` for title III and `unable_to_determine` for a similar-entity participation. It does not say which one wins. The code uses the more restrictive reading.
Decision (question 3; plan author for the owner, 2026-12-11; counsel must confirm): a recorded title III does not remove the regime for an association or a Farm Credit Bank. Title III gives `does_not_apply` only for a bank for cooperatives or an agricultural credit bank. An association or a Farm Credit Bank does not make a loan under title III: the record is wrong, or the loan is a participation in a loan of another institution. The outcome is `unable_to_determine`, the message names the two causes, and the other rules run. A similar-entity participation wins over title III: it gives `unable_to_determine` and no other rule (the more restrictive reading, as the code does today). An unrecorded `similar_entity_participation` is `unable_to_determine`. This reverses no owner decision of 2026-12-10.
Basis:
1. https://www.law.cornell.edu/cfr/text/12/613.3100 - 12 CFR 613.3100(b), in subpart B (title III), names two kinds of lender only: "A bank for cooperatives or an agricultural credit bank may lend to a cooperative that satisfies the following requirements"
2. https://www.ecfr.gov/api/versioner/v1/full/2026-12-09/title-12.xml?part=614&section=614.4050 - 12 CFR 614.4050(b)(1) and (b)(2): an agricultural credit association participates in "loans of the type it is authorized to make under titles I and II of the Act", and in other loans when the "requirements of the originating institution are met"
3. https://www.ecfr.gov/api/versioner/v1/full/2026-12-09/title-12.xml?part=619&section=619.9020 - 12 CFR 619.9020: "Agricultural credit banks are those banks created by the merger of a Farm Credit Bank and a bank for cooperatives"
Confidence: high.
Open for counsel: a participation of an association in a title III loan stays outside this regime, because subpart B of part 613 and the rules of the originating bank decide its eligibility. Subpart B is not pinned; the source of basis 1 is not a pinned file.
Specification (step s02-coverage, revision 3): ELIG-COVERAGE states this decision. It adds 12 CFR 614.4050(b)(2) as an authority and an "Out of scope" line: a participation of an association in a title III loan follows the eligibility rules of the originating institution. It also says why the 613.3005 quote is there. Title III with no recorded `lender_kind` is `unable_to_determine`, because the lender is not known. The lender kind `not_farm_credit` stays `does_not_apply`.
Later steps: e01-coverage builds this decision in code.

## ELIG-PM-DOCUMENTATION and ELIG-PM-INTENT when path 1 is recorded and not shown

Kind: unclear
Status: applied

- Text: the duties of 12 CFR 613.3010(d)(1) are for legal entities.
- Code: when the lender relies on path 1, the rules give `does_not_apply` only when the facts meet path 1. In all other cases they give `unable_to_determine`.
- Specification: `does_not_apply` when "the borrower is eligible under path 1". It does not say what a recorded path 1 gives when the facts do not meet it.
Decision (question 2; plan author for the owner, 2026-12-11; counsel must confirm): ELIG-PM-DOCUMENTATION and ELIG-PM-INTENT apply to each legal entity with a loan under 12 CFR 613.3010, also on path 1. They give `does_not_apply` only for an individual, and `unable_to_determine` when `borrower_type` is not recorded. The rules no longer read the path, so a recorded path 1 that the facts do not show is no longer a case. The specification reads "the time a loan is made" as the time before the lender disburses money to a borrower with a legal obligation to repay; the closing date records it (see the entry "A loan that did not close"). This reverses no owner decision of 2026-12-10.
Basis:
1. https://www.govinfo.gov/content/pkg/FR-2008-05-28/html/E8-11742.htm - final rule 73 FR 30460 at 30474, preamble: paragraph (d) has no limit by path: "each System institution making processing and marketing loans to legal entities under authority of this section to adopt a policy"
2. https://www.govinfo.gov/content/pkg/FR-2008-05-28/html/E8-11742.htm - the same preamble at 30474: "Section 613.3010(d)(1)(ii) further requires each institution to document each borrowing entity's plan and intent for maintaining the eligibility conditions throughout the term of the loan."
3. https://www.govinfo.gov/content/pkg/FR-2008-05-28/html/E8-11742.htm - the same preamble at 30461 shows that a legal entity can be on path 1: paragraph (a)(2) "only applies to a legal entity that does not qualify for financing under paragraph (a)(1) as a bona fide farmer"
4. https://www.govinfo.gov/content/pkg/FR-2008-05-28/html/E8-11742.htm - the same preamble at 30474, on the time: "at or before the time the loan is 'made,' (i.e., before money is disbursed to a borrower with a legal obligation to repay)"
Confidence: medium.
Open for counsel: the duty of 613.3010(d)(1) reaches a legal entity that is itself a bona fide farmer on path 1. No fetched text names path 1.
Specification (step s03-pm-file-duties): ELIG-PM-DOCUMENTATION and ELIG-PM-INTENT state this decision. Path 1 is no longer a case of these two rules, so this entry is applied in the specification. The code follows in step e03-pm-file-duties.
Later steps: s03-pm-file-duties and e03-pm-file-duties build this decision.

## The lead-in of 613.3010(d) and conflicting facts of path 4

Kind: unclear
Status: open

- Text: 12 CFR 613.3010(d) says that the board "must adopt a policy that addresses eligibility requirements for such entities and ensures that the institution, at a minimum, develops and implements" procedures. Paragraph (d)(3) says the procedures "require consideration of all relevant facts and circumstances, which include the extent to which" three factors.
- Code: the three file rules check one recorded fact each (audit findings ELIG-F13 and ELIG-F21).
- Specification (step s03-pm-file-duties): the text does not say that the institution must document. It says that the board must adopt a policy that makes the institution develop and implement procedures to document. The three file rules check the file for the record that the procedures of the institution produce, so the lead-in of (d) is an authority of each. The three factors of (d)(3) are examples of "all relevant facts and circumstances", not a closed list. A rule that reads only the three factors cannot show that the consideration was complete; ELIG-PM-INTEGRATION stays `satisfied` on the three factors, and a reviewer judges other facts. Conflicting facts of path 4 (audit probe B5: `eligible_owner_regular_throughput_percent` is 20 and `eligible_owners_regularly_produce_throughput` is false) give `unable_to_determine` for ELIG-PM-ELIGIBILITY, because the recorded facts disagree. This is the more restrictive reading. Counsel confirms it.
- Part F21 item 2 (section 1.7(a) is in title I): the pinned text does not say which title; it stays open and no step of this plan changes it.
Later steps: e03-pm-file-duties and e07-remaining-tests build this decision in code and tests.

## A need that is not agricultural and credit for other requirements

Kind: unclear
Status: open

- Text: 12 CFR 613.3005 says "credit for other credit requirements" and "agricultural needs only".
- Code: one case fact, `includes_nonagricultural_credit`, for ELIG-TOTAL-AGRICULTURAL and ELIG-NONFARM-PURPOSE.
- Specification: the two requirements use different words for the fact. A reviewer confirms that they are one fact.
Decision (question 6; plan author for the owner, 2026-12-11; counsel must confirm): an aquatic purpose is an agricultural purpose for the two rules of 12 CFR 613.3005. For the bases `farmer` and `aquatic`, an aquatic purpose counts with the agricultural purposes. The fact `includes_nonagricultural_credit` means credit for a need that is not agricultural and not aquatic. The specification, the schema description, the messages and the catalog say so. The two requirements read this one fact.
Basis:
1. https://www.govinfo.gov/content/pkg/FR-1997-01-30/html/97-2058.htm - final rule 62 FR 4429 at 4429, preamble: "Existing Sec. 613.3005(a) is retained as final Sec. 613.3005 to determine the scope of financing for farmers, ranchers, and producers or harvesters of aquatic products."
2. https://www.govinfo.gov/content/pkg/FR-1997-01-30/html/97-2058.htm - the same preamble at 4436 names three classes of need, and 613.3005 restricts only the third: the lenders "are authorized to finance the agricultural, aquatic and other credit needs of bona fide farmers, ranchers and aquatic producers or harvesters"
3. https://www.govinfo.gov/content/pkg/USCODE-2024-title12/html/USCODE-2024-title12-chap23-subchapI-sec2019.htm - 12 U.S.C. 2019(a)(1) (section 1.11 of the Act): loans "may be for any agricultural or aquatic purpose and other credit needs of the applicant"
4. https://www.govinfo.gov/content/pkg/USCODE-2024-title12/html/USCODE-2024-title12-chap23-subchapII-partA-sec2075.htm - 12 U.S.C. 2075(a)(1) (section 2.4 of the Act): loans "for agricultural or aquatic purposes and other requirements of such borrowers"
Confidence: high.
Open for counsel: "agricultural" in 613.3005 includes the aquatic purposes of a producer or harvester. The sources show it by their structure, and no fetched text says it in these words.
Specification (step s04-financed-purpose): both requirements say that an aquatic purpose counts with the agricultural purposes for the bases `farmer` and `aquatic`, and that other credit is credit for a need that is not agricultural and not aquatic. They name 12 CFR 613.3000(b) and 62 FR 4429 at 4436. The schema description, the messages and the catalog follow in later steps.
Later steps: s04-financed-purpose builds this decision.

## A loan that did not close

Kind: unclear
Status: open

- Text: 12 CFR 613.3010(d)(1) says "at or before the time a loan is made".
- Code: the case must record `loan_closed: false`. A case with no closing date and no `loan_closed` fact gives `unable_to_determine`. A closing date with `loan_closed: false` also gives `unable_to_determine`.
- Specification: "With no closing, it reads only whether the documentation exists."
Decision (question 2; plan author for the owner, 2026-12-11; counsel must confirm): "the time a loan is made" is the time before the lender disburses money to a borrower with a legal obligation to repay (73 FR 30460 at 30474, basis 4 of the entry "ELIG-PM-DOCUMENTATION and ELIG-PM-INTENT when path 1 is recorded and not shown"). The closing date records it. `loan_closed: false` is how the case records no closing. With no closing and a record of no documentation, the outcome is `unable_to_determine` with the documentation as the open fact, because the time limit has not passed. `not_satisfied` needs a closed loan. A case with no closing date and no `loan_closed` fact stays `unable_to_determine`. An absent `loan_closed` with a closing date gives the dated test; an absent `loan_closed` with no closing date gives `unable_to_determine`.
Specification (step s03-pm-file-duties): ELIG-PM-DOCUMENTATION and ELIG-PM-INTENT state this decision. Later step: e03-pm-file-duties builds it in code.

## ELIG-SERVICE-LIMIT with no fact about section 1.7(a)

Kind: unclear
Status: applied

- Text: 12 CFR 613.3020(c) limits only the lenders that operate under section 1.7(a).
- Code: when each recorded use is a permitted use, the rule gives `satisfied`, also when the case does not record the section. The result does not depend on that fact.
- Specification: the same.
Decision (closed by the audit of 2026-12-11, part "Known issues review"; counsel must confirm): when each use is a permitted use, the limit is met if it applies and has no effect if it does not. `satisfied` agrees with 12 CFR 613.3020(c). No change to the specification or the code.

## Result mapping and the pointers AR-10 and AR-11

Kind: gap
Status: applied

- Text: none. The mapping from rule outcomes to the classification and the compliance result is a decision of the code (audit findings ELIG-F20 and ELIG-F23).
- Code: `compliance_mcp/elig/rules.py` sets `final_classification`, `determination_status` and `compliance_result`.
- Specification: step s02-coverage adds the section "Result" with this mapping. It states the limit that the case carries one borrower.
- Pointers: the specification named AR-10 and AR-11 of the loan origination specification in prose, and no requirement had a `los` field. No file of this repository says which requirement each ID is, and a guess can give a wrong pointer. Step s02-coverage deletes the prose line and adds no `los` field. A person with the loan origination specification can add the IDs. The parent plan writes the entry of `docs/suite.md`.

## Effective start of the pack values

Kind: gap
Status: deferred

- Text: the last amendment note in the pinned sections 613.3000 and 613.3010 is dated May 28, 2008. The note is the publication date, and the pinned files do not give an effective date.
- Code: `pack/thresholds.yaml` starts on 2008-05-28. For an earlier transaction date, a rule that compares a number gives `unable_to_determine`.
- Specification: no statement.

## Citations in code-written wording with no authority

Kind: unclear
Status: applied

- Decision needed: the owner of the specification must add the authority to the requirement, with a quote from a pinned source, or change the wording.
- Text: the record of the rule holds no authority for the paragraph that the wording cites. This entry makes no claim about the paragraph.
- Code: the code-written wording of `ELIG-SERVICE-LIMIT` cites section 1.7(a).
- Specification: no change.
- Decision (step r04): the rule message now cites no paragraph, because no pinned source holds section 1.7(a).
- Question (audit finding ELIG-F15, question 8; plan author for the owner, 2026-12-11; counsel must confirm): may the catalog name "section 1.7(a) of the Act" for ELIG-SERVICE-LIMIT? Answer: yes, in the catalog `requirement` and `why`, because the words are in the quoted authority 12 CFR 613.3020(c): "Farm Credit banks and associations operating under section 1.7(a) of the Act". The rule message names no citation. The catalog uses "a lender that operates under section 1.7(a) of the Act, as 12 CFR 613.3020(c) names it" in place of "the limited authority". If the citation guard rejects these words, the catalog uses "a lender that 12 CFR 613.3020(c) limits", and this entry records the question again for the owner: a guard exception for words inside a quoted authority, or a pin of 12 U.S.C. 2015. Section 1.7(a) of the Act stays unpinned.

## A loan with another basis that finances a processing or marketing operation

Kind: gap
Status: open

- Text: 12 CFR 613.3010(a) says "A borrower is eligible for financing for a processing or marketing operation under titles I and II of the Act only if the borrower" meets a path. The condition is on the financing, not on the category that the lender chose.
- Code: the ELIG-PM rules run only for the basis `processing_marketing`. A loan to a farmer that finances a processing plant, recorded with the basis `farmer`, gets no ELIG-PM rule (audit finding ELIG-F07).
- Specification: no requirement.
Decision (question 1; plan author for the owner, 2026-12-11; counsel must confirm): yes. A new requirement ELIG-PM-BASIS applies the "only if" of 613.3010(a) to a loan that finances a processing or marketing operation when the lender records another basis, such as `farmer`. It reads a new fact and gives `unable_to_determine` when the fact is not recorded. A farm-related service business gets no such guard: 12 CFR 613.3020(a) has no "only if", and such credit of a farmer is an other credit need that the two rules of 613.3005 read. This reverses no owner decision of 2026-12-10.
Basis:
1. https://www.govinfo.gov/content/pkg/USCODE-2024-title12/html/USCODE-2024-title12-chap23-subchapI-sec2019.htm - 12 U.S.C. 2019(a)(1) (section 1.11 of the Act) puts the throughput condition on processing and marketing only: "except that the operations of the applicant shall supply some portion of the total processing or marketing for which financing is extended"
2. https://www.govinfo.gov/content/pkg/FR-1997-01-30/html/97-2058.htm - final rule 62 FR 4429 at 4436, preamble, on credit of a farmer for a business that is not a farm: "Existing Sec. 613.3005(a) will continue to govern the scope of financing for both agricultural and non-agricultural purposes."
Confidence: medium.
Open for counsel: a farmer can finance a farm-related service business as an other credit need, with no test of 613.3020(b).
Specification (step s04-financed-purpose): ELIG-PM-BASIS (mark V, authority the lead-in of 613.3010(a)) is given for each basis except `processing_marketing`. It reads a new fact, `finances_processing_marketing`: no gives `satisfied`, yes `not_satisfied`, not recorded `unable_to_determine`. A lender that relies on another basis for such a loan does not show a path, so the loan fails; the lender records the basis `processing_marketing` to have the paths tested. The rule is in "Order of the rules".
Later steps: e05-pm-basis builds this decision. The closing steps of plan regaudit add the new fact to `sample_loan.json`.

## Rural homeowner: "resides" or "will reside"

Kind: unclear
Status: applied

- Text: 12 CFR 613.3030(a)(1) says "an individual who resides in a rural area". 12 CFR 613.3030(a)(2) says the home "will be owned and occupied as the rural homeowner's principal residence".
- Code: the schema, the specification and the catalog say "resides or will reside" (audit finding ELIG-F14 item 1).
- Specification: read "resides or will reside". Step s05-rural-home changed it to "resides". ELIG-RURAL-HOMEOWNER gives `review_required` for a borrower who does not reside in a rural area and will occupy the financed home as principal residence (`borrower_will_occupy_as_principal_residence` true), `not_satisfied` when that fact is false, and `unable_to_determine` when it is not recorded. ELIG-RURAL-AREA cites 613.3030(a)(2) as an authority (audit finding ELIG-F14 item 2). The text of ELIG-RURAL-HOMEOWNER names 66 FR 28641 at 28642 and "rural residents" of 12 U.S.C. 2019(b)(1); they are not authorities.
Decision (question 5; plan author for the owner, 2026-12-11; counsel must confirm): "resides". The fact is that the borrower resides in a rural area when the loan is made, and the specification, the schema and the catalog say so. A borrower who does not reside there yet and will own and occupy the financed rural home as the principal residence gives `review_required` for ELIG-RURAL-HOMEOWNER: not a pass and not a failure. This reverses no owner decision of 2026-12-10.
Basis:
1. https://www.govinfo.gov/content/pkg/FR-2001-05-24/html/01-13132.htm - direct final rule 66 FR 28641 at 28642, preamble: the new definition "explicitly requires an eligible rural homeowner to reside in a rural area"
2. https://www.govinfo.gov/content/pkg/FR-2001-05-24/html/01-13132.htm - the same rule at 28641, summary: the rule "allows System banks and associations to finance only homes that people who live in rural areas own and occupy as their principal residences"
3. https://media.cadc.uscourts.gov/opinions/docs/1999/01/98-5020a.txt - 164 F.3d 661 (D.C. Cir. 1999), the decision that the rule of 2001 follows: "the most natural reading of the statute suggests that Congress contemplated individuals who actually resided in rural areas"
4. https://www.govinfo.gov/content/pkg/USCODE-2024-title12/html/USCODE-2024-title12-chap23-subchapI-sec2019.htm - 12 U.S.C. 2019(b)(1): "Loans and discounts may be made to rural residents for rural housing financing under regulations of the Farm Credit Administration."
Confidence: medium.
Open for counsel: whether a buyer who moves to the financed rural home is a rural homeowner when the loan is made. No fetched agency text says so, and 613.3030(a)(2) says "will be owned and occupied".
Later steps: s05-rural-home and e06-rural-home build this decision.

## 12 CFR 613.3005: a condition or an objective

Kind: unclear
Status: open

- Text: 12 CFR 613.3005 says "as long as the total credit results in being primarily an agricultural loan". The sentence can state a condition or only an objective (audit finding ELIG-F23).
- Code: ELIG-TOTAL-AGRICULTURAL gives `not_satisfied` when the lender records that the total credit of a less than full-time farmer is not primarily agricultural.
- Specification: reads the sentence as a condition, and does not say so.
Decision (question 7; plan author for the owner, 2026-12-11; counsel must confirm): a condition, as today. The requirement text states that 613.3005 is a limit on the scope of financing and not only an objective. This reverses no owner decision of 2026-12-10.
Basis:
1. https://www.govinfo.gov/content/pkg/FR-1997-01-30/html/97-2058.htm - final rule 62 FR 4429 at 4436, preamble: "Existing Sec. 613.3005(a) will continue to govern the scope of financing for both agricultural and non-agricultural purposes."
2. https://www.govinfo.gov/content/pkg/FR-1997-01-30/html/97-2058.htm - the same preamble at 4436: "commercial bank commenters have indicated that existing Sec. 613.3005 addresses their concerns about System financing of the other credit needs of farmers"
3. https://media.cadc.uscourts.gov/opinions/docs/1999/01/98-5020a.txt - 164 F.3d 661 (D.C. Cir. 1999) reads the section as a limit: the regulations keep "that paramount concern that such financing 'be primarily an agricultural loan.'"
Confidence: high.
Open for counsel: an examiner reads a recorded finding "not primarily agricultural" as a breach of 613.3005 and not as a weakness of the credit policy.
Specification (step s04-financed-purpose): ELIG-TOTAL-AGRICULTURAL has one authority with one joined quote of 613.3005 and a second authority, 62 FR 4429 at 4436. Its text states that 613.3005 is a limit on the scope of financing and not only an objective.
Later steps: s04-financed-purpose builds this decision.

## Coverage unable to determine with a recorded failure

Kind: gap
Status: applied

- Text: none. This is suite convention S-1 (`plans/archive/regaudit/reference/owner-decisions.md`, item 11): a recorded failure is a violation only when the record shows that the duty exists.
- Code: gives the result Unable To Determine when ELIG-COVERAGE is `unable_to_determine`, also when a rule is `not_satisfied`.
- Specification: the old mapping gave the result Unable To Determine in that case. Step s05-rural-home changed it: the result is Potential Issue and the status is Unable To Determine. Without a failure, the result stays Unable To Determine.
Later steps: e06-rural-home and the other evaluator steps of this plan build the code change.
