# Standalone released native vectors — 2026-12-14

**Scope: synthetic standalone replay. This is not the paired LOS or browser witness, a current-law validation, or a legal certification.**

The tracked `scripts/check_rdd_demo_domains.py` authenticates the installed release and the bytes of the vector and exchange files. It reads the released targets and expected outcomes without changing them. The following run used Compliance revision `6aba2e88a8cb91751944173ea2f0e587800ab9c6`, bundle `656d8deccb9890f80864420ed8385ad3e949b64575066018edac330c0fe849c5`, and domain vector SHA-256 `f33fefdff85cf6dc78f8519b67e654f91a67aa7948dab277a30e8d3c864ae5b6`. A fresh run reproduced the earlier scratch report exactly.

For each domain, the complete and changed case runs the native standalone evaluator and compares its indicated target to the released expectation. The missing case is a wire-validated missing slot: its partial case is **not evaluated**. Legacy Python JSON number semantics apply; this run is not exact-decimal evidence. Native packs can use historical data and do not establish that current shared settings were read.

| Domain | Target | Complete: expected → observed | Changed: expected → observed | Missing slot |
| --- | --- | --- | --- | --- |
| ELIG | `final_classification` | Covered → Covered (match) | Not Covered → Not Covered (match) | missing: not_recorded; not_run (match) |
| TERR | `final_classification` | Covered → Covered (match) | Not Covered → Not Covered (match) | missing: not_recorded; not_run (match) |
| LLIM | `compliance_result` | Compliant → Compliant (match) | Non-Compliant → Non-Compliant (match) | missing: not_recorded; not_run (match) |
| BRR | `compliance_result` | Compliant → Compliant (match) | Non-Compliant → Non-Compliant (match) | missing: not_recorded; not_run (match) |
| CEV | `final_classification` | Covered → Covered (match) | Not Covered → Not Covered (match) | missing: not_recorded; not_run (match) |
| YBS | `YBS-PERSON-SMALL-INCOME` | eligible → eligible (match) | not_eligible → not_eligible (match) | missing: not_recorded; not_run (match) |
| HVCRE | `final_classification` | HVCRE → HVCRE (match) | Non-HVCRE → Non-HVCRE (match) | missing: not_recorded; not_run (match) |
| TRID | `TRID-LE-3DAY` | satisfied → satisfied (match) | not_satisfied → not_satisfied (match) | missing: not_recorded; not_run (match) |
| ATR | `compliance_result` | Compliant → Compliant (match) | Non-Compliant → Non-Compliant (match) | missing: not_recorded; not_run (match) |
| HPML | `final_classification` | Not HPML → Not HPML (match) | HPML → HPML (match) | missing: not_recorded; not_run (match) |
| ECOA | `ECOA-NOTICE-TIMING` | satisfied → satisfied (match) | not_satisfied → not_satisfied (match) | missing: not_recorded; not_run (match) |
| VMI | `compliance_result` | Compliant → Compliant (match) | Not Applicable → Not Applicable (match) | missing: not_recorded; not_run (match) |
| HMDA | `final_classification` | Covered → Covered (match) | Not Covered → Not Covered (match) | missing: not_recorded; not_run (match) |
| FCRA | `compliance_result` | Compliant → Compliant (match) | Not Applicable → Not Applicable (match) | missing: not_recorded; not_run (match) |
| ESIGN | `compliance_result` | Compliant → Compliant (match) | Not Applicable → Not Applicable (match) | missing: not_recorded; not_run (match) |
| RESPA | `compliance_result` | Compliant → Compliant (match) | Not Applicable → Not Applicable (match) | missing: not_recorded; not_run (match) |
| FZD | `compliance_result` | Compliant → Compliant (match) | Not Applicable → Not Applicable (match) | missing: not_recorded; not_run (match) |
| MLA | `compliance_result` | Compliant → Compliant (match) | Not Applicable → Not Applicable (match) | missing: not_recorded; not_run (match) |

All 36 complete/changed outcomes matched. All 18 missing dispositions matched the released expectation and were not run. No mismatches or errors occurred in this run. The YBS target is one category result; its complete case still has overall determination `Unable To Determine`.

The separate synthetic D20 probes supplied constructed sibling summaries. They matched `AUD-AMOUNT` for same-scope agreement and disagreement, and correctly did not run when the source version differed or evidence was missing. They do not prove an auditor consumed actual sibling decisions.

Reproduce from the repository root in an installed offline environment:

```bash
python3 scripts/check_rdd_demo_domains.py > native-replay.json
PYTHONPATH=tests python3 -m unittest -v test_rdd_demo_domains
```

The first command exits nonzero for a mismatch, error, invalid release or active native trace. Store the synthetic JSON outside a public artifact if local execution metadata is not appropriate to share. The focused tests check replay determinism, failure redaction, tampering and trace rejection. For paired synthetic assumptions and limits, see [joined demonstration assumptions](rdd-demo-assumptions.md).
