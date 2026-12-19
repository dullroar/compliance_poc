# Regulation-Driven Compliance Reviewer (Independent Second-Line Proof)

An independent, regulation-driven compliance review system covering **18 federal lending regulatory domains** plus a **Cross-Domain Policy Audit** for a fictional Farm Credit System direct lender (**Demonstration Farm Credit, ACA**).

Every compliance decision is made by **deterministic rules traced directly to pinned regulatory text**—never by AI guesswork. Where AI is used, it plays a strictly bounded supporting role: summarizing verified rule findings into plain language inside automated guardrails that reject invented numbers, dates, or uncited rules.

Can a reviewer explain which evidence supports a rule outcome for this particular loan? The loan origination system records the loan and its operational decision. This independent reviewer evaluates available cases and keeps unsupported and missing checks visible. A loan officer receives actions. An examiner receives findings and provenance. The institution retains responsibility for loan decisions and compliance sign-off.

**Nothing here is legal advice.** All data is fictional. A verification script confirms that each cited quote exists verbatim in its pinned regulatory text; nothing proves that a rule reads the regulation correctly. No lawyer reviewed these specifications. The [issue ledger](docs/rdd-issues.md) records the remaining legal questions for counsel review.

## Why we are here

Most compliance reviews happen too late—when an examiner pulls loan files after go-live and issues Matters Requiring Attention (MRAs). Regulation-Driven Development (RDD) treats those exact regulatory obligations and MRA failure patterns as executable **requirements** *before* a project starts.

This four-repository suite grew out of two LinkedIn articles and an initial 225-item requirements inventory:

- **Article 1:** [Why I Have Learned to Love "The Regs"](https://www.linkedin.com/pulse/why-i-have-learned-love-regs-jim-lehmer-t6qhc/) — *"Don't say 'Regulations' anymore. Say 'Requirements.'"*
- **Article 2:** [Getting Specs From "The Regs"](https://www.linkedin.com/pulse/getting-specs-from-regs-jim-lehmer-lenjc/) — Deriving 225 initial LOS requirements across 15 business capabilities before kickoff.
- **Origin Gist:** [Initial 225-Item Regulatory Requirements Inventory](https://gist.github.com/dullroar/52eb08c42e9eead4e39e08e4fe37d2dd)

## The four-repository RDD suite

| Repository | Role in the Suite | Start Here If You Want To… |
| --- | --- | --- |
| **[reg-driven-los-poc](https://github.com/dullroar/reg-driven-los-poc)** *(Primary Showcase)* | Working Loan Origination System built from regulatory requirements | See RDD working end-to-end across 11 lending roles, screens, hard-stop controls, and audit trails |
| **[rdd-playbook](https://github.com/dullroar/rdd-playbook)** | The methodology, templates, and lessons learned | Understand the business case, build order, result vocabulary, and how to run RDD on a real program |
| **[rdd-foundation](https://github.com/dullroar/rdd-foundation)** | Shared library of pinned regulatory texts and lender policy decisions | See how law, official interpretations, and institution policy stay separated and dated |
| **[compliance_poc](https://github.com/dullroar/compliance_poc)** *(You are here — Supporting Proof)* | Independent compliance reviewer across 18 regulatory domains | See how deterministic rules, adversarial audits, and two-audience reports catch silent compliance gaps |

## What this proof demonstrates

- **Deterministic compliance across 18 regulatory domains + cross-domain audit:** Evaluates loan files against **390 traced requirements** (343 quotes verified verbatim against pinned statutes and CFR text, 9 institution policy rules, and 38 demonstration assumptions), plus a **Cross-Domain Policy Audit** that flags cross-file contradictions (such as mismatched HMDA and HPML rate spreads) and missing domain reviews.
- **"Code decides; AI only explains":** Each domain's evaluator runs deterministically—the same loan facts always yield the same decision ID and outcome. AI is restricted to writing short, guard-checked summaries (at most 80 words per domain; 150 words overall) and falls back to code-written prose if any check fails.
- **Two audiences from one verified record:** Produces both a plain-language **Loan Officer Action Sheet** (*Get / Do / With others*—never asking a borrower to fix an internal bank error) and concise **Examiner Findings** (one line per finding citing exact CFR/U.S.C. paragraphs). See [sample_loan_narrative.md](sample_loan_narrative.md) for a live generated example.
- **Proof that "all tests green" is not enough:** In December 2026, after every quote check and traceability check passed across all 18 domains, an independent read-the-law-first audit probed the evaluators—and **zero domains passed clean**. It surfaced **65 wrong answers, 65 omitted duties, and 146 wording/citation faults**, each converted into a permanent regression test ([December 2026 audit report](docs/audit-2026-12.md)).
- **Day-1 project kickoff agenda:** Captures **150 open questions** (down from 223 after audit), pre-sorted by decision owner (**Institution**, **Counsel**, or **Vendor**), so a real project starts with decisions instead of paying for months of vendor discovery ([kickoff package](docs/kickoff.md)).

## Paired review example

A recorded booked March fixture carries a December APOR observation forward as an explicitly synthetic assumption. Under that assumption, LOS and the independent HPML spread result agreed. The separate HPML/YBS fixture uses another synthetic loan. The scenario assumptions and scope are documented with the issue evidence and dated policy decisions. [Assumptions and limits](docs/rdd-demo-assumptions.md) · [Issue evidence](docs/rdd-issues.md) · [Lender decisions](plans/archive/rdd-review/reference/lender-decisions.md) · [Regulatory decisions](plans/archive/rdd-review/reference/regulatory-decisions.md)

The [Foundation release](https://github.com/dullroar/rdd-foundation) supplies the shared directory and settings. The LOS [executive overview](https://github.com/dullroar/reg-driven-los-poc/blob/main/docs/executive-overview.md) and [editable briefing](https://github.com/dullroar/reg-driven-los-poc/blob/main/docs/executive-briefing.pptx) are present in a local LOS integration revision. These cross-repository publication links are pending until the LOS branch is released. [Setup and offline smoke](GETTING_STARTED.md) contains the operational commands.

## Scope: 18 regulatory domains + cross-domain audit

Covers origination compliance across Farm Credit–specific rules (**ELIG, TERR, LLIM, BRR, CEV, YBS, HVCRE**) and federal lending rules (**TRID, ATR/QM, HPML, ECOA, VMI, HMDA, FCRA, E-SIGN, RESPA, FZD, MLA**), plus the **Cross-Domain Policy Audit** (`auditor`). Funds pricing, loan servicing, and general ledger accounting are out of scope. See the [Shared 18-Domain Directory](https://github.com/dullroar/rdd-foundation/blob/main/docs/coverage.md) for primary federal authorities, the [compliance review directory](docs/rdd-directory.md) for what each review checks, and [specs/regimes/](specs/regimes/README.md) for each domain specification.

## Where to go next

| If you are… | Read this next |
| --- | --- |
| **An executive or sponsor** | Start with the primary showcase in [reg-driven-los-poc](https://github.com/dullroar/reg-driven-los-poc) and the [RDD White Paper](https://github.com/dullroar/rdd-playbook/blob/main/playbook/white-paper.md) |
| **A compliance officer, risk manager, or examiner** | [December 2026 independent audit report](docs/audit-2026-12.md), [sample review report](sample_loan_narrative.md), and [traceability matrix](docs/traceability.md) |
| **A project sponsor or RFP/vendor lead** | [Kickoff package: 150 pre-sorted open questions](docs/kickoff.md) and [four-repository suite guide](docs/suite.md) |
| **A developer or technical evaluator** | **[GETTING_STARTED.md](GETTING_STARTED.md)** (installation, Docker offline checks, CLI batch/chat usage, LLM provider setup, builders, benchmarks, and API/JSON contracts), [docs/regimes.md](docs/regimes.md), and [docs/design/](docs/design/README.md) |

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

## License

MIT. See [LICENSE](LICENSE).
