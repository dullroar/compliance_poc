# Joined demonstration assumptions

This is an offline proof of concept using synthetic loan records. A recorded
native outcome covers its evaluated inputs and rule version. Reviewers can
correct the interpretations below before production use. The Foundation release and
the consumer lockfiles remain the source of tested settings and dates.

| Area | Evidence and interpretation | Demonstration treatment and review needed |
| --- | --- | --- |
| APOR | FFIEC compares the disclosed APR with the published table for the comparable product and rate-set date. The fixtures scheduled after the available publication window cannot cite a future observation. [FFIEC table and calculator](https://ffiec.cfpb.gov/tools/rate-spread) · [FFIEC methodology](https://ffiec.cfpb.gov/tools/rate-spread/methodology) | For a fixed loan, a verified whole-year contractual term and amortization come from loan terms. The table product has independent provenance and uses the wire code `ref-apor-fixed-<years>-year`. The native reader checks the products and dates. Incomplete, stale or unsupported future APOR evidence holds. A separately labeled synthetic table input can exercise boundaries without supplying a published observation. |
| HPML and ATR thresholds | The 2027 small-loan appraisal exemption amount is $35,500. The 2027 General QM dollar tiers are published separately. [2027 appraisal final rule](https://www.govinfo.gov/content/pkg/FR-2026-11-30/pdf/2026-24344.pdf) · [2027 General QM annual adjustments](https://www.govinfo.gov/content/pkg/FR-2026-12-10/html/2026-25165.htm) | Use the installed annual rows and the selected loan event. Keep rate-spread, escrow, appraisal and local controls separate. Amounts alone cannot prove eligibility, an appraisal exception, receipt or a timely act. A source snapshot outside an evaluated date leaves that setting under review. |
| YBS | FCA guidance describes the age, experience and normally generated farm-income classifications and uses original loan making. [FCA YBS FAQ](https://www.fca.gov/bank-oversight/guidance-faqs/young-beginning-and-small-farmers-and-ranchers) · [Revised Bookletter 40](https://ww3.fca.gov/readingrm/Handbook/FCA%20Bookletters/BL-040%20REVISED.pdf) | The $350,000 boundary is strict. A date range and documented origination are separate facts. Planned date selection is provisional. Report incomplete normal-year or ownership evidence separately and retain the Young hold because the exchange excludes birth dates and age. A classification describes the reporting category and supplies no credit approval. Counsel and the program owner should review entity and joint-obligor attribution. |
| Borrower rights | The designation rule starts its 180-day period on the designation date and treats actual sale separately. [GovInfo Part 617](https://www.govinfo.gov/content/pkg/CFR-2025-title12-vol7/xhtml/CFR-2025-title12-vol7-chapVI-subchapB.html) | The bounded dated reader and the retained boundary holds stand until a paired case has actual designation and sale evidence. Formal legal notice and the local courtesy are distinct. The current wire lacks evidence for every formal recipient and record, and a free-text alternate policy supplies no per-borrower act. |
| Flood escrow and RESPA | The Farm Credit flood-escrow asset test is strictly below $1 billion on either of two preceding year ends and has a separate historical-practice condition. Regulation X's lender volume test uses more than $1 million and is one route to its federal connection. [Farm Credit flood escrow rule](https://www.ecfr.gov/current/title-12/section-614.4935) · [CFPB Regulation X definitions](https://www.consumerfinance.gov/rules-policy/regulations/1024/2/) · [CFPB coverage and exemptions](https://www.consumerfinance.gov/rules-policy/regulations/1024/5/) | Keep the tests, scopes and dated source windows separate. A purchased building's classification, lender history, approved lender identity, phase and transaction scope still require native records. A March 2027 fixture date supplies none of those facts. |
| FCRA | The 2024 codification of permissible purposes is pinned. Applicable law on the event date and the consumer's actual purpose, use and access evidence are separate. [GovInfo 15 U.S.C. § 1681b](https://www.govinfo.gov/content/pkg/USCODE-2024-title15/html/USCODE-2024-title15-chap41-subchapIII-sec1681b.htm) | Preserve actual recorded purpose evidence and hold unsupported dates and receipt histories. Do not infer an allowed purpose from a credit score or the existence of a report. |
| Reconciliation | A candidate receipt inventories path, semantic digest and occurrence count. A fixture replay reports deterministic behavior for its named inputs. | Scope every comparison by the same duty, subject, stage, effective date and source version. A skipped or unmatched slot stays visible. A native issue heading marked applied does not alone close a suite issue. |

Request references are derived with a local key and kept opaque on the wire.
The runtime and test harness use local processes, isolated synthetic databases
and explicit source versions. Published government authorities are inputs to
the dated interpretation, and an operator-supplied synthetic fact is labeled
as such in the scenario. The demo does not file a report, send a notice, change
a loan or call a narrative provider when reading a joined review.

The local HPML schema admits an optional list of creditor closed
dates. The auditor compares that list only when both cases supply it,
consistent with its existing optional comparison semantics. The
schema reconciliation tests check the type and that missing dates
still leave the optional comparison without evidence.

Normal-year income requires the producer's reconciled cash receipts
before expenses. The accountant must be able to trace cash amounts
and identify overlaps. An accrual return, net income and an incomplete
worksheet stay review evidence. USDA and IRS materials give accounting
context. FCA guidance supplies the YBS classification.
[USDA farm income and finances](https://www.ers.usda.gov/topics/farm-economy/farm-sector-income-finances/farm-business-income)
· [IRS Schedule F instructions](https://www.irs.gov/instructions/i1040sf).

Keep consumer consent, the disclosed version, access and any
withdrawal or paper path as separate evidence for required written
disclosures served electronically. An email address or generic
consent flag alone leaves the duty open.
[15 U.S.C. § 7001, Cornell Legal Information Institute](https://www.law.cornell.edu/uscode/text/15/7001).

Five offline regression methods exercised the four original issue
probes. YBS-007 checked the last day at age 35 and the 36th birthday.
YBS-008 checked $349,999.99 and the $350,000 boundary, including the
current exact aggregate path. HPML-014 checked an appraisal copy
before its deadline. HPML-015 held a supplied limit below the dated
baseline for principal above that baseline. These scoped proofs
support the retained readings in the ledger and leave separate
classification, geography and source questions open.

## March 2027 carry-forward

For the synthetic March scenario, assume current source-checked numeric
values continue through March 31 where the verified release has no
applicable row. Foundation releases a separate scenario projection.
It preserves each copied value's verified source, original dates,
unit and conditions. An amendment, new effective date or different
case fact can change the result. Ordinary reviews use ordinary
dated selections.

The booked scenario opts in to the sealed HPML spread thresholds
and the December 10, 2026 published 30-year fixed APOR of 7.280
percent as a projected March observation. The input uses derived
evidence with a distinct identity, and the companion LOS fixture
labels it on screen. The selected approved terms, notices and
consummation come from the existing fictional loan workflow.
[FFIEC APOR requirements](https://ffiec.cfpb.gov/tools/rate-spread/requirements)
· [CFPB Regulation Z HPML classification](https://www.consumerfinance.gov/rules-policy/regulations/1026/35/).

The separate diagnostic exercises the 180-day BRR designation
period, 30-day Regulation B completed application interval and
15 percent FCA direct-lender borrower limit under disclosed
synthetic timing and exposure assumptions. Count the designation date
as day 1 in the March fixture. For an unsold loan, elapsed day 179
is in the period and elapsed day 180 is outside it. A recorded later
sale applies from the recorded sale date. An unknown sale date or
missing evidence leaves the result open. Ordinary review keeps its
existing 179-day and 180-day holds.
The diagnostic does not establish coverage, notice content, the
composition of an institution's lending limit base or the full
joined policy result.
[Borrower rights, 12 CFR § 617.7015](https://www.law.cornell.edu/cfr/text/12/617.7015)
· [CFPB Regulation B notifications](https://www.consumerfinance.gov/rules-policy/regulations/1002/9/)
· [FCA direct lender limits, 12 CFR § 614.4353](https://www.law.cornell.edu/cfr/text/12/614.4353).

The notice fixture assumes a completed application on February
28 and a notice on March 30. The next-day variant misses the
projected interval. The lending-limit fixture uses a fictional
$1 million base with $150,000 in exposure, then adds one dollar.
The original case meets the assumed ceiling and the changed case
exceeds it. The BRR fixture supplies designation, closing,
coverage and sale facts explicitly. The tests also omit them
to verify that unknown facts stay unknown.

The paired demonstration calls the native D20 auditor on its
available result. The auditor reports additional agents and
comparisons still needed. Its presence in the response does not
imply that a same-fact comparison ran.


### Monitoring-information coverage

The optional Foundation 1.2 exchange adds a separate VMI application
receipt date with one request-scoped field record. Its effective date,
recording time and local calendar must agree. The native coverage reader
uses the actual receipt date. The previous exchange versions retain their
original schemas. Joined 1.2 requests exclude monitoring records. When
collection applies, the reviewer keeps the result of collection and its
handling open because the exchange does not carry those records.

The checked dwelling definition is in 12 CFR § 1002.13(a)(2). The frozen
registry rationale names a different paragraph. The dated source and
native requirement cite the checked paragraph. The ordinary reader uses
the October 7, 2026 snapshot window. The explicitly marked booked March
diagnostic carries forward the matching four-unit threshold using the
existing sealed synthetic projection. It has the same underlying dated
source and an explicit synthetic marker in the native result. Presence
of a principal-residence dwelling alone leaves purchase or refinance
purpose and applicant structure unproved. The application-specific
coverage result supplies no evidence of collection, non-use or firewall
controls. [CFPB Regulation B monitoring](https://www.consumerfinance.gov/rules-policy/regulations/1002/13/).
