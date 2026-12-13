"""Everything about a narrative that code can own, so the model owns only phrasing.

* `deterministic_narrative`  a complete narrative written from the decision record alone (the fallback, and ground truth);
* `derived_assessments`      the evidence / data-quality / change blocks, derived from the record and the case, never the model;
* `check_narrative`          verifies a model narrative adds no fact the record, the case or the regulation text lacks, cites only
                              the authorities of the record, does not contradict the code-decided result, and is not empty.
                              Violations drive one retry, then the fallback.
"""
from __future__ import annotations

import json
import re
from decimal import Decimal, InvalidOperation
from typing import Any

from . import regimes
from .assemble import contradicts_result
from .narrative_schema import MAX_NARRATIVE_WORDS, MAX_SENTENCES, MIN_SENTENCES

MIN_NARRATIVE_CHARS = 60
_SENTENCE_END = re.compile(r"[.!?](?=\s|$)")
_BAD = ("not_satisfied", "unable_to_determine", "review_required", "not_eligible")
_DATE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
_NUMBER = re.compile(r"\d[\d,]*\.?\d*")
_ID = re.compile(r"\b[A-Za-z]+(?:-[A-Za-z0-9]+)+\b")

# What each evaluator deliberately does NOT decide. Code-owned (it used to be an open-ended prompt list that invited the model to
# opine from outside knowledge); the narrative states it as a plain limit of the review.
SCOPE_NOTES: dict[str, str] = regimes.scope_notes()      # `scope_note` in each `regime.yaml`


def _bad_rules(decision: dict[str, Any]) -> list[dict[str, Any]]:
    return [r for r in decision.get("rule_results", []) if r.get("outcome") in _BAD]


def _short_examiner_narrative(decision: dict[str, Any], domain: str, open_rules: list[str]) -> str:
    """The code-written examiner narrative: at most MAX_NARRATIVE_WORDS words, two or three sentences, built from the record only.

    The rule IDs that do not fit are counted ("and 4 more"); the scope note is kept only when the words and the sentences fit
    within the limits of the narrative check. Nothing is cut in a sentence."""
    first = (f"The review classified this case as '{decision['final_classification']}' with the result '{decision['compliance_result']}' "
             f"(determination status: {decision['determination_status']}).")
    if not open_rules:
        second = "No rule is outstanding."
    else:
        shown = list(open_rules)
        while True:
            hidden = len(open_rules) - len(shown)
            second = f"Follow-up needed: {', '.join(shown)}" + (f" and {hidden} more." if hidden else ".")
            if len((first + " " + second).split()) <= MAX_NARRATIVE_WORDS or len(shown) <= 1:
                break
            shown.pop()
    text = first + " " + second
    note = SCOPE_NOTES.get(domain, "").strip()
    if note:
        joined = text + " " + note
        if len(joined.split()) <= MAX_NARRATIVE_WORDS and len(_SENTENCE_END.findall(joined)) <= MAX_SENTENCES:
            text = joined
    return text


def deterministic_narrative(decision: dict[str, Any], domain: str) -> dict[str, Any]:
    """A complete, accurate narrative assembled from the decision record only (no model)."""
    cls, result, status = decision["final_classification"], decision["compliance_result"], decision["determination_status"]
    rules, bad = decision.get("rule_results", []), _bad_rules(decision)
    fine = [r for r in rules if r.get("outcome") not in _BAD]
    lines = [f"The deterministic review ({decision['evaluator']['name']} {decision['evaluator']['version']}) classified this case as '{cls}' "
             f"with the result '{result}' (determination status: {status})."]
    if bad:
        lines.append("These rules were not satisfied or could not be completed: " + " ".join(f"{r['rule_id']}: {r['message']}" for r in bad))
    if fine:                    # no count: no fact of the record holds it, so the grounding check would refuse it
        lines.append(("The other rules" if bad else "The rules") + " were satisfied or did not apply: " + ", ".join(r["rule_id"] for r in fine) + ".")
    reasoning = " ".join(lines)
    examiner = _short_examiner_narrative(decision, domain, [r["rule_id"] for r in bad])
    followups = [f"Obtain {m['field']}: {m['reason']}" for m in decision.get("missing_facts", [])]
    return {"reasoning": reasoning, "examiner_narrative": examiner, "status_change_narrative": "", "data_gaps_followups": followups}


def derived_assessments(decision: dict[str, Any], case: dict[str, Any] | None) -> dict[str, Any]:
    """Evidence, data-quality and change blocks, derived from the record and the case (the model no longer writes these)."""
    missing = decision.get("missing_facts", [])
    documents = [f"{e.get('type', 'document')} ({e.get('id', '')})" for e in (case or {}).get("evidence", []) if isinstance(e, dict)]
    determined = decision["determination_status"] == "Determined"
    rating = "Insufficient" if decision["determination_status"] == "Unable To Determine" else ("Sufficient" if determined and not missing else "Partially Sufficient")
    issues = [f"{m['field']}: {m['reason']}" for m in missing] + [f"{e['field']}: {e['reason']}" for e in decision.get("validation_errors", [])]
    return {
        "evidence_assessment": {"rating": rating, "primary_evidence_present": documents, "primary_evidence_missing": [m["field"] for m in missing],
                                "secondary_evidence_present": [], "secondary_evidence_missing": []},
        "data_quality": {"completeness": "High" if not missing else ("Moderate" if len(missing) <= 3 else "Low"), "issues": issues},
        "change_assessment": {"status_changed": False, "prior_status": None, "triggering_evidence": None},
    }


def _normal(token: str) -> str | None:
    try:
        return format(Decimal(token.replace(",", "").rstrip(".")).normalize(), "f")
    except InvalidOperation:
        return None


def allowed_numbers(*sources: str) -> set[str]:
    found: set[str] = set()
    for text in sources:
        for token in _NUMBER.findall(text):
            n = _normal(token)
            if n is not None:
                found.add(n)
    return found


_PARAS = r"(?:\([A-Za-z0-9]{1,5}\))"
_NUM = r"\d+[a-z]?(?:\.\d+)?(?:-\d+)?"
# A citation of a regulation or a statute: "12 CFR 1002.9(b)(2)", "15 U.S.C. 1691(a)", "§ 1002.9", "section 701(a)", "1002.9(b)".
_CITATION = re.compile(
    r"(?:\b(?P<code>\d{1,2}\s*(?:C\.?\s?F\.?\s?R\b\.?|U\.?\s?S\.?\s?C\b\.?))\s*(?:§§?\s*|[Ss]ections?\s+)?(?P<part>[Pp]art\s+)?(?P<num>" + _NUM + r")"
    r"|(?:§§?\s*|\b[Ss]ections?\s+)(?P<snum>\d+[a-z]?\.\d+|\d{3,}[a-z]?|\d+[a-z]?(?=\())"
    r"|\bRegulation\s+[A-Z]{1,2},?\s+(?P<rnum>\d{3,4}\.\d+)"
    r"|(?<![\w.,$])(?P<bnum>\d{3,4}\.\d+)(?=\())"
    r"(?P<paras>" + _PARAS + r"*)"
    r"(?:\s+[Aa]ppendix\s+(?P<appendix>[A-Z])\b(?:,?\s*(?:paragraph|¶)\s*(?P<item>\d+(?:\.[ivx]+)?))?"
    r"|,?\s*(?:HVCRE exposure\s+)?paragraph\s*(?P<more>" + _PARAS + r"+))?"
    r"(?P<also>(?:\s*(?:,\s*(?:and\s+|or\s+)?|and\s+|or\s+)" + _PARAS + r"+)*)")


def _kind(group: str) -> str:
    inner = group[1:-1]
    if inner.isdigit():
        return "number"
    if inner and set(inner) <= set("ivx"):
        return "roman"
    return "upper" if inner.isupper() else "lower"


def _citations(text: str) -> list[tuple[str, str, str]]:
    """[(matched text, title and code or "", paragraph named)]. "(a)(1), (4)" names (a)(1) and (a)(4)."""
    found: list[tuple[str, str, str]] = []
    for match in _CITATION.finditer(text):
        code = re.sub(r"[\s.]", "", match["code"] or "").upper()
        number = match["num"] or match["snum"] or match["rnum"] or match["bnum"]
        if match["appendix"]:
            body = f"part {number} appendix {match['appendix']} {match['item'] or ''}".strip()
            found.append((match[0].strip(), code, body))
            continue
        head = f"part {number}" if match["part"] else number
        paragraphs = re.findall(_PARAS, (match["paras"] or "") + (match["more"] or ""))
        found.append((match[0].strip(), code, head + "".join(paragraphs)))
        for sibling in re.findall(_PARAS + r"+", match["also"] or ""):
            parts = re.findall(_PARAS, sibling)
            # The first paragraph of a section is a letter or a number, so "(i)" there is a letter: "1026.43(i)(2), (b)(15)" names (b)(15).
            kind_at = lambda i: "lower" if i == 0 and len(paragraphs[0]) == 3 and _kind(paragraphs[0]) == "roman" else _kind(paragraphs[i])  # noqa: E731
            level = next((i for i in range(len(paragraphs) - 1, -1, -1) if kind_at(i) == _kind(parts[0])), max(len(paragraphs) - 1, 0))
            paragraphs = paragraphs[:level] + parts
            found.append((match[0].strip(), code, head + "".join(paragraphs)))
    return found


def record_citations(authorities: list[dict[str, Any]]) -> list[str]:
    """The `cite` of each authority, once each, in the order of the record."""
    return list(dict.fromkeys(str(a["cite"]) for a in authorities))


def citation_violations(text: str, cites: list[str], wording: str = "") -> list[str]:
    """Citations in `text` that name a paragraph which no `cite` of an authority (and no code-written `wording`) names.

    A shorter form is accepted when it names the same paragraph: "§ 1002.5(d)(1)" for "12 CFR 1002.5(d)(1)". A parent
    paragraph or a whole section is a different paragraph."""
    allowed = [found for source in [*cites, wording] for found in _citations(source)]
    return list(dict.fromkeys(
        f"the citation '{shown}' is not a citation of an authority in the decision record"
        for shown, code, body in _citations(text)
        if not any(body == other and (not code or not theirs or code == theirs) for _, theirs, other in allowed)))


def _without_code_wording(text: str, decision: dict[str, Any]) -> str:
    """`text` without its verbatim copies of wording that code wrote: the record's rule messages and reasons, and the scope notes.

    The contract tells the model to repeat the record's own words, and that wording can name a paragraph that no authority has."""
    results = list(decision.get("rule_results", []))
    for subject in decision.get("subject_results", []):
        results += subject.get("rule_results", [])
    wording = [r.get("message", "") for r in results]
    wording += [f.get("reason", "") for key in ("missing_facts", "validation_errors") for f in decision.get(key, [])]
    wording += SCOPE_NOTES.values()
    for phrase in sorted({str(w).strip().rstrip(".") for w in wording}, key=len, reverse=True):
        if phrase:
            text = text.replace(phrase, " ")
    return text


def grounding_violations(text: str, decision: dict[str, Any], case: Any, regulations: str, cross_regime: bool = False, extra: str = "",
                         cites: list[str] | None = None, wording: str = "") -> list[str]:
    """Numbers, dates and identifiers in `text` that the decision record, the case, the regulation text (and `extra`, wording the catalog
    supplies) do not contain, a citation that no authority has, and a claim that contradicts the code-decided result.

    The citations allowed are `cites` (default: those of the record's authorities) and those in `extra` and `wording`, which code wrote."""
    source = json.dumps(decision, default=str) + json.dumps(case, default=str) + regulations + extra
    if cites is None:
        cites = record_citations(decision.get("authorities") or [])
    own = _without_code_wording(text, decision)
    violations = citation_violations(own, cites, extra + "\n" + wording)
    known = allowed_numbers(source)
    for token in dict.fromkeys(_NUMBER.findall(_CITATION.sub(" ", own))):          # citations are judged above
        n = _normal(token)
        if n is not None and (len(n.replace(".", "").replace("-", "")) > 1 or "." in token) and n not in known:
            violations.append(f"the number '{token.rstrip('.')}' does not appear in the decision record, the case, or the regulation text")
    source_lower = source.lower()
    for date in dict.fromkeys(_DATE.findall(text)):
        if date not in source:
            violations.append(f"the date '{date}' does not appear in the decision record or the case")
    for ident in dict.fromkeys(_ID.findall(text)):
        if any(c.isdigit() for c in ident) and ident.lower() not in source_lower:
            violations.append(f"the identifier '{ident}' does not appear in the decision record or the case")
    note = contradicts_result(decision.get("compliance_result", ""), text, cross_regime)
    if note:
        violations.append(note)
    return violations


def check_narrative(narrative: dict[str, Any] | None, decision: dict[str, Any], case: Any, regulations: str,
                    cross_regime: bool = False) -> list[str]:
    """Violations in a model narrative (empty list = acceptable). The decision record, the case and the regulation text are the
    only sources of fact; the narrative may restate them, never extend them."""
    if not isinstance(narrative, dict):
        return ["the reply did not contain the required narrative object"]
    text = narrative.get("examiner_narrative")
    if not isinstance(text, str) or len(text.strip()) < MIN_NARRATIVE_CHARS:
        return ["the examiner narrative is empty or too short to explain the decision record"]
    problems: list[str] = []
    words = len(text.split())
    if words > MAX_NARRATIVE_WORDS:
        problems.append(f"the examiner narrative has {words} words; the limit is {MAX_NARRATIVE_WORDS}")
    sentences = len(_SENTENCE_END.findall(text.strip() if text.strip()[-1:] in ".!?" else text.strip() + "."))
    if not MIN_SENTENCES <= sentences <= MAX_SENTENCES:
        problems.append(f"the examiner narrative has {sentences} sentences; write {MIN_SENTENCES} to {MAX_SENTENCES}")
    return problems + grounding_violations(text, decision, case, regulations, cross_regime)


def retry_message(violations: list[str], cites: list[str]) -> str:
    named = ("Cite a regulation or a statute only with these citations of the authorities in the decision record: " + "; ".join(cites) + ". "
             if cites else "The decision record has no authority, so cite no regulation and no statute. ")
    return ("Your examiner narrative cannot be accepted:\n" + "\n".join(f"- {v}" for v in violations[:8]) +
            f"\n\nRewrite it in two to four sentences and at most {MAX_NARRATIVE_WORDS} words. Use ONLY facts, numbers, dates and names that appear in the decision record (the tool result). " + named +
            "Do not add, infer, compute or round anything. State the classification and result exactly as the record gives them. "
            "If something is not in the record, leave it out. Reply with the same JSON object: {\"narrative\": {\"examiner_narrative\": \"...\"}}.")
