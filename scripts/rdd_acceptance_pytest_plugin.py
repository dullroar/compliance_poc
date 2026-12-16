# Run me when: collecting exact LOS acceptance markers during a pinned pytest run.
"""Pytest plugin used by the acceptance-reference evidence collector."""
import json
import os
from collections import defaultdict
from pathlib import Path

marked_items = {}
reports = defaultdict(dict)

def pytest_collection_modifyitems(session, config, items):
    selection_path = os.environ.get('RDD_ACCEPTANCE_SELECTION')
    selection = json.loads(Path(selection_path).read_text()) if selection_path else None
    deselected = []
    kept = []
    for item in items:
        markers = []
        for marker in item.iter_markers(name='spec'):
            markers.extend(value for value in marker.args if isinstance(value, str) and value.startswith('AT-'))
        if selection is not None:
            path = item.nodeid.split('::', 1)[0]
            markers = [identity for identity in markers if path in selection.get(identity, [])]
            (kept if markers else deselected).append(item)
        if markers:
            marked_items[item.nodeid] = sorted(set(markers))
    if selection is not None:
        items[:] = kept
        config.hook.pytest_deselected(items=deselected)

def pytest_runtest_logreport(report):
    if report.nodeid in marked_items:
        reports[report.nodeid][report.when] = report.outcome

def pytest_sessionfinish(session, exitstatus):
    Path(os.environ['RDD_ACCEPTANCE_OUT']).write_text(json.dumps({
        'exitstatus': int(exitstatus), 'items': [{'nodeid': nodeid, 'markers': markers,
        'outcomes': reports[nodeid]} for nodeid, markers in sorted(marked_items.items())]}, indent=2)+'\n')
