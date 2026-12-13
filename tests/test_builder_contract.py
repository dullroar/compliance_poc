"""The builder contract: the regime specification is the input, a body from a file passes the same checks, and a provider call needs a reservation."""
import contextlib
import io
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import yaml

from agent_prompts import load_agent
from agents import backends
from builders import build as B
from builders import contract, spending
from builders.sourcing import Fetched, LiveFetcher, check, load_lock, load_registry, normalize

ROOT = Path(__file__).resolve().parents[1]
MODEL = "claude-haiku-5-5"

GOOD_BODY = """You are the ECOA Compliance Agent. You explain deterministic results; you do not decide them.

## Purpose
Explain the record of the Equal Credit Opportunity Act (Regulation B) review, for example (ECOA-MARITAL-INQUIRY) and 12 CFR 1002.5(d)(1).

## Terminology (use exactly these)
- ECOA = Equal Credit Opportunity Act. Never invent expansions.

## What You Must Not Do
- Do not output a classification, a status or a rule outcome.
"""

SPEC = """---
regime: ecoa
title: Equal Credit Opportunity Act (Regulation B)
---

## Scope

The credit decision.

## Out of scope

Pricing under 12 CFR 1002.99.

## Requirements

### ECOA-MARITAL-INQUIRY

```yaml
basis: regulatory
authority:
  - cite: "12 CFR 1002.5(d)(1)"
outcomes: [satisfied, not_satisfied]
```
"""


class TempRepo(unittest.TestCase):
    def setUp(self):
        self.repo = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.repo, True)
        (self.repo / "specs" / "regimes").mkdir(parents=True)
        (self.repo / "specs" / "regimes" / "ecoa.md").write_text(SPEC, encoding="utf-8")
        (self.repo / "prompts").mkdir()

    def body_file(self, text):
        path = self.repo / "body.md"
        path.write_text(text, encoding="utf-8")
        return path

    def build(self, text=GOOD_BODY):
        return B.build_body("ecoa", self.body_file(text), self.repo)


class BuildContextTests(TempRepo):
    def test_the_model_build_sends_the_three_inputs(self):
        class Recorder:
            payloads = []

            def complete(self, system, messages, json_mode=True):
                self.payloads.append(json.loads(messages[-1]["content"]))
                return json.dumps({"proposed_issues": ["## ECOA-NEW\nKind: gap\nStatus: open"]} if system.startswith("Agent: mcp_builder")
                                  else {"prompt_body": GOOD_BODY})

        shutil.copytree(ROOT / "compliance_mcp" / "ecoa", self.repo / "compliance_mcp" / "ecoa", ignore=shutil.ignore_patterns("__pycache__"))
        registry = load_registry()
        status = check({"domains": {"ecoa": registry["domains"]["ecoa"]}}, {"sources": {}}, _OfflineFetcher())[0]
        backend = Recorder()
        report = B.build_domain("ecoa", status, registry, {"sources": {}}, backend, self.repo)

        mcp, agent = backend.payloads
        expected = [{"id": "ECOA-MARITAL-INQUIRY", "basis": "regulatory", "citations": ["12 CFR 1002.5(d)(1)"],
                     "outcomes": ["satisfied", "not_satisfied"]}]
        self.assertEqual((mcp["regime_spec"], agent["regime_spec"]), (expected, expected))
        self.assertEqual([r["rule_id"] for r in agent["rule_ids"]], ["ECOA-MARITAL-INQUIRY"])
        self.assertEqual(agent["extras_keys"], ["ecoa_evaluation"])
        self.assertNotIn("long_form_spec", agent)
        self.assertEqual(report.state, "staged")
        self.assertIn("ECOA-NEW", (self.repo / report.stage_dir / "proposed_issues.md").read_text())

    def test_the_builder_prompts_name_the_inputs_that_the_build_sends(self):
        agent = (ROOT / "builders" / "agent_builder.md").read_text()
        for name in ("regime_spec", "rule_ids", "extras_keys"):
            self.assertIn(name, agent)
        self.assertNotIn("long_form_spec", agent)
        self.assertIn("proposed_issues", (ROOT / "builders" / "mcp_builder.md").read_text())

    def test_the_builder_cannot_write_the_authorities(self):
        self.assertFalse(B.allowed_mcp_path("ecoa", "compliance_mcp/ecoa/pack/authorities.yaml"))


class _OfflineFetcher:
    def fetch(self, source):
        raw = f"<SECTION>text of {source['id']}</SECTION>".encode()
        from builders.sourcing import Fetched, normalize
        return Fetched(raw, normalize(raw), "2026-11-01", "https://example.test/x")


class BodyTests(TempRepo):
    def test_body_builds_a_prompt_with_header_blocks_and_version(self):
        path = self.build()
        agent = load_agent(path)
        self.assertEqual((agent["key"], agent["version"], agent["tool"]), ("ecoa", "0.1.0", "ecoa_evaluate"))
        self.assertIn("## Your Tool", agent["system_prompt"])
        self.assertTrue(path.read_text().endswith(B.narrative_contract()))
        self.assertEqual(self.build().read_text(), path.read_text())                              # same body: same version
        self.assertEqual(load_agent(self.build(GOOD_BODY + "- Say less.\n"))["version"], "0.1.1")  # changed body: patch bump
        self.assertEqual(B.rebuild_prompts(prompts_dir=self.repo / "prompts"), {})
        self.assertEqual(B.verify_prompts(repo=self.repo), {"ecoa": []})

    def test_body_refuses_what_the_agent_must_not_hold(self):
        cases = {"a number": "- Notify within 30 days.\n", "a spelled number": "- Notify within thirty days.\n",
                 "a citation that the specification lacks": "- See 12 CFR 1002.9(a)(1).\n",
                 "a parent of a specified paragraph": "- See 12 CFR 1002.5.\n",
                 "a citation from Out of scope": "- See 12 CFR 1002.99.\n",
                 "a harness section": "\n## How You Work\nCall the tool.\n"}
        for name, line in cases.items():
            with self.subTest(name), self.assertRaises(B.BodyRefused):
                self.build(GOOD_BODY + line)
        for name, body in {"no section": GOOD_BODY.replace("## Purpose", "## Aim"), "no intro": GOOD_BODY.replace("You are the", "We are")}.items():
            with self.subTest(name), self.assertRaises(B.BodyRefused):
                self.build(body)
        self.assertFalse((self.repo / "prompts" / "ecoa.md").exists())

    def test_body_refuses_an_output_word_limit_and_the_old_paragraph_form(self):
        cases = {"at most, with a digit": "- Write at most 80 words.\n", "no more than, with a word": "- Write no more than two sentences.\n",
                 "words or fewer": "- Keep it to 50 words or fewer.\n", "the phrase word limit": "- Respect the word limit.\n",
                 "Requirement:": "- Requirement: the lender sends the notice.\n", "Condition:": "- Condition: the loan is closed.\n",
                 "Basis:": "- Basis: regulatory.\n", "Effect:": "- Effect: the result changes.\n"}
        for name, line in cases.items():
            with self.subTest(name):
                self.assertTrue(B.body_violations(GOOD_BODY + line, "ecoa", self.repo), name)
                with self.assertRaises(B.BodyRefused):
                    self.build(GOOD_BODY + line)
        self.assertEqual(B.body_violations(GOOD_BODY, "ecoa", self.repo), [])

    def test_the_standard_blocks_are_true_for_the_auditor_and_for_an_authority_with_no_quote(self):
        from builders.prompts import role_block, tool_block
        auditor = tool_block("auditor_evaluate", None)
        self.assertNotIn("found in the user message", auditor)
        self.assertIn("The user message does not hold it", auditor)
        self.assertIn("`ecoa_case` object from the user message", tool_block("ecoa_evaluate", "ecoa_case"))
        self.assertNotIn("each has a citation and a quote", role_block("auditor_evaluate"))
        self.assertIn("authority with no quote has a citation only", role_block("auditor_evaluate"))
        self.assertIn("Do not quote an authority that has no quote", B.narrative_contract())

    def test_the_builder_prompts_state_the_tight_forms_and_do_not_depend_on_the_plan(self):
        agent = (ROOT / "builders" / "agent_builder.md").read_text()
        mcp = (ROOT / "builders" / "mcp_builder.md").read_text()
        for text in (agent, mcp):
            self.assertIn("point to the regulation, do not explain it", text)
            self.assertIn("docs/regimes.md", text)
            self.assertNotIn("plans/regaudit", text)
        for word in ("Requirement:", "Condition:", "Basis:", "Effect:", "examiner_narrative"):
            self.assertIn(word, agent)
        for word in ("25 words", "scripts/check_wording.py", "`cite`", "`action`", "`label`", "`why`"):
            self.assertIn(word.replace("25 words", "at most 25 words"), mcp)
        for text in (agent, mcp):
            self.assertRegex(text.splitlines()[0], r"Agent Version: 0\.3\.0 ")

    def test_body_command_reports_the_refusal_and_writes_nothing(self):
        out = io.StringIO()
        with mock.patch.object(B, "REPO", self.repo), contextlib.redirect_stdout(out):
            code = B.main(["body", "--domain", "ecoa", "--file", str(self.body_file(GOOD_BODY + "- 45 days.\n"))])
        self.assertEqual(code, 1)
        self.assertIn("'45'", out.getvalue())
        self.assertFalse((self.repo / "prompts" / "ecoa.md").exists())


class VerifyPromptsTests(TempRepo):
    def verify(self):
        out = io.StringIO()
        with mock.patch.object(B, "REPO", self.repo), contextlib.redirect_stdout(out):
            code = B.main(["verify-prompts", "--domain", "ecoa"])
        return code, out.getvalue()

    def test_passes_on_a_good_prompt_and_fails_on_a_citation_the_specification_lacks(self):
        path = self.build()
        self.assertEqual(self.verify()[0], 0)
        path.write_text(path.read_text().replace("12 CFR 1002.5(d)(1)", "12 CFR 1002.9(b)(2)"))
        code, out = self.verify()
        self.assertEqual(code, 1)
        self.assertIn("1002.9(b)(2)", out)

    def test_fails_on_a_number_stale_blocks_and_a_missing_prompt(self):
        self.assertEqual(self.verify()[0], 1)
        path = self.build()
        good = path.read_text()
        path.write_text(good.replace("narrator, not an investigator", "researcher"))
        self.assertIn("stale", self.verify()[1])
        path.write_text(good.replace("Never invent expansions.", "The limit is 36 percent."))
        self.assertIn("'36'", self.verify()[1])

    def test_a_prompt_with_no_tool_can_cite_nothing(self):
        path = self.repo / "prompts" / "narrative.md"
        path.write_text("Agent: narrative | Name: N | Agent Version: 0.1.0 | Track: T | Output: markdown\n\nWrite at most 150 words.\n")
        self.assertEqual(contract.prompt_violations(path, self.repo), [])
        path.write_text(path.read_text() + "Cite 12 CFR 1002.9(a).\n")
        self.assertTrue(contract.prompt_violations(path, self.repo))


class FakeClient:
    """Stands for anthropic.Anthropic; records each request."""

    def __init__(self):
        self.requests = []
        self.messages = self

    def create(self, **request):
        self.requests.append(request)
        block = type("Block", (), {"type": "text", "text": "{}"})
        return type("Response", (), {"stop_reason": "end_turn", "content": [block]})()


class SpendingGuardTests(unittest.TestCase):
    def setUp(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, True)
        self.ledger = tmp / "usage" / "ledger.jsonl"
        self.ledger.parent.mkdir()
        self.estimator = spending._estimator()
        self.write({"event": "baseline_unknown"}, {"event": "baseline_verified", "prior_usd": "0"})

    def write(self, *rows):
        with self.ledger.open("a") as f:
            f.writelines(json.dumps(r) + "\n" for r in rows)

    def reserve(self, rid="r1", attempts=2, input_tokens=100_000, output_tokens=backends.ANTHROPIC_MAX_TOKENS, model=MODEL):
        self.write({"event": "reservation", "reservation_id": rid, "bound_usd": "0.05", "model": model, "attempts": attempts,
                    "input_tokens_per_attempt": input_tokens, "output_tokens_per_attempt": output_tokens,
                    "pricing_checked": self.estimator.PRICE_CHECKED, "tier": "standard"})

    def guard(self, rid="r1", client=None):
        return spending.ReservedAnthropicBackend(rid, MODEL, ledger=self.ledger, client=client or FakeClient())

    def test_run_refuses_a_provider_call_with_no_reservation_and_makes_no_request(self):
        def forbidden(*args, **kwargs):
            raise AssertionError("a refused run must not fetch or call the provider")
        for provider in ("anthropic", "openai"):
            err = io.StringIO()
            with self.subTest(provider), mock.patch.dict("os.environ", {"COMPLIANCE_PROVIDER": provider}), \
                    mock.patch.object(B, "LiveFetcher", forbidden), mock.patch.object(B, "run_builds", forbidden), \
                    mock.patch.object(backends.Backend, "_make_client", forbidden), contextlib.redirect_stderr(err):
                self.assertEqual(B.main(["run"]), 1)
            self.assertIn("REFUSED", err.getvalue())

    def test_a_local_model_needs_no_reservation(self):
        backend = B.run_backend("ollama", "a-local-model", None)
        self.assertEqual(backend.provider, "ollama")

    def test_unknown_settled_or_unfit_reservations_are_refused(self):
        self.reserve("other-model", model="claude-opus-5-5")
        self.reserve("short-output", output_tokens=100)
        self.reserve("settled")
        self.write({"event": "settlement", "reservation_id": "settled", "cost_usd": "0.01"})
        for rid in (None, "absent", "other-model", "short-output", "settled"):
            with self.subTest(rid), self.assertRaises(spending.SpendingRefused):
                self.guard(rid)

    def test_the_reserved_bounds_hold_in_the_caller(self):
        self.reserve(attempts=2)
        client, before = FakeClient(), None
        guard = self.guard(client=client)
        before = self.ledger.read_bytes()
        with self.assertRaises(spending.SpendingRefused):
            guard.complete("s", [{"role": "user", "content": "x" * 100_000}])        # over the input bound
        self.assertEqual(client.requests, [])
        for _ in range(2):
            guard.complete("system", [{"role": "user", "content": "hello"}])
        with self.assertRaises(spending.SpendingRefused):
            guard.complete("system", [{"role": "user", "content": "hello"}])          # the attempts are used
        self.assertEqual(len(client.requests), 2)
        self.assertEqual(client.requests[0]["max_tokens"], backends.ANTHROPIC_MAX_TOKENS)
        self.assertEqual(self.ledger.read_bytes(), before)                              # the guard never writes the ledger
        with self.assertRaises(spending.SpendingRefused):
            self.guard()                                                                # one reservation, one run


class SourceRegistryTests(unittest.TestCase):
    def test_each_regime_is_registered_with_the_sources_of_its_pack_manifest(self):
        registry, lock = load_registry(), load_lock()

        class Pinned(LiveFetcher):
            """Reads the pinned file in place of a fetch. It makes no network call."""

            def fetch(self, source):
                raw = (ROOT / source["snapshot"]).read_bytes()
                return Fetched(raw, normalize(raw, source.get("select_regex")), "", source.get("url", ""))

        for key, entry in registry["domains"].items():
            manifest = yaml.safe_load((ROOT / "compliance_mcp" / key / "pack" / "manifest.yaml").read_text(encoding="utf-8"))
            with self.subTest(regime=key):
                pinned = {s["local_path"]: s for s in manifest["sources"] if "/pack/sources/" in s.get("local_path", "")}
                registered = {s["snapshot"]: s for s in entry["sources"] if s.get("snapshot")}
                self.assertEqual(set(registered), set(pinned))
                fetchable = [s for s in entry["sources"] if s["kind"] != "manual"]
                states = [s.state for s in check({"domains": {key: {"sources": fetchable}}}, lock, Pinned())[0].sources]
                self.assertEqual(set(states), {"unchanged"})

    def test_the_agent_name_and_track_of_ybs_say_classification(self):
        entry = load_registry()["domains"]["ybs"]
        self.assertNotIn("Eligibility", entry["agent_name"] + entry["agent_track"])

    def test_each_ecfr_title_has_its_own_date(self):
        fetcher = LiveFetcher()
        titles = {"titles": [{"number": 12, "up_to_date_as_of": "2026-01-02"}, {"number": 32, "up_to_date_as_of": "2026-01-01"}]}
        fetcher._get = lambda url: json.dumps(titles).encode()
        self.assertEqual((fetcher.ecfr_date(12), fetcher.ecfr_date(32)), ("2026-01-02", "2026-01-01"))


if __name__ == "__main__":
    unittest.main()
