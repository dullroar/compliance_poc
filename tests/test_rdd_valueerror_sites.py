"""Exact diagnostic ValueError messages, not the guarded policy itself."""
import ast
from collections import Counter
from pathlib import Path
import unittest
from compliance_common import suite_data
from compliance_mcp import march_diagnostic
from scripts.check_rdd_coverage import digest
import test_rdd_hpml_county_reader
import test_march_auditor_wire

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = {
    ('compliance_mcp/ecoa/prompt_policy.py', '097f6dfef7795962d804084947cd550525eb03a261c2152bff30e31c690dd904'): 1,
    ('compliance_mcp/ecoa/prompt_policy.py', '0d1855c47834aeff8caa9eaa58bf76b3c0de1f377d0a9295979206fc176a2af7'): 1,

    ('compliance_common/suite_data.py', '106045d6870fbe7afad67c6d0fd88261de56d094b79a1496d6459dbc3005cc3a'): 1,
    ('compliance_common/suite_data.py', '2c682683279ec1acd3cbf9271b8aa9b781d64469754cc6dc068ee44db0a7f00d'): 1,
    ('compliance_common/suite_data.py', '5f13de0a75f6d36d8fb643049595bc9c4b537334bf695db6b274b325de2c1b52'): 1,
    ('compliance_common/suite_data.py', '69bfbba5f86715a14ada5fe8726219cf019a74aa1b1501087e4e868668336a49'): 1,
    ('compliance_common/suite_data.py', '6cc77b510190524766d18ea39f3283bb7b1d9f4d9f33cf746d9f227b6983e97b'): 1,
    ('compliance_common/suite_data.py', '70c846f30d6b252c8511ca89ac00e333ce368723a611aa2292f024d4d5e101c8'): 1,
    ('compliance_common/suite_data.py', '9c4fd211e96c7b23e2fd50dc5de67d39d8cce596f0673b37481be2c1a62fdd7c'): 1,
    ('compliance_common/suite_data.py', 'e5f83af738f2e0ee1a64e5013d254d6d13924c860ea744c1b95ddd75a0c2e2f3'): 1,
    ('compliance_common/suite_data.py', 'e95e3b2332a96b333d52429c02ee30d2457e44b2b9c0615343467b907e9af347'): 1,
    ('compliance_mcp/auditor/march_wire.py', '3979371e286ecc74ffcafefa5822dba35911ca63fe7c86f2c990e9d4f5d7fbed'): 1,
    ('compliance_mcp/auditor/march_wire.py', '53a63b00f5469022468416b63a04df5dd9206dbf387e567559a5ba0b4729d8b5'): 1,
    ('compliance_mcp/auditor/march_wire.py', '53eeacd9e61ba628073c194cf8730059ffe5c5ec900c4d9994dc40e169decdc3'): 1,
    ('compliance_mcp/auditor/march_wire.py', '77f0ccb1771efd63a87615fe39fda34a67a2e7c1ae4b12e8266dae5db4773bbc'): 1,
    ('compliance_mcp/auditor/march_wire.py', 'e17e5fe85de8e40da8ae0ef1e7afaf5fcf34fdbe4456d6e022f0d0db13c54ea9'): 1,
    ('compliance_mcp/auditor/march_wire.py', 'fceac6a3d20d591dccd9dd09e9e98ab62c280e1a30b0eda05af0a37950d95c5a'): 1,
    ('compliance_mcp/hpml/current.py', '00ca9ee46d522dc7562edbb57568c9c9ca2304ac6bb464c095fc11dcca23314b'): 1,
    ('compliance_mcp/hpml/current.py', '017d4116c054c8272179939840bfb55c0462f44776f37a8776059ef41f5cf78d'): 1,
    ('compliance_mcp/hpml/current.py', '093d180945a3681618d71d13381fc35f4a80a52dc172155ffccb5bc9605bc0bd'): 1,
    ('compliance_mcp/hpml/current.py', '14df7d2f1f464d1b8b0a6459d983786ace0461b9cbc08f17542ca0ea9205934d'): 1,
    ('compliance_mcp/hpml/current.py', '16503db711e1da2e3b2eeb1baa45b649a4aef122678b364467108ad6ae0c29e8'): 1,
    ('compliance_mcp/hpml/current.py', '2576245cf51b6a784b6fc0d5b12121b1056d32f05389280c7d222d002cfaae62'): 1,
    ('compliance_mcp/hpml/current.py', '4438b74b40a8e655af6c3b1bef4d73953631484151cf8fdf7e5d1dc7576a04d4'): 1,
    ('compliance_mcp/hpml/current.py', '534f9a2593034c4bf82bd40193bc1beb03ba2cda6b8b81825d56f3a6a3af5a66'): 1,
    ('compliance_mcp/hpml/current.py', '8ceebb21eae31f126a291188817b418d8a027f42d935773eb4c2d98541ca32a3'): 1,
    ('compliance_mcp/hpml/current.py', 'a10df2e677f96061770bf0135534d14e39e89a2ae3a8bc4cb994225c2467c956'): 1,
    ('compliance_mcp/hpml/current.py', 'c180f0baa35d453950a759516b75a553a529675edde1619f2ea414e8a0488281'): 1,
    ('compliance_mcp/hpml/current.py', 'd14fb2e8744607dc283d266d4343b3761e3e19c814f3b7bc7e129815d4538c7d'): 1,
    ('compliance_mcp/march_diagnostic.py', '43cb7be586033cc1b6f3da644357ee0b30f32b2cfd96c02e0fd1ff8e63d9db84'): 1,
    ('compliance_mcp/march_diagnostic.py', '4c5139d54e9004c08f3ae8f3d4f318728d2608c94c419fe7d721a4056cef5105'): 1,
    ('compliance_mcp/march_diagnostic.py', '5d545e333a6cb082e6353d0bdec52d2e8bc8581c53f91dcb66a8ced80bf3cae9'): 2,
    ('compliance_mcp/march_diagnostic.py', '67202d857913949273a14413a9c82e55e3a1ba2edc4b388299a87eb0246a8000'): 1,
    ('compliance_mcp/march_diagnostic.py', '86cd0aa207a596f567598cb086bb7966e7d13f09d8ad50bcfa71ba39e4047b1f'): 1,
    ('compliance_mcp/march_diagnostic.py', 'a7fa4827d1925719341778689aec7afbd3a6e1e0ad1e5e8dff4e14e408e682ef'): 1,
    ('compliance_mcp/march_diagnostic.py', 'd5adaf92d4180fe098c6b94a60fc944eebd9291035745e17a0b3d66848fe206b'): 1,
    ('compliance_mcp/march_diagnostic.py', 'e8352ae6aca1b7d39b9194597166b1c4f0e50bc12b3c4dba9b68949d9b3d2d79'): 1,
    ('compliance_mcp/march_diagnostic.py', 'f6ce03c5adcd2e7fcdf5727d9efae78a5db9a4702d0bd5836c3915213b99c86a'): 1,
}

def verify(text, expected):
    tree = ast.parse(text)
    all_values = Counter(digest(n.value) for n in ast.walk(tree) if isinstance(n, ast.Constant))
    errors = Counter()
    for n in ast.walk(tree):
        if (isinstance(n, ast.Raise) and isinstance(n.exc, ast.Call) and isinstance(n.exc.func, ast.Name)
                and n.exc.func.id == "ValueError" and len(n.exc.args) == 1 and not n.exc.keywords
                and isinstance(n.exc.args[0], ast.Constant) and isinstance(n.exc.args[0].value, str)):
            errors[digest(n.exc.args[0].value)] += 1
    for identity, count in expected.items():
        if all_values[identity] != count or errors[identity] != count:
            raise ValueError("changed, missing or non-diagnostic use: " + identity)

class ValueErrorMessageSites(unittest.TestCase):
    def test_exact_error_message_sites(self):
        for path in sorted({p for p, _ in EXPECTED}):
            with self.subTest(path=path):
                verify((ROOT / path).read_text(), {h: count for (p, h), count in EXPECTED.items() if p == path})

    def test_moved_changed_and_missing_message_fail(self):
        identity = digest("rejected")
        verify('raise ValueError("rejected")\n', {identity: 1})
        for source in ('return "rejected"\n', 'raise ValueError("changed")\n', ""):
            with self.subTest(source=source), self.assertRaises(ValueError):
                verify(source, {identity: 1})

    def test_actual_release_and_scenario_rejections(self):
        self.assertEqual(suite_data._json(b"{}\n"), {})
        for raw in (b'{"a":1,"a":1}', b""):
            with self.subTest(raw=raw), self.assertRaises(ValueError): suite_data._json(raw)
        values = {key: {"value": value} for (key, _), value in zip(march_diagnostic._KEYS, ("180", "30", "15"))}
        scenario = {"status": "synthetic_assumption", "values": values}
        self.assertEqual(march_diagnostic.evaluate(scenario, review_date="2027-03-15")["status"], "synthetic_assumption")
        with self.assertRaisesRegex(ValueError, "outside synthetic scenario"):
            march_diagnostic.evaluate(scenario, review_date="2027-04-01")
        with self.assertRaisesRegex(ValueError, "pins are required"):
            march_diagnostic.load_scenario(".", expected_revision="", expected_lock_sha256="")

    def test_county_reader_and_auditor_binding(self):
        county = test_rdd_hpml_county_reader.HpmlCountyReader()
        county.setUpClass()
        county.test_released_years_and_changed_source_pointer()
        county.test_missing_ambiguous_invalid_and_tampered_sources()
        auditor = test_march_auditor_wire.MarchAuditorWireTests()
        auditor.setUpClass()
        auditor.test_native_auditor_reports_missing_without_exposing_cases()
        auditor.test_stage_date_and_dispatch_binding()

    def test_d01_source_positive_changed_and_missing(self):
        import test_ecoa_prompt_policy
        fixture = test_ecoa_prompt_policy.PromptPolicyTests()
        fixture.test_released_15_30_and_same_day_boundaries()
        fixture.test_source_projection_mismatch_is_rejected()
        fixture.test_missing_source_setting_is_rejected()
