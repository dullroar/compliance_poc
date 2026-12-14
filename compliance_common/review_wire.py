"""Validate the bounded, offline review exchange; do not evaluate loans."""

from datetime import date, datetime
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import re
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry

from compliance_common.suite_data import verify_release
from compliance_common.vmi_receipt import VMI_DOMAIN, VMI_APPLICATION_DATE, matches_receipt

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "suite_data"
DOMAIN_KEYS = ("elig", "terr", "llim", "brr", "cev", "ybs", "hvcre", "trid", "atr", "hpml", "ecoa", "vmi", "hmda", "fcra", "esign", "respa", "fzd", "mla")
# Wire compatibility is bound to reviewed bytes, not the lender bundle ID.
WIRE_HASHES = {
    'contracts/response.schema.json': '70a08c64b7dd3c8d7b486fff90b4e75de18963b0ce22f728c31e7304ec3ca69c',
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
WIRE_11_HASHES = {
    'contracts/request-1.1.schema.json': '61ebd3aceb7a5f0843876f48bce10bb6c1326ebeb3c355c4239964d5270cfbe6',
    'contracts/response-1.1.schema.json': 'adbb8119f3af81373b2df3bfb3cd2bd5ca42f2ded4b536e9a482bd60f16f275a',
    'contracts/ybs-evidence-1.1.schema.json': '98d35949663bb7f2c8711f44e7bd956ba5824beb016eca5e197084df539b395c',
}
WIRE_12_HASHES = {
    "contracts/request-1.2.schema.json": "9c6661930b67e5bd15811de2f026a44ca6d72ee982716e79cf972a341fb55f5b",
    "contracts/response-1.2.schema.json": "913591081ae1e5c7fd18026c80dd7afe5aeb50023c829e4b36b8c39c67f2491c",
    "contracts/vmi-evidence-1.2.schema.json": "9213a1b95a6866436b96bba6eb033db1a7b0b69b2af2fe861378aa84934b6c55",
}
WIRE_13_HASHES = {
    "contracts/request-1.3.schema.json": "a5999040fbbd392273a6995798d2a42527ee4b2af3188c860ca4dc42a5e815f2",
    "contracts/response-1.3.schema.json": "e86532bf5696055d8ab8574b6282303460f773c567334ea4eba04770dc2d34a7",
    "contracts/hpml-limit-evidence-1.3.schema.json": "031810adbbce45af3ff84acda24f2ac048bc10d81c6a34bd8310b6ebcd7adfd8",
}
VERSIONS = ("1.0", "1.1", "1.2", "1.3")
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
HPML_COUNTY_FIELDS = ("/supplement/property_state_fips", "/supplement/property_county_fips")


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


def _wire_contract(contract_version="1.0"):
    """Read and verify the exact wire bytes used for this validation."""
    if contract_version not in VERSIONS:
        raise ContractError("unsupported contract version")
    hashes = dict(WIRE_HASHES)
    extensions = []
    if contract_version in ("1.1", "1.2", "1.3"):
        hashes.update(WIRE_11_HASHES)
        extensions.extend(("request-1.1", "response-1.1", "ybs-evidence-1.1"))
    if contract_version in ("1.2", "1.3"):
        hashes.update(WIRE_12_HASHES)
        extensions.extend(("request-1.2", "response-1.2", "vmi-evidence-1.2"))
    if contract_version == "1.3":
        hashes.update(WIRE_13_HASHES)
        extensions.extend(("request-1.3", "response-1.3", "hpml-limit-evidence-1.3"))
    documents = {}
    for path, expected in hashes.items():
        data = (DATA / path).read_bytes()
        if sha256(data).hexdigest() != expected:
            raise ContractError("wire compatibility has not been reviewed")
        documents[path] = loads(data)
    directory = documents["contracts/directory.json"]
    if tuple(item["key"] for item in directory["domains"]) != DOMAIN_KEYS:
        raise ContractError("wire directory mismatch")
    validators = {}
    for name in ("request", "response", *extensions, *DOMAIN_KEYS):
        native = name in DOMAIN_KEYS
        path = f"contracts/native/{name}.json" if native else f"contracts/{name}.schema.json"
        schema = documents[path]
        _schema_safe(schema, native or "-evidence-" in name)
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


def _ybs_evidence(case, supplement, as_of, zone, validators):
    _validate("ybs-evidence-1.1", supplement, validators)
    _case_privacy(supplement, validators["ybs-evidence-1.1"].schema)
    subjects = case.get("subjects", [])
    types = {item["id"]: item["type"] for item in subjects}
    if len(types) != len(subjects):
        raise ContractError("duplicate YBS subject")
    origin = case.get("loan_origination_date")
    if not origin:
        raise ContractError("YBS supplement needs origination date")
    day = date.fromisoformat(origin)
    if day > as_of.astimezone(zone).date():
        raise ContractError("YBS origination is after review")
    scope = {}
    units = {"assessment_date": "date", "records_through": "date", "earliest_start": "date",
             "latest_start": "date", "amount": "USD", "votes": "percent", "beneficial_ownership": "percent"}
    for group in ("income", "experience", "entities"):
        seen = set()
        for i, item in enumerate(supplement.get(group, [])):
            sid = item["subject_ref"]
            if sid in seen or sid not in types or (group == "entities" and types[sid] != "entity") or (group == "experience" and types[sid] != "person"):
                raise ContractError("invalid YBS subject scope")
            seen.add(sid)
            if group == "income":
                assessment = date.fromisoformat(item["assessment_date"])
                through = date.fromisoformat(item["records_through"])
                if assessment > day or through > assessment or through.year >= day.year:
                    raise ContractError("invalid YBS income chronology")
                sources = [s["source_ref"] for s in item["sources"]]
                if len(sources) != len(set(sources)):
                    raise ContractError("duplicate YBS income source")
            if group == "experience":
                early = date.fromisoformat(item["earliest_start"])
                late = date.fromisoformat(item["latest_start"])
                if early > late or late > day:
                    raise ContractError("invalid YBS experience chronology")
            if group == "entities":
                owners = [o["subject_ref"] for o in item["owners"]]
                if len(owners) != len(set(owners)) or any(types.get(owner) != "person" for owner in owners):
                    raise ContractError("invalid YBS owner scope")
                if (sum((Fraction(o["votes"]) for o in item["owners"]), Fraction()) > 100
                        or sum((Fraction(o["beneficial_ownership"]) for o in item["owners"]), Fraction()) > 100):
                    raise ContractError("invalid YBS ownership total")
            for path in _leaves(item):
                parts = path.split("/")
                subject, source = sid, None
                if group == "entities" and parts[1] == "owners":
                    subject = item["owners"][int(parts[2])]["subject_ref"]
                if group == "income" and parts[1] == "sources":
                    source = item["sources"][int(parts[2])]["source_ref"]
                scope[f"/supplement/{group}/{i}{path}"] = (subject, units.get(parts[-1], "none"), source)
    return scope


def _validate_hpml_limit_receipts(case, evidence, zone, as_of):
    """Bind one recorded locality/limit observation to the dated HPML case."""
    fields = dict.fromkeys(HPML_COUNTY_FIELDS, "none")
    fields.update({"/units": "count", "/applicable_conforming_limit": "USD"})
    rows = {item["field"]: item for item in evidence if item["domain"] == "hpml" and item["field"] in fields}
    if set(rows) != set(fields) or case["lien_position"] != "first":
        raise ContractError("incomplete HPML county limit basis")
    amount = case.get("applicable_conforming_limit")
    if case.get("units") not in (1, 2, 3, 4) or amount is None or amount != int(amount):
        raise ContractError("invalid HPML county limit measure")
    versions = set()
    for path, item in rows.items():
        effective = _instant(item["effective_at"])
        recorded = _instant(item["recorded_at"])
        if (item["source_type"], item["event"], item["meaning"], item["unit"], item["purpose"]) != (
            "record", "rate_set", "other", fields[path], "consumer"
        ) or not effective <= recorded <= as_of or effective.astimezone(zone).date().isoformat() != case["rate_set_date"]:
            raise ContractError("HPML county limit receipt scope mismatch")
        versions.add((item["subject_ref"], item["source_ref"], item["source_version"], effective, recorded))
    if len(versions) != 1:
        raise ContractError("HPML county limit receipt version mismatch")


def _validate_request(request, expected_bundle, expected_config, validators, expected_contract_version="1.0"):
    """Validate one request against trusted selected release digests."""
    canonical(request)
    version = request.get("version") if isinstance(request, dict) else None
    if version not in VERSIONS or expected_contract_version not in VERSIONS or (
        VERSIONS.index(version) > VERSIONS.index(expected_contract_version)
    ):
        raise ContractError("unsupported request version")
    _validate("request" if version == "1.0" else f"request-{version}", request, validators)
    if request["bundle_digest"] != expected_bundle or request["config_digest"] != expected_config:
        raise ContractError("stale bundle or configuration")
    try:
        zone = ZoneInfo(request["time_zone"])
    except (ZoneInfoNotFoundError, ValueError):
        raise ContractError("invalid time zone") from None
    as_of = _instant(request["as_of"])
    cases = request["cases"]
    if [c["domain"] for c in cases] != list(DOMAIN_KEYS):
        raise ContractError("domains must appear exactly once in directory order")
    required = set()
    case_by_key = {}
    supplement_scope = {}
    vmi_supplement = None
    hpml_limit_case = None
    for entry in cases:
        if entry["state"] == "ready":
            key = entry["domain"]
            case = entry["case"]
            if version in ("1.2", "1.3") and key == VMI_DOMAIN and "monitoring" in case:
                raise ContractError("VMI monitoring evidence is not transferable")
            schema = validators[key].schema
            _case_privacy(case, schema)
            _validate(key, case, validators)
            case_by_key[key] = case
            required.update((key, path) for path in _leaves(case))
            if "supplement" in entry:
                supplement = entry["supplement"]
                if key == "ybs" and version in ("1.1", "1.2", "1.3"):
                    supplement_scope = _ybs_evidence(case, supplement, as_of, zone, validators)
                    required.update((key, path) for path in supplement_scope)
                elif key == VMI_DOMAIN and version in ("1.2", "1.3"):
                    _validate("vmi-evidence-1.2", supplement, validators)
                    vmi_supplement = supplement
                    required.add((key, VMI_APPLICATION_DATE))
                elif key == "hpml" and version == "1.3":
                    _validate("hpml-limit-evidence-1.3", supplement, validators)
                    hpml_limit_case = case
                    required.update((key, path) for path in HPML_COUNTY_FIELDS)
                elif version in ("1.0", "1.1"):
                    raise ContractError("supplement outside YBS")
                else:
                    raise ContractError("supplement outside supported domain")
        elif "supplement" in entry:
            raise ContractError("supplement requires a ready case")
    found = set()
    for ev in request["evidence"]:
        key = (ev["domain"], ev["field"])
        if key in found or key not in required or ev["request_ref"] != request["request_ref"]:
            raise ContractError("evidence does not identify a unique case field")
        if _instant(ev["recorded_at"]) > as_of:
            raise ContractError("evidence recorded after review")
        _instant(ev["effective_at"])
        if key == (VMI_DOMAIN, VMI_APPLICATION_DATE):
            if not matches_receipt(
                ev, vmi_supplement["application_date"], request["request_ref"], as_of, zone,
                _instant(ev["effective_at"]), _instant(ev["recorded_at"]),
            ):
                raise ContractError("VMI supplement receipt evidence mismatch")
        elif key[1].startswith("/supplement/") and key[0] != "hpml":
            subject, unit, source = supplement_scope[key[1]]
            if (ev["subject_ref"] != subject or ev["unit"] != unit or ev["event"] != "other" or ev["meaning"] != "other"
                    or (source is not None and ev["source_ref"] != source) or _instant(ev["effective_at"]) > _instant(request["as_of"])
                    or _instant(ev["recorded_at"]) < _instant(ev["effective_at"])):
                raise ContractError("YBS supplement evidence scope mismatch")
            if unit == "date":
                supplement = next(c["supplement"] for c in cases if c["domain"] == "ybs")
                value = _pointer(supplement, key[1][len("/supplement"):])
                if _instant(ev["effective_at"]).astimezone(ZoneInfo(request["time_zone"])).date().isoformat() != value:
                    raise ContractError("YBS date evidence mismatch")
        field = ev["field"].rsplit("/", 1)[-1]
        if not key[1].startswith("/supplement/") and field in EVENT_FIELDS:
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
    if hpml_limit_case is not None:
        _validate_hpml_limit_receipts(hpml_limit_case, request["evidence"], zone, as_of)
    if input_digest(request) != request["input_digest"]:
        raise ContractError("input digest mismatch")
    return request



def validate_request(request):
    """Verify the installed release and validate a request before any evaluator runs."""
    try:
        lock = verify_release(ROOT)
        validators = _wire_contract(lock["contract_version"])
        return _validate_request(request, lock["bundle_id"], lock["config_sha256"], validators, lock["contract_version"])
    except ContractError:
        raise
    except Exception:
        raise ContractError("release or request validation failed") from None


def decision_digest(response):
    """Role-neutral digest using the released Foundation field selection."""
    return sha256(canonical({key: response[key] for key in ("input_digest", "decisions_digest", "comparison_digest", "domains", "auditor", "operational_state", "overflow")})).hexdigest()


def comparison_digest(proofs):
    return sha256(canonical(proofs)).hexdigest()

def _plain(value):
    if re.search(r"[<>]|https?://|www\.|@|\b(?:ssn|date of birth|street address)\b", value, re.I):
        raise ContractError("unsafe response text")


def _catalog(lock):
    """Read the catalog authenticated by the same verified manifest."""
    manifest_bytes = (DATA / "manifest.json").read_bytes()
    if sha256(manifest_bytes).hexdigest() != lock["manifest_sha256"]:
        raise ContractError("release manifest changed")
    manifest = json.loads(manifest_bytes, object_pairs_hook=_pairs)
    entries = [item for item in manifest["core"]["files"] if item["path"] == "catalog/mapping.json"]
    if len(entries) != 1:
        raise ContractError("catalog manifest mismatch")
    raw = (DATA / "catalog/mapping.json").read_bytes()
    if len(raw) != entries[0]["bytes"] or sha256(raw).hexdigest() != entries[0]["sha256"]:
        raise ContractError("catalog changed")
    data = json.loads(raw, object_pairs_hook=_pairs, parse_float=Decimal)
    catalog = {}
    for row in data["rows"]:
        domain, kind = row.get("domain"), row.get("kind")
        is_native_rule = kind == "requirement" or (domain == "auditor" and kind == "policy_auditor")
        if row.get("repository") == "compliance" and is_native_rule:
            key = (row["domain"], row["id"])
            if key in catalog:
                raise ContractError("duplicate catalog duty")
            catalog[key] = row
    return catalog


def catalog_rule(catalog, domain, rule_id):
    """Resolve a native ID only through an exact ID or a declared YBS category family."""
    if not isinstance(rule_id, str) or (domain in ("vmi", "auditor") and "*" in rule_id):
        raise ContractError("invalid concrete native rule")
    exact = catalog.get((domain, rule_id))
    if exact is not None:
        return exact
    if domain == "auditor":
        # Only finite IDs produced by the checked native auditor may resolve
        # through the five released wildcard rows.
        families = {
            "AUD-PRICING-*": {"APR", "APOR", "TABLE-DATE", "PRODUCT"},
            "AUD-DATES-*": {"APPLICATION", "CONSUMMATION", "DECISION"},
            "AUD-DWELLING-*": {"SECURED", "UNITS"},
            "AUD-COVERAGE-FLAGS-*": {"TRID", "ATR"},
            "AUD-SHARED-GAP-*": {"LOAN-AMOUNT", "APR", "APOR", "APOR-TABLE-DATE", "APOR-PRODUCT",
                                  "APPLICATION-DATE", "CONSUMMATION-DATE", "DECISION-DATE"},
        }
        matches = [row for pattern, suffixes in families.items()
                   if (row := catalog.get((domain, pattern))) is not None
                   and rule_id in {pattern[:-1] + suffix for suffix in suffixes}]
        if len(matches) != 1:
            raise ContractError("unknown or ambiguous native rule")
        return matches[0]
    if domain == "vmi":
        allowed = {
            "VMI-REQUEST-*": {"ETHNICITY", "RACE", "SEX", "MARITAL-STATUS", "AGE"},
            "VMI-OBSERVATION-*": {"ETHNICITY", "RACE", "SEX"},
        }
        matches = [row for pattern, suffixes in allowed.items()
                   if (row := catalog.get((domain, pattern))) is not None
                   and rule_id in {pattern[:-1] + suffix for suffix in suffixes}]
        if len(matches) != 1:
            raise ContractError("unknown or ambiguous native rule")
        return matches[0]
    if domain != "ybs":
        raise ContractError("unknown native rule")
    families = {
        "YBS-PERSON-*-PRODUCER", "YBS-ENTITY-*-CLOSELY-HELD",
        "YBS-ENTITY-*-CONFLICT", "YBS-ENTITY-*-TRUST", "YBS-ENTITY-*-SUCCESSION",
        "YBS-ENTITY-*-ATTRIBUTION", "YBS-CASE-*-OBLIGORS",
    }
    matches = []
    for (entry_domain, pattern), row in catalog.items():
        if entry_domain != domain or pattern not in families:
            continue
        before, after = pattern.split("*")
        if any(rule_id == before + category + after for category in ("YOUNG", "BEGINNING", "SMALL")):
            matches.append(row)
    if len(matches) != 1:
        raise ContractError("unknown or ambiguous native rule")
    return matches[0]


def _case_value(entry, field):
    if field.startswith("/supplement/") and entry["domain"] == "ybs" and "supplement" in entry:
        return _pointer(entry["supplement"], field[len("/supplement"):])
    return _pointer(entry["case"], field)


def _check_observation(observation, request):
    domain, field = observation["domain"], observation["field"]
    if COMPARABLE_FIELDS.get((domain, field)) != (observation["meaning"], observation["unit"]):
        raise ContractError("unregistered comparison meaning")
    records = [e for e in request["evidence"] if e["domain"] == domain and e["field"] == field]
    if len(records) != 1:
        raise ContractError("comparison lacks field evidence")
    evidence = records[0]
    pairs = {"request_ref": "request_ref", "subject_ref": "subject_ref", "document_ref": "source_ref", "source_version": "source_version", "purpose": "purpose", "event": "event", "at": "effective_at", "meaning": "meaning", "unit": "unit"}
    if any(observation[left] != evidence[right] for left, right in pairs.items()):
        raise ContractError("comparison scope differs from evidence")
    case = next(c for c in request["cases"] if c["domain"] == domain)
    if case["state"] != "ready":
        raise ContractError("comparison case did not run")
    value = _case_value(case, field)
    if value is None or isinstance(value, (bool, list, dict)) or str(value) != observation["value"]:
        raise ContractError("comparison value differs from evidence")


def _validate_proofs(proofs, domains, request, validators):
    canonical(proofs)
    if not isinstance(proofs, list) or len(proofs) > 18:
        raise ContractError("invalid comparison proofs")
    schema = validators["response"].schema
    validator = Draft202012Validator({"$ref": "#/$defs/comparison", "$defs": schema["$defs"]}, registry=Registry(), format_checker=FormatChecker())
    states = {d["domain"]: d["comparison"] for d in domains}
    expected = {key for key, status in states.items() if status in ("match", "conflict", "different_scope")}
    seen = set()
    for item in proofs:
        if not isinstance(item, dict) or set(item) != {"domain", "proof"} or item["domain"] in seen or item["domain"] not in expected:
            raise ContractError("invalid comparison proof identity")
        seen.add(item["domain"])
        comp = item["proof"]
        if list(validator.iter_errors(comp)) or comp["status"] != states[item["domain"]]:
            raise ContractError("comparison proof does not match response")
        _formats(comp, schema["$defs"]["comparison"], schema)
        left, right = comp["left"], comp["right"]
        if item["domain"] not in (left["domain"], right["domain"]):
            raise ContractError("comparison is outside its domain")
        _check_observation(left, request)
        _check_observation(right, request)
        same = all(left[k] == right[k] for k in left if k not in ("domain", "field", "value"))
        if comp["status"] == "different_scope":
            if same or comp.get("reason") != "different_scope":
                raise ContractError("different scope requires different evidence and reason")
        elif not same or (left["value"] == right["value"]) != (comp["status"] == "match"):
            raise ContractError("comparison meaning or value mismatch")
    if seen != expected:
        raise ContractError("comparison proof missing")


def _validate_response(response, request, validators, lock, comparison_proofs=None):
    """Validate transport. FSO hidden comparisons need assembly verification."""
    canonical(response)
    version = request["version"]
    _validate("response" if version == "1.0" else f"response-{version}", response, validators)
    for field in ("version", "role", "application_ref", "request_ref", "as_of", "bundle_digest", "config_digest", "input_digest"):
        if response[field] != request[field]:
            raise ContractError("response identity or release mismatch")
    if response["view"]["kind"] != request["role"]:
        raise ContractError("cross-role response")
    if [d["domain"] for d in response["domains"]] != list(DOMAIN_KEYS):
        raise ContractError("response domain directory mismatch")
    for domain, case in zip(response["domains"], request["cases"]):
        if case["state"] != "ready" and domain["state"] not in ("unavailable", "not_run", "unable_to_determine", "missing_proof"):
            raise ContractError("a limited case cannot become a pass")
        if case["state"] != "ready" and domain["coverage"] != "unknown":
            raise ContractError("limited case cannot establish coverage")
        if domain["coverage"] == "outside_scope" and domain["state"] != "not_applicable":
            raise ContractError("outside scope has inconsistent outcome")
        if domain["state"] in ("not_run", "unavailable") and domain["comparison"] in ("match", "conflict", "different_scope"):
            raise ContractError("a comparison requires a domain result")
        if (domain["state"] in ("not_run", "unavailable", "unable_to_determine", "missing_proof", "not_yet_due") or domain["comparison"] in ("missing", "not_run", "different_scope")) and "reason" not in domain:
            raise ContractError("limited result or skipped comparison requires a reason")
        if domain["comparison"] == "different_scope" and domain.get("reason") != "different_scope":
            raise ContractError("different scope requires a reason")
    if response["auditor"]["state"] not in ("not_run", "unavailable", "unable_to_determine", "missing_proof") and not any(d["state"] not in ("not_run", "unavailable") for d in response["domains"]):
        raise ContractError("auditor lacks a domain result")
    view = response["view"]
    _plain(view["summary"])
    if view["kind"] == "loan_officer":
        if comparison_proofs is not None:
            _validate_proofs(comparison_proofs, response["domains"], request, validators)
            if comparison_digest(comparison_proofs) != response["comparison_digest"]:
                raise ContractError("comparison digest mismatch")
        elif any(d["comparison"] in ("match", "conflict", "different_scope") for d in response["domains"]):
            raise ContractError("hidden comparison proof is required")
        elif response["comparison_digest"] != comparison_digest([]):
            raise ContractError("unexpected comparison digest")
        for action in view["actions"]:
            _plain(action["text"])
            if action["link_id"] not in set(DOMAIN_KEYS) | {"rerun"}:
                raise ContractError("unknown action link")
    else:
        if comparison_proofs is not None and comparison_proofs != view["comparisons"]:
            raise ContractError("comparison proof differs from examiner view")
        _validate_proofs(view["comparisons"], response["domains"], request, validators)
        if comparison_digest(view["comparisons"]) != response["comparison_digest"]:
            raise ContractError("comparison digest mismatch")
        catalog = _catalog(lock) if view["findings"] else {}
        for finding in view["findings"]:
            if not any(d["domain"] == finding["domain"] and d["state"] not in ("not_run", "unavailable") for d in response["domains"]):
                raise ContractError("finding lacks a domain result")
            row = catalog_rule(catalog, finding["domain"], finding["rule_id"])
            if not row or finding["citation"] not in row.get("citations", "").split("; ") or finding["basis"] != row.get("basis"):
                raise ContractError("finding is not a catalog duty")
            if finding["evidence_ref"] not in {e["source_ref"] for e in request["evidence"]}:
                raise ContractError("finding evidence is not in request")
            if not any(e["source_ref"] == finding["evidence_ref"] and e["source_version"] == finding["source_version"] and e["domain"] == finding["domain"] for e in request["evidence"]):
                raise ContractError("finding source version or scope mismatch")
            matching = [e for e in request["evidence"] if e["source_ref"] == finding["evidence_ref"] and e["source_version"] == finding["source_version"] and e["domain"] == finding["domain"] and e["field"] == finding["fact"]["field"]]
            selected = next(c for c in request["cases"] if c["domain"] == finding["domain"])
            if not matching or selected["state"] != "ready" or canonical(_case_value(selected, finding["fact"]["field"])) != canonical(finding["fact"]["value"]):
                raise ContractError("finding fact is not supported by scoped evidence")
    if decision_digest(response) != response["decision_digest"]:
        raise ContractError("decision digest mismatch")
    return response



def validate_response(response, request, comparison_proofs=None):
    """Verify the installed release, request and supplied role-specific response."""
    try:
        lock = verify_release(ROOT)
        validators = _wire_contract(lock["contract_version"])
        _validate_request(request, lock["bundle_id"], lock["config_sha256"], validators, lock["contract_version"])
        return _validate_response(response, request, validators, lock, comparison_proofs)
    except ContractError:
        raise
    except Exception:
        raise ContractError("release or response validation failed") from None
