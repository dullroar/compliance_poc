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
from .templates import examiner

MIN_NARRATIVE_CHARS = 120
_BAD = ("not_satisfied", "unable_to_determine", "review_required", "not_eligible")
_DATE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
_NUMBER = re.compile(r"\d[\d,]*\.?\d*")
_ID = re.compile(r"\b[A-Za-z]+(?:-[A-Za-z0-9]+)+\b")

# What each evaluator deliberately does NOT decide. Code-owned (it used to be an open-ended prompt list that invited the model to
# opine from outside knowledge); the narrative states it as a plain limit of the review.
SCOPE_NOTES: dict[str, str] = regimes.scope_notes()      # `scope_note` in each `regime.yaml`


def _bad_rules(decision: dict[str, Any]) -> list[dict[str, Any]]:
    return [r for r in decision.get("rule_results", []) if r.get("outcome") in _BAD]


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
    examiner = " ".join([lines[0]] + ([f"The following need follow-up: {', '.join(r['rule_id'] for r in bad)}."] if bad else ["No rule is outstanding."]) + [SCOPE_NOTES.get(domain, "")]).strip()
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
            level = next((i for i in range(len(paragraphs) - 1, -1, -1) if _kind(paragraphs[i]) == _kind(parts[0])), max(len(paragraphs) - 1, 0))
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
    parts = [str(narrative.get(k, "")) for k in ("reasoning", "examiner_narrative", "status_change_narrative")]
    parts += [str(x) for x in narrative.get("data_gaps_followups") or []]
    text = "\n".join(p for p in parts if p)
    if len(text.strip()) < MIN_NARRATIVE_CHARS:
        return ["the narrative is empty or too short to explain the decision record"]
    return grounding_violations(text, decision, case, regulations, cross_regime)


def check_paragraphs(reply: Any, expected: list[dict[str, Any]], decision: dict[str, Any], case: Any, regulations: str, domain: str) -> dict[str, list[str]]:
    """{rule_id: violations} for each expected examiner paragraph (empty list = acceptable), judged on the model's `examiner_paragraphs`.

    Each paragraph must have the five parts in order, the rule id and citation, the record's own words, the outcome and result words, an
    action and a length between the floor and the regime limit (templates.examiner.check_paragraph), add no number, date or identifier that
    the record, the case, the regulation text or the catalog entry lacks, and not contradict the result. Entries the code did not ask for are ignored."""
    if not expected:
        return {}
    entries = reply.get("examiner_paragraphs") if isinstance(reply, dict) else None
    found: dict[str, list[Any]] = {}
    for entry in entries if isinstance(entries, list) else []:
        if isinstance(entry, dict) and isinstance(entry.get("rule_id"), str):
            found.setdefault(entry["rule_id"], []).append(entry.get("text"))
    out: dict[str, list[str]] = {}
    for paragraph in expected:
        key = paragraph["rule_id"]
        texts = found.get(key, [])
        if len(texts) != 1:
            out[key] = ["no paragraph was written for this finding" if not texts else "more than one paragraph was written for this finding"]
            continue
        problems = examiner.check_paragraph(texts[0], paragraph, decision, domain)
        if isinstance(texts[0], str) and texts[0].strip():
            problems += grounding_violations(texts[0], decision, case, regulations, domain == "auditor", examiner.catalog_text(paragraph),
                                             wording=paragraph["text"])          # the draft: the model rephrases it
        out[key] = problems
    return out


def retry_message(violations: list[str], cites: list[str]) -> str:
    named = ("Cite a regulation or a statute only with these citations of the authorities in the decision record: " + "; ".join(cites) + ". "
             if cites else "The decision record has no authority, so cite no regulation and no statute. ")
    return ("Your narrative cannot be accepted:\n" + "\n".join(f"- {v}" for v in violations[:8]) +
            "\n\nRewrite it. Use ONLY facts, numbers, dates and names that appear in the decision record (the tool result). " + named +
            "Do not add, infer, compute or round anything. State the classification and result exactly as the record gives them. "
            "If something is not in the record, leave it out. Reply with the same JSON object.")
