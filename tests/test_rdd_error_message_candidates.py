"""Exact source evidence for error-constructor message literals."""
import ast
from collections import Counter
from pathlib import Path
import unittest
from compliance_common import review_wire
from scripts.check_rdd_coverage import digest

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = {
    ('compliance_common/review.py', '6413a3450b0bcab528a8d76abafaba79986d15412988b579927f05ecce30bf45'): 1,
    ('compliance_common/review.py', 'a903d8f5912ae81eb96f3dd4e47e99f09c5a7dc08c6103acb561899ec6b767ec'): 1,
    ('compliance_common/review.py', 'c8120179cb378abeb120bfee571ef9d6de4e7d7f8e3b6d4c83490e5fe44ebcd6'): 1,
    ('compliance_common/review.py', 'fb94c87b4a432fbc2f5892d57006b763a9c89b945fee6856c3f411a7282a4b1d'): 1,
    ('compliance_common/review_wire.py', '01169d7625099492ccaeae3fbd1b7d9999e4b0ab77ae72cdbd5fcfe07c08cb4f'): 1,
    ('compliance_common/review_wire.py', '0161c8f6743d4ee6905f6e2d0ad12ec7b4ec1437feedf4e8a9ab1fc4e2b58a55'): 2,
    ('compliance_common/review_wire.py', '04563ed348b7fe263f0e7c01231e7b7679929f04d6ae09456373d13837048f17'): 1,
    ('compliance_common/review_wire.py', '04e609e4f02801c2e5fe35bd4d0dc3d8e2b56d823bf786a27dd88689d0123081'): 1,
    ('compliance_common/review_wire.py', '075e30c9bff852d4054383560c7ed714fb46c1c876c58b0f670812e9e57c4983'): 1,
    ('compliance_common/review_wire.py', '0a141d364e94968d4b2b5e88ca3a208f26a05a028028ad20e87b0a5e8f62d4e1'): 1,
    ('compliance_common/review_wire.py', '0cb816fb8ef1849ac0a5a6964a8203042c7e3a8156eb578ee528423a3aecc074'): 1,
    ('compliance_common/review_wire.py', '103b2e21751769de080cd79f98534708e69e78585b83c7060bdb52826350946b'): 1,
    ('compliance_common/review_wire.py', '137afd91e7c987d86a883c2b568664e28c2ba00ccbbf2db2967effc3635d9045'): 1,
    ('compliance_common/review_wire.py', '14aceca36f3e96935318b8dd9acc9e98eb185c66bf1e485777193d24ee41cbc7'): 1,
    ('compliance_common/review_wire.py', '1a472b0ed8eba0d18253f9ef3df4c741ff9f218693f3b44147d57fffcab9ece8'): 1,
    ('compliance_common/review_wire.py', '1eed90b71155090d73820454397368ffa7275faf8460e44b53718cc3ccfc8142'): 1,
    ('compliance_common/review_wire.py', '2061dc6cbaaf4e5b38731f188e1cf6385e7cf94576cf3a64e0a89676966ee7fa'): 1,
    ('compliance_common/review_wire.py', '28cff992e0d4bf07f250cd76cb55079497f9b25ab2dff0fc7d78228b03d88c96'): 1,
    ('compliance_common/review_wire.py', '2f1b8eede9672b84dab538817a69959c04b63789a741b9883f184b05fbd94341'): 1,
    ('compliance_common/review_wire.py', '30dd8120b119d18cb5119354c05f4d3d0e576960c804e3d3f38324554a10e2ee'): 1,
    ('compliance_common/review_wire.py', '32f69464026ae03a37406bde470c5d6e16f1d92618f2d4f860c7e8f1ab96dca9'): 1,
    ('compliance_common/review_wire.py', '3463efcb4e72bac2bd2d819c68f393fa1106f7ed28c7cc2481bb048575dd2903'): 1,
    ('compliance_common/review_wire.py', '35f88d205e4e9993ac24a195a0d13539e54df9a31d2b8a67882a53e137615fb8'): 1,
    ('compliance_common/review_wire.py', '40f8377e1dd27a7269b27b1d7750c77853261516d6b76ec3092ece5a5c1568ae'): 1,
    ('compliance_common/review_wire.py', '443c960fc181992bcd341fe5d4f492c22ae34354262231cf2c22b6153bb3f54a'): 1,
    ('compliance_common/review_wire.py', '4acf93e4f881f28bfcfbe4884811118cde535b4116ea401dd28e0437541f73fd'): 1,
    ('compliance_common/review_wire.py', '4b13dabea9666f56f0243facc253d4a6371f8ee5a784e91bbd9d0b701c14b6ce'): 1,
    ('compliance_common/review_wire.py', '4ce6a70965c15cdf516e0de65326403f48bd16f8a136fe2dd66c714934337769'): 1,
    ('compliance_common/review_wire.py', '5054b553389da6822052e9cc05662564a71f4424dc31a68a2835090e8c3bf06d'): 1,
    ('compliance_common/review_wire.py', '58defe380dd4298b3bec434f788ec031667967d8045d7dd9a9102d2ffdae57c1'): 1,
    ('compliance_common/review_wire.py', '5965bd221b84e04392aa5c62da7f54624a3adc1ea68c6751787378c0ceb66e43'): 1,
    ('compliance_common/review_wire.py', '5995eba23985032457b78b22362a0260d3e13fa52dc6bfdc4858c6b268fbd016'): 1,
    ('compliance_common/review_wire.py', '5d9e434ff2e7151f708a79122d73fd5c543dee6d57693f478b2bc83e975ce4d1'): 1,
    ('compliance_common/review_wire.py', '5ee055c8e21e8ce8be14b6b767124d6ff5afadcbc8b6d96c72bdfb802a4f7ab0'): 1,
    ('compliance_common/review_wire.py', '5fa736726aab445beb30cc70a55d9c6e930e82e1e2e49d3063f8a95d5d19dc18'): 1,
    ('compliance_common/review_wire.py', '6012ead5c1e696167a45f73c94214e8d2ea4b59ae57ea58060b28c7a5b22ac66'): 1,
    ('compliance_common/review_wire.py', '615b6b81544542cc1a07b79b5e5a1161ab91b240379d5b9dbad671ee68dd0016'): 1,
    ('compliance_common/review_wire.py', '621f5d9d2aa0604057e338ef0fc7ce0c1dca16df11cbe92a60356c44940495c2'): 1,
    ('compliance_common/review_wire.py', '632993026429fbb3402f4afc461ff56182d945a360c83572bea905c131ff589e'): 1,
    ('compliance_common/review_wire.py', '67824d16e8e3f8a9d335784fbc65b0f391ea40383ea349487577cbc7b111f1d4'): 1,
    ('compliance_common/review_wire.py', '6b1eb469d7397514b2a57094bb450163995a3a0e703076e2548abff5b60d89ec'): 1,
    ('compliance_common/review_wire.py', '73ee83dae8dc9a4678987d374f9c3978a67f37d4ac550e3720c8171ec02f7461'): 1,
    ('compliance_common/review_wire.py', '740e75e9875e92928c2fd16712c5ee85e08112d64e3ffb46f4c0a07c67c9d869'): 1,
    ('compliance_common/review_wire.py', '74a0daa5a7ee35258351347219b7dd5a8a9bf29ba3961eb1b6261db344260620'): 1,
    ('compliance_common/review_wire.py', '74dc51f733eb34876f7a9e8ff2850313ce293c87ec146b038c15928cf7727852'): 1,
    ('compliance_common/review_wire.py', '7775f28c82ecf2cb0d03681de3810a9bcec8523c1284d9dc8c24c9950598c56a'): 1,
    ('compliance_common/review_wire.py', '77a54acc96c580ac1906f2802c819b9c68a4951f0cbe2a96cb6ae523403294d2'): 1,
    ('compliance_common/review_wire.py', '7a36bcc55f5af00a112c67409e79e16cd3bf88549dc343185a18c632c65e2e93'): 1,
    ('compliance_common/review_wire.py', '7b440bdfa44b5f5446994aa178998edf4a222fda94a43e1e7ef456ccf82b70bb'): 1,
    ('compliance_common/review_wire.py', '7b98b5670b3892fc5913cca908e9052504954487df09e73cfaa13050e873987b'): 1,
    ('compliance_common/review_wire.py', '7e59ee2ae5111317151981102e2c6665dcd86f344dda55653573f53095499756'): 1,
    ('compliance_common/review_wire.py', '7e8dca84338e1a34de33f44b99201c8af35899d40502fb89d63a03ade33d4625'): 1,
    ('compliance_common/review_wire.py', '7f96b2b68dac5b469dc3243fcef6df62d98e636b553ee534f19e258686ab5d72'): 1,
    ('compliance_common/review_wire.py', '801b2fbefb8585ca1651f042da28c36499d5acc9452ec3503ed2bcbb1e76001d'): 1,
    ('compliance_common/review_wire.py', '808594a966352edec44fda2e573dee7275c77faec831465a68ee713a13a45dd8'): 3,
    ('compliance_common/review_wire.py', '832bad931bb797dde6d11f3c589854e9b00b662a7b49381237ba33b552e06630'): 1,
    ('compliance_common/review_wire.py', '83365196398a576371b5e8a44f35361aec190304a24544146626dae7d8814523'): 1,
    ('compliance_common/review_wire.py', '83bba26dad04cd6e72177da57bb14d00f38615b3cc5033dadf15b87f82cb22ca'): 1,
    ('compliance_common/review_wire.py', '863e91f0e20397d523f9940cb39943586b6d9e37a70e4d51689ba22fcdce20e7'): 1,
    ('compliance_common/review_wire.py', '86fe08cf7498f89668b8b5a77ab3e9f89da1fb0349839ea6cee28f8c33d615f7'): 2,
    ('compliance_common/review_wire.py', '8ad52f0252f7f347e7f7dd29681f34a7295cc4219045b19677879063f25e8f16'): 1,
    ('compliance_common/review_wire.py', '8cff0cf8b8fe4571126bcaf44176cee4ffcd0cc6b3043d31c13901cca37e3767'): 1,
    ('compliance_common/review_wire.py', '8e0833703dba631f77aa052b663fc30d140b78cab6e35fba36f46911b95dca8d'): 1,
    ('compliance_common/review_wire.py', '90fcd1aa99b681a5f6130efeb2a4ea0130c6d57a471bfc47207f7c52245cccc5'): 1,
    ('compliance_common/review_wire.py', '9234ee7a0ee7d936170cd891e0ec292567f3a32ba0d173b3cfb63cfa597d9267'): 1,
    ('compliance_common/review_wire.py', '9457cd2459cb297663245bdaccd7a5efd851365608c8f82e9edf6eadc62fd3fe'): 1,
    ('compliance_common/review_wire.py', '948cf43b482ccdd2243b3c16bfc4803b7e5c47b9eb5dfc3fb0d06173a059db14'): 1,
    ('compliance_common/review_wire.py', '9b9fbadc057314194b00643c7cc989d3626264af1911313ada3aa93e04818ee0'): 1,
    ('compliance_common/review_wire.py', 'a19fce54dcb527a23a5d5297cd91a5bc1c282d0dfc0db8f5dbe30a97ffc24772'): 1,
    ('compliance_common/review_wire.py', 'af71903c2606405523d0cdffda74a97bbd2e63f7088aa9bd39530f13eccff139'): 1,
    ('compliance_common/review_wire.py', 'b08492f8ede0e0b599e67a3c80af8e075a3d1660178b6b74890ffa1a775086c7'): 1,
    ('compliance_common/review_wire.py', 'b18fe832f2730c7fd0659f97adb61102dd41f3b876cf01075fc46db9f1940252'): 1,
    ('compliance_common/review_wire.py', 'b4f6d2b114fe77b4576ab5f33ed2a484385ad590cce107710f3e23109364f8e7'): 1,
    ('compliance_common/review_wire.py', 'b59a5fc1a354f0bb7fd8ede7b1fb94f2786af3d215df94639c451beb47df3299'): 1,
    ('compliance_common/review_wire.py', 'b90c74e8fed0c05ccfa9c3b6c1bed0cb37d1a3a5432f220ff7972ecc32c7934c'): 2,
    ('compliance_common/review_wire.py', 'bbe9f79c665aced6eb1cbaa564e1b9de1ba9b21e31f4c45732f04e2f53daf40e'): 1,
    ('compliance_common/review_wire.py', 'c131acd770a2382249179d5cb934e1d03d8d0262d8768cacbef395f99ecc97ec'): 1,
    ('compliance_common/review_wire.py', 'c2d15320113e5368bfe0e911f3de46ef8f3e69e8961d13a43216bc9f1a322d60'): 1,
    ('compliance_common/review_wire.py', 'c6a3353aed7834c921b9d60517029de36e980e7bd85c01f6e32e2cb3c8379724'): 1,
    ('compliance_common/review_wire.py', 'ca1e4f3e4ae9c42e8b90aca8397290ffd897356f1f4fa9ce085e0424b38d0ffb'): 1,
    ('compliance_common/review_wire.py', 'ca91f4da8e9ce1abb369b76567b9555a98173053d5a39f00328ff5ad158da03d'): 1,
    ('compliance_common/review_wire.py', 'd00c1b5850ae641d83ae8ba49f5a3d87423a0c00be2798024c83440cf6a7aa5b'): 1,
    ('compliance_common/review_wire.py', 'd807be36496c6f70fc333e75f887e3da360bb33505e84e17c0a1aa82feaad0a3'): 1,
    ('compliance_common/review_wire.py', 'd9c2a22773a46fc406a59e19fa3d4920f33d57889da44b187bd701dfdff7e54f'): 1,
    ('compliance_common/review_wire.py', 'de471c7c108d576c9b93c40694a050209adc79557c2076dd434e7cc2f398119b'): 1,
    ('compliance_common/review_wire.py', 'ded9f045f779319eaf5f4b5b3b7534de78323dc689dcfa3bf1e3a923cfdf6899'): 1,
    ('compliance_common/review_wire.py', 'e22a514e6f09e598f9097ad96e452843ec46072e070aaeb879103767c2f5d5a1'): 1,
    ('compliance_common/review_wire.py', 'e22eab964dcf3f5f38aafc17caabbe768505bcd2fd9a39e7fe8efc93d23c347b'): 1,
    ('compliance_common/review_wire.py', 'e2be27ac59eb9af2b6a3cf1ecf132b783ca66a52dc011e489266212dda198900'): 1,
    ('compliance_common/review_wire.py', 'e57f93f8fe1e0fd3d5db4e4b84ba5466ad4d3e4116c1e99389c2afcc857207ae'): 1,
    ('compliance_common/review_wire.py', 'e82f3fabf9cf5845392b4124beda8110d959eea803dad9a9bda297385aad2e89'): 1,
    ('compliance_common/review_wire.py', 'ea057d1fc9c4cbe92cdb2f0165c543fc8fa3806651f41ae07863a8173eb0e75f'): 1,
    ('compliance_common/review_wire.py', 'eba5ead5429c2429a76becf8d1ad5dda8ffcac74f0e0686bf4efd1ea79aaa099'): 1,
    ('compliance_common/review_wire.py', 'ef40c265f8982b89e80983f412c503fb303fe8c1e44097686f117d9f9c6a65d0'): 1,
    ('compliance_common/review_wire.py', 'efe6ce153dfaa80a909098e7d54ce8ddec237244034ed7a0ad7b5a164622fc0b'): 1,
    ('compliance_common/review_wire.py', 'f0115524607ba26264871838447e124aba042deee533528f297222e3a62801b3'): 1,
    ('compliance_common/review_wire.py', 'f360ac17bf689388d91509c9ca6b3c19d97090f81cb45b2501ce2f889a03f9cd'): 1,
    ('compliance_common/review_wire.py', 'f421503153209ffaacdd0c383594134bd5344592700340b7db8f1d1079f353b5'): 1,
    ('compliance_common/review_wire.py', 'f63df1c4315f8b5846f0827990a5c13f383fac16cce305c7bd5eb3131bb3e555'): 1,
    ('compliance_common/review_wire.py', 'f940ee8efbfee4a0078f4f663e75fe4b41cc23cfc90ba30a426a260caf5fbb96'): 1,
    ('compliance_common/review_wire.py', 'fa863eefd21838d0c85a88867ba16c31c9fed325b8f69e799c8932a42377549a'): 1,
    ('compliance_common/review_wire.py', 'fadf22d7d2951fed9f9c7e7d7f5eb4dc4af5f89d4e8701e9237b9d72aec4ec55'): 1,
    ('compliance_common/review_wire.py', 'ff047574604b341d5f9e2383bb40648ba87a97e931cb56fb44e882a93d9122ad'): 1,
}

def verify(text, expected):
    tree = ast.parse(text)
    literals = Counter(digest(n.value) for n in ast.walk(tree) if isinstance(n, ast.Constant))
    messages = Counter()
    for node in ast.walk(tree):
        if (isinstance(node, ast.Raise) and isinstance(node.exc, ast.Call)
                and isinstance(node.exc.func, ast.Name) and node.exc.func.id in {"ContractError", "DispatchError"}
                and len(node.exc.args) == 1 and not node.exc.keywords
                and isinstance(node.exc.args[0], ast.Constant) and isinstance(node.exc.args[0].value, str)):
            messages[digest(node.exc.args[0].value)] += 1
    for identity, count in expected.items():
        if literals[identity] != count or messages[identity] != count:
            raise ValueError("missing, changed or non-diagnostic occurrence: " + identity)

class ErrorMessageCandidates(unittest.TestCase):
    def test_exact_message_sites(self):
        for path in sorted({path for path, _ in EXPECTED}):
            with self.subTest(path=path):
                verify((ROOT / path).read_text(), {h: c for (p, h), c in EXPECTED.items() if p == path})

    def test_changed_missing_and_non_error_uses_fail(self):
        marker = digest("bad input")
        verify('raise ContractError("bad input")\n', {marker: 1})
        for source in ('raise ContractError("changed")\n', "", 'value = "bad input"\n'):
            with self.subTest(source=source), self.assertRaises(ValueError): verify(source, {marker: 1})

    def test_real_duplicate_key_message_and_valid_input(self):
        self.assertEqual(review_wire.loads('{"a": 1}'), {"a": 1})
        with self.assertRaisesRegex(review_wire.ContractError, "invalid JSON"):
            review_wire.loads('{"a": 1, "a": 2}')

    def test_catalog_family_rejections(self):
        from compliance_common.review_wire import catalog_rule, ContractError
        vmi = {("vmi", "VMI-REQUEST-*"): {"domain": "vmi"}}
        self.assertEqual(catalog_rule(vmi, "vmi", "VMI-REQUEST-AGE"), {"domain": "vmi"})
        with self.assertRaisesRegex(ContractError, "unknown or ambiguous"):
            catalog_rule(vmi, "vmi", "VMI-REQUEST-UNKNOWN")
        with self.assertRaisesRegex(ContractError, "unknown or ambiguous"):
            catalog_rule({}, "ybs", "YBS-PERSON-YOUNG-PRODUCER")

    def test_auditor_family_known_changed_and_missing(self):
        from compliance_common.review_wire import catalog_rule, ContractError
        catalog = {("auditor", "AUD-PRICING-*"): {"domain": "auditor"}}
        self.assertEqual(catalog_rule(catalog, "auditor", "AUD-PRICING-APR"), {"domain": "auditor"})
        for source, identity in ((catalog, "AUD-PRICING-UNKNOWN"), ({}, "AUD-PRICING-APR")):
            with self.subTest(identity=identity, source=source), self.assertRaisesRegex(ContractError, "unknown or ambiguous"):
                catalog_rule(source, "auditor", identity)
