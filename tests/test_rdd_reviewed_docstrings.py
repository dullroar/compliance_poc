"""Finite syntax proof: these literals are docstrings, not a truth claim.

The manifest is a fixed review selection, not a rule for future candidates.
Docstrings remain available to Python reflection and may describe policy.
"""
import ast
from collections import Counter, defaultdict
from pathlib import Path
import unittest

from scripts.check_rdd_coverage import digest

ROOT = Path(__file__).resolve().parents[1]

# Exact path, literal digest, and whole-file count at review.
DOCSTRINGS = (
    ('compliance_common/vmi_receipt.py', 'a17d53174961ae4a0c212dcff07889ddbd1a1617d470a10f8567c2698f027a7b', 1),
    ('compliance_common/vmi_receipt.py', 'e52cd4d0200ae19d666f75255846aa01734fd98909108fe88a7a8f37bc7f9e21', 1),
    ('compliance_mcp/atr/current.py', '03d0f04d883d83519b5bdf68639e57ce327d30375630e018a9515bca1812b980', 1),
    ('compliance_mcp/atr/current.py', 'bb1f3adf356c9acf99f6a90322b8b82c5c510f5c086f33c476f6708a5e5b58fe', 1),
    ('compliance_mcp/atr/qm_pricing.py', '4414306b454ea75152936648b22a866ad32cf78b45f0535bc6ed45cd038cf5e4', 1),
    ('compliance_mcp/atr/qm_pricing.py', 'e7884433f3d28331c4195ae0e4da571c0557251629c4732415d3499bf87a0ede', 1),
    ('compliance_mcp/atr/qm_pricing.py', 'fa9c03b786411fbd5539eb30db4731059bd8ca5a8fada3b7936d658437966f5e', 1),
    ('compliance_mcp/atr/rules.py', 'ab59746045e2388a9e5c6254b7b9ac7543a7b855bffb7ddbb2df00c46903eb7d', 1),
    ('compliance_mcp/auditor/native_reference.py', '732c3f51f524460f34f804c4675af839ff9f9d0360f1d4580de92b343e35a298', 1),
    ('compliance_mcp/auditor/native_reference.py', 'bc8f10f3388c727671b53b6647dbc9dbede87ef7fcd10687fe2b01e909959aa6', 1),
    ('compliance_mcp/brr/current_notice.py', '1c287d070fbd222e1c72d0d46ba5e7d0f9b454d814aab424b9a002ecb9caf195', 1),
    ('compliance_mcp/brr/current_notice.py', '243bcc11bea0d519e4cd72488f56ca289e7de54e953468fc67fadc4a5deac05e', 1),
    ('compliance_mcp/brr/current_notice.py', '87501cfbbfff296a0d957a8782927955e5ee13da8252f43cc991fef4a79e9e5f', 1),
    ('compliance_mcp/cev/current_successor.py', '52dd8733bdd2a451289474c30290bb351e4963ceeafc8f00f07ebfab2ddf5206', 1),
    ('compliance_mcp/cev/current_successor.py', 'beff3de5ab82fc938b5d017034b10f0650962e155eb0f9aeed6f1cf94a740f21', 1),
    ('compliance_mcp/ecoa/prompt_evidence.py', '29f5e656d8a7966f4070e50dc2928daf248572ff40e638e8b1c67f2e43bd9e4f', 1),
    ('compliance_mcp/ecoa/prompt_evidence.py', '5bc00a12bf43cab9ebd4fa75ba4771ddfceb4cb636518859758ece5bb4bac16f', 1),
    ('compliance_mcp/esign/current_transition.py', '4cea2f19410df2269835097b3d0a77f9ce2afa5c1d84aeb508a64ef6ab9c372e', 1),
    ('compliance_mcp/esign/current_transition.py', '737cf53de2c58d2b6c3395676bde0cbec1d7a1380f10a977e2d44ceeff65c2e8', 1),
    ('compliance_mcp/fcra/current_person_notice.py', 'a09610023ab0e5b36d1486b68e321cc3cd45628d21842d3b596899467241efc8', 1),
    ('compliance_mcp/fcra/current_person_notice.py', 'ee3960d3d5cbd8a31eae532aa3e203ed47a804e4ce0382369538fcfdfdb1d63d', 1),
    ('compliance_mcp/fzd/amounts.py', '215cdd1b6806bdf7dd7f7cd0c06fe035c28c0a9920de780b2e83f75008d35ca6', 1),
    ('compliance_mcp/fzd/amounts.py', 'd20a4048d1ab3b1f84ed772de405efffcebedc051c6c5c88f32a9a741b634cbc', 1),
    ('compliance_mcp/fzd/current_notice.py', '95372560078b758c95e9185f7452e4bb7f854b4722a70334f59d111a64cc5532', 1),
    ('compliance_mcp/fzd/current_notice.py', 'b059f2b84397a7b97afcae8d7f1573529b5b5bc09835be831a9eb1b1c54011cb', 1),
    ('compliance_mcp/hmda/current_evidence.py', '31dca7f4af95f2580f72be05fba59ccaeefd0b01a9b97d608a6f3fed936f3196', 1),
    ('compliance_mcp/hmda/current_evidence.py', '3ca9fa9e095942dab95331081ddb7558d3cb5d8a1fb7cc23fe596a66134ee8d8', 1),
    ('compliance_mcp/hmda/current_originator.py', '23b567f691f2a48be9464d5a558f012d816be086a0504110abeaab09f5388297', 1),
    ('compliance_mcp/hmda/current_originator.py', '9c41e9bf9e26355d8178835cbbb0dae96409edaa991eadb0ef70eed2d2cca8f5', 1),
    ('compliance_mcp/hpml/escrow_snapshot.py', '2f63e43e3505bcd55f3a036839f8aac490dedf1684c0b11e45d4637b8391fcc2', 1),
    ('compliance_mcp/hpml/escrow_snapshot.py', 'ed733aaf3f2f1caec76dbbe27b24f32ce1f8b4d8eaa8ddf809327c7c6714a66a', 1),
    ('compliance_mcp/llim/current.py', '11fc18f87c7d71ed06a5142d0f84a7eb1292036cc63a5e92aa911346d01a1905', 1),
    ('compliance_mcp/llim/current.py', '2be9189b14229d7f052dff35201a9218613c56f23c2965b82c5f6818d7dc4f1e', 1),
    ('compliance_mcp/llim/current.py', '8bb21bedfca640dab63b2335c6ca8d8aaefd880ee7a7a58e87ffa7062d04c74d', 1),
    ('compliance_mcp/llim/current_cli.py', 'a0bf4ad4688c66d834a5553abd03fd5bc7107ceb195d5a6925586a3a1da5150c', 1),
    ('compliance_mcp/llim/rules.py', 'f82a42ebc58059f59acbf59fcf12aac40fa6289904aae5f1e86be5255f46bcf0', 1),
    ('compliance_mcp/mla/current.py', '411d6de4dd46aa2b9405f4e31b32ce5d48f0f35941a4eb9df348f7dae98f82cf', 1),
    ('compliance_mcp/mla/current.py', '7ca46544d6ec6177359fba32d04bf6cf01888a023f83a242c1c254f26f394ae0', 1),
    ('compliance_mcp/mla/current.py', 'b06c9bfb4b0f164e072639415dd6c982d226c78e0f6d7b08922cb7059eb616ea', 1),
    ('compliance_mcp/mla/current_cli.py', '8b7170952ae683db410993c7647ccd48d5a5fb70826c16c0e5f1f759f4d4a906', 1),
    ('compliance_mcp/records/__init__.py', '29f7c961bbefda39bf7a6ba936ba5d2ddd6b905dc26472be8e1a4643e05fcca6', 1),
    ('compliance_mcp/records/current.py', '8df898b569317405ee6dea5b6bbd936bc28a74de7844d0b5d7e542c0a154515d', 1),
    ('compliance_mcp/records/current.py', 'bcbf0faa73c77c72dccf52140dd46956164bcefe1df0e890d3ca5b611ac5fdf7', 1),
    ('compliance_mcp/stock/__init__.py', 'e9a2d1b1cbb921cd77327164dcda91b17abba920bd0b11c4001113b94c1bc45a', 1),
    ('compliance_mcp/stock/current.py', 'a57f7adbbb489d215e3d7147b260e5c2cb480f6f8a72a004ad5e3af07324c044', 1),
    ('compliance_mcp/stock/current.py', 'e54e4b62cdda9e712530312dcfa828f65dea62fd485923995ada0fc28678e505', 1),
    ('compliance_mcp/stock/preissue.py', '42993a1b261d7e5c9487b819b54d9d433f04a3d8ea5540aec3b329cb67bc373d', 1),
    ('compliance_mcp/stock/preissue.py', '993b2f649dad5b45fa705015ceb2e0fc53188ec55af64b28588bb4df802ec538', 1),
    ('compliance_mcp/terr/current.py', '4bad8ce7926f3616e84b7904bf8aa29fab8d4f2d28dc67ac834945f2889f79d0', 1),
    ('compliance_mcp/terr/current.py', '65b9c9ac1de9ac933ed33128779c3ed6ce7ecb28efb33e286271be90187676eb', 1),
    ('compliance_mcp/timing/__init__.py', '0d01458ca0f0515066c22e736b547ab339e09722e20959408eeea2da5ebca4c2', 1),
    ('compliance_mcp/timing/current.py', 'cd47818ee41387f06fa1a15e4752082c2c24f48535b9798d76f35a094ed375d0', 1),
    ('compliance_mcp/timing/current.py', 'd3778022276e7ad94bb566fa2b270f92ded2774d8df0b13782fd92ca84810315', 1),
    ('compliance_mcp/trid/precise_calendar.py', '76159438ce07f21a67718b9ea358c35a3917ce77486fbb0af15d1a7f53b91ccc', 1),
    ('compliance_mcp/trid/precise_calendar.py', 'f1573d68bdc5bba8a87998667892b52280e9ab8e3dff344260daccb742ccd8b3', 1),
    ('compliance_mcp/trid/rules.py', '11ad7db8ac7d2e717e115f09cf14c03fbc030f20f0dfcca1563f5aa3cd2e4b84', 1),
    ('compliance_mcp/vmi/wire.py', '2e4265e1ba9601022802b94c626ce5bf9940f8ef351beef1f8936141857475c2', 1),
    ('compliance_mcp/vmi/wire.py', '423c096f94d6e35385e1fe0ce1099de590bbbf16062a783497430296d82e7d28', 1),
    ('compliance_mcp/vmi/wire.py', '6d8b52e0ff97e4ca9e683b2d67fefb81baa10e8532e818f2650372d9e9c42337', 1),
    ('compliance_mcp/ybs/current_attestation.py', '3214d5278266bf1bfc7057fdf49bd511c339ffe517bd2f20fc6f33f9d2e7fa42', 1),
    ('compliance_mcp/ybs/current_attestation.py', 'ae5cbfcec726de470b53438dab3c47c5636e5d4b7b94cbd95707fda0c05cde34', 1),
    ('compliance_mcp/ybs/current_attestation.py', 'f8c5d9b3e696aeebdaabba6a6f7d170e072e487f6657a3a86b0ef7f6426805b8', 1),
    ('compliance_mcp/ybs/wire.py', 'a26c95a6745fac6c48fa0b12a00f6bd605b2a0aadffac23a75bb6458a0c79215', 1),
)


class ReviewedDocstrings(unittest.TestCase):
    def test_only_docstring_positions_and_exact_counts(self):
        self.assertEqual(len(DOCSTRINGS), 63)
        self.assertEqual(len({(path, value) for path, value, _ in DOCSTRINGS}), 63)
        by_path = defaultdict(list)
        for path, value, count in DOCSTRINGS:
            by_path[path].append((value, count))
        for path, entries in by_path.items():
            tree = ast.parse((ROOT / path).read_text(encoding="utf-8"), filename=path)
            all_literals = Counter(digest(n.value) for n in ast.walk(tree) if isinstance(n, ast.Constant))
            docstrings = Counter()
            for node in ast.walk(tree):
                if not isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                    continue
                if not node.body or not isinstance(node.body[0], ast.Expr):
                    continue
                value = node.body[0].value
                if isinstance(value, ast.Constant) and isinstance(value.value, str):
                    docstrings[digest(value.value)] += 1
            for value, count in entries:
                with self.subTest(path=path, digest=value):
                    self.assertEqual(docstrings[value], count)
                    self.assertEqual(all_literals[value], count)
