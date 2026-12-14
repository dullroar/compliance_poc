"""Map validated, minimized YBS wire evidence to the native evaluator."""
from __future__ import annotations

from compliance_common.decision import seal
from compliance_common import review_wire
from compliance_common.review_wire import canonical
from .current import evaluate_ybs_current
from .rules import validate_ybs_decision_record


def _number(value):
    return canonical(value).decode("utf-8")


def evaluate_wire(case, supplement):
    """Evaluate validated input; this function does not validate the wire envelope."""
    evidence = {}
    for group in ("income", "experience", "entities"):
        records = {}
        for original in supplement.get(group, []):
            item = dict(original)
            subject = item.pop("subject_ref")
            if group == "income":
                item["sources"] = [{"id": source["source_ref"], "amount": _number(source["amount"])}
                                   for source in item["sources"]]
            elif group == "entities":
                item["owners"] = [{"subject_id": owner["subject_ref"], "votes": _number(owner["votes"]),
                                   "beneficial_ownership": _number(owner["beneficial_ownership"]),
                                   "active_producer": owner["active_producer"]} for owner in item["owners"]]
            records[subject] = item
        evidence[group] = records
    result = evaluate_ybs_current(case, evidence, release_root=review_wire.ROOT)
    if "lender.d06.unique_normal_income" not in result.get("policy_rows", {}):
        return None
    decision = result["decision"]
    for missing in decision["missing_facts"]:
        if missing.get("field") == "date_of_birth":
            missing["reason"] = "Young evidence is not transferred in this review."
    for subject in decision["subject_results"]:
        for entry in subject["rule_results"]:
            if entry["rule_id"] == "YBS-PERSON-YOUNG-DOB":
                entry["message"] = "Young evidence is not transferred in this review."
    for entry in decision["rule_results"]:
        if entry["rule_id"] == "YBS-PERSON-YOUNG-DOB":
            entry["message"] = "Young evidence is not transferred in this review."
    seal(decision)
    validate_ybs_decision_record(decision)
    result["limitations"].append("Young evidence is not transferred in this review.")
    return result


def project_person_rules(decision):
    """Represent repeated per-person rules without exposing subject identifiers.

    The native record retains every outcome and its original decision seal.
    Only reviewed person rule IDs may be repeated across distinct people.
    """
    from collections import defaultdict

    from compliance_common.review_wire import ContractError

    rules = decision.get("rule_results", [])
    observed = defaultdict(list)
    for rule in rules:
        observed[rule["rule_id"]].append(rule)
    duplicate_ids = {identity for identity, rows in observed.items() if len(rows) > 1}
    if not duplicate_ids:
        return rules, False
    permitted = {
        "YBS-PERSON-YOUNG-PRODUCER",
        "YBS-PERSON-BEGINNING-PRODUCER",
        "YBS-PERSON-SMALL-PRODUCER",
        "YBS-PERSON-YOUNG-DOB",
        "YBS-PERSON-YOUNG-AGE",
        "YBS-PERSON-BEGINNING-EXPERIENCE",
        "YBS-PERSON-SMALL-INCOME",
    }
    if duplicate_ids - permitted:
        raise ContractError("duplicate YBS rule outside person scope")
    evidence = defaultdict(list)
    subjects = set()
    for subject in decision["subject_results"]:
        identity = subject["subject_id"]
        if identity in subjects:
            raise ContractError("duplicate YBS subject in native decision")
        subjects.add(identity)
        matching = [row for row in subject["rule_results"] if row["rule_id"] in duplicate_ids]
        if matching and (subject["subject_type"] != "person" or len({row["rule_id"] for row in matching}) != len(matching)):
            raise ContractError("duplicate YBS rule within one subject")
        for row in matching:
            evidence[row["rule_id"]].append(row)
    merged = {}
    disagreement = False
    for identity in duplicate_ids:
        items = observed[identity]
        if evidence[identity] != items or len({item["basis"] for item in items}) != 1:
            raise ContractError("duplicate YBS rule lacks matching per-person evidence")
        outcomes = {item["outcome"] for item in items}
        same = len(outcomes) == 1
        disagreement |= not same
        merged[identity] = {
            "rule_id": identity,
            "outcome": items[0]["outcome"] if same else "review_required",
        }
    output = []
    for rule in rules:
        identity = rule["rule_id"]
        if identity not in duplicate_ids:
            output.append(rule)
        elif identity in merged:
            output.append(merged.pop(identity))
    return output, disagreement
