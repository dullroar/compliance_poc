"""Every exact forbidden native field is checked by the privacy walker."""
import ast
from collections import Counter
from pathlib import Path
import unittest
from compliance_common import review_wire
from scripts.check_rdd_coverage import digest

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = {
    '0587e12c9125bd7d37d2b0b36077605727f3d101c787f965ca1073433a71165e': 1,
    '18f0bad40f8bbb6098293867282169f2dabac33bc68317244f2d32604cfaccf2': 1,
    '1a14caec1b22cfccdce1bfae7af39bdf87ed4fe2f0340676d9432e6fb8e81d76': 1,
    '566b96b8a816b7c81d177eb5bd65aa6425d5dd01037de3effef01e6fa6ee1246': 1,
    '651425fcf7f298484923e6bc905229b083d52d4d3d6f677f693689ca3b6808a6': 1,
    '662ca000782ef64364425e8cbb5c8d5248cc44cc5c9c1ebfe3fae5fbbc522659': 1,
    '6ffe58b85cad95f1e86f1afebc4ffba738ef6c5520811cb5f393f6c0234ffcb0': 1,
    '706b525dcc596149d8b70bea79c84b03339ffb7246e93f69f6fb369f01f3e752': 1,
    '86a431bb16ad4fc733f6a10364bdc60497b32ce829109d65a18aed9cc8cf1b54': 1,
    'a2883e3744bce5f6e5da05fb2ac7600586ea31c1d4a8e38c5bd4388b3679e825': 1,
    'a296aca153ca91e1d3bfb0c8170451fdb60500117510670f4bf8fcb822dc7de0': 1,
    'a8a24d50305706b431d0f927efd791b4f52f10fc9ce3ec40f1a11b4088b60c1a': 1,
    'a8aefc374937a4d288f3337ad85ab61a6fbf2ed5a4264d73f72922a37cd9bd8e': 1,
    'd31cc9c1b51fe6eb120c91f3393778fb36e4ee2e04ea4c3ff41d3027a32d720f': 1,
    'd5511d58ae89a5136544686b7e471128789e3309c2ec9b520c217067f6abb75d': 1,
    'd55b99efba68c4d57a901b891ddbaa9d1d8ad6c52dd62390b00204efc3170441': 1,
    'ef05a2a9bf1ce4a5ad815d3fb5eeffccbfae40fa9ae69e38dfc38a107e5153e3': 1,
    'ef8286f8bb245c736222f4a97fdf5f0af65e354b9e60de00b5860d2f4302241d': 1,
    'f58ccf08e74ff87e0a1e16cbdd9177f95d4a5e09082d3926d5b51913dbe10481': 1,
}

def verify_sites(source):
    tree = ast.parse(source)
    literals = Counter(digest(n.value) for n in ast.walk(tree) if isinstance(n, ast.Constant))
    selected = Counter()
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "FORBIDDEN" for t in node.targets):
            selected.update(digest(n.value) for n in ast.walk(node.value) if isinstance(n, ast.Constant))
    for identity, count in EXPECTED.items():
        if literals[identity] != count or selected[identity] != count:
            raise ValueError("forbidden key changed, missing or reused: " + identity)

class ForbiddenFieldCandidates(unittest.TestCase):
    def test_exact_field_literals_and_changed_source(self):
        source = (ROOT / "compliance_common/review_wire.py").read_text()
        verify_sites(source)
        tree = ast.parse(source)
        node = next(n for n in ast.walk(tree) if isinstance(n, ast.Constant) and digest(n.value) in EXPECTED)
        literal = ast.get_source_segment(source, node)
        with self.assertRaisesRegex(ValueError, "forbidden key"):
            verify_sites(source.replace(literal, "'changed'", 1))
        with self.assertRaisesRegex(ValueError, "forbidden key"):
            verify_sites(source + "\nextra = " + literal + "\n")

    def test_each_restricted_field_is_blocked_at_all_depths(self):
        self.assertEqual({digest(x) for x in review_wire.FORBIDDEN}, set(EXPECTED))
        review_wire._case_privacy({}, {"properties": {}})
        review_wire._case_privacy({"safe": 1}, {"properties": {"safe": {"type": "integer"}}})
        for key in review_wire.FORBIDDEN:
            for actual in (key, key.upper()):
                schema = {"properties": {actual: {"type": "integer"}}}
                with self.subTest(key=actual), self.assertRaisesRegex(review_wire.ContractError, "restricted native field"):
                    review_wire._case_privacy({actual: 1}, schema)
                nested = {"properties": {"safe": {"properties": {actual: {"type": "integer"}}}}}
                with self.subTest(nested=actual), self.assertRaisesRegex(review_wire.ContractError, "restricted native field"):
                    review_wire._case_privacy({"safe": {actual: 1}}, nested)
