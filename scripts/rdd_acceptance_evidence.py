#!/usr/bin/env python3
# Run me when: validating pinned LOS acceptance-reference execution evidence.
"""Validate reference evidence; an acceptance case is not itself a legal duty."""
import hashlib
import json
import re
from pathlib import Path
import subprocess


MANIFEST_SHA256 = '2fcd71bc93e6346522181cfe29a57fe094992d8de2daac14836cef6ebb0ca6a7'
RECEIPT_SHA256 = 'bf28b7c46ab681aa9a2bca19e313d2d3e64da2339680827cb7b739eee6726337'


def verify_receipt(root, catalog, selected, los_root):
    """Check pin, exact catalog membership and positive per-case pytest results."""
    lock = json.loads((root / 'suite.lock.json').read_text())
    manifest_bytes = (root / 'suite_data/manifest.json').read_bytes()
    receipt_bytes = (root / 'docs/rdd-acceptance-results.json').read_bytes()
    if not los_root and (hashlib.sha256(manifest_bytes).hexdigest() != MANIFEST_SHA256 or
                         hashlib.sha256(receipt_bytes).hexdigest() != RECEIPT_SHA256):
        raise ValueError('standalone acceptance manifest or receipt digest differs')
    manifest = json.loads(manifest_bytes)
    receipt = json.loads(receipt_bytes)
    native_pin = manifest['core']['native_pins']['los']
    if receipt['bundle_id'] != lock['bundle_id'] or receipt['los_revision'] != native_pin:
        raise ValueError('acceptance receipt differs from Foundation lock')
    if los_root:
        los_root = Path(los_root)
        head = subprocess.check_output(['git', '-C', str(los_root), 'rev-parse', 'HEAD'], text=True).strip()
        status = subprocess.check_output(['git', '-C', str(los_root), 'status', '--porcelain', '--untracked-files=all'], text=True)
        if head != native_pin or status:
            raise ValueError('LOS worktree is not clean at the Foundation native pin')
    accepted = {r['id']: r for r in catalog if r['repository'] == 'los' and r['kind'] == 'acceptance_test'}
    files = receipt['files']
    by_path = {entry['path']: entry for entry in files}
    if len(by_path) != len(files):
        raise ValueError('duplicate acceptance file result')
    records = receipt['records']
    by_id = {r['id']: r for r in records}
    if len(by_id) != len(records) or not set(by_id) <= set(accepted):
        raise ValueError('duplicate or unknown acceptance receipt identity')
    if set(selected) != set(by_id):
        raise ValueError('acceptance dispositions differ from receipt identities')
    for identity, record in by_id.items():
        row = accepted[identity]
        if row['duty_facets'] or record['test_paths'] != row['test_paths'] or not row['test_paths']:
            raise ValueError(f'{identity}: acceptance catalog paths or kind differ')
        locator = row.get('nonduty_locator') or {}
        spec_path = Path(locator.get('path', ''))
        if spec_path.is_absolute() or '..' in spec_path.parts or not spec_path.parts:
            raise ValueError(f'{identity}: invalid acceptance specification path')
        if los_root:
            spec_file = los_root / spec_path
            if spec_file.is_symlink() or not spec_file.is_file():
                raise ValueError(f'{identity}: missing acceptance specification')
            source = spec_file.read_text(encoding='utf-8')
            section = source.partition('### 11. Acceptance tests')[2].split('\n### ', 1)[0]
            matches = re.findall(r'^\|\s*' + re.escape(identity) + r'\s*\|(.+)$', section, re.MULTILINE)
            if len(matches) != 1 or not all(fact in matches[0] for fact in row['fact_and_timing_text']):
                raise ValueError(f'{identity}: pinned acceptance case differs from catalog')
        paths = row['test_paths']
        if len(paths) != len(set(paths)):
            raise ValueError(f'{identity}: duplicate test path')
        if los_root:
            for path in paths:
                candidate = Path(path)
                if candidate.is_absolute() or '..' in candidate.parts or (los_root / candidate).is_symlink() or not (los_root / candidate).is_file():
                    raise ValueError(f'{identity}: missing or unsafe native test path')
            if not any(identity in (los_root / path).read_text(encoding="utf-8") for path in paths):
                raise ValueError(f"{identity}: marker absent from pinned test sources")
        if any(path not in by_path or by_path[path]['process_status'] != 0 for path in paths):
            raise ValueError(f'{identity}: failed or missing test file')
        if any(not any(identity in item['markers'] for item in by_path[path]['items']) for path in paths):
            raise ValueError(f'{identity}: a catalog path has no matching execution')
        executions = record['executions']
        expected = [item for path in paths for item in by_path[path]['items'] if identity in item['markers']]
        if executions != expected:
            raise ValueError(f'{identity}: acceptance executions omitted or aliased')
        if not executions or len({e['nodeid'] for e in executions}) != len(executions):
            raise ValueError(f'{identity}: missing or duplicate execution')
        for execution in executions:
            if identity not in execution['markers'] or execution['nodeid'].split('::', 1)[0] not in paths or execution['outcomes'] != {
                    'setup': 'passed', 'call': 'passed', 'teardown': 'passed'}:
                raise ValueError(f'{identity}: unproven or failed acceptance execution')
    return len(by_id)
