# Getting started

Use synthetic data. The offline checks below do not start an agent server or call a model provider. A live provider or hosted tool requires separate authorization, the provider guards in [AGENTS.md](AGENTS.md), and the applicable cost and data controls. Do not put credentials or loan facts into tracked files or logs.

## Set up the offline environment

Use Python 3.12 and a virtual environment. The default requirements include pinned MCP constraints; they do not lock every transitive dependency. To reproduce a known environment, retain an operator-reviewed wheelhouse and version inventory. A first installation without a wheelhouse needs package network access.

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/import_rdd.py --check
python scripts/project_rdd.py --check
PYTHONPATH=tests python -m unittest -v test_review_dispatch.DispatchTests.test_current_hpml_scoped_and_missing_proof
```

For a prepared wheelhouse, replace the install command with `python -m pip install --no-index --find-links "$WHEELHOUSE" -r requirements.txt`. Populate and review the wheelhouse separately; this command makes no package network request. The smoke test evaluates a synthetic case and checks the current installed release. It does not launch the A2A fan-out or a provider. The wider offline suite is `python -m unittest discover -s tests -v` with no `RUN_LIVE_*` flags.

## Bounded ECOA notice clock

For an offline, explicitly selected completed-approval timing check, pass a
synthetic canonical ECOA case on standard input:

```bash
python -m compliance_mcp.ecoa.current_cli --current-clock < synthetic-ecoa-case.json
```

For example, the input file can hold this synthetic case:

```json
{
  "application_received_date": "2026-10-07",
  "application_complete_date": "2026-10-07",
  "decision_date": "2026-10-08",
  "decision_type": "approved_as_requested",
  "business_credit": false,
  "status_inquiry": {"contemplated": false},
  "notice": {"sent": true, "date": "2026-11-06"}
}
```

The command requires `--current-clock`, reads at most the review wire limit,
and makes no model or network call. It selects the recorded completed
application date, not the review date. The installed source row covers only
2026-10-07. It currently supports a sent approval notice for non-business
credit with recorded chronological events and no status-inquiry exception.
Other cases and dates return `unavailable`; malformed input or an active trace
exits nonzero with a sanitized error. The response contains the selected native
rule and its message, source row, release identity and decision ID. It is not
an evaluation of the other ECOA duties. Keep the case and output private.

## Bounded D01 prompt-notice policy

The separate D01 screen compares recorded completion, decision and written
dispatch acts with the fictional lender’s dated operating targets. It does not
evaluate Regulation B or Part 617 legal notice timing. It requires explicit
opt-in and does not call a provider:

```bash
python -m compliance_mcp.ecoa.current_cli --prompt-policy <<'JSON'
{"application_complete_date":"2027-03-03","decision_date":"2027-03-18","dispatch_date":"2027-03-18","review_date":"2027-03-18","notice_sent":true,"notice_written":true}
JSON
```

The reader selects the released rows at the relevant event dates. Missing,
conflicting or pre-adoption acts and unsupported policy values return
`unavailable`. Next-day dispatch requires escalation; later dispatch is routed
for review. The separate legal clock and actual notice delivery remain separate.

## Bounded LLIM source-date screen

The offline LLIM screen reads a canonical native LLIM case and a separate
recorded-evidence object. Invoke it explicitly:

```bash
python -m compliance_mcp.llim.current_cli --current-limit < synthetic-llim-request.json
```

The request has `case` and `evidence` objects. Evidence supplies the portfolio
as-of date, an explicit completeness attestation, the reported existing total,
and opaque `ref-...` portfolio/base references and versions. The reader
checks those values against nonempty recorded obligations, the prior month-end
base date and the authenticated source row. It returns the native limit rule
with `portfolio_completeness: attested_not_independently_verified`. Related
borrowers, exclusions, mergers and other complex cases remain unavailable.

The released 15% source row is applicable only on its selected source date;
in particular, the 2026-12-07 row does not establish a March 2027 legal limit.
The internal 10% warning is not evaluated by this screen. No provider is called.

## Conditional MLA MAPR comparison

The offline MLA screen compares a separately documented, precomputed closed-end
MAPR with the selected source-date ceiling. It does not decide whether the
credit or borrower is covered, establish a safe harbor, calculate charges, or
verify the submitted MAPR. The comparison accepts an exact decimal string with
at most six integer and nine fractional digits and requires opaque evidence references:

```bash
python -m compliance_mcp.mla.current_cli --current-mapr <<'JSON'
{"obligation_date":"2026-12-07","review_date":"2026-12-07","credit_type":"closed_end","mapr":"36","mapr_basis":"documented_computed_mapr","mapr_ref":"ref-mapr","mapr_version":"ref-v1"}
JSON
```

The installed 36% source snapshot covers 2026-12-07 only. A March 2027
obligation remains unavailable; the fictional-lender D24 policy and legal
covered-person evidence require their own dates and proofs. This command does
not call a provider.

## Paired review and limits

LOS starts a bounded local reviewer only when a permitted user requests a review. Configure the absolute Compliance checkout and Python paths in the LOS process as `RDD_REVIEW_ROOT` and `RDD_REVIEW_PYTHON`. The installed Foundation bundle and configuration must match in both checkouts. The request selects the actual case and contains scoped evidence; the command does not accept caller-supplied paths or a role override. See the [suite guide](docs/suite.md) and [synthetic assumptions](docs/rdd-demo-assumptions.md). Missing, unavailable or differently scoped inputs stay visible and are not passes. The synthetic March mode uses named assumptions; it is not a claim about a published future observation.

The older CLI, A2A launcher, optional LangGraph engine and narration examples below are separate from that offline smoke test. They may start services or call providers. Do not run provider examples without explicit authorization. To diagnose the paired path, first check the two executable paths, installed lock and source dates; rerun only after resolving a mismatch. A disconnected reviewer leaves the LOS review unavailable.

## Installed release and evidence boundaries

This checkout's `suite.lock.json` identifies Foundation contract **1.1**.
The release checks authenticate the installed bundle and projections. The
[joined issue ledger](docs/rdd-issues.md) records which behaviors have evidence
and which issues remain open for further review. The [lender decisions](plans/archive/rdd-review/reference/lender-decisions.md)
and [regulatory decisions](plans/archive/rdd-review/reference/regulatory-decisions.md)
record the adopted policy, synthetic assumptions and dated source windows.

The offline smoke test below runs a local child process for both roles. It
exercises the native YBS route and checks the shared evidence commitments.

```bash
PYTHONPATH=tests python -m unittest -v test_review_process.ReviewProcessTests.test_both_roles_use_real_native_ybs_and_equal_commitments
```

To render the expandable roster in a standalone Markdown report, call
`compliance_common.templates.report.build_report(results, include_directory=True)`
with the assembled role results. The roster includes the requested domains and
their primary authority links. The renderer uses local data.

## Offline release checks

```bash
python scripts/import_rdd.py --check
python scripts/project_rdd.py --check
python scripts/check_rdd_coverage.py --poc-report
```

Run `python scripts/check_rdd_coverage.py --strict` to verify the reconciled inventory and its supporting receipts. The native issue ledger records the remaining legal and case-evidence questions. The following sections describe setup and optional operator workflows.

## Setup

```bash
pip install -r requirements.txt
```

### Offline checks in Docker

Run from a Git checkout on Linux or WSL with Bash, GNU tar, and access to a
Docker daemon that runs Linux containers. The build needs access to the base
image and Python package registries. It installs `requirements.txt` with the
existing `requirements-mcp.lock` constraints and pins the Anthropic SDK to the
version that supports the suite's `httpx` test transport.

```bash
bash scripts/test_docker.sh
```

The script builds from the current worktree contents of files in the Git
index, including staged new files. It works in a linked Git worktree.
It runs the context checks and the offline Python suite, including MCP stdio,
as a normal container user. It uses synthetic fixtures, a temporary output
directory and an isolated network. The gate needs no API credentials, Ollama,
GPU or FUSE device.

To build a standalone image from a clean checkout, run:

```bash
docker build -t compliance-poc .
```

To run the migration plan, install `ralph-looper` and run these commands from
the repository root on the plan's base branch:

```bash
ralph-looper --repo "$PWD" --plan ralphify --agent codex
ralph-looper --repo "$PWD" --plan ralphify --status
```

## Deterministic evaluators (MCP tools)

| Domain | Tool | Canonical input in the loan payload | Pack |
|---|---|---|---|
| YBS | `ybs_evaluate` | `ybs_case` | `compliance_mcp/ybs/pack/` |
| HPML | `hpml_evaluate` | `hpml_case` | `compliance_mcp/hpml/pack/` |
| TRID | `trid_evaluate` | `trid_case` | `compliance_mcp/trid/pack/` |
| HMDA | `hmda_evaluate` | `hmda_case` | `compliance_mcp/hmda/pack/` |
| ECOA | `ecoa_evaluate` | `ecoa_case` | `compliance_mcp/ecoa/pack/` |
| VMI | `vmi_evaluate` | `vmi_case` | `compliance_mcp/vmi/pack/` |
| FZD | `fzd_evaluate` | `fzd_case` | `compliance_mcp/fzd/pack/` |
| HVCRE | `hvcre_evaluate` | `hvcre_case` | `compliance_mcp/hvcre/pack/` |
| ATR | `atr_evaluate` | `atr_case` | `compliance_mcp/atr/pack/` |
| RESPA | `respa_evaluate` | `respa_case` | `compliance_mcp/respa/pack/` |
| MLA | `mla_evaluate` | `mla_case` | `compliance_mcp/mla/pack/` |
| FCRA | `fcra_evaluate` | `fcra_case` | `compliance_mcp/fcra/pack/` |
| E-SIGN | `esign_evaluate` | `esign_case` | `compliance_mcp/esign/pack/` |
| Borrower rights | `brr_evaluate` | `brr_case` | `compliance_mcp/brr/pack/` |
| Eligibility | `elig_evaluate` | `elig_case` | `compliance_mcp/elig/pack/` |
| Territory | `terr_evaluate` | `terr_case` | `compliance_mcp/terr/pack/` |
| Collateral evaluation | `cev_evaluate` | `cev_case` | `compliance_mcp/cev/pack/` |
| Lending limit | `llim_evaluate` | `llim_case` | `compliance_mcp/llim/pack/` |

The specification of each regime, with what it does not decide, is `specs/regimes/<key>.md`. The auditor has its own
tool, `auditor_evaluate`, and its own specification.

Every domain agent is narrative-only and tool-backed. All packs are `draft_engineering_review`: the rule content is
cited to the pinned eCFR text (and, for statutes, the 2024 United States Code), but compliance must review it before
reliance. Scope of some evaluators, and what they deliberately leave to the reviewer:

- **HMDA (12 CFR part 1003):** coverage (institution, 1003.3(c) exclusions, agricultural / business-purpose judgments,
  volume thresholds); action-taken chronology; the rate spread **recomputed as APR minus the same APOR evidence HPML uses**;
  partial-exemption eligibility (1003.3(d)); and **all 38 LAR items of 1003.4(a)**, each with its own applicability (from
  `lar_context` facts), presence and value checks: the ULI and its Appendix C check digit, the Appendix B ethnicity / race / sex
  categories, the five-entry maximum and the visual-observation rules, location and census-tract conditions, and the Regulation Z
  disclosure-based items. An undetermined agricultural or business purpose yields `Potentially Covered`, never a guess. Value domains
  come from the regulation and Appendices B and C only; the FFIEC Filing Instructions Guide code lists are not scriptable and are not
  pinned.
- **ECOA / Regulation B (part 1002):** adverse-action definition, 30-day and 90-day notification deadlines, notice
  content and the specific-reasons standard, incompleteness notices, notice to the primary applicant, marital-status
  inquiry limits, spousal signature, age and public-assistance use. It never decides that discrimination occurred.
- **VMI (12 CFR 1002.13):** whether monitoring information must be *requested* (purchase/refinance of a 1-4 unit
  principal-residence dwelling secured by it), each of ethnicity / race / sex / marital status / age, declination notes,
  observation-or-surname notes, the applicant disclosure. Firewall and non-use rules are marked `institution_policy`.
- **FZD (FCA 12 CFR part 614 subpart S):** determination form use/retention, designated-loan test, required amount
  (lesser of balance and maximum available), policy acceptability, notice of special flood hazards, escrow and its
  exceptions, force placement after 45 days. It never makes a flood-zone determination.
- **HVCRE (12 CFR 628.2):** the three-prong test and every exclusion, including the 15% capital exclusion arithmetic;
  loans made before 2025-01-01 are not HVCRE. The Appendix A LTV limit is *not* pinned and is a supplied input.

Interpretations flagged for compliance review: TRID holiday calendar (Saturday holidays not shifted), FZD "reasonable
time" notice (delivered on a date before the transaction; same day is Review Required), and the VMI firewall rules.

HPML covers 12 CFR 1026.35 coverage (APR vs APOR spread by lien position, with `Decimal`
arithmetic) plus the escrow and appraisal obligations. APOR is supplied with its source
(`apor_reference`); the pack pins the regulation text and FHFA one-unit baseline limits, and
requires `applicable_conforming_limit` for first liens above the baseline. APOR is supplied per case and recorded
as evidence by `python -m intake.apor loan.json --write`; sources, caveats and the legacy tables: [`compliance_mcp/hpml/pack/APOR.md`](compliance_mcp/hpml/pack/APOR.md). Exemption
eligibility is a documented input fact, never inferred. `sample_loan.json` carries both
canonical cases.

TRID covers 12 CFR 1026.19(e)/(f): Loan Estimate within 3 creditor business days of application and
7 business days before consummation, Closing Disclosure 3 business days before consummation (mail and
electronic delivery presumed received 3 business days after delivery; an earlier receipt counts only when the case records evidence of it, TRID-F01), a new wait after APR/product/prepayment-penalty
changes, and zero/10% good-faith tolerances with the 60-day refund cure. Both Regulation Z business-day
definitions are implemented (`compliance_common/calendar.py`). The holiday calendar takes each holiday on its
own date (a Saturday holiday is not moved to Friday); compliance should confirm that reading.

## Builder agents (rebuild only what a rule change touches)

Two builder agents generate the evaluators and the narrative-only agents:
`builders/mcp_builder.md` (writes `compliance_mcp/<domain>/` and its tests) and
`builders/agent_builder.md` (writes `prompts/<key>.md`; the shared Output Contract in
`builders/narrative_contract.md` is injected verbatim by the harness).

They do not browse. [`builders/sources.yaml`](builders/sources.yaml) is the registry of canonical
Federal sources per domain (eCFR sections, FHFA, ...) plus spec sites; the harness fetches them
at build time and compares a hash of the normalized text with `builders/sources.lock.yaml`:

```bash
python -m builders.build check                  # what changed upstream? (writes nothing)
python -m builders.build run --domain trid      # stage proposed files under builds/ for review
python -m builders.build run --domain trid --apply --provider anthropic
python -m builders.build lock --domain trid     # accept current upstream text as reviewed
```

Only domains with a changed (or new) source are rebuilt, and only the components that actually
changed get a version bump (pack, evaluator, agent prompt are versioned independently). `--apply`
runs the domain's tests and rolls everything back on failure. Code, not the LLM, decides what
changed, which paths may be written (`compliance_mcp/<domain>/**` except `pack/sources/`, the
domain's tests, `prompts/<key>.md`), and what the new version numbers are. Sources that cannot be
fetched by script (e.g. the FFIEC APOR page, which blocks bots) are reported as `manual`. For local
models set `OLLAMA_NUM_CTX` large enough for the builder prompts, or use a remote model.

The builders take rule IDs and citations from the regime specification. A builder does not emit a rule that the
specification lacks: it proposes an issue entry. A build with the Anthropic API needs a reservation
(`--reservation-id`, see `scripts/anthropic_cost_estimator.py`). A local Ollama model needs none. No other provider is
covered. Two commands make no model call:

```bash
python -m builders.build body --domain mla --file body.md   # put a prompt body through the build guards
python -m builders.build verify-prompts                     # check each prompt against its specification
```

## Deterministic evaluator contract (YBS is the reference)

Every domain agent, and the auditor over the other agents' results, follows the same runtime contract: the agent calls its
evaluator's MCP tool (stdio server `python -m compliance_mcp.<domain>.server`), the harness pins the arguments to the canonical
case in the payload, code assembles the result, and a narrative the model adds is verified before it is used. A payload without
the canonical case yields `Unable To Determine` with no model call. `tests/test_agent_parity.py` proves this for every role in
`agents.yaml` offline: direct evaluation, in-process MCP, stdio MCP and an A2A task return the same decision id and classification,
in both tool modes, with the guard and fallback behavior. The auditor's input is the other agents' results rather than a
`<domain>_case`, and the narrative agent is prompt-only (no tool, decision or guard); neither is required to look like a domain.
The pilot section below describes YBS specifically. All packs, including YBS, are `draft_engineering_review` and need
compliance review before reliance; passing these tests is not compliance approval.

### YBS specifics

The YBS agent is narrative-only. It calls the `ybs_evaluate` MCP tool, which is the
authority for eligibility, thresholds, rule outcomes, and missing-fact status. The
harness pins the tool arguments to the `ybs_case` in the loan payload (the model cannot
alter facts), and `compliance_common/assemble.py` builds the result from the decision
record plus the model's prose. Decision-owned fields the model emits are stripped and
reported in `narrative_guard`. Results carry `decision` (the record), `tool_calls`, and
`narrative_guard`. Tool-backed agents declare `Tool:` in their prompt header. Use a canonical `ybs_case` object (see
[`sample_ybs_case.json`](sample_ybs_case.json)) inside a normal loan payload:

```json
{
  "case_information": {"case_id": "YBS-DETERMINISTIC-2026-001"},
  "ybs_case": {"evaluation_date": "2026-06-01", "subjects": []}
}
```

The canonical input and decision-record contracts live in
`compliance_mcp/ybs/pack/input.schema.json` and
`compliance_mcp/ybs/pack/decision-record.schema.json`. The evaluator is also an
MCP stdio server (`python -m compliance_mcp.ybs.server`, tool `ybs_evaluate`);
Versions are
inside the code (`EVALUATOR_VERSION`) and pack manifest, not file or directory names.

The YBS pack is marked `draft_engineering_review`. Its numeric
thresholds and entity-attribution method are explicit institution-pilot policy,
not claims that 12 CFR §614.4165 supplies those values. The dated eCFR snapshot
and provenance manifest are under `compliance_mcp/ybs/pack/`.
Canonical entity inputs now distinguish an organization, trust, successor, and
reorganization; trusts require trustee and controlling-person attribution, while
successors and reorganizations require documented attribution. Narrative input
and legacy `ybs_information` remain usable for discussion but produce `Unable To
Determine` until a canonical case is supplied.

The default suite runs deterministic fixtures, schema/source-manifest checks,
and Anthropic/Ollama/OpenAI/MCP contract parity with local fakes, including a registry-driven check of every role over
direct, in-process MCP, stdio MCP and A2A. The opt-in Gemma test
runs the full YBS prompt twice and asserts that the authoritative deterministic
decision ID and classification replay identically; model prose is not assumed
to be byte-identical. See [YBS_CHANGE_CONTROL.md](YBS_CHANGE_CONTROL.md) for
required review paths and the GitHub branch-protection setting that activates
the included CODEOWNERS rules.

Run the offline test suite with:

```bash
python3 -m unittest discover -s tests -v

# Requires a running local Ollama with gemma4:26b; runs the YBS prompt twice.
RUN_LIVE_OLLAMA_TESTS=1 python3 -m unittest tests.test_ybs_gemma_integration -v
```

Create a `.env` file in this directory:

```
COMPLIANCE_PROVIDER=anthropic
ANTHROPIC_API_KEY=sk-ant-...
# Optional — defaults to claude-haiku-5-5
# COMPLIANCE_MODEL=claude-haiku-5-5
```

For Ollama running in the same WSL environment:

```
COMPLIANCE_PROVIDER=ollama
# Optional — defaults to gemma4:26b
# COMPLIANCE_MODEL=gemma4:26b
OLLAMA_BASE_URL=http://localhost:11434
# Optional; local models can take a while on their first request
OLLAMA_TIMEOUT=300
```

No Ollama Python package or API key is required. Make sure `ollama serve` is
running and that the selected model appears in `ollama list`.

### Optional OpenAI runtime narrator

OpenAI is an optional runtime narrator provider; Anthropic remains the default.
Choose and record a model explicitly—there is no repository-wide OpenAI model
default. Install the normal requirements, then keep these values in an
untracked `.env` file or the process environment:

```
COMPLIANCE_PROVIDER=openai
COMPLIANCE_MODEL=<approved OpenAI model identifier>
OPENAI_API_KEY=<OpenAI API key>
# Optional: request timeout in seconds (default 60) and SDK retry count (default 2)
# OPENAI_TIMEOUT=60
# OPENAI_MAX_RETRIES=2
```

For a global replacement of the locally started agent backends, use the
environment above with a synthetic fixture first:

```bash
python -m orchestrator.cli batch sample_loan.json --spawn-local
```

OpenAI API use is billed separately from a ChatGPT subscription. Select a model
only after the owner has approved the cost, quality, and data-handling scope.
Start with synthetic or de-identified cases; a real record requires explicit
owner authority and the applicable data-handling review. The provider sends
`store: false` to the Responses API where supported, but that application
setting is not a substitute for an approved data-handling decision.

The approved synthetic YBS smoke-test plan has a separate, opt-in gate:

```bash
RUN_LIVE_OPENAI_TESTS=1 python3 -m unittest discover -s tests -p test_openai_live_smoke.py -v
```

It uses `gpt-6-luna`, the repository's synthetic YBS fixture, an in-process A2A
transport and real MCP evaluator. It sends the fixture, YBS prompt and generated
decision record (with its authorities) to the OpenAI API. It limits each
cycle to six Responses requests and reserves against a cumulative $20 budget in
`plans/archive/openai-smoketest/runs.jsonl` before making requests. Unknown usage retains
its reservation. The ledger is tracked as plan evidence and must be preserved across
runs; deleting or replacing it defeats the cumulative budget check. Recheck
pricing and update its checked date and rates before running on a later day.
Normal test discovery skips the live gate unless explicitly enabled.

Two further opt-in gates run the whole registry (all 18 domain roles, the auditor and
the narrative role, in the model-directed and seeded phases) on the synthetic sample
loan and report per-role cost, latency and narrative sources. One run is limited to
135 requests for Anthropic and 116 for OpenAI. Each request is limited to 100,000
bytes, with no larger bound for any role. A model request holds a narration view of the
decision record, not the full record: a finding rule with its message and its authorities,
each other rule with its ID and outcome only, the missing facts, and the classification, the
result and the status. The full record stays in the result and in the logs. The reservation ceiling of one run is USD 7 for Anthropic and USD 8 for OpenAI:

```bash
RUN_LIVE_ANTHROPIC_PARITY=1 python3 -m unittest discover -s tests -p test_anthropic_live_parity.py -v
RUN_LIVE_OPENAI_PARITY=1 python3 -m unittest discover -s tests -p test_openai_live_parity.py -v
```

Each reserves its worst case first and then runs through a guarded client (no SDK
retries, a finite timeout, request and input-size caps, a model/tool/format
allow-list). Anthropic spend is tracked in `usage/anthropic-api-ledger.jsonl`, which
needs an owner-confirmed baseline recorded with
`scripts/anthropic_cost_estimator.py baseline`; OpenAI shares the ledger above. Both
ledgers are append-only plan evidence, and each gate must be preceded by a rate and
date recheck. Results and tolerated findings are in `plans/archive/live-parity/results.md`.
Normal discovery skips both.

For a mixed-provider run, copy `agents.yaml` to an untracked local file, retain
every existing entry, and change only the narrator roles. Do **not** set
`COMPLIANCE_PROVIDER=openai` for this mode: it would select OpenAI for entries
without their own provider. `seeded` is the preferred remote-narrator mode
because code obtains the canonical decision record before the remote model
receives it:

```yaml
# local/openai-narrators.yaml — copied from agents.yaml; excerpt only
agents:
  auditor:
    url: "http://127.0.0.1:9108/"
    provider: openai
    model: <approved OpenAI model identifier>
    tool_mode: seeded
  narrative:
    url: "http://127.0.0.1:9109/"
    provider: openai
    model: <approved OpenAI model identifier>
    tool_mode: seeded
```

```bash
python -m orchestrator.cli batch sample_loan.json \
  --config local/openai-narrators.yaml --spawn-local \
  --provider ollama --model gemma4:26b
```

This sends only `auditor` and `narrative` to OpenAI; the other copied agent
entries use the selected Ollama provider and model. To retain another provider
instead, replace the final `--provider` and `--model` values accordingly.

---

## CLI Usage

Every agent is an A2A server listed in [`agents.yaml`](agents.yaml) (URL, and
optionally provider/model). Local URLs are started by the CLI; remote URLs are
used as-is, so a local Ollama agent and a remote Claude agent can sit side by side.

### Run the agents

```bash
# Start all local agents and leave them running (Ctrl-C to stop)
python -m orchestrator.cli serve --provider ollama --model gemma4:26b
```

### Batch mode — agents run concurrently, then the auditor

```bash
# Against agents that are already running
python -m orchestrator.cli batch sample_loan.json

# Start the local agents just for this run (provider/model apply to them)
python -m orchestrator.cli batch sample_loan.json --spawn-local --provider ollama --model gemma4:26b

# Save JSON results and a Markdown narrative report
python -m orchestrator.cli batch sample_loan.json --json-out results.json --narrative-out report.md

# Selected agents only
python -m orchestrator.cli batch sample_loan.json --agents hmda ecoa hpml
```

A failing agent becomes a result with `parse_error` set; it does not stop the batch. The auditor lists it as missing (never as a
pass) and the narrative agent is given the failure, not a blank. If the narrative stage itself fails, the batch JSON is still
saved, no empty report is written, and the command exits 1.

#### Optional LangGraph engine

`--engine langgraph` runs the same batch through LangGraph. Install its packages first with
`pip install -r requirements-langgraph.txt`. With `--checkpoint PATH --run-id ID`, a stopped run can continue with `--resume`.

```bash
python -m orchestrator.cli batch sample_loan.json --engine langgraph --checkpoint runs.sqlite --run-id R1
```

The default engine stays `asyncio`. See [the guide](docs/langgraph-engine.md).

### Chat / REPL mode — interactive session with one agent

Chat runs the agent in-process (the REPL keeps conversation history).

```bash
python -m orchestrator.cli chat hmda --provider ollama --model gemma4:26b
```

REPL commands:
- `exit` / `quit` — end session
- `reset` — clear history, start fresh with same agent
- `history` — print turn count
- `save <filename>` — write full session + last parsed result to JSON

### Local models: serialized calls and settings outside the repo

`agents.yaml` sets two widths. `concurrency: 1` is how many local (Ollama) agent calls run at once; `remote_concurrency: 8` is how
many Anthropic or OpenAI agent calls run at once (the highest clean width of a live ramp, see `plans/archive/parallelize/results.md`; override with
`--remote-concurrency N`, or lower it if a provider rate-limits: that role then fails alone and the batch summary counts it). An agent's
provider is its `provider` entry, else `--provider`, else `COMPLIANCE_PROVIDER`, else anthropic. `--concurrency N` is different: it caps
every agent call at once (`--concurrency 1` forces a serial run) and, alone, sets both widths. The auditor and the narrative role still
run after the domain agents. To repeat the live measurement (needs `ANTHROPIC_API_KEY`, spends about USD 0.20):
`RUN_LIVE_ANTHROPIC_PARALLEL=1 python3 -m unittest discover -s tests -p test_anthropic_live_parallel.py -v`.
The cheapest setting that still passes the quality bar is measured by `python3 -m benchmarks.floor_sweep --dry-run` (offline, no spend;
`--live --provider anthropic` adds two one-request diagnostics, about USD 0.01). The dated result is `plans/archive/tune-ais/floor.md`.
Machine-specific settings (provider, model, `OLLAMA_NUM_CTX`, `OLLAMA_TIMEOUT`, log dir) belong
in files outside the repo, e.g. an env file plus a copy of `agents.yaml` passed with `--config`. The agents spawn the
MCP evaluators themselves over stdio (`python -m compliance_mcp.<domain>.server`), so no MCP registration is needed.
Model choice on an 8 GB GPU: Ollama can use only ~6 GB of it, so set `OLLAMA_NUM_CTX` deliberately. `granite4.1:3b` stays fully
on the GPU up to a 32k context and ran the eight evaluator-backed agents of the 2026 measurement in ~15 s each; `granite4.1:8b` and `gemma4:26b` spill to
the CPU and are several times slower. Agents can use different models (`provider`/`model` per agent in the config), and a stronger
model is worth using for the cross-regime auditor and the narrative report, where small models were weaker.
The Ollama backend logs prompt/output token counts and warns when a prompt fills `OLLAMA_NUM_CTX` (silent truncation).

### Tool in hand, authorities from the record, and tool modes

Every tool-backed prompt opens with `## Your Tool` (call the MCP tool first) and `## Your Role` (a narrator, not an investigator: no
independent research, no remembered law), inserted deterministically by `python -m builders.build prompts` from the tool name and case
key. The regulation text of a narrator comes from the decision record: its `authorities` hold the citation, the quote, the source
hash and the issue date for the rules that it holds. Each result records them as `authorities_given`. A citation that the record does
not have is rejected: one retry, then code writes the text. `agents.yaml` options per agent: `tool_mode: model` (default; the first
Anthropic call is forced to use the tool; otherwise the harness covers a model that does not call it) or `seeded` (the harness makes the
call and presents it as the agent's own first step; use it for small local models, which do not call tools reliably), `templates`
(retired; it has no effect), `include_regulations` (default off; on adds the full pinned text to the prompt, for a comparison run) and
`skip_model_when_not_applicable` (default on).

With `skip_model_when_not_applicable`, a regime that the evaluator finds `Not Applicable`, with no missing fact and no open outcome,
makes no model call in either tool mode. Code writes the narrative, and the result has the narrative source
`deterministic_not_applicable`.

### Response templates: the loan-officer sheet and the examiner findings

Every result carries `response_templates` next to the decision record, both written from the record and the catalog in
`compliance_common/templates/catalog/` (outside every rule pack, so editing a sentence never changes a `decision_id`):

- `loan_officer`: what the customer's file still needs (`needed_from_customer`, short plain sentences; where the applicant may decline,
  it says to ask, that they may decline, and to record the decline) and what to refer to compliance (`refer_to_compliance`: facts about
  what the institution did, reviewer judgments and values that break a rule). A fact about what the institution did is never a customer request.
- `examiner`: one line per finding. The rule ID and the citations point to the requirement, and the line does not explain it. A line
  has the outcome, a message of at most 25 words that says what the record shows, and the action. A regime with more than 12 findings
  groups the `unable_to_determine` findings that only name missing facts into one line. The HMDA register items group by LAR section.
  The loan-officer sheet has the parts "Get" (what to get, from whom, and why), "Do" and "With others".

A model writes one text for a regime: `examiner_narrative`, at most 80 words in two to four sentences. The narrative call asks for
nothing else. The guard checks it (length, sentence count, no number, date or identifier that the record lacks, only the citations of the
record, no contradiction of the result). A narrative that fails drives the single retry, and then code writes it. Code writes
`reasoning` and `data_gaps_followups` from the decision record in each run, and it writes each finding line and the sheet. Each
line's `source` is `code`. The option `templates` is retired: it is accepted, `model` logs one warning, and code is used.

An examiner section for a regime looks like this (an example for the `cev` regime, not a real result):

```text
### Collateral evaluation: Covered (Non-Compliant)

<examiner narrative, at most 80 words, from the model or from code>

- **CEV-APPRAISER-LICENSED** (12 CFR 614.4260(b)(1)) unable to determine: The credential of the appraiser is not recorded. Action: Record the credential, or get an appraisal from a licensed appraiser.
```

Page limits: one printed page holds about 500 words. For `sample_loan.json`, the sheet, the narrative and the finding lines of
one regime are together at most 500 words. For the loan in which every regime fails, the finding lines of one regime are at most
420 words (12 findings or fewer) or 900 words (in all cases), and the sheet is at most 250 words. A section over its limit is never cut:
the result has `over_page: true`. The forms and limits are in [docs/regimes.md](docs/regimes.md#the-forms-of-a-result).
The measurement behind them is in [docs/audit-2026-12.md](docs/audit-2026-12.md) and [docs/design/point-to-the-regulation.md](docs/design/point-to-the-regulation.md).
A report is `batch ... --narrative-out`: code assembles the summary, the results table, the sheets and the findings; the model writes
only the summary, and if it is over 150 words or adds a fact, code writes the summary and the CLI says so.
`OLLAMA_THINK=true` turns on hidden reasoning for models that have it (off by default: it multiplies latency).

### Choosing a local model (accuracy, then speed, then fit)

`python -m benchmarks.model_bench --models ... --agents hpml hmda vmi ecoa --modes seeded` runs the real agents against each model and
records an accuracy score (is the classification stated, are the record's figures recalled correctly, is every missing fact raised, is
anything invented, is the compliance result contradicted), speed (seconds, tokens/s), and fit sampled twice a second (GPU memory and
utilization, CPU cores Ollama uses, its RAM, and what is left free for everything else). Raw results go to `benchmarks/*.jsonl`
(gitignored); the evidence and the decision are in [`benchmarks/RESULTS.md`](benchmarks/RESULTS.md).

#### Non-Gemma comparison on the sample loan (2026-10-12)

In 2026-10, the four installed small local models were compared with `tool_mode: seeded`, all eight domain agents of that time, a 32,768-token context, temperature 0.2,
four CPU threads, and seeds 42 and 7 (one run per model/agent/seed). The accuracy score is a heuristic measure of narrative faithfulness, not
the compliance decision. Means below cover 16 agent runs per model; seconds per agent are the mean across those runs.

| Model | Mean narrative score (population SD) | Mean seconds / agent | Peak GPU memory | Guarded fallbacks (16 runs) |
|---|---:|---:|---:|---:|
| `granite4.1:3b` | 95.3 (8.0) | 6.2 s | 3.63 GB | 1 |
| `qwen3.5:4b` | 96.2 (8.0) | 9.5 s | 4.25 GB | 1 |
| `lfm2.5:8b` | 90.0 (14.0) | 3.2 s | 5.27 GB | 1 |
| `ministral-3:3b` | 94.4 (11.0) | 8.6 s | 4.88 GB | 1 |

Scores varied by as much as 30 points among individual cells. This is a single sample loan and two seeds, so the small mean-score differences
do not establish a reliable accuracy ranking. LFM2.5 was fastest per agent, but also had the lowest mean and highest peak GPU use; its full-run
TRID narrative was rejected by the grounding guard. Granite was a strong speed/fit compromise, while Qwen had the highest mean score in this
small run. All four models fit on the GPU in this configuration.

Each model was also run once in 2026-10 through the complete sample pipeline of that time, including the eight domain agents, the cross-regime auditor, and the final
report. In that 2026-10 run, the eight domain agents and auditor took a summed 68-98 seconds per model; report generation added about 38 seconds for Granite,
65 for Qwen, 41 for LFM2.5, and 101 for Ministral. All four produced the same core deterministic outcomes and auditor decision. The full
reports were not uniformly reliable: LFM2.5's exported Markdown included an inline `<think>` block and instruction-like prompt text, and its
TRID narrative fell back to the deterministic version after unsupported numbers were rejected. Treat reports as drafts for review, not as
authoritative compliance conclusions.

For a reproducible comparison, run from the repository root with the project virtual environment active and Ollama running:

```bash
OLLAMA_NUM_THREAD=4 OLLAMA_TEMPERATURE=0.2 OLLAMA_SEED=42 \
python -m benchmarks.model_bench \
  --models granite4.1:3b qwen3.5:4b lfm2.5:8b ministral-3:3b \
  --agents hmda ecoa hvcre hpml trid fzd ybs vmi \
  --modes seeded --ctx 32768 --reps 1 --out /tmp/small-models-seed42.jsonl
```

Repeat with `OLLAMA_SEED=7` and a different output file for the second seed. The full-pipeline command requires a config copy that sets
`tool_mode: seeded` on the tool-backed domain agents (eight in the 2026-10 run, 18 now); point `--config` at that copy:

```bash
OLLAMA_NUM_CTX=32768 OLLAMA_NUM_THREAD=4 OLLAMA_TEMPERATURE=0.2 OLLAMA_SEED=42 \
python -m orchestrator.cli batch sample_loan.json --config /path/to/seeded-agents.yaml \
  --spawn-local --provider ollama --model granite4.1:3b \
  --json-out /tmp/granite-results.json --narrative-out /tmp/granite-report.md
```

Change the model and output filenames to repeat the full run for each candidate. On the tested WSL machine, the Ollama service was configured
with `OLLAMA_FLASH_ATTENTION=1`, `OLLAMA_KV_CACHE_TYPE=q8_0`, `OLLAMA_NUM_PARALLEL=1`, and `OLLAMA_MAX_LOADED_MODELS=1`; these service-level
settings were active during the comparison, but were not varied as part of it.

The practical starting choice in the 2026-10 comparison was `granite4.1:3b` for the eight domain agents and `qwen3.5:4b` for synthesis when prioritizing a clearer
cross-regime report over latency. This is a role-based starting point, not a winning-model claim: all compliance outcomes are code-owned and
all generated narratives and reports require review. Small local models are not dependable MCP tool callers, so use `tool_mode: seeded`.
On Ollama, a seeded agent's final response is constrained to `compliance_common/narrative_schema.py`; it writes reasoning, examiner narrative,
and follow-ups for its own domain case and decision record, while evidence, data-quality, change, and scope blocks come from code.
`compliance_common/narrative.py:check_narrative` checks numbers, dates, identifiers, contradictions, and empty output, retries once, then uses a
deterministic fallback if necessary. The decision record always governs.

### Logging

`COMPLIANCE_LOG_LEVEL` = `INFO` (default) | `DEBUG` | `TRACE`. Records are JSONL on
stderr and in `logs/<component>.jsonl`, each with `run_id`, component, component
version and `decision_id`. `TRACE` adds full prompts (which carry the agent version
in their first line), raw model text and tool results.

---

## Programmatic Usage

```python
import asyncio, json
from orchestrator.batch import run_batch
from orchestrator.config import load_agents
from orchestrator.cli import call_agent   # in-process single agent

with open("sample_loan.json") as f:
    loan = json.load(f)

# Run the configured A2A agents concurrently (they must be running: see `serve`)
results = asyncio.run(run_batch(loan, load_agents()))

# Access individual results
hmda = results["hmda"]
print(hmda["parsed"]["determination_status"])
print(hmda["parsed"]["compliance_determination_summary"]["examiner_narrative"])

# Run one agent, check for parse errors
result = call_agent("ecoa", loan)
if result["parse_error"]:
    print("Parse failed:", result["parse_error"])
    print(result["raw_text"])  # raw model output for debugging
else:
    print(json.dumps(result["parsed"], indent=2))

# Narrative input also works
result = call_agent(
    "hmda",
    "Borrower applied for a farm purchase loan. Collateral includes a dwelling "
    "used as principal residence. Loan originated 2024-05-01."
)
```

---

## Output Structure

Each agent returns:

```json
{
  "agent_key": "hmda",
  "agent_name": "HMDA Compliance Agent",
  "raw_text": "...",
  "parsed": {
    "agent_metadata": { ... },
    "authority": { ... },
    "determination_status": {
      "result": "Compliant | Non-Compliant | Potential Issue | Not Applicable | Unable To Determine",
      "confidence": "High | Moderate | Low"
    },
    "evidence_assessment": { ... },
    "data_quality": { ... },
    "determination_trace": [ { "step": "...", "finding": "...", "basis": "..." } ],
    "change_assessment": { ... },
    "compliance_determination_summary": {
      "reasoning": "...",
      "examiner_narrative": "...",
      "status_change_narrative": "...",
      "data_gaps_followups": ["..."]
    }
  },
  "parse_error": null,
  "timestamp": "2024-06-01T12:00:00+00:00"
}
```

`parsed` is `null` and `parse_error` is populated if the model response could not
be parsed as JSON (rare, but handle it).

---

## Adding Agents

A compliance regime needs its sources, specification, evaluator, templates, prompt and registration. Follow
[docs/regimes.md](docs/regimes.md).

For an agent with no tool (as `narrative`):

1. Add `prompts/<key>.md`. Line 1 is the header (`Agent: … | Name: … | Agent Version: … | Track: … | Output: …`);
   `agent_prompts.py` loads it.
2. The new key is immediately available to `run_batch()` and `call_agent()`.
3. Add it to `agents.yaml` (a URL; `serve` starts it).

---

## Notes

- **Concurrent, independent agents**: domain agents run in parallel over A2A. No
  domain agent sees another's output; only the auditor and narrative agents do.
- **Conversation history**: the REPL maintains in-memory history per session only.
  Use `save <filename>` to persist a session for audit purposes.
- **Model pinning**: set `COMPLIANCE_MODEL` in `.env` to lock a specific model
  version for reproducibility, or pass `model=` / `--model` for a single run.
- **Token budget**: `MAX_TOKENS=8192` covers full structured output. Increase if
  a specific agent consistently truncates.

### D17 recorded cash-flow reconciliation

`compliance_mcp.atr.current.evaluate_d17_evidence` is a standalone offline
institution-policy screen, active only when the D17 release has a unique active
row for each required setting. Supply `event_date` and `subject_ref`; complete
`income_items`, `obligations`, and `tradelines` lists with their corresponding
`incomes_complete`, `obligations_complete`, and `tradelines_complete` attestations;
and decimal strings `reported_debt`, `reported_dti` (percentage points), and
`reported_residual`. All amounts are monthly. Every item identifies its subject,
`as_of`, `source_ref`, `source_version`, and attested `verified` status. Income
items also declare `subject_dwelling: false`; obligation kinds are `mortgage`,
`tradeline`, or `other`. Each included tradeline names exactly one tradeline
obligation; paid-off and excluded lines need documented dispositions. Identifiers
and source references use opaque `ref-...` values. Optional `signed_ability` and
`second_review` records use the same subject, date, source and verification fields
and respectively assert `signed` or `performed`.

The result compares the recorded figures using the released 0.05 percentage-point
and $0.50 reconciliation tolerances. A discrepancy or nonpositive residual signals
second review; a recorded review and signed finding are separate attestations.
Neither positive residual nor a matching calculation determines ability, ATR, or
QM eligibility, and the reader does not independently verify the evidence. Missing,
ambiguous, unsupported or unmatched evidence returns `None`.

### D21 committee-record review schedule

`compliance_mcp.records.current.evaluate_committee_record` selects the released
committee-record period at the actual final disposition (`event_date` must equal
`disposition_date`). It accepts explicit final-disposition evidence, attested
later retention-floor dates and legal-hold status. The result is a review date,
not authority to delete records or a legal sufficiency determination. Missing
triggers, incomplete floor inventories, unsupported record classes and leap-day
anniversaries without a defined convention are held. Loan-life triggers require
separate evidence and are not calculated by this reader.

### D19 creditor-open day

`compliance_mcp.timing.current.evaluate_creditor_day` classifies one recorded
`event_date` using the active D19 policy and a caller-attested complete list of
observed-holiday and dated-closure dates, identified by opaque `calendar_ref`
and `calendar_version` values. It does not independently verify the calendar,
calculate a precise legal business day, or determine whether a clock may reset.
Missing, duplicate or unsupported calendar evidence returns `None`.

The opted-in booked TRID diagnostic uses the independently matched release's
`trid.precise.legal_holidays` for the legal-day calculations. The recorded
annual rows cover 2026 through 2028. The calculation excludes Sundays and
the dates in 5 U.S.C. § 6103(a). Under
[CFPB comment 2(a)(6)-2](https://www.consumerfinance.gov/rules-policy/regulations/1026/interp-2/),
the Friday before a fixed Saturday holiday still counts. The diagnostic
records each consulted annual row and holds if the release or a required
year is unavailable. The ordinary creditor-open count still uses its
separately recorded schedule and closure dates. The March assumption is
continuity of the published legal holiday dates through the modeled booking.

### D05 territory evidence screen

`compliance_mcp.terr.current.evaluate_d05_policy` is a standalone institution
policy screen for a completed loan with operations partly or wholly outside the
stated territory. It selects the D05 rows at the recorded loan event and requires
explicitly dated charter and lender/peer policy references; an attested complete
peer search for the same borrower class and credit purpose, including different
terms and collateral; and a compliance review of the recorded responses before
the loan. Notice and affirmative concurrence are distinct. A no-peer search
requires an independently signed, dated record. Times are explicit UTC instants;
same-time loan and notice do not establish order.

The reader checks the records supplied by the caller. It does not authenticate
the charter, discover peers, verify policies or signatures, or decide legal
territory coverage. A synthetic charter remains synthetic. Missing, conflicting,
unsupported or out-of-window evidence returns `None`.

### D22 stock and shared-cost reconciliation

`compliance_mcp.stock.current.reconcile_recorded_costs` is a standalone
institution-policy screen for one recorded shared cost across two or more loans
of one holder. It verifies the D22 policy rows and the separately released
LOS OI-06 allocation-method row, then checks the supplied shares against
principal-weighted allocation. Exact cents use largest fractional remainder;
equal remainders go to the ascending opaque loan reference. That tie-break is
the screen's explicit convention, consistent with the LOS's sorted request
order; the release does not independently specify it.

The supported holdings model is one identified stock class with whole units and
one stated per-unit price, with prior par value and new purchase recorded
separately. Holdings, loan principals, cost evidence and source versions must be
attested current on the event date. Stock is allocated only among loans recorded
as requiring it. A shared origination charge needs explicit holder-to-lender,
one-time loan-charge evidence. Missing holdings, mismatched holder, units,
amounts, requirement or cents return `None`. A zero purchase does not establish
zero existing holdings or a stock-risk disclosure.

This screen does not authenticate the evidence, assess a direct per-loan charge,
calculate an effective interest rate or legal APR, or decide disclosure
compliance. The [Farm Credit Administration's borrower-rights page](https://www.fca.gov/bank-oversight/borrower-rights)
describes effective-rate and at-risk-stock disclosure rights and their scope;
it does not approve this allocation convention.

### D11 recorded flood notice timing

`compliance_mcp.fzd.current_notice.evaluate_notice_policy` screens one borrower
and one servicer using explicit UTC instants and attested source/version
references. It requires the borrower receipt to match the borrower and notice,
and to be retained; the policy lead time is counted from receipt through the
completion date. Shorter periods remain in review even if a review is recorded.
Outside-servicer evidence includes its own matched retained receipt and a
separate comparison with documented same-servicer hazard-insurance and property-tax
notices. Late servicer identification remains in review; the screen does not
prove immediate notice on identification. Self-servicing records the file copy and does not invent a second transmission. UTC calendar days are an
explicit screen assumption; a different local calendar needs separate review.

The released OI-03b ten-day target is an institution target. The [FCA
interagency flood Q&A, Notice 2](https://www.fca.gov/bank-oversight/guidance-faqs/flood-insurance)
says ten calendar days is generally reasonable while circumstances vary;
[12 CFR 614.4955](https://www.ecfr.gov/current/title-12/chapter-VI/part-614/subpart-S/section-614.4955)
requires reasonable borrower timing and separately addresses servicer timing and
receipt retention. Neither the target nor this screen establishes legal
reasonableness. The screen does not verify recipient evidence, decide whether
the notice is required, review model content, or determine overall notice
compliance. Missing or inconsistent evidence returns `None`.

### D02 borrower rate-review notices

`compliance_mcp.brr.current_notice` exposes two independent screens. The
`evaluate_formal_snapshot` entry point verifies the BRR source digests against
the release and invokes the native evaluator only for a completed approved loan
whose closing and review fall on the exact 2026-12-07 source snapshot. It
requires actual application, decision and scope facts and returns only the
native coverage and rate-review notice outcomes. It does not decide a request
for rate review or establish a later legal window.

`evaluate_courtesy_policy` selects the released D02 policy at the closing date.
It requires known TILA scope, a complete attested borrower list, and a separate
matched written notice and receipt for each borrower by closing. Application,
send, receipt and closing use explicit UTC instants. The borrower identities,
principal-liability facts and notice content are caller attestations. This is a
courtesy evidence screen; it does not evaluate formal legal recipient, legal
coverage, or any rate-review request. Missing or inconsistent evidence returns
`None`.

The [FCA borrower-rights guidance](https://www.fca.gov/bank-oversight/borrower-rights)
and the official [12 CFR part 617 text](https://www.govinfo.gov/content/pkg/CFR-2025-title12-vol7/xhtml/CFR-2025-title12-vol7-part617.html)
provide context. The result uses the release's dated native sources and does not
extend them beyond the supported snapshot.

### D13 synthetic HMDA institution-year evidence

`compliance_mcp.hmda.current_evidence.review_institution_year` reads scoped,
attested synthetic institution-year metadata and authenticates the selected
2026 or 2027 FIG overview object against the release and acquisition index. It
checks recorded first post-year-end run and job evidence only when the D13 job
policy was active at that run. A draft, matching attested locked digests and
an externally attested submission are distinct states; a locked register needs
review against the fictional lender's draft-only policy. Missing submission
evidence is `not_recorded`, not evidence that nothing was filed.

The input contains opaque references and digest strings, not raw LAR values.
The function does not independently verify those attestations, determine a real
institution's reportability, check FIG field or code parity, determine filing
readiness, or file anything. Quarterly and annual specialist reviews remain
unevaluated. The [official 2026 FIG overview](https://ffiec.cfpb.gov/documentation/fig/2026/overview)
describes the reporting format; the [FFIEC filing platform](https://ffiec.cfpb.gov/filing/)
describes upload, review, certification and submission as separate activities.

### D14 originator assignment evidence

`compliance_mcp.hmda.current_originator.review_originator_evidence` selects the
released FIG overview for the reporting year and the D14 policy at the actual
action and correction approval dates. It checks an attested complete set of
assignment intervals for one primary originator at the action; a current-only
assignment or competing claims do not establish that history. Correction
proposals require source, reason, superseded assignment, event order and an
independent compliance specialist. Draft and locked registers stay distinct; a
locked proposal must refer to matching attested original and retained digests.
The screen never writes a register.

Inputs use opaque references only. No raw NMLSR identifier or LAR is read or
returned; the identifier evidence reference is an attestation, not verification
of registration status. The screen does not determine HMDA reportability,
submission, FIG field/code parity or legal compliance. It supports only the
released 2026/2027 overview rows and does not backdate the D14 policy before
its 2027-03-03 adoption. The official [2027 FIG overview](https://ffiec.cfpb.gov/documentation/fig/2027/overview)
identifies field 95 and its format; it does not establish that the supplied
assignment or identifier evidence is valid.

### D08 material valuation successor evidence

`compliance_mcp.cev.current_successor.review_material_successor` is a standalone
D08 institution-policy screen. It requires a distinct post-decision successor
linked to the valuation version used in the earlier decision, explicit value and
source-document dates, versioned source references and hashes, the assigned
independent evaluator, and a different independent reviewer. A value change of
one cent, a calculation change or a method change signals that underwriting and
delivery reviews must reopen. The function does not perform those actions.

The source hashes, reviewer independence and preserved original-decision digest
are caller attestations; the function does not read or authenticate the source
documents. It does not determine appraisal type, legal sufficiency, board
adoption, required bank approvals or whether a stricter legal trigger applies.
The local LOS D08 witness retains an important limitation: its original
completion does not link the report document, so that witness alone does not
satisfy this screen. The [FCA collateral-evaluation guidance](https://www.fca.gov/bank-oversight/guidance-faqs/collateral-evaluations)
discusses evaluation and independence requirements; it does not verify these
particular attestations. The released CEV legal threshold snapshots do not cover
the 2027 policy date.

### D04 withdrawal transition evidence

`compliance_mcp.esign.current_transition.review_withdrawal_transition` is a
standalone policy-evidence screen scoped to one request, person and document
class. It records withdrawal receipt and effect separately, and distinguishes
prior electronic sends, queued items, blocked attempts, actual sends, fresh
consent and a matched paper receipt. Events use explicit UTC instants. A blocked
attempt does not establish a send. An actual send during the suppression period
is recorded as a policy exception; a send after attested fresh consent remains in
review because this screen does not establish consent validity. Missing,
ambiguous or mismatched scope and event order return `None`.

The released D04 policy calls for suppression upon receipt. The [E-SIGN Act,
15 USC 7001(c)(4)](https://uscode.house.gov/us/usc/119-124/t15/s7001/)
separately addresses the effect of withdrawal and the treatment of qualifying
prior records. This screen does not determine statutory reasonableness, the
validity of prior records or consent, or whether the underlying delivery was
legally required. All source evidence is attested; no transmission is performed.
The native 1.1 case does not carry these queue and timestamp details, so this
screen does not close the full joined duty.

### D18 per-consumer credit notice evidence

`compliance_mcp.fcra.current_person_notice.review_person_notice_evidence`
checks attested records for each consumer in a complete scoped list. Report use
and score use are separate facts, with owner and source-version links. An
explicitly selected adverse-action, ordinary risk-pricing or residential score
route has its own notice version and matched recipient evidence; residential
score qualification needs separate dated evidence. Actual and presumed receipts
are counted separately, and a missing sibling notice is `not_recorded`.

Inputs use opaque references and do not include scores, names, addresses or
notice content. The screen does not establish applicability, legal timing,
content, presumption sufficiency or reportability, and performs no transmission.
It does not infer a cutoff proxy or prescreen exception. The released legal
recipient and timing snapshots are dated 2026-12-07; the 2027 D18 rows are
institution policy. For context, the [FTC's FCRA adverse-action guidance](https://www.ftc.gov/business-guidance/resources/using-consumer-reports-credit-decisions-what-know-about-adverse-action-risk-based-pricing-notices)
distinguishes report-based adverse action from score use, while [CFPB Regulation
V section 1022.74](https://www.consumerfinance.gov/rules-policy/regulations/1022/74/)
addresses separate risk-pricing exceptions. This screen makes no determination
under either source.

### D06 age and normal-year income attestations

`compliance_mcp.ybs.current_attestation` provides two separate standalone
institution-policy screens for one attested active producer who is the sole
primary obligor. `review_age_attestation` accepts an age in whole years attested
as of the actual origination date; it does not accept a birth date.
`review_normal_income_attestation` accepts a signed normal-year annual gross
cash farm income assessment with a versioned source and completed-year records
available by origination. A tax-receipt proxy, abnormal or new operation,
missing source or after-origination evidence is held.

Both screens select the dated P-5 adoption and D06 policy rows. They do not
independently verify the attestations, change a booked classification, determine
credit eligibility, or establish the complete multi-obligor/entity method. The
native joined wire still lacks these separate evidence fields. The [FCA YBS
FAQ](https://www.fca.gov/bank-oversight/guidance-faqs/young-beginning-and-small-farmers-and-ranchers)
and [revised Bookletter 040](https://ww3.fca.gov/readingrm/Handbook/FCA%20Bookletters/BL-040%20REVISED.pdf)
explain the program measures; the release's separately dated 2024 guidance row
is not extended to the 2027 demonstration.

### D01 recorded prompt-notice acts

`compliance_mcp.ecoa.prompt_evidence.evaluate_recorded_prompt_acts` binds an
attested completion, credit decision and written dispatch to the same request,
version and applicant before invoking the released D01 operating targets. A
matched actual receipt, a separately based presumed receipt, and no recorded
receipt are distinct. Escalation evidence is also separate from the policy's
escalation signal. Events use explicit UTC instants; ambiguous or inconsistent
ordering returns `None`.

The screen does not verify the underlying source, decide notice content or
recipient eligibility, apply a legal clock, or send a communication. The [CFPB
Regulation B notification rule](https://www.consumerfinance.gov/rules-policy/regulations/1002/9/)
and [FCA borrower-rights guidance](https://www.fca.gov/bank-oversight/borrower-rights)
address applicable duties separately from the fictional lender's 15-day,
30-day and same-day operating controls.

### Source-date first-lien HPML escrow record

`compliance_mcp.hpml.escrow_snapshot.evaluate_recorded_escrow_snapshot` is a
conditional native HPML escrow screen limited to the exact 2026-10-07 release
source date. It requires an explicitly recorded first-lien scope, pricing and
review evidence, no exemption claim, and a request-matched account record.
Establishment must be recorded before consummation; an attested absence must be
as of consummation and recorded afterward. Unknown account evidence stays
`unable_to_determine`. A changed or missing source or unsupported date is held.

The pricing, account and no-claim evidence is not independently verified. A
recorded no-claim does not prove that an exemption is legally unavailable. The
screen does not decide legal compliance or small-creditor QM status and does
not extend the source to the 2027 scenario. The [CFPB's Regulation Z section
1026.35](https://www.consumerfinance.gov/rules-policy/regulations/1026/2026-04-08/35/)
sets out the escrow requirement and its separate exceptions.

For later identification of an outside servicer, the D11 screen optionally
accepts a versioned journal attestation linking the identification and send in
adjacent sequence, in the same recorded UTC second, to the exact servicer,
notice version and actual receipt. The result names that observation
`same_recorded_second_order_attested`; missing, later and disputed evidence have
separate labels. The source and receipt are not independently verified, and the
servicer policy remains in review. The release does not define an elapsed-minute
rule for “immediate.” The [FCA interagency flood Q&A](https://www.fca.gov/bank-oversight/guidance-faqs/flood-insurance)
discusses the separate regulatory servicer-notice timing; this evidence screen
does not determine whether that timing or the notice content is legally adequate.
