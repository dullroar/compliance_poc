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

The counts are the number of entries with the status `open` and with the status `deferred` in the issue file of each regime. The revision and the title are those of the specification. These entries are the open questions of a regime.

| Key | Regime | Revision | Open issues | Deferred issues |
| --- | --- | --- | --- | --- |
| [atr](./atr.md) | Ability to repay and qualified mortgages | 5 | [15](./issues/atr.md) | [12](./issues/atr.md) |
| [auditor](./auditor.md) | Cross-regime audit | 3 | [14](./issues/auditor.md) | [1](./issues/auditor.md) |
| [brr](./brr.md) | Farm Credit borrower rights at origination | 4 | [8](./issues/brr.md) | [13](./issues/brr.md) |
| [cev](./cev.md) | Collateral evaluation | 4 | [12](./issues/cev.md) | [6](./issues/cev.md) |
| [ecoa](./ecoa.md) | Equal Credit Opportunity Act (Regulation B) | 4 | [16](./issues/ecoa.md) | [10](./issues/ecoa.md) |
| [elig](./elig.md) | Eligibility of the borrower and scope of financing | 3 | [7](./issues/elig.md) | [9](./issues/elig.md) |
| [esign](./esign.md) | Consumer consent to electronic records (E-SIGN Act) | 4 | [12](./issues/esign.md) | [4](./issues/esign.md) |
| [fcra](./fcra.md) | Fair Credit Reporting Act: adverse action and risk-based pricing notices | 5 | [4](./issues/fcra.md) | [9](./issues/fcra.md) |
| [fzd](./fzd.md) | Flood zone determination and flood insurance (12 CFR part 614, subpart S) | 3 | [10](./issues/fzd.md) | [10](./issues/fzd.md) |
| [hmda](./hmda.md) | Home Mortgage Disclosure Act (Regulation C) | 3 | [1](./issues/hmda.md) | [15](./issues/hmda.md) |
| [hpml](./hpml.md) | Higher-priced mortgage loans (Regulation Z) | 3 | [4](./issues/hpml.md) | [12](./issues/hpml.md) |
| [hvcre](./hvcre.md) | High volatility commercial real estate (12 CFR 628.2) | 3 | [11](./issues/hvcre.md) | 0 |
| [llim](./llim.md) | Lending and leasing limit of a direct lender association | 3 | [2](./issues/llim.md) | [4](./issues/llim.md) |
| [mla](./mla.md) | Military Lending Act (32 CFR 232) | 5 | [13](./issues/mla.md) | [10](./issues/mla.md) |
| [respa](./respa.md) | Real Estate Settlement Procedures Act (Regulation X), origination | 6 | [7](./issues/respa.md) | [6](./issues/respa.md) |
| [terr](./terr.md) | Loans and chartered territory | 4 | [3](./issues/terr.md) | [13](./issues/terr.md) |
| [trid](./trid.md) | Coverage and timing of the integrated disclosures (12 CFR 1026.19(e) and (f)) | 4 | [13](./issues/trid.md) | [9](./issues/trid.md) |
| [vmi](./vmi.md) | Voluntary monitoring information (Regulation B) | 5 | [9](./issues/vmi.md) | [5](./issues/vmi.md) |
| [ybs](./ybs.md) | Young, beginning and small farmers and ranchers (12 CFR 614.4165) | 3 | [12](./issues/ybs.md) | [2](./issues/ybs.md) |

The total is 173 open issues and 150 deferred issues.
