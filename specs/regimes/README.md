---
gist: "Read me when: you want to know what a regime specification is, what its marks mean, or which regimes have open questions."
---

# Regime specifications

## What a regime specification is

A regime specification is the file `specs/regimes/<key>.md`. It says what the evaluator of one compliance regime decides, and from which regulation text. Each requirement has a rule ID, a basis, a mark, one or more authorities and the outcomes of the rule. The evaluator emits the requirement ID as its rule ID.

The file `specs/regimes/issues/<key>.md` holds the issues of the regime. An entry with the status `applied` is in the specification and in the code. An entry with the status `deferred` is a duty or a question that waits for a person, or that this plan does not add. No entry is deleted.

## The marks

| Mark | Basis | Meaning |
| --- | --- | --- |
| V | `regulatory` | Verified. Each authority has a quote, and a script found the quote in a pinned source of the rule pack. |
| P | `institution_policy` | A policy value of the institution. |
| S | `institution_policy` | A value that was made up for the demonstration. An institution must replace it. |

## What the mark V proves

The mark V proves that the quoted words are in the pinned text of the regulation.

The mark V does not prove that the rule reads the regulation correctly. It does not prove that the specification holds each duty of the regulation. No lawyer reviewed these specifications. Counsel must review each reading before use.

## The specification leads

The regulation text decides the specification, and the specification decides the code. When the code and the regulation text differ, record an issue, change the specification from the text, and then change the code. Do not change a specification to match the code where the regulation text says something else.

A changed specification gets a `revision` that is one higher. Then export its authorities and run the checks:

```bash
python3 scripts/check_regime_spec.py --export <key>
python3 scripts/check_regime_spec.py <key>
python3 scripts/trace_spec.py <key>
```

## Regimes and deferred issues

The count is the number of entries with the status `deferred` on 2026-12-10. These entries are the open questions of a regime.

| Key | Regime | Deferred issues |
| --- | --- | --- |
| [atr](./atr.md) | Ability to repay and qualified mortgages | [18](./issues/atr.md) |
| [auditor](./auditor.md) | Cross-regime audit | [5](./issues/auditor.md) |
| [brr](./brr.md) | Farm Credit borrower rights at origination | [20](./issues/brr.md) |
| [cev](./cev.md) | Collateral evaluation | [14](./issues/cev.md) |
| [ecoa](./ecoa.md) | Equal Credit Opportunity Act (Regulation B) | [16](./issues/ecoa.md) |
| [elig](./elig.md) | Eligibility of the borrower and scope of financing | [20](./issues/elig.md) |
| [esign](./esign.md) | Consumer consent to electronic records (E-SIGN Act) | [12](./issues/esign.md) |
| [fcra](./fcra.md) | Fair Credit Reporting Act: adverse action and risk-based pricing notices | [21](./issues/fcra.md) |
| [fzd](./fzd.md) | Flood zone determination and flood insurance | [11](./issues/fzd.md) |
| [hmda](./hmda.md) | Home Mortgage Disclosure Act (Regulation C) | [19](./issues/hmda.md) |
| [hpml](./hpml.md) | Higher-priced mortgage loans (Regulation Z) | [12](./issues/hpml.md) |
| [hvcre](./hvcre.md) | High volatility commercial real estate | [3](./issues/hvcre.md) |
| [llim](./llim.md) | Lending and leasing limit of a direct lender association | [24](./issues/llim.md) |
| [mla](./mla.md) | Military Lending Act | [21](./issues/mla.md) |
| [respa](./respa.md) | Real Estate Settlement Procedures Act (Regulation X), origination | [13](./issues/respa.md) |
| [terr](./terr.md) | Loans and chartered territory | [12](./issues/terr.md) |
| [trid](./trid.md) | Regulation Z coverage and the timing of the integrated disclosures | [8](./issues/trid.md) |
| [vmi](./vmi.md) | Voluntary monitoring information (Regulation B) | [8](./issues/vmi.md) |
| [ybs](./ybs.md) | Young, beginning and small farmers and ranchers | [9](./issues/ybs.md) |

The total is 266.
