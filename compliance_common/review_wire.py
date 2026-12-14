"""Validate the bounded, offline review exchange; do not evaluate loans."""

from datetime import date, datetime
from decimal import Decimal
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
import re
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry

from compliance_common.suite_data import verify_release

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "suite_data"
DOMAIN_KEYS = ("elig", "terr", "llim", "brr", "cev", "ybs", "hvcre", "trid", "atr", "hpml", "ecoa", "vmi", "hmda", "fcra", "esign", "respa", "fzd", "mla")
# A new release requires review of its schemas, directory and vectors before use.
SUPPORTED_REVISION = "63897715b1d2864ea30fb3202e0ec5133555334a"
SUPPORTED_BUNDLE = "ae80489c7799497cd51feaa92fce9dd5df9f4da5ecd9042abcd47774c64c34bb"
MAX_BYTES = 262144
MAX_DEPTH = 24
MAX_NODES = 20000
REF = re.compile(r"ref-[a-z0-9][a-z0-9-]{0,59}\Z")
DATE = re.compile(r"\d{4}-\d{2}-\d{2}(?:T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2}))?\Z")
TIME = re.compile(r"(?:[01]\d|2[0-3]):[0-5]\d\Z")
FORBIDDEN = {"date_of_birth", "birth_date", "ssn", "tax_id", "social_security_number", "name", "address", "property_address", "email", "phone", "endpoint", "url", "uri", "notes", "note", "document_body", "credit_report", "lar", "raw_record"}
COMPARABLE_FIELDS = {
    ("brr", "/requested_amount"): ("requested_amount", "USD"),
    ("brr", "/approved_amount"): ("approved_amount", "USD"),
    ("hpml", "/principal_obligation"): ("principal", "USD"),
    ("trid", "/application_received_date"): ("application_receipt", "date"),
    ("ecoa", "/application_received_date"): ("application_receipt", "date"),
    ("ecoa", "/decision_date"): ("decision_date", "date"),
    ("hmda", "/reported_rate_spread"): ("rate_spread", "percentage_points"),
}
EVENT_FIELDS = {"application_received_date": "receipt", "decision_date": "decision", "rate_set_date": "rate_set", "consummation_date": "consummation", "settlement_date": "settlement", "booking_date": "booking"}


class ContractError(ValueError):
    """The exchange cannot be validated safely."""


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ContractError("duplicate JSON key")
        result[key] = value
    return result


def loads(data):
    """Parse one bounded JSON document and preserve decimal precision."""
    try:
        if not isinstance(data, (bytes, str)):
            raise ContractError("invalid JSON input type")
        raw = data.encode("utf-8") if isinstance(data, str) else data
        if len(raw) > MAX_BYTES:
            raise ContractError("message exceeds byte limit")
        obj = json.loads(raw.decode("utf-8"), object_pairs_hook=_pairs, parse_float=Decimal,
                         parse_constant=lambda _: (_ for _ in ()).throw(ContractError("non-finite number")))
    except (ValueError, UnicodeError, RecursionError):
        raise ContractError("invalid JSON") from None
    _bounds(obj)
    return obj


def _bounds(obj):
    count = 0
    def walk(value, depth):
        nonlocal count
        count += 1
        if count > MAX_NODES or depth > MAX_DEPTH:
            raise ContractError("message nesting or count limit exceeded")
        if isinstance(value, dict):
            if len(value) > 1024 or any(not isinstance(k, str) or len(k) > 300 for k in value):
                raise ContractError("invalid object")
            for v in value.values():
                walk(v, depth + 1)
        elif isinstance(value, list):
            if len(value) > 1024:
                raise ContractError("array limit exceeded")
            for v in value:
                walk(v, depth + 1)
        elif isinstance(value, str):
            if len(value) > 4096:
                raise ContractError("string limit exceeded")
        elif isinstance(value, Decimal):
            if not value.is_finite() or abs(value.adjusted()) > 20:
                raise ContractError("invalid number")
        elif isinstance(value, float):
            raise ContractError("use exact JSON decimal values")
        elif isinstance(value, int) and not isinstance(value, bool) and abs(value) > 10**20:
            raise ContractError("number limit exceeded")
        elif value is not None and not isinstance(value, (bool, int)):
            raise ContractError("unsupported JSON value")
    walk(obj, 0)


def canonical(obj):
    """Canonical UTF-8 JSON; decimals remain exact JSON numbers."""
    _bounds(obj)
    def emit(value):
        if isinstance(value, dict):
            return "{" + ",".join(json.dumps(k, ensure_ascii=False) + ":" + emit(value[k]) for k in sorted(value)) + "}"
        if isinstance(value, list):
            return "[" + ",".join(emit(v) for v in value) + "]"
        if isinstance(value, Decimal):
            text = format(value, "f")
            if "." in text:
                text = text.rstrip("0").rstrip(".")
            return "0" if Decimal(text) == 0 else text
        return json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    data = emit(obj).encode("utf-8")
    if len(data) > MAX_BYTES:
        raise ContractError("message exceeds byte limit")
    return data


def input_digest(request):
    content = {k: v for k, v in request.items() if k not in {"role", "correlation", "input_digest"}}
    return sha256(canonical(content)).hexdigest()


def _load(path):
    return json.loads(path.read_bytes(), object_pairs_hook=_pairs, parse_float=Decimal)


def _schema_safe(node, native=False):
    if isinstance(node, dict):
        for key, value in node.items():
            if key in ("$ref", "$dynamicRef") and (not isinstance(value, str) or not value.startswith("#/") or key == "$dynamicRef"):
                raise ContractError("external or dynamic schema reference")
            if native and key == "$id":
                raise ContractError("native schema has an unexpected resource ID")
            if key == "$schema" and value != "https://json-schema.org/draft/2020-12/schema":
                raise ContractError("unexpected schema dialect")
            _schema_safe(value, native)
    elif isinstance(node, list):
        for value in node:
            _schema_safe(value, native)


@lru_cache(maxsize=None)
def _validator(name):
    path = DATA / "contracts" / ("native/" + name + ".json" if name in (*DOMAIN_KEYS, "auditor") else name + ".schema.json")
    data = path.read_bytes()
    native = name in (*DOMAIN_KEYS, "auditor")
    if native:
        census = _load(DATA / "inventory/baseline.json")
        matches = [r for r in census["files"] if r["repository"] == "compliance" and r["path"] == f"compliance_mcp/{name}/pack/input.schema.json"]
        if len(matches) != 1 or sha256(data).hexdigest() != matches[0]["sha256"]:
            raise ContractError("native schema does not match pinned census")
    schema = loads(data)
    _schema_safe(schema, native)
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema, registry=Registry(), format_checker=FormatChecker())


def _validate(name, value):
    try:
        errors = list(_validator(name).iter_errors(value))
    except Exception:
        raise ContractError("schema resolution failed offline") from None
    if errors:
        raise ContractError("invalid request or native schema")
    _formats(value, _validator(name).schema, _validator(name).schema)


def _formats(value, node, root):
    """Check declared dates without optional jsonschema format packages."""
    if not isinstance(node, dict):
        return
    if "$ref" in node:
        _formats(value, _pointer(root, node["$ref"][1:]), root)
        return
    fmt = node.get("format")
    if isinstance(value, str) and fmt == "date":
        try:
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
                raise ValueError("invalid date form")
            date.fromisoformat(value)
        except ValueError:
            raise ContractError("invalid calendar date") from None
    if isinstance(value, str) and fmt == "date-time":
        if not DATE.fullmatch(value) or "T" not in value:
            raise ContractError("invalid date-time form")
        _instant(value)
    if isinstance(value, dict):
        for key, item in value.items():
            if key in node.get("properties", {}):
                _formats(item, node["properties"][key], root)
    elif isinstance(value, list) and isinstance(node.get("items"), dict):
        for item in value:
            _formats(item, node["items"], root)
    for key in ("allOf", "anyOf", "oneOf"):
        for child in node.get(key, []):
            _formats(value, child, root)


def _case_privacy(case, schema):
    """Only typed, named native paths may cross; free strings are opaque refs."""
    def resolve(node):
        seen = set()
        while "$ref" in node:
            ref = node["$ref"]
            if ref in seen or not ref.startswith("#/$defs/"):
                raise ContractError("unsafe native reference")
            seen.add(ref)
            node = _pointer(schema, ref[1:])
        return node
    def walk(value, node, field=""):
        node = resolve(node)
        if not isinstance(node, dict) or not node:
            raise ContractError("untyped native path is unsupported")
        if isinstance(value, dict):
            props = node.get("properties")
            if not isinstance(props, dict):
                raise ContractError("open native object is unsupported")
            for key, item in value.items():
                if key.lower() in FORBIDDEN:
                    raise ContractError("restricted native field")
                if key not in props:
                    raise ContractError("unknown native field")
                walk(item, props[key], key)
        elif isinstance(value, list):
            item_schema = node.get("items")
            if not isinstance(item_schema, dict) or not item_schema:
                raise ContractError("untyped native array is unsupported")
            for item in value:
                walk(item, item_schema, field)
        elif isinstance(value, str):
            enums = node.get("enum", [])
            safe_state = field in ("property_state", "credential_state") and re.fullmatch(r"[A-Z]{2}", value)
            safe_zone = field == "zone" and re.fullmatch(r"[A-Z][A-Z0-9]{0,4}", value)
            if field == "table_date":
                _formats(value, {"format": "date"}, {})
            if not (value in enums or REF.fullmatch(value) or safe_state or safe_zone or (node.get("format") in ("date", "date-time") and DATE.fullmatch(value)) or (field == "table_date" and DATE.fullmatch(value)) or (node.get("pattern") and TIME.fullmatch(value))):
                raise ContractError("uncontrolled native string")
        elif not any(key in node for key in ("type", "enum", "const")):
            raise ContractError("untyped native value is unsupported")
    walk(case, schema)


def _leaves(value, path=""):
    if isinstance(value, dict) and value:
        for key, item in value.items():
            yield from _leaves(item, path + "/" + key.replace("~", "~0").replace("/", "~1"))
    elif isinstance(value, list) and value:
        for i, item in enumerate(value):
            yield from _leaves(item, path + "/" + str(i))
    else:
        yield path


def _instant(value):
    try:
        offset = re.search(r"([+-])(\d{2}):(\d{2})\Z", value)
        if offset and (int(offset.group(2)) > 23 or int(offset.group(3)) > 59):
            raise ValueError("invalid offset")
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if parsed.tzinfo is None or parsed.utcoffset() is None:
            raise ValueError("timezone missing")
        return parsed
    except ValueError:
        raise ContractError("invalid instant") from None


def _pointer(value, path):
    for token in path.split("/")[1:]:
        token = token.replace("~1", "/").replace("~0", "~")
        if isinstance(value, list):
            if not token.isdigit() or str(int(token)) != token or int(token) >= len(value):
                raise ContractError("invalid evidence pointer")
            value = value[int(token)]
        elif isinstance(value, dict) and token in value:
            value = value[token]
        else:
            raise ContractError("invalid evidence pointer")
    return value


def _validate_request(request, expected_bundle, expected_config):
    """Validate one request against trusted selected release digests."""
    canonical(request)
    _validate("request", request)
    if request["bundle_digest"] != expected_bundle or request["config_digest"] != expected_config:
        raise ContractError("stale bundle or configuration")
    try:
        ZoneInfo(request["time_zone"])
    except (ZoneInfoNotFoundError, ValueError):
        raise ContractError("invalid time zone") from None
    _instant(request["as_of"])
    cases = request["cases"]
    if [c["domain"] for c in cases] != list(DOMAIN_KEYS):
        raise ContractError("domains must appear exactly once in directory order")
    required = set()
    case_by_key = {}
    for entry in cases:
        if entry["state"] == "ready":
            key = entry["domain"]
            case = entry["case"]
            schema = _load(DATA / "contracts/native" / (key + ".json"))
            _case_privacy(case, schema)
            _validate(key, case)
            case_by_key[key] = case
            required.update((key, path) for path in _leaves(case))
    found = set()
    for ev in request["evidence"]:
        key = (ev["domain"], ev["field"])
        if key in found or key not in required or ev["request_ref"] != request["request_ref"]:
            raise ContractError("evidence does not identify a unique case field")
        if _instant(ev["recorded_at"]) > _instant(request["as_of"]):
            raise ContractError("evidence recorded after review")
        _instant(ev["effective_at"])
        field = ev["field"].rsplit("/", 1)[-1]
        if field in EVENT_FIELDS:
            value = _pointer(case_by_key[ev["domain"]], ev["field"])
            if value is not None:
                zone = ZoneInfo(request["time_zone"])
                event_day = date.fromisoformat(value)
                if ev["event"] != EVENT_FIELDS[field]:
                    raise ContractError("event evidence does not match the recorded date")
                if event_day > _instant(request["as_of"]).astimezone(zone).date():
                    raise ContractError("completed event is after review")
        registered = COMPARABLE_FIELDS.get(key)
        if registered is not None and (ev["meaning"], ev["unit"]) != registered:
            raise ContractError("evidence meaning or unit mismatch")
        if registered is None and ev["meaning"] != "other":
            raise ContractError("unregistered evidence meaning")
        found.add(key)
    if found != required:
        raise ContractError("missing field-level evidence")
    if input_digest(request) != request["input_digest"]:
        raise ContractError("input digest mismatch")
    return request



def validate_request(request):
    """Verify the installed release and validate a request before any evaluator runs."""
    try:
        lock = verify_release(ROOT, expected_revision=SUPPORTED_REVISION)
        if lock["bundle_id"] != SUPPORTED_BUNDLE:
            raise ContractError("release compatibility has not been reviewed")
        return _validate_request(request, lock["bundle_id"], lock["config_sha256"])
    except ContractError:
        raise
    except Exception:
        raise ContractError("release or request validation failed") from None
