---
gist: "Read me when: you want to know how this repository and the loan origination proof of concept fit together."
---

# The pair of repositories

Two demonstrations show how far regulation-driven development can go for a Farm Credit lender. The [Foundation](https://github.com/dullroar/rdd-foundation) release supplies a common directory, source records and dated settings. A matching bundle does not make each native reader complete. The 18-domain [business directory](rdd-directory.md) and the separate auditor are not the LOS legacy dashboard count.

The booked March witness uses a fictional loan and an explicitly projected APOR. It proves a scoped comparison, not the full suite. The separate HPML/YBS witness uses a different synthetic loan. See [assumptions](rdd-demo-assumptions.md) and the [issue inventory](rdd-issues.md) before using either result. The [lender decisions](../plans/archive/rdd-review/reference/lender-decisions.md) and [regulatory decisions](../plans/archive/rdd-review/reference/regulatory-decisions.md) record the policy choices and source windows. The installed Foundation contract is 1.1; matching it does not remove recorded holds. The table below is a dated audit of IDs recorded in older specifications; it is not a current completeness claim.

- [reg-driven-los-poc](https://github.com/dullroar/reg-driven-los-poc) is a loan origination system. It decides at origination from a regulation-driven specification.
- This repository reviews a loan file. Deterministic evaluators decide each regime, agents explain the results, and each finding names its regulation text.

The product of both is not a working system. It is specifications and test suites that a lender can bring to the start of a project.

## Regimes and their loan origination IDs

The IDs come from the `los` fields of the regime specifications, as [traceability.md](./traceability.md) lists them. "None recorded" means that no requirement names an ID. It does not mean that the loan origination specification has no rule for the regime. The step that wrote a specification added an ID only when it could confirm it.

| Regime | Key here | Loan origination IDs |
| --- | --- | --- |
| Ability to repay and qualified mortgages | `atr` | 038, AR-22 |
| Farm Credit borrower rights at origination | `brr` | none recorded |
| Collateral evaluation | `cev` | AR-13 |
| Equal Credit Opportunity Act (Regulation B) | `ecoa` | none recorded |
| Eligibility of the borrower and scope of financing | `elig` | none recorded |
| Consumer consent to electronic records (E-SIGN Act) | `esign` | none recorded |
| Fair Credit Reporting Act: adverse action and risk-based pricing notices | `fcra` | none recorded |
| Flood zone determination and flood insurance | `fzd` | none recorded |
| Home Mortgage Disclosure Act (Regulation C) | `hmda` | none recorded |
| Higher-priced mortgage loans | `hpml` | none recorded |
| High volatility commercial real estate | `hvcre` | AR-19 |
| Lending and leasing limit | `llim` | AR-15, DL-34 |
| Military Lending Act | `mla` | none recorded |
| Real Estate Settlement Procedures Act at origination | `respa` | none recorded |
| Loans and chartered territory | `terr` | AR-12, DL-33, N-11 |
| Coverage and timing of the integrated disclosures (12 CFR 1026.19(e) and (f)) | `trid` | none recorded |
| Voluntary monitoring information | `vmi` | MI-1, MI-2 |
| Young, beginning and small farmers and ranchers | `ybs` | AR-14 |
| Cross-regime audit | `auditor` | none (this repository only) |

The audit of December 2026 found IDs that the specifications named in prose and no requirement carried as a `los` field. A guess can give a wrong pointer, so the table does not list them. A person with the loan origination specification must confirm them:

- `brr`: AR-09, DL-18, N-04, N-05 and N-09.
- `elig`: AR-10 and AR-11.
- `hpml`: AR-05 is a candidate for the rule `HPML-SPREAD`. DL-15, DL-16 and DL-17 were not checked.

See [the audit of December 2026](./audit-2026-12.md).

## In neither repository

- Funds pricing.
- General loan servicing. The FZD native case covers recorded force-placement notice and purchase facts. Termination and refund remain servicing work.
- The general ledger.

When a rule needs a value from one of these, the case gives the value as a fact. The lending limit base is an example.
