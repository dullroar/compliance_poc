"""Exercise acquired authority through the pack, quotation and narrative readers."""
import copy
import hashlib
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import yaml

from compliance_common import pack, regulations
from compliance_common.suite_data import _canonical, historical_source
from compliance_common.text import normalize
from scripts import check_regime_spec

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = "compliance_mcp/ybs/pack/manifest.yaml"


class AcquiredAuthorityTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / "suite_data/authorities").mkdir(parents=True)
        shutil.copytree(ROOT / "suite_data/authorities/objects", self.root / "suite_data/authorities/objects")
        shutil.copyfile(ROOT / "suite.lock.json", self.root / "suite.lock.json")
        shutil.copyfile(ROOT / "suite_data/authorities/index.json", self.root / "suite_data/authorities/index.json")
        self.index = json.loads((self.root / "suite_data/authorities/index.json").read_bytes())
        self.records = {r["request_id"]: r for r in self.index["requests"]}

    def source(self, request_id, alias=False):
        r = self.records[request_id]
        return {"id": r["aliases"][0] if alias else request_id,
                "local_path": "suite_data/authorities/objects/" + r["sha256"],
                "type": "regulatory", "retrieved_date": r["retrieval_date"], **{k: r[k] for k in
                    ("sha256", "url", "citation", "issue_date", "format")}}

    def rewrite_index(self):
        raw = _canonical(self.index)
        (self.root / "suite_data/authorities/index.json").write_bytes(raw)
        lock = json.loads((self.root / "suite.lock.json").read_bytes())
        lock["authority_sha256"] = hashlib.sha256(raw).hexdigest()
        (self.root / "suite.lock.json").write_bytes(_canonical(lock))

    def test_normal_callers_read_xml_and_html_objects(self):
        directory = self.root / "compliance_mcp/ybs/pack"
        directory.parent.mkdir(parents=True)
        shutil.copytree(ROOT / "compliance_mcp/ybs/pack", directory)
        manifest = yaml.safe_load((directory / "manifest.yaml").read_bytes())
        sources = [self.source("reg-b-1002-14", alias=True), self.source("hpml-2027")]
        manifest["sources"] = sources
        (directory / "manifest.yaml").write_text(yaml.safe_dump(manifest))
        requirements = []
        for i, source in enumerate(sources, 1):
            text = normalize((self.root / source["local_path"]).read_bytes())
            quote = text[100:200]
            data = {"basis": "regulatory", "mark": "V", "outcomes": ["satisfied"],
                    "authority": [{"source": source["id"], "cite": source["citation"], "quote": quote}]}
            requirements.append(f"### YBS-{i}\n\n```yaml\n{yaml.safe_dump(data)}```\n")
        spec = self.root / "specs/regimes/ybs.md"
        spec.parent.mkdir(parents=True)
        spec.write_text('---\nregime: ybs\ngist: "Read me when: testing"\nrevision: 1\ntitle: Test\nprefix: YBS\n---\n\n## Scope\n\n## Out of scope\n\n## Requirements\n\n' + "\n".join(requirements))
        files = tuple(k for k, v in manifest["files"].items() if v.endswith((".yaml", ".yml")))
        with mock.patch.object(pack, "REPO_ROOT", self.root), mock.patch.object(regulations, "REPO_ROOT", self.root):
            self.assertEqual(pack.load_pack("ybs", directory, files).domain, "ybs")
            self.assertEqual(check_regime_spec.check("ybs", self.root), [])
            narrative, provenance = regulations.regulation_text("ybs", budget=1000000)
            for source in sources:
                self.assertIn(normalize((self.root / source["local_path"]).read_bytes())[:100], narrative)
            self.assertEqual([p["issue_date"] for p in provenance], ["unknown", "2026-11-30"])

    def test_metadata_and_object_binding_reject_changes(self):
        source = self.source("reg-b-1002-14")
        self.assertEqual(historical_source(self.root, MANIFEST, source).name, source["sha256"])
        for field, value in (("id", "changed"), ("url", "https://invalid.example/"),
                             ("issue_date", "2026-12-10"), ("retrieved_date", "2026-12-12"),
                             ("format", "html"), ("local_path", "suite_data/authorities/objects/" + "0" * 64)):
            with self.subTest(field=field), self.assertRaises(ValueError):
                historical_source(self.root, MANIFEST, {**source, field: value})
        with self.assertRaises(ValueError):
            historical_source(self.root, "other/manifest.yaml", source)
        with self.assertRaisesRegex(ValueError, "use retrieved_date"):
            historical_source(self.root, MANIFEST, {**source, "retrieval_date": "2026-12-13"})
        (self.root / source["local_path"]).write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "object digest mismatch"):
            historical_source(self.root, MANIFEST, source)

    def test_unsupported_and_ambiguous_requests_fail(self):
        source = self.source("reg-b-1002-14")
        with self.assertRaisesRegex(ValueError, "unsupported"):
            historical_source(self.root, MANIFEST, {**source, "id": "apor-2027-02"})
        duplicate = copy.deepcopy(self.records["hpml-2027"])
        duplicate["aliases"].append(source["id"])
        self.index["requests"].append(duplicate)
        self.rewrite_index()
        with self.assertRaisesRegex(ValueError, "ambiguity"):
            historical_source(self.root, MANIFEST, source)


if __name__ == "__main__":
    unittest.main()
