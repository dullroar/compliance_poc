"""Exact diagnostic-only exception messages in bounded current readers."""
from pathlib import Path
import unittest
from scripts.check_rdd_coverage import digest
from test_rdd_valueerror_sites import verify

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = {
    ('compliance_mcp/atr/current.py', '12e57eb94881f81b5ff393df48bed6390b94c6b9214322a94ce0bf3887f74030'): 1,
    ('compliance_mcp/atr/current.py', '983e8eb1c606550f230a0191aa060a8245abbd46a3fb999859d66f266a0687ca'): 1,
    ('compliance_mcp/atr/current.py', 'e9a1b6946539eafb0979c6151fc2848d28154453cac162b73845b2a28144c7b4'): 2,
    ('compliance_mcp/atr/current.py', 'ea43e378020935118d235cbe885cc657db032b37b3fd3d355e5799a4d0bada28'): 1,
    ('compliance_mcp/atr/current.py', 'fd1a55ee2217c1ac278ab485236d6c199517334ee91e965cf2f6b8575701cd1c'): 1,
    ('compliance_mcp/ecoa/current.py', 'b1cdbd3032c7465b29b9716497d573be85a8f572dcdff73484997ecf10656b49'): 1,
    ('compliance_mcp/ecoa/current.py', 'f2be76056dd5d55531e98ab39a0fd8b89ab5993f5b7610f5560610653d0a9cc6'): 1,
    ('compliance_mcp/ecoa/current_cli.py', 'b73856d907ff3c0ccf1ffd0e498182e272ebf45392aebef3583baede5e1206f4'): 1,
    ('compliance_mcp/ecoa/current_cli.py', 'c4d18583da383656b19b9b533c47bc6e68f9f644c3384c504315c114aa8c3778'): 1,
    ('compliance_mcp/ecoa/current_cli.py', 'c543b05ba4284f2795a54a9ff9f0547f347f17e6d1b7a8cb51fc86836891a752'): 1,
    ('compliance_mcp/ecoa/current_cli.py', 'eefeeb6cbfbe8f5cc7ad3051f9c154d2ab9865942e6aa9167d0e2e5ae9f66e61'): 1,
    ('compliance_mcp/llim/current.py', '7d208db0018869d0a168b43d629b7e3f27afd1e96fe38f2ac3d2e5b1f0418f55'): 1,
    ('compliance_mcp/llim/current.py', '83a183adbea55b27004817589d5c8b612bccd8f9db2ede3d472de36eb1a60c02'): 1,
    ('compliance_mcp/llim/current_cli.py', '29221077742636050dfb23859ed0fd4534c68c6775c7ddb213bb8c5c50dfa30f'): 1,
    ('compliance_mcp/llim/current_cli.py', '7084ed79885263433cd2cc61be50be9997ec9cd190f44891d1564bde3ffc42c4'): 1,
    ('compliance_mcp/llim/current_cli.py', 'c4d18583da383656b19b9b533c47bc6e68f9f644c3384c504315c114aa8c3778'): 1,
    ('compliance_mcp/llim/current_cli.py', 'eefeeb6cbfbe8f5cc7ad3051f9c154d2ab9865942e6aa9167d0e2e5ae9f66e61'): 1,
    ('compliance_mcp/mla/current.py', 'c396ba7d09ac105a06acab52e4c51792a73d707999135d09a9c02efdf6869ff5'): 1,
    ('compliance_mcp/mla/current.py', 'e253a3878c191d0e22de04b054be1a78a699d786e6123502b0f49324713f41c3'): 1,
    ('compliance_mcp/mla/current_cli.py', '29221077742636050dfb23859ed0fd4534c68c6775c7ddb213bb8c5c50dfa30f'): 1,
    ('compliance_mcp/mla/current_cli.py', 'c4d18583da383656b19b9b533c47bc6e68f9f644c3384c504315c114aa8c3778'): 1,
    ('compliance_mcp/mla/current_cli.py', 'eefeeb6cbfbe8f5cc7ad3051f9c154d2ab9865942e6aa9167d0e2e5ae9f66e61'): 1,
    ('compliance_mcp/records/current.py', '6f39406a3e0607b4e02a01338bab95777aafc14c687e9b084bc3e29ebfa0852f'): 1,
    ('compliance_mcp/records/current.py', 'b3b2a93705c0fd1f36e9d39ca71d066ac53761a7230581cca436e1f79e610675'): 1,
    ('compliance_mcp/records/current.py', 'c0515b13850fc65a89dfa6d399ba30c2e08dbea0b720704422d4de9de4b351a1'): 1,
    ('compliance_mcp/records/current.py', 'f497c4dcf584f1575d16b08da1c4b0add140efae04ac5ab24ba0e85355784f9f'): 1,
    ('compliance_mcp/timing/current.py', '752a8d7c4f785e6d3b871fcad2720517a1ebda743322be1295403f8db77c1b57'): 1,
    ('compliance_mcp/timing/current.py', 'e93d80d3229a5aee31dbcfa569760f3c6fea66102e56ad40033455355b83603e'): 1,
    ('compliance_mcp/timing/current.py', 'e9a1b6946539eafb0979c6151fc2848d28154453cac162b73845b2a28144c7b4'): 2,
}

class ReaderErrorSites(unittest.TestCase):
    def test_exact_sites(self):
        for path in sorted({p for p, _ in EXPECTED}):
            with self.subTest(path=path):
                verify((ROOT / path).read_text(), {h: n for (p, h), n in EXPECTED.items() if p == path})

    def test_changed_missing_and_moved_message_rejected(self):
        identity = digest("diagnostic")
        verify('raise ValueError("diagnostic")\n', {identity: 1})
        for text in ('return "diagnostic"\n', 'raise ValueError("changed")\n', ""):
            with self.subTest(text=text), self.assertRaises(ValueError):
                verify(text, {identity: 1})
