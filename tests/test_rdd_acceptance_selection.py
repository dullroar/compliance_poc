"""Project collection selects only exact catalog marker and file pairs."""
import json
from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest
from unittest.mock import patch
from scripts import rdd_acceptance_pytest_plugin as plugin


class Item:
    def __init__(self, nodeid, markers):
        self.nodeid, self.markers = nodeid, markers

    def iter_markers(self, name):
        return [SimpleNamespace(args=self.markers)] if name == 'spec' else []


class AcceptanceSelectionTests(unittest.TestCase):
    def test_marker_and_path_must_both_match(self):
        with tempfile.TemporaryDirectory() as temp:
            selection = Path(temp) / 'selection.json'
            selection.write_text(json.dumps({'AT-01': ['tests/a.py']}))
            selected = Item('tests/a.py::test_match', ['AT-01'])
            wrong_path = Item('tests/b.py::test_mismatch', ['AT-01'])
            wrong_marker = Item('tests/a.py::test_other', ['AT-02'])
            missing = Item('tests/a.py::test_missing', [])
            items = [selected, wrong_path, wrong_marker, missing]
            deselected = []
            hook = SimpleNamespace(pytest_deselected=lambda items: deselected.extend(items))
            plugin.marked_items.clear()
            with patch.dict('os.environ', {'RDD_ACCEPTANCE_SELECTION': str(selection)}):
                plugin.pytest_collection_modifyitems(None, SimpleNamespace(hook=hook), items)
            self.assertEqual(items, [selected])
            self.assertEqual(deselected, [wrong_path, wrong_marker, missing])
            self.assertEqual(plugin.marked_items, {selected.nodeid: ['AT-01']})
