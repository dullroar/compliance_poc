"""Validate the bounded, offline review exchange; do not evaluate loans."""

from datetime import date, datetime
from decimal import Decimal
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
# Wire compatibility is bound to reviewed bytes, not the lender bundle ID.
WIRE_HASHES = {
    'contracts/request.schema.json': 'c933a154de9b507a5433c1d86ffeb1a75bb152e80287453c4f1f5d878924e874',
    'contracts/directory.json': '0071d5ce48ce01e1c60ecb146aae98923507605dcc9bd3f9e7d3721bf1b0ed3f',
    'contracts/native/elig.json': 'ee08732d616c896191c2d72497c8844705530fd699a118b3978aa17017b185c5',
    'contracts/native/terr.json': 'e2af4500998b3d884e4154ca0da95716e6585d930601a60cda76dd32307453eb',
    'contracts/native/llim.json': '80065e8184067f5187944c7af4580e216abdacfed343138910c7f71f18eb12e0',
    'contracts/native/brr.json': '864d1e0e7891ecf5f0e8ac1fad9fe20bee9be914d6017b8d247710d0e815dcb6',
    'contracts/native/cev.json': '57b6c1882115e94659787820b74d9fe849e6783135dda9f86749a67415323b60',
    'contracts/native/ybs.json': '9389d2f876eba376164f6cfcbbfa7763160da683a7a98a33eba3070f486abc5e',
    'contracts/native/hvcre.json': '01a29cb0484d4141a7a7be2e63f248e596c7ee260de0c4acd7bdba5aacf620bd',
    'contracts/native/trid.json': '7908a1d4bd6105e69507e3e8c434ba99a3cb9957ffdf34f895be041d728aeaef',
    'contracts/native/atr.json': 'bf22880ea1ea006c796085a11a753e7a0358f8efe5269dc7fa228fc1d23dae75',
    'contracts/native/hpml.json': '06a05bc041ca334e42f6bd56610faf4be888cf8a1197362f03eb55023a323419',
    'contracts/native/ecoa.json': '179d736dae5e2e47a8ed7bedf2e198f7c360f19e28d780823ddf85f11dce5c8e',
    'contracts/native/vmi.json': '175e575b135099176f0c24862e900cad712b1bb678f1c66da9dd73d35db0593b',
    'contracts/native/hmda.json': 'ac67db830a75ece1d1e23fc4bcd2b2d6298f3676be0c253cc07c5824c2499556',
    'contracts/native/fcra.json': 'ea0f46baa06de28671dffa754bb54c1c89c9d4bdfa98f697a88af7ae75b25bd7',
    'contracts/native/esign.json': '0197312e9d5856ca9f3f5d738dbf64910a399e806d0144e1578e3e9b7b0e712e',
    'contracts/native/respa.json': '8e6c4072b71bffdeea5f10a3325a093eb4700fdaf1db54fa4683348035f7c1b2',
    'contracts/native/fzd.json': 'e54c637fc41c418ee6e3f56dab4437b9dec05efa7db71351f6dfc5434302c7da',
    'contracts/native/mla.json': '131111779559cfd66fcc52beb8916ef8e7dfb0c021993e6fdc5edc20d608f502',
}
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


def _wire_contract():
    """Read and verify the exact wire bytes used for this validation."""
    documents = {}
    for path, expected in WIRE_HASHES.items():
        data = (DATA / path).read_bytes()
        if sha256(data).hexdigest() != expected:
            raise ContractError("wire compatibility has not been reviewed")
        documents[path] = loads(data)
    directory = documents["contracts/directory.json"]
    if tuple(item["key"] for item in directory["domains"]) != DOMAIN_KEYS:
        raise ContractError("wire directory mismatch")
    validators = {}
    for name in ("request", *DOMAIN_KEYS):
        path = "contracts/request.schema.json" if name == "request" else f"contracts/native/{name}.json"
        schema = documents[path]
        _schema_safe(schema, name != "request")
        Draft202012Validator.check_schema(schema)
        validators[name] = Draft202012Validator(schema, registry=Registry(), format_checker=FormatChecker())
    return validators


def _validate(name, value, validators):
    validator = validators[name]
    try:
        errors = list(validator.iter_errors(value))
    except Exception:
        raise ContractError("schema resolution failed offline") from None
    if errors:
        raise ContractError("invalid request or native schema")
    _formats(value, validator.schema, validator.schema)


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


def _validate_request(request, expected_bundle, expected_config, validators):
    """Validate one request against trusted selected release digests."""
    canonical(request)
    _validate("request", request, validators)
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
            schema = validators[key].schema
            _case_privacy(case, schema)
            _validate(key, case, validators)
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
        lock = verify_release(ROOT)
        validators = _wire_contract()
        return _validate_request(request, lock["bundle_id"], lock["config_sha256"], validators)
    except ContractError:
        raise
    except Exception:
        raise ContractError("release or request validation failed") from None
