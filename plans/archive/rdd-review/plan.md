---
gist: "Read me when: you plan or run rdd-review for the Farm Credit RDD suite."
---

# Explain one loan from evidence

Use the master baseline 2878a0c. Read YBS_CHANGE_CONTROL.md, docs/design, docs/regimes.md, memory/plan-run-lessons.md and the later dated owner decisions. Run offline only. Keep the existing deterministic decision record, MCP and A2A boundaries, optional LangGraph path, builder version checks, grounding, F1–F6 and both provider ledgers. Never feed the combined report to the FSO. A separate review entry point avoids any default provider call.

## Start here

Read [the lead handoff](reference/handoff.md), [goal](goal.md), [agreement](spec.md), [baseline assessment](reference/assessment.md), [technical decisions](reference/contract.md) and the relevant [regimes](reference/regimes.md). [The frozen inventory](reference/baseline.csv) gives baseline keys and hashes. It is a reconciliation seed, never runtime configuration. The [case inventory](reference/case-inputs.csv) lists native top-level inputs at baseline. Check nested, conditional and new fields directly in the pinned schemas.

Read [the catalog and issue rules](reference/alignment.md), [the 25 lender decisions](reference/lender-decisions.md), [the regulatory continuity and resolution register](reference/regulatory-decisions.md) and [the issue inventory](reference/issues.csv) before assigning work.

## Execution graph

| Step | Observable result | After | Owner |
|---|---|---|---|
| [01-import](steps/01-import.md) | Build an offline importer against the released contract | start | worker |
| [02-pin](steps/02-pin.md) | Install the operator-verified foundation export | 01-import | operator |
| [03-projections](steps/03-projections.md) | Generate native pack inputs and verify provenance | 02-pin | worker |
| [03a-repin-foundation](steps/03a-repin-foundation.md) | Bind the plan to the verified settings and source release | 03-projections | operator |
| [03b-repin-review-wire](steps/03b-repin-review-wire.md) | Bind the plan to the verified 1.1 review release | 04g-wire-v11 | operator |
| [04-inventory](steps/04-inventory.md) | Add a check for omitted settings and one-sided duties | 03-projections | worker |
| [04a-authorities](steps/04a-authorities.md) | Resolve acquired authority from the verified offline release | 04-inventory | worker |
| [04b-hpml](steps/04b-hpml.md) | Prove HPML limits and appraisal timing | 04a-authorities | worker |
| [04c-ybs](steps/04c-ybs.md) | Preserve exact YBS amounts and classification evidence | 04a-authorities | worker |
| [04d-wire-request](steps/04d-wire-request.md) | Validate the bounded request against the installed release | 04a-authorities | worker |
| [04e-wire-response](steps/04e-wire-response.md) | Check the bounded response and request bindings | 04d-wire-request | worker |
| [04f-native-dispatch](steps/04f-native-dispatch.md) | Run supported native evaluators on verified requests | 04b-hpml, 04c-ybs, 04e-wire-response | worker |
| [04g-wire-v11](steps/04g-wire-v11.md) | Verify both review contract versions against the installed release | 03a-repin-foundation, 04f-native-dispatch | worker |
| [04h-ybs-dispatch](steps/04h-ybs-dispatch.md) | Evaluate verified typed YBS evidence with the native policy | 03b-repin-review-wire | worker |
| [04i-repin-regression](steps/04i-repin-regression.md) | Restore test discovery with the installed Foundation release | 04h-ybs-dispatch | worker |
| [04j-continuity-overlay](steps/04j-continuity-overlay.md) | Implement the audited regulatory continuity overlay and structural coverage scoping | 04i-repin-regression | worker |
| [05a-borrower-rights](steps/05a-borrower-rights.md) | Align borrower rights and notice timing | 04a-authorities, 03b-repin-review-wire, 04j-continuity-overlay | worker |
| [05b-farm-eligibility](steps/05b-farm-eligibility.md) | Align eligibility, territory and lending limits | 04a-authorities, 04j-continuity-overlay | worker |
| [06a-valuation-flood](steps/06a-valuation-flood.md) | Align valuation, capital and flood evidence | 04a-authorities, 04j-continuity-overlay | worker |
| [07a-atr-trid](steps/07a-atr-trid.md) | Align repayment and disclosure evidence | 04a-authorities, 04j-continuity-overlay, 06a-valuation-flood | worker |
| [08a-regulation-b](steps/08a-regulation-b.md) | Align Regulation B notices and monitoring evidence | 04a-authorities, 04j-continuity-overlay | worker |
| [08b-report-consent](steps/08b-report-consent.md) | Align credit-report notices and electronic consent | 04a-authorities, 04j-continuity-overlay | worker |
| [09a-hmda](steps/09a-hmda.md) | Separate locked HMDA evidence and editable records | 04a-authorities, 04j-continuity-overlay | worker |
| [09b-respa-mla](steps/09b-respa-mla.md) | Align referral and military credit evidence | 04a-authorities, 04j-continuity-overlay | worker |
| [05-farm](steps/05-farm.md) | Align the Farm Credit borrower tests | 05a-borrower-rights, 05b-farm-eligibility | worker |
| [06-collateral](steps/06-collateral.md) | Make collateral, flood and YBS decisions reproducible | 04c-ybs, 06a-valuation-flood | worker |
| [07-mortgage](steps/07-mortgage.md) | Use effective mortgage limits and real evidence dates | 04b-hpml, 07a-atr-trid | worker |
| [08-notices](steps/08-notices.md) | Close the Regulation B copy gap and align recipients | 08a-regulation-b, 08b-report-consent | worker |
| [09-other](steps/09-other.md) | Align report, referral and military credit facts | 09a-hmda, 09b-respa-mla, 07a-atr-trid | worker |
| [10-auditor](steps/10-auditor.md) | Stop false comparisons without masking real errors | 04-inventory | worker |
| [10b-flood-readers](steps/10b-flood-readers.md) | Verify five dated flood settings | 06-collateral | worker |
| [10c-mortgage-readers](steps/10c-mortgage-readers.md) | Verify 24 dated mortgage and timing settings | 07-mortgage | worker |
| [10d-farm-readers](steps/10d-farm-readers.md) | Verify 24 dated farm, valuation and auditor settings | 05-farm, 06-collateral, 10-auditor | worker |
| [10e-notice-readers](steps/10e-notice-readers.md) | Verify 25 dated notice, consumer and record settings | 08-notices, 09-other | worker |
| [10a-dated-readers](steps/10a-dated-readers.md) | Verify the combined dated readers and value-mutation proofs | 10b-flood-readers, 10c-mortgage-readers, 10d-farm-readers, 10e-notice-readers | worker |
| [10f-hvcre-policy](steps/10f-hvcre-policy.md) | Apply the three D25 holds to their current transition and LTV findings | 10a-dated-readers | worker |
| [10g-llim-exceptions](steps/10g-llim-exceptions.md) | Exercise dated LLIM merger and violation conditions through the local evidence review | 10a-dated-readers | worker |
| [11-reconcile](steps/11-reconcile.md) | Join the packs, update trace and validate shared samples | 10a-dated-readers, 10f-hvcre-policy, 10g-llim-exceptions, 11b-poc-reconcile, 05-farm, 06-collateral, 07-mortgage, 08-notices, 09-other, 10-auditor | worker |
| [11a-issues](steps/11a-issues.md) | Reconcile all 323 Compliance issues against actual behavior | 11-reconcile | worker |
| [11b-poc-reconcile](steps/11b-poc-reconcile.md) | Reconcile the evidence-backed demonstration inventory | 04i-repin-regression | worker |
| [12-engine](steps/12-engine.md) | Evaluate only the selected loan without external calls | 11a-issues, 15a-poc-offline | worker |
| [13-views](steps/13-views.md) | Return only the requested narrative | 12-engine | worker |
| [14-guides](steps/14-guides.md) | Give business readers the full directory and a path to the executive story | 13-views | worker |
| [15-offline](steps/15-offline.md) | Run the complete offline review gate | 14-guides | script |
| [15a-poc-offline](steps/15a-poc-offline.md) | Verify the bounded offline reviewer for the joined demonstration | 11b-poc-reconcile, 04h-ybs-dispatch | worker |
| [15b-march-assumptions](steps/15b-march-assumptions.md) | Verify the synthetic March source assumptions and booked auditor | 15a-poc-offline | operator |

## Scheduling and checks

Only the independent rows may overlap. Each step owns its output paths. Use directory grants narrowly for the relevant changes named in the step. Review all new paths before starting a worker. Shared tables, indexes and final artifacts have ordered writers. The lead can lower concurrency without changing dependencies. Use isolated scratch, databases and browsers. Run `python3 scripts/build_indexes.py` for changed plan, script or memory surfaces and `python3 scripts/check_context.py` after context changes. Generated reader artifacts belong to their named steps. Confirm the actual generator and derived diff before dispatch. New gates that refer to future files are deliverables of that step or a predecessor. Do not try to run them when installing these plans.

The step header supplies the editable files and exact Bash gate. The work and acceptance sections supply the callers, fixtures, expected result and protected behavior. Plan for roughly one to five minutes per focused gate after dependency setup, up to twice that under load. Allow the full timeout for a combined suite. These are scheduling estimates. Check the first timings and adjust concurrency before increasing cost. Use the driver's pause and amendment procedure if another path is required. Rebuild indexes, preflight and preview after each change. Run checks against the final merged revision, not old step worktrees.
