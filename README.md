# Regulation-Driven Compliance Reviewer (Independent Second-Line Proof)

An independent, regulation-driven compliance review system covering **18 federal lending regulatory domains** plus a **Cross-Domain Policy Audit** for a fictional Farm Credit System direct lender (**Demonstration Farm Credit, ACA**).

Every compliance decision is made by **deterministic rules traced directly to pinned regulatory text**—never by AI guesswork. Where AI is used, it plays a strictly bounded supporting role: summarizing verified rule findings into plain language inside automated guardrails that reject invented numbers, dates, or uncited rules.

**Nothing here is legal advice.** All data is fictional. A verification script confirms that each cited quote exists verbatim in its pinned regulatory text; nothing proves that a rule reads the regulation correctly. No lawyer reviewed these specifications.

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

- **Deterministic compliance across 18 regulatory domains + cross-domain audit:** Evaluates loan files against **387 traced requirements** (340 quotes verified verbatim against pinned statutes and CFR text, 9 institution policy rules, and 38 demonstration assumptions), plus a **Cross-Domain Policy Audit** that flags cross-file contradictions (such as mismatched HMDA and HPML rate spreads) and missing domain reviews.
- **"Code decides; AI only explains":** Each domain's evaluator runs deterministically—the same loan facts always yield the same decision ID and outcome. AI is restricted to writing short, guard-checked summaries (at most 80 words per domain; 150 words overall) and falls back to code-written prose if any check fails.
- **Two audiences from one verified record:** Produces both a plain-language **Loan Officer Action Sheet** (*Get / Do / With others*—never asking a borrower to fix an internal bank error) and concise **Examiner Findings** (one line per finding citing exact CFR/U.S.C. paragraphs). See [sample_loan_narrative.md](sample_loan_narrative.md) for a live generated example.
- **Proof that "all tests green" is not enough:** In December 2026, after every quote check and traceability check passed across all 18 domains, an independent read-the-law-first audit probed the evaluators—and **zero domains passed clean**. It surfaced **65 wrong answers, 65 omitted duties, and 146 wording/citation faults**, each converted into a permanent regression test ([December 2026 audit report](docs/audit-2026-12.md)).
- **Day-1 project kickoff agenda:** Captures **150 open questions** (down from 223 after audit), pre-sorted by decision owner (**Institution**, **Counsel**, or **Vendor**), so a real project starts with decisions instead of paying for months of vendor discovery ([kickoff package](docs/kickoff.md)).

## Scope: 18 regulatory domains + cross-domain audit

Covers origination compliance across Farm Credit–specific rules (**ELIG, TERR, LLIM, BRR, CEV, YBS, HVCRE**) and federal lending rules (**TRID, ATR/QM, HPML, ECOA, VMI, HMDA, FCRA, E-SIGN, RESPA, FZD, MLA**), plus the **Cross-Domain Policy Audit** (`auditor`). Funds pricing, loan servicing, and general ledger accounting are out of scope. See the [Shared 18-Domain Directory](https://github.com/dullroar/rdd-foundation/blob/main/docs/coverage.md) for primary federal authorities and [specs/regimes/](specs/regimes/README.md) for each domain specification.

## Where to go next

| If you are… | Read this next |
| --- | --- |
| **An executive or sponsor** | Start with the primary showcase in [reg-driven-los-poc](https://github.com/dullroar/reg-driven-los-poc) and the [RDD White Paper](https://github.com/dullroar/rdd-playbook/blob/main/playbook/white-paper.md) |
| **A compliance officer, risk manager, or examiner** | [December 2026 independent audit report](docs/audit-2026-12.md), [sample review report](sample_loan_narrative.md), and [traceability matrix](docs/traceability.md) |
| **A project sponsor or RFP/vendor lead** | [Kickoff package: 150 pre-sorted open questions](docs/kickoff.md) and [four-repository suite guide](docs/suite.md) |
| **A developer or technical evaluator** | **[GETTING_STARTED.md](GETTING_STARTED.md)** (installation, Docker offline checks, CLI batch/chat usage, LLM provider setup, builders, benchmarks, and API/JSON contracts), [docs/regimes.md](docs/regimes.md), and [docs/design/](docs/design/README.md) |

## License

MIT. See [LICENSE](LICENSE).
