"""Prove reviewed literals occur exclusively as non-executable docstrings."""
import ast
from collections import Counter
from pathlib import Path
import unittest
from scripts.check_rdd_coverage import digest

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = {
    ('compliance_mcp/ecoa/prompt_policy.py', '54e15aab1521189f5b05ca4b1537386db8487b2127075dd44766ad061fd381b7'): 1,
    ('compliance_mcp/ecoa/prompt_policy.py', 'e7769417a7226ae218fb38a3f6871e3012f5c6e26ab739d09d2dff5ef5948c17'): 1,
    ('compliance_mcp/ecoa/prompt_policy.py', 'e7d1e624207fad5826d9c0a40ab912c3674bef80298c2913e498796d38730552'): 1,

    ('compliance_common/review_views.py', '454bfadaeb84fb36f2ab6e6fb9836ab4d0c7c45b89644edad67edfc38df3ce2e'): 1,
    ('compliance_common/review_views.py', '909729fc236e28c1c47247733f190426b1c993d4ed3f19066eaaabbd4045de35'): 1,
    ('compliance_mcp/ecoa/current.py', '971d6f5e9ebe8e50fc9651f7c1e0b3a7134bae1650779e8bd56995c69a0940c0'): 1,
    ('compliance_mcp/ecoa/current.py', 'f7a17ca47a385dc1aad3cd536352bdb11bea110ec243f509b98d86b3e5bf1ba7'): 1,
    ('compliance_mcp/ecoa/current_cli.py', 'c061707906f8dab47f82f628a0be1dc3444cab94e299760ebdf288418e0bddfe'): 1,
    ('compliance_mcp/ecoa/rules.py', '4ea863ef190d7454ed324e4d62b57a9605157425ba956b7fb9350317f7f2a860'): 1,

    ('compliance_common/review.py', '11991f84af9f8ae7520551a81ce9f3b6c3d303da54c73b314f233851b0cfcf7e'): 1,
    ('compliance_common/review.py', '36672ce7b207e69e42f3f228e930427966a22df7e33008b7748996ab1a9536c8'): 1,
    ('compliance_common/review.py', '49ccd4cdb896686eacd829b47fe3b6487cee97283587fe3bcb365776310c800a'): 1,
    ('compliance_common/review.py', 'a55f6e382b1642931955c5a5ebcfaaf57203b0ef5e795949c1f504fc93fe9b27'): 1,
    ('compliance_common/review_views.py', 'd4f67a27bd02395f0af3bd3cfea6ada21eccdf93a425fb4f796689da96bc760b'): 1,
    ('compliance_common/review_views.py', 'eadc62c89f2e0b829395a6e120008968bcb05c58630db951513eca1bc316e8e0'): 1,
    ('compliance_common/review_views.py', 'efa73c120bb6206b1d12fa7c05b9f6bf6532d21325fd60689037f7b59bbf9380'): 1,
    ('compliance_common/review_views.py', 'f40d69f7a8633768e69b291e4a97d7cf4255ac5020778f64fad2fdef14238300'): 1,
    ('compliance_common/review_wire.py', '0567f42acede9f8be5454bdc1118e4df67194527929843bbe34fdab4024a4596'): 1,
    ('compliance_common/review_wire.py', '0b2739f38cf13c4f9cf4b6d10d4bc6f355cd5d17262d07e79a5ab4f990acbff0'): 1,
    ('compliance_common/review_wire.py', '0bb24497f492a79f88cf52282ac814142030e8648852ffdc5a9c4b6dba22784c'): 1,
    ('compliance_common/review_wire.py', '149f34a319bf98492cfe55c32cbe8e088caf7a033be066dfecb4bd98db7b91e2'): 1,
    ('compliance_common/review_wire.py', '1b4138b5d99b1da60b9a9148c25651ebda754d11e3f950ecd5d29d1d1e56c2f2'): 1,
    ('compliance_common/review_wire.py', '429ec7cc3114570aa03c619ccb4f1788c2038be1449799d8c3acf781eb79aa06'): 1,
    ('compliance_common/review_wire.py', '542ecd761074ce47266db5dffc4c826dc1820b48e4110133f2220d80235dd5e3'): 1,
    ('compliance_common/review_wire.py', '73d8ed3d88a2d7719bf1418a3855d03b817b093f33e9c53b46eab2da21a3835c'): 1,
    ('compliance_common/review_wire.py', '99841f7a525f46192d5341d591a5c4536555508bf215918729bc720bdc2956bd'): 1,
    ('compliance_common/review_wire.py', 'aef34fa5c5c900b6b469b91f9e7a811784ff868e24c3dd3a59a322e248162c68'): 1,
    ('compliance_common/review_wire.py', 'bc7a50a8bae3ee82eee26f91e08b0504119a7d7a8acb45628b11a54a93ba0378'): 1,
    ('compliance_common/review_wire.py', 'cb630ee3842f4a786c6ef98a5860c5196518a8c6a9cd671a57c614b478def7b0'): 1,
    ('compliance_common/review_wire.py', 'dbfdce5d52f9dee467a4a40fa4549bc7b0fcdbaa8392a8c7296714faf9dcf4f2'): 1,
    ('compliance_common/review_wire.py', 'e53603841425a1965e11af9b2e36e4c756acae570a708da8ec9a54b15fdae4f5'): 1,
    ('compliance_common/suite_data.py', '0695cbdbec86ea413668c2a0cc0eea00eecdc882933996adb9c10d6841086d32'): 1,
    ('compliance_mcp/auditor/march_wire.py', '47a89860e9534647b591fd1209a184e17207f8b7e0a7a4964e45bbf09678e418'): 1,
    ('compliance_mcp/auditor/march_wire.py', 'f6852f7617bf7c4434d87c0da67622f6d82cbb97bd55333050d9f877187cded5'): 1,
    ('compliance_mcp/auditor/review_policy.py', '636fc90278809ac0e570d74099c6be9f9cc47bb68dd5d465eee89e9d96b2d99b'): 1,
    ('compliance_mcp/auditor/rules.py', '9bfb76bdb3d224ac4b4e614611c0df7167612c591e0921c6c61ef060ca589abf'): 1,
    ('compliance_mcp/auditor/rules.py', 'be27ece0508cfb99c7d491b7293616f1f822fdf8c88a7993d02be889dde1016c'): 1,
    ('compliance_mcp/hpml/current.py', '063da5139499b46393cae98dbff77d2c1b796043e452c2b18d4dca1491ff4d8c'): 1,
    ('compliance_mcp/hpml/current.py', '0a106c0d9f2363025c41912d5651c20a5a2f8475909899ea63616ff9134f5c76'): 1,
    ('compliance_mcp/hpml/current.py', '9c91cddc69eddf6b93f8c4f41e4fe063aa65d590a182dafa25c2ef8b172fdec0'): 1,
    ('compliance_mcp/hpml/current.py', 'de9432f98ad967fac8e880162be09639c6791e6549b7c2bfa7b554dfef9f0139'): 1,
    ('compliance_mcp/hpml/current.py', 'e42c546b52d30dfca0ad133acaaac91dfbe514cbcae38d5c4706dfff66dbe0f5'): 1,
    ('compliance_mcp/hpml/rules.py', '81ab61f336864a17c7b9684428f0f32323696b471755cd25e68bb9fd33f4007d'): 1,
    ('compliance_mcp/hpml/rules.py', '8ecc0d53faa57c75e4fa1656ef6f31eadfd9b1ba5a4a76dedc3ae239453d881f'): 1,
    ('compliance_mcp/hpml/rules.py', 'e42d603d77d8ddcae5ad1af45b12481d969fd10591d7e0d34bd5e65a90ecfe52'): 1,
    ('compliance_mcp/march_diagnostic.py', '28766ebe4aa3291316060a91fcc92a337bac1a62dd168fad45e37648ba5f8037'): 1,
    ('compliance_mcp/march_diagnostic.py', '3c71b6a09d3c94fc7072a37ec7dff543d98193526cb2c736208c62ac478403e3'): 1,
    ('compliance_mcp/march_diagnostic.py', '8038dc71783336ebf7f2f4575ef0a4f8c54bbd60fea2a5e20a8c0e138cd03851'): 1,
    ('compliance_mcp/ybs/current.py', '18c81d9b2f9853da95c1789f626dedfaa45b62303853c2d765521b7a3bfb10e8'): 1,
    ('compliance_mcp/ybs/current.py', '2902773f722f1b4bd34f1d11e1f465ecbaf4d04c4d160ec8d131bbc093bc4f69'): 1,
    ('compliance_mcp/ybs/wire.py', '7e32988fe201a8549ee5c3ca0b81de758841aee8c97760c2340a95df2090995a'): 1,
    ('compliance_mcp/ybs/wire.py', 'd0f2a3fd22c01f0556350bfb4a7218a7d29b3a2031d39852910186220ca4b4b6'): 1,
    ('orchestrator/los_review.py', '529d2d9c335bc0ed0fc7630d375317b7498bf7a394968d0af5df86fdd544cf89'): 1,
}

def counts(text):
    tree = ast.parse(text)
    literals = Counter(digest(n.value) for n in ast.walk(tree) if isinstance(n, ast.Constant))
    docstrings = Counter()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.body:
            first = node.body[0]
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) and isinstance(first.value.value, str):
                docstrings[digest(first.value.value)] += 1
    return literals, docstrings

def verify(text, expected):
    literals, docstrings = counts(text)
    for identity, count in expected.items():
        if literals[identity] != count or docstrings[identity] != count:
            raise ValueError("missing, changed or executable literal: " + identity)

class ReviewedDocstringTests(unittest.TestCase):
    def test_exact_reviewed_literals(self):
        for path in sorted({path for path, _ in EXPECTED}):
            with self.subTest(path=path):
                verify((ROOT / path).read_text(), {h: count for (p, h), count in EXPECTED.items() if p == path})

    def test_changed_missing_and_executable_occurrences_fail(self):
        marker = digest("documentation")
        verify('"""documentation"""\n', {marker: 1})
        for text in ('"""changed"""\n', "", 'value = "documentation"\n'):
            with self.subTest(text=text), self.assertRaises(ValueError):
                verify(text, {marker: 1})
