"""Exact optional HPML receipt literals and reviewed source contexts."""
import ast
from collections import Counter
from pathlib import Path
import unittest

from scripts.check_rdd_coverage import digest
from scripts.rdd_candidate_context import locate

SOURCE = "compliance_common/hpml_limit_receipt.py"
EXPECTED = {
    '047817f9220ce52cebd8094f14e4603d20129c6f371695d14c9f0af7443c3736': 1,  # 'supplement'
    '100eaff0266afce36063b27b00f6e7c35846082eb6252db7c3e14b6859caf2b8': 1,  # 'consumer'
    '2f47236bd8574e2cb0375fcb1d1f72496986c2190e8cb0f4224f6fd57032affc': 1,  # 'applicable_conforming_limit'
    '30a0924a3360be687d1df9fcbbfdff62c01bc0fd14036ab9076cf7f451568666': 1,  # 'none'
    '340ef71506d76dfa1f6302a72ca124701a4d6d9970dd87664d844ed436b1afe9': 1,  # '/supplement/property_county_fips'
    '39341c3f439bd0603288ef17e0ea3d134163688598984aa9faebd36e7c2de7fd': 1,  # '/applicable_conforming_limit'
    '4b227777d4dd1fc61c6f884f48641d02b4d121d3fd328cb08b5531fcacdabf8a': 1,  # 4
    '4d84a86abcda345f70e447898f5c4f18df6fba4ba604d0d9c24dfff5aa38c2cc': 1,  # 'Check a single recorded location and amount for the optional HPML exchange.'
    '4e07408562bedb8b60ce05c1decfe3ad16b72230967de01f640b7e4729b49fce': 1,  # 3
    '5bf7f54ac120b6702a88b1e3170d584f5b14c1036d10a4f9117dd87411f9f157': 1,  # 'units'
    '64c2f3c71bd1fcadc967962f13a3e5e03ead24c400dbddb815d0235f5f2129d1': 1,  # 'domain'
    '6b86b273ff34fce19d6b804eff5a3f5747ada4eaa22f1d49c01e52ddb7875b4b': 2,  # 1
    '7016afe91be3abcb650161a4a62d29f46aaa685a1f3849bf13240d08847b6076': 1,  # 'rate_set_date'
    '74234e98afe7498fb5daf1f36ac2d78acc339464f950703b8c019892f982b90b': 2,  # None
    '74d5a1586fe71a18856276e2897024e796fdeb74cce2e41a804e01d705df6aee': 1,  # 'effective_at'
    '7f706b70f55e37700b44d8ce5b61f62deca2952088b4fdacdb1d3199be6737e7': 1,  # 'Bind the native unit count and limit to the dated location receipt.'
    '82bb059ec10744f31e0406b8ef7a7a0f3c30c9b18435120fa859b2c0b9627888': 1,  # 'USD'
    '8d64c3b6aa8ded3b2d2a53fd4c9ab8e2d1c15defa41dd57edadb8d93caba0c9a': 1,  # 'meaning'
    '8f6e29cfb2f0df76f9f90f221edf3a7b4cfc6ba2e409bb0a78a2c031afd78580': 1,  # 'event'
    '9d76d7ce216e9af85f0524864e3173a91f04c15bc3f3fec9ebed257105a7822a': 1,  # '/units'
    '9f811b14b43cb8db0517ff642ce7375ef8f64871455604b41fd8cebf859ecd47': 1,  # 'recorded_at'
    'b0dbe1192abb2686b5815f1286350e0426e5a9cc45f438cbd5d4fa9b1f0e9468': 1,  # 'hpml'
    'b33d34f485aa141880b4c886a9a627d38b7761c29d89ca9b1f954b01cf9a36fe': 1,  # 'source_ref'
    'b3f7c3f9c67686c6a2616ab36752cbc3b4602bc81ed261239f3635691ce31edc': 1,  # '/supplement/property_state_fips'
    'bf013612f82a8be098f4bdacd57a12dee834a189caef92732f90e3edb3713c84': 1,  # 'purpose'
    'cc3ec73cd71163b2b0ee5faeb2a908226ac15c35c7207d9a626e63ccc47f0ffa': 1,  # 'count'
    'cd9dae31be226111aec16afda620149850a8fba7701ac9a7e3286d59d1c5627c': 1,  # 'source_type'
    'd448c0e0f65da7948e3edb7805b5272b54f75f427c33333157324b626f5ca51f': 1,  # 'other'
    'd4735e3a265e16eee03f59718b9b5d03019c07d8b6c51f90da3a666eec13ab35': 1,  # 2
    'd88a7ce5a47d826a6fa4463c9423b177b0df662ca6a121997e591f944facd332': 1,  # 'record'
    'd99df5e0eaa52c6ebe468f5360ec04177634cf6346babd7cf608f376d4b39683': 2,  # 'field'
    'd9c369ee8df7ce77e7a1f223ddbed82570c2e784ccd77b1eca43d8751a0e6621': 1,  # 'Attach location from an entry already validated by the wire reader.'
    'dcd8f281121529a2936a20fdae644dfbbadbf2ff2f9fb80ada2e28c18c77e895': 1,  # 'rate_set'
    'de5f2cbf4c10a0d146f2a671aac363e8640fefc469ad42ac25364f19e4bc194f': 1,  # 'first'
    'e722f3d58817a1e34ab34be54c7686e33f52d506765b07c689fc62a07b8d4532': 1,  # 'lien_position'
    'ec696d7da30390a24ae14e4b8ababb549b1e9ba80f60a0cbfd53cb661ec0a99d': 1,  # 'source_version'
    'f5ed203d0a3d577629eb40b1223fe79f193591f7ae9bcee1af637fdcf2457444': 1,  # 'unit'
    'f6d624dce5abcc17a371d79764fbff350ca60990c7be3890b60ad5ce2f08ca1c': 1,  # 'subject_ref'
    'fcbcf165908dd18a9e49f7ff27810176db8e9f63b4352213741664245224f8aa': 3,  # False
}

class HPMLCountyLiteralCandidates(unittest.TestCase):
    def test_exact_literal_counts_and_source_contexts(self):
        root = Path(__file__).resolve().parents[1]
        text = (root / SOURCE).read_text()
        tree = ast.parse(text)
        actual = Counter(digest(node.value) for node in ast.walk(tree) if isinstance(node, ast.Constant))
        self.assertEqual({key: actual[key] for key in EXPECTED}, EXPECTED)
        self.assertEqual(len(locate(SOURCE, text, EXPECTED, "python_literal")), len(EXPECTED))

    def test_changed_missing_and_duplicated_supplement_literal(self):
        root = Path(__file__).resolve().parents[1]
        text = (root / SOURCE).read_text()
        ident = digest("supplement")
        for mutated in (text.replace('"supplement"', '"different"'), text + "\nx = "+repr("supplement")+"\n"):
            tree = ast.parse(mutated)
            actual = Counter(digest(node.value) for node in ast.walk(tree) if isinstance(node, ast.Constant))
            self.assertNotEqual(actual[ident], EXPECTED[ident])

    def test_receipt_values_bind_one_source_with_unit_boundaries(self):
        from datetime import datetime
        from zoneinfo import ZoneInfo
        from compliance_common.hpml_limit_receipt import COUNTY_FIELDS, extend_native_case, matches_limit_receipts

        zone = ZoneInfo("America/Chicago")
        parse = lambda value: datetime.fromisoformat(value.replace("Z", "+00:00"))
        units = {**dict.fromkeys(COUNTY_FIELDS, "none"), "/units": "count", "/applicable_conforming_limit": "USD"}
        rows = [{"domain": "hpml", "field": field, "source_type": "record", "event": "rate_set",
                 "meaning": "other", "unit": unit, "purpose": "consumer", "subject_ref": "ref-property",
                 "source_ref": "ref-source", "source_version": "ref-version",
                 "effective_at": "2027-03-01T14:00:00Z", "recorded_at": "2027-03-02T18:00:00Z"}
                for field, unit in units.items()]
        case = {"lien_position": "first", "units": 1, "applicable_conforming_limit": 885500,
                "rate_set_date": "2027-03-01"}
        def matched(value, evidence):
            return matches_limit_receipts(value, evidence, zone, parse("2027-03-03T18:00:00Z"), parse)
        for count in (1, 2, 3, 4):
            self.assertTrue(matched({**case, "units": count}, rows))
        for count in (0, 5, None):
            self.assertFalse(matched({**case, "units": count}, rows))
        self.assertFalse(matched(case, rows[:-1]))
        self.assertFalse(matched({**case, "lien_position": "subordinate"}, rows))
        for index, name, value in ((0, "domain", "trid"), (0, "source_ref", "ref-other"),
                                   (0, "source_version", "ref-other"), (0, "subject_ref", "ref-other"),
                                   (0, "purpose", "business"), (0, "event", "other"),
                                   (0, "recorded_at", "2027-03-04T18:00:00Z")):
            changed = [dict(row) for row in rows]
            changed[index][name] = value
            with self.subTest(field=name):
                self.assertFalse(matched(case, changed))
        self.assertIs(extend_native_case(case, {}), case)
        location = {"property_state_fips": "08", "property_county_fips": "013"}
        self.assertEqual(extend_native_case(case, {"supplement": location}), {**case, **location})
