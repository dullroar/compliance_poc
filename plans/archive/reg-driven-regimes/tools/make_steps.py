#!/usr/bin/env python3
"""Write the step files of plan reg-driven-regimes from reference/regimes.yaml.

Run me from the repository root, before the run starts, when the owner changed the list of regimes:
  python3 plans/reg-driven-regimes/tools/make_steps.py          write steps/*.md
  python3 plans/reg-driven-regimes/tools/make_steps.py --check  fail if a step file is not equal to what I write

I refuse to write when a step is not `pending`: then the run has started, and the step files hold its record.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

PLAN = Path(__file__).resolve().parent.parent
STEPS = PLAN / "steps"
DATA = yaml.safe_load((PLAN / "reference" / "regimes.yaml").read_text(encoding="utf-8"))
EXISTING, NEW = DATA["existing"], DATA["new"]
TOOL = "python3 plans/reg-driven-regimes/tools/plan_tool.py"
SUITE = f"{TOOL} suite"
READ_METHOD = "- `plans/reg-driven-regimes/reference/method.md`, all of it. It has the format of a specification and the rules of the checkers."
RECORD = """## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
"""
DRIVER_RECORD = """## Record

The driver records the evidence when the gate passes.

## Resume notes

(none)
"""
SHARED_TESTS = ["tests/response_fixtures.py", "tests/test_response_catalog.py", "tests/test_response_runtime.py",
                "tests/test_examiner_finding.py", "tests/test_loan_officer_sheet.py", "tests/test_report_assembly.py",
                "tests/test_every_regime_fixture.py", "tests/test_agent_parity.py", "tests/test_agent_runner.py",
                "tests/test_mcp_contract.py", "tests/test_auditor_evaluator.py", "tests/test_a2a.py", "tests/fixtures/*"]


def step(sid: str, title: str, body: str, *, depends: list[str], touches: list[str], gate: str, requirements: list[str],
         agent: str = "agent", run: str | None = None) -> tuple[str, str]:
    lines = ["---", f"id: {sid}", "status: pending", f"depends_on: [{', '.join(depends)}]", "touches:"]
    lines += [f"  - {path}" for path in touches]
    lines += ["lane: none", f"gate: {gate}", f"requirements: [{', '.join(requirements)}]"]
    if agent != "agent":                      # an agent step names no agent: the driver uses its --agent option (decision 7)
        lines.append(f"agent: {agent}")
    if run:
        lines.append(f"run: {run}")
    lines += ['claimed_by: ""', 'claimed_at: ""', 'evidence: ""', "---", "", f"# {title}", ""]
    if agent == "agent":
        lines += ["Write for an agent with no chat history.", ""]
    record = RECORD if agent == "agent" else DRIVER_RECORD
    return sid, "\n".join(lines) + "\n" + body.strip("\n") + "\n\n" + record


def spec_ids(key: str) -> list[str]:
    count = EXISTING[key].get("spec_steps", 1)
    return [f"b-{key}-spec"] if count == 1 else [f"b-{key}-spec-{n}" for n in range(1, count + 1)]


def method_steps() -> list[tuple[str, str]]:
    new_packs = [f"compliance_mcp/{key}/pack/*" for key in NEW]
    schemas = [f"compliance_mcp/{key}/pack/decision-record.schema.json" for key in EXISTING]
    regime_files = [f"compliance_mcp/{key}/regime.yaml" for key in EXISTING]
    mcp_tests = "tests.test_mcp_dependency_compat tests.test_mcp_client_stdio tests.test_mcp_server_runtime tests.test_mcp_contract"
    return [
        step("a00-dependencies", "Set the patched versions of the two packages that have security alerts", f"""
A script does this step. It is the first step of the plan (owner, 2026-12-09). See `plans/reg-driven-regimes/reference/dependency-alerts.md`.

On 2026-12-09 GitHub reported seven security alerts for `requirements.txt`: five for `mcp` (fixed in 2.2.0) and two for `anyio` (fixed in 4.14.2, one of them critical). The script changes these texts, and no other:

- `requirements.txt`: `mcp==2.0.0` to `mcp==2.2.0`, and `anyio==4.13.0` to `anyio==4.14.2`;
- `requirements-mcp.lock`: the same two pins, and `mcp-types==2.0.0` to `mcp-types==2.2.0`;
- `tests/test_mcp_dependency_compat.py`: the two versions that the test expects.

The gate reads the files only. It needs no package. The next step gives the run a Python with the new versions and proves that the MCP path works with them.

## Do not change

- Another pin. The author installed the new versions with all other pins of the lock unchanged, and the package check found no conflict.

## Done when

- The gate prints `ok   the requirement files and the version test hold mcp 2.2.0 and anyio 4.14.2`.
""", depends=[], touches=["requirements.txt", "requirements-mcp.lock", "tests/test_mcp_dependency_compat.py"],
             gate=f"{TOOL} check-pins", requirements=["R11"], agent="script", run=f"{TOOL} pin-dependencies"),
        step("a01-environment", "The operator gives the run a Python that has the packages with the patched versions", f"""
This is an operator step. No agent does it. The driver runs the gate. An agent must not install a package.

## Operator action

1. Step `a00-dependencies` changed the pins of `mcp` and `anyio`. From the worktree of this step, bring the Python environment of the run up to date:
   `python3 -m pip install -r requirements.txt -r requirements-langgraph.txt anthropic==0.109.1`
2. Read `plans/reg-driven-regimes/reference/owner-decisions.md`. To change a default of part 2, record the change in that file on the plan branch before the run. If the list of regimes changed, run `python3 plans/reg-driven-regimes/tools/make_steps.py`.
3. Use that Python environment (the packages of `requirements.txt` and the pinned LangGraph packages). Put its `bin` folder first on `PATH` in the shell that starts the driver.
4. Make sure that no `RUN_LIVE_*` variable and no LangSmith or LangChain tracing variable is set in that shell.
5. Make sure that Docker runs. The last script step builds the test image.

## Do not change

- A file of the repository, other than the two files of action 2.

## Done when

- The gate prints `ok   environment`, and the four test modules of the MCP path pass with the new versions.

If an MCP test fails with the new versions, do not go back to the old pins and do not change a test. Record the failed test under "Resume notes". The repair of the MCP path is then a new step for an agent, before step `a02-protected-files`.
""", depends=["a00-dependencies"], touches=["plans/reg-driven-regimes/steps/a01-environment.md"],
             gate=f"{TOOL} check-env && python3 -m unittest {mcp_tests}", requirements=["R8", "R11"], agent="operator"),
        step("a02-protected-files", "Put the two checkers and their protected tests in place", f"""
A script does this step. It copies three files byte for byte from `plans/reg-driven-regimes/acceptance/`:

- `check_regime_spec.py` and `trace_spec.py` to `scripts/`;
- `test_regime_method.py` to `tests/`.

Then it updates the generated script index.

## Do not change

- The content of a copied file. From this step on, the three files are protected: no later step has them in `touches`.

## Done when

- The gate prints `ok   3 protected files are exact copies`, and the tests of the two checkers pass.

## Note for later steps

`tests/test_regime_method.py` has two more test classes. `RuleTraceHookTests` passes after step `a04-rule-trace`. `AuthorityRecordTests` passes after step `a06-authority-record`. Until then, `python3 -m unittest discover -s tests` fails on those two classes.
""", depends=["a01-environment"], touches=["scripts/check_regime_spec.py", "scripts/trace_spec.py", "tests/test_regime_method.py", "scripts/AGENTS.md"],
             gate=f"{TOOL} check-install && python3 -m unittest tests.test_regime_method.SpecCheckTests tests.test_regime_method.TraceLogicTests",
             requirements=["R1", "R2"], agent="script", run=f"{TOOL} install"),
        step("a03-sources", "The operator fetches the regulation text of the new regimes and pins it", f"""
This is an operator step. No agent does it: the loop agents have no web access. The driver runs the gate, which needs no network.

## Operator action

1. On a machine with network access, in the worktree of this step, run:
   `{TOOL} fetch-sources`
   It fetches each source that `plans/reg-driven-regimes/reference/regimes.yaml` names: sections of the eCFR (titles 12 and 32) and three sections of the United States Code from govinfo.gov. It writes each file to `compliance_mcp/<key>/pack/sources/`, writes a first `manifest.yaml` (sources only, no rule-pack files) for each new regime, and writes the record `plans/reg-driven-regimes/reference/fetched-sources.yaml`.
2. Read the list that the command prints. Each line is one file and its size.
3. Commit the new files on the branch of this step.

If a source cannot be fetched, the command stops and names it. Do not write a source file by hand. Record the failed source under "Resume notes": the owner decides (a later date, another public source, or a regime less).

## Do not change

- A file of a pack that an evaluator uses. The command changes no existing manifest. For YBS it adds one source file only; step `a05-ybs-source` makes it the source of the pack.

## Done when

- The gate prints `ok   60 pinned source files have the recorded sha256` (the number is smaller if the owner removed a regime).
""", depends=["a02-protected-files"],
             touches=new_packs + ["compliance_mcp/ybs/pack/sources/12-cfr-614-4165.xml", "plans/reg-driven-regimes/reference/fetched-sources.yaml"],
             gate=f"{TOOL} check-sources", requirements=["R1", "R6"], agent="operator"),
        step("a04-rule-trace", "Make each rule result leave a trace when a variable asks for it", f"""
## Read first

- `plans/reg-driven-regimes/spec.md`, requirement R2.
- `compliance_common/decision.py`, the function `rule`.
- `tests/test_regime_method.py`, the class `RuleTraceHookTests`. It decides what this step must do.

## Change

- `compliance_common/decision.py`: when the environment variable `COMPLIANCE_RULE_TRACE` has a value, `rule(...)` appends one JSON line to the file of that path: `{{"rule_id": ..., "outcome": ..., "basis": ...}}`. With no value, `rule(...)` does what it does today and writes nothing. The return value does not change.

## Do not change

- Any other behavior of `compliance_common/decision.py`. No decision ID changes in this step.
- `tests/test_regime_method.py`.

## Done when

- The gate passes.
""", depends=["a03-sources"], touches=["compliance_common/decision.py"],
             gate="python3 -m unittest tests.test_regime_method.RuleTraceHookTests tests.test_ybs_evaluator tests.test_ecoa_evaluator tests.test_auditor_evaluator",
             requirements=["R2"]),
        step("a05-ybs-source", "Make the fetched text of 12 CFR 614.4165 the regulatory source of the YBS pack", f"""
## Read first

- `plans/reg-driven-regimes/reference/method.md`, part 6 (what the author measured).
- `compliance_mcp/ybs/pack/manifest.yaml` and `YBS_CHANGE_CONTROL.md`.
- `plans/reg-driven-regimes/reference/fetched-sources.yaml`, the entry of regime `ybs`.

## Why

The regulatory source of the YBS pack is `12-cfr-614-4165-extract.md`, a summary that a reviewer wrote. A quote of a regime specification must be text of the regulation. Step `a03-sources` fetched the section to `compliance_mcp/ybs/pack/sources/12-cfr-614-4165.xml`.

## Change

- `compliance_mcp/ybs/pack/manifest.yaml`: the regulatory source of 12 CFR 614.4165 names the fetched XML file, with the `id`, `url`, `retrieved_date`, `issue_date` and `sha256` of the record `fetched-sources.yaml`. Keep the summary file in the folder as a review aid. It is no longer a source.
- `builders/sources.lock.yaml` and `builders/sources.yaml`: make the YBS entry agree with the manifest (the snapshot path is the XML file).
- Repair each test and fixture that holds a hash or a decision ID of the YBS pack. Do not change an expected classification or an expected rule outcome.

## Do not change

- A YBS rule, threshold or policy file. The evaluator decides the same results as before.

## Done when

- The gate passes. `{TOOL} check-ybs-source` prints `ok`.
""", depends=["a04-rule-trace"],
             touches=["compliance_mcp/ybs/pack/manifest.yaml", "builders/sources.yaml", "builders/sources.lock.yaml", "tests/fixtures/ybs/*",
                      "tests/test_ybs_evaluator.py", "tests/test_builders.py"],
             gate=f"{TOOL} check-ybs-source && python3 -m unittest tests.test_ybs_evaluator tests.test_mcp_contract tests.test_builders tests.test_response_catalog",
             requirements=["R1"]),
        step("a06-authority-record", "Make each decision record carry the authorities of the rules that it holds", f"""
## Read first

- `plans/reg-driven-regimes/spec.md`, requirement R3, and `reference/method.md`, part 4.
- `compliance_common/decision.py` (`base_record`, `finalize`, `seal`) and `compliance_common/pack.py`.
- `tests/test_regime_method.py`, the class `AuthorityRecordTests`. It decides the behavior of `attach` and `table`.

## Change

- `compliance_common/authority.py` (new): `table(domain)` returns the `rules` mapping of `compliance_mcp/<domain>/pack/authorities.yaml`, or `{{}}` when the file does not exist. `attach(record, table)` gives each rule result the field `authority` and gives the record the field `authorities`, as the protected tests say. A rule ID belongs to the requirement that `scripts/check_regime_spec.py` (`select`) chooses: the match with the fewest `*` parts.
- `compliance_common/decision.py`: each evaluator record gets its authorities before the decision ID is made. Do it in one place, so that no evaluator needs a change. A record of a pack with no `authorities.yaml` gets `authorities: []` and `authority: []` on each rule result.
- The decision-record schemas (`compliance_common/schema.py` and each `decision-record.schema.json`): allow the two new fields. An authority has `id`, `source`, `cite` and `source_sha256`, and can have `issue_date` and `quote`.
- `tests/test_authority_record.py` (new): for one existing evaluator, a record has `authorities: []` today; with a temporary `authorities.yaml` for that pack, the record has the authorities of the rules that fired and no other; the decision ID changes when a quote changes.
- Repair each test and fixture that compares a full record or a decision ID. Do not change an expected classification or an expected rule outcome.

## Do not change

- A rule of an evaluator. `scripts/`, `tests/test_regime_method.py`.

## Done when

- The gate passes: the protected tests, the new tests and the full offline suite.
""", depends=["a05-ybs-source"],
             touches=["compliance_common/authority.py", "compliance_common/decision.py", "compliance_common/schema.py", "compliance_common/pack.py",
                      *schemas, "tests/test_authority_record.py", *SHARED_TESTS],
             gate=f"python3 -m unittest tests.test_regime_method tests.test_authority_record && {SUITE}", requirements=["R3"]),
        step("a07-regime-registry", "Register each regime in one place", f"""
## Read first

- `plans/reg-driven-regimes/spec.md`, requirement R9.
- `compliance_common/templates/catalog.py` (`DOMAINS`, `_PREFIX`), `compliance_common/templates/examiner.py` (`LIMITS`), `compliance_common/narrative.py` (`SCOPE_NOTES`).
- The tests that hold a list of regimes: `tests/test_agent_parity.py`, `tests/test_every_regime_fixture.py`, `tests/test_auditor_evaluator.py`, `tests/response_fixtures.py`, `tests/test_response_catalog.py`.

## Why

Ten regimes come later in this plan. Today the list of regimes is written in many files. After this step a new regime needs its own folder, one entry in `agents.yaml` and nothing else in shared product code.

## Change

- `compliance_mcp/<key>/regime.yaml` for each of the nine existing regimes (the eight domains and the auditor): `key`, `prefix` (of the rule IDs), `title`, `order` (the place in the lists of today), the scope note and the examiner limits that the shared modules hold today.
- `compliance_common/regimes.py` (new): reads those files. A folder of `compliance_mcp/` with no `regime.yaml` is not a regime (step `a03-sources` made such folders for the new regimes).
- `DOMAINS`, `_PREFIX`, `LIMITS` and `SCOPE_NOTES` take their content from `compliance_common.regimes`. Their values today do not change.
- The tests take their lists of regimes from `compliance_common.regimes` or from `agents.yaml`, where they hold a list today. A test that states a count of regimes on purpose can keep it, with the nine keys named.
- `tests/test_regime_registry.py` (new): the registry gives the nine regimes in the order of today; each prefix is unique; a folder with no `regime.yaml` is ignored; a temporary tenth regime appears in each derived list.

## Do not change

- A result of an evaluator, a template text or a prompt.

## Done when

- The gate passes.
""", depends=["a06-authority-record"],
             touches=["compliance_common/regimes.py", *regime_files, "compliance_common/templates/catalog.py", "compliance_common/templates/examiner.py",
                      "compliance_common/narrative.py", "tests/test_regime_registry.py", *SHARED_TESTS],
             gate=f"python3 -m unittest tests.test_regime_registry && {SUITE}", requirements=["R9"]),
    ]


def existing_steps() -> list[tuple[str, str]]:
    out = []
    for key, info in EXISTING.items():
        ids = spec_ids(key)
        los = ", ".join(info["los"]) or "none"
        files = [f"specs/regimes/{key}.md", f"specs/regimes/issues/{key}.md"]
        for number, sid in enumerate(ids, 1):
            two = len(ids) == 2
            if two and number == 1:
                part = "This is part 1 of 2. Write the front matter, the sections, and each requirement that is not a loan/application register item (the rule IDs that do not start with `HMDA-LAR-`). Part 2 adds the register items."
                gate = f"python3 scripts/check_regime_spec.py {key}"
            elif two:
                part = "This is part 2 of 2. Part 1 wrote the file. Add the requirements of the loan/application register items (the rule IDs that start with `HMDA-LAR-`). Do not change the requirements of part 1, except to correct an error that you record in the issue file."
                gate = f"python3 scripts/check_regime_spec.py {key} && python3 scripts/trace_spec.py {key} --stage spec"
            else:
                part = "Write the whole specification of the regime in this step."
                gate = f"python3 scripts/check_regime_spec.py {key} && python3 scripts/trace_spec.py {key} --stage spec"
            out.append(step(sid, f"Write the regime specification of {info['title']} ({key}) from the pinned regulation text", f"""
## Read first

{READ_METHOD}
- `compliance_mcp/{key}/pack/manifest.yaml` and each file in `compliance_mcp/{key}/pack/sources/`. They are your only regulation text.
- `compliance_mcp/{key}/rules.py` and the other modules of that folder: the rules of today, with their IDs, outcomes and bases.
- `compliance_common/templates/catalog/{key}.yaml`: the rule entries of today, with their citations.
- `specs/{key}.md`, if it exists, for the scope and the words of the domain. It is not a source of regulation text.

## Change

{part}

- `specs/regimes/{key}.md`: the regime specification, in the format of `method.md`. The prefix is `{info['prefix']}`. Start at `revision: 1`.
  - One requirement for each rule that the evaluator decides. Keep the rule IDs of today, unless the regulation text shows that a rule is wrong.
  - For each regulatory requirement, read the paragraph in the pinned file, and write the citation and the quote from the file. Do not trust the citation in the rule message or in the catalog: check it.
  - A threshold, a policy method or a value of the pack is an institution policy requirement (mark P, or S for a made-up value), with the policy source of the manifest.
  - Pointer for the reader: the loan origination specification has this regime under the IDs {los}. Put an ID in `los` only where the requirement is about the same rule.
- `specs/regimes/issues/{key}.md`: one entry for each difference between the regulation text and the code or the catalog (a wrong citation, a wrong basis, a rule with no text in the pinned files, a rule that the text requires and the code lacks). The specification follows the regulation text. The code step repairs the code.

## Do not change

- Code, tests, the template catalog or a pack file. This step writes the specification only.
- A pinned source. If the pinned files lack a text that a rule needs, record the gap in the issue file.

## Done when

- The gate passes.
- Each rule ID that the evaluator tests produce has a requirement, or the issue file names the ID and says why the specification does not have it.
""", depends=["a07-regime-registry"] if number == 1 else [ids[0]], touches=files, gate=gate, requirements=["R1", "R7"]))
        extra = ["tests/fixtures/ybs/*"] if key == "ybs" else []
        out.append(step(f"b-{key}-code", f"Make the {key} evaluator, its tests and its templates follow the regime specification", f"""
## Read first

{READ_METHOD}
- `specs/regimes/{key}.md` and `specs/regimes/issues/{key}.md`. The specification decides. Do not change it.
- `compliance_mcp/{key}/`, `tests/test_{key}_evaluator.py` and `compliance_common/templates/catalog/{key}.yaml`.
- `YBS_CHANGE_CONTROL.md`: the change control of each evaluator.

## Change

- Run `python3 scripts/trace_spec.py {key}`. Each line that it prints is work of this step.
- The evaluator: each rule has the ID, the basis and the outcomes of its requirement. Apply each open entry of the issue file, and set its `Status:` to `applied`. Raise the evaluator version and the pack version as `docs/design/versions-live-in-artifacts.md` says.
- The tests: add a test for each outcome of a requirement that no test produces. A test states the facts of a case and the expected rule outcome.
- The template catalog: each rule entry has the basis of its requirement, and its `cite` is the citations of the requirement, joined with "; ".
- The pack: run `python3 scripts/check_regime_spec.py --export {key}`. List the file under `files:` in `manifest.yaml` as `authorities: authorities.yaml`, and make the evaluator load it with the pack, so that its hash is in each record.
- Repair the tests of this regime that hold a hash or a decision ID.

## Do not change

- `specs/regimes/{key}.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading, and say so under "Resume notes".
- A test of another regime or a shared test. Step `b90-existing-join` repairs the shared tests.
- An expected outcome of an existing test, unless an entry of the issue file says that the old outcome was wrong.

## Done when

- The gate passes: the trace of the regime has no finding.
""", depends=[ids[-1]],
            touches=[f"compliance_mcp/{key}/*", f"tests/test_{key}_evaluator.py", f"compliance_common/templates/catalog/{key}.yaml",
                     f"specs/regimes/issues/{key}.md", *extra],
            gate=f"python3 scripts/trace_spec.py {key}", requirements=["R2", "R3"]))
    out.append(step("b90-existing-join", "Join the nine existing regimes: repair the shared tests and run the combined checks", f"""
## Read first

- `plans/reg-driven-regimes/spec.md`, "Acceptance and evidence".
- The output of `{SUITE}`.

## Why

Each regime step ran the tests of its own regime. The shared tests (the response catalog, the examiner findings, the fixture with all regimes, the agent parity) see all regimes together, and some of them hold hashes, citations or record content that changed.

## Change

- Run `{TOOL} check-group existing` and `{SUITE}`. Repair each failure.
- A shared test that holds a citation, a basis, a hash or a decision ID gets the value that the regime specifications now give. Do not change an expected classification or an expected rule outcome without an entry in the issue file of that regime.
- If a failure shows an error in an evaluator, repair the evaluator and keep the trace of that regime clean.

## Do not change

- A regime specification. The protected checks.

## Done when

- The gate passes: each existing regime has a full trace, and the full offline suite passes.
""", depends=[f"b-{key}-code" for key in EXISTING],
        touches=[*SHARED_TESTS, *[f"compliance_mcp/{key}/*" for key in EXISTING], *[f"tests/test_{key}_evaluator.py" for key in EXISTING if key != "auditor"],
                 *[f"compliance_common/templates/catalog/{key}.yaml" for key in EXISTING], *[f"specs/regimes/issues/{key}.md" for key in EXISTING]],
        gate=f"{TOOL} check-group existing && {SUITE}", requirements=["R2", "R3"]))
    return out


def runtime_steps() -> list[tuple[str, str]]:
    return [
        step("c01-runner-authorities", "Make the narrators use the authorities of the record and no other regulation text", f"""
## Read first

- `plans/reg-driven-regimes/spec.md`, requirement R4.
- `agents/runner.py` (the options, `_verified_narrative`, `run_agent`, `run_narrative_agent`), `compliance_common/narrative.py` (`grounding_violations`, `check_narrative`, `check_paragraphs`), `compliance_common/regulations.py`.
- `builders/prompts.py` and `builders/narrative_contract.md`: the standard blocks of each prompt.

## Change

- The runner: by default the full pinned text is not in the prompt. The option `include_regulations` stays for a comparison run and its default becomes `false`. The model reads the field `authorities` of the decision record. When the runner shows the record to the model, the authorities are in it with their quotes.
- The grounding check: a citation of a regulation or a statute in a narrative or in an examiner paragraph must be the `cite` of an authority of the record, or a shorter form of it that names the same paragraph. Any other citation is a violation. The retry and the fall-back to code-written text do not change. The retry message names the citations that the record has.
- The narrative role (the report across regimes): the same rule, with the authorities of all records of the batch.
- The code-written texts (the deterministic narrative, the examiner paragraphs, the loan officer sheet) take a citation from the authorities of the record or from the template catalog, which `scripts/trace_spec.py` keeps equal.
- The standard blocks of the prompts and `builders/narrative_contract.md`: the second source of the narrator is "the authorities in the decision record", not "Regulations As Given". Run `python3 -m builders.build prompts`, so that each prompt has the new blocks.
- `agents.yaml`: the comment of the option.
- `tests/test_record_authorities_runtime.py` (new), with a fake backend: no pinned text is in the system prompt by default; the record that the model sees has the authorities; a narrative with a citation that the record lacks is rejected, retried once, then written by code; a narrative with a citation of the record is accepted; the narrative role rejects a citation that no record of the batch has; the result reports which authorities were given.

## Do not change

- Who decides: the classification, the outcomes and the citations come from code.
- The protected checks. A regime specification.

## Done when

- The gate passes.
""", depends=["b90-existing-join"],
             touches=["agents/runner.py", "compliance_common/narrative.py", "compliance_common/regulations.py", "compliance_common/narrative_schema.py",
                      "compliance_common/assemble.py", "compliance_common/templates/examiner.py", "compliance_common/templates/loan_officer.py",
                      "compliance_common/templates/report.py", "builders/prompts.py", "builders/narrative_contract.md", "prompts/*", "agents.yaml",
                      "tests/test_record_authorities_runtime.py", "tests/test_builders.py", *SHARED_TESTS],
             gate=f"python3 -m unittest tests.test_record_authorities_runtime && {SUITE}", requirements=["R4"]),
        step("c02-auditor-authority-spec", "Add the authority rule to the regime specification of the auditor", f"""
## Read first

{READ_METHOD}
- `plans/reg-driven-regimes/spec.md`, requirement R4 (the rule `AUD-AUTHORITY`).
- `specs/regimes/auditor.md` and `compliance_mcp/auditor/pack/manifest.yaml`.

## Change

- `specs/regimes/auditor.md`: one new requirement, `AUD-AUTHORITY`, with the basis `institution_policy` and the mark P, and the outcomes `satisfied` and `not_satisfied`. It is not satisfied when a regulatory rule result of a domain record has no authority, when an authority names a source hash that the rule pack of that record does not list, or when a narrative of that agent cites a paragraph that its record lacks. Raise `revision` by one.
- `specs/regimes/issues/auditor.md`: one entry that says that the code lacks the rule (kind gap, status open).

## Do not change

- Code, tests or a pack file.

## Done when

- The gate passes.
""", depends=["c01-runner-authorities"], touches=["specs/regimes/auditor.md", "specs/regimes/issues/auditor.md"],
             gate="python3 scripts/check_regime_spec.py auditor && grep -q '^### AUD-AUTHORITY' specs/regimes/auditor.md", requirements=["R4"]),
        step("c03-auditor-authority-code", "Make the auditor check the authorities of each domain record", f"""
## Read first

- `specs/regimes/auditor.md`, the requirement `AUD-AUTHORITY`. It decides. Do not change it.
- `compliance_mcp/auditor/rules.py`, `tests/test_auditor_evaluator.py` and `compliance_common/templates/catalog/auditor.yaml`.

## Change

- The auditor evaluator: the rule `AUD-AUTHORITY`, as the specification says. It reads only what the auditor gets today: the results of the domain agents, with their decision records and narratives.
- The tests: one test for each outcome, and one for each of the three causes of `not_satisfied`.
- The template catalog entry of the rule. The export of the authorities (`python3 scripts/check_regime_spec.py --export auditor`). The issue entry gets `Status: applied`.
- Repair the shared tests that hold the list of auditor rules.

## Do not change

- The other rules of the auditor. The protected checks.

## Done when

- The gate passes.
""", depends=["c02-auditor-authority-spec"],
             touches=["compliance_mcp/auditor/*", "tests/test_auditor_evaluator.py", "compliance_common/templates/catalog/auditor.yaml",
                      "specs/regimes/issues/auditor.md", *[t for t in SHARED_TESTS if t != "tests/test_auditor_evaluator.py"]],
             gate=f"python3 scripts/trace_spec.py auditor && {SUITE}", requirements=["R4"]),
        step("c04-builder-contract", "Make the builder agents work from the regime specifications", f"""
## Read first

- `plans/reg-driven-regimes/spec.md`, requirement R5, and `docs/design/builders-propose-reviewable-output.md`.
- `builders/agent_builder.md`, `builders/mcp_builder.md`, `builders/build.py` (`_context`, `build_domain`, `rebuild_prompts`, `main`), `builders/sources.yaml`.
- `AGENTS.md`, "Anthropic API spending", and `python3 scripts/anthropic_cost_estimator.py --help`.
- `plans/reg-driven-regimes/reference/regimes.yaml`: the new regimes, with the agent name, the track and the authority of each.

## Change

- `builders/agent_builder.md`: the inputs name `regime_spec` (the requirements of `specs/regimes/<key>.md`: ID, basis, citations, outcomes) in place of `long_form_spec`. The agent that the prompt describes has two sources: the decision record and the authorities in the record. The prompt body cites a paragraph only if the regime specification has it. Raise the builder version.
- `builders/mcp_builder.md`: an evaluator emits only rule IDs of the regime specification. When a source changed and the specification does not cover the change, the builder returns a proposed entry for `specs/regimes/issues/<key>.md` and no rule. Raise the builder version.
- `builders/build.py`:
  - the build sends `rule_ids`, `extras_keys` and `regime_spec`, which the builder prompt names and the build does not send today;
  - `python3 -m builders.build body --domain K --file F` takes a prompt body from a file and puts it through the same steps as a model build (the checks of the body, the header, the standard blocks, the version) with no model call;
  - `python3 -m builders.build verify-prompts [--domain K ...]` fails when a prompt cites a paragraph that its regime specification lacks, holds a regulatory number, lacks a required section, or has standard blocks that `prompts` would change;
  - `run` with a provider API refuses to call the provider unless an estimate and a reservation were made as `AGENTS.md` says. Use `scripts/anthropic_cost_estimator.py`. Do not change that script or a ledger. A local Ollama model needs no reservation.
- `builders/sources.yaml` and `builders/sources.lock.yaml`: one entry for each new regime of `regimes.yaml`, with the sources that step `a03-sources` pinned (compute the lock values from the pinned files, with no fetch).
- `tests/test_builder_contract.py` (new): the build context has the three inputs; `body` builds a prompt from a file in a temporary folder and refuses a body with a number of a regulation; `verify-prompts` fails on a citation that the specification lacks and passes on a good prompt; `run` refuses a provider call with no reservation and makes no request; each new regime is in the source registry.

## Do not change

- A prompt in `prompts/` (step `c05-rebuild-prompts`). The spending scripts and ledgers.

## Done when

- The gate passes. `python3 -m builders.build verify-prompts` can still fail here: the prompts are built again in the next step.
""", depends=["c03-auditor-authority-code"], touches=["builders/*", "tests/test_builder_contract.py", "tests/test_builders.py"],
             gate="python3 -m unittest tests.test_builder_contract tests.test_builders", requirements=["R5"]),
        step("c05-rebuild-prompts", "Build the prompts of the existing agents again under the new builder contract", f"""
## Read first

- `builders/agent_builder.md`. In this step you are the builder agent that it describes. Follow it exactly.
- For each agent: `specs/regimes/<key>.md` and `prompts/<key>.md`.

## Change

- For each of the eight domain agents and the auditor: write the prompt body (the sections that the builder contract asks for), then run `python3 -m builders.build body --domain <key> --file <your file>`. Keep your body files outside the repository.
- The body names the regime in the words of its specification. It holds no number of a regulation and no citation that the specification lacks. It tells the model that the authorities in the record are the only regulation text.
- `prompts/narrative.md` (the report across regimes): the same rule for citations.

## Do not change

- The standard blocks and the Output Contract: the build adds them.
- `builders/`, a regime specification, an evaluator.

## Done when

- The gate passes: each prompt passes `verify-prompts`.
""", depends=["c04-builder-contract"], touches=["prompts/*", "tests/test_builders.py", "tests/test_agent_runner.py", "tests/test_agent_parity.py"],
             gate="python3 -m builders.build verify-prompts && python3 -m unittest tests.test_builders tests.test_agent_runner tests.test_agent_parity", requirements=["R5"]),
        step("c06-skip-not-applicable", "Let code answer for a regime that does not apply, with no model call", f"""
## Read first

- `plans/reg-driven-regimes/spec.md`, requirement R8, and `docs/design/absence-is-never-compliance.md`.
- `agents/runner.py`: the tool modes, and the path on which code writes the narrative after a failed retry.

## Change

- `agents/runner.py`: a new option `skip_model_when_not_applicable` (default `true`). The runner gets the decision record from the evaluator first. When the compliance result is `Not Applicable` and the record has no missing fact and no validation error, the runner makes no model call: code writes the narrative and the templates, as it does today when a model text is rejected. The result says that code wrote it and why, and it has the same structure as a result with a model text.
- A record with a missing fact, with `Unable To Determine` or with a review outcome is never skipped.
- With the option `false`, or with a tool mode in which the model calls the tool, the behavior of today stays. Document in `agents.yaml` how the option and the tool mode go together.
- `tests/test_not_applicable_skip.py` (new), with a fake backend that counts calls: a not-applicable record gives a complete result and zero model calls; a not-applicable record with a missing fact calls the model; the option `false` calls the model; the result of a skipped agent passes the checks of the auditor input.

## Do not change

- A result of an evaluator. `orchestrator/` (step `e01-graph`).

## Done when

- The gate passes.
""", depends=["c05-rebuild-prompts"],
             touches=["agents/runner.py", "agents.yaml", "tests/test_not_applicable_skip.py", *SHARED_TESTS],
             gate=f"python3 -m unittest tests.test_not_applicable_skip && {SUITE}", requirements=["R8"]),
    ]


def new_steps() -> list[tuple[str, str]]:
    out = []
    for key, info in NEW.items():
        los = ", ".join(str(i) for i in info["los"])
        cites = ", ".join(s["citation"] for s in info["sources"])
        out.append(step(f"d-{key}-spec", f"Write the regime specification of {info['title']} ({key}) from the pinned regulation text", f"""
## Read first

{READ_METHOD}
- `plans/reg-driven-regimes/reference/regimes.yaml`, the entry `{key}`.
- `compliance_mcp/{key}/pack/manifest.yaml` and each file in `compliance_mcp/{key}/pack/sources/` ({cites}). They are your only regulation text.
- One finished specification as an example of size and style: `specs/regimes/ecoa.md`, if it exists.

## Scope of the regime

- Title: {info['title']}. Rule ID prefix: `{info['prefix']}`.
- The evaluator reviews one loan file at origination. It decides if the regime applies to the loan, and if the duties that a loan file can show were met.
- Out of scope: {info['out_of_scope']} Funds pricing, loan servicing and the general ledger are always out of scope.
- Pointer for the reader: the loan origination specification has this regime under {los}. It is not a source. Put an ID in `los` only where it has the form of an ID and the requirement is about the same rule.

## Change

- `specs/regimes/{key}.md`: the regime specification, in the format of `method.md`, at `revision: 1`.
  - First the requirements that decide if the regime applies (coverage, definitions, exemptions), with the outcomes `applies` and `does_not_apply`. A loan for an agricultural or business purpose is in most cases outside a consumer regime: find the exemption in the pinned text and quote it.
  - Then one requirement for each duty that a loan file can show: a notice with a deadline, a required content, a limit, a prohibited term, a required record.
  - Each regulatory requirement has a quote from a pinned file. A threshold that changes each year, and a value that the regulation leaves to the institution, is a pack value: an institution policy requirement with the mark P, or S when you make the value up for the demonstration. Say in the prose which facts of the case the rule reads.
  - Keep the regime small enough for one evaluator step: 8 to 25 requirements. Prefer the duties that fail most clearly.
- `specs/regimes/issues/{key}.md`: each duty of the pinned text that you left out and why, and each text that a rule would need and the pinned files lack.

## Do not change

- A pinned source, the pack manifest, code or tests.

## Done when

- The gate passes.
""", depends=["a07-regime-registry"], touches=[f"specs/regimes/{key}.md", f"specs/regimes/issues/{key}.md"],
            gate=f"python3 scripts/check_regime_spec.py {key}", requirements=["R1", "R6", "R7"]))
        out.append(step(f"d-{key}-evaluator", f"Build the deterministic evaluator of {info['title']} ({key})", f"""
## Read first

{READ_METHOD}
- `specs/regimes/{key}.md`. It decides. Do not change it.
- One small evaluator as an example: `compliance_mcp/hpml/` (all files), `tests/test_hpml_evaluator.py`, and `tests/evaluator_contract.py`.
- `builders/scaffold.py` (`scaffold_domain`): it writes the standard files of a new evaluator.
- `YBS_CHANGE_CONTROL.md`.

## Change

- `compliance_mcp/{key}/`: the evaluator, with the layout of the other regimes.
  - Keep the `sources` of `pack/manifest.yaml` and the files of `pack/sources/` as step `a03-sources` wrote them. Add the rule-pack files: the input schema, the decision-record schema, the pack values (thresholds with an effective date, policy values), and `authorities.yaml` from `python3 scripts/check_regime_spec.py --export {key}`. List a policy file as a source of the type `institution_policy` when a requirement names it.
  - `rules.py`: `evaluate_{key}(case)`. One rule result for each requirement that the facts reach, with the ID, the basis and an outcome of the requirement. A missing fact gives `unable_to_determine` and an entry in `missing_facts`. It never gives a pass. A loan that the regime does not cover gives the compliance result `Not Applicable`, from the applicability requirements.
  - `adapter.py`: the case comes from the key `{key}_case` of the loan payload. `server.py` and `__init__.py` as the scaffold writes them. `regime.yaml` as step `a07-regime-registry` defined it.
- `tests/test_{key}_evaluator.py`: the shared contract tests of `tests/evaluator_contract.py`, and for each requirement one test for each outcome. A test states the facts of a case and the expected rule outcome.
- `specs/regimes/issues/{key}.md`: an entry for each point where the specification was unclear and you built the more restrictive reading.

## Do not change

- `specs/regimes/{key}.md`, a shared module, a shared test, `agents.yaml`. Step `d90-register` adds the regime to the shared lists.
- The template catalog and the prompt (step `d-{key}-agent`).

## Done when

- The gate passes: the trace has no finding without the catalog, and the tests of the regime pass.
""", depends=[f"d-{key}-spec", "c06-skip-not-applicable"],
            touches=[f"compliance_mcp/{key}/*", f"tests/test_{key}_evaluator.py", f"specs/regimes/issues/{key}.md"],
            gate=f"python3 scripts/trace_spec.py {key} --no-catalog && python3 -m unittest tests.test_{key}_evaluator", requirements=["R2", "R3", "R6"]))
        out.append(step(f"d-{key}-agent", f"Write the response templates, the prompt and the sample cases of the {key} agent", f"""
## Read first

- `specs/regimes/{key}.md` and `compliance_mcp/{key}/` (the evaluator of the step before).
- `compliance_common/templates/catalog.py` (the doc text at the top) and one catalog file as an example: `compliance_common/templates/catalog/hpml.yaml`.
- `builders/agent_builder.md`. For the prompt you are the builder agent that it describes. Follow it exactly.
- `plans/reg-driven-regimes/reference/regimes.yaml`, the entry `{key}`: the agent name is "{info['agent_name']}", the track is "{info['track']}".

## Change

- `compliance_common/templates/catalog/{key}.yaml`: one rule entry for each requirement, with its basis and with `cite` equal to the citations of the requirement, joined with "; ". One field entry for each fact that the evaluator can report as missing. Write the words for a loan officer and for an examiner. State no fact that the specification lacks.
- `prompts/{key}.md`: write the prompt body, then run `python3 -m builders.build body --domain {key} --file <your file>`. Keep your body file outside the repository.
- `tests/fixtures/regimes/{key}.json`: one JSON object with two cases for the key `{key}_case`. `"fails"` is a covered loan in which each requirement that can fail does fail or lacks its fact. `"not_applicable"` is a loan that the regime does not cover (an agricultural operating loan, where the regime allows it). Use made-up data only. Step `d90-register` puts the cases into the shared loan files.
- `tests/test_{key}_evaluator.py`: add a test that evaluates the two cases of the fixture and checks the compliance result of each.

## Do not change

- `specs/regimes/{key}.md`, `rules.py` (unless a test of the fixture shows an error: then repair it and keep the trace clean), a shared module, `agents.yaml`.

## Done when

- The gate passes: the full trace of the regime, the prompt check and the tests of the regime.
""", depends=[f"d-{key}-evaluator"],
            touches=[f"compliance_common/templates/catalog/{key}.yaml", f"prompts/{key}.md", f"tests/fixtures/regimes/{key}.json",
                     f"tests/test_{key}_evaluator.py", f"compliance_mcp/{key}/*"],
            gate=f"python3 scripts/trace_spec.py {key} && python3 -m builders.build verify-prompts --domain {key} && python3 -m unittest tests.test_{key}_evaluator",
            requirements=["R5", "R6"]))
    out.append(step("d90-register", "Register the new regimes: the agent registry, the shared loan files, the auditor and the shared tests", f"""
## Read first

- `plans/reg-driven-regimes/spec.md`, requirements R6 and R9.
- `agents.yaml`, `orchestrator/launcher.py`, `sample_loan.json`, `tests/fixtures/loan_every_regime_fails.json`, `compliance_mcp/auditor/pack/thresholds.yaml` (`expected_agents`).
- `tests/fixtures/regimes/*.json`: the cases that the agent steps wrote.

## Change

- `agents.yaml`: one entry for each new regime, with the next free ports. Each other place that starts or lists the agents (the launcher, the Dockerfile, the README table) follows.
- `sample_loan.json`: the `not_applicable` case of each new regime, unless the sample loan is a loan that the regime covers. The sample loan stays one coherent loan: use the facts that it has.
- `tests/fixtures/loan_every_regime_fails.json`: the `fails` case of each new regime.
- The auditor: the new agents are expected agents. Add a consistency check to an existing auditor rule only if its requirement in `specs/regimes/auditor.md` covers it. Update the hashes that the change affects.
- The shared tests: the lists come from the registry (step `a07-regime-registry`). Repair what still holds a count or a list. Add the new regimes to the response fixtures of the fake backends.
- Run `{TOOL} check-group new` and `{SUITE}`. Repair each failure. If a failure shows an error in an evaluator, repair it and keep the trace of that regime clean.

## Do not change

- A regime specification. The protected checks. `orchestrator/batch.py` and `orchestrator/graph_engine.py` (step `e01-graph`).

## Done when

- The gate passes: each new regime has a full trace, the registry is complete, and the full offline suite passes.
""", depends=[f"d-{key}-agent" for key in NEW],
        touches=["agents.yaml", "orchestrator/launcher.py", "orchestrator/config.py", "Dockerfile", "README.md", "sample_loan.json",
                 "compliance_mcp/auditor/*", "compliance_common/templates/catalog/auditor.yaml", "builders/sources.yaml", "builders/sources.lock.yaml",
                 *SHARED_TESTS, "tests/test_builders.py", "tests/live_parity_common.py", "tests/test_live_every_regime.py",
                 *[f"compliance_mcp/{key}/*" for key in NEW], *[f"tests/test_{key}_evaluator.py" for key in NEW],
                 *[f"compliance_common/templates/catalog/{key}.yaml" for key in NEW], *[f"prompts/{key}.md" for key in NEW]],
        gate=f"{TOOL} check-group new && {TOOL} check-registry && {SUITE}", requirements=["R6", "R9"]))
    return out


def closing_steps() -> list[tuple[str, str]]:
    graph_tests = "tests.test_graph_engine tests.test_graph_resume tests.test_graph_cli tests.test_graph_delivery tests.test_batch_concurrency"
    return [
        step("e01-graph", "Run all regimes through both batch engines, and show the result of a regime that does not apply", f"""
## Read first

- `plans/reg-driven-regimes/spec.md`, requirement R8, and `reference/owner-decisions.md`, decisions 2 and 8.
- `orchestrator/batch.py`, `orchestrator/graph_engine.py`, `orchestrator/cli.py` and `docs/langgraph-engine.md`.
- The protected tests of plan `langgraph-trial`: `tests/test_graph_engine.py`, `tests/test_graph_resume.py`.

## Facts

The graph takes its regimes from the registry, so the new regimes need no new node. What changes: a batch has 18 domain roles, and some results are written by code with no model call (step `c06-skip-not-applicable`).

## Change

- `tests/test_all_regimes_batch.py` (new), with the fake transport of `tests/test_batch_concurrency.py` and the roles of `agents.yaml`: both engines run all registered domain roles, then the auditor, then the narrative role; the two engines give the same results and the same payloads; a result that code wrote for a regime that does not apply is a good result (a resume does not call that role again, and the auditor gets it as a normal result); a failed role among 18 fails alone.
- Both engines: repair what the test shows. The operator output of a batch names the roles that code answered (for example a count in the summary line), the same in both engines.
- `orchestrator/cli.py`: `graph` and the batch summary, if they hold a count or a list of roles.
- `docs/langgraph-engine.md`: the number of regimes, the code-written results, and the Mermaid block if the graph text changed.

## Do not change

- The four `tests/test_graph_*.py` files and `tests/test_batch_concurrency.py`. They must pass as they are.
- The default engine. The work inside an agent.

## Done when

- The gate passes, with no skipped LangGraph test.
""", depends=["d90-register"],
             touches=["orchestrator/batch.py", "orchestrator/graph_engine.py", "orchestrator/cli.py", "tests/test_all_regimes_batch.py", "docs/langgraph-engine.md"],
             gate=f"COMPLIANCE_REQUIRE_LANGGRAPH=1 python3 -m unittest tests.test_all_regimes_batch {graph_tests}", requirements=["R8"]),
        step("e02-spec-revision", "Revise the regime specifications to what was decided, and close the issue files", f"""
## Read first

{READ_METHOD}
- Each file in `specs/regimes/issues/`.
- `plans/reg-driven-regimes/spec.md`.

## Why

The specification leads the code. During the plan, code steps recorded unclear points in the issue files and built the more restrictive reading. This step puts each decided point into the specification, so that the specification says what the product does and why.

## Change

- For each issue entry with the status `open`: decide it from the pinned regulation text. If the text decides it, change the specification (with a verified quote), set `Status: applied`, and make the code and the tests follow in this step. If the text does not decide it, set `Status: deferred` and say which decision it needs and from whom (the institution, counsel, a vendor). A deferred entry is not a defect: it is a question for the start of a project. Do not change a specification to match the code where the regulation text says something else.
- A specification that changed gets `revision` raised by one, and a new export of its authorities.
- `specs/regimes/README.md` (new, with `gist` front matter): what a regime specification is, the marks V, P and S, the rule that the specification leads, and the list of regimes with the count of deferred issues of each. It says plainly what the mark V proves (the quote is in the pinned text) and what it does not prove (that the rule reads the regulation correctly; no lawyer reviewed it).
- `plans/reg-driven-regimes/spec.md`: set the status line to what is true now, and record under "Exceptions and retirements" each rule ID that a specification step removed and each requirement of this plan that was not met, with the reason. Do not change a requirement.
- Repair the tests that hold a hash or a decision ID of a changed pack.

## Do not change

- The protected checks. A pinned source.

## Done when

- The gate passes: each regime has a full trace, no issue entry is `open`, and the full offline suite passes.
""", depends=["e01-graph"],
             touches=["specs/regimes/*", "plans/reg-driven-regimes/spec.md", "compliance_mcp/*", "compliance_common/templates/catalog/*", "tests/*"],
             gate=f"{TOOL} check-group all && ! grep -rl '^Status: open' specs/regimes/issues/ && {TOOL} check-install && {SUITE}", requirements=["R1", "R2", "R10"]),
        step("e03-traceability", "Write the traceability file of all regimes", f"""
A script does this step. It runs the trace of each regime and writes `docs/traceability.md`: one row for each requirement, with its basis, mark, citations, tested outcomes and the IDs of the loan origination specification.

## Do not change

- The file by hand. It is generated.

## Done when

- The gate prints `ok   docs/traceability.md is current`.
""", depends=["e02-spec-revision"], touches=["docs/traceability.md"], gate="python3 scripts/trace_spec.py --matrix --check",
             requirements=["R10"], agent="script", run="python3 scripts/trace_spec.py --matrix"),
        step("e04-documents", "Bring the documents and the design premises up to date", f"""
## Read first

- `plans/reg-driven-regimes/spec.md`, requirement R10, and `reference/owner-decisions.md`: the purpose, and decisions 5, 6 and 15.
- `AGENTS.md` ("Context ownership"), `README.md`, `docs/README.md`, `docs/design/README.md` and two design files as examples of the form.
- `plans/reg-driven-regimes/reference/method.md`: the source for `docs/regimes.md`.

## Change

- `docs/regimes.md` (new): what a regime is in this repository, and how to add one: pin the sources, write the specification, build the evaluator, write the templates and the prompt, register the agent. Name the two checkers and what each proves. Say what the mark V does not prove (the legal reading).
- `docs/suite.md` (new): the pair of repositories, with a link to https://github.com/dullroar/reg-driven-los-poc. The loan origination system decides at origination from a regulation-driven specification. This repository reviews a loan file, and each finding names its regulation text. One table: each regime, its key here, and its IDs in the loan origination specification (from the `los` fields in `docs/traceability.md`). Say what is in neither repository: funds pricing, loan servicing, the general ledger.
- `docs/kickoff.md` (new): for a project team and a prospective vendor. What they get from this repository: the regime specifications, the evaluator tests, `docs/traceability.md`, and the open questions. Make the list of open questions from the entries with `Status: deferred` in `specs/regimes/issues/`: for each, the regime, the question, and who must decide it (the institution, counsel, a vendor). Say what the material is for: it sets the agenda of the first meeting, and the discovery of these regimes is done.
- The plain statement, in `README.md`, `docs/regimes.md` and `docs/kickoff.md`, in the words of `docs/traceability.md`: a script proved that each quote is in the pinned regulation text; nothing proves that a rule reads the regulation correctly; no lawyer reviewed the specifications.
- `docs/design/the-regime-specification-leads-the-evaluator.md` and `docs/design/the-record-carries-its-authority.md` (new): one premise each, in the form of the other design files. `docs/design/README.md` lists them.
- `docs/design/code-decides-agents-narrate.md`: one sentence that the regulation text of a narrator comes from the record.
- `README.md` and `docs/README.md`: the list of regimes, the new documents, `docs/traceability.md`, and the two checker commands. Keep the section "Related repository" of `README.md` and make it point to `docs/suite.md`. `AGENTS.md`, "Domain content": the regulation rules live in `specs/regimes/`.
- Each long-form file `specs/<key>.md`: one line below the title that says that `specs/regimes/<key>.md` replaces it for regulation content.
- `memory/`: only if this plan found something that cost time to find and that the documents above do not hold.

## Do not change

- Code, tests, a regime specification. `docs/traceability.md` (generated).

## Done when

- The gate passes.
""", depends=["e03-traceability"],
             touches=["README.md", "AGENTS.md", "docs/*", "specs/auditor.md", "specs/ecoa.md", "specs/fzd.md", "specs/hmda.md", "specs/hpml.md",
                      "specs/hvcre.md", "specs/narrative.md", "specs/vmi.md", "specs/ybs.md", "memory/*"],
             gate=("test -s docs/regimes.md && test -s docs/suite.md && test -s docs/kickoff.md && grep -q reg-driven-los-poc README.md && grep -q reg-driven-los-poc docs/suite.md && test -s docs/design/the-regime-specification-leads-the-evaluator.md "
                   "&& test -s docs/design/the-record-carries-its-authority.md && python3 scripts/trace_spec.py --matrix --check "
                   "&& python3 scripts/build_indexes.py --check && python3 scripts/check_context.py"),
             requirements=["R10"]),
        step("e05-verify", "Run the combined validation of the plan", f"""
A script does this step. It runs `{TOOL} verify`: the protected files, the pinned sources, the trace of each regime, the exports of the authorities, the traceability file, the registry and the full offline test suite. The gate runs it again, then the repository controls, the plan preflight and the Docker test image.

## Do not change

- Anything. If the gate fails, the step fails, and a person finds the step that caused it.

## Done when

- The gate passes.
""", depends=["e04-documents"], touches=["plans/reg-driven-regimes/steps/e05-verify.md"],
             gate=f"{TOOL} verify && python3 scripts/check_context.py && python3 scripts/plan_preflight.py plans/reg-driven-regimes && bash scripts/test_docker.sh",
             requirements=["R1", "R2", "R3", "R6", "R8", "R10"], agent="script", run=f"{TOOL} verify"),
        step("e06-live-check", "The operator runs one batch with a real model and records how the narrators did", f"""
This is an operator step. No agent does it. The loop makes no model call. See `reference/owner-decisions.md`, decision 10. To skip the check, the owner deletes this step.

## Why

Each test of this plan uses a fake model. A fake cannot show whether a real model keeps to the new rule (cite only the authorities of the record). A model that does not keep to it is not a wrong result: code writes the text instead. But the owner must know how often that happens.

## Operator action

1. Choose the provider. The default is a local Ollama model: it costs nothing and needs no reservation. For a provider API, do first what `AGENTS.md` requires ("OpenAI API spending" or "Anthropic API spending"): the estimate for 18 domain agents, the auditor and the narrative role with one retry each, the reservation in the ledger, and after the run the settlement.
2. Start the agents and run one batch with the narrative role on `tests/fixtures/loan_every_regime_fails.json`, and one on `sample_loan.json`, as `README.md` says.
3. Write `plans/reg-driven-regimes/results.md` (with `gist` front matter): the date, the provider and the model; for each batch the number of roles, the number of roles that code answered because the regime does not apply, the number of narratives that the model wrote and that were accepted, the number that code wrote after a rejected model text, and the citations that were rejected. No loan data and no raw model text.
4. Commit the file on the branch of this step.

## Do not change

- Code or a prompt. If the result is poor, that is a finding for the owner and for a later plan.

## Done when

- The gate passes.
""", depends=["e05-verify"], touches=["plans/reg-driven-regimes/results.md", "usage/*"],
             gate="test -s plans/reg-driven-regimes/results.md && python3 scripts/check_context.py", requirements=["R4"], agent="operator"),
    ]


def all_steps() -> list[tuple[str, str]]:
    return method_steps() + existing_steps() + runtime_steps() + new_steps() + closing_steps()


def main() -> int:
    check = "--check" in sys.argv[1:]
    steps = all_steps()
    names = {f"{sid}.md" for sid, _ in steps}
    if not check:
        for path in STEPS.glob("*.md"):
            status = re.search(r"(?m)^status: (\S+)", path.read_text(encoding="utf-8"))
            if status and status.group(1) != "pending":
                print(f"FAIL {path.name} has the status {status.group(1)}: the run has started. I do not write step files now.", file=sys.stderr)
                return 1
        STEPS.mkdir(exist_ok=True)
        for path in STEPS.glob("*.md"):
            if path.name not in names:
                path.unlink()
    wrong = []
    for sid, text in steps:
        path = STEPS / f"{sid}.md"
        if check:
            if not path.is_file() or path.read_text(encoding="utf-8") != text:
                wrong.append(path.name)
        else:
            path.write_text(text, encoding="utf-8")
    if check:
        wrong += sorted(p.name for p in STEPS.glob("*.md") if p.name not in names)
        for name in wrong:
            print(f"FAIL steps/{name} is not what make_steps.py writes", file=sys.stderr)
        if not wrong:
            print(f"ok   {len(steps)} step files are current")
        return 1 if wrong else 0
    print(f"ok   {len(steps)} step files written")
    return 0


if __name__ == "__main__":
    sys.exit(main())
