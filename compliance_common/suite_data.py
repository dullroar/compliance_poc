"""Verify and install an operator-selected offline Foundation release."""

import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import tempfile


HASH = re.compile(r"[0-9a-f]{64}\Z")
REVISION = re.compile(r"[0-9a-f]{40}\Z")
SCHEMA_SHA256 = "0c5342e328c2a158204009d4195f5e8f40523dd28e68f02e90e0b619b068e9a8"


class RollbackError(OSError):
    """The saved release needs operator recovery."""


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _canonical(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False) + "\n").encode()


def _json(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError("duplicate JSON key")
            result[key] = value
        return result
    def invalid_constant(_value):
        raise ValueError("invalid JSON number")

    try:
        value = json.loads(raw, object_pairs_hook=pairs, parse_constant=invalid_constant)
        if _canonical(value) != raw:
            raise ValueError("noncanonical JSON")
        return value
    except (UnicodeError, json.JSONDecodeError, TypeError) as exc:
        raise ValueError("invalid JSON") from exc


def _path(name):
    if not isinstance(name, str) or not name or "\\" in name or any(ord(c) < 32 or ord(c) == 127 for c in name):
        raise ValueError("unsafe release path")
    path = PurePosixPath(name)
    if path.is_absolute() or any(p in (".", "..") for p in name.split("/")) or str(path) != name or ":" in name:
        raise ValueError("unsafe release path")
    return name


def _file(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"missing or unsafe file: {path.name}")
    return path.read_bytes()


_AUTHORITY_INDEXES = {}


def historical_source(root: Path, manifest_path: str, source: dict) -> Path:
    """Resolve a historical pack source only in the pack and at the pinned digest.

    The index is pinned by the installed lock. This function verifies the object
    bytes on every call. It does not claim that different snapshots are equivalent.
    """
    root = Path(root)
    manifest_path = _path(manifest_path)
    source_path = _path(source.get("local_path"))
    if source_path.startswith("suite_data/authorities/objects/"):
        return _acquired_source(root, manifest_path, source, source_path)
    digest = source.get("sha256")
    if not isinstance(digest, str) or not HASH.fullmatch(digest):
        raise ValueError("invalid source digest")
    lock = _json(_file(root / "suite.lock.json"))
    index_raw = _file(root / "suite_data/authorities/index.json")
    if _sha(index_raw) != lock.get("authority_sha256"):
        raise ValueError("authority index digest mismatch")
    index_digest = _sha(index_raw)
    if index_digest not in _AUTHORITY_INDEXES:
        _AUTHORITY_INDEXES[index_digest] = json.loads(index_raw)
    index = _AUTHORITY_INDEXES[index_digest]
    matches = [record for record in index["records"]
               if record.get("manifest") == manifest_path
               and record.get("path") == source_path
               and record.get("sha256") == digest
               and record.get("source", {}).get("id") == source.get("id")]
    if len(matches) != 1:
        raise ValueError("historical source alias mismatch")
    obj = root / "suite_data/authorities/objects" / digest
    if _sha(_file(obj)) != digest:
        raise ValueError("historical source object digest mismatch")
    return obj


def _acquired_source(root: Path, manifest_path: str, source: dict, source_path: str) -> Path:
    """Resolve a text request only from the authenticated acquisition index."""
    if not re.fullmatch(r"compliance_mcp/[a-z][a-z0-9_]*/pack/manifest\.yaml", manifest_path):
        raise ValueError("invalid pack scope")
    digest = source.get("sha256")
    if not isinstance(digest, str) or not HASH.fullmatch(digest):
        raise ValueError("invalid source digest")
    if source_path != f"suite_data/authorities/objects/{digest}":
        raise ValueError("acquired source object mismatch")
    lock = _json(_file(root / "suite.lock.json"))
    raw = _file(root / "suite_data/authorities/index.json")
    if _sha(raw) != lock.get("authority_sha256"):
        raise ValueError("authority index digest mismatch")
    index = json.loads(raw)
    requests = index.get("requests")
    if not isinstance(requests, list) or not isinstance(source.get("id"), str) or not source["id"]:
        raise ValueError("invalid acquisition index or source ID")
    matches = []
    for record in requests:
        if not isinstance(record, dict) or not isinstance(record.get("request_id"), str):
            raise ValueError("invalid acquisition record")
        aliases = record.get("aliases", [])
        if not isinstance(aliases, list) or any(not isinstance(a, str) or not a for a in aliases):
            raise ValueError("invalid acquisition aliases")
        if source["id"] == record["request_id"] or source["id"] in aliases:
            matches.append(record)
    if len(matches) != 1:
        raise ValueError("acquired source alias mismatch or ambiguity")
    record = matches[0]
    if record.get("status") != "acquired" or record.get("format") not in ("xml", "html"):
        raise ValueError("unsupported acquired source")
    if "retrieval_date" in source:
        raise ValueError("use retrieved_date in a pack source")
    for field in ("sha256", "url", "citation", "issue_date", "retrieval_date", "format"):
        expected = record.get(field)
        actual = source.get("retrieved_date" if field == "retrieval_date" else field)
        if not isinstance(expected, str) or not expected or actual is None or str(actual) != expected:
            raise ValueError(f"acquired source {field} mismatch")
    for field in ("issuer", "legal_effective_date"):
        if field in source and str(source[field]) != record.get(field):
            raise ValueError(f"acquired source {field} mismatch")
    obj = root / source_path
    if _sha(_file(obj)) != digest:
        raise ValueError("acquired source object digest mismatch")
    return obj


def verify_release(root: Path, *, expected_revision: str | None = None, expected_lock_sha256: str | None = None) -> dict:
    """Check the complete local pair. Optional expectations are independent trust pins."""
    root = Path(root)
    if root.is_symlink() or not root.is_dir():
        raise ValueError("unsafe release root")
    raw = _file(root / "suite.lock.json")
    if expected_lock_sha256 is not None and (not HASH.fullmatch(expected_lock_sha256) or _sha(raw) != expected_lock_sha256):
        raise ValueError("trusted lock digest mismatch")
    lock = _json(raw)
    keys = {"format_version", "foundation_revision", "bundle_id", "manifest_sha256", "config_sha256", "authority_sha256", "contract_version", "schema_sha256"}
    if not isinstance(lock, dict) or set(lock) != keys or lock["format_version"] != "1" or lock["contract_version"] not in ("1.0", "1.1", "1.2", "1.3"):
        raise ValueError("unsupported lock")
    if not isinstance(lock["foundation_revision"], str) or not REVISION.fullmatch(lock["foundation_revision"]):
        raise ValueError("invalid revision")
    if expected_revision is not None and (not REVISION.fullmatch(expected_revision) or lock["foundation_revision"] != expected_revision):
        raise ValueError("trusted revision mismatch")
    for field in ("bundle_id", "manifest_sha256", "config_sha256", "authority_sha256", "schema_sha256"):
        if not isinstance(lock[field], str) or not HASH.fullmatch(lock[field]):
            raise ValueError("invalid lock digest")
    if lock["schema_sha256"] != SCHEMA_SHA256:
        raise ValueError("unsupported lending schema")
    payload = root / "suite_data"
    if payload.is_symlink() or not payload.is_dir():
        raise ValueError("unsafe payload root")
    raw = _file(payload / "manifest.json")
    manifest = _json(raw)
    if not isinstance(manifest, dict) or set(manifest) != {"core", "bundle_id"} or not isinstance(manifest["core"], dict):
        raise ValueError("invalid manifest")
    core = manifest["core"]
    core_keys = {"format_version", "foundation_revision", "contract_version", "native_pins", "files"}
    if set(core) != core_keys:
        raise ValueError("invalid manifest core")
    if (core["format_version"] != "1"
            or core["contract_version"] != lock["contract_version"]
            or core["foundation_revision"] != lock["foundation_revision"]
            or manifest["bundle_id"] != lock["bundle_id"]
            or _sha(raw) != lock["manifest_sha256"]
            or _sha(_canonical(core)) != lock["bundle_id"]):
        raise ValueError("manifest identity mismatch")
    entries = core["files"]
    if not isinstance(entries, list):
        raise ValueError("invalid manifest entries")
    names = []
    for entry in entries:
        if not isinstance(entry, dict) or set(entry) != {"path", "bytes", "sha256"}:
            raise ValueError("invalid manifest entry")
        if (type(entry["bytes"]) is not int or entry["bytes"] < 0
                or not isinstance(entry["sha256"], str)
                or not HASH.fullmatch(entry["sha256"])):
            raise ValueError("invalid manifest entry")
        names.append(_path(entry["path"]))
    if names != sorted(set(names)) or "manifest.json" in names:
        raise ValueError("duplicate or unordered manifest paths")
    actual, dirs = set(), set()
    for path in payload.rglob("*"):
        name = _path(path.relative_to(payload).as_posix())
        if path.is_symlink():
            raise ValueError("symlink in payload")
        if path.is_file():
            actual.add(name)
        elif path.is_dir():
            dirs.add(name)
        else:
            raise ValueError("unsupported payload entry")
    expected_dirs = {str(parent) for name in names for parent in PurePosixPath(name).parents if str(parent) != "."}
    if actual != set(names) | {"manifest.json"} or dirs != expected_dirs:
        raise ValueError("unexpected or missing payload entries")
    for entry in entries:
        data = _file(payload / entry["path"])
        if len(data) != entry["bytes"] or _sha(data) != entry["sha256"]:
            raise ValueError(f"payload mismatch: {entry['path']}")
    for field, name in (("config_sha256", "config/lending.yaml"), ("authority_sha256", "authorities/index.json"), ("schema_sha256", "schemas/lending.schema.json")):
        if _sha(_file(payload / name)) != lock[field]:
            raise ValueError(f"lock mismatch: {field}")
    return lock



def verified_lending_registry(root):
    """Verify the locked manifest and exact projected registry bytes."""
    root = Path(root)
    root = root.absolute()
    for directory in (*root.parents, root, root / 'suite_data', root / 'suite_data/config'):
        if directory.is_symlink() or not directory.is_dir():
            raise ValueError('unsafe release directory')
    lock = _json(_file(root / 'suite.lock.json'))
    raw_manifest = _file(root / 'suite_data/manifest.json')
    if _sha(raw_manifest) != lock.get('manifest_sha256'):
        raise ValueError('manifest digest mismatch')
    manifest = _json(raw_manifest)
    core = manifest['core']
    if (_sha(_canonical(core)) != lock.get('bundle_id')
            or manifest.get('bundle_id') != lock.get('bundle_id')
            or core.get('foundation_revision') != lock.get('foundation_revision')
            or core.get('contract_version') != lock.get('contract_version')):
        raise ValueError('manifest identity mismatch')
    matches = [e for e in core['files'] if e['path'] == 'config/lending.json']
    if len(matches) != 1:
        raise ValueError('missing or duplicate lending registry')
    raw = _file(root / 'suite_data/config/lending.json')
    if len(raw) != matches[0]['bytes'] or _sha(raw) != matches[0]['sha256']:
        raise ValueError('lending registry digest mismatch')
    return _json(raw)

def install_release(root: Path, bundle: Path, expected_revision: str, expected_lock_sha256: str) -> None:
    """Stage and verify before publishing; restore the old pair on publication error."""
    root, bundle = Path(root), Path(bundle)
    if (not bundle.is_absolute() or bundle.is_symlink()
            or {p.name for p in bundle.iterdir()} != {"suite.lock.json", "suite_data"}):
        raise ValueError("bundle must be an absolute release directory")
    if (not isinstance(expected_revision, str) or not REVISION.fullmatch(expected_revision)
            or not isinstance(expected_lock_sha256, str) or not HASH.fullmatch(expected_lock_sha256)):
        raise ValueError("independent revision and lock digest required")
    if root.is_symlink() or not root.is_dir():
        raise ValueError("unsafe install root")
    # A leftover directory after a killed installer requires operator inspection.
    # Never break another installer's lock based on an assumed stale PID.
    mutex = root / ".rdd-install.lock"
    try:
        mutex.mkdir()
    except FileExistsError as exc:
        raise ValueError("another install is active or needs recovery") from exc
    keep_mutex = False
    try:
        _install_locked(root, bundle, expected_revision, expected_lock_sha256)
    except RollbackError:
        keep_mutex = True
        raise
    finally:
        if not keep_mutex:
            mutex.rmdir()


def _install_locked(root, bundle, expected_revision, expected_lock_sha256):
    selected = verify_release(bundle, expected_revision=expected_revision, expected_lock_sha256=expected_lock_sha256)
    lock, payload = root / "suite.lock.json", root / "suite_data"
    exists = (lock.exists() or lock.is_symlink(), payload.exists() or payload.is_symlink())
    if any(exists):
        if not all(exists):
            raise ValueError("incomplete installed release")
        current = verify_release(root)
        if current["bundle_id"] == selected["bundle_id"]:
            if _sha(_file(lock)) != expected_lock_sha256:
                raise ValueError("installed lock differs")
            return
    stage = Path(tempfile.mkdtemp(prefix=".rdd-stage-", dir=root))
    keep_stage = False
    try:
        shutil.copyfile(bundle / "suite.lock.json", stage / "suite.lock.json")
        shutil.copytree(bundle / "suite_data", stage / "suite_data", symlinks=True)
        verify_release(stage, expected_revision=expected_revision, expected_lock_sha256=expected_lock_sha256)
        moved_old = []
        moved_new = []
        try:
            for name in ("suite.lock.json", "suite_data"):
                if (root / name).exists():
                    os.replace(root / name, stage / ("old-" + name))
                    moved_old.append(name)
            for name in ("suite_data", "suite.lock.json"):
                os.replace(stage / name, root / name)
                moved_new.append(name)
            verify_release(root, expected_revision=expected_revision, expected_lock_sha256=expected_lock_sha256)
        except BaseException:
            try:
                for name in reversed(moved_new):
                    os.replace(root / name, stage / name)
                for name in reversed(moved_old):
                    os.replace(stage / ("old-" + name), root / name)
            except BaseException as rollback_error:
                keep_stage = True
                raise RollbackError(f"rollback failed; preserve and inspect {stage}") from rollback_error
            raise
    finally:
        if not keep_stage:
            shutil.rmtree(stage)


def select_setting_with_continuity(root, key, as_of_date, *, application_date=None):
    """Select a verified Foundation or continuity setting."""
    from compliance_common.rdd_continuity import select_setting_with_continuity as select
    return select(root, key, as_of_date, application_date=application_date)
