#!/usr/bin/env python3
# Run me when: checking the Foundation candidate and duty inventories.
"""Check local regulatory coverage evidence against the installed release.

The mapping CSV is a review ledger. Its facts, citations and native_tests
columns copy the frozen catalog; they do not prove a current reader. A hold
names an owner and reason. The 03 candidate receipt covers reviewed semantic
additions to the frozen census. It is not a replacement source baseline. A
current_delta row admits only its exact path, kind, digest and occurrence count,
with a separate evidence record, owner, reason and test. Its evidence record
names path, kind, candidate_digest, count, source and role as well as a basis.
A current_delta_cohort groups explicit current additions into one evidence file.
Each member retains its own source, role, basis, exact occurrence count and
digest in the named regression proof; its cohort identity binds all members.

For closure, record a JSON evidence file with a basis and the identity being
resolved. Setting records name setting, reader, readers, and, for multiple
readers, duplicate_reader_reason. Duty records name repository, id, status,
and los_id for a paired duty. Cohort records name cohort, candidate_digest and
role. Each resolution also names an existing regression test. These checks
validate the recorded relationship, not legal interpretation or test outcome.
Inventory keeps LOS holds visible. Strict gates Compliance supported readers,
its consumed settings and unexplained duties on both sides. Candidate matching uses a multiset of
path, kind and semantic digest; it does not prove runtime reachability.

The PoC report accounts for exact additions as unreviewed holds. It does not
resolve any strict gate. A draft receipt is an observation, not an approval.
"""

import ast
from collections import Counter, defaultdict
import csv
from fnmatch import fnmatchcase
import hashlib
import io
import json
import os
import re
from pathlib import Path
import subprocess
import sys

import yaml


ROOT = Path(__file__).resolve().parents[1]
POC_RECEIPT = "docs/rdd-candidate-deltas.json"
STRUCTURAL_RECEIPT = "docs/rdd-evidence/rdd-structural-plumbing.json"


def digest(value):
    data = json.dumps(value, ensure_ascii=False, sort_keys=True,
                      default=str, separators=(",", ":")).encode()
    return hashlib.sha256(data).hexdigest()


def python_candidates(path, text):
    """Enumerate the semantic Python candidates in the Foundation census.

    Line numbers do not form part of the comparison. The multiset retains
    duplicates and distinguishes paths, kinds and literal or expression values.
    """
    tree = ast.parse(text, filename=path)
    rows = []

    class Visitor(ast.NodeVisitor):
        def visit_Call(self, node):
            if (isinstance(node.func, ast.Attribute)
                    and node.func.attr in {"get", "setdefault"}
                    and len(node.args) >= 2):
                rows.append((path, "python_fallback", digest(ast.dump(node, include_attributes=False))))
            self.generic_visit(node)

        def visit_Constant(self, node):
            rows.append((path, "python_literal", digest(node.value)))

        def visit_Compare(self, node):
            rows.append((path, "python_comparison", digest(ast.dump(node, include_attributes=False))))
            self.generic_visit(node)

    Visitor().visit(tree)
    return Counter(rows)


def structural_python_candidates(path, text):
    """Count structural occurrences without changing frozen candidate identities.

    A matching digest can also occur in a business context; callers must
    account for that ambiguity before applying these counts to additions.
    """
    tree = ast.parse(text, filename=path)
    parents = {child: parent for parent in ast.walk(tree) for child in ast.iter_child_nodes(parent)}
    result = Counter()
    exceptions = {"ValueError", "TypeError", "KeyError", "RuntimeError", "ContractError", "DispatchError"}
    builtin_types = {"str", "int", "float", "bool", "bytes", "dict", "list", "tuple", "set"}
    shadowed = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store)}
    shadowed |= {node.arg for node in ast.walk(tree) if isinstance(node, ast.arg)}
    shadowed |= {alias.asname or alias.name.split(".")[0] for node in ast.walk(tree)
                 if isinstance(node, (ast.Import, ast.ImportFrom)) for alias in node.names}
    shadowed |= {node.name for node in ast.walk(tree) if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}

    def field_name(value):
        # Digits may encode a threshold, date, citation or version.
        return isinstance(value, str) and re.fullmatch(r"[A-Za-z_]+", value) is not None

    def plain_exception_text(value):
        return not any(char.isdigit() for char in value) and not re.search(r"\b(?:CFR|USC)\b", value, re.IGNORECASE)

    def in_business_fallback(node):
        ancestor = node
        in_fallback = False
        while ancestor in parents:
            child, ancestor = ancestor, parents[ancestor]
            if (isinstance(ancestor, ast.Call) and isinstance(ancestor.func, ast.Attribute)
                    and ancestor.func.attr in {"get", "setdefault"}
                    and any(child is arg for arg in ancestor.args[1:])):
                in_fallback = True
                break
        return in_fallback

    def simple_value(node):
        return isinstance(node, (ast.Name, ast.Attribute)) and not any(
            isinstance(part, ast.Call) for part in ast.walk(node))

    def structural_comparison(node):
        if len(node.ops) != 1 or len(node.comparators) != 1:
            return False
        left, right, op = node.left, node.comparators[0], node.ops[0]
        if isinstance(op, (ast.Is, ast.IsNot)):
            if ((isinstance(right, ast.Constant) and right.value is None and simple_value(left))
                    or (isinstance(left, ast.Constant) and left.value is None and simple_value(right))):
                return True
        if isinstance(op, (ast.Is, ast.IsNot, ast.Eq, ast.NotEq)) and "type" not in shadowed:
            for call, expected in ((left, right), (right, left)):
                if (isinstance(call, ast.Call) and isinstance(call.func, ast.Name) and call.func.id == "type"
                        and len(call.args) == 1 and not call.keywords and simple_value(call.args[0])
                        and isinstance(expected, ast.Name) and expected.id in builtin_types
                        and expected.id not in shadowed):
                    return True
        if not isinstance(op, ast.Eq):
            return False
        for call, zero in ((left, right), (right, left)):
            if ("len" not in shadowed and isinstance(call, ast.Call) and isinstance(call.func, ast.Name)
                    and call.func.id == "len" and len(call.args) == 1 and not call.keywords
                    and simple_value(call.args[0]) and isinstance(zero, ast.Constant)
                    and type(zero.value) is int and zero.value == 0):
                return True
        return False

    for node in ast.walk(tree):
        if in_business_fallback(node):
            continue
        if isinstance(node, ast.Compare) and structural_comparison(node):
            result[(path, "python_comparison", digest(ast.dump(node, include_attributes=False)))] += 1
        if not isinstance(node, ast.Constant):
            continue
        parent = parents.get(node)
        structural = node.value is None or node.value is True or node.value is False or node.value == ""
        if (isinstance(parent, ast.Compare) and structural_comparison(parent)
                and type(node.value) is int and node.value == 0):
            structural = True
        if isinstance(node.value, str):
            structural |= len(node.value) == 64 and all(c in "0123456789abcdefABCDEF" for c in node.value)
            structural |= isinstance(parent, ast.Dict) and any(key is node for key in parent.keys) and field_name(node.value)
            if isinstance(parent, ast.Expr):
                owner = parents.get(parent)
                structural |= isinstance(owner, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and bool(owner.body) and owner.body[0] is parent
            if isinstance(parent, ast.Call) and isinstance(parent.func, ast.Name):
                structural |= parent.func.id in exceptions and node in parent.args and plain_exception_text(node.value)
            # A literal dictionary is a proven receiver; arbitrary get methods
            # may encode business selectors, so leave those unresolved.
            if (isinstance(parent, ast.Call) and isinstance(parent.func, ast.Attribute)
                    and parent.func.attr == "get" and len(parent.args) == 1 and not parent.keywords
                    and parent.args[0] is node and isinstance(parent.func.value, ast.Dict)
                    and field_name(node.value)):
                structural = True
            # Admit only literal f-string fragments directly used as an
            # exception message, excluding formatted business expressions.
            if isinstance(parent, ast.JoinedStr) and plain_exception_text(node.value):
                call = parents.get(parent)
                structural |= (isinstance(call, ast.Call) and isinstance(call.func, ast.Name)
                               and call.func.id in exceptions and parent in call.args)
        if structural:
            result[(path, "python_literal", digest(node.value))] += 1
    return result


def structured_candidates(path, value):
    rows = Counter()

    def walk(node):
        if isinstance(node, dict):
            if not node:
                rows[(path, "empty_mapping", digest({}))] += 1
            for key in sorted(node, key=lambda item: str(item)):
                walk(node[key])
        elif isinstance(node, list):
            if not node:
                rows[(path, "empty_sequence", digest([]))] += 1
            for child in node:
                walk(child)
        else:
            rows[(path, "structured_leaf", digest(node))] += 1
    walk(value)
    return rows


def structural_structured_candidates(path, value):
    """Classify only JSON Schema type declarations, never instance values."""
    result = Counter()
    if not (path.endswith(".schema.json") or path.endswith(".schema.yaml")
            or path.endswith(".schema.yml")):
        return result
    schema_types = {"null", "boolean", "object", "array", "number", "integer", "string"}
    blocked = {"default", "const", "enum", "examples", "example", "if", "then", "else", "dependentSchemas"}

    def walk(node):
        if not isinstance(node, dict):
            return
        for key, child in node.items():
            if key in blocked:
                continue
            if key == "type" and isinstance(child, str) and child in schema_types:
                result[(path, "structured_leaf", digest(child))] += 1
            elif key in {"properties", "patternProperties", "$defs", "definitions"} and isinstance(child, dict):
                for subschema in child.values():
                    walk(subschema)
            elif key in {"items", "additionalProperties", "not"}:
                walk(child)
            elif key in {"allOf", "anyOf", "oneOf", "prefixItems"} and isinstance(child, list):
                for subschema in child:
                    walk(subschema)
    walk(value)
    return result


PREFIXES = ("compliance_mcp/", "compliance_common/", "builders/", "orchestrator/",
            "intake/", "prompts/", "agents/", "tests/", "agent_prompts.py",
            "agents.yaml", "specs/regimes/")


def _scan(root, *, structural=False):
    """Scan the same candidate kinds and scope as the frozen builder."""
    result = subprocess.run(["git", "-C", str(root), "ls-files", "-co", "--exclude-standard", "-z"],
                            check=True, stdout=subprocess.PIPE)
    paths = result.stdout.decode().split("\0")
    rows = Counter()
    for path in paths:
        if not path or not path.startswith(PREFIXES) or path.startswith("tests/"):
            continue
        source = root / path
        if source.is_symlink() or not source.is_file():
            raise ValueError(f"missing or unsafe candidate source: {path}")
        suffix = source.suffix.lower()
        if "/sources/" in path:
            if suffix == ".csv":
                with source.open(encoding="utf-8-sig", newline="") as stream:
                    for value in next(csv.reader(stream), []):
                        rows[(path, "source_table_column", digest(value))] += 1
            continue
        if suffix not in {".py", ".csv", ".yaml", ".yml", ".json", ".sql", ".html",
                          ".jinja", ".jinja2", ".j2", ".js", ".ts", ".tsx", ".jsx", ".md", ".txt"}:
            continue
        text = source.read_text(encoding="utf-8")
        if suffix == ".py":
            rows.update(structural_python_candidates(path, text) if structural else python_candidates(path, text))
        elif structural and suffix in {".yaml", ".yml", ".json"}:
            value = json.loads(text) if suffix == ".json" else yaml.safe_load(text)
            rows.update(structural_structured_candidates(path, value))
        elif structural:
            continue
        elif suffix == ".csv":
            for record in csv.reader(io.StringIO(text, newline="")):
                for value in record:
                    rows[(path, "csv_cell", digest(value))] += 1
        elif suffix in {".yaml", ".yml", ".json"}:
            value = json.loads(text) if suffix == ".json" else yaml.safe_load(text)
            rows.update(structured_candidates(path, value))
        else:
            for line in text.splitlines():
                if line.strip():
                    rows[(path, "text_line", digest(line))] += 1
    return rows


def scan(root):
    return _scan(root)


def scan_structural(root):
    return _scan(root, structural=True)


def read_rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def check_candidates(actual, frozen, predecessor):
    """Reject candidates absent from the frozen census and accounted deltas."""
    unexpected = actual - frozen - predecessor
    if unexpected:
        path, kind, value_hash = next(iter(sorted(unexpected)))
        raise ValueError(f"unclassified candidate: {path}: {kind}: {value_hash}")


def draft_structural_receipt(lock, cohort):
    members = sorted((list(key), count) for key, count in cohort.items())
    return {"version": 1, "bundle_id": lock["bundle_id"],
            "manifest_sha256": lock["manifest_sha256"],
            "cohort": "structural_plumbing", "digest": digest(members),
            "identities": len(cohort), "occurrences": sum(cohort.values())}


def check_structural_receipt(root, lock, cohort):
    if not cohort:
        return
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("duplicate structural receipt key")
            result[key] = value
        return result

    try:
        actual = json.loads(evidence_file(root, STRUCTURAL_RECEIPT), object_pairs_hook=unique)
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError("missing or invalid structural plumbing receipt") from exc
    if actual != draft_structural_receipt(lock, cohort):
        raise ValueError("stale structural plumbing receipt")


def draft_poc_receipt(root, lock, additions):
    """Capture exact observed identities without claiming semantic review."""
    groups = defaultdict(dict)
    for (path, kind, value_hash), count in sorted(additions.items()):
        groups[(path, kind)][value_hash] = count
    return {"version": 1, "bundle_id": lock["bundle_id"],
            "status": "unreviewed", "basis": "Observed local candidates; no legal or reader conclusion.",
            "witness": {"kind": "automated observation", "source": "scripts/check_rdd_coverage.py:scan",
                        "semantic_review": "pending"},
            "groups": [{"path": path, "kind": kind, "source": path,
                        "owner": "Compliance reconciliation", "role": "unreviewed candidate",
                        "members": members} for (path, kind), members in sorted(groups.items())]}


def check_poc_receipt(root, lock, additions):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("duplicate PoC candidate receipt key")
            result[key] = value
        return result
    try:
        receipt = json.loads(evidence_file(root, POC_RECEIPT), object_pairs_hook=unique)
    except json.JSONDecodeError as exc:
        raise ValueError("invalid PoC candidate receipt") from exc
    expected = draft_poc_receipt(root, lock, additions)
    if json.dumps(receipt, sort_keys=True, separators=(",", ":")) != json.dumps(expected, sort_keys=True, separators=(",", ":")):
        raise ValueError("PoC candidate receipt differs from observed additions or release")
    return receipt


def check_binding(setting, binding):
    """Require a reader or an explicit hold for each setting."""
    if not binding or binding.get("key") != setting:
        raise ValueError(f"unbound setting: {setting}")
    if binding.get("status") == "hold":
        if not binding.get("owner") or not binding.get("reason"):
            raise ValueError(f"unowned setting hold: {setting}")
    elif binding.get("status") == "non_consumed_scope":
        if not all(binding.get(field) for field in ("owner", "reason", "test", "evidence")):
            raise ValueError(f"unsupported setting scope: {setting}")
    elif binding.get("status") == "bound":
        if not all(binding.get(field) for field in ("reader", "test", "evidence")):
            raise ValueError(f"unsupported setting binding: {setting}")
    else:
        raise ValueError(f"invalid setting disposition: {setting}")


def evidence_file(root, name):
    path = Path(name)
    if not name or path.is_absolute() or ".." in path.parts:
        raise ValueError("invalid evidence path")
    target = root / path
    if target.is_symlink() or not target.is_file():
        raise ValueError(f"missing evidence file: {name}")
    return target.read_text(encoding="utf-8")


def evidence_record(root, name):
    try:
        value = json.loads(evidence_file(root, name))
    except json.JSONDecodeError as exc:
        raise ValueError("invalid evidence record") from exc
    if not isinstance(value, dict) or not value.get("basis"):
        raise ValueError("evidence record lacks basis")
    return value



def grouped_evidence(root, mapping):
    """Validate grouped ledgers against the exact rows that refer to them."""
    groups = {}
    proof_cache = set()
    categories = {'setting': 'setting', 'duty': 'duty', 'cohort': 'cohort',
                  'regulatory_cohort': 'regulatory_cohort', 'policy_cohort': 'policy_cohort'}
    for row in mapping:
        name = row.get('evidence', '')
        if row.get('type') not in categories or not name or row.get('status') in ('hold', 'acceptance_reference'):
            continue
        if name not in groups:
            def unique(pairs):
                result = {}
                for key, value in pairs:
                    if key in result:
                        raise ValueError('duplicate grouped evidence key')
                    result[key] = value
                return result
            try:
                obj = json.loads(evidence_file(root, name), object_pairs_hook=unique)
            except json.JSONDecodeError as exc:
                raise ValueError('invalid grouped evidence JSON') from exc
            if not isinstance(obj, dict) or obj.get('kind') != 'grouped_evidence':
                groups[name] = None
                continue
            if (not name.startswith('docs/rdd-evidence/') or set(obj) != {'kind', 'category', 'entries'}
                    or obj['category'] not in set(categories.values()) or not isinstance(obj['entries'], dict)
                    or not obj['entries']):
                raise ValueError('invalid grouped evidence ledger')
            groups[name] = (obj, set())
        group = groups[name]
        if group is None:
            continue
        obj, seen = group
        category = categories[row['type']]
        key = row['repository'] + ':' + row['id'] if category == 'duty' else row['id']
        if obj['category'] != category or key in seen or key not in obj['entries']:
            raise ValueError('duplicate or missing grouped evidence member')
        entry = obj['entries'][key]
        if not isinstance(entry, dict) or not isinstance(entry.get('basis'), str) or not entry['basis'].strip():
            raise ValueError('grouped evidence member lacks basis')
        if category != 'setting':
            method = entry.get('proof_test')
            if (row['test'] not in ('tests/test_rdd_duty_evidence.py', 'tests/test_rdd_coverage.py')
                    or not isinstance(entry.get('role'), str) or not entry['role'].strip()
                    or not isinstance(method, str) or not method.startswith('test_')):
                raise ValueError('grouped evidence lacks dedicated proof')
            proof_key = (row['test'], method, name)
            if proof_key in proof_cache:
                seen.add(key)
                continue
            proof = evidence_file(root, row['test'])
            try:
                tree = ast.parse(proof)
            except SyntaxError as exc:
                raise ValueError('invalid grouped evidence proof') from exc
            methods = [node for node in ast.walk(tree) if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
                       and node.name == method]
            if len(methods) != 1:
                raise ValueError('grouped evidence lacks named proof test')
            nodes = list(ast.walk(methods[0]))
            if (not any(isinstance(node, ast.Constant) and node.value == name for node in nodes)
                    or not any(isinstance(node, ast.Subscript) and isinstance(node.slice, ast.Constant)
                               and node.slice.value == 'entries' for node in nodes)
                    or not any(isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                               and node.func.attr in ('read_text', 'read_bytes') for node in nodes)
                    or not any(isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                               and isinstance(node.func.value, ast.Name) and node.func.value.id == 'json'
                               and node.func.attr in ('load', 'loads') for node in nodes)
                    or not any(isinstance(node, ast.Assert) or
                               (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                                and node.func.attr.startswith('assert')) for node in nodes)):
                raise ValueError('grouped evidence proof does not check scoped entries')
            proof_cache.add(proof_key)
        seen.add(key)
    for group in groups.values():
        if group is not None and set(group[0]['entries']) != group[1]:
            raise ValueError('grouped evidence has extra or missing members')
    return groups


def row_evidence(root, row, groups):
    group = groups.get(row['evidence'])
    if group is None:
        return evidence_record(root, row['evidence']), False
    key = row['repository'] + ':' + row['id'] if row['type'] == 'duty' else row['id']
    return group[0]['entries'][key], True


def validate_delta_source_step(root, step_id, path):
    """Require a completed or ready RDD step authorized for this path."""
    if __package__:
        from scripts.plan_preflight import parse_step
    else:
        from plan_preflight import parse_step

    roots = (root / 'plans/rdd-review/steps', root / 'plans/archive/rdd-review/steps')

    def load_step(sid):
        if not isinstance(sid, str) or not re.fullmatch(r'[a-z0-9][a-z0-9-]*', sid):
            raise ValueError('invalid source step ID')
        matches = [base / (sid + '.md') for base in roots if (base / (sid + '.md')).is_file()]
        if len(matches) != 1 or matches[0].is_symlink():
            raise ValueError('unknown or ambiguous source step')
        step = parse_step(matches[0].read_text(encoding='utf-8'))
        if step.id != sid:
            raise ValueError('source step ID differs from its file name')
        return step

    step = load_step(step_id)
    if not any(fnmatchcase(path, pattern) for pattern in step.touches):
        raise ValueError('source step does not touch path')
    if step.status == 'done':
        return
    if (step.status not in ('pending', 'in_progress')
            or any(load_step(dep).status != 'done' for dep in step.depends_on)):
        raise ValueError('source step is not complete or ready')


def verify_current_delta_cohort(root, row, available, used, structural=None):
    """Verify explicit, individually evidenced additions without inferring roles."""
    if (row.get("repository") != "compliance" or row.get("status") != "reviewed"
            or not row.get("owner") or not row.get("reason")):
        raise ValueError("invalid current candidate cohort")
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("duplicate current candidate cohort evidence key")
            result[key] = value
        return result

    try:
        basis = json.loads(evidence_file(root, row.get("evidence", "")), object_pairs_hook=unique)
    except json.JSONDecodeError as exc:
        raise ValueError("invalid current candidate cohort evidence") from exc
    file_fields = {'path', 'multiset_sha256', 'source_step', 'identities', 'occurrences', 'role', 'basis'}
    if isinstance(basis, dict) and set(basis) == file_fields:
        path = basis['path']
        if (not isinstance(path, str) or not path.startswith(('compliance_mcp/', 'compliance_common/',
                                                              'orchestrator/', 'specs/regimes/'))
                or row.get('path') != path or not row.get('evidence', '').startswith('docs/rdd-evidence/')
                or any(not isinstance(basis[k], str) or not basis[k].strip() for k in ('source_step', 'role', 'basis'))
                or type(basis['identities']) is not int or type(basis['occurrences']) is not int):
            raise ValueError('invalid file-level cohort')
        evidence_file(root, path)
        validate_delta_source_step(root, basis['source_step'], path)
        remaining = available - used
        if structural is None:
            raise ValueError('structural census unavailable for file cohort')
        substantive = remaining - structural
        members = Counter({key: count for key, count in substantive.items() if key[0] == path})
        receipt = digest(sorted((key[0], key[1], key[2], count) for key, count in members.items()))
        identity = digest({'file': basis, 'test': row['test']})
        proof = evidence_file(root, row.get('test', ''))
        try:
            test_tree = ast.parse(proof)
        except SyntaxError as exc:
            raise ValueError('invalid file-level cohort test') from exc
        test_functions = [node for node in ast.walk(test_tree) if isinstance(node, ast.FunctionDef)
                          and node.name.startswith('test_')]
        has_proof = any(any(isinstance(node, ast.Constant) and node.value in (path, identity)
                            for node in ast.walk(func)) and
                        any(isinstance(node, ast.Assert) or (isinstance(node, ast.Call) and
                            isinstance(node.func, ast.Attribute) and node.func.attr.startswith('assert'))
                            for node in ast.walk(func)) for func in test_functions)
        if (not members or basis['multiset_sha256'] != receipt or basis['identities'] != len(members)
                or basis['occurrences'] != sum(members.values()) or row.get('count') != str(len(members))
                or row.get('id') != identity or row.get('digest') != identity
                or not has_proof):
            raise ValueError('file-level cohort differs from reviewed multiset or proof')
        return members
    if not isinstance(basis, dict) or set(basis) != {"basis", "members"}:
        raise ValueError("invalid current candidate cohort evidence")
    members = basis.get("members")
    if not isinstance(members, list) or not members:
        raise ValueError("current candidate cohort has no members")
    if not isinstance(basis.get("basis"), str) or not basis["basis"].strip():
        raise ValueError("current candidate cohort lacks basis")
    proof = evidence_file(root, row.get("test", ""))
    expected_fields = {"path", "kind", "candidate_digest", "count", "source", "role", "basis"}
    accepted = Counter()
    for item in members:
        if not isinstance(item, dict) or set(item) != expected_fields:
            raise ValueError("invalid current candidate cohort member")
        if (any(not isinstance(item[field], str) or not item[field].strip()
                for field in expected_fields - {"count"})
                or type(item["count"]) is not int or item["count"] <= 0
                or item["source"] != item["path"]):
            raise ValueError("current candidate cohort member lacks evidence")
        key = (item["path"], item["kind"], item["candidate_digest"])
        if key in accepted or key in used or available[key] != item["count"]:
            raise ValueError("duplicate or stale current candidate cohort member")
        evidence_file(root, item["source"])
        if item["candidate_digest"] not in proof:
            raise ValueError("current candidate cohort member lacks test proof")
        accepted[key] = item["count"]
    identity = digest({"basis": basis["basis"], "members": sorted(members, key=lambda item: (item["path"], item["kind"], item["candidate_digest"])),
                       "test": row["test"]})
    if row.get("id") != identity or row.get("digest") != identity or row.get("count") != str(len(members)):
        raise ValueError("current candidate cohort digest differs")
    return accepted


def reader_uses_key(source, symbol, key):
    tree = ast.parse(source)
    scopes = [tree] if symbol == "module" else [node for node in ast.walk(tree)
              if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
              and node.name == symbol]
    return len(scopes) == 1 and any(isinstance(node, ast.Constant) and node.value == key
                                    for node in ast.walk(scopes[0]))


def readers_for_settings(root, keys):
    """Index each requested setting's direct references in a single source scan."""
    found = {key: set() for key in keys}
    if not found:
        return found

    class Visitor(ast.NodeVisitor):
        def __init__(self, relative):
            self.relative = relative
            self.scope = []

        def visit_FunctionDef(self, node):
            self.scope.append(node.name)
            self.generic_visit(node)
            self.scope.pop()

        visit_AsyncFunctionDef = visit_FunctionDef

        def visit_Constant(self, node):
            if isinstance(node.value, str) and node.value in found:
                scope = self.scope[-1] if self.scope else "module"
                found[node.value].add(self.relative + ":" + scope)

    for prefix in ("compliance_mcp", "compliance_common", "orchestrator", "intake"):
        for path in (root / prefix).rglob("*.py"):
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            Visitor(path.relative_to(root).as_posix()).visit(tree)
    return found


def verify_cohorts(sites, ledger, policy_rows):
    """Verify the frozen builder's per-site review and reader cohorts."""
    groups = defaultdict(list)
    for site, item in ledger.items():
        if item["disposition"] == "review_required":
            row = sites[site]
            groups[(row["repository"], row["path"], row["kind"], row["owner"])].append((site, row["value_sha256"]))
    cohorts = [r for r in policy_rows if r["kind"] == "reader_review_cohort"]
    indexed = {r["id"]: r for r in cohorts}
    if len(indexed) != len(cohorts) or len(indexed) != len(groups):
        raise ValueError("missing or duplicate reader review cohort")
    for group, members in groups.items():
        repo, path, kind, owner = group
        row = indexed.get(digest(group))
        reason = (f"{len(members)} {kind} sites owned by {owner}. Per-site setting role, consumer, source "
                  "and event evidence remain unverified; hold for review.")
        if (not row or row["value_sha256"] != digest(sorted(members))
                or row["native_path"] != repo + "/" + path
                or row["reader"] != owner + "; exact reader remains unverified"
                or row["disposition"] != "review_required" or row["reason"] != reason
                or row["test"] != "reader-review-cohort-integrity"):
            raise ValueError("invalid reader review cohort")
    boundaries = [r for r in policy_rows if r["kind"] == "reader_boundary"]
    boundary_fields = ("id", "value_sha256", "native_path", "reader", "disposition", "reason", "test", "key")
    if len(boundaries) != 205 or digest(sorted(tuple(r[k] for k in boundary_fields) for r in boundaries)) != "57822ff7b53c6dd83b5bd6bef10ca11242857da6b6e1e5110859a5e975f99dbd":
        raise ValueError("reader boundary evidence changed")
    for row in boundaries:
        _, site = row["id"].split(":", 1)
        if site not in sites or row["value_sha256"] != sites[site]["value_sha256"] or site not in ledger:
            raise ValueError("reader boundary candidate differs")
    packs = [r for r in policy_rows if r["kind"] == "reader_pack_file"]
    pack_fields = ("id", "value_sha256", "native_path", "reader", "disposition", "reason", "test")
    if len(packs) != 45 or digest(sorted(tuple(r[k] for k in pack_fields) for r in packs)) != "8487328aa4a6b38e395725b7cfb4907e8ac55474e274cb7fef097466d0925930":
        raise ValueError("pack cohort evidence changed")
    files = defaultdict(list)
    for site, row in sites.items():
        if row["repository"] == "compliance":
            files[row["path"]].append((site, row["value_sha256"]))
    for row in packs:
        members = files[row["native_path"]]
        if not members or digest(sorted(members)) != row["value_sha256"]:
            raise ValueError("pack cohort candidates differ")
    return groups, indexed




def validate_frozen_cohort_evidence(identity, basis, proof, grouped, expected_digest):
    """Keep frozen identity and digest checks for either evidence format."""
    if (basis.get('cohort') != identity or (not grouped and identity not in proof)
            or basis.get('candidate_digest') != expected_digest or not basis.get('role')):
        raise ValueError('cohort role evidence is missing')

def verify_delta_cohorts(root, rows, available, explicit, structural_scan):
    """Reserve structural occurrences before accepting reviewed file multisets."""
    current = explicit.copy()
    file_rows = []
    for row in rows:
        basis = json.loads(evidence_file(root, row['evidence']))
        if isinstance(basis, dict) and 'multiset_sha256' in basis:
            file_rows.append(row)
        else:
            current.update(verify_current_delta_cohort(root, row, available, current, structural_scan))
    reserved = structural_scan - current
    seen_paths = set()
    for row in file_rows:
        if row.get('path') in seen_paths:
            raise ValueError('duplicate file-level cohort path')
        seen_paths.add(row.get('path'))
        # File receipts cover only substantive occurrences left after the reservation.
        members = verify_current_delta_cohort(root, row, available, current, reserved)
        current.update(members)
    return current, reserved

def inventory(root, strict=False, *, poc=False, quiet=False):
    """Reconcile the checked release, native candidates, and explicit holds."""
    from compliance_common.suite_data import verify_release

    if strict and poc:
        raise ValueError("PoC accounting cannot be used for strict coverage")
    lock = verify_release(root)
    data = root / "suite_data"
    candidates = read_rows(data / "inventory/candidates.csv")
    dispositions = read_rows(data / "inventory/dispositions.csv")
    sites = {row["site_id"]: row for row in candidates}
    if len(sites) != len(candidates):
        raise ValueError("duplicate frozen candidate")
    ledger = {row["site_id"]: row for row in dispositions}
    if len(ledger) != len(dispositions) or set(ledger) != set(sites):
        raise ValueError("missing or duplicate candidate disposition")
    regulatory = {r["site_id"]: r for r in read_rows(data / "inventory/regulatory.csv")}
    policy_rows = read_rows(data / "inventory/policy.csv")
    policy = {r["site_id"]: r for r in policy_rows if r["site_id"]}
    for site, row in sites.items():
        item = ledger[site]
        if not all(row.get(k) for k in ("classification", "owner", "repository", "path", "locator", "kind")):
            raise ValueError("unclassified or unowned candidate")
        if row["value_sha256"] != item["value_sha256"]:
            raise ValueError("candidate digest differs from disposition")
        state = item["disposition"]
        if state == "review_required":
            if item["reference"]:
                raise ValueError("unexpected pending candidate reference")
        elif state == "policy_record":
            record = policy.get(site)
            if not record or record["key"] != item["reference"] or record["value_sha256"] != row["value_sha256"]:
                raise ValueError("invalid policy candidate binding")
        elif state == "regulatory_record":
            record = regulatory.get(site)
            if not record or item["reference"] != site or record["value_sha256"] != row["value_sha256"]:
                raise ValueError("invalid regulatory candidate binding")
        else:
            raise ValueError("unknown candidate disposition")

    groups, cohort_rows = verify_cohorts(sites, ledger, policy_rows)
    regulatory_groups = defaultdict(list)
    for site, row in regulatory.items():
        if row["disposition"] in {"unresolved", "policy_review"}:
            candidate = sites[site]
            group = (candidate["repository"], candidate["path"], candidate["kind"], candidate["owner"])
            regulatory_groups[group].append((site, candidate["value_sha256"]))
    policy_groups = defaultdict(list)
    for site, row in policy.items():
        if row["disposition"] in {"native_binding_review", "loader_declared_only", "direct_file_access", "unknown"}:
            candidate = sites[site]
            group = (candidate["repository"], candidate["path"], candidate["kind"], candidate["owner"])
            policy_groups[group].append((site, candidate["value_sha256"]))
    mapping = read_rows(root / "docs/rdd-mapping.csv")
    evidence_groups = grouped_evidence(root, mapping)
    receipt = [r for r in mapping if r["type"] == "candidate"]
    signature = sorted((r["path"], r["kind"], r["digest"], r["count"], r["status"]) for r in receipt)
    if digest(signature) != "8851f417c7992df8c7f98758966bcd7096851dbee58c65eb68f84673d3155fd3":
        raise ValueError("predecessor semantic receipt changed")
    previous = Counter()
    for row in receipt:
        if not row["owner"] or not row["reason"]:
            raise ValueError("unowned predecessor candidate")
        previous[(row["path"], row["kind"], row["digest"])] += int(row["count"])
    candidate_holds = {digest((r["path"], r["kind"], r["digest"], r["count"])): r
                       for r in receipt if r["status"] == "hold"}
    frozen = Counter((r["path"], r["kind"], r["value_sha256"])
                     for r in candidates if r["repository"] == "compliance")
    actual = scan(root)
    current_rows = [r for r in mapping if r["type"] == "current_delta"]
    current = Counter()
    for row in current_rows:
        key = (row["path"], row["kind"], row["digest"])
        if key in current or row["repository"] != "compliance" or row["status"] != "reviewed":
            raise ValueError("duplicate or invalid current candidate receipt")
        if not row["owner"] or not row["reason"]:
            raise ValueError("unowned current candidate receipt")
        try:
            count = int(row["count"])
        except ValueError as exc:
            raise ValueError("invalid current candidate count") from exc
        if count <= 0 or count != (actual - frozen - previous)[key]:
            raise ValueError("current candidate receipt does not match actual additions")
        basis = evidence_record(root, row["evidence"])
        proof = evidence_file(root, row["test"])
        if (basis.get("path") != row["path"] or basis.get("kind") != row["kind"]
                or basis.get("candidate_digest") != row["digest"] or basis.get("count") != count
                or not basis.get("source") or not basis.get("role") or row["digest"] not in proof):
            raise ValueError("current candidate evidence differs from receipt")
        current[key] = count
    structural_scan = scan_structural(root) - frozen - previous
    delta_cohorts = [r for r in mapping if r["type"] == "current_delta_cohort"]
    current, structural = verify_delta_cohorts(root, delta_cohorts, actual - frozen - previous, current, structural_scan)
    additions = actual - frozen - previous - current
    # Structural occurrences were reserved before verified file-level receipts.
    structural_additions = additions & structural
    structural_digest = digest(sorted((list(key), count) for key, count in structural_additions.items()))
    if strict and structural_additions:
        check_structural_receipt(root, lock, structural_additions)
    if poc:
        check_poc_receipt(root, lock, additions)
    else:
        check_candidates(actual, frozen, previous + current + structural_additions)

    settings = json.loads((data / "config/lending.json").read_text())["settings"]
    setting_rows = [r for r in mapping if r["type"] == "setting"]
    by_setting = {r["id"]: r for r in setting_rows}
    if len(by_setting) != len(setting_rows) or set(by_setting) != {r["key"] for r in settings}:
        raise ValueError("missing or duplicate setting disposition")
    compliance_settings = {r["key"] for r in settings if "compliance" in r["consumers"]}
    setting_keys = {r["key"] for r in settings}
    setting_catalog = {r["key"]: r for r in settings}
    if any(r["key"] and r["key"] not in setting_keys for r in list(regulatory.values()) + list(policy.values())):
        raise ValueError("candidate names an unknown setting")
    reader_index = readers_for_settings(root, (key for key, row in by_setting.items() if row["status"] == "bound"))
    setting_holds = 0
    for key, row in by_setting.items():
        setting = setting_catalog[key]
        if (row["facts"] != "scope: " + setting["scope"] + "; selector: " + setting["selector"]
                or row["citations"] != setting["reference"]
                or row["native_tests"] != "; ".join(setting["tests"])):
            raise ValueError(f"setting metadata differs from release: {key}")
        check_binding(key, dict(row, key=row["id"], reader=row["reference"]))
        if row["status"] == "hold":
            setting_holds += key in compliance_settings
        elif row["status"] == "non_consumed_scope":
            basis, grouped = row_evidence(root, row, evidence_groups)
            proof = evidence_file(root, row["test"])
            if (key in compliance_settings or not row["owner"] or not row["reason"]
                    or basis.get("setting") != key or basis.get("status") != "non_consumed_scope"
                    or key not in proof):
                raise ValueError(f"invalid non-consumed scope: {key}")
        else:
            reader_path, sep, symbol = row["reference"].partition(":")
            source = evidence_file(root, reader_path)
            proof = evidence_file(root, row["test"])
            basis, grouped = row_evidence(root, row, evidence_groups)
            if (not sep or not symbol or not reader_uses_key(source, symbol, key) or key not in proof
                    or basis.get("setting") != key or basis.get("reader") != row["reference"]):
                raise ValueError(f"setting reader is not evidenced: {key}")
            readers = reader_index[key]
            declared = basis.get("readers")
            if not isinstance(declared, list) or len(declared) != len(set(declared)) or set(declared) != readers:
                raise ValueError(f"setting reader inventory differs: {key}")
            if len(readers) > 1 and not basis.get("duplicate_reader_reason"):
                raise ValueError(f"duplicate setting readers lack evidence: {key}")

    catalog = json.loads((data / "catalog/mapping.json").read_text())["rows"]
    expected = {(r["repository"], r["id"]): r for r in catalog}
    duty_rows = [r for r in mapping if r["type"] == "duty"]
    duties = {(r["repository"], r["id"]): r for r in duty_rows}
    if len(expected) != len(catalog) or len(duties) != len(duty_rows) or set(duties) != set(expected):
        raise ValueError("missing or duplicate duty")
    duty_holds = Counter()
    acceptance_references = set()
    los_ids = {r["id"] for r in catalog if r["repository"] == "los"}
    for key, row in duties.items():
        original = expected[key]
        if (row["facts"] != " | ".join(original.get("fact_and_timing_text", [])).replace("\n", " ")
                or row["citations"] != original.get("citations", "")
                or row["native_tests"] != "; ".join(original.get("test_paths", []))
                or row["path"] != original.get("spec", {}).get("path", "")):
            raise ValueError("duty source metadata differs from release")
        if not row["owner"] or not row["reason"]:
            raise ValueError("unowned or unexplained duty")
        if row["status"] == "hold":
            if row["reference"]:
                raise ValueError("LOS reference has no independent binding evidence")
            duty_holds[row["repository"]] += 1
        elif row["status"] == "acceptance_reference":
            if (row["repository"] != "los" or original["kind"] != "acceptance_test"
                    or original["duty_facets"] or row["reference"]
                    or row["evidence"] != "docs/rdd-acceptance-results.json"
                    or row["test"] != "tests/test_rdd_acceptance_evidence.py"):
                raise ValueError("invalid acceptance-reference disposition")
            acceptance_references.add(row["id"])
        elif row["status"] in {"resolved", "paired", "one_sided", "different_scope",
                                "auditor_separate", "non_duty_artifact", "deferred_boundary"}:
            proof = evidence_file(root, row["test"])
            basis, grouped = row_evidence(root, row, evidence_groups)
            if ((not grouped and row["id"] not in proof) or basis.get("id") != row["id"]
                    or basis.get("repository") != row["repository"] or basis.get("status") != row["status"]):
                raise ValueError("duty evidence does not identify the duty")
            if row["status"] in {"resolved", "paired"} and (row["reference"] not in los_ids or (not grouped and row["reference"] not in proof) or basis.get("los_id") != row["reference"]):
                raise ValueError("LOS reference does not match recorded evidence")
            if row["status"] not in {"resolved", "paired"} and row["reference"]:
                raise ValueError("one-sided duty cannot have a paired LOS reference")
        else:
            raise ValueError("unknown duty disposition")
    if acceptance_references:
        if __package__:
            from scripts.rdd_acceptance_evidence import verify_receipt
        else:
            from rdd_acceptance_evidence import verify_receipt
        verify_receipt(root, catalog, acceptance_references, os.environ.get("RDD_LOS_REPO"))
    resolutions = [r for r in mapping if r["type"] == "cohort"]
    resolved = {r["id"]: r for r in resolutions}
    if len(resolved) != len(resolutions) or not set(resolved) <= set(cohort_rows):
        raise ValueError("unknown or duplicate cohort resolution")
    for identity, row in resolved.items():
        if row["status"] != "resolved" or not row["owner"] or not row["reason"]:
            raise ValueError("unexplained cohort resolution")
        basis, grouped = row_evidence(root, row, evidence_groups)
        proof = evidence_file(root, row["test"])
        validate_frozen_cohort_evidence(identity, basis, proof, grouped, cohort_rows[identity]["value_sha256"])
    regulatory_resolutions = [r for r in mapping if r["type"] == "regulatory_cohort"]
    regulatory_by_id = {r["id"]: r for r in regulatory_resolutions}
    regulatory_ids = {digest(group): group for group in regulatory_groups}
    if len(regulatory_by_id) != len(regulatory_resolutions) or not set(regulatory_by_id) <= set(regulatory_ids):
        raise ValueError("unknown or duplicate regulatory cohort resolution")
    for identity, row in regulatory_by_id.items():
        if row["status"] != "resolved" or not row["owner"] or not row["reason"]:
            raise ValueError("unexplained regulatory cohort resolution")
        basis, grouped = row_evidence(root, row, evidence_groups)
        proof = evidence_file(root, row["test"])
        validate_frozen_cohort_evidence(identity, basis, proof, grouped,
                                        digest(sorted(regulatory_groups[regulatory_ids[identity]])))
    policy_resolutions = [r for r in mapping if r["type"] == "policy_cohort"]
    policy_by_id = {r["id"]: r for r in policy_resolutions}
    policy_ids = {digest(group): group for group in policy_groups}
    if len(policy_by_id) != len(policy_resolutions) or not set(policy_by_id) <= set(policy_ids):
        raise ValueError("unknown or duplicate policy cohort resolution")
    for identity, row in policy_by_id.items():
        if row["status"] != "resolved" or not row["owner"] or not row["reason"]:
            raise ValueError("unexplained policy cohort resolution")
        basis, grouped = row_evidence(root, row, evidence_groups)
        proof = evidence_file(root, row["test"])
        validate_frozen_cohort_evidence(identity, basis, proof, grouped,
                                        digest(sorted(policy_groups[policy_ids[identity]])))
    candidate_resolutions = [r for r in mapping if r["type"] == "candidate_resolution"]
    candidate_by_id = {r["id"]: r for r in candidate_resolutions}
    if len(candidate_by_id) != len(candidate_resolutions) or not set(candidate_by_id) <= set(candidate_holds):
        raise ValueError("unknown or duplicate predecessor resolution")
    for identity, row in candidate_by_id.items():
        if row["status"] != "resolved" or not row["owner"] or not row["reason"]:
            raise ValueError("unexplained predecessor resolution")
        basis = evidence_record(root, row["evidence"])
        proof = evidence_file(root, row["test"])
        if (basis.get("candidate") != identity or identity not in proof
                or basis.get("candidate_digest") != candidate_holds[identity]["digest"] or not basis.get("role")):
            raise ValueError("predecessor role evidence is missing")
    reader_holds = Counter()
    for group in groups:
        repo, path, _, _ = group
        if digest(group) not in resolved:
            reader_holds[repo] += 1
    relevant = sum(1 for group in groups if group[0] == "compliance" and group[1].startswith(("compliance_mcp/", "compliance_common/", "orchestrator/", "intake/")) and digest(group) not in resolved)
    regulatory_relevant = sum(1 for group in regulatory_groups if group[0] == "compliance" and group[1].startswith(("compliance_mcp/", "compliance_common/", "orchestrator/", "intake/")) and digest(group) not in regulatory_by_id)
    policy_relevant = sum(1 for group in policy_groups if group[0] == "compliance" and group[1].startswith(("compliance_mcp/", "compliance_common/", "orchestrator/", "intake/")) and digest(group) not in policy_by_id)
    remaining_candidates = len(set(candidate_holds) - set(candidate_by_id))
    if any(r["type"] not in {"candidate", "current_delta", "current_delta_cohort", "setting", "duty", "cohort", "regulatory_cohort", "policy_cohort", "candidate_resolution"} for r in mapping):
        raise ValueError("unknown crosswalk row")
    if not quiet:
        print(f"Inventory: {len(sites)} frozen candidates, {len(receipt)} predecessor records, "
          f"{len(settings)} settings, {len(duties)} duties, {len(groups)} review cohorts")
        print(f"Open cohorts: Compliance {reader_holds['compliance']} (supported-reader scope {relevant}), LOS {reader_holds['los']}; "
          f"unbound Compliance settings {setting_holds}; duty holds: Compliance {duty_holds['compliance']}, LOS {duty_holds['los']}")
        print(f"Open supported-reader regulatory cohorts {regulatory_relevant}, policy cohorts {policy_relevant}, predecessor metadata holds {remaining_candidates}")
    if strict and (relevant or regulatory_relevant or policy_relevant or remaining_candidates or setting_holds or duty_holds["compliance"] or duty_holds["los"]):
        raise ValueError("strict coverage has unresolved supported-reader, setting or duty holds")
    return {"mode": "poc_inventory" if poc else "strict" if strict else "inventory",
            "bundle_id": lock["bundle_id"], "strict_status": "blocked" if (additions or relevant or regulatory_relevant or policy_relevant or remaining_candidates or setting_holds or duty_holds["compliance"] or duty_holds["los"]) else "no_recorded_holds",
            "structural_plumbing": {"digest": structural_digest, "occurrences": sum(structural_additions.values())},
            "candidate_additions": {"identities": len(additions), "occurrences": sum(additions.values()), "status": "unreviewed"},
            "setting_holds": [{"key": key, "owner": row["owner"], "reason": row["reason"],
                               "scope": setting_catalog[key]["scope"], "selector": setting_catalog[key]["selector"],
                               "source": setting_catalog[key]["reference"]}
                              for key, row in sorted(by_setting.items()) if row["status"] == "hold" and key in compliance_settings],
            "duty_holds": [{"repository": row["repository"], "domain": expected[(row["repository"], row["id"])].get("domain"),
                            "id": row["id"], "owner": row["owner"], "reason": row["reason"]} for row in duty_rows if row["status"] == "hold"],
            "cohorts": {"compliance": reader_holds["compliance"], "los": reader_holds["los"], "supported_readers": relevant,
                        "regulatory": regulatory_relevant, "policy": policy_relevant, "predecessor": remaining_candidates}}


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in {"--inventory", "--strict", "--poc-report", "--draft-poc-receipt", "--draft-structural-receipt"}:
        print("usage: check_rdd_coverage.py --inventory|--strict|--poc-report|--draft-poc-receipt|--draft-structural-receipt", file=sys.stderr)
        return 2
    try:
        if sys.argv[1] in {"--draft-poc-receipt", "--draft-structural-receipt"}:
            from compliance_common.suite_data import verify_release
            lock = verify_release(ROOT)
            frozen = Counter((r["path"], r["kind"], r["value_sha256"]) for r in read_rows(ROOT / "suite_data/inventory/candidates.csv") if r["repository"] == "compliance")
            mapping = read_rows(ROOT / "docs/rdd-mapping.csv")
            predecessor = Counter()
            current = Counter()
            for row in mapping:
                key = (row["path"], row["kind"], row["digest"])
                if row["type"] == "candidate":
                    predecessor[key] += int(row["count"])
                elif row["type"] == "current_delta":
                    current[key] += int(row["count"])
            actual = scan(ROOT)
            structural_scan = scan_structural(ROOT) - frozen - predecessor
            cohorts = [row for row in mapping if row["type"] == "current_delta_cohort"]
            current, reserved = verify_delta_cohorts(ROOT, cohorts, actual - frozen - predecessor, current, structural_scan)
            previous = predecessor + current
            additions = actual - frozen - previous
            if sys.argv[1] == "--draft-structural-receipt":
                cohort = additions & reserved
                receipt = draft_structural_receipt(lock, cohort)
            else:
                receipt = draft_poc_receipt(ROOT, lock, additions)
            print(json.dumps(receipt, indent=2, sort_keys=True))
        elif sys.argv[1] == "--poc-report":
            print(json.dumps(inventory(ROOT, poc=True, quiet=True), indent=2, sort_keys=True))
        else:
            inventory(ROOT, strict=sys.argv[1] == "--strict")
    except (ValueError, OSError, KeyError) as exc:
        print(f"coverage error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))
    sys.exit(main())
