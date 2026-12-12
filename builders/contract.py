"""The builder contract in code: what a regime specification gives a builder, and what a prompt body must be. No model is involved.

The same checks apply to a body from a model build, to a body from a file (`build body`) and to a committed prompt
(`build verify-prompts`).
"""
from __future__ import annotations

import importlib.util
import re
from functools import lru_cache
from pathlib import Path
from types import ModuleType
from typing import Any

import yaml

from agent_prompts import load_agent
from compliance_common.narrative import _CITATION, citation_violations

from .prompts import HARNESS_SECTIONS, _split, inject_tool_blocks

REPO = Path(__file__).resolve().parent.parent
REQUIRED_SECTIONS = ("Purpose", "Terminology (use exactly these)", "What You Must Not Do")
_RULE_ID = re.compile(r"\b[A-Z][A-Z0-9]*(?:-(?:[A-Z0-9]+\b|\*))+")
_LIST_MARKER = re.compile(r"(?m)^\s*\d+\.(?=\s)")
_WORDS = ("one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|"
          "twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand")
_SPELLED = re.compile(rf"\b(?:{_WORDS})(?:[- ](?:{_WORDS}))*[- ](?:(?:business|calendar)[- ])?(?:days?|months?|years?|percent|percentage points?)\b", re.I)


# A limit on the words, sentences or characters of the output, in digits or in words. The harness states the limits in its own blocks.
_OUTPUT_LIMIT = re.compile(rf"\b(?:at most|no more than|not more than|maximum of|up to|under|fewer than|limit of)\s+(?:\d[\d,]*|(?:{_WORDS}))(?:[- ](?:{_WORDS}))*\s+(?:words?|sentences?|characters?|lines?)\b"
                           rf"|\b(?:\d[\d,]*|(?:{_WORDS}))(?:[- ](?:{_WORDS}))*[- ]?(?:words?|sentences?)\s+(?:or fewer|or less|maximum|max)\b|\bword limit\b", re.I)
# The labels of the old paragraph form of a finding.
_OLD_FORM = re.compile(r"\b(?:Requirement|Condition|Basis|Effect):")


@lru_cache(maxsize=1)
def _checker() -> ModuleType:
    """scripts/check_regime_spec.py, loaded by path: it is the one reader of the specification format."""
    spec = importlib.util.spec_from_file_location("check_regime_spec", REPO / "scripts" / "check_regime_spec.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def spec_text(repo: Path, domain: str) -> str:
    path = repo / "specs" / "regimes" / f"{domain}.md"
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def regime_spec(repo: Path, domain: str) -> list[dict[str, Any]]:
    """The requirements of specs/regimes/<domain>.md: ID, basis, citations, outcomes. Empty when there is no specification."""
    if not spec_text(repo, domain):
        return []
    return [{"id": rid, "basis": data.get("basis", ""),
             "citations": list(dict.fromkeys(str(a.get("cite", "")) for a in data.get("authority") or [])),
             "outcomes": list(data.get("outcomes") or [])}
            for rid, data in _checker().parse(domain, repo)["requirements"].items()]


def _named_in_spec(repo: Path, domain: str) -> str:
    """The title and the Scope section. A citation there names the regime, so a prompt can use it too."""
    text = spec_text(repo, domain)
    title = re.search(r"(?m)^title:\s*(.+)$", text)
    scope = re.search(r"(?ms)^## Scope\s*$(.*?)(?=^## )", text)
    return "\n".join(m.group(1) for m in (title, scope) if m)


def rule_ids(repo: Path, domain: str) -> list[dict[str, Any]]:
    """The rule IDs and outcomes of the specification, with the requirement sentence of the template catalog when it has one."""
    path = repo / "compliance_common" / "templates" / "catalog" / f"{domain}.yaml"
    catalog = (yaml.safe_load(path.read_text(encoding="utf-8")) if path.is_file() else None) or {}
    sentences = {e["match"]: e.get("requirement", "") for e in catalog.get("rules") or []}
    return [{"rule_id": r["id"], "outcomes": r["outcomes"], **({"requirement": sentences[r["id"]]} if r["id"] in sentences else {})}
            for r in regime_spec(repo, domain)]


def extras_keys(domain: str) -> list[str]:
    """The names of the report objects that the committed adapter derives from a record. A new domain has the default name."""
    from compliance_mcp.registry import adapter
    try:
        return list(adapter(domain).extras({}))
    except ModuleNotFoundError:
        return [f"{domain}_evaluation"]


def _citation_problems(text: str, repo: Path, domain: str | None) -> list[str]:
    cites = [c for r in regime_spec(repo, domain) for c in r["citations"]] if domain else []
    wording = _named_in_spec(repo, domain) if domain else ""
    return [v.replace("an authority in the decision record", "the regime specification") for v in citation_violations(text, cites, wording)]


def body_violations(body: str, domain: str, repo: Path = REPO) -> list[str]:
    """What is wrong with a prompt body (empty list = acceptable)."""
    text = body.strip()
    problems: list[str] = []
    if text.startswith("Agent: "):
        problems.append("the body has a header line; the harness writes it")
    _, intro, sections = _split("header\n" + text)
    titles = [title for title, _ in sections]
    problems += [f"the body has the section '{t}', which the harness writes" for t in titles if t in HARNESS_SECTIONS]
    problems += [f"the body lacks the section '## {name}'" for name in REQUIRED_SECTIONS if name not in titles]
    if not intro.strip().startswith("You are the ") or "you do not " not in intro.lower():
        problems.append("the body must start with the intro line: 'You are the <Name>. You explain deterministic results; you do not decide them.'")
    problems += _citation_problems(text, repo, domain)
    problems += [f"the body holds a word limit of the output ('{m.group(0).strip()}'); the harness owns the limits" for m in _OUTPUT_LIMIT.finditer(text)]
    problems += [f"the body has the word '{m.group(0)}' of the old paragraph form; code writes the finding lines" for m in _OLD_FORM.finditer(text)]
    rest = _LIST_MARKER.sub(" ", _RULE_ID.sub(" ", _CITATION.sub(" ", text)))
    numbers = re.findall(r"\d[\d,.]*", rest) + [m.group(0) for m in _SPELLED.finditer(rest)]
    problems += [f"the body holds the number '{n.rstrip('.,')}'; the evaluator owns the numbers of a regulation" for n in dict.fromkeys(numbers)]
    return problems


def prompt_violations(path: Path, repo: Path = REPO) -> list[str]:
    """What is wrong with a committed prompt. A prompt with no tool has no regime specification, so it can cite nothing."""
    agent, text = load_agent(path), path.read_text(encoding="utf-8")
    tool = agent.get("tool")
    if not tool:
        return _citation_problems(text.partition("\n")[2], repo, None)
    domain = tool.removesuffix("_evaluate")
    _, intro, sections = _split(text)
    body = intro + "".join(part for title, part in sections if title not in HARNESS_SECTIONS)
    problems = body_violations(body, domain, repo)
    if not spec_text(repo, domain):
        problems.insert(0, f"specs/regimes/{domain}.md does not exist")
    case_key = None if agent["key"] == "auditor" else f"{agent['key']}_case"
    if inject_tool_blocks(text, tool, case_key) != text:
        problems.append("the standard blocks are stale (run: python3 -m builders.build prompts)")
    return problems


def verify_prompts(keys: list[str] | None = None, repo: Path = REPO) -> dict[str, list[str]]:
    """{agent key: violations} for each prompt, or for the prompts of `keys`."""
    directory = repo / "prompts"
    paths = [directory / f"{k}.md" for k in keys] if keys else sorted(directory.glob("*.md"))
    return {p.stem: prompt_violations(p, repo) if p.is_file() else [f"prompts/{p.name} does not exist"] for p in paths}
