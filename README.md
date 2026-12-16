# Compliance Agent Orchestrator

Can a reviewer explain which evidence supports a rule outcome for this particular loan? The loan origination system records the loan and its operational decision. This independent reviewer evaluates available cases and keeps unsupported and missing checks visible. A loan officer receives actions. An examiner receives findings and provenance. The institution retains responsibility for loan decisions and compliance sign-off.

A2A fan-out orchestrator for Farm Credit ACA compliance agents: 18 deterministic-evaluator domain agents, a cross-regime
auditor, and an optional narrative report agent.
Supports Anthropic, local Ollama, and optional OpenAI runtime narrators. Each agent is backed by a
system prompt in `prompts/<key>.md`. Each regime has a specification with quotes from the pinned regulation text in
[`specs/regimes/`](specs/regimes/README.md). Versions live inside the prompt header, not in filenames; git carries history.

**Testing uses Claude only for now (owner decision of 2026-12-11).** A live check uses the Anthropic API, inside the spending
rules of `AGENTS.md`. The local Ollama code stays, and so do its offline tests. Each live test of a local model is skipped, also
when its `RUN_LIVE_*` variable is set. To put local models back, set `LOCAL_MODELS_IN_TESTING = True` in
`tests/live_parity_common.py`, when the owner says so. See `memory/claude-only-testing.md`.
The plans are model-neutral (owner decision of 2026-12-12): a plan agent step names no agent. Claude starts it, and
`plans/archive/regaudit/tools/series.py` hands the plan to Codex when Claude reaches a usage limit. Live checks still use Claude only.

The source checks verify quotations against pinned text. Tests exercise the supported cases and their evidence boundaries. The issue ledger records remaining legal questions for counsel review.

Read next:

- [Compliance review directory](docs/rdd-directory.md): all 18 domain reviews and their authority links.
- [Getting started](GETTING_STARTED.md): setup, offline checks and usage.

- [docs/regimes.md](docs/regimes.md): what a regime is and how to add one.
- [docs/traceability.md](docs/traceability.md): each requirement with its citations and tested outcomes (generated).
- [docs/kickoff.md](docs/kickoff.md): the material and the open questions for a project team and a vendor.
- [docs/suite.md](docs/suite.md): this repository and the loan origination proof of concept.
- [docs/audit-2026-12.md](docs/audit-2026-12.md): the audit of each regime against its regulation, December 2026, for an examiner.
- [docs/design/](docs/design/README.md): architectural decisions and constraints.

The regimes are `atr`, `brr`, `cev`, `ecoa`, `elig`, `esign`, `fcra`, `fzd`, `hmda`, `hpml`, `hvcre`, `llim`, `mla`,
`respa`, `terr`, `trid`, `vmi` and `ybs`, plus the cross-regime `auditor`. Two checkers keep them honest:

```bash
python3 scripts/check_regime_spec.py --all   # each quote is in its pinned source
python3 scripts/trace_spec.py --all          # evaluator, tests, templates and specification agree
```

## Related repository

This repository is one of a pair of demonstrations of regulation-driven development for a Farm Credit lender.

- [reg-driven-los-poc](https://github.com/dullroar/reg-driven-los-poc) is a loan origination system that is built from a specification that comes from the regulations. It decides at origination.
- This repository reviews a loan file. Deterministic evaluators decide each compliance regime, and agents explain the results.

[docs/suite.md](docs/suite.md) lists each regime with its IDs in the loan origination specification, and says what neither repository holds.

---

## Paired review example

A recorded booked March fixture carries a December APOR observation forward as an explicitly synthetic assumption. Under that assumption, LOS and the independent HPML spread result agreed. The separate HPML/YBS fixture uses another synthetic loan. The scenario assumptions and scope are documented with the issue evidence and dated policy decisions. [Assumptions and limits](docs/rdd-demo-assumptions.md) · [Issue evidence](docs/rdd-issues.md) · [Lender decisions](plans/archive/rdd-review/reference/lender-decisions.md) · [Regulatory decisions](plans/archive/rdd-review/reference/regulatory-decisions.md)

The [Foundation release](https://github.com/dullroar/rdd-foundation) supplies the shared directory and settings. The LOS [executive overview](https://github.com/dullroar/reg-driven-los-poc/blob/main/docs/executive-overview.md) and [editable briefing](https://github.com/dullroar/reg-driven-los-poc/blob/main/docs/executive-briefing.pptx) are present in a local LOS integration revision. These cross-repository publication links are pending until the LOS branch is released. [Setup and offline smoke](GETTING_STARTED.md) contains the operational commands.

The optional `--engine langgraph` uses `requirements-langgraph.txt`; see [the optional engine guide](docs/langgraph-engine.md). It is not required for the offline review smoke.

## Directory

The 18 entries below are the sealed directory. CEV and FZD are local suite abbreviations. Each link navigates to primary authority; the dated evidence and assumptions are recorded separately in [the demonstration assumptions](docs/rdd-demo-assumptions.md).

### ELIG

**ELIG — Borrower Eligibility and Scope of Financing**. Who can borrow and what financing is in scope. [Primary authority](https://www.ecfr.gov/current/title-12/part-613)

### TERR

**TERR — Chartered Territory**. Whether financing falls within chartered territory. [Primary authority](https://www.ecfr.gov/current/title-12/section-614.4070)

### LLIM

**LLIM — Lending and Leasing Limit**. Limits on lending and leasing exposure. [Primary authority](https://www.ecfr.gov/current/title-12/section-614.4353)

### BRR

**BRR — Borrower Rights and Effective Interest Rate Disclosures**. Borrower rights and effective interest rate notices. [Primary authority](https://www.ecfr.gov/current/title-12/part-617)

### CEV

**CEV — Collateral Evaluation**. Collateral valuation and evaluator independence. [Primary authority](https://www.ecfr.gov/current/title-12/section-614.4260)

### YBS

**YBS — Young, Beginning, and Small Farmers and Ranchers**. Young, beginning and small producer reporting. [Primary authority](https://www.ecfr.gov/current/title-12/section-614.4165) · [FCA YBS guidance](https://www.fca.gov/bank-oversight/guidance-faqs/young-beginning-and-small-farmers-and-ranchers)

### HVCRE

**HVCRE — High Volatility Commercial Real Estate**. Commercial real estate exposure classification. [Primary authority](https://www.ecfr.gov/current/title-12/section-628.2)

### TILA / Reg Z

**TILA / Reg Z — Truth in Lending Act** is the umbrella for TRID, ATR/QM and HPML. [12 CFR part 1026](https://www.ecfr.gov/current/title-12/part-1026).

### TRID

**TRID — Truth in Lending Act - Real Estate Settlement Procedures Act Integrated Disclosure**. Loan Estimate and Closing Disclosure duties. [Primary authority](https://www.ecfr.gov/current/title-12/section-1026.19)

### ATR/QM

**ATR/QM — Ability to Repay and Qualified Mortgages**. Repayment ability and qualified mortgage conditions. [Primary authority](https://www.ecfr.gov/current/title-12/section-1026.43)

### HPML

**HPML — Higher-Priced Mortgage Loans**. Pricing triggers and related mortgage protections. [Primary authority](https://www.ecfr.gov/current/title-12/section-1026.35)

### ECOA

**ECOA — Equal Credit Opportunity Act**. Credit decisions, notices and valuation copies. [Primary authority](https://www.ecfr.gov/current/title-12/part-1002) · [Valuation copies, §1002.14](https://www.ecfr.gov/current/title-12/section-1002.14)

### VMI

**VMI — Voluntary Monitoring Information**. Permissible requests for monitoring information. [Primary authority](https://www.ecfr.gov/current/title-12/section-1002.13)

### HMDA

**HMDA — Home Mortgage Disclosure Act**. Mortgage data collection and reporting. [Primary authority](https://www.ecfr.gov/current/title-12/part-1003)

### FCRA

**FCRA — Fair Credit Reporting Act**. Consumer report access, use and notices. [Primary authority](https://www.ecfr.gov/current/title-12/part-1022/subpart-H) · [FCRA §615](https://uscode.house.gov/view.xhtml?req=granuleid:USC-prelim-title15-section1681m&num=0&edition=prelim)

### E-SIGN

**E-SIGN — Electronic Signatures in Global and National Commerce Act**. Conditions for electronic records and signatures. [Primary authority](https://www.govinfo.gov/content/pkg/USCODE-2024-title15/html/USCODE-2024-title15-chap96-subchapI-sec7001.htm)

### RESPA

**RESPA — Real Estate Settlement Procedures Act**. Settlement services and related disclosures. [Primary authority](https://www.ecfr.gov/current/title-12/part-1024)

### FZD

**FZD — Flood Zone Determination and Flood Insurance**. Flood determinations, notices and insurance. [Primary authority](https://www.ecfr.gov/current/title-12/part-614/subpart-S)

### MLA

**MLA — Military Lending Act**. Protections for covered service members. [Primary authority](https://www.ecfr.gov/current/title-32/part-232)

### AUD

**AUD — Cross-Regime Audit** is an institution policy check of actual results and missing siblings, not a regulation. [Audit policy](https://github.com/dullroar/compliance_poc/blob/2878a0cb6e3abfe352712c4ed22a962b335e15ef/compliance_mcp/auditor/pack/audit-policy.yaml).
