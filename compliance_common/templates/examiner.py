"""The examiner findings: one line for each finding, written by code from the record (plans/archive/regaudit/reference/formats.md, part F3).

A line is: `- **<RULE-ID>** (subject <id>) (<citations>) <outcome words>: <message> Action: <action>`.
The line points to the regulation and does not explain it. It has no requirement sentence and no sentence that says what an
outcome means. The heading of the regime holds the classification and the result, so a line does not repeat them.
Every number and date comes from the record or the catalog entry. A line over its limit is never cut: it has `over_limit` true,
and the result of the regime has `over_page` true when all lines together are over the page limit.
"""
from __future__ import annotations

import re
from typing import Any

from .. import regimes
from .catalog import _regex, resolve_field, resolve_rule

FLOOR = 25
# Words in one finding line, per regime (the value of `examiner_limit` in its `regime.yaml`). A regime with the marker 1
# keeps its present number and may be over it until its regime plan is done.
LIMITS: dict[str, int] = regimes.examiner_limits()
FINDING_OUTCOMES = ("not_satisfied", "unable_to_determine", "review_required")
OUTCOME_WORDS = {"not_satisfied": "not satisfied", "unable_to_determine": "unable to determine", "review_required": "review required"}
OUTCOME_ORDER = ("not_satisfied", "unable_to_determine", "review_required")
# Page limits for the finding lines of one regime: one page (with the narrative) up to SMALL findings, two pages in each case.
SMALL = 12
PAGE_WORDS_SMALL = 420
PAGE_WORDS = 900
# Above this many findings, the findings that only name facts that are not recorded become one line.
GROUP_MIN = SMALL
GROUP_ACTION = "Record these facts and run the review again."
# Above this many findings in one HMDA result, the LAR item findings are grouped by LAR section (decided by Jim, 2026-11-07).
GROUP_THRESHOLD = 20
_LAR_ITEM = re.compile(r"^HMDA-LAR-(\d\d)$")
# One citation that has a title, a section and paragraphs: "12 CFR 1003.4(a)(12)(i)", "15 U.S.C. 1681m(a)(1)".
_CITE = re.compile(r"^(?P<title>\d+ [A-Z][A-Za-z.]*) (?P<section>\d[\w.\-]*?)(?P<paragraphs>(?:\([A-Za-z0-9]+\))*)$")
_PARAGRAPH = re.compile(r"\([A-Za-z0-9]+\)")


def _section(id_: str, title: str, items: list[int], requirement: str, action: str, who: str) -> dict[str, Any]:
    cite = f"12 CFR 1003.4(a)({items[0]})" + "".join(f", ({n})" for n in items[1:])
    return {"id": id_, "rule_id": f"HMDA-LAR-SECTION-{id_.upper()}", "title": title, "items": items, "cite": cite,
            "requirement": requirement, "action": action, "who": who}


# The partition of the 38 numbered items of 1003.4(a) into sections is an executor draft: the regulation lists the items flat.
# Compliance should review it (spec, step 03). It affects only how findings are grouped above the threshold.
LAR_SECTIONS: list[dict[str, Any]] = [
    _section("identity", "Loan identity and action", [1, 8, 33, 34], "The register must identify the loan and the action taken on it.",
             "Record the identifier, the action and its date, the application channel and the NMLS identifier.", "loan operations"),
    _section("terms", "Loan type, purpose and features", [2, 3, 4, 5, 6, 7, 11, 13, 14, 25, 26, 27, 36, 37, 38],
             "The register must describe the loan type, purpose, amount, lien, term and features.",
             "Record each listed item from the loan file, or correct the value that was reported.", "loan operations"),
    _section("property", "Property", [9, 28, 29, 30, 31, 32], "The register must describe the property, its location, value and units.",
             "Record each listed property item from the file, or correct the value that was reported.", "loan officer"),
    _section("applicant", "Applicant and credit decision", [10, 15, 16, 23, 24, 35],
             "The register must report the applicant data, credit score, ratios, underwriting result and denial reasons.",
             "Record each listed item from the file, or correct the value that was reported.", "credit analyst"),
    _section("pricing", "Pricing and costs", [12, 17, 18, 19, 20, 21, 22], "The register must report the rate spread, costs, points, credits, rate and penalty.",
             "Record each listed pricing item from the loan file, or correct the value that was reported.", "closing staff"),
]


class LimitError(ValueError):
    """Kept for callers that import it. A finding line over its limit is flagged with `over_limit`; it is never an error."""


def compress_citations(cite: str) -> str:
    """The citations of one `cite`, compressed with no loss (F3): one entry for each section, then its paragraphs.

    `12 CFR 1003.4(a)(12)(i); 12 CFR 1003.4(a)(12); 12 CFR 1003.2(b)(2)` becomes `12 CFR 1003.4(a)(12)(i), (a)(12); 1003.2(b)(2)`.
    The title (`12 CFR`, `15 U.S.C.`) is written again only when it changes; a statute names its title for each section. A repeat of a paragraph is written once. A citation
    that has no title, section and paragraphs (an appendix, a note about a threshold) stays as it is."""
    groups: dict[tuple[str, str], list[str]] = {}
    order: list[tuple[str, str] | str] = []
    for entry in (part.strip() for part in cite.split(";")):
        if not entry:
            continue
        found = _CITE.match(entry)
        if not found:
            if entry not in order:
                order.append(entry)
            continue
        key = (found["title"], found["section"])
        if key not in groups:
            groups[key] = []
            order.append(key)
        paragraph = found["paragraphs"]
        if paragraph not in groups[key]:
            groups[key].append(paragraph)
    out: list[str] = []
    title = ""
    for item in order:
        if isinstance(item, str):
            out.append(item)
            title = ""
            continue
        item_title, section = item
        paragraphs = groups[item]
        named = [p for p in paragraphs if p]
        if not named:
            body = section
        elif len(named) < len(paragraphs):                 # the whole section and some paragraphs of it
            body = section + ", " + ", ".join(named)
        else:
            body = section + named[0] + "".join(", " + p for p in named[1:])
        # A bare section of a statute is not a citation that the checker can read, so a statute keeps its title for each section.
        out.append((item_title + " " if item_title != title or not item_title.endswith("CFR") else "") + body)
        title = item_title
    return "; ".join(out)


CITE_WORDS = 15          # F3: the printed citations of one line have at most this many words.
_CODE_TITLE = re.compile(r"^\d+ (CFR|U\.S\.C\.)$")


def short_citations(cite: str, count: bool = True, force: bool = False) -> str:
    """The citations that one finding line prints (F3): the compressed `cite` when it has at most 15 words.

    A longer `cite` prints the governing section and `and <n> more in the record`. The governing section is the first entry that is a
    section of the CFR or of the U.S.C., with its paragraphs, each written once; the entries of the same section join it. A paragraph is
    never cut, because the grounding check accepts only a paragraph that an authority of the record names. When no entry is such a section, the first entry is printed. `n` is the number of the other entries."""
    full = compress_citations(cite)
    if len(full.split()) <= CITE_WORDS and not force:
        return full
    entries = [e for e in dict.fromkeys(part.strip() for part in cite.split(";")) if e]
    if not entries:
        return full
    matches = [_CITE.match(e) for e in entries]
    first = next((i for i, m in enumerate(matches) if m and _CODE_TITLE.match(m["title"])), None)
    if first is None:
        return f"{entries[0]} and {len(entries) - 1} more in the record" if len(entries) > 1 and count else entries[0]
    key = (matches[first]["title"], matches[first]["section"])
    paragraphs: list[str] = []
    joined = 0
    for m in matches:
        if m and (m["title"], m["section"]) == key:
            joined += 1
            # The paragraphs are not cut to two levels: a parent paragraph is not an authority of the record, and the grounding check rejects it.
            if m["paragraphs"] not in paragraphs:
                paragraphs.append(m["paragraphs"])
    named = [p for p in paragraphs if p]
    head = f"{key[0]} {key[1]}"
    if named and len(named) < len(paragraphs):         # the whole section and some paragraphs of it
        head += ", " + ", ".join(named)
    elif named:
        head += named[0] + "".join(", " + p for p in named[1:])
    other = len(entries) - joined
    return f"{head} and {other} more in the record" if other and count else head


def findings(decision: dict[str, Any]) -> list[dict[str, Any]]:
    """The failing rule results, each with its subject id where the record has subjects (the top-level list does not carry it)."""
    subjects = decision.get("subject_results") or []
    if subjects:
        found = [{**r, "subject_id": s["subject_id"]} for s in subjects for r in s.get("rule_results", []) if r["outcome"] in FINDING_OUTCOMES]
        # A rule of the whole case (for example the YBS rules of the primary obligors) is in the top-level list only.
        of_subjects = {r["rule_id"] for s in subjects for r in s.get("rule_results", [])}
        return found + [{**r, "subject_id": r.get("subject_id")} for r in decision.get("rule_results", [])
                        if r["outcome"] in FINDING_OUTCOMES and r["rule_id"] not in of_subjects]
    return [{**r, "subject_id": r.get("subject_id")} for r in decision.get("rule_results", []) if r["outcome"] in FINDING_OUTCOMES]


def _sentence(text: str) -> str:
    return " ".join(str(text).split()).rstrip(".") + "."


def not_recorded(finding: dict[str, Any], decision: dict[str, Any], domain: str) -> list[str]:
    """The labels of the missing facts of the record that belong to this finding (the facts of its subject, or of no subject)."""
    labels: list[str] = []
    for fact in decision.get("missing_facts", []):
        if fact.get("subject_id") not in (None, finding.get("subject_id")):
            continue
        entry = resolve_field(domain, fact["field"])
        label = entry.text(entry.label)
        if entry.rule and _regex(entry.rule).match(finding["rule_id"]) and label not in labels:
            labels.append(label)
    return labels


def _subject(finding: dict[str, Any]) -> str:
    return f" (subject {finding['subject_id']})" if finding.get("subject_id") else ""


def _line(finding: dict[str, Any]) -> str:
    entry = resolve_rule(finding["rule_id"])
    return (f"- **{finding['rule_id']}**{_subject(finding)} ({short_citations(entry.cite)}) {OUTCOME_WORDS[finding['outcome']]}: {_sentence(finding['message'])} "
            f"Action: {_sentence(entry.text(entry.action))}")


def _grouped_line(section: dict[str, Any], members: list[dict[str, Any]], decision: dict[str, Any], domain: str) -> str:
    ids = {outcome: [m["rule_id"] for m in members if m["outcome"] == outcome] for outcome in OUTCOME_ORDER}
    parts = "; ".join(f"{OUTCOME_WORDS[outcome]}: {', '.join(found)}" for outcome, found in ids.items() if found)
    labels: list[str] = []
    for fact in decision.get("missing_facts", []):
        entry = resolve_field(domain, fact["field"])
        label = entry.text(entry.label)
        if entry.rule and any(_regex(entry.rule).match(m["rule_id"]) for m in members) and label not in labels:
            labels.append(label)
    numbers = [int(_LAR_ITEM.match(m["rule_id"]).group(1)) for m in members]
    cite = compress_citations("; ".join(f"12 CFR 1003.4(a)({n})" for n in numbers))        # only the items that fail
    missing = f" Not recorded: {', '.join(labels)}." if labels else ""
    return f"- **{section['rule_id']}** ({cite}) {parts}.{missing} Action: {_sentence(section['action'])}"


def _unable_line(members: list[dict[str, Any]], labels: list[str]) -> str:
    cites = [short_citations(resolve_rule(m["rule_id"]).cite) for m in members]
    if sum(len(c.split()) for c in cites) > CITE_WORDS:          # F3: the citations of one line have at most 15 words
        cites = [short_citations(resolve_rule(m["rule_id"]).cite, count=False, force=True) for m in members]
    named = ", ".join(f"{m['rule_id']}{_subject(m)} ({c})" for m, c in zip(members, cites))
    return f"- Unable to determine, {len(members)} rules: {named}. Not recorded: {', '.join(labels)}. Action: {GROUP_ACTION}"


def page_limit(finding_count: int) -> int:
    """The most words that the finding lines of one regime may have: one page up to 12 findings, two pages in each case."""
    return PAGE_WORDS_SMALL if finding_count <= SMALL else PAGE_WORDS


def over_page(lines: list[str], finding_count: int) -> bool:
    """True when the finding lines are over the limit of F3. The lines are never cut."""
    return sum(len(line.split()) for line in lines) > page_limit(finding_count)


def render(decision: dict[str, Any], domain: str, strict: bool = True) -> list[dict[str, Any]]:
    """One line for each finding: {rule_id, rule_ids, subject_id, finding, findings, grouped, text, words, form, over_limit}.

    `text` is the printed line. `strict` is kept for callers; a line over the limit of the regime is flagged with `over_limit`, not refused.

    Above GROUP_THRESHOLD findings in one HMDA result, the LAR item findings of one section become one line for each section that
    has two or more failing items. Above GROUP_MIN findings, the `unable_to_determine` findings that only name facts that are not
    recorded become one line at the end (two or more are needed). Every finding is in exactly one line."""
    found = findings(decision)
    sections: dict[str, list[dict[str, Any]]] = {}
    if domain == "hmda" and len(found) > GROUP_THRESHOLD:
        for finding in found:
            item = _LAR_ITEM.match(finding["rule_id"])
            if item:
                section = next(sec for sec in LAR_SECTIONS if int(item.group(1)) in sec["items"])
                sections.setdefault(section["id"], []).append(finding)
    sections = {key: group for key, group in sections.items() if len(group) > 1}
    in_section = {id(m) for group in sections.values() for m in group}
    unable: list[tuple[dict[str, Any], list[str]]] = []
    if len(found) > GROUP_MIN:
        for finding in found:
            labels = not_recorded(finding, decision, domain) if finding["outcome"] == "unable_to_determine" and id(finding) not in in_section else []
            if labels:
                unable.append((finding, labels))
    if len(unable) < 2:
        unable = []
    in_unable = {id(f) for f, _ in unable}
    limit, out, done = LIMITS[domain], [], set()
    for finding in found:
        if id(finding) in in_unable:
            continue
        item = _LAR_ITEM.match(finding["rule_id"])
        section = next((sec for sec in LAR_SECTIONS if item and int(item.group(1)) in sec["items"]), None) if sections else None
        group = sections.get(section["id"], []) if section else []
        if group:
            if section["id"] in done:
                continue
            done.add(section["id"])
            text = _grouped_line(section, group, decision, domain)
            out.append({"rule_id": section["rule_id"], "rule_ids": [m["rule_id"] for m in group], "subject_id": None, "finding": None, "findings": group,
                        "grouped": True, "section": section["id"], "text": text, "words": len(text.split()), "form": "line",
                        "over_limit": len(text.split()) > limit})
            continue
        text = _line(finding)
        out.append({"rule_id": finding["rule_id"], "rule_ids": [finding["rule_id"]], "subject_id": finding.get("subject_id"), "finding": finding,
                    "findings": [finding], "grouped": False, "text": text, "words": len(text.split()), "form": "line", "over_limit": len(text.split()) > limit})
    if unable:
        members = [f for f, _ in unable]
        labels = list(dict.fromkeys(label for _, group in unable for label in group))
        text = _unable_line(members, labels)
        out.append({"rule_id": "UNABLE-TO-DETERMINE", "rule_ids": [m["rule_id"] for m in members], "subject_id": None, "finding": None, "findings": members,
                    "grouped": True, "section": None, "text": text, "words": len(text.split()), "form": "line", "over_limit": len(text.split()) > limit})
    return out
