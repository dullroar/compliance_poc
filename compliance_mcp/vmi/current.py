"""Policy-only inquiry evidence review without monitoring answers."""
import json
from pathlib import Path

from compliance_common.pack import EvaluatorValidationError, as_date
from compliance_common.suite_data import verify_release

ROOT = Path(__file__).resolve().parents[2]


def _release():
    lock = verify_release(ROOT)
    data = json.loads((ROOT / "suite_data/config/lending.json").read_bytes())
    settings = {item["key"]: item for item in data["settings"]}
    if len(settings) != len(data["settings"]):
        raise EvaluatorValidationError("duplicate setting")
    return lock, settings


def review_inquiry_context(evidence):
    """Assess D23 proof without accepting or returning protected answers."""
    allowed = {"event_date", "inventory_complete", "expected_applicants", "applicants", "authorized_route", "access_logged",
               "monitoring_required", "permitted_inquiry_reviewed"}
    if not isinstance(evidence, dict) or evidence.keys() - allowed:
        raise EvaluatorValidationError("invalid monitoring evidence fields")
    lock, settings = _release()
    result = {"outcome": "review_required", "bundle_id": lock["bundle_id"], "policy_rows": {}, "issues": [],
              "scope": "D23 evidence only; legal coverage and protected answers are not decided."}
    if not evidence.get("event_date"):
        result["issues"].append("Inquiry event date is missing.")
        return result
    day = as_date(evidence["event_date"], "event_date")
    from compliance_common.rdd_continuity import select_setting_with_continuity
    values = {"lender.d23.inquiry_context": "written inquiry context channel presence refusal and source per applicant",
              "lender.d23.restricted_monitoring": "only existing authorized route; log access",
              "lender.d23.voluntary_response": "true", "lender.d23.no_narrative_answers": "true",
              "lender.d23.lawful_marital_basis": "document lawful basis before inquiry for individual unsecured credit",
              "lender.d23.marital_terms": "married unmarried separated",
              "lender.d23.uncertain_inquiry_review": "Escalate uncertain inquiries and disputed scope without inventing an answer."}
    for key, expected in values.items():
        name = key.rsplit(".", 1)[1]
        setting = settings[key]
        if setting.get("selector") != "event_date":
            raise EvaluatorValidationError(f"invalid selector {key}")
        rows = [r for r in setting["rows"] if r["start"] <= day.isoformat() and
                (r["end"] == "ongoing" or day.isoformat() < r["end"])]
        if len(rows) > 1:
            raise EvaluatorValidationError(f"ambiguous policy {key}")
        if rows and rows[0]["status"] == "known" and rows[0]["value"] != expected:
            raise EvaluatorValidationError(f"unsupported policy {name}")
        selected = select_setting_with_continuity(ROOT, key, day.isoformat())
        if selected is None or selected["value"] != expected:
            result["issues"].append(f"No supported effective policy row for {name}.")
        else:
            result["policy_rows"][key] = selected["row"].get("id", selected["row"].get("row_id"))
    if result["issues"]:
        return result
    people = evidence.get("applicants")
    count = evidence.get("expected_applicants")
    if evidence.get("inventory_complete") is not True or type(count) is not int or count < 1 or not isinstance(people, list) or len(people) != count:
        result["issues"].append("Applicant inventory is incomplete.")
        return result
    if evidence.get("authorized_route") is not True or evidence.get("access_logged") is not True:
        result["issues"].append("Authorized access and access logging are not established.")
    if type(evidence.get("monitoring_required")) is not bool:
        result["issues"].append("Inquiry scope is unresolved.")
    ids = set()
    fields = {"applicant_ref", "channel", "present", "request_recorded", "response_status", "source_kind", "source_id", "source_date",
              "voluntary", "individual_unsecured", "marital_inquiry", "lawful_basis_id", "lawful_basis_reviewed", "terms_offered"}
    for person in people:
        if not isinstance(person, dict) or person.keys() - fields:
            raise EvaluatorValidationError("invalid applicant inquiry evidence; protected answers are not accepted")
        ref = person.get("applicant_ref")
        if not isinstance(ref, str) or not ref or ref in ids:
            raise EvaluatorValidationError("applicant references must be unique")
        ids.add(ref)
        if person.get("channel") not in ("in_person", "video", "telephone", "mail", "online") or type(person.get("present")) is not bool:
            result["issues"].append("Applicant channel or presence is missing.")
        if type(person.get("request_recorded")) is not bool or person.get("response_status") not in ("provided", "declined", "not_requested", "unknown"):
            result["issues"].append("Applicant request or refusal evidence is missing.")
        elif person["response_status"] == "unknown":
            result["issues"].append("Applicant response or refusal status is unknown.")
        if (person.get("source_kind") != "inquiry_record" or not isinstance(person.get("source_id"), str)
                or not person.get("source_id") or not person.get("source_date")
                or as_date(person["source_date"], "source_date") > day):
            result["issues"].append("A source inquiry record is missing; access logs do not prove an inquiry.")
        if person.get("response_status") in ("provided", "declined") and person.get("request_recorded") is not True:
            result["issues"].append("A response or refusal alone does not establish a request.")
        if person.get("response_status") == "not_requested" and person.get("request_recorded") is True:
            result["issues"].append("Recorded request conflicts with the response status.")
        if evidence.get("monitoring_required") is True and person.get("request_recorded") is not True:
            result["issues"].append("A required request is not established.")
        if evidence.get("monitoring_required") is False and person.get("request_recorded") is True and evidence.get("permitted_inquiry_reviewed") is not True:
            result["issues"].append("Permitted inquiry scope needs review.")
        if person.get("voluntary") is not True:
            result["issues"].append("Voluntary response is not established.")
        if person.get("marital_inquiry") is True:
            if person.get("individual_unsecured") is not False and (not person.get("lawful_basis_id") or person.get("lawful_basis_reviewed") is not True):
                result["issues"].append("The lawful basis for the marital inquiry is not established.")
            if person.get("terms_offered") != ["married", "unmarried", "separated"]:
                result["issues"].append("The offered marital terms need review.")
        elif person.get("marital_inquiry") is not False:
            result["issues"].append("Marital inquiry status is not recorded.")
    if not result["issues"]:
        result["outcome"] = "supported"
    return result


def evaluate_vmi_current(case, application_date):
    """Run the coverage screen using only non-sensitive application facts."""
    from compliance_common.rdd_continuity import select_setting_with_continuity
    from .rules import COVERAGE_FACTS, _evaluate_vmi
    day = as_date(application_date, "application_date")
    review = as_date(case.get("evaluation_date"), "evaluation_date")
    if day > review:
        raise EvaluatorValidationError("application date follows review")
    lock = verify_release(ROOT)
    selected = select_setting_with_continuity(ROOT, "vmi.dwelling.maximum_units", day.isoformat())
    if selected is None:
        return None
    try:
        value = selected["value"]
        maximum = int(value)
        if maximum < 1 or str(maximum) != str(value):
            raise ValueError
    except (ValueError, TypeError) as exc:
        raise EvaluatorValidationError("invalid dwelling limit") from exc
    row = selected["row"].get("id", selected["row"].get("row_id"))
    fields = {"case_id", "evaluation_date", *COVERAGE_FACTS}
    minimized = {key: value for key, value in case.items() if key in fields}
    return _evaluate_vmi(minimized, application_day=day, release=(lock["bundle_id"], row, maximum, False))
