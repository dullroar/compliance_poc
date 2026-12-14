"""Map validated, minimized YBS wire evidence to the native evaluator."""
from __future__ import annotations

from compliance_common.decision import seal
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
    result = evaluate_ybs_current(case, evidence)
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
