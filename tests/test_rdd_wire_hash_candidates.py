"""Exact wire hash-map literals and immutable byte verification."""
import ast
from collections import Counter
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch
from compliance_common import review_wire
from scripts.check_rdd_coverage import digest

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = {
    '115ef4f381732e794c25a1a8bf274e7727c361eae732e4fea37aab7d121bc8bb': 1,
    '22473edb88d6ee53ef5f35220059bfad32fc102b2a713f9ff06a4a0d32e15435': 1,
    '25ab082f62666ae9c201c387c41decb47832d79443df1b58e836a096d8c8303b': 1,
    '3020b30ea065b3adaf256afce11415df1079b6c28e39b14a7c57b9975102dbcc': 1,
    '31d4e5395fff6be0c57cf1cd3f1a6df3812bfb8208a51a5f5a6702b9f15bd1f3': 1,
    '3366c3d1f1ac1b63c87f46e4ebe3d36055809fc8cb6548cc7c4b6e787b9fe97f': 1,
    '340457d4ee9bfdf37a46261008a8bf095f7cb1c7645418e26014354e2add6cfb': 1,
    '3425ab1c7a3e96bb561baf4871bd2494b001812dd0eeaa6f22de068dd62c1f93': 1,
    '3fddbf29d309893dff641efa03de2271697cbd590df80922c33cb3709e3d6c0b': 1,
    '4c3d115f250e7a48399a1cf91c7611c0d10ead18335eb24695c9de1f006079d6': 1,
    '4ec1752cc45c93c38ea1ab5d3c1e64f54ec23fd785664df6ab09b294eaa78476': 1,
    '5128f84d5e23ec937c9f2942e6c72b732f609b60dbda88174166e6b8d4aa40c7': 1,
    '57e8c8bb58ccce324af4de91006ffb06d58c2c540a924591235ec508578d4c2f': 1,
    '5e5c50ca9529e10b5b2f89344c382164f6bb5f053db60633f1eedb664f46e583': 1,
    '5f9551dc3a1bedf17349266152e909da31b4093f6cbcbed29a05192d66de4b95': 1,
    '62fa2e420e332d08df916f47ce6d28b3bb95531713e0a0a39fe7aecef0188c12': 1,
    '705301e14d6dfa3867cb6b457f9aa330ff2c66fa9dc866991ca19a71bffd020d': 1,
    '7410b00ba64cadaaf32d5ed337b9261ca5954aee65e2d1500ea01e5356997d90': 1,
    '7d5ff5e7f0361624267580b055af71afb8e431abee2ab09ec336ed2812b5ce6d': 1,
    '7f7e7f908a1471dd5df149bf520914eadacaf1044289c74114c86d3420b3a69f': 1,
    '81849fed98bd36fc5eef1753c5007f3e8ae62bc14e64b0bb1090cb36efeb6b26': 1,
    '91423ac3f63beb031bd412e6ca020be91150baa9fd3c19570d156093cbc6152e': 1,
    '92bc59f54014b5936f48e036a6b05ef423d66b7b536ce9d9ae49aace17eadd6d': 1,
    '99b7e97f6f1ec0bdbf1c2fecd9b8e9fa3ed231be02bda308ce7c067f6e4775cd': 1,
    'a48f7b03df90f9ffb3a40010f3b7ce4f668cfea63dfc74b43f17c2b5c03275f0': 1,
    'a8ca9f1968425acea44c4005a9b2d57133d65e290207964708ddd5dff9636fec': 1,
    'b05a8b02cb5cdfbcc17ef5003732ed3c942e69230ca41375e33f1fd7176cb3e1': 1,
    'b1d4dbcfde6df3996137dfd0ad75caa36def6a3ec2bd1545fe0b9b2e1ae7a12d': 1,
    'b3fb9a5c19df5461ea5b7eeaee19585812b8f8340ea1827256af029829acc281': 1,
    'bea4e7461113e0ab8276de469b2178bc3c9d0dcc704aa150ca7a19b2e3fcdece': 1,
    'c2dfceee742fb86263d21d4090c18b9576e0b53b8ce498fcb577c5ffc0aff358': 1,
    'c86c84a6ea978f674ab8703bc5edad449d9355c9813de8f2b74e371124daa58a': 1,
    'ca2f5000051a9406127c883821d41348957314982dd30babf9f046708d7a911d': 1,
    'ca7dcac4bbfd91e380c1bf497328587ce851350fe3bbc6b4b9b92480581b8fdb': 1,
    'cb14370f44b20e3a3eb00650be0c5e0827e1cce32c097025a3329e56faed2729': 1,
    'cb6ff8b4ee538405f58389181b7af2a1f48d3d33b0a63d6a692f5714d9d490c0': 1,
    'cd644f78bf52fc243ad9d198e67d5b6a1aff9574d514523f9630e93c672954ea': 1,
    'ce0a850ef385f118de4952eea525d2606fa6763b9621a86f65dfaf9b3ca0d08c': 1,
    'd63517c0a433c24fc71e2acaf0c22d1657b4562b6c221f4a021ae43bc8950bbb': 1,
    'dae9a0c5439a3a62ae462bc70e6e26c5b77d0c2e181510491b31d9f4381405d3': 1,
    'dc838c436caf1bc97dd42f3e0d0dd2356a8ace5d028cd89f3ed8333a2f583fb1': 1,
    'e197400788993994105e460eebc2a9696062073eebfeb7501ab39c09169834f0': 1,
    'e6b7d63fa0d1513fee26a89957432236348ea129a56334be81c69504e3077214': 1,
    'e87b1953a7bc475f0beda28d8dcd7070a081585f0f690e24e7713a23faaecb4f': 1,
    'e92f56660e75f006cbeb828926f7c99f80d25f311dea058cc9381e3e0e2d66f4': 1,
    'eef630db1af8120712fbe8beed46cc3e66f4a94906a84a266f9947d1f1cac940': 1,
    'f7208ec9c08ec23c0ed19238600bc46dda240811274811465dab967c1f06c77f': 1,
}

def verify_sites(text):
    tree = ast.parse(text)
    literals = Counter(digest(n.value) for n in ast.walk(tree) if isinstance(n, ast.Constant))
    selected = Counter()
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id in {"WIRE_HASHES", "WIRE_11_HASHES"} for t in node.targets):
            selected.update(digest(n.value) for n in ast.walk(node.value) if isinstance(n, ast.Constant))
    for identity, count in EXPECTED.items():
        if literals[identity] != count or selected[identity] != count:
            raise ValueError("wire-map candidate changed, missing or reused: " + identity)

class WireHashCandidates(unittest.TestCase):
    def test_exact_source_occurrences(self):
        verify_sites((ROOT / "compliance_common/review_wire.py").read_text())

    def test_changed_missing_or_reused_map_literal_fails(self):
        source = (ROOT / "compliance_common/review_wire.py").read_text()
        tree = ast.parse(source)
        value = next(n for n in ast.walk(tree) if isinstance(n, ast.Constant) and digest(n.value) in EXPECTED)
        literal = ast.get_source_segment(source, value)
        with self.assertRaisesRegex(ValueError, "wire-map candidate"):
            verify_sites(source.replace(literal, "'changed'", 1))
        with self.assertRaisesRegex(ValueError, "wire-map candidate"):
            verify_sites(source + "\nextra = " + literal + "\n")

    def test_intact_changed_and_missing_bytes(self):
        with tempfile.TemporaryDirectory() as temp:
            data = Path(temp)
            shutil.copytree(ROOT / "suite_data/contracts", data / "contracts")
            with patch.object(review_wire, "DATA", data):
                self.assertIn("request-1.1", review_wire._wire_contract("1.1"))
                path = data / "contracts/request-1.1.schema.json"
                original = path.read_bytes()
                path.write_bytes(original + b" ")
                with self.assertRaisesRegex(review_wire.ContractError, "wire compatibility"):
                    review_wire._wire_contract("1.1")
                path.unlink()
                with self.assertRaises(FileNotFoundError):
                    review_wire._wire_contract("1.1")
