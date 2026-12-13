---
gist: "Read me when: a plan, a step or an open question needs a decision of the owner and the owner is not at hand, or you must choose between a wider product and a clearer specification."
---

# Standing decisions of the owner

These decisions hold across plans. Each has its date. A plan records its own decisions in its `reference/owner-decisions.md`.

- 2026-12-09 — **The purpose.** This repository and the loan origination proof of concept (`reg-driven-los-poc`) are demonstrations of regulation-driven development. The product is specifications, tests, the traceability file and the open questions, for the start of a project (see [docs/kickoff.md](../docs/kickoff.md)). When a step must choose between a wider product and a clearer specification, it chooses the specification.
- 2026-12-09 — **Out of scope:** funds pricing, loan servicing and the general ledger. A rule that needs one of them takes the value as a fact of the case, or is out of scope.
- 2026-12-09 — **The legal reading is not proven, and each document says so plainly.** No lawyer reviewed a specification or an audit.
- 2026-12-09 — The LangGraph engine stays as an option. No stop for human review in the graph.
- 2026-12-10 — **An open regime question does not block the work.** "Do your best and decide; a wrong call is a later bug fix."
- 2026-12-11 — **The audience is an examiner first.** A text for an examiner names the paragraph, the fact of the record and the result. See [narrative-and-request-size.md](./narrative-and-request-size.md).
- 2026-12-11 — **How to decide a question that is left open.** The owner accepted each default of plan `regaudit` and gave the rest to the plan author: decide from the regulation text and from trusted sources. Trusted sources are federal sites (the eCFR, the Federal Register, the agencies), the Farm Credit Administration, Farm Credit System institutions (the Farm Credit Council, the banks, the associations), and legal review sites. Record the decision with its sources and the words "counsel must confirm". Such a decision can replace an owner decision of an earlier date when the sources support it.
- 2026-12-11 — **Claude only**, for the plan agents and for live checks. See [claude-only-testing.md](./claude-only-testing.md). Cost does not limit a plan run. The spending rules of `AGENTS.md` for provider API calls stay (USD 20 for each provider, with the ledger).
- 2026-12-12 — **The plans are model-neutral.** On a usage limit a plan agent step may go to Codex; live checks stay Claude. See [claude-only-testing.md](./claude-only-testing.md).
- 2026-12-13 — **The `regaudit` live check runs on OpenAI `gpt-6-luna`**, because the Anthropic API has no funds. The OpenAI spending rules and ledger of `AGENTS.md` apply. See [claude-only-testing.md](./claude-only-testing.md).
- 2026-12-11 — The state after plan `regaudit` is release 1.0.0. The owner sets the tag.
- 2026-12-11 — The audit of `reg-driven-los-poc` comes later, after the plan that is active there. Do not change that repository from here.
